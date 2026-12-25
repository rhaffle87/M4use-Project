"""SolidCraft ECAD-MCAD 3D Integration & Verification Script for OpenSource-Mouse.

Imports the real KiCad 10.0.9 exported 3D STEP assemblies:
  - OpenSource-Mouse/Electronics/Manufacturing/STEP/mouse_pcb.step      (4-layer main PCB + 85 components)
  - OpenSource-Mouse/Electronics/Manufacturing/STEP/mouse_side_pcb.step (2-layer vertical side sub-PCB + 2x D2LS-21 + JST-SH)
into the SolidCraft parametric mechanical enclosure (`mouse_master.sc`), replacing the Stage 1
placeholder electronics bodies while keeping `battery_keepout` and all 8 mechanical parts + 6 PTFE skates.

Runs exact 3D interference & clearance verification across ALL mechanical-vs-ECAD pairs,
then an unscoped all-body interference check (reported separately if incomplete),
saves `CAD/mouse_integrated_ecad_mcad.sc` and JSON reports under `CAD/validation_data/`,
and renders `Renders/09_ecad_mcad_pcb_integration.png`.

Unintended overlaps or incomplete mechanical-vs-ECAD checks block saving. Incomplete
all-body coverage is retained in the reports, warned about, and exits with code 2.
"""

from __future__ import annotations

import json
import sys
import time
from pathlib import Path
from typing import Any

SCRIPT_DIR = Path(__file__).resolve().parent
CAD_DIR = SCRIPT_DIR.parent
PROJECT_DIR = CAD_DIR.parent
VAL_DIR = CAD_DIR / "validation_data"
RENDERS_DIR = PROJECT_DIR / "Renders"
STEP_DIR = PROJECT_DIR / "Electronics" / "Manufacturing" / "STEP"
BRAIN_DIR = Path(r"C:\Users\Rafli Alif\.gemini\antigravity\brain\c6a982fa-1173-4f57-aa97-d796d4911180")

MASTER_SC = CAD_DIR / "mouse_master.sc"
LOCK_FILE = CAD_DIR / ".~mouse_master.sc.lock"
INTEGRATED_SC = CAD_DIR / "mouse_integrated_ecad_mcad.sc"
MAIN_PCB_STEP = STEP_DIR / "mouse_pcb.step"
SIDE_PCB_STEP = STEP_DIR / "mouse_side_pcb.step"

sys.path.insert(0, str(SCRIPT_DIR))
from mcp_client import SolidCraftMCPClient  # noqa: E402

MECH_BODIES = [
    "lower_chassis",
    "upper_shell",
    "btn_left",
    "btn_right",
    "btn_side_back",
    "btn_side_fwd",
    "scroll_wheel",
    "scroll_cradle",
    "battery_keepout",
    "skate_fl",
    "skate_fr",
    "skate_rl",
    "skate_rr",
    "skate_heel",
    "skate_sensor",
]

EXCLUDE_PAIRS = [
    ["scroll_wheel", "CEN98_11mm", "intentional 1.74mm hex shaft engagement into encoder core"],
    ["scroll_wheel", "CEN98_11mm (2)", "intentional 1.74mm hex shaft engagement into encoder core"],
]


def ecad_body_names(
    bodies: list[dict[str, Any]], main_created: set[str], side_created: set[str]
) -> list[str]:
    """Require a complete, disjoint inventory; never filter copper, pads or vias."""
    names = [body["name"] for body in bodies]
    present = set(names)
    mechanical = set(MECH_BODIES)
    imported = main_created | side_created
    if len(present) != len(names):
        raise ValueError("Duplicate body names in the integrated inventory")
    if not main_created or not side_created:
        raise ValueError("Both KiCad imports must contain bodies")
    if main_created & side_created or imported & mechanical:
        raise ValueError("Mechanical/main/side body inventories must be disjoint")
    missing = (mechanical | imported) - present
    unclassified = present - mechanical - imported
    if missing or unclassified:
        raise ValueError(f"Incomplete body coverage: missing={sorted(missing)}, unclassified={sorted(unclassified)}")
    return [name for name in names if name in imported]


def expand_import_inventory(
    client: SolidCraftMCPClient, bodies: list[dict[str, Any]],
    main_created: set[str], side_created: set[str],
) -> tuple[set[str], set[str]]:
    """Resolve placed copies by feature provenance, never by a name suffix."""
    main_world, side_world = set(main_created), set(side_created)
    known = set(MECH_BODIES) | main_world | side_world
    for body in bodies:
        name = body["name"]
        if name in known:
            continue
        records = client.call_command("model.body_features", {"body": name}).get("bodies", [])
        if len(records) != 1:
            raise ValueError(f"Missing unique import provenance for {name}")
        features = {feature["name"] for feature in records[0]["features"]}
        imports = features & {"KiCad_Main_PCB", "KiCad_Side_PCB"}
        if len(imports) != 1:
            raise ValueError(f"Unclassified or ambiguous import provenance for {name}: {features}")
        (main_world if "KiCad_Main_PCB" in imports else side_world).add(name)
    ecad_body_names(bodies, main_world, side_world)
    return main_world, side_world


def assess_check(
    report: dict[str, Any], *, expected_bodies: int, clearance: bool = False
) -> dict[str, Any]:
    """A zero overlap count is not a pass unless coverage is demonstrably complete."""
    reasons = []
    count_key = "bodies" if clearance else "checked"
    if report.get(count_key) != expected_bodies:
        reasons.append(f"{count_key}={report.get(count_key)!r}; expected {expected_bodies}")
    result_key = "overlaps" if clearance else "interferences"
    for key in (result_key, "unchecked") + (("near",) if clearance else ()):
        if not isinstance(report.get(key), list):
            reasons.append(f"missing or invalid {key}")
    if report.get("unchecked"):
        reasons.append(f"unchecked={len(report['unchecked'])}")
    for key in ("unchecked_count", "pairs_not_checked", "skipped_pairs", "budget_exceeded", "truncated"):
        if report.get(key):
            reasons.append(f"{key}={report[key]}")
    overlaps = report.get(result_key, [])
    if not isinstance(overlaps, list):
        overlaps = []
    if not clearance and ("count" not in report or report["count"] != len(overlaps)):
        reasons.append("missing or inconsistent overlap count")
    allowed_pairs = {frozenset((a, b)) for a, b, _ in EXCLUDE_PAIRS}
    unintended = [
        overlap for overlap in overlaps
        if clearance or not str(overlap.get("intent", "")).startswith("intended: ")
        or frozenset((overlap.get("a"), overlap.get("b"))) not in allowed_pairs
    ]
    # Clearance moves declared contacts out of overlaps; no other hidden contact is approved.
    unintended.extend(
        contact for contact in report.get("intended", [])
        if frozenset((contact.get("a"), contact.get("b"))) not in allowed_pairs
    )
    complete = not reasons
    return {
        "complete": complete,
        "passed": complete and not unintended,
        "expected_source_bodies": expected_bodies,
        "incomplete_reasons": reasons,
        "unintended_overlap_count": len(unintended),
    }


def record_check(
    client: SolidCraftMCPClient,
    command: str,
    params: dict[str, Any],
    path: Path,
    *,
    scope: str,
    expected_bodies: int,
) -> dict[str, Any]:
    print(f"\n[CHECK] {scope}: {command}...")
    report = client.call_command(command, params)
    verification = assess_check(report, expected_bodies=expected_bodies, clearance=command == "inspect.clearance")
    verification.update(scope=scope, request=params)
    report["verification"] = verification
    path.write_text(json.dumps(report, indent=2), encoding="utf-8")
    status = "FAIL" if verification["unintended_overlap_count"] else "PASS" if verification["passed"] else "INCOMPLETE"
    print(f"  [{status}] {scope}: unintended_overlaps={verification['unintended_overlap_count']}; report={path.name}")
    for reason in verification["incomplete_reasons"]:
        print(f"    ! {reason}")
    for overlap in report.get("interferences", report.get("overlaps", [])):
        print(f"    overlap: {overlap.get('a')} <-> {overlap.get('b')}, volume={overlap.get('volume_mm3')} mm3, intent={overlap.get('intent', 'unintended')}")
    return verification


def verify_fit(client: SolidCraftMCPClient, ecad_bodies: list[str], report_dir: Path) -> bool:
    """Check every mechanical-vs-ECAD pair without conflating it with all pairs."""
    print(f"  Coverage: {len(MECH_BODIES)} mechanical vs {len(ecad_bodies)} ECAD bodies (including copper/pads/vias).")
    scoped_params = {"bodies": MECH_BODIES, "against": ecad_bodies, "skip_within": None}
    inter = record_check(
        client, "inspect.interference",
        {**scoped_params, "exclude_pairs": EXCLUDE_PAIRS, "budget_s": 600},
        report_dir / "ecad_mcad_interference.json",
        scope="mechanical_vs_ecad", expected_bodies=len(MECH_BODIES),
    )
    # Clearance has no exclude_pairs argument; the reasoned interference call
    # above declares these two contacts for this session, reported as intended.
    clearance = record_check(
        client, "inspect.clearance", {**scoped_params, "clearance": 1.0},
        report_dir / "ecad_mcad_clearance.json",
        scope="mechanical_vs_ecad_clearance_probe", expected_bodies=len(MECH_BODIES),
    )
    # Keep the normal 240 s all-body budget. An incomplete result is not repaired
    # by the scoped pass: ECAD-vs-ECAD and mechanical-vs-mechanical remain separate.
    full = record_check(
        client, "inspect.interference", {"exclude_pairs": EXCLUDE_PAIRS},
        report_dir / "ecad_mcad_interference_all_bodies.json",
        scope="all_body_pairs", expected_bodies=len(MECH_BODIES) + len(ecad_bodies),
    )
    if not inter["passed"] or not clearance["passed"] or full["unintended_overlap_count"]:
        raise RuntimeError("Fit verification failed; integrated design was not saved. See validation reports.")
    if not full["passed"]:
        print("  [INCOMPLETE] Only mechanical-vs-ECAD is verified; all-body pairs are NOT cleared. Full unchecked pairs are retained in the report.")
    return full["passed"]


def get_readable_master_sc() -> Path:
    if LOCK_FILE.exists():
        tmp = SCRIPT_DIR / "_ecad_base_copy.sc"
        tmp.write_bytes(MASTER_SC.read_bytes())
        return tmp
    return MASTER_SC


def render_raytrace(
    client: SolidCraftMCPClient,
    out_path: Path,
    camera: dict[str, Any],
    width: int = 1024,
    height: int = 768,
    samples: int = 1,
    exposure_ev: float = 0.55,
    copy_to_brain: bool = False,
) -> None:
    out_path.parent.mkdir(parents=True, exist_ok=True)
    client.call_command("render.output.size", {"width": width, "height": height})
    client.call_command("render.camera.set", {"camera": camera})
    t0 = time.time()
    r = client.call_command(
        "render.start",
        {
            "integrator": "raytrace",
            "raytrace": {"primary_samples": samples, "denoise": True, "exposure_ev": exposure_ev},
        },
    )
    job = r.get("job") if isinstance(r, dict) else None
    for _ in range(600):
        st = client.call_command("render.status", {})
        q = st.get("queue", {}) if isinstance(st, dict) else {}
        if q.get("running", 0) == 0 and q.get("waiting", 0) == 0:
            if q.get("error"):
                raise RuntimeError(f"Raytrace render error: {q['error']}")
            break
        time.sleep(0.25)
    exp_args: dict[str, Any] = {"path": str(out_path), "overwrite": True}
    if job:
        exp_args["job"] = job
    client.call_command("render.export", exp_args)
    dt = time.time() - t0
    print(f"  [RENDER] {out_path.name} ({width}x{height}, {samples} spp) -> {out_path.stat().st_size:,} bytes in {dt:.1f}s")
    if copy_to_brain:
        BRAIN_DIR.mkdir(parents=True, exist_ok=True)
        (BRAIN_DIR / out_path.name).write_bytes(out_path.read_bytes())


def main() -> int:
    t0 = time.time()
    VAL_DIR.mkdir(parents=True, exist_ok=True)
    src_sc = get_readable_master_sc()

    print("[ECAD-MCAD] Opening SolidCraft mechanical enclosure & replacing placeholder PCB with KiCad 10 STEP...")
    with SolidCraftMCPClient(headless=True, in_file=str(src_sc)) as c:
        # 1. Remove the 12 Stage 1 placeholder electronics bodies cleanly (leaving battery_keepout untouched!)
        placeholder_bodies = [
            "pcb_main", "sensor_pmw3360", "lens_lm19_lsi", "switch_left", "switch_right",
            "scroll_encoder", "switch_middle", "mcu_rp2040", "usb_c_port",
            "pcb_side_carrier", "switch_side_back", "switch_side_fwd",
        ]
        c.call_command("solid.remove", {"bodies": placeholder_bodies, "name": "Remove_Placeholder_Electronics"})
        print("  [OK] 12 placeholder electronics bodies removed; battery_keepout & enclosure intact.")

        # 2. Insert REAL KiCad 10 Main PCB STEP (local Z=0 is the substrate underside; +5.00 mm translation unchanged).
        print(f"  Importing {MAIN_PCB_STEP.name} (19.6 MB)...")
        t_imp = time.time()
        main_matrix = [
            [1.0, 0.0, 0.0, 0.0],
            [0.0, 1.0, 0.0, 0.0],
            [0.0, 0.0, 1.0, 5.0],
            [0.0, 0.0, 0.0, 1.0],
        ]
        ins_main = c.call_command(
            "file.insert_step",
            {
                "path": str(MAIN_PCB_STEP),
                "name": "KiCad_Main_PCB",
                "link": False,
                "matrix": main_matrix,
            },
        )
        main_created = set(ins_main.get("created_bodies", []))
        print(f"  [OK] KiCad_Main_PCB imported ({len(main_created)} bodies) in {time.time() - t_imp:.1f}s")

        # 3. Insert REAL KiCad 10 Side Sub-PCB STEP (vertical YZ plane, F.Cu facing -X thumb caps, B.Cu J1 facing +X inward)
        side_matrix = [
            [0.0,  0.0, -1.0, -19.65],  # world X = -local_Z - 19.65
            [1.0,  0.0,  0.0,   2.00],  # world Y = +local_X + 2.00
            [0.0, -1.0,  0.0,  21.50],  # world Z = -local_Y + 21.50
            [0.0,  0.0,  0.0,   1.00],
        ]
        print(f"  Importing {SIDE_PCB_STEP.name}...")
        ins_side = c.call_command(
            "file.insert_step",
            {
                "path": str(SIDE_PCB_STEP),
                "name": "KiCad_Side_PCB",
                "link": False,
                "matrix": side_matrix,
            },
        )
        side_created = set(ins_side.get("created_bodies", []))
        print(f"  [OK] KiCad_Side_PCB imported ({len(side_created)} bodies) & oriented vertically.")

        # 4. Measure & audit alignment of imported ECAD assemblies against mechanical datums!
        m_all = c.measure(summary=True)
        bodies = m_all.get("bodies", [])
        main_definition_count, side_definition_count = len(main_created), len(side_created)
        main_created, side_created = expand_import_inventory(c, bodies, main_created, side_created)
        ecad_bodies = ecad_body_names(bodies, main_created, side_created)
        main_bodies = [b for b in bodies if b["name"] in main_created]
        side_bodies = [b for b in bodies if b["name"] in side_created]

        def bbox_union(blist: list[dict[str, Any]]) -> dict[str, list[float]]:
            if not blist:
                return {"min": [0, 0, 0], "max": [0, 0, 0]}
            return {
                "min": [round(min(b["bbox"]["min"][i] for b in blist), 3) for i in range(3)],
                "max": [round(max(b["bbox"]["max"][i] for b in blist), 3) for i in range(3)],
            }

        # Extract key datum bodies for exact verification
        key_datums: dict[str, Any] = {}
        for kprefix in ("mouse_electronics_PCB", "PMW3360", "D2FC", "CEN98", "CMI627301D07", "USB_C_Receptacle", "QFN-56", "mouse_side_pcb_PCB", "D2LS-21", "JST_SH_SM04B"):
            matches = [b for b in bodies if kprefix in b["name"]]
            if matches:
                key_datums[kprefix] = {"count": len(matches), "bbox": bbox_union(matches)}

        alignment = {
            "total_integrated_bodies": len(bodies),
            "mechanical_and_keepout_count": len(MECH_BODIES),
            "mechanical_body_names": MECH_BODIES,
            "ecad_bodies_checked": len(ecad_bodies),
            "ecad_body_names": ecad_bodies,
            "ecad_bodies_omitted_from_checks": [],
            "kicad_main_pcb_bodies": len(main_bodies),
            "kicad_side_pcb_bodies": len(side_bodies),
            "kicad_main_unique_definitions": main_definition_count,
            "kicad_side_unique_definitions": side_definition_count,
            "inventory_basis": "World bodies, including placed copies resolved by model.body_features import provenance",
            "kicad_main_pcb_world_bbox": bbox_union(main_bodies),
            "kicad_side_pcb_world_bbox": bbox_union(side_bodies),
            "key_component_world_bboxes": key_datums,
            "transforms_applied": {
                "KiCad_Main_PCB": {"matrix_row_major": main_matrix, "note": "KiCad STEP local Z=0 is the substrate underside, not the bottom copper underside; unchanged +5.00 mm translation gives measured substrate Z=[5.0000, 6.5208] mm, 59 bottom copper bodies at Z=[4.9650, 5.0000] mm, and 118 top copper bodies at Z=[6.5208, 6.5558] mm (CAD/validation_data/standoff_integrated_2026-12-22/before.json). Measured LM19-LSI bottom Z=2.4058 mm versus nominal 2.4000 mm."},
                "KiCad_Side_PCB": {"matrix_row_major": side_matrix, "note": "Maps local (+X,+Y,+Z)->world (+Y,-Z,-X) at [-19.65, +2.00, 21.50]"},
            },
        }
        (VAL_DIR / "ecad_mcad_alignment.json").write_text(json.dumps(alignment, indent=2), encoding="utf-8")
        print("  Main PCB world bbox:", alignment["kicad_main_pcb_world_bbox"])
        print("  Side PCB world bbox:", alignment["kicad_side_pcb_world_bbox"])
        for k, v in key_datums.items():
            print(f"    {k:22s}: {v['bbox']}")

        # Copper/pad/via geometry is checked in full; this subset is ONLY for rendering.
        copper_slivers = [
            b for b in bodies
            if (b["name"] in main_created or b["name"] in side_created)
            and any(skip in b["name"] for skip in ("_copper", "_pad", "_via"))
        ]
        alignment["copper_pad_via_slivers_count"] = len(copper_slivers)
        alignment["copper_slivers_main_bbox"] = bbox_union([b for b in copper_slivers if b["name"] in main_created])
        alignment["copper_slivers_side_bbox"] = bbox_union([b for b in copper_slivers if b["name"] in side_created])
        (VAL_DIR / "ecad_mcad_alignment.json").write_text(json.dumps(alignment, indent=2), encoding="utf-8")

        # 5-6. Complete scoped fit and clearance probes, then the mandatory all-body check.
        all_pairs_complete = verify_fit(c, ecad_bodies, VAL_DIR)

        # 7. Save integrated SolidCraft assembly
        print(f"\n[SAVE] Saving {INTEGRATED_SC}...")
        c.call_command("file.save", {"path": str(INTEGRATED_SC)})
        print(f"  [OK] Saved {INTEGRATED_SC.name} ({INTEGRATED_SC.stat().st_size:,} bytes)")

        # 8. Render 09_ecad_mcad_pcb_integration.png (real KiCad 4L PCB + 85 components + side PCB seated inside Lower_Chassis!)
        print("\n[RENDER 09] Rendering 09_ecad_mcad_pcb_integration.png (real KiCad 10 PCB inside SolidCraft enclosure)...")
        # Remove joints & tiny copper/via slivers in memory ONLY (mouse_integrated_ecad_mcad.sc already saved intact!)
        # so the raytracer stays well below the 262,144-triangle compact CPU admission cap while showing every real 3D component!
        jlist2 = c.call_command("joint.list", {})
        for j in jlist2.get("joints", []):
            jname = j.get("name") or j.get("id")
            if jname:
                try:
                    c.call_command("joint.delete", {"joint": jname})
                except Exception as exc:
                    raise RuntimeError(f"Render joint deletion failed: {jname}") from exc
        sliver_names = [b["name"] for b in copper_slivers]
        if sliver_names:
            c.call_command("solid.remove", {"bodies": sliver_names, "name": "Hide_Copper_Slivers_For_Raytrace"})
        c.batch(
            [
                {"command": "occurrence.move", "params": {"occurrence": "Upper_Shell:1", "translate": [0.0, 0.0, 600.0]}},
                {"command": "occurrence.move", "params": {"occurrence": "Main_Buttons:1", "translate": [0.0, 0.0, 600.0]}},
                {
                    "command": "appearance.assign",
                    "params": {
                        "bodies": ["battery_keepout"],
                        "color": "#2b86e3",
                        "opacity": 1.0,
                        "pbr": {"metallic": 0.20, "roughness": 0.38, "dielectric_ior": 1.50},
                    },
                },
            ],
            report=False,
        )
        # The exploded/render-only geometry differs from the saved assembly.
        render_check = record_check(
            c, "inspect.interference", {"exclude_pairs": EXCLUDE_PAIRS}, VAL_DIR / "ecad_mcad_interference_render.json",
            scope="render_all_body_pairs", expected_bodies=len(bodies) - len(sliver_names),
        )
        if render_check["unintended_overlap_count"]:
            raise RuntimeError("Render geometry has unintended overlaps; see ecad_mcad_interference_render.json")
        all_pairs_complete = all_pairs_complete and render_check["passed"]
        render_raytrace(
            c,
            RENDERS_DIR / "09_ecad_mcad_pcb_integration.png",
            camera={"target": [-2.0, 6.0, 14.0], "distance": 162.0, "yaw": 2.25, "pitch": 0.60, "fov": 0.54},
            samples=1,
            exposure_ev=0.55,
            copy_to_brain=True,
        )

    # Clean up temp copy if created
    tmp = SCRIPT_DIR / "_ecad_base_copy.sc"
    if tmp.exists():
        tmp.unlink()
    if not all_pairs_complete:
        print(f"\n[INCOMPLETE] Integration saved/rendered in {time.time() - t0:.1f}s, but all-body interference coverage is incomplete. See ecad_mcad_interference_all_bodies.json and ecad_mcad_interference_render.json; no all-pairs pass is claimed.")
        return 2
    print(f"\n[DONE] ECAD-MCAD integration and all-body interference checks passed in {time.time() - t0:.1f}s!")
    return 0


if __name__ == "__main__":
    sys.exit(main())
