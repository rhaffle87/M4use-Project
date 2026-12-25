"""Render a hash-matched, scoped-validated integration without saving model edits."""

from __future__ import annotations

import argparse
import hashlib
import json
from pathlib import Path

from correct_pcb_standoffs import ENGAGEMENTS, clear, complete
from integrate_ecad_mcad import assess_check
from mcp_client import SolidCraftMCPClient


def digest(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def require_validated_input(source: Path, summary_path: Path) -> dict:
    summary = json.loads(summary_path.read_text(encoding="utf-8"))
    if digest(source) != summary["output_sha256"] or summary["mechanical_ecad_status"] != "PASS_SCOPED":
        raise ValueError("Input must match the completed scoped validation summary")
    for filename in ("interference_mechanical_ecad.json", "interference_mechanical.json"):
        report = json.loads((summary_path.parent / filename).read_text(encoding="utf-8"))
        if not clear(report):
            raise ValueError(f"Incomplete or colliding scope: {filename}")
    return summary


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--input", type=Path, required=True)
    parser.add_argument("--validation-summary", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--evidence", type=Path, required=True)
    args = parser.parse_args()
    summary = require_validated_input(args.input, args.validation_summary)
    if args.output.exists() or args.evidence.exists():
        raise ValueError("Output and evidence paths must be new")
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.evidence.mkdir(parents=True)

    def record(name: str, data: dict) -> None:
        (args.evidence / name).write_text(json.dumps(data, indent=2) + "\n", encoding="utf-8")

    with SolidCraftMCPClient(headless=True, in_file=str(args.input), allow_path="E:/", param_check="strict") as c:
        design = c.inspect_design(measure=False, sketches=False)
        if len(design["bodies"]) != 829 or any(f.get("error") for f in design["timeline"]):
            raise ValueError("Expected healthy 829-body integrated design")
        print("Hiding shell, main buttons and battery keepout for an open-top view; no geometry is deleted or moved.", flush=True)
        display = c.call_command("browser.visibility", {
            "items": ["upper_shell", "btn_left", "btn_right", "battery_keepout"], "visible": False,
        }, delta=True)
        record("display_change.json", display)
        print("Running the full all-body check before capture; incomplete coverage remains explicit.", flush=True)
        interference = c.call_command("inspect.interference", {"exclude_pairs": ENGAGEMENTS, "budget_s": 90})
        verdict = assess_check(interference, expected_bodies=829)
        record("interference_all.json", interference)
        if verdict["unintended_overlap_count"]:
            raise ValueError("Render blocked by an unintended overlap")
        camera = {"target": [-2.0, 6.0, 14.0], "distance": 162.0, "yaw": 2.25, "pitch": 0.60, "fov": 0.54}
        c.screenshot(camera=camera, width=1280, height=960, source="model", save_path=args.output)
        if not args.output.is_file() or args.output.read_bytes()[:8] != b"\x89PNG\r\n\x1a\n":
            raise ValueError("Screenshot did not produce a PNG")
    if digest(args.input) != summary["output_sha256"]:
        raise ValueError("Input changed during render")
    record("summary.json", {
        "input": str(args.input), "input_sha256": summary["output_sha256"],
        "validation_summary": str(args.validation_summary), "output": str(args.output),
        "output_sha256": digest(args.output), "bytes": args.output.stat().st_size,
        "renderer": "SolidCraft model screenshot, raster; not a physical-fit check",
        "camera": camera, "dimensions_px": [1280, 960], "geometry_removed_or_moved": [],
        "hidden_for_view_only": ["upper_shell", "btn_left", "btn_right", "battery_keepout"],
        "copper_pad_via_geometry_retained": True,
        "full_interference_status": "PASS" if complete(interference) else "INCOMPLETE_SEE_REPORT",
        "scoped_interference_status": "PASS_SOURCE_HASH_MATCHED",
        "model_saved": False,
    })
    print(f"Captured {args.output}; all-pairs complete={complete(interference)}", flush=True)


if __name__ == "__main__":
    main()
