"""Edit the existing mouse's eight support features, check, and save a staged copy.

Never overwrites an input or an existing output. Reports are written as each check
finishes so a failed or interrupted analysis cannot look like a completed check.
"""

from __future__ import annotations

import argparse
import hashlib
import json
import math
from pathlib import Path

from mcp_client import SolidCraftMCPClient

MECHANICAL = [
    "lower_chassis", "upper_shell", "btn_left", "btn_right", "btn_side_back",
    "btn_side_fwd", "scroll_wheel", "scroll_cradle", "battery_keepout",
    "skate_fl", "skate_fr", "skate_rl", "skate_rr", "skate_heel", "skate_sensor",
]
CENTERS = [(-19.5, -26.5), (19.5, -26.5), (-19.5, 23.5), (19.5, 23.5)]
PARAMETERS = [
    ("pcb_bottom_copper_thickness", "0.035 mm",
     "Imported B.Cu below substrate datum; solder mask and tolerance not modeled"),
    ("pcb_standoff_top_z", "pcb_bottom_z - pcb_bottom_copper_thickness",
     "Support contact plane; preserves PCB and lens datums"),
]
ENGAGEMENTS = [
    ["scroll_wheel", "CEN98_11mm", "intentional 1.74 mm hex shaft engagement"],
    ["scroll_wheel", "CEN98_11mm (2)", "intentional 1.74 mm hex shaft engagement"],
]


def require(condition: object, message: object) -> None:
    if not condition:
        raise ValueError(str(message))


def complete(report: dict) -> bool:
    required = ("count", "interferences", "unchecked", "pairs_not_checked", "budget_exceeded", "truncated")
    return (all(key in report for key in required)
            and isinstance(report["interferences"], list)
            and isinstance(report["unchecked"], list)
            and report["count"] == len(report["interferences"])
            and not any(report.get(key) for key in (
                "unchecked", "pairs_not_checked", "budget_exceeded", "truncated", "skipped_pairs")))


def clear(report: dict) -> bool:
    return complete(report) and report["count"] == 0


def write(path: Path, data: dict) -> None:
    path.write_text(json.dumps(data, indent=2) + "\n", encoding="utf-8")


def correction_commands(missing_parameters: list[tuple[str, str, str]]) -> list[dict]:
    commands = [
        {"command": "parameters.add", "params": dict(name=name, expression=expression, comment=comment)}
        for name, expression, comment in missing_parameters
    ]
    for i, (x, y) in enumerate(CENTERS, 1):
        commands.extend([
            {"command": "timeline.edit", "params": {"feature": f"LC_PCB_M{i}_Standoff", "set": {
                "height": "pcb_standoff_top_z - base_floor_top_z + 0.5 mm"}}},
            {"command": "timeline.edit", "params": {"feature": f"LC_PCB_M{i}_Pilot", "set": {
                "base": [x, y, "pcb_standoff_top_z - 2.8 mm"]}}},
        ])
    return commands


def check_holes(holes: dict, z: float) -> list[dict]:
    require(not holes.get("unchecked"), holes)
    pilots = [h for h in holes["holes"] if abs(h["diameter"] - 1.75) < 1e-6]
    require(len(pilots) == 4, f"Expected four pilot holes: {pilots}")
    for x, y in CENTERS:
        matches = [h for h in pilots if abs(h["center"][0] - x) < 1e-6 and abs(h["center"][1] - y) < 1e-6]
        require(len(matches) == 1, f"Expected one pilot at {(x, y)}: {matches}")
        h = matches[0]
        require(abs(h["center"][2] - z) < 1e-6 and abs(h["depth"] - 2.8) < 1e-6 and not h["through"], h)
    return pilots


def changed_bodies(before: dict, after: dict) -> list[str]:
    """Ignore machine-epsilon bbox noise, not geometric or topology changes."""
    old = {b["name"]: b for b in before["bodies"]}
    current = {b["name"]: b for b in after["bodies"]}
    require(len(old) == len(before["bodies"]) and len(current) == len(after["bodies"]), "Duplicate body names")
    require(old.keys() == current.keys(), "Body inventory changed")

    def values(body: dict) -> list[float]:
        return [body["volume_mm3"], *body["center_of_mass"], *body["bbox"]["min"], *body["bbox"]["max"]]

    changed = []
    for name, body in current.items():
        previous = old[name]
        geometric_change = any(not math.isclose(a, b, abs_tol=1e-8, rel_tol=1e-12)
                               for a, b in zip(values(previous), values(body), strict=True))
        if geometric_change or any(body[k] != previous[k] for k in ("faces", "closed")):
            changed.append(name)
    return changed


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--input", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--evidence", type=Path, required=True)
    parser.add_argument("--integrated", action="store_true")
    args = parser.parse_args()
    require(args.input.is_file() and not args.output.exists(), "Need existing input and new staged output")
    require(not args.evidence.exists(), "Use a new evidence directory")
    args.evidence.mkdir(parents=True)
    original_hash = hashlib.sha256(args.input.read_bytes()).hexdigest()
    with SolidCraftMCPClient(headless=True, in_file=str(args.input), allow_path="E:/", param_check="strict") as c:
        design = c.inspect_design(measure=False, sketches=False)
        require(not [f for f in design["timeline"] if f.get("error")], "Input already has failing features")
        names = [b["name"] for b in design["bodies"]]
        require(len(names) == (829 if args.integrated else 27), f"Unexpected body count: {len(names)}")
        params = {p["name"]: p for p in design["params"]}
        require(params["pcb_bottom_z"]["value"] == 5 and params["lens_z_height"]["value"] == 2.4,
                "Input PCB/lens datums changed")
        before = c.measure(summary=False)
        write(args.evidence / "before.json", before)
        for i, xy in enumerate(CENTERS, 1):
            for suffix, operation in (("Standoff", "join"), ("Pilot", "cut")):
                feature = c.call_command("timeline.inspect", {"feature": f"LC_PCB_M{i}_{suffix}"})
                definition = feature["definition"]
                require(definition["base"][:2] == list(xy) and definition["operation"] == operation, feature)
        print("Editing four support heights and four pilot bases; only lower_chassis should change.", flush=True)
        # This fixed transaction avoids run_script's 120-second whole-program deadline.
        # Lowering the support annuli and pilot floors removes four full disk-slices.
        expected_volume = before["total"]["volume_mm3"] - 4 * math.pi * 2.75 ** 2 * 0.035
        result = c.call_tool("batch", {
            "commands": correction_commands([p for p in PARAMETERS if p[0] not in params]),
            "report": True, "verbose": False,
            "expect": {"bodies": len(names), "volume_mm3": expected_volume, "tol": 1e-7},
        })
        write(args.evidence / "edits.json", result)
        require(not result.get("error"), result)
        after = c.measure(summary=False)
        write(args.evidence / "after.json", after)
        changed = changed_bodies(before, after)
        require(changed == ["lower_chassis"], f"Unexpected changed bodies: {changed}")
        holes = c.call_command("inspect.holes", {"body": "lower_chassis"})
        check_holes(holes, 4.965)
        write(args.evidence / "holes.json", holes)
        write(args.evidence / "cylinders.json", c.body_topology("lower_chassis", faces="cylinders"))
        print("Testing copper 0.035 -> 0.070 mm: support tops should move 4.965 -> 4.930 mm, then restore.", flush=True)
        variants = {}
        for value, expected_z in (("0.070 mm", 4.93), ("0.035 mm", 4.965)):
            update = c.call_tool("batch", {"commands": [
                {"command": "set_parameter", "params": {"name": "pcb_bottom_copper_thickness", "expression": value}},
                {"command": "measure", "params": {"body": "lower_chassis"}},
            ], "coalesce_parameters": True, "report": True, "verbose": False})
            require(not update.get("failing") and not update.get("failed"), update)
            variant_holes = c.call_command("inspect.holes", {"body": "lower_chassis"})
            check_holes(variant_holes, expected_z)
            variants[value] = {"update": update, "holes": variant_holes}
        write(args.evidence / "parameter_roundtrip.json", variants)
        final = c.inspect_design(measure=False, sketches=False)
        write(args.evidence / "timeline.json", final)
        require(not [f for f in final["timeline"] if f.get("error")], "Correction has failing features")
        final_params = {p["name"]: p for p in final["params"]}
        require(final_params["pcb_bottom_z"]["value"] == 5 and final_params["lens_z_height"]["value"] == 2.4,
                "Correction changed PCB/lens datums")
        print("Running full interference; an incomplete result will remain explicitly incomplete.", flush=True)
        full = c.call_command("inspect.interference", {"budget_s": 120 if args.integrated else 240,
                                                       "exclude_pairs": ENGAGEMENTS if args.integrated else []})
        write(args.evidence / "interference_all.json", full)
        print(json.dumps({"scope": "all_bodies", "complete": complete(full), "count": full.get("count"), "unchecked": len(full.get("unchecked", []))}), flush=True)
        if args.integrated:
            ecad = [n for n in names if n not in MECHANICAL]
            print(f"Checking all {len(MECHANICAL)} mechanical bodies against all {len(ecad)} ECAD bodies, including copper.", flush=True)
            scoped = c.call_command("inspect.interference", {"bodies": MECHANICAL, "against": ecad,
                "skip_within": "occurrence", "exclude_pairs": ENGAGEMENTS, "budget_s": 900})
            write(args.evidence / "interference_mechanical_ecad.json", scoped)
            require(clear(scoped), "Mechanical/ECAD collision check did not pass; output not saved")
            mechanical = c.call_command("inspect.interference", {"bodies": MECHANICAL, "budget_s": 240})
            write(args.evidence / "interference_mechanical.json", mechanical)
            require(clear(mechanical), "Mechanical self-check did not pass; output not saved")
        else:
            require(clear(full), "Master interference did not pass; output not saved")
        require(hashlib.sha256(args.input.read_bytes()).hexdigest() == original_hash, "Input changed during run")
        c.call_command("file.save", {"path": str(args.output)})
        write(args.evidence / "summary.json", {
            "input": str(args.input), "input_sha256": original_hash, "output": str(args.output),
            "output_sha256": hashlib.sha256(args.output.read_bytes()).hexdigest(),
            "changed_bodies": changed, "body_count": len(names), "support_top_z_mm": 4.965,
            "pilot_count": 4, "pilot_diameter_mm": 1.75, "pilot_depth_mm": 2.8,
            "derived_rear_pilot_floor_over_skate_recess_mm": 1.365,
            "derived_front_pilot_floor_over_flat_base_mm": 1.665,
            "pilot_floor_basis": "pilot floor Z=2.165 minus rear skate recess Z=0.800 or front flat exterior Z=0.500; not a global thickness pass",
            "nominal_pilot_radial_wall_mm": 1.875,
            "pcb_bottom_z_mm": 5.0, "lens_target_z_mm": 2.4,
            "all_body_interference_status": "PASS" if clear(full) else "NOT_CLEARED_SEE_REPORT",
            "mechanical_ecad_status": "PASS_SCOPED" if args.integrated else "NOT_APPLICABLE",
            "physical_contact_and_print_tolerance": "NOT_TESTED; no solder mask in STEP",
        })
        print(f"Saved checked staged copy: {args.output}", flush=True)


if __name__ == "__main__":
    main()
