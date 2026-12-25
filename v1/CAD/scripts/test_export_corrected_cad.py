import copy
import json
import struct
import tempfile
import unittest
import zipfile
from pathlib import Path
from unittest.mock import patch

import numpy as np

import export_corrected_cad as export


VERTICES = np.array([[0., 0., 0.], [1., 0., 0.], [0., 1., 0.], [0., 0., 1.]])
TRIANGLES = np.array([[0, 2, 1], [0, 1, 3], [0, 3, 2], [1, 2, 3]])


def mesh_reference():
    return dict(bounds_mm=[[0., 0., 0.], [1., 1., 1.]], bbox_tolerance_mm=1e-5,
                volume_mm3=1 / 6, volume_relative_tolerance=1e-5)


def body(name="lower_chassis"):
    return dict(name=name, closed=True, volume_mm3=1 / 6,
                bbox={"min": [0., 0., 0.], "max": [1., 1., 1.]}, center_of_mass=[0.25] * 3)


def measurement(bodies=None):
    bodies = bodies if bodies is not None else [body()]
    return dict(body_count=len(bodies), bodies=bodies,
                total=dict(volume_mm3=sum(b["volume_mm3"] for b in bodies)))


def correction_summary(input_hash="a" * 64):
    return dict(output_sha256=input_hash, changed_bodies=["lower_chassis"], body_count=27,
                support_top_z_mm=4.965, pilot_count=4, pilot_diameter_mm=1.75,
                pilot_depth_mm=2.8, all_body_interference_status="PASS")


def interference():
    return dict(checked=27, count=0, interferences=[], unchecked=[], pairs_not_checked=0,
                pairs_excluded=0, skipped_pairs=0, budget_exceeded=False, truncated=False)


def binary_stl():
    return b"\0" * 80 + struct.pack("<I", 4) + b"".join(
        struct.pack("<12fH", 0, 0, 1, *VERTICES[face].flatten(), 0) for face in TRIANGLES)


def model_xml(*, unit="millimeter", bad_name=None, bad_index=False, bad_transform=None, open_name=None):
    objects = []
    build = []
    for i, name in enumerate(export.PLASTICS, 1):
        vertices = "".join(f'<vertex x="{x}" y="{y}" z="{z}"/>' for x, y, z in VERTICES)
        faces = TRIANGLES.copy()
        if bad_index and i == 1:
            faces[0][0] = len(VERTICES)
        if name == open_name:
            faces = faces[:-1]
        triangles = "".join(f'<triangle v1="{a}" v2="{b}" v3="{c}"/>' for a, b, c in faces)
        label = bad_name if i == 1 and bad_name else name
        objects.append(f'<object id="{i}" name="{label}" type="model"><mesh>'
                       f'<vertices>{vertices}</vertices><triangles>{triangles}</triangles></mesh></object>')
        transform = f' transform="{bad_transform}"' if bad_transform and i == 1 else ""
        build.append(f'<item objectid="{i}"{transform}/>')
    return (f'<model xmlns="{export.CORE_NS}" unit="{unit}"><resources>{"".join(objects)}</resources>'
            f'<build>{"".join(build)}</build></model>')


class PureChecks(unittest.TestCase):
    def test_export_warnings_are_recorded_not_approved_or_silently_ignored(self):
        self.assertEqual(export.export_check({})["status"], "PASS")
        warning = dict(warnings=["13 faces short of requested angle"], warning_count=13)
        self.assertEqual(export.export_check(warning), {**warning, "status": "WARNINGS"})
        self.assertEqual(export.export_check({"warning_count": 1})["status"], "WARNINGS")
        for reply in ({"warnings": None}, {"warnings": "unknown"}, {"failed": True},
                      {"error": "kernel"}, {"warning_count": -1}, {"warning_count": True}):
            with self.assertRaises(ValueError):
                export.export_check(reply)

    def test_summary_binds_hash_scope_and_dimensions_not_old_minimum(self):
        good = correction_summary()
        export.validate_summary(good, "a" * 64)
        export.validate_summary({**good, "minimum_pilot_floor_mm": 1.365}, "a" * 64)
        for key, value in (("output_sha256", "b" * 64), ("changed_bodies", ["upper_shell"]),
                           ("support_top_z_mm", 5), ("pilot_count", 3), ("pilot_diameter_mm", 1.8),
                           ("pilot_depth_mm", 2.765), ("body_count", 829),
                           ("all_body_interference_status", "NOT_CLEARED"), ("pilot_count", True),
                           ("pilot_depth_mm", float("nan"))):
            with self.subTest(key=key), self.assertRaises(ValueError):
                export.validate_summary({**good, key: value}, "a" * 64)
        for key in good:
            with self.subTest(missing=key), self.assertRaises(ValueError):
                export.validate_summary({k: v for k, v in good.items() if k != key}, "a" * 64)

    def test_interference_missing_unknown_excluded_or_incomplete_fails(self):
        good = interference()
        export.validate_interference(good)
        for key in good:
            with self.subTest(missing=key), self.assertRaises(ValueError):
                export.validate_interference({k: v for k, v in good.items() if k != key})
        for key, value in (("checked", 26), ("count", 1), ("count", False),
                           ("interferences", [{}]), ("unchecked", [{}]), ("pairs_not_checked", 1),
                           ("pairs_excluded", 1), ("skipped_pairs", 1), ("budget_exceeded", True),
                           ("truncated", None)):
            with self.subTest(key=key), self.assertRaises(ValueError):
                export.validate_interference({**good, key: value})

    def test_step_closed_count_bounds_volume_names_and_grouping(self):
        good = measurement()
        reference = {"lower_chassis": body()}
        result = export.compare_step(good, reference, 1)
        self.assertEqual(result["status"], "PASS")
        for key, value in (("closed", False), ("closed", None), ("volume_mm3", 0.5),
                           ("volume_mm3", float("nan")), ("name", "compound"),
                           ("bbox", {"min": [0., 0., 0.], "max": [1., 1., 1.001]})):
            wrong = measurement([{**body(), key: value}])
            with self.subTest(key=key), self.assertRaises(ValueError):
                export.compare_step(wrong, reference, 1)
        for key, value in (("body_count", 27), ("unmeasured_bodies", [{}]),
                           ("truncated", True), ("warnings", ["unknown"]),
                           ("total", {"volume_mm3": 9}), ("bodies", [])):
            with self.subTest(key=key), self.assertRaises(ValueError):
                export.compare_step({**good, key: value}, reference, 1)
        with self.assertRaises(ValueError):
            export.compare_step(good, reference, 27)
        with self.assertRaises(ValueError):
            export.measurements(measurement([body(), body()]), 2)

    def test_solid_entity_count_ignores_comments_and_strings(self):
        with tempfile.TemporaryDirectory() as temp:
            path = Path(temp) / "test.step"
            path.write_text("/* #1=MANIFOLD_SOLID_BREP('fake',#2); */\n"
                            "#3=PRODUCT('#4=MANIFOLD_SOLID_BREP(''x'',#5);');\n"
                            "#6=MANIFOLD_SOLID_BREP('real',#7);\n#8=BREP_WITH_VOIDS('real2',#9);",
                            encoding="ascii")
            self.assertEqual(export.step_solid_count(path), 2)

    def test_print_plane_rotation_aliases_split_faces_and_negative_z(self):
        source = body()
        face = dict(name="F1:top#split", plane_normal=[1., 0., 0.], point=[0.8, 0., 0.])
        result = export.print_reference(source, "F1:cap:high:certificate", {"faces": [face]})
        np.testing.assert_allclose(result["bounds_mm"], [[-0.25, -0.25, -0.2], [0.75, 0.75, 0.8]])
        self.assertAlmostEqual(result["below_bed_mm"], 0.2)
        identity = export.print_reference(source, "F2", {"faces": [
            dict(name="F2", plane_normal=[0., 0., -1.], point=[0., 0., 0.])
        ]})
        np.testing.assert_allclose(identity["rotation"], np.eye(3))
        for wrong in ([], [{**face, "name": "unresolved"}],
                      [{**face, "plane_normal": [0.6, 0.8, 0.]}],
                      [face, {**face, "point": [0.9, 0., 0.]}],
                      [{**face, "plane_normal": None}]):
            with self.assertRaises(ValueError):
                export.print_reference(source, "F1:cap:high:certificate", {"faces": wrong})

    def test_mesh_indices_degenerates_winding_watertight_bounds_and_volume(self):
        good = export.validate_mesh(VERTICES, TRIANGLES, mesh_reference())
        self.assertTrue(good["watertight"])
        degenerate = TRIANGLES.copy()
        degenerate[0][0] = degenerate[0][1]
        bad_index = TRIANGLES.copy()
        bad_index[0][0] = 4
        nonfinite = VERTICES.copy()
        nonfinite[0][0] = np.inf
        for v, f in ((VERTICES, degenerate), (VERTICES, bad_index), (nonfinite, TRIANGLES),
                     (VERTICES, TRIANGLES[:-1]), (VERTICES, TRIANGLES[:, ::-1]),
                     (VERTICES, TRIANGLES.astype(float)), (VERTICES + 1, TRIANGLES)):
            with self.assertRaises(ValueError):
                export.validate_mesh(v, f, mesh_reference())
        with self.assertRaises(ValueError):
            export.validate_mesh(VERTICES, TRIANGLES, {**mesh_reference(), "volume_mm3": 1.})

    def test_binary_stl_count_length_degenerate_and_weld(self):
        raw = binary_stl()
        with tempfile.TemporaryDirectory() as temp:
            path = Path(temp) / "part.stl"
            path.write_bytes(raw)
            self.assertEqual(export.validate_stl(path, mesh_reference())["declared_triangles"], 4)
            degenerate = bytearray(raw)
            degenerate[108:120] = degenerate[96:108]
            for bad in (raw[:83], raw[:-1], raw + b"extra", bytes(degenerate),
                        raw[:80] + struct.pack("<I", 0) + raw[84:]):
                path.write_bytes(bad)
                with self.assertRaises(ValueError):
                    export.validate_stl(path, mesh_reference())

    def test_3mf_zip_units_names_indices_transforms_and_each_mesh(self):
        refs = {name: mesh_reference() for name in export.PLASTICS}
        with tempfile.TemporaryDirectory() as temp:
            path = Path(temp) / "parts.3mf"

            def put(xml):
                with zipfile.ZipFile(path, "w") as archive:
                    archive.writestr("3D/3dmodel.model", xml)

            put(model_xml())
            self.assertEqual(export.validate_3mf(path, refs)["status"], "PASS")
            for xml in (model_xml(unit="inch"), model_xml(bad_name="pcb_main"),
                        model_xml(bad_name="upper_shell"),
                        model_xml(bad_transform="2 0 0 0 1 0 0 0 1 0 0 0"),
                        '<!DOCTYPE model [<!ENTITY x "foo">]>' + model_xml()):
                put(xml)
                with self.assertRaises(ValueError):
                    export.validate_3mf(path, refs)
            for xml in (model_xml(bad_index=True), model_xml(open_name="upper_shell")):
                put(xml)
                result = export.validate_3mf(path, refs)
                self.assertEqual(result["status"], "FAIL")
                self.assertEqual(len(result["bodies"]), 8)
                self.assertEqual(result["bodies"]["scroll_cradle"]["status"], "PASS")
            put(model_xml())
            raw = path.read_bytes()
            path.write_bytes(raw.replace(b'unit="millimeter"', b'unit="centimeter"'))
            with self.assertRaises((ValueError, zipfile.BadZipFile)):
                export.validate_3mf(path, refs)

    def test_new_paths_refuse_collisions_and_nested_evidence(self):
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            source, summary = root / "input.sc", root / "summary.json"
            source.write_bytes(b"source")
            summary.write_text("{}", encoding="utf-8")
            export.staging_paths(source, summary, root / "new", root / "evidence")
            for out, ev in ((root, root / "ev"), (root / "new", root / "new"),
                            (root / "new", root / "new" / "ev")):
                with self.assertRaises(ValueError):
                    export.staging_paths(source, summary, out, ev)

    def test_3mf_forbids_dtds_in_utf8_and_utf16_without_suppressions(self):
        refs = {name: mesh_reference() for name in export.PLASTICS}
        with tempfile.TemporaryDirectory() as temp:
            path = Path(temp) / "parts.3mf"
            for encoding in ("utf-8", "utf-16"):
                for declaration in ('<!DOCTYPE model>', '<!DOCTYPE model [<!ENTITY x "value">]>'):
                    with self.subTest(encoding=encoding, declaration=declaration):
                        xml = f'<?xml version="1.0" encoding="{encoding}"?>{declaration}' + model_xml()
                        with zipfile.ZipFile(path, "w") as archive:
                            archive.writestr("3D/3dmodel.model", xml.encode(encoding))
                        with self.assertRaisesRegex(ValueError, "DTD|entities|forbidden"):
                            export.validate_3mf(path, refs)


class OrchestrationChecks(unittest.TestCase):
    def test_warning_still_checks_all_files_and_never_approves(self):
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            output, evidence = root / "out", root / "evidence"
            evidence.mkdir()
            for name, _ in export.EXPORTS:
                path = output / name
                path.parent.mkdir(parents=True, exist_ok=True)
                path.write_bytes(b"export")
            checks = {name: export.export_check({}) for name, _ in export.EXPORTS}
            checks["Manufacturing/mouse_parts.3mf"] = export.export_check({"warnings": ["angle target"]})
            with (patch.object(export, "checked_client") as factory,
                  patch.object(export, "step_solid_count", side_effect=[27, 1]),
                  patch.object(export, "inspect_input"),
                  patch.object(export, "compare_step", return_value={"status": "PASS"}) as step,
                  patch.object(export, "validate_stl", side_effect=ValueError("not watertight")) as stl,
                  patch.object(export, "validate_3mf", return_value={"status": "PASS"}) as three_mf):
                factory.return_value.__enter__.return_value.measure.return_value = measurement()
                result = export.validate_exports(output, evidence, {"lower_chassis": body()},
                                                 {"lower_chassis": mesh_reference()}, checks)
            self.assertEqual(step.call_count, 2)
            stl.assert_called_once()
            three_mf.assert_called_once()
            self.assertEqual(result["Manufacturing/mouse_parts.3mf"]["status"], "FAIL")
            self.assertEqual(result["Manufacturing/mouse_parts.3mf"]["validation"]["status"], "PASS")
            self.assertEqual(result["Manufacturing/mouse_lower_chassis.stl"]["validation"]["status"], "FAIL")
            self.assertEqual(result["CAD/mouse_assembly.step"]["status"], "PASS")

    def test_successful_staging_has_only_four_exports_and_preserves_input(self):
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            source, summary = root / "input.sc", root / "summary.json"
            source.write_bytes(b"unchanged")
            summary.write_text(json.dumps(correction_summary(export.sha256(source))), encoding="utf-8")
            names = [*export.PLASTICS, *(f"hardware_{i}" for i in range(19))]
            all_bodies = measurement([body(n) for n in names])
            commands = []

            def command(name, params):
                commands.append((name, params))
                if name == "body.print_faces":
                    return dict(all_set=True, bodies=[dict(body=n, status="set", face="F1") for n in export.PLASTICS])
                if name == "inspect.interference":
                    return interference()
                self.assertEqual(name, "file.export", "No saves or edits are permitted")
                self.assertIs(params["overwrite"], False)
                Path(params["path"]).write_bytes(b"export")
                return dict(path=params["path"])

            with (patch.object(export, "checked_client") as factory,
                  patch.object(export, "step_solid_count", side_effect=[27, 1]),
                  patch.object(export, "validate_stl", return_value={"status": "PASS"}),
                  patch.object(export, "validate_3mf", return_value={"status": "PASS"})):
                client = factory.return_value.__enter__.return_value
                client.skill_reference.return_value = "reference"
                client.inspect_design.return_value = dict(timeline=[], bodies=[dict(name=n) for n in names])
                client.measure.side_effect = [all_bodies, all_bodies, measurement()]
                client.body_topology.return_value = {"faces": [
                    dict(name="F1", plane_normal=[0., 0., -1.], point=[0., 0., 0.])
                ]}
                client.call_command.side_effect = command
                manifest = export.run(source, summary, root / "out", root / "evidence")
            self.assertEqual(manifest["status"], "PASS")
            self.assertEqual(source.read_bytes(), b"unchanged")
            self.assertEqual([n for n, _ in commands], ["body.print_faces", "inspect.interference"] + ["file.export"] * 4)
            self.assertEqual(sorted(p.relative_to(root / "out").as_posix()
                                    for p in (root / "out").rglob("*") if p.is_file()),
                             sorted(n for n, _ in export.EXPORTS))
            self.assertTrue(all(f["status"] == "PASS" and len(f["sha256"]) == 64
                                for f in manifest["files"].values()))

    def test_bad_summary_never_opens_cad_or_creates_output(self):
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            source, summary = root / "input.sc", root / "summary.json"
            source.write_bytes(b"unchanged")
            summary.write_text(json.dumps(correction_summary()), encoding="utf-8")
            with patch.object(export, "checked_client") as client, self.assertRaises(ValueError):
                export.run(source, summary, root / "out", root / "evidence")
            client.assert_not_called()
            self.assertFalse((root / "out").exists())
            manifest = json.loads((root / "evidence/manifest.json").read_text(encoding="utf-8"))
            self.assertEqual(manifest["status"], "FAIL")
            self.assertEqual(manifest["checks"]["input_unchanged"], "PASS")
            self.assertEqual(source.read_bytes(), b"unchanged")

    def test_exact_four_export_options_and_no_save_or_edits(self):
        self.assertEqual([name for name, _ in export.EXPORTS], [
            "CAD/mouse_assembly.step", "CAD/mouse_lower_chassis.step",
            "Manufacturing/mouse_lower_chassis.stl", "Manufacturing/mouse_parts.3mf",
        ])
        for name, options in export.EXPORTS:
            if name.endswith((".stl", ".3mf")):
                self.assertEqual(options["quality"], "standard")
                self.assertIs(options["lay_on_print_faces"], True)
        with patch.object(export, "SolidCraftMCPClient") as client:
            export.checked_client(Path("input.sc"))
            self.assertEqual(client.call_args.kwargs["allow_path"], "E:/")
            self.assertEqual(client.call_args.kwargs["param_check"], "strict")

    def test_incomplete_interference_blocks_every_export(self):
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            source, summary = root / "input.sc", root / "summary.json"
            source.write_bytes(b"unchanged")
            summary.write_text(json.dumps(correction_summary(export.sha256(source))), encoding="utf-8")
            names = [*export.PLASTICS, *(f"hardware_{i}" for i in range(19))]
            faces = {"faces": [dict(name="F1", plane_normal=[0., 0., -1.], point=[0., 0., 0.])]}

            def command(name, params):
                if name == "body.print_faces":
                    return dict(all_set=True, bodies=[dict(body=n, status="set", face="F1") for n in export.PLASTICS])
                if name == "inspect.interference":
                    self.assertEqual(params["exclude_pairs"], [])
                    self.assertIsNone(params["skip_within"])
                    return {**interference(), "budget_exceeded": True}
                self.fail(f"Unexpected mutation/export: {name}")

            with patch.object(export, "checked_client") as factory:
                client = factory.return_value.__enter__.return_value
                client.skill_reference.return_value = "reference"
                client.inspect_design.return_value = dict(timeline=[], bodies=[dict(name=n) for n in names])
                client.measure.return_value = measurement([body(n) for n in names])
                client.body_topology.return_value = copy.deepcopy(faces)
                client.call_command.side_effect = command
                with self.assertRaises(ValueError):
                    export.run(source, summary, root / "out", root / "evidence")
            self.assertFalse((root / "out").exists())
            manifest = json.loads((root / "evidence/manifest.json").read_text(encoding="utf-8"))
            self.assertEqual(manifest["status"], "FAIL")


if __name__ == "__main__":
    unittest.main()
