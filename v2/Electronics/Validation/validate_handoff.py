"""Validate supplied allocation arithmetic, pin bookkeeping and scope, not hardware."""

import argparse
import csv
import hashlib
import itertools
import json
import math
import re
import sys
from collections import Counter
from datetime import datetime, timezone
from pathlib import Path
from typing import Any


# Transcribed from Raytac Version L pp.14-17, not the proposed allocation CSV.
MODULE_GPIO_PAD = {
    "P0.00": 17, "P0.01": 18, "P0.02": 11, "P0.03": 9,
    "P0.04": 20, "P0.05": 21, "P0.06": 22, "P0.07": 23,
    "P0.08": 24, "P0.09": 52, "P0.10": 54, "P0.11": 27,
    "P0.12": 29, "P0.13": 37, "P0.14": 36, "P0.15": 39,
    "P0.16": 38, "P0.17": 41, "P0.18": 40, "P0.19": 42,
    "P0.20": 44, "P0.21": 43, "P0.22": 46, "P0.23": 45,
    "P0.24": 48, "P0.25": 49, "P0.26": 19, "P0.27": 16,
    "P0.28": 13, "P0.29": 10, "P0.30": 14, "P0.31": 12,
    "P1.00": 47, "P1.01": 61, "P1.02": 50, "P1.03": 60,
    "P1.04": 56, "P1.05": 59, "P1.06": 57, "P1.07": 58,
    "P1.08": 25, "P1.09": 26, "P1.10": 3, "P1.11": 4,
    "P1.12": 5, "P1.13": 6, "P1.14": 7, "P1.15": 8,
}
RESTRICTED_GPIO = {
    "P0.02", "P0.03", "P0.09", "P0.10", "P0.28", "P0.29", "P0.30", "P0.31",
    *(f"P1.{i:02}" for i in [1, 2, 3, 4, 5, 6, 7, 10, 11, 12, 13, 14, 15]),
}


def equivalent(actual: Any, expected: Any) -> bool:
    if isinstance(actual, (int, float)) and isinstance(expected, (int, float)):
        return math.isclose(actual, expected, rel_tol=1e-9, abs_tol=1e-9)
    if isinstance(actual, list) and isinstance(expected, list):
        return len(actual) == len(expected) and all(
            equivalent(a, b) for a, b in zip(actual, expected)
        )
    return bool(actual == expected)


def overlap(a: dict[str, Any], b: dict[str, Any]) -> float:
    return math.prod(
        max(0.0, min(a["max"][i], b["max"][i]) - max(a["min"][i], b["min"][i]))
        for i in range(3)
    )


def validate(electronics: Path, baseline: Path | None) -> dict[str, Any]:
    checks: list[dict[str, Any]] = []

    def check(name: str, actual: Any, expected: Any, units: str = "") -> None:
        checks.append({"name": name, "status": "PASS" if equivalent(actual, expected)
                       else "FAIL", "actual": actual, "expected": expected, "units": units})

    data = json.loads((electronics / "cad_envelopes.json").read_text(encoding="utf-8"))
    boxes = {b["id"]: b for b in data["boxes"]}
    check("unique allocation IDs", len(boxes), len(data["boxes"]))
    check("all boxes have positive XYZ extent", all(
        all(b["max"][i] > b["min"][i] for i in range(3)) for b in boxes.values()), True)
    check("provisional status", data["status"], "PROVISIONAL_KEEPOUTS_NOT_ROUTED_PARTS")
    for name, expected in {
        "main_pcb": [[-22, -18, 5], [22, 55, 6.6]],
        "battery": [[-13.5, -48, 10], [13.5, -12, 17]],
        "sensor": [[-5.45, -8.1, 6.6], [5.45, 8.1, 11.6]],
        "side_pcb_left": [[-24.6, -14, 13], [-23, 24, 25]],
        "side_pcb_right": [[23, -14, 13], [24.6, 24, 25]],
    }.items():
        check(f"parent datum: {name}", [boxes[name]["min"], boxes[name]["max"]], expected, "mm")
    for name, expected in {"main_pcb": [44, 73, 1.6], "battery": [27, 36, 7],
                           "radio_body_candidate": [10.5, 15.5, 2.05]}.items():
        box = boxes[name]
        check(f"dimensions: {name}", [box["max"][i] - box["min"][i] for i in range(3)],
              expected, "mm")
    radio = boxes["radio_body_candidate"]
    zone = data["possible_radio_zone"]
    check("module body inside possible radio zone", all(
        zone["min"][i] <= radio["min"][i] < radio["max"][i] <= zone["max"][i]
        for i in range(3)), True)
    board = boxes["main_pcb"]
    check("module body above allocated board XY", all(
        board["min"][i] <= radio["min"][i] < radio["max"][i] <= board["max"][i]
        for i in range(2)), True)
    check("radio inner X exceeds 6.5 mm guard", radio["min"][0] > 6.5, True)
    check("module-to-sensor X gap", radio["min"][0] - boxes["sensor"]["max"][0], 1.55, "mm")
    check("board-top to battery keepout gap", boxes["battery"]["min"][2] - board["max"][2],
          3.4, "mm")
    check("lens-bottom target only", data["lens_bottom_target_z"], 2.4, "mm")
    check("external LWH target only", data["external_target_LWH"], [124, 66, 40], "mm")
    controls = data["controls"]
    check("wheel center", controls["wheel"]["center"], [0, 41, 26], "mm")
    check("wheel OD and width", [controls["wheel"]["outer_diameter"],
                                controls["wheel"]["width"]], [20, 7.4], "mm")
    check("DPI center target only", controls["dpi"]["center_target"], [0, 15, 36], "mm")
    check("side controls: two per flank", [controls["side_caps"]["y_centers"],
          controls["side_caps"]["outer_x_targets"], controls["side_caps"]["z_center"]],
          [[-4, 14], [-32, 32], 20], "mm")
    check("wheel axle above board", controls["wheel"]["center"][2] - board["max"][2], 19.4, "mm")
    check("DPI target above board", controls["dpi"]["center_target"][2] - board["max"][2],
          29.4, "mm")
    intersections = []
    for a, b in itertools.combinations(boxes.values(), 2):
        volume = overlap(a, b)
        if volume > 1e-9:
            intersections.append({"pair": sorted([a["id"], b["id"]]), "aabb_mm3": volume})
    declared_pairs = sorted(sorted([p["a"], p["b"]]) for p in
                            data["known_conflicts"] + data["intentional_allocation_overlaps"])
    check("all 45 allocation-box pairs accounted for", sorted(
        pair["pair"] for pair in intersections), declared_pairs)
    check("declared RF exploration conflict volume (NOT clearance pass)",
          overlap(boxes["rf_exploration_halo"], boxes["sensor"]), 191.475, "mm^3")
    check("RF halo extends past right board edge", boxes["rf_exploration_halo"]["max"][0]
          - board["max"][0], 0.5, "mm")

    with (electronics / "pin_budget.csv").open(newline="", encoding="utf-8") as handle:
        pins = list(csv.DictReader(handle))
    gpio = [p["gpio"] for p in pins if p["gpio"]]
    check("application GPIO count", sum(p["group"] == "application" for p in pins), 35)
    check("reserved GPIO count", sum(p["group"] == "reserved" for p in pins), 3)
    check("unique allocated GPIO", len(set(gpio)), len(gpio))
    check("unique module pads", len({p["module_pad"] for p in pins}), len(pins))
    check("GPIO-to-module pad mapping", all(
        MODULE_GPIO_PAD.get(p["gpio"]) == int(p["module_pad"]) for p in pins if p["gpio"]), True)
    check("fast signals avoid restricted GPIO", [p["signal"] for p in pins if
          p["frequency_class"] == "fast" and p["gpio"] in RESTRICTED_GPIO], [])
    check("dedicated USB/SWD pad mapping", {p["signal"]: p["module_pad"] for p in pins
          if p["group"] == "dedicated"},
          {"SWDIO": "51", "SWDCLK": "53", "USB_DM": "34", "USB_DP": "35"})
    spare = sorted(set(MODULE_GPIO_PAD) - set(gpio))
    check("unassigned GPIO count (includes two NFC configurable pads)", len(spare), 10)

    charge_ma = [797 / (5900 * 1.01) * 1000, 890 / 5900 * 1000,
                 975 / (5900 * 0.99) * 1000]
    check("charge bound is below proposed 167 mA ceiling", charge_ma[2] <= 167, True)
    check("340 mAh qualification floor allows <=0.5C", charge_ma[2] <= 340 * 0.5, True)
    check("LP5018 nominal channel current", 105 * 0.7 / 14700 * 1000, 5, "mA")
    check("six RGB emitters nominal full-white LED current", 18 * 105 * 0.7 / 14700 * 1000,
          90, "mA")
    check("converter design-budget margin", 200 - (25 + 25 + 5 + 120), 25, "mA")

    missing_links = []
    documents = list(electronics.rglob("*.md")) + list(
        (electronics.parent / "Research").glob("wireless_sources.md"))
    for document in documents:
        for link in re.findall(r"\[[^\]]*\]\(([^)]+)\)", document.read_text(encoding="utf-8")):
            if "://" not in link and not link.startswith("#"):
                if not (document.parent / link.split("#")[0]).exists():
                    missing_links.append(f"{document.name}: {link}")
    check("local Markdown links exist (not external URL verification)", missing_links, [])

    canonical: dict[str, Any] = {"status": "NOT_RUN", "reason": "Supply --canonical-baseline"}
    if baseline is not None:
        original = {key.replace("\\", "/"): value for key, value in
                    json.loads(baseline.read_text(encoding="utf-8-sig")).items()}
        root = electronics.parents[1]
        current = {}
        for path in (root / "Electronics").rglob("*"):
            if path.is_file():
                with path.open("rb") as binary_handle:
                    current[path.relative_to(root).as_posix()] = hashlib.file_digest(
                        binary_handle, "sha256").hexdigest()
        changed = sorted(key for key in original.keys() & current.keys()
                         if original[key] != current[key])
        added = sorted(current.keys() - original.keys())
        removed = sorted(original.keys() - current.keys())
        check("canonical snapshot file contents unchanged", [changed, removed], [[], []])
        check("canonical directory membership unchanged",
              {"added_count": len(added), "removed_count": len(removed)},
              {"added_count": 0, "removed_count": 0})
        canonical = {"status": "PASS" if not changed + added + removed else "FAIL",
                     "files_checked": len(original), "baseline_path": str(baseline),
                     "baseline_content_status": "PASS" if not changed + removed else "FAIL",
                     "current_file_count": len(current), "changed": changed, "removed": removed,
                     "added_count": len(added), "added_path_sample": added[:5],
                     "additions_by_subdirectory": dict(sorted(Counter(
                         "/".join(path.split("/")[:3]) for path in added).items())),
                     "note": "Additions have not been edited/deleted or attributed by this task"}
    return {
        "generated_utc": datetime.now(timezone.utc).isoformat(),
        "status": "PASS" if all(c["status"] == "PASS" for c in checks) else "FAIL",
        "meaning": "bookkeeping/arithmetic pass only, NOT electronics or CAD qualification",
        "checks": checks, "allocation_intersections": intersections,
        "all_box_pairs_tested": math.comb(len(boxes), 2), "spare_gpio": spare,
        "charge_current_min_typ_max_ma": charge_ma, "canonical_electronics": canonical,
        "release_status": "BLOCKED",
        "open_engineering_gates": ["RF placement and antenna clearance", "sensor rights and optical stack",
                                   "cell/protection/temperature and USB suspend safety",
                                   "schematic/PCB/actuator fit", "embedded SDK builds and hardware tests"],
    }


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--canonical-baseline", type=Path)
    parser.add_argument("--output", type=Path, help="Optional JSON report")
    args = parser.parse_args()
    try:
        report = validate(Path(__file__).resolve().parents[1], args.canonical_baseline)
    except (OSError, ValueError, KeyError, TypeError) as error:
        print(f"Validation could not complete: {error}", file=sys.stderr)
        return 1
    if args.output is not None:
        args.output.write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    print(f"{report['status']}: {len(report['checks'])} handoff checks; "
          f"{report['all_box_pairs_tested']} allocation pairs; release BLOCKED")
    for check in report["checks"]:
        if check["status"] != "PASS":
            print(json.dumps(check))
    print(f"Canonical Electronics: {report['canonical_electronics']['status']}")
    return 0 if report["status"] == "PASS" else 1


if __name__ == "__main__":
    raise SystemExit(main())
