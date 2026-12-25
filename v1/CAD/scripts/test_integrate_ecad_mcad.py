"""Coverage and result-handling tests; no SolidCraft process is started."""

from __future__ import annotations

import ast
import copy
import inspect
import io
import json
import tempfile
import unittest
from contextlib import redirect_stdout
from pathlib import Path
from unittest.mock import Mock, patch

import integrate_ecad_mcad as integration


def interference_report(checked: int) -> dict:
    return {
        "checked": checked,
        "count": 0,
        "interferences": [],
        "unchecked": [],
        "pairs_not_checked": 0,
        "skipped_pairs": 0,
        "budget_exceeded": False,
        "truncated": False,
    }


def clearance_report() -> dict:
    return {
        "bodies": 15,
        "overlaps": [],
        "near": [],
        "unchecked": [],
        "unchecked_count": 0,
        "truncated": False,
    }


class InventoryTests(unittest.TestCase):
    def setUp(self) -> None:
        self.main = {"mouse_electronics_copper", "mouse_electronics_pad", "mouse_electronics_via"}
        self.main.update(f"component_{i}" for i in range(810))
        self.side = {"mouse_side_pcb_copper"}
        self.bodies = [{"name": name} for name in integration.MECH_BODIES + sorted(self.main | self.side)]

    def test_all_15_mechanical_and_814_ecad_bodies_including_copper(self) -> None:
        self.assertEqual(len(self.bodies), 829)
        self.assertEqual(len(integration.MECH_BODIES), 15)
        self.assertEqual(sum(name.startswith("skate_") for name in integration.MECH_BODIES), 6)
        ecad = integration.ecad_body_names(self.bodies, self.main, self.side)
        self.assertEqual(len(ecad), 814)
        self.assertEqual(set(ecad), self.main | self.side)

    def test_missing_mechanical_body_is_refused(self) -> None:
        bodies = [body for body in self.bodies if body["name"] != "skate_sensor"]
        with self.assertRaisesRegex(ValueError, "skate_sensor"):
            integration.ecad_body_names(bodies, self.main, self.side)

    def test_missing_imported_body_is_refused(self) -> None:
        bodies = [body for body in self.bodies if body["name"] != "mouse_electronics_via"]
        with self.assertRaisesRegex(ValueError, "mouse_electronics_via"):
            integration.ecad_body_names(bodies, self.main, self.side)

    def test_unclassified_or_duplicate_body_is_not_silently_omitted(self) -> None:
        for extra in ("unexpected_body", "pcb_main", "lower_chassis"):
            with self.subTest(extra=extra), self.assertRaises(ValueError):
                integration.ecad_body_names(self.bodies + [{"name": extra}], self.main, self.side)

    def test_empty_import_is_refused(self) -> None:
        with self.assertRaises(ValueError):
            integration.ecad_body_names(self.bodies, self.main, set())

    def test_placed_copies_use_import_provenance(self) -> None:
        client = Mock()
        client.call_command.side_effect = [
            {"bodies": [{"features": [{"name": "KiCad_Main_PCB"}]}]},
            {"bodies": [{"features": [{"name": "KiCad_Side_PCB"}]}]},
        ]
        bodies = self.bodies + [{"name": "main copy"}, {"name": "side copy"}]
        main, side = integration.expand_import_inventory(client, bodies, self.main, self.side)
        self.assertEqual(main, self.main | {"main copy"})
        self.assertEqual(side, self.side | {"side copy"})
        self.assertNotIn("main copy", self.main)
        self.assertEqual(client.call_command.call_count, 2)

    def test_suffix_cannot_approve_unrelated_or_ambiguous_body(self) -> None:
        for features in ([], [{"name": "KiCad_Main_PCB"}, {"name": "KiCad_Side_PCB"}]):
            client = Mock()
            client.call_command.return_value = {"bodies": [{"features": features}]}
            with self.subTest(features=features), self.assertRaises(ValueError):
                integration.expand_import_inventory(
                    client, self.bodies + [{"name": "component_1 (2)"}], self.main, self.side,
                )

    def test_provenance_requires_one_record(self) -> None:
        client = Mock()
        client.call_command.return_value = {"bodies": []}
        with self.assertRaises(ValueError):
            integration.expand_import_inventory(
                client, self.bodies + [{"name": "unknown"}], self.main, self.side,
            )


class CompletenessTests(unittest.TestCase):
    def test_complete_zero_overlap_report_passes(self) -> None:
        result = integration.assess_check(interference_report(15), expected_bodies=15)
        self.assertTrue(result["complete"])
        self.assertTrue(result["passed"])

    def test_each_incomplete_signal_prevents_zero_count_pass(self) -> None:
        signals = {
            "unchecked": [{"a": "lower_chassis", "b": "copper", "reason": "time budget"}],
            "pairs_not_checked": 3894,
            "skipped_pairs": 1,
            "budget_exceeded": True,
            "truncated": True,
            "unchecked_count": 1,
            "checked": 9,
        }
        for key, value in signals.items():
            with self.subTest(key=key):
                report = interference_report(15)
                report[key] = value
                result = integration.assess_check(report, expected_bodies=15)
                self.assertFalse(result["complete"])
                self.assertFalse(result["passed"])
                self.assertTrue(result["incomplete_reasons"])

    def test_missing_report_fields_fail_closed(self) -> None:
        for key in ("checked", "count", "interferences", "unchecked"):
            with self.subTest(key=key):
                report = interference_report(15)
                del report[key]
                self.assertFalse(integration.assess_check(report, expected_bodies=15)["passed"])

    def test_count_without_matching_results_is_incomplete(self) -> None:
        report = interference_report(15)
        report["count"] = 1
        self.assertFalse(integration.assess_check(report, expected_bodies=15)["passed"])

    def test_unintended_or_unlabelled_overlap_fails(self) -> None:
        for intent in ("unintended", None):
            with self.subTest(intent=intent):
                report = interference_report(15)
                report.update(count=1, interferences=[{"a": "lower_chassis", "b": "copper", "intent": intent}])
                result = integration.assess_check(report, expected_bodies=15)
                self.assertTrue(result["complete"])
                self.assertFalse(result["passed"])
                self.assertEqual(result["unintended_overlap_count"], 1)

    def test_documented_intent_is_not_an_unintended_overlap(self) -> None:
        for encoder in ("CEN98_11mm", "CEN98_11mm (2)"):
            for a, b in (("scroll_wheel", encoder), (encoder, "scroll_wheel")):
                with self.subTest(a=a, b=b):
                    report = interference_report(829)
                    report.update(count=1, interferences=[{"a": a, "b": b, "intent": "intended: declared (hex shaft engagement)"}])
                    self.assertTrue(integration.assess_check(report, expected_bodies=829)["passed"])

    def test_unknown_intended_overlap_is_not_suppressed(self) -> None:
        report = interference_report(829)
        report.update(count=1, interferences=[{"a": "lower_chassis", "b": "copper", "intent": "intended: declared (unknown contact)"}])
        result = integration.assess_check(report, expected_bodies=829)
        self.assertFalse(result["passed"])
        self.assertEqual(result["unintended_overlap_count"], 1)

    def test_clearance_accepts_only_the_two_session_declared_encoder_contacts(self) -> None:
        report = clearance_report()
        report["intended"] = [
            {"a": a, "b": b, "reason": reason, "session": True, "volume_mm3": 10.0}
            for a, b, reason in integration.EXCLUDE_PAIRS
        ]
        self.assertTrue(integration.assess_check(report, expected_bodies=15, clearance=True)["passed"])
        report["intended"].append({"a": "lower_chassis", "b": "copper", "reason": "unknown contact"})
        self.assertFalse(integration.assess_check(report, expected_bodies=15, clearance=True)["passed"])

    def test_clearance_overlap_is_not_ignored_even_if_tagged_intended(self) -> None:
        report = clearance_report()
        report["overlaps"] = [{"a": "scroll_wheel", "b": "CEN98_11mm", "intent": "intended: declared (hex shaft engagement)"}]
        self.assertFalse(integration.assess_check(report, expected_bodies=15, clearance=True)["passed"])

    def test_clearance_requires_all_15_sources_and_complete_results(self) -> None:
        report = clearance_report()
        report["near"] = [{"a": "scroll_cradle", "b": "switch", "distance_mm": 0.04}]
        self.assertTrue(integration.assess_check(report, expected_bodies=15, clearance=True)["passed"])
        for changes in ({"bodies": 9}, {"unchecked_count": 1}, {"truncated": True}, {"overlaps": [{"a": "skate_fl", "b": "copper"}]}):
            with self.subTest(changes=changes):
                candidate = {**report, **changes}
                self.assertFalse(integration.assess_check(candidate, expected_bodies=15, clearance=True)["passed"])


class VerificationFlowTests(unittest.TestCase):
    def setUp(self) -> None:
        self.ecad = ["mouse_electronics_copper", "mouse_electronics_pad", "mouse_electronics_via", "CEN98_11mm", "CEN98_11mm (2)"]
        self.scoped = interference_report(15)
        self.clearance = clearance_report()
        self.full = interference_report(15 + len(self.ecad))

    def run_checks(self, full: dict | None = None, scoped: dict | None = None) -> tuple[bool, Mock, dict]:
        client = Mock()
        client.call_command.side_effect = [scoped or self.scoped, self.clearance, full or self.full]
        with tempfile.TemporaryDirectory() as tmp, redirect_stdout(io.StringIO()):
            passed = integration.verify_fit(client, self.ecad, Path(tmp))
            saved = {
                path.name: json.loads(path.read_text(encoding="utf-8"))
                for path in Path(tmp).glob("*.json")
            }
        return passed, client, saved

    def test_interference_and_clearance_use_every_body_and_full_call_is_unscoped(self) -> None:
        passed, client, saved = self.run_checks()
        self.assertTrue(passed)
        scoped, clearance, full = client.call_command.call_args_list
        self.assertEqual(scoped.args[0], "inspect.interference")
        self.assertEqual(clearance.args[0], "inspect.clearance")
        for call in (scoped, clearance):
            self.assertEqual(call.args[1]["bodies"], integration.MECH_BODIES)
            self.assertEqual(call.args[1]["against"], self.ecad)
            self.assertIsNone(call.args[1]["skip_within"])
        self.assertEqual(len(scoped.args[1]["exclude_pairs"]), 2)
        self.assertEqual(scoped.args[1]["budget_s"], 600)
        self.assertNotIn("exclude_pairs", clearance.args[1])
        self.assertEqual(full.args, ("inspect.interference", {"exclude_pairs": integration.EXCLUDE_PAIRS}))
        self.assertEqual(saved["ecad_mcad_interference.json"]["verification"]["scope"], "mechanical_vs_ecad")
        self.assertEqual(saved["ecad_mcad_interference_all_bodies.json"]["verification"]["scope"], "all_body_pairs")

    def test_scoped_pass_does_not_clear_incomplete_all_pairs(self) -> None:
        full = copy.deepcopy(self.full)
        full.update(budget_exceeded=True, pairs_not_checked=3894)
        passed, _, saved = self.run_checks(full=full)
        self.assertFalse(passed)
        self.assertTrue(saved["ecad_mcad_interference.json"]["verification"]["passed"])
        self.assertFalse(saved["ecad_mcad_interference_all_bodies.json"]["verification"]["complete"])

    def test_scoped_incomplete_or_any_unintended_overlap_blocks_saving(self) -> None:
        scoped = {**self.scoped, "truncated": True}
        with self.assertRaises(RuntimeError):
            self.run_checks(scoped=scoped)
        full = {**self.full, "count": 1, "interferences": [{"intent": "unintended"}]}
        with self.assertRaises(RuntimeError):
            self.run_checks(full=full)


class IntegrationDefaultsTests(unittest.TestCase):
    def test_transform_is_unchanged_and_notes_distinguish_substrate_and_copper(self) -> None:
        tree = ast.parse(inspect.getsource(integration.main))
        matrix = next(
            ast.literal_eval(node.value)
            for node in ast.walk(tree)
            if isinstance(node, ast.Assign)
            and any(isinstance(target, ast.Name) and target.id == "main_matrix" for target in node.targets)
        )
        self.assertEqual(matrix, [
            [1.0, 0.0, 0.0, 0.0],
            [0.0, 1.0, 0.0, 0.0],
            [0.0, 0.0, 1.0, 5.0],
            [0.0, 0.0, 0.0, 1.0],
        ])
        note = next(
            node.value for node in ast.walk(tree)
            if isinstance(node, ast.Constant) and isinstance(node.value, str)
            and node.value.startswith("KiCad STEP local Z=0")
        )
        for datum in (
            "substrate underside, not the bottom copper underside",
            "substrate Z=[5.0000, 6.5208]",
            "59 bottom copper bodies at Z=[4.9650, 5.0000]",
            "118 top copper bodies at Z=[6.5208, 6.5558]",
            "CAD/validation_data/standoff_integrated_2026-12-22/before.json",
            "Measured LM19-LSI bottom Z=2.4058 mm versus nominal 2.4000 mm",
        ):
            self.assertIn(datum, note)

    def test_default_render_never_accesses_external_brain_directory(self) -> None:
        client = Mock()
        client.call_command.side_effect = [{}, {}, {}, {"queue": {"running": 0, "waiting": 0}}, {}]
        out_path = Mock()
        out_path.name = "integration.png"
        out_path.stat.return_value.st_size = 123
        with patch.object(integration, "BRAIN_DIR") as brain, redirect_stdout(io.StringIO()):
            integration.render_raytrace(client, out_path, camera={})
        brain.mkdir.assert_not_called()
        brain.__truediv__.assert_not_called()
        out_path.read_bytes.assert_not_called()
        self.assertIs(inspect.signature(integration.render_raytrace).parameters["copy_to_brain"].default, False)

    def test_main_explicitly_disables_external_render_copy(self) -> None:
        tree = ast.parse(inspect.getsource(integration.main))
        render_calls = [
            node for node in ast.walk(tree)
            if isinstance(node, ast.Call) and isinstance(node.func, ast.Name)
            and node.func.id == "render_raytrace"
        ]
        self.assertEqual(len(render_calls), 1)
        copy_argument = next(keyword.value for keyword in render_calls[0].keywords if keyword.arg == "copy_to_brain")
        self.assertIs(ast.literal_eval(copy_argument), False)

    def test_render_full_check_has_only_the_two_explicit_exclusions(self) -> None:
        tree = ast.parse(inspect.getsource(integration.main))
        checks = [
            node for node in ast.walk(tree)
            if isinstance(node, ast.Call) and isinstance(node.func, ast.Name)
            and node.func.id == "record_check"
        ]
        self.assertEqual(len(checks), 1)
        self.assertEqual(ast.literal_eval(checks[0].args[1]), "inspect.interference")
        self.assertEqual(
            ast.dump(checks[0].args[2]),
            ast.dump(ast.parse('{"exclude_pairs": EXCLUDE_PAIRS}', mode="eval").body),
        )

    def test_only_two_encoder_shaft_contacts_are_declared(self) -> None:
        self.assertEqual(
            [(a, b) for a, b, _ in integration.EXCLUDE_PAIRS],
            [("scroll_wheel", "CEN98_11mm"), ("scroll_wheel", "CEN98_11mm (2)")],
        )
        self.assertTrue(all("hex shaft engagement" in reason for _, _, reason in integration.EXCLUDE_PAIRS))


if __name__ == "__main__":
    unittest.main()
