"""SolidCraft ECAD-MCAD 3D Integration & Verification Script for OpenSource-Mouse V2 (Split-Arc Nocturne).

Imports all three real KiCad 10.0.9 exported 3D STEP assemblies:
  - v2/Electronics/Manufacturing/STEP/mouse_v2_pcb.step        (4-layer main PCB + 116 components)
  - v2/Electronics/Manufacturing/STEP/mouse_v2_side_left.step  (2-layer vertical left side PCB + 2x D2LS-21 + JST-SH)
  - v2/Electronics/Manufacturing/STEP/mouse_v2_side_right.step (2-layer vertical right side PCB + 2x D2LS-21 + JST-SH)
into `v2/CAD/mouse_v2_master.sc`, replacing the 17 placeholder main/side electronics bodies
while preserving all 21 mechanical bodies (incl. battery_keepout, 3 diffusers, 6 skates) plus
the 2 off-board elevated wheel carrier electronics (`scroll_encoder`, `switch_middle`).

Runs strict zero-exclusion mechanical-vs-ECAD interference & clearance checks across ALL
imported bodies (including copper, pads, vias), verifies RF antenna keepout clearance,
saves `v2/CAD/mouse_v2_integrated_ecad_mcad.sc` + validation JSONs if and only if 0 unintended
overlaps and 0 unchecked pairs, and renders `v2/Renders/09_v2_ecad_mcad_pcb_integration.png`.
"""

from __future__ import annotations

import json
import sys
import time
from pathlib import Path
from typing import Any

SCRIPT_DIR = Path(__file__).resolve().parent
CAD_DIR = SCRIPT_DIR.parent
V2_DIR = CAD_DIR.parent
VAL_DIR = CAD_DIR / "validation_data"
RENDERS_DIR = V2_DIR / "Renders"
STEP_DIR = V2_DIR / "Electronics" / "Manufacturing" / "STEP"
BRAIN_DIR = Path(r"C:\Users\Rafli Alif\.gemini\antigravity\brain\c6a982fa-1173-4f57-aa97-d796d4911180")

MASTER_SC = CAD_DIR / "mouse_v2_master.sc"
LOCK_FILE = CAD_DIR / ".~mouse_v2_master.sc.lock"
INTEGRATED_SC = CAD_DIR / "mouse_v2_integrated_ecad_mcad.sc"
MAIN_PCB_STEP = STEP_DIR / "mouse_v2_pcb.step"
SIDE_LEFT_STEP = STEP_DIR / "mouse_v2_side_left.step"
SIDE_RIGHT_STEP = STEP_DIR / "mouse_v2_side_right.step"

sys.path.insert(0, str(SCRIPT_DIR))
from mcp_client import SolidCraftMCPClient  # noqa: E402

KEPT_BODIES = [
    "lower_chassis",
    "upper_shell",
    "btn_left",
    "btn_right",
    "btn_side_l_back",
    "btn_side_l_fwd",
    "btn_side_r_back",
    "btn_side_r_fwd",
    "btn_dpi",
    "diffuser_flank_l",
    "diffuser_flank_r",
    "diffuser_rear_halo",
    "scroll_wheel",
    "scroll_cradle",
    "scroll_encoder",
    "switch_middle",
    "battery_keepout",
    "skate_fl",
    "skate_fr",
    "skate_rl",
    "skate_rr",
    "skate_heel",
    "skate_sensor",
]

PLACEHOLDER_BODIES = [
    "pcb_main",
    "sensor_pmw3360",
    "lens_lm19_lsi",
    "module_mdbt50q",
    "switch_left",
    "switch_right",
    "usb_c_port",
    "switch_dpi",
    "switch_mode",
    "conn_j_bat",
    "conn_j_wheel",
    "pcb_side_left",
    "pcb_side_right",
    "switch_side_left_back",
    "switch_side_left_fwd",
    "switch_side_right_back",
    "switch_side_right_fwd",
]


def get_readable_master_sc() -> Path:
    if LOCK_FILE.exists():
        tmp = SCRIPT_DIR / "_ecad_v2_base_copy.sc"
        tmp.write_bytes(MASTER_SC.read_bytes())
        return tmp
    return MASTER_SC


def assess_check(report: dict[str, Any], *, expected_bodies: int, clearance: bool = False) -> dict[str, Any]:
    reasons: list[str] = []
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
    complete = not reasons
    return {
        "complete": complete,
        "passed": complete and len(overlaps) == 0,
        "expected_source_bodies": expected_bodies,
        "incomplete_reasons": reasons,
        "unintended_overlap_count": len(overlaps),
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
    verification = assess_check(report, expected_bodies=expected_bodies, clearance=(command == "inspect.clearance"))
    verification.update(scope=scope, request=params)
    report["verification"] = verification
    path.write_text(json.dumps(report, indent=2), encoding="utf-8")
    status = "FAIL" if verification["unintended_overlap_count"] else "PASS" if verification["passed"] else "INCOMPLETE"
    print(f"  [{status}] {scope}: overlaps={verification['unintended_overlap_count']}, reasons={verification['incomplete_reasons']}; report={path.name}")
    for ov in report.get("interferences", report.get("overlaps", [])):
        print(f"    ! OVERLAP: {ov.get('a')} <-> {ov.get('b')} vol={ov.get('volume_mm3')} mm3 bbox={ov.get('bbox')}")
    return verification


def render_raytrace(
    client: SolidCraftMCPClient,
    out_path: Path,
    camera: dict[str, Any],
    width: int = 1024,
    height: int = 768,
    samples: int = 1,
    exposure_ev: float = 0.58,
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
    BRAIN_DIR.mkdir(parents=True, exist_ok=True)
    (BRAIN_DIR / f"v2_{out_path.name}").write_bytes(out_path.read_bytes())


def main() -> int:
    t0 = time.time()
    VAL_DIR.mkdir(parents=True, exist_ok=True)
    src_sc = get_readable_master_sc()

    for p in (MASTER_SC, MAIN_PCB_STEP, SIDE_LEFT_STEP, SIDE_RIGHT_STEP):
        if not p.exists():
            raise FileNotFoundError(f"Missing required input: {p}")

    print("[ECAD-MCAD V2] Opening mouse_v2_master.sc and importing real KiCad 10 3D STEPs...")
    with SolidCraftMCPClient(headless=True, in_file=str(src_sc)) as c:
        # 1. Remove 17 placeholder electronics bodies (keeping 21 mechanical + scroll_encoder + switch_middle)
        c.call_command("solid.remove", {"bodies": PLACEHOLDER_BODIES, "name": "Remove_V2_Placeholder_Electronics"})
        print(f"  [OK] Removed {len(PLACEHOLDER_BODIES)} placeholder bodies; {len(KEPT_BODIES)} kept bodies intact.")

        # 2. Import Main PCB STEP (Z_world = Z_step + 5.00 mm -> substrate bottom Z=5.00, lens Z=2.406)
        t_imp = time.time()
        main_matrix = [
            [1.0, 0.0, 0.0, 0.0],
            [0.0, 1.0, 0.0, 0.0],
            [0.0, 0.0, 1.0, 5.0],
            [0.0, 0.0, 0.0, 1.0],
        ]
        ins_main = c.call_command(
            "file.insert_step",
            {"path": str(MAIN_PCB_STEP), "name": "KiCad_V2_Main_PCB", "link": False, "matrix": main_matrix},
        )
        main_created = set(ins_main.get("created_bodies", []))
        print(f"  [OK] KiCad_V2_Main_PCB imported ({len(main_created)} bodies) in {time.time() - t_imp:.1f}s")

        # 3. Import Left Side PCB STEP (det=+1 rigid rotation: +Z_local -> -X_world, X_local -> -Y_world, Y_local -> +Z_world)
        #    PCB X=[-24.51, -23.00], Y=[-14, +24], Z=[11.00, 23.00]; D2LS-21 plungers @ X=-28.095, Y=-4/+14, Z=18.00
        side_left_matrix = [
            [0.0,  0.0, -1.0, -23.0],
            [-1.0, 0.0,  0.0,   5.0],
            [0.0,  1.0,  0.0,  17.0],
            [0.0,  0.0,  0.0,   1.0],
        ]
        ins_sl = c.call_command(
            "file.insert_step",
            {"path": str(SIDE_LEFT_STEP), "name": "KiCad_V2_Side_Left", "link": False, "matrix": side_left_matrix},
        )
        sl_created = set(ins_sl.get("created_bodies", []))
        print(f"  [OK] KiCad_V2_Side_Left imported ({len(sl_created)} bodies)")

        # 4. Import Right Side PCB STEP (det=+1 rigid rotation: +Z_local -> +X_world, X_local -> +Y_world, Y_local -> +Z_world)
        #    PCB X=[+23.00, +24.51], Y=[-14, +24], Z=[11.00, 23.00]; D2LS-21 plungers @ X=+28.095, Y=-4/+14, Z=18.00
        side_right_matrix = [
            [0.0, 0.0, 1.0, 23.0],
            [1.0, 0.0, 0.0,  5.0],
            [0.0, 1.0, 0.0, 17.0],
            [0.0, 0.0, 0.0,  1.0],
        ]
        ins_sr = c.call_command(
            "file.insert_step",
            {"path": str(SIDE_RIGHT_STEP), "name": "KiCad_V2_Side_Right", "link": False, "matrix": side_right_matrix},
        )
        sr_created = set(ins_sr.get("created_bodies", []))
        print(f"  [OK] KiCad_V2_Side_Right imported ({len(sr_created)} bodies)")

        # 5. Inventory & alignment telemetry
        m = c.measure(summary=True)
        bodies = m.get("bodies", [])
        bmap = {b["name"]: b["bbox"] for b in bodies}
        kept_set = set(KEPT_BODIES)
        ecad_bodies = [b["name"] for b in bodies if b["name"] not in kept_set]
        missing_kept = kept_set - set(bmap)
        if missing_kept:
            raise RuntimeError(f"Missing kept bodies: {sorted(missing_kept)}")
        print(f"  Total integrated bodies: {len(bodies)} ({len(KEPT_BODIES)} mechanical/carrier + {len(ecad_bodies)} ECAD incl. copper/pads/vias)")

        # Verify RF antenna keepout zone (X=[18.9, 22.5], Y=[8.5, 24.0], Z=[4.9, 12.0]) via EXACT solid boolean probe
        rf_probe_name = "_rf_keepout_probe"
        c.call_command(
            "solid.box",
            {"length": 3.6, "width": 15.5, "height": 7.1, "corner": [18.9, 8.5, 4.9], "body_name": rf_probe_name, "name": "Temp_RF_Keepout_Probe"},
        )
        rf_targets = [
            bn for bn in ecad_bodies
            if bn != "mouse_v2_electronics_PCB" and "mdbt50q" not in bn.lower()
        ]
        rf_report = c.call_command(
            "inspect.interference",
            {"bodies": [rf_probe_name], "against": rf_targets, "skip_within": None, "budget_s": 120},
        )
        rf_hits = [
            {"a": ov.get("a"), "b": ov.get("b"), "volume_mm3": ov.get("volume_mm3"), "bbox": ov.get("bbox")}
            for ov in rf_report.get("interferences", [])
        ]
        rf_unchecked = len(rf_report.get("unchecked", []))
        c.call_command("solid.remove", {"bodies": [rf_probe_name], "name": "Remove_Temp_RF_Keepout_Probe"})

        # Verify unmodeled component envelopes (no 3D STEP body in KiCad export) against ALL kept mechanical bodies
        env_specs = [
            ("_env_J_BAT", [6.5, -17.1, 6.6], [6.0, 7.6, 4.5]),
            ("_env_U2_BQ24074", [-15.2, 26.0, 6.6], [4.0, 4.0, 0.9]),
            ("_env_U3_TPS63031", [-14.7, 17.5, 6.6], [3.0, 3.0, 1.0]),
            ("_env_U4_TLV75519P", [-14.7, 10.5, 6.6], [3.0, 3.0, 1.15]),
            ("_env_U6_LP5018", [-15.2, -6.5, 6.6], [4.0, 4.0, 0.9]),
        ]
        env_names = [e[0] for e in env_specs]
        for ename, corner, dims in env_specs:
            c.call_command(
                "solid.box",
                {"length": dims[0], "width": dims[1], "height": dims[2], "corner": corner, "body_name": ename, "name": f"Temp_{ename}"},
            )
        env_report = c.call_command(
            "inspect.interference",
            {"bodies": env_names, "against": KEPT_BODIES, "skip_within": None, "budget_s": 120},
        )
        env_hits = [
            {"a": ov.get("a"), "b": ov.get("b"), "volume_mm3": ov.get("volume_mm3"), "bbox": ov.get("bbox")}
            for ov in env_report.get("interferences", [])
        ]
        env_unchecked = len(env_report.get("unchecked", []))
        c.call_command("solid.remove", {"bodies": env_names, "name": "Remove_Temp_Env_Probes"})

        key_landmarks = {}
        for k in (
            "lower_chassis", "upper_shell", "battery_keepout", "scroll_cradle", "scroll_wheel",
            "btn_left", "btn_right", "btn_side_l_back", "btn_side_l_fwd", "btn_side_r_back", "btn_side_r_fwd",
            "mouse_v2_electronics_PCB", "mouse_v2_side_left_PCB", "mouse_v2_side_right_PCB",
            "PMW3360DM-T2QU", "PMW3360DM-T2QU (2)", "Raytac_MDBT50Q",
        ):
            if k in bmap:
                key_landmarks[k] = bmap[k]
        alignment = {
            "total_bodies": len(bodies),
            "kept_bodies_count": len(KEPT_BODIES),
            "ecad_bodies_count": len(ecad_bodies),
            "matrices": {
                "main_pcb": main_matrix,
                "side_left": side_left_matrix,
                "side_right": side_right_matrix,
            },
            "rf_keepout_solid_probe": {"box": [[18.9, 8.5, 4.9], [22.5, 24.0, 12.0]], "overlaps": len(rf_hits), "unchecked": rf_unchecked, "hits": rf_hits},
            "unmodeled_envelope_probe": {"overlaps": len(env_hits), "unchecked": env_unchecked, "hits": env_hits, "checked_envelopes": env_names},
            "key_landmarks": key_landmarks,
        }
        (VAL_DIR / "ecad_mcad_alignment.json").write_text(json.dumps(alignment, indent=2), encoding="utf-8")
        print(f"  RF keepout solid probe (X=18.9..22.5, Y=8.5..24.0, Z=4.9..12.0): overlaps={len(rf_hits)}, unchecked={rf_unchecked}")
        for h in rf_hits:
            print(f"    ! RF KEEPOUT HIT: {h['a']} <-> {h['b']} vol={h['volume_mm3']} mm3")
        print(f"  Unmodeled envelope probe (J_BAT/U2/U3/U4/U6 vs 23 mechanical): overlaps={len(env_hits)}, unchecked={env_unchecked}")
        for h in env_hits:
            print(f"    ! ENVELOPE HIT: {h['a']} <-> {h['b']} vol={h['volume_mm3']} mm3")

        # 6. Strict zero-exclusion mechanical-vs-ECAD interference & clearance verification
        scoped_params = {"bodies": KEPT_BODIES, "against": ecad_bodies, "skip_within": None}
        inter_v = record_check(
            c, "inspect.interference", {**scoped_params, "budget_s": 600},
            VAL_DIR / "ecad_mcad_interference.json",
            scope="v2_mechanical_vs_ecad", expected_bodies=len(KEPT_BODIES),
        )
        clr_v = record_check(
            c, "inspect.clearance", {**scoped_params, "clearance": 1.0},
            VAL_DIR / "ecad_mcad_clearance.json",
            scope="v2_mechanical_vs_ecad_clearance", expected_bodies=len(KEPT_BODIES),
        )

        if not inter_v["passed"] or not clr_v["passed"] or rf_hits or rf_unchecked or env_hits or env_unchecked:
            print("\n[BLOCKED] Unintended ECAD-MCAD / RF / envelope overlaps or incomplete coverage detected; mouse_v2_integrated_ecad_mcad.sc NOT saved!")
            return 2

        # 7. Save full high-fidelity integrated ECAD-MCAD master BEFORE stripping copper for raytracer!
        c.call_command("file.save", {"path": str(INTEGRATED_SC)})
        print(f"\n[SAVED] {INTEGRATED_SC.name} ({INTEGRATED_SC.stat().st_size:,} bytes)")

        # 8. Strip tiny copper/pad/via/silk slivers IN MEMORY ONLY (never saved) to stay under 262k triangle cap for CPU raytracer
        copper_slivers = [
            bn for bn in ecad_bodies
            if any(tok in bn.lower() for tok in ("_copper", "_pad", "_via", "_silk", "_mask", "_paste"))
        ]
        if copper_slivers:
            c.call_command("solid.remove", {"bodies": copper_slivers, "name": "Strip_Copper_For_Raytrace_Only"})
            print(f"  [RENDER PREP] Stripped {len(copper_slivers)} copper/pad/via slivers in memory for raytrace triangle budget.")

        # Lift Upper_Shell, Main_Buttons, DPI_Button, Diffusers out of frame to showcase real KiCad 4L PCB + mirrored side PCBs
        for j in c.call_command("joint.list", {}).get("joints", []):
            jn = j.get("name") or j.get("id")
            if jn:
                try:
                    c.call_command("joint.delete", {"joint": jn})
                except Exception:
                    pass
        c.batch(
            [
                {"command": "occurrence.move", "params": {"occurrence": occ, "translate": [0.0, 0.0, 600.0]}}
                for occ in ("Upper_Shell:1", "Main_Buttons:1", "DPI_Button:1", "Diffusers:1")
            ],
            report=False,
        )
        render_raytrace(
            c,
            RENDERS_DIR / "09_v2_ecad_mcad_pcb_integration.png",
            camera={"target": [0.0, 6.0, 14.0], "distance": 176.0, "yaw": 2.25, "pitch": 0.58, "fov": 0.55},
            samples=1,
            exposure_ev=0.58,
        )

    tmp = SCRIPT_DIR / "_ecad_v2_base_copy.sc"
    if tmp.exists():
        tmp.unlink()
    print(f"\n[DONE] V2 ECAD-MCAD integration verified (0 overlaps, 0 unchecked) & rendered in {time.time() - t0:.1f}s!")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
