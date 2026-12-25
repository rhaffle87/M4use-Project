"""Full Parametric CAD Builder for OpenSource-Mouse using SolidCraft v0.68.0 MCP.

Builds the entire right-handed ergonomic 3D computer mouse bottom-up from frozen
`Documentation/design_parameters.md` and `Documentation/component_specifications.md`:
  1. 43 editable SolidCraft user parameters (driving length/width/height/wall/hardware)
  2. Internal hardware bodies (PCB, PMW3360, LM19-LSI, Omron L/R switches, Kailh 11mm encoder,
     middle-click switch, RP2040 MCU, USB-C receptacle, side sub-PCB + D2LS-21 switches,
     LiPo battery keep-out envelope, 6x PTFE skates)
  3. Lower chassis (ergonomic chamfered base, alignment lip, optical aperture + lens collar,
     6x PTFE skate recesses, 4x countersunk screw towers, 4x PCB standoffs, reinforcement ribs,
     USB-C lower notch)
  4. Upper shell (smooth S_TAIL..S0..S12..S_NOSE ergonomic spline loft, parametric analytical
     normal-offset hollow loft cut, 4x M2 heat-set insert bosses + gusset ribs, fixed lower front
     skirt + full-length center bezel + scroll wheel slot, side button cutouts + sub-PCB cradle,
     button mounting anchor posts, USB-C front stadium cutout)
  5. Separate sculpted L/R click buttons (`btn_left`, `btn_right`) with flex hinges & exact switch
     actuator stems (`0.10 mm` above FP), plus contoured thumb side buttons (`btn_side_back`, `btn_side_fwd`)
  6. Custom 6-spoke knurled scroll wheel (`scroll_wheel`) with `1.74 mm` hex axle + `scroll_cradle`
  7. Logical assembly components, grounding, as-built rigid/revolute joints, PBR studio materials,
     and FDM `body.print_face` tags
  8. Full SolidCraft engineering validation suite (measure, interference, clearance, thickness,
     holes, overhang, parametric rebuild test) saved to `CAD/validation_data/`
  9. Exports: `mouse_master.sc`, 5x `.step`, 4x `.stl`, and `mouse_parts.3mf`
"""

from __future__ import annotations

import json
import math
import os
import sys
import time
from pathlib import Path
from typing import Any

SCRIPT_DIR = Path(__file__).resolve().parent
CAD_DIR = SCRIPT_DIR.parent
PROJECT_DIR = CAD_DIR.parent
MFG_DIR = PROJECT_DIR / "Manufacturing"
VAL_DIR = CAD_DIR / "validation_data"
RENDERS_DIR = PROJECT_DIR / "Renders"
BRAIN_DIR = Path(r"C:\Users\Rafli Alif\.gemini\antigravity\brain\c6a982fa-1173-4f57-aa97-d796d4911180")

sys.path.insert(0, str(SCRIPT_DIR))
from mcp_client import SolidCraftMCPClient  # noqa: E402
from mouse_geometry import (  # noqa: E402
    CAP_NOSE,
    CAP_TAIL,
    SEAM_Z,
    STATIONS,
    LoftStation,
    fixed_offset_vectors,
    fmt_expr_x,
    fmt_expr_y,
    fmt_expr_z_for_xz,
    inner_offset_vectors,
    interp_wall_x_left,
    lower_chassis_section_points,
    outer_section_points,
)


def cmd(command_id: str, **params: Any) -> dict[str, Any]:
    return {"command": command_id, "params": params}


def run_stage(client: SolidCraftMCPClient, stage_name: str, commands: list[dict[str, Any]]) -> dict[str, Any]:
    t0 = time.time()
    print(f"\n[STAGE] {stage_name} ({len(commands)} commands)...")
    res = client.batch(commands, report=True, verbose=False)
    dt = time.time() - t0
    if isinstance(res, dict) and res.get("failed"):
        raise RuntimeError(f"Stage '{stage_name}' failed: {res['failed']}")
    if isinstance(res, dict) and res.get("failing"):
        print(f"  [WARN] Failing timeline features after {stage_name}: {res['failing']}")
    print(f"  [OK] {stage_name} completed in {dt:.2f}s")
    return res


def save_milestone(client: SolidCraftMCPClient, phase_tag: str, export_step: bool = False) -> None:
    """Save mouse_master.sc (and optional STEP) + milestone preview PNG per coordinator steering note #10."""
    CAD_DIR.mkdir(parents=True, exist_ok=True)
    RENDERS_DIR.mkdir(parents=True, exist_ok=True)
    BRAIN_DIR.mkdir(parents=True, exist_ok=True)
    client.call_command("file.save", {"path": str(CAD_DIR / "mouse_master.sc")})
    if export_step:
        client.call_command("file.export", {"path": str(CAD_DIR / "mouse_assembly.step"), "overwrite": True})
    shot_name = f"preview_{phase_tag}.png"
    out_render = RENDERS_DIR / shot_name
    client.screenshot(view="iso", width=960, height=640, save_path=out_render)
    if out_render.exists():
        (BRAIN_DIR / shot_name).write_bytes(out_render.read_bytes())
        print(f"  [MILESTONE] Saved mouse_master.sc + {shot_name} ({out_render.stat().st_size:,} bytes)")


def add_parameters(client: SolidCraftMCPClient) -> None:
    """Phase A: Define all editable parametric variables from design_parameters.md."""
    params: list[tuple[str, str, str | None, str]] = [
        # Envelope & Shell
        ("mouse_length", "122 mm", None, "Overall outer length (range 114..132 mm)"),
        ("mouse_width", "66 mm", None, "Max outer width at palm swell (range 62..72 mm)"),
        ("mouse_height", "41 mm", None, "Max outer height from desk Z=0 (range 38..45 mm)"),
        ("seam_z", "6 mm", None, "Uniform planar lower/upper split seam Z"),
        ("L_scale", "mouse_length / 122 mm", "", "Derived longitudinal scale factor"),
        ("W_scale", "mouse_width / 66 mm", "", "Derived lateral scale factor"),
        ("H_scale", "(mouse_height - seam_z) / 35 mm", "", "Derived upper dome height scale factor"),
        ("shell_thickness", "1.9 mm", None, "Upper shell & button nominal wall (range 1.8..2.2 mm)"),
        ("base_wall_thickness", "2.0 mm", None, "Lower chassis floor thickness (range 1.8..2.2 mm)"),
        ("clearance_fit", "0.3 mm", None, "General FDM mating clearance"),
        ("button_gap", "0.8 mm", None, "Split gap between L/R buttons and upper shell"),
        ("side_btn_clearance", "0.4 mm", None, "Per-side gap around thumb button caps"),
        ("seam_step_height", "1.5 mm", None, "Alignment lip height above seam_z"),
        # Hardware datum & stack-up
        ("skate_thickness", "0.8 mm", None, "PTFE skate sheet thickness (0.6 or 0.8 mm)"),
        ("skate_recess", "0.3 mm", None, "Skate pocket depth into chassis bottom"),
        ("skate_protrusion", "skate_thickness - skate_recess", None, "Net chassis ground clearance"),
        ("base_bottom_z", "skate_protrusion", None, "Lower chassis exterior flat underside Z"),
        ("base_floor_top_z", "base_bottom_z + base_wall_thickness", None, "Lower chassis interior floor Z"),
        ("lens_z_height", "2.4 mm", None, "PixArt LM19-LSI verified lens-to-desk Z-height"),
        ("pcb_thickness", "1.6 mm", None, "Standard FR-4 PCB thickness"),
        ("pcb_bottom_z", "5.0 mm", None, "Main PCB STEP substrate-bottom datum Z; copper extends below"),
        ("pcb_bottom_copper_thickness", "0.035 mm", None, "Imported B.Cu extends this far below the substrate datum; solder mask not modeled"),
        ("pcb_standoff_top_z", "pcb_bottom_z - pcb_bottom_copper_thickness", None, "PCB support contact plane; keeps PCB and lens datums fixed"),
        ("pcb_top_z", "pcb_bottom_z + pcb_thickness", None, "Main PCB top mounting plane Z"),
        ("sensor_x", "0 mm", None, "Optical sensor center X"),
        ("sensor_y", "0 mm", None, "Optical sensor center Y"),
        ("encoder_height", "11.0 mm", None, "Kailh/TTC 11mm scroll encoder shaft center above PCB"),
        ("wheel_x", "0 mm", None, "Scroll wheel center X"),
        ("wheel_y", "30.0 mm", None, "Scroll wheel axle Y"),
        ("wheel_z", "pcb_top_z + encoder_height", None, "Scroll wheel axle Z"),
        ("wheel_od", "24.0 mm", None, "Scroll wheel outer diameter"),
        ("wheel_width", "7.6 mm", None, "Scroll wheel rim width"),
        ("main_sw_x", "17.5 mm", None, "L/R click switch +-X coordinate"),
        ("main_sw_y", "35.0 mm", None, "L/R click switch body center Y"),
        ("main_sw_fp", "7.35 mm", None, "Omron D2FC-F-7N free plunger height above PCB"),
        ("main_sw_op", "6.90 mm", None, "Omron D2FC-F-7N operating height above PCB"),
        ("button_preload_gap", "0.10 mm", None, "Air gap between button stem and switch FP"),
        ("usb_c_face_y", "mouse_length / 2 - 3.5 mm", None, "USB-C receptacle mating front face Y"),
        ("usb_c_center_z", "pcb_top_z + 1.58 mm", None, "USB-C receptacle centerline Z"),
        # Fasteners & Bosses
        ("insert_hole_dia", "3.2 mm", None, "M2x4 heat-set brass insert pilot hole ID"),
        ("insert_hole_depth", "4.8 mm", None, "M2x4 insert blind hole depth (4.0 + 0.8 relief)"),
        ("boss_od", "insert_hole_dia + 2 * 1.9 mm", None, "Upper shell screw boss OD (7.0 mm)"),
        ("screw_clearance_dia", "2.3 mm", None, "M2 screw through-hole clearance ID"),
        ("screw_csk_dia", "4.2 mm", None, "ISO 10642 M2 flat-head countersink OD"),
        ("pcb_standoff_od", "5.5 mm", None, "Lower chassis PCB standoff OD"),
        ("pcb_pilot_dia", "1.75 mm", None, "Self-tapping M2 pilot ID in PCB standoffs"),
        ("boss_rear_x", "18.5 mm", None, "Rear chassis screw boss +-X"),
        ("boss_rear_y", "-40.0 mm", None, "Rear chassis screw boss Y"),
        ("boss_front_x", "20.0 mm", None, "Front chassis screw boss +-X"),
        ("boss_front_y", "48.0 mm", None, "Front chassis screw boss Y"),
    ]
    cmds = []
    for name, expr, unit, comment in params:
        p: dict[str, Any] = {"name": name, "expression": expr, "comment": comment}
        if unit is not None:
            p["unit"] = unit
        cmds.append(cmd("parameters.add", **p))
    # Mark key driving parameters as favorites for easy user editing
    for fav in ("mouse_length", "mouse_width", "mouse_height", "shell_thickness", "base_wall_thickness", "skate_thickness", "button_gap"):
        cmds.append(cmd("parameters.favorite", name=fav, favorite=True))
    run_stage(client, "Phase A: User Parameters", cmds)


def build_internal_hardware(client: SolidCraftMCPClient) -> None:
    """Phase B1: Bottom-up internal electronic hardware & PTFE skate bodies."""
    cmds: list[dict[str, Any]] = []

    # 1. Main PCB (T-notched FR-4, Z=5.00..6.60)
    cmds.extend([
        cmd("sketch.create", plane="XY", name="Sk_PCB_Outline", offset="pcb_bottom_z"),
        cmd("sketch.line", points=[
            [-23.0, -30.5], [23.0, -30.5], [23.0, 43.0], [14.5, 43.0],
            [14.5, 57.5], [-14.5, 57.5], [-14.5, 43.0], [-23.0, 43.0],
        ], closed=True),
        cmd("sketch.finish"),
        cmd("solid.extrude", sketch="Sk_PCB_Outline", distance="pcb_thickness", body_name="pcb_main", name="PCB_Main_Body"),
        # PCB cutouts: Scroll slot (10 x 26.5 @ Y=+16.5..+43.0) and Optical aperture (12 x 12 @ 0,0)
        cmd("sketch.create", plane="XY", name="Sk_PCB_Cuts", offset="pcb_bottom_z - 0.5 mm"),
        cmd("sketch.rectangle.two_point", p0=[-5.0, 16.5], p1=[5.0, 43.0]),
        cmd("sketch.rectangle.center", center=[0.0, 0.0], corner=[6.0, 6.0]),
        cmd("sketch.circle.center", center=[-19.5, -26.5], radius=1.15),
        cmd("sketch.circle.center", center=[19.5, -26.5], radius=1.15),
        cmd("sketch.circle.center", center=[-19.5, 23.5], radius=1.15),
        cmd("sketch.circle.center", center=[19.5, 23.5], radius=1.15),
        cmd("sketch.finish"),
        cmd("solid.extrude", sketch="Sk_PCB_Cuts", distance="pcb_thickness + 1.0 mm", operation="cut", targets=["pcb_main"], name="PCB_Main_Cutouts"),
    ])

    # 2. PixArt PMW3360DM-T2QU Optical Sensor (Z=6.60..11.60) & LM19-LSI Lens (Z=2.40..5.00)
    cmds.extend([
        cmd("solid.box", length=10.90, width=16.20, height=5.00,
            corner=["sensor_x - 5.45 mm", "sensor_y - 8.10 mm", "pcb_top_z"],
            body_name="sensor_pmw3360", name="Sensor_PMW3360"),
        cmd("solid.box", length=10.90, width=16.20, height="pcb_bottom_z - lens_z_height",
            corner=["sensor_x - 5.45 mm", "sensor_y - 8.10 mm", "lens_z_height"],
            body_name="lens_lm19_lsi", name="Lens_LM19_LSI"),
    ])

    # 3. Left & Right Omron D2FC-F-7N Switches (body + plunger to Z=13.95)
    for side, sgn, bname in [("Left", -1, "switch_left"), ("Right", +1, "switch_right")]:
        sx = f"{'-' if sgn < 0 else ''}main_sw_x"
        cmds.extend([
            cmd("solid.box", length=5.80, width=12.80, height=6.50,
                corner=[f"{sx} - 2.90 mm", "main_sw_y - 6.40 mm", "pcb_top_z"],
                body_name=bname, name=f"Switch_{side}_Body"),
            cmd("solid.box", length=2.00, width=2.80, height="main_sw_fp - 6.50 mm",
                corner=[f"{sx} - 1.00 mm", "main_sw_y + 3.50 mm - 1.40 mm", "pcb_top_z + 6.50 mm"],
                operation="join", targets=[bname], name=f"Switch_{side}_Plunger"),
        ])

    # 4. Kailh/TTC 11mm Scroll Encoder at (-7.20, +30.00, Z=6.60..21.60) with 1.80mm hex through-bore
    cmds.extend([
        cmd("solid.box", length=4.00, width=12.00, height=15.00,
            corner=[-9.20, "wheel_y - 6.0 mm", "pcb_top_z"],
            body_name="scroll_encoder", name="Scroll_Encoder_Body"),
        cmd("sketch.create", plane="YZ", name="Sk_Encoder_HexBore", offset=-9.60),
        cmd("sketch.polygon.circumscribed", center=["wheel_y", "wheel_z"], sides=6, radius=0.90),
        cmd("sketch.finish"),
        cmd("solid.extrude", sketch="Sk_Encoder_HexBore", distance=4.80, operation="cut", targets=["scroll_encoder"], name="Scroll_Encoder_HexBore"),
    ])

    # 5. Kailh Silent Square Middle-Click Switch CMI627301D07 at (+8.50, +30.00, FP Z=13.90)
    cmds.extend([
        cmd("solid.box", length=6.20, width=6.20, height=6.50,
            corner=[5.40, "wheel_y - 3.10 mm", "pcb_top_z"],
            body_name="switch_middle", name="Switch_Middle_Body"),
        cmd("solid.cylinder", diameter=3.00, height=0.80,
            base=[8.50, "wheel_y", "pcb_top_z + 6.50 mm"],
            operation="join", targets=["switch_middle"], name="Switch_Middle_Plunger"),
    ])

    # 6. RP2040 MCU (7x7x0.9) & USB-C Receptacle HRO TYPE-C-31-M-12 (8.94x7.35x3.16)
    cmds.extend([
        cmd("solid.box", length=7.00, width=7.00, height=0.90,
            corner=[-3.50, -21.50, "pcb_top_z"],
            body_name="mcu_rp2040", name="MCU_RP2040"),
        cmd("solid.box", length=8.94, width=7.35, height=3.16,
            corner=[-4.47, "usb_c_face_y - 7.35 mm", "pcb_top_z"],
            body_name="usb_c_port", name="USB_C_Receptacle"),
        # Hollow mouth cavity in USB-C receptacle
        cmd("sketch.create", plane="XZ", name="Sk_USBC_Mouth", offset="usb_c_face_y + 0.2 mm"),
        cmd("sketch.rectangle.rounded", p0=[-3.9, "-pcb_top_z - 2.65 mm"], p1=[3.9, "-pcb_top_z - 0.50 mm"], radius=0.95),
        cmd("sketch.finish"),
        cmd("solid.extrude", sketch="Sk_USBC_Mouth", distance=5.5, direction="negative", operation="cut", targets=["usb_c_port"], name="USB_C_Mouth_Cut"),
        # USB-C internal contact tongue
        cmd("solid.box", length=6.60, width=4.80, height=0.60,
            corner=[-3.30, "usb_c_face_y - 5.60 mm", "pcb_top_z + 1.28 mm"],
            operation="join", targets=["usb_c_port"], name="USB_C_Tongue"),
    ])

    # 7. Side-Button Vertical Sub-PCB & 2x Omron D2LS-21 SMD Switches (facing -X)
    #    PCB Z=14.0..26.0 (12.0 mm tall, clears curving upper-shell inner roof by >1.5 mm while holding switches Z=19.1..24.4!)
    cmds.extend([
        cmd("solid.box", length=1.60, width=28.00, height=12.00,
            corner=[-21.20, -12.00, 14.00],
            body_name="pcb_side_carrier", name="PCB_Side_Carrier"),
        # Back switch: Y=-4.50, Z=21.50, plunger tip X=-24.70
        cmd("solid.box", length=3.00, width=8.60, height=4.80,
            corner=[-24.20, -8.80, 19.10],
            body_name="switch_side_back", name="Switch_Side_Back_Body"),
        cmd("solid.box", length=0.50, width=2.20, height=1.60,
            corner=[-24.70, -5.60, 20.70],
            operation="join", targets=["switch_side_back"], name="Switch_Side_Back_Plunger"),
        # Forward switch: Y=+10.50, Z=22.00, plunger tip X=-24.70
        cmd("solid.box", length=3.00, width=8.60, height=4.80,
            corner=[-24.20, 6.20, 19.60],
            body_name="switch_side_fwd", name="Switch_Side_Fwd_Body"),
        cmd("solid.box", length=0.50, width=2.20, height=1.60,
            corner=[-24.70, 9.40, 21.20],
            operation="join", targets=["switch_side_fwd"], name="Switch_Side_Fwd_Plunger"),
    ])

    # 8. Future Wireless LiPo Battery Keep-Out Volume (602035 envelope: 24x37x6.5 @ Z=9.0..15.5)
    cmds.append(
        cmd("solid.box", length=24.00, width=37.00, height=6.50,
            corner=[-12.00, -46.50, 9.00],
            body_name="battery_keepout", name="Battery_Keepout_602035")
    )

    # 9. 6x Virgin PTFE Skates (Z=0.00..0.78 -> 0.02 mm adhesive clearance below 0.80 recess roof!)
    skate_specs = [
        ("skate_fl", -19.0, +38.0, 10.0, 11.0, 4.0),
        ("skate_fr", +19.0, +38.0, 10.0, 11.0, 4.0),
        ("skate_rl", -19.0, -28.0, 10.0, 12.0, 4.0),
        ("skate_rr", +19.0, -28.0, 10.0, 12.0, 4.0),
        ("skate_heel", 0.0, -49.5, 22.0, 8.0, 3.5),
    ]
    for sname, cx, cy, w, h, rad in skate_specs:
        cmds.extend([
            cmd("sketch.create", plane="XY", name=f"Sk_{sname}", offset=0.0),
            cmd("sketch.rectangle.rounded", p0=[cx - w / 2, cy - h / 2], p1=[cx + w / 2, cy + h / 2], radius=rad),
            cmd("sketch.finish"),
            cmd("solid.extrude", sketch=f"Sk_{sname}", distance="skate_thickness - 0.02 mm", body_name=sname, name=f"Extrude_{sname}"),
        ])
    # Sensor ring skate: rounded-rect ring OD 20x22 (R=5.0) / ID 12.4x14.4 (R=3.2)
    cmds.extend([
        cmd("sketch.create", plane="XY", name="Sk_skate_sensor", offset=0.0),
        cmd("sketch.rectangle.rounded", p0=[-10.0, -11.0], p1=[10.0, 11.0], radius=5.0),
        cmd("sketch.rectangle.rounded", p0=[-6.2, -7.2], p1=[6.2, 7.2], radius=3.2),
        cmd("sketch.finish"),
        cmd("solid.extrude", sketch="Sk_skate_sensor", distance="skate_thickness - 0.02 mm", body_name="skate_sensor", name="Extrude_skate_sensor"),
    ])

    run_stage(client, "Phase B1: Internal Hardware & PTFE Skates", cmds)


def _loft_section_cmds(
    prefix: str,
    stations: list[LoftStation],
    point_fn,
    offset_fn=None,
    close_bottom: bool = True,
) -> tuple[list[dict[str, Any]], list[dict[str, str]]]:
    """Generate XZ sketch sections for a parametric SolidCraft loft."""
    cmds: list[dict[str, Any]] = []
    sections: list[dict[str, str]] = []
    for idx, st in enumerate(stations):
        sk_name = f"{prefix}_{st.name}"
        y_expr = fmt_expr_y(st.y)
        pts = point_fn(idx, st)
        cmds.append(cmd("sketch.create", plane="XZ", name=sk_name, offset=y_expr))
        cmds.append(cmd("sketch.spline.fit_point", points=pts))
        if close_bottom:
            cmds.append(cmd("sketch.line", points=[pts[-1], pts[0]]))
        cmds.append(cmd("sketch.finish"))
        sections.append({"sketch": sk_name})
    return cmds, sections


def build_lower_chassis(client: SolidCraftMCPClient) -> None:
    """Phase B2: Parametric Lower Chassis / Base Plate."""
    all_st = [CAP_TAIL] + STATIONS + [CAP_NOSE]
    cmds: list[dict[str, Any]] = []

    # 1. Outer solid loft of lower chassis (Z = base_bottom_z .. seam_z) using polyline cross-sections
    #    (clean chamfered bottom & smooth ergonomic side taper!)
    outer_sections: list[dict[str, str]] = []
    for st in all_st:
        sk = f"LC_Out_{st.name}"
        pts_world = lower_chassis_section_points(st)
        pts_xz = [
            [
                fmt_expr_x(x),
                "-base_bottom_z" if abs(z - 0.5) < 1e-4 else (
                    "-(base_bottom_z + 0.4 mm)" if abs(z - 0.9) < 1e-4 else "-seam_z"
                ),
            ]
            for (x, z) in pts_world
        ]
        cmds.append(cmd("sketch.create", plane="XZ", name=sk, offset=fmt_expr_y(st.y)))
        cmds.append(cmd("sketch.line", points=pts_xz, closed=True))
        cmds.append(cmd("sketch.finish"))
        outer_sections.append({"sketch": sk})
    cmds.append(cmd("solid.loft", sections=outer_sections, body_name="lower_chassis", name="LC_Outer_Loft"))

    # 2. Hollow interior cavity of lower chassis (Z = base_floor_top_z .. seam_z + 1.0)
    #    Uses stations S1..S11 inset by shell_thickness so perimeter wall is uniform 1.90 mm!
    inner_st = STATIONS[1:-1]  # S1 (-55) .. S11 (+57.5) -> leaves solid rounded nose/tail end walls
    inner_sections: list[dict[str, str]] = []
    for st in inner_st:
        sk = f"LC_In_{st.name}"
        xl = st.x_left * 0.945
        xr = st.x_right * 0.945
        pts_xz = [
            [fmt_expr_x(xl, +1.02), "-base_floor_top_z"],
            [fmt_expr_x(xr, -1.02), "-base_floor_top_z"],
            [fmt_expr_x(st.x_right * 0.965, -1.02), "-(seam_z + 1.0 mm)"],
            [fmt_expr_x(st.x_left * 0.965, +1.02), "-(seam_z + 1.0 mm)"],
        ]
        cmds.append(cmd("sketch.create", plane="XZ", name=sk, offset=fmt_expr_y(st.y)))
        cmds.append(cmd("sketch.line", points=pts_xz, closed=True))
        cmds.append(cmd("sketch.finish"))
        inner_sections.append({"sketch": sk})
    cmds.append(cmd("solid.loft", sections=inner_sections, operation="cut", targets=["lower_chassis"], name="LC_Interior_Cavity"))

    # 3. Left & Right stepped alignment lips (Z = base_floor_top_z - 0.5 .. seam_z + seam_step_height)
    #    Anchored solidly down to the lower chassis interior floor (Z=2.0..7.5) so lower_chassis is ONE monolithic solid!
    #    Inset cleanly inward by (shell_thickness + clearance_fit + 0.65 mm) along flanks (Y=-32..+40) for zero interference!
    lip_st = [s for s in STATIONS if -32.0 <= s.y <= 40.0]  # S3..S9
    for side_tag, is_left in [("L", True), ("R", False)]:
        lip_secs: list[dict[str, str]] = []
        for st in lip_st:
            sk_l = f"LC_Lip{side_tag}_{st.name}"
            if is_left:
                x_base = st.x_left * 0.965 + st.thumb_scoop * 0.55
                x_out = f"({x_base:.4f} mm * W_scale) + shell_thickness + clearance_fit + 0.65 mm"
                x_in = f"({x_base:.4f} mm * W_scale) + shell_thickness + clearance_fit + 1.85 mm"
            else:
                x_base = st.x_right * 0.965
                x_out = f"({x_base:.4f} mm * W_scale) - shell_thickness - clearance_fit - 0.65 mm"
                x_in = f"({x_base:.4f} mm * W_scale) - shell_thickness - clearance_fit - 1.85 mm"
            pts_l = [
                [x_out, "-(base_floor_top_z - 0.5 mm)"],
                [x_in, "-(base_floor_top_z - 0.5 mm)"],
                [x_in, "-(seam_z + seam_step_height)"],
                [x_out, "-(seam_z + seam_step_height)"],
            ]
            cmds.append(cmd("sketch.create", plane="XZ", name=sk_l, offset=fmt_expr_y(st.y)))
            cmds.append(cmd("sketch.line", points=pts_l, closed=True))
            cmds.append(cmd("sketch.finish"))
            lip_secs.append({"sketch": sk_l})
        cmds.append(cmd("solid.loft", sections=lip_secs, operation="join", targets=["lower_chassis"], name=f"LC_AlignLip_{side_tag}"))

    run_stage(client, "Phase B2a: Lower Chassis Shell & Alignment Lip", cmds)

    # Phase B2b: Features on Lower Chassis (aperture, lens pocket+collar, skate recesses, bosses, standoffs, ribs, USB-C notch)
    cmds2: list[dict[str, Any]] = []

    # 4. Optical Lens Seating Pocket (11.5 x 16.8 recessed 0.20 mm to Z=2.30 so LM19-LSI sits at Z=2.40 with 0.10 clearance!),
    #    Lens Retaining Collar (15.0 x 20.2 outer / 11.5 x 16.8 sharp inner, Z=2.0..3.8), and 10x12 R=2.5 Through Aperture!
    cmds2.extend([
        cmd("sketch.create", plane="XY", name="Sk_LC_LensCollar", offset="base_floor_top_z - 0.5 mm"),
        cmd("sketch.rectangle.rounded", p0=[-7.5, -10.1], p1=[7.5, 10.1], radius=2.0),
        cmd("sketch.rectangle.two_point", p0=[-5.75, -8.4], p1=[5.75, 8.4]),
        cmd("sketch.finish"),
        cmd("solid.extrude", sketch="Sk_LC_LensCollar", distance=1.8, operation="join", targets=["lower_chassis"], name="LC_Lens_Collar"),
        # Recessed seating pocket (Z=2.30..2.80) so lens_lm19_lsi bottom (Z=2.40) never overlaps chassis floor (Z=2.50)
        cmd("sketch.create", plane="XY", name="Sk_LC_LensPocket", offset="lens_z_height - 0.10 mm"),
        cmd("sketch.rectangle.two_point", p0=[-5.75, -8.4], p1=[5.75, 8.4]),
        cmd("sketch.finish"),
        cmd("solid.extrude", sketch="Sk_LC_LensPocket", distance=1.0, operation="cut", targets=["lower_chassis"], name="LC_Lens_SeatPocket"),
        # Optical sensor tracking window (10.0 x 12.0, R=2.5 through floor)
        cmd("sketch.create", plane="XY", name="Sk_LC_OptAperture", offset=0.0),
        cmd("sketch.rectangle.rounded", p0=[-5.0, -6.0], p1=[5.0, 6.0], radius=2.5),
        cmd("sketch.finish"),
        cmd("solid.extrude", sketch="Sk_LC_OptAperture", distance=3.5, operation="cut", targets=["lower_chassis"], name="LC_Optical_Aperture"),
    ])

    # 5. 6x PTFE Skate Recesses (0.30 mm deep: Z=0.50..0.80, +0.20 mm radial fit clearance)
    recess_specs = [
        ("Rec_fl", -19.0, +38.0, 10.4, 11.4, 4.2),
        ("Rec_fr", +19.0, +38.0, 10.4, 11.4, 4.2),
        ("Rec_rl", -19.0, -28.0, 10.4, 12.4, 4.2),
        ("Rec_rr", +19.0, -28.0, 10.4, 12.4, 4.2),
        ("Rec_heel", 0.0, -49.5, 22.4, 8.4, 3.7),
    ]
    cmds2.append(cmd("sketch.create", plane="XY", name="Sk_LC_SkateRecesses", offset=0.3))
    for _, cx, cy, w, h, rad in recess_specs:
        cmds2.append(cmd("sketch.rectangle.rounded", p0=[cx - w / 2, cy - h / 2], p1=[cx + w / 2, cy + h / 2], radius=rad))
    # Sensor ring skate recess: OD 20.4x22.4 (R=5.2) / ID 12.0x14.0 (R=3.0) -> 1.00 mm flat bearing margin outside 10x12 aperture!
    cmds2.append(cmd("sketch.rectangle.rounded", p0=[-10.2, -11.2], p1=[10.2, 11.2], radius=5.2))
    cmds2.append(cmd("sketch.rectangle.rounded", p0=[-6.0, -7.0], p1=[6.0, 7.0], radius=3.0))
    cmds2.append(cmd("sketch.finish"))
    cmds2.append(cmd("solid.extrude", sketch="Sk_LC_SkateRecesses", distance="base_bottom_z + skate_recess - 0.3 mm",
                     operation="cut", targets=["lower_chassis"], name="LC_Skate_Recesses"))

    # 6. Screw towers (Z=2.0..6.0) and PCB supports (OD 5.5, Z=2.0..4.965).
    towers = [
        ("ST_RL", "-boss_rear_x", "boss_rear_y"),
        ("ST_RR", "boss_rear_x", "boss_rear_y"),
        ("ST_FL", "-boss_front_x", "boss_front_y"),
        ("ST_FR", "boss_front_x", "boss_front_y"),
    ]
    for tid, bx, by in towers:
        cmds2.append(cmd("solid.cylinder", diameter="boss_od", height="seam_z - base_floor_top_z + 0.5 mm",
                         base=[bx, by, "base_floor_top_z - 0.5 mm"], operation="join", targets=["lower_chassis"], name=f"LC_{tid}_Boss"))

    standoffs = [
        ("PCB_M1", -19.5, -26.5),
        ("PCB_M2", +19.5, -26.5),
        ("PCB_M3", -19.5, +23.5),
        ("PCB_M4", +19.5, +23.5),
    ]
    for sid, sx, sy in standoffs:
        cmds2.append(cmd("solid.cylinder", diameter="pcb_standoff_od", height="pcb_standoff_top_z - base_floor_top_z + 0.5 mm",
                         base=[sx, sy, "base_floor_top_z - 0.5 mm"], operation="join", targets=["lower_chassis"], name=f"LC_{sid}_Standoff"))

    # 7. Internal Structural Reinforcement Ribs (1.20 mm wide, Z=2.0..4.4 — clear below PCB 5.0 & wheel 5.6!)
    ribs = [
        # Transverse rear rib connecting ST_RL <-> ST_RR
        ("Rib_Rear", 37.0, 1.2, 2.4, [-18.5, -40.6, 2.0]),
        # Transverse ribs fore/aft of sensor collar
        ("Rib_MidRear", 39.0, 1.2, 2.2, [-19.5, -14.6, 2.0]),
        ("Rib_MidFront", 39.0, 1.2, 2.2, [-19.5, +13.4, 2.0]),
        # Longitudinal rails tying screw towers & PCB standoffs
        ("Rib_LongL", 1.2, 63.5, 2.2, [-20.1, -40.0, 2.0]),
        ("Rib_LongR", 1.2, 63.5, 2.2, [+18.9, -40.0, 2.0]),
    ]
    for rname, rl, rw, rh, rcorner in ribs:
        cmds2.append(cmd("solid.box", length=rl, width=rw, height=rh, corner=rcorner,
                         operation="join", targets=["lower_chassis"], name=f"LC_{rname}"))

    # 8. Cut holes AFTER joins so ribs/bosses never fill them!
    #    - 4x ST_* M2 clearance through-holes (ID 2.30) + ISO 10642 90° countersink cones (OD 4.20 at Z=0.50 -> 1.80 at Z=1.70)
    for tid, bx, by in towers:
        cmds2.append(cmd("solid.cylinder", diameter="screw_clearance_dia", height="seam_z + 1.0 mm",
                         base=[bx, by, 0.0], operation="cut", targets=["lower_chassis"], name=f"LC_{tid}_ThroughHole"))
        # 90° countersink: radius goes from 2.10 at Z=0.50 to 0.90 at Z=1.70 (1.20 mm depth)
        cmds2.append(cmd("solid.cone", diameter="screw_csk_dia + 0.4 mm", top_diameter="screw_clearance_dia - 0.5 mm",
                         height=1.40, base=[bx, by, "base_bottom_z - 0.2 mm"],
                         operation="cut", targets=["lower_chassis"], name=f"LC_{tid}_CSK"))

    #    - Four PCB pilots: ID 1.75, depth 2.8 from the copper-aware support plane.
    for sid, sx, sy in standoffs:
        cmds2.append(cmd("solid.cylinder", diameter="pcb_pilot_dia", height=3.2,
                          base=[sx, sy, "pcb_standoff_top_z - 2.8 mm"], operation="cut", targets=["lower_chassis"], name=f"LC_{sid}_Pilot"))

    # 9. USB-C Front Lower Notch (12.4 W x 6.8 H stadium at Z=8.18 -> notches Z=4.78..6.00 in lower chassis)
    cmds2.extend([
        cmd("sketch.create", plane="XZ", name="Sk_LC_USBC_Notch", offset="mouse_length / 2 + 2.0 mm"),
        cmd("sketch.rectangle.rounded",
            p0=[-6.2, "-(usb_c_center_z + 3.4 mm)"],
            p1=[+6.2, "-(usb_c_center_z - 3.4 mm)"],
            radius=2.5),
        cmd("sketch.finish"),
        cmd("solid.extrude", sketch="Sk_LC_USBC_Notch", distance=10.0, direction="negative",
            operation="cut", targets=["lower_chassis"], name="LC_USBC_Cutout"),
    ])

    run_stage(client, "Phase B2b: Lower Chassis Features, Skates, Bosses & Ribs", cmds2)


def _build_shell_loft_cmds(
    prefix: str,
    stations: list[LoftStation],
    body_name: str,
    inner_stations_slice: slice,
    hollow_target_name: str | None = None,
) -> list[dict[str, Any]]:
    """Build a parametric ergonomic spline loft + analytical inward-normal hollow loft cut."""
    cmds: list[dict[str, Any]] = []
    outer_secs: list[dict[str, str]] = []
    for st in stations:
        sk = f"{prefix}_Out_{st.name}"
        pts_w = outer_section_points(st)
        pts_xz = [
            [fmt_expr_x(x), fmt_expr_z_for_xz(z, keep_seam_fixed=(i in (0, 8)))]
            for i, (x, z) in enumerate(pts_w)
        ]
        cmds.append(cmd("sketch.create", plane="XZ", name=sk, offset=fmt_expr_y(st.y)))
        cmds.append(cmd("sketch.spline.fit_point", points=pts_xz))
        cmds.append(cmd("sketch.line", points=[pts_xz[-1], pts_xz[0]]))
        cmds.append(cmd("sketch.finish"))
        outer_secs.append({"sketch": sk})
    cmds.append(cmd("solid.loft", sections=outer_secs, body_name=body_name, name=f"{prefix}_OuterLoft"))

    # Inner hollowing loft cut (offset inward analytically by shell_thickness!)
    in_st = stations[inner_stations_slice]
    # Compute offset vectors on full list so longitudinal slope is accurate at endpoints
    offset_idx_start = inner_stations_slice.start or 0
    inner_secs: list[dict[str, str]] = []
    for k, st in enumerate(in_st):
        full_idx = offset_idx_start + k
        sk = f"{prefix}_In_{st.name}"
        pts_w = outer_section_points(st)
        vecs = inner_offset_vectors(full_idx, stations)
        pts_xz = []
        for i, ((x, z), (dx, dz)) in enumerate(zip(pts_w, vecs)):
            if i in (0, 8):
                # Drop bottom of hollow cutter 1.5 mm BELOW seam_z so bottom opens cleanly!
                pts_xz.append([fmt_expr_x(x, dx), "-(seam_z - 1.5 mm)"])
            else:
                pts_xz.append([fmt_expr_x(x, dx), fmt_expr_z_for_xz(z, dz)])
        # For open front/rear end cuts on button sub-lofts, keep Y slightly extended if needed;
        # for main upper shell, S0 (-60) -> S12 (+60.6) stays cleanly inside CAP_TAIL (-61) & CAP_NOSE (+61)
        # Leave 1.9 mm wall at rear (-59.1) and front (+59.1)!
        y_off = st.y
        if k == 0 and st.y < -58.0:
            y_off = -58.8
        elif k == len(in_st) - 1 and st.y > 58.0:
            y_off = +58.9
        cmds.append(cmd("sketch.create", plane="XZ", name=sk, offset=fmt_expr_y(y_off)))
        cmds.append(cmd("sketch.spline.fit_point", points=pts_xz))
        cmds.append(cmd("sketch.line", points=[pts_xz[-1], pts_xz[0]]))
        cmds.append(cmd("sketch.finish"))
        inner_secs.append({"sketch": sk})

    cmds.append(cmd("solid.loft", sections=inner_secs, operation="cut",
                    targets=[hollow_target_name or body_name], name=f"{prefix}_InnerHollow"))
    return cmds


def _build_fixed_offset_loft_cmds(
    prefix: str,
    stations: list[LoftStation],
    body_name: str,
    inward_mm: float,
    bottom_z_expr: str = "-(seam_z - 0.5 mm)",
) -> list[dict[str, Any]]:
    """Build a solid loft offset inward (positive) or outward (negative) by a fixed mm distance from outer skin."""
    cmds: list[dict[str, Any]] = []
    secs: list[dict[str, str]] = []
    for idx, st in enumerate(stations):
        sk = f"{prefix}_{st.name}"
        pts_w = outer_section_points(st)
        vecs = fixed_offset_vectors(idx, stations)
        pts_xz = []
        for i, ((x, z), (nx, nz)) in enumerate(zip(pts_w, vecs)):
            dx = nx * inward_mm
            dz = nz * inward_mm
            x_base = f"{x:.4f} mm * W_scale" if abs(x) > 1e-6 else "0 mm"
            x_expr = f"({x_base}) + ({dx:.4f} mm)"
            if i in (0, 8):
                z_expr = bottom_z_expr
            else:
                z_rel = z - SEAM_Z
                z_expr = f"-(seam_z + {z_rel:.4f} mm * H_scale + ({dz:.4f} mm))"
            pts_xz.append([x_expr, z_expr])
        # Inset tail/nose end caps longitudinally when shrinking inward
        y_off = st.y
        if inward_mm > 0:
            if idx == 0 and st.y <= -60.5:
                y_off = st.y + inward_mm
            elif idx == len(stations) - 1 and st.y >= 60.5:
                y_off = st.y - inward_mm
        cmds.append(cmd("sketch.create", plane="XZ", name=sk, offset=fmt_expr_y(y_off)))
        cmds.append(cmd("sketch.spline.fit_point", points=pts_xz))
        cmds.append(cmd("sketch.line", points=[pts_xz[-1], pts_xz[0]]))
        cmds.append(cmd("sketch.finish"))
        secs.append({"sketch": sk})
    cmds.append(cmd("solid.loft", sections=secs, body_name=body_name, name=f"{prefix}_Loft"))
    return cmds


def build_upper_shell(client: SolidCraftMCPClient) -> None:
    """Phase B3: Ergonomic Sculpted Upper Shell + Symmetric Split, Skin-Clipped Bosses & Light Baffles."""
    all_st = [CAP_TAIL] + STATIONS + [CAP_NOSE]
    # Inner hollow runs over S0..S12 (indices 1..-1), leaving solid 1.9 mm nose & tail caps!
    cmds = _build_shell_loft_cmds("US", all_st, "upper_shell", slice(1, -1))
    run_stage(client, "Phase B3a: Upper Shell Ergonomic Hollow Loft", cmds)

    # Phase B3b: Symmetric button windows (Y>=18.5 mm), Scroll Slot, USB-C Cutout, Side Button Cutouts,
    #            plus skin-clipped internal structures (4x M2 bosses, gussets, anchors, side-PCB mounts, light baffles)
    #            so outer-skin poke-through is GEOMETRICALLY IMPOSSIBLE!
    cmds2: list[dict[str, Any]] = []

    # 1. Clean, SYMMETRIC transverse button split at Y = 18.5 mm for BOTH Left & Right buttons!
    #    Leaves solid 1.6 mm bridge behind btn_left above btn_side_fwd (Y_cutout_max = 16.9), Center Bezel (X=-5.8..+5.8),
    #    and continuous fixed lower front skirt (Z=6..12) holding SB_FL/FR and USB-C collar!
    cmds2.extend([
        cmd("sketch.create", plane="XY", name="Sk_US_BtnWindows", offset=12.0),
        cmd("sketch.rectangle.two_point", p0=[-42.0, 18.5], p1=[-5.8, 65.0]),
        cmd("sketch.rectangle.two_point", p0=[+5.8, 18.5], p1=[+42.0, 65.0]),
        cmd("sketch.finish"),
        cmd("solid.extrude", sketch="Sk_US_BtnWindows", distance=35.0,
            operation="cut", targets=["upper_shell"], name="US_Button_Windows"),
    ])

    # 2. Scroll Wheel Cutout in Center Bezel (X: -4.5..+4.5 -> 0.70 mm/side clearance to 7.60 mm wheel & 1.30 mm rail!)
    cmds2.extend([
        cmd("sketch.create", plane="XY", name="Sk_US_WheelSlot", offset=12.0),
        cmd("sketch.rectangle.rounded", p0=[-4.5, 16.5], p1=[4.5, 43.0], radius=2.0),
        cmd("sketch.finish"),
        cmd("solid.extrude", sketch="Sk_US_WheelSlot", distance=35.0,
            operation="cut", targets=["upper_shell"], name="US_Scroll_Wheel_Slot"),
    ])

    # 3. USB-C Stadium Cutout at Front Nose (12.4 W x 6.8 H, R=2.5 @ Z=8.18 -> Z=4.78..11.58)
    cmds2.extend([
        cmd("sketch.create", plane="XZ", name="Sk_US_USBC", offset="mouse_length / 2 + 2.0 mm"),
        cmd("sketch.rectangle.rounded",
            p0=[-6.2, "-(usb_c_center_z + 3.4 mm)"],
            p1=[+6.2, "-(usb_c_center_z - 3.4 mm)"],
            radius=2.5),
        cmd("sketch.finish"),
        cmd("solid.extrude", sketch="Sk_US_USBC", distance=10.0, direction="negative",
            operation="cut", targets=["upper_shell"], name="US_USBC_Cutout"),
    ])

    # 4. Side Button Cutouts on -X Thumb Wall (Back: Y=-4.5, Z=21.5; Fwd: Y=+10.5, Z=22.0; 12.8 x 6.0 rounded)
    cmds2.extend([
        cmd("sketch.create", plane="YZ", name="Sk_US_SideBtnCuts", offset=-38.0),
        cmd("sketch.rectangle.rounded", p0=[-4.5 - 6.4, 21.5 - 3.0], p1=[-4.5 + 6.4, 21.5 + 3.0], radius=2.2),
        cmd("sketch.rectangle.rounded", p0=[+10.5 - 6.4, 22.0 - 3.0], p1=[+10.5 + 6.4, 22.0 + 3.0], radius=2.2),
        cmd("sketch.finish"),
        cmd("solid.extrude", sketch="Sk_US_SideBtnCuts", distance=13.0,
            operation="cut", targets=["upper_shell"], name="US_Side_Button_Cutouts"),
    ])

    run_stage(client, "Phase B3b: Upper Shell Symmetric Windows & Cutouts", cmds2)

    # Phase B3c: Build ALL internal structures of upper_shell, deterministically clip against -0.65 mm inset skin loft
    #            (making external poke-through geometrically impossible AND guaranteeing monolithic fusion!), then join & drill!
    cmds3: list[dict[str, Any]] = []
    # Build -0.65 mm inset outer-skin envelope clipper
    cmds3.extend(_build_fixed_offset_loft_cmds("US_Clip", all_st, "_us_skin_clip", inward_mm=0.65, bottom_z_expr="-seam_z"))

    # Start temporary internal-structures body with SB_RL tower, then join all other internal ribs/bosses/anchors into it
    cmds3.extend([
        # Rear screw bosses SB_RL / SB_RR (+-18.5, -40.0) rising well into roof (skin-clip trims top flush inside wall!)
        cmd("solid.cylinder", diameter="boss_od", height=24.0,
            base=["-boss_rear_x", "boss_rear_y", "seam_z"], body_name="_us_int", name="US_SB_RL_Raw"),
        cmd("solid.cylinder", diameter="boss_od", height=24.0,
            base=["boss_rear_x", "boss_rear_y", "seam_z"], operation="join", targets=["_us_int"], name="US_SB_RR_Raw"),
        # Rear boss lateral gussets extending into outer wall (clipped cleanly inside skin!)
        cmd("solid.box", length=11.0, width=1.4, height=13.0,
            corner=[-29.0, "boss_rear_y - 0.7 mm", "seam_z"], operation="join", targets=["_us_int"], name="US_SB_RL_Gusset"),
        cmd("solid.box", length=11.0, width=1.4, height=13.0,
            corner=[+18.0, "boss_rear_y - 0.7 mm", "seam_z"], operation="join", targets=["_us_int"], name="US_SB_RR_Gusset"),
        # Front screw bosses SB_FL / SB_FR (+-20.0, +48.0, Z=6.0..11.60) + skirt bridges into fixed lower skirt
        cmd("solid.cylinder", diameter="boss_od", height=5.6,
            base=["-boss_front_x", "boss_front_y", "seam_z"], operation="join", targets=["_us_int"], name="US_SB_FL_Raw"),
        cmd("solid.cylinder", diameter="boss_od", height=5.6,
            base=["boss_front_x", "boss_front_y", "seam_z"], operation="join", targets=["_us_int"], name="US_SB_FR_Raw"),
        cmd("solid.box", length=10.0, width=2.4, height=5.6,
            corner=[-29.5, "boss_front_y - 1.2 mm", "seam_z"], operation="join", targets=["_us_int"], name="US_SB_FL_Bridge"),
        cmd("solid.box", length=10.0, width=2.4, height=5.6,
            corner=[+19.5, "boss_front_y - 1.2 mm", "seam_z"], operation="join", targets=["_us_int"], name="US_SB_FR_Bridge"),
        # Button-Hinge Anchor Posts at (+-13.5, +13.0) behind the Y=18.5 symmetric split, dropping down to Z=23.6!
        cmd("solid.cylinder", diameter=5.0, height=14.0,
            base=[-13.5, 13.0, 23.6], operation="join", targets=["_us_int"], name="US_BtnAnchorL_Raw"),
        cmd("solid.cylinder", diameter=5.0, height=14.0,
            base=[+13.5, 13.0, 23.6], operation="join", targets=["_us_int"], name="US_BtnAnchorR_Raw"),
        # Side Sub-PCB Mounting Cradle Tabs extending well into -X wall (clipped cleanly inside skin -> 100% monolithic!)
        # Z=14.5..19.2 stays 0.50 mm below btn_side_fwd flange (19.7) and Y=17.2 clears flange front (17.0)!
        cmd("solid.box", length=13.0, width=1.5, height=4.7,
            corner=[-33.0, -14.0, 14.5], operation="join", targets=["_us_int"], name="US_SidePCBMount_Rear"),
        cmd("solid.box", length=13.0, width=1.5, height=4.7,
            corner=[-33.0, +17.2, 14.5], operation="join", targets=["_us_int"], name="US_SidePCBMount_Front"),
        # Matte-charcoal internal light baffle shelves behind the Y=18.5..19.3 button slit AND Z=12.0..12.8 side skirt gap
        # Narrowed in X (-26.0..-6.2 and +7.4..+26.0) so they clear btn_left/btn_right curved side walls by >1.8 mm!
        cmd("solid.box", length=19.8, width=3.4, height=1.6,
            corner=[-26.0, 17.2, 18.8], operation="join", targets=["_us_int"], name="US_SplitBaffle_L"),
        cmd("solid.box", length=18.6, width=3.4, height=1.6,
            corner=[+7.4, 17.2, 18.8], operation="join", targets=["_us_int"], name="US_SplitBaffle_R"),
        # Connect rear of split baffles (Y=17.2..18.2, safely behind Y=18.5!) outward into upper_shell inner side walls
        cmd("solid.box", length=6.0, width=1.0, height=1.6,
            corner=[-31.0, 17.2, 18.8], operation="join", targets=["_us_int"], name="US_SplitBaffleTie_L"),
        cmd("solid.box", length=6.0, width=1.0, height=1.6,
            corner=[+25.0, 17.2, 18.8], operation="join", targets=["_us_int"], name="US_SplitBaffleTie_R"),
        # Lower front skirt inner shadow curtains along left & right flanks (Y=20..44, Z=10.5..13.6, clear of buttons & switches)
        cmd("solid.box", length=1.4, width=24.0, height=3.2,
            corner=[-26.2, 20.0, 10.4], operation="join", targets=["_us_int"], name="US_SkirtCurtain_L"),
        cmd("solid.box", length=1.4, width=24.0, height=3.2,
            corner=[+24.8, 20.0, 10.4], operation="join", targets=["_us_int"], name="US_SkirtCurtain_R"),
        # Tie skirt curtains cleanly down into fixed lower skirt (Z=6..12) via narrow bottom web
        cmd("solid.box", length=4.5, width=24.0, height=2.0,
            corner=[-29.5, 20.0, 9.6], operation="join", targets=["_us_int"], name="US_SkirtCurtainWeb_L"),
        cmd("solid.box", length=4.5, width=24.0, height=2.0,
            corner=[+25.0, 20.0, 9.6], operation="join", targets=["_us_int"], name="US_SkirtCurtainWeb_R"),
        # Intersect ALL internal features with -0.65 mm inset skin envelope -> ZERO poke-through guaranteed!
        cmd("solid.combine", target="_us_int", tools=["_us_skin_clip"], operation="intersect", name="US_Clip_Internals"),
        # Join cleanly clipped internals into upper_shell!
        cmd("solid.combine", target="upper_shell", tools=["_us_int"], operation="join", name="US_Join_Internals"),
    ])

    # Cut 4x M2 heat-set insert blind holes (ID 3.20, depth 4.80 from Z=6.0) & 2x button anchor pilot holes AFTER joining!
    for sid, bx, by in [
        ("SB_RL", "-boss_rear_x", "boss_rear_y"),
        ("SB_RR", "boss_rear_x", "boss_rear_y"),
        ("SB_FL", "-boss_front_x", "boss_front_y"),
        ("SB_FR", "boss_front_x", "boss_front_y"),
    ]:
        cmds3.append(cmd("solid.cylinder", diameter="insert_hole_dia", height="insert_hole_depth + 0.5 mm",
                         base=[bx, by, "seam_z - 0.5 mm"], operation="cut", targets=["upper_shell"], name=f"US_{sid}_InsertHole"))
    for sid, px in [("BtnAnchorL", -13.5), ("BtnAnchorR", +13.5)]:
        cmds3.append(cmd("solid.cylinder", diameter=1.75, height=4.0,
                         base=[px, 13.0, 23.4], operation="cut", targets=["upper_shell"], name=f"US_{sid}_Pilot"))

    run_stage(client, "Phase B3c: Upper Shell Skin-Clipped Bosses, Anchors & Baffles", cmds3)


def build_buttons(client: SolidCraftMCPClient) -> None:
    """Phase B4: Symmetric Skin-Clipped L/R Main Buttons + Sculpted Contoured Thumb Side Buttons."""
    front_st = STATIONS[6:] + [CAP_NOSE]  # S6 (0.0) .. S12 (+60.6), CAP_NOSE (+61.0)

    # 1. Left Mouse Button (`btn_left`): symmetric split at Y=18.5+button_gap (19.3), X<=-(5.8+button_gap) (-6.6), Z>=12.8
    cmds_l = _build_shell_loft_cmds("BL", front_st, "btn_left", slice(0, -1))
    cmds_l.extend(_build_fixed_offset_loft_cmds("BL_Clip", front_st, "_bl_skin_clip", inward_mm=0.65, bottom_z_expr="-seam_z"))
    cmds_l.extend([
        cmd("solid.box", length=35.4, width=44.0, height=34.0,
            corner=[-42.0, "18.5 mm + button_gap", "12.0 mm + button_gap"],
            operation="intersect", targets=["btn_left"], name="BL_Trim_Envelope"),
        # Build internal bridge + switch actuator stem into temp body, clip against -0.65 mm inset skin -> ZERO poke-through!
        cmd("solid.box", length=5.0, width=5.0, height=13.0,
            corner=["-main_sw_x - 2.5 mm", "main_sw_y + 3.5 mm - 2.5 mm", "pcb_top_z + main_sw_fp + button_preload_gap"],
            body_name="_bl_int", name="BL_Actuator_Raw"),
        cmd("solid.box", length=5.0, width=2.2, height=14.0,
            corner=[-16.0, 19.8, 22.8], operation="join", targets=["_bl_int"], name="BL_Bridge_Raw"),
        cmd("solid.combine", target="_bl_int", tools=["_bl_skin_clip"], operation="intersect", name="BL_Clip_Internals"),
        cmd("solid.combine", target="btn_left", tools=["_bl_int"], operation="join", name="BL_Join_Internals"),
        # Rear flex hinge leaf (X=-16.5..-10.5, Y=+10.8..+21.8, Z=21.8..23.4 -> 0.20 mm below BtnAnchorL 23.6!)
        cmd("solid.box", length=6.0, width=11.0, height=1.6,
            corner=[-16.5, 10.8, 21.8], operation="join", targets=["btn_left"], name="BL_Hinge_Leaf"),
        # M2 mounting hole matching BtnAnchorL (-13.5, +13.0)
        cmd("solid.cylinder", diameter=2.3, height=3.0,
            base=[-13.5, 13.0, 21.2], operation="cut", targets=["btn_left"], name="BL_Hinge_Hole"),
    ])
    run_stage(client, "Phase B4a: Left Mouse Button (btn_left)", cmds_l)

    # 2. Right Mouse Button (`btn_right`): 100% symmetric split at Y=18.5+button_gap (19.3), X>=+6.6, Z>=12.8
    cmds_r = _build_shell_loft_cmds("BR", front_st, "btn_right", slice(0, -1))
    cmds_r.extend(_build_fixed_offset_loft_cmds("BR_Clip", front_st, "_br_skin_clip", inward_mm=0.65, bottom_z_expr="-seam_z"))
    cmds_r.extend([
        cmd("solid.box", length=35.4, width=44.0, height=34.0,
            corner=["5.8 mm + button_gap", "18.5 mm + button_gap", "12.0 mm + button_gap"],
            operation="intersect", targets=["btn_right"], name="BR_Trim_Envelope"),
        # Internal bridge + switch actuator stem clipped against -0.65 mm inset skin -> ZERO poke-through!
        cmd("solid.box", length=5.0, width=5.0, height=11.0,
            corner=["main_sw_x - 2.5 mm", "main_sw_y + 3.5 mm - 2.5 mm", "pcb_top_z + main_sw_fp + button_preload_gap"],
            body_name="_br_int", name="BR_Actuator_Raw"),
        cmd("solid.box", length=5.0, width=2.2, height=12.0,
            corner=[+11.0, 19.8, 22.8], operation="join", targets=["_br_int"], name="BR_Bridge_Raw"),
        cmd("solid.combine", target="_br_int", tools=["_br_skin_clip"], operation="intersect", name="BR_Clip_Internals"),
        cmd("solid.combine", target="btn_right", tools=["_br_int"], operation="join", name="BR_Join_Internals"),
        # Rear flex hinge leaf (X=+10.5..+16.5, Y=+10.8..+21.8, Z=21.8..23.4)
        cmd("solid.box", length=6.0, width=11.0, height=1.6,
            corner=[+10.5, 10.8, 21.8], operation="join", targets=["btn_right"], name="BR_Hinge_Leaf"),
        # M2 mounting hole matching BtnAnchorR (+13.5, +13.0)
        cmd("solid.cylinder", diameter=2.3, height=3.0,
            base=[+13.5, 13.0, 21.2], operation="cut", targets=["btn_right"], name="BR_Hinge_Hole"),
    ])
    run_stage(client, "Phase B4b: Right Mouse Button (btn_right)", cmds_r)

    # 3. Sculpted Contoured Thumb Side Buttons (`btn_side_back` @ Y=-4.5, Z=21.5; `btn_side_fwd` @ Y=+10.5, Z=22.0)
    #    Outer faces intersected with a +1.50 mm outward-offset copy of the outer thumb-wall loft (S3..S8)
    #    with a sleek -8° outward bevel taper so both buttons flow smoothly with the curved thumb cradle!
    thumb_st = STATIONS[3:9]  # S3 (-28) .. S8 (+30)
    cmds_s: list[dict[str, Any]] = []
    for idx_b, (bname, cy, cz, x_flange, fl_hy, fl_hz) in enumerate([
        ("btn_side_back", -4.5, 21.5, -26.80, 6.7, 3.1),
        ("btn_side_fwd", +10.5, 22.0, -25.60, 6.5, 2.3),
    ]):
        clip_name = f"_sb_outer_clip_{idx_b}"
        cmds_s.extend(_build_fixed_offset_loft_cmds(f"SBClip{idx_b}", thumb_st, clip_name, inward_mm=-1.50, bottom_z_expr="-seam_z"))
        flange_t = 0.70
        stem_x_start = round(x_flange + flange_t - 0.10, 2)
        stem_len = round(-24.80 - stem_x_start, 2)
        cmds_s.extend([
            # Extrude rounded pill cap outward along -X from flange with subtle -6 deg ergonomic taper
            cmd("sketch.create", plane="YZ", name=f"Sk_{bname}_Cap", offset=x_flange + 0.15),
            cmd("sketch.rectangle.rounded", p0=[cy - 5.9, cz - 2.55], p1=[cy + 5.9, cz + 2.55], radius=1.9),
            cmd("sketch.finish"),
            cmd("solid.extrude", sketch=f"Sk_{bname}_Cap", distance=12.0, direction="negative",
                taper=-6.0, body_name=bname, name=f"{bname}_CapRaw"),
            # Intersect with +1.50 mm outward-offset ergonomic loft -> compound-curved contoured thumb face!
            cmd("solid.combine", target=bname, tools=[clip_name], operation="intersect", name=f"{bname}_ContourTrim"),
            # Internal captive retention flange
            cmd("sketch.create", plane="YZ", name=f"Sk_{bname}_Flange", offset=x_flange),
            cmd("sketch.rectangle.rounded", p0=[cy - fl_hy, cz - fl_hz], p1=[cy + fl_hy, cz + fl_hz], radius=1.2),
            cmd("sketch.finish"),
            cmd("solid.extrude", sketch=f"Sk_{bname}_Flange", distance=flange_t, operation="join", targets=[bname], name=f"{bname}_Flange"),
        ])
        if stem_len > 0.10:
            cmds_s.append(cmd("solid.box", length=stem_len, width=3.4, height=2.8,
                              corner=[stem_x_start, cy - 1.7, cz - 1.4],
                              operation="join", targets=[bname], name=f"{bname}_Stem"))
    run_stage(client, "Phase B4c: Sculpted Contoured Side Thumb Buttons", cmds_s)


def build_scroll_wheel_and_cradle(client: SolidCraftMCPClient) -> None:
    """Phase B5: 6-Spoke Knurled Scroll Wheel + Pivotable Middle-Click Scroll Cradle."""
    cmds: list[dict[str, Any]] = []

    # 1. Scroll Wheel main rim & hub (OD 24.0, width 7.6 @ X=-3.8..+3.8, centered at Y=30, Z=17.6)
    cmds.extend([
        cmd("solid.cylinder", diameter="wheel_od", height="wheel_width",
            base=["-wheel_width / 2", "wheel_y", "wheel_z"], axis=[1, 0, 0],
            body_name="scroll_wheel", name="SW_OuterRim"),
        # Recessed hub pockets on both sides (leaves sleek 2.4 mm center web & 2.6 mm outer tire wall!)
        cmd("solid.cylinder", diameter="wheel_od - 5.2 mm", height=2.6,
            base=["-wheel_width / 2 - 0.1 mm", "wheel_y", "wheel_z"], axis=[1, 0, 0],
            operation="cut", targets=["scroll_wheel"], name="SW_RecessL"),
        cmd("solid.cylinder", diameter="wheel_od - 5.2 mm", height=2.6,
            base=["wheel_width / 2 - 2.5 mm", "wheel_y", "wheel_z"], axis=[1, 0, 0],
            operation="cut", targets=["scroll_wheel"], name="SW_RecessR"),
        # Re-join solid center hub boss (OD 6.6, full width 7.6)
        cmd("solid.cylinder", diameter=6.6, height="wheel_width",
            base=["-wheel_width / 2", "wheel_y", "wheel_z"], axis=[1, 0, 0],
            operation="join", targets=["scroll_wheel"], name="SW_CenterHub"),
        # 6 lightweight circular spoke cutouts patterned around wheel axis!
        cmd("solid.cylinder", diameter=4.2, height="wheel_width + 1.0 mm",
            base=["-wheel_width / 2 - 0.5 mm", "wheel_y + 6.4 mm", "wheel_z"], axis=[1, 0, 0],
            operation="cut", targets=["scroll_wheel"], name="SW_SpokeCut1"),
        cmd("solid.pattern.circular", features=["SW_SpokeCut1"],
            axis={"origin": [0.0, "wheel_y", "wheel_z"], "dir": [1, 0, 0]},
            count=6, name="SW_SpokePattern"),
        # 24 tactile grip notches around outer circumference!
        cmd("solid.cylinder", diameter=1.0, height="wheel_width - 1.2 mm",
            base=["-wheel_width / 2 + 0.6 mm", "wheel_y", "wheel_z + wheel_od / 2 + 0.15 mm"], axis=[1, 0, 0],
            operation="cut", targets=["scroll_wheel"], name="SW_TreadNotch1"),
        cmd("solid.pattern.circular", features=["SW_TreadNotch1"],
            axis={"origin": [0.0, "wheel_y", "wheel_z"], "dir": [1, 0, 0]},
            count=24, name="SW_TreadPattern"),
        # Left Hexagonal Axle Shaft (1.74 mm across flats -> circumscribed radius 0.87 mm) mating into scroll_encoder!
        cmd("sketch.create", plane="YZ", name="Sk_SW_HexAxle", offset=-9.0),
        cmd("sketch.polygon.circumscribed", center=["wheel_y", "wheel_z"], sides=6, radius=0.87),
        cmd("sketch.finish"),
        cmd("solid.extrude", sketch="Sk_SW_HexAxle", distance=5.6,
            operation="join", targets=["scroll_wheel"], name="SW_Hex_Axle"),
        # Right Cylindrical Pivot Stub (OD 2.40, X=+3.8..+6.7) resting in scroll_cradle yoke!
        cmd("solid.cylinder", diameter=2.40, height=3.2,
            base=["wheel_width / 2 - 0.3 mm", "wheel_y", "wheel_z"], axis=[1, 0, 0],
            operation="join", targets=["scroll_wheel"], name="SW_Right_PivotStub"),
    ])

    # 2. Pivotable Scroll Cradle (`scroll_cradle`): right-side bearing yoke + rear pivot post + middle-click actuator
    cmds.extend([
        # Rear pivot anchor post seated cleanly on PCB top (+6.5, +15.8, Z=6.65..17.6, 0.05 mm clear of PCB!)
        cmd("solid.box", length=2.4, width=3.2, height=11.0,
            corner=[4.6, 14.2, "pcb_top_z + 0.05 mm"],
            body_name="scroll_cradle", name="SC_RearPost"),
        # Flexible cantilever beam forward to bearing yoke (X=4.6..6.8, Y=15.0..30.0, Z=15.8..19.4)
        cmd("solid.box", length=2.2, width=15.5, height=3.6,
            corner=[4.6, 15.0, "wheel_z - 1.8 mm"],
            operation="join", targets=["scroll_cradle"], name="SC_Arm"),
        # Circular bearing yoke around right wheel axle stub (OD 5.4, X=4.6..6.8)
        cmd("solid.cylinder", diameter=5.4, height=2.2,
            base=[4.6, "wheel_y", "wheel_z"], axis=[1, 0, 0],
            operation="join", targets=["scroll_cradle"], name="SC_BearingYoke"),
        # Lateral actuator tab reaching over switch_middle (+8.5, +30.0) and dropping down to Z=13.95 (0.05 mm above FP 13.90!)
        cmd("solid.box", length=4.2, width=4.4, height=2.2,
            corner=[6.2, "wheel_y - 2.2 mm", "wheel_z - 1.8 mm"],
            operation="join", targets=["scroll_cradle"], name="SC_ClickBridge"),
        cmd("solid.box", length=3.2, width=3.6, height="wheel_z - 1.8 mm - 13.95 mm + 0.4 mm",
            corner=[6.9, "wheel_y - 1.8 mm", 13.95],
            operation="join", targets=["scroll_cradle"], name="SC_ClickPad"),
        # Cut bearing yoke through-bore (ID 2.70 -> 0.15 mm radial clearance around Ø2.40 wheel stub!)
        cmd("solid.cylinder", diameter=2.70, height=3.0,
            base=[4.2, "wheel_y", "wheel_z"], axis=[1, 0, 0],
            operation="cut", targets=["scroll_cradle"], name="SC_BearingBore"),
    ])

    run_stage(client, "Phase B5: Scroll Wheel & Middle-Click Cradle", cmds)


def check_and_fix_geometry(client: SolidCraftMCPClient) -> dict[str, Any]:
    """Run immediate interference check and inspect any subtle overlaps before assembly."""
    print("\n[CHECK] Running full-model interference check...")
    inter = client.call_command("inspect.interference", {})
    cnt = inter.get("count", -1) if isinstance(inter, dict) else -1
    print(f"  Interference count: {cnt}, unchecked: {inter.get('unchecked', []) if isinstance(inter, dict) else '?'}")
    if cnt > 0:
        for item in inter.get("interferences", []):
            print(f"   ! OVERLAP: {item.get('a')} <-> {item.get('b')} vol={item.get('volume_mm3', item.get('volume'))} intent={item.get('intent')}")
    return inter


def organize_assembly_materials_printfaces(client: SolidCraftMCPClient) -> None:
    """Phase C: Organize components, joints, PBR studio materials, and FDM print faces."""
    # 1. Assign realistic PBR studio materials BEFORE moving into components (body names resolve cleanly)
    pbr_cmds = [
        # Matte Charcoal Slate Upper Shell & Main Buttons (industrial stealth finish)
        cmd("appearance.assign", bodies=["upper_shell"], color="#252930", opacity=1.0,
            pbr={"metallic": 0.05, "roughness": 0.42, "dielectric_ior": 1.5}),
        cmd("appearance.assign", bodies=["btn_left", "btn_right"], color="#2e333c", opacity=1.0,
            pbr={"metallic": 0.05, "roughness": 0.36, "dielectric_ior": 1.5}),
        # Slightly darker tactical Lower Chassis
        cmd("appearance.assign", bodies=["lower_chassis"], color="#1b1e24", opacity=1.0,
            pbr={"metallic": 0.05, "roughness": 0.50, "dielectric_ior": 1.5}),
        # Crisp anodized-accent Side Buttons & Scroll Cradle (subtle burnt orange/amber accent or slate-silver)
        cmd("appearance.assign", bodies=["btn_side_back", "btn_side_fwd"], color="#d96b27", opacity=1.0,
            pbr={"metallic": 0.15, "roughness": 0.32, "dielectric_ior": 1.5}),
        cmd("appearance.assign", bodies=["scroll_wheel"], color="#3b424d", opacity=1.0,
            pbr={"metallic": 0.25, "roughness": 0.38, "dielectric_ior": 1.5}),
        cmd("appearance.assign", bodies=["scroll_cradle"], color="#4d5563", opacity=1.0,
            pbr={"metallic": 0.05, "roughness": 0.45, "dielectric_ior": 1.5}),
        # Matte dark emerald FR-4 PCBs
        cmd("appearance.assign", bodies=["pcb_main", "pcb_side_carrier"], color="#145c3c", opacity=1.0,
            pbr={"metallic": 0.10, "roughness": 0.38, "dielectric_ior": 1.55}),
        # Electronic IC / Switch / Lens / Metallic USB-C materials
        cmd("appearance.assign", bodies=["sensor_pmw3360", "mcu_rp2040"], color="#181a1e", opacity=1.0,
            pbr={"metallic": 0.08, "roughness": 0.40, "dielectric_ior": 1.5}),
        cmd("appearance.assign", bodies=["lens_lm19_lsi"], color="#9cc8e6", opacity=0.65),
        cmd("appearance.assign", bodies=["switch_left", "switch_right", "switch_side_back", "switch_side_fwd"],
            color="#202530", opacity=1.0, pbr={"metallic": 0.05, "roughness": 0.45, "dielectric_ior": 1.5}),
        cmd("appearance.assign", bodies=["switch_middle"], color="#3c4654", opacity=1.0,
            pbr={"metallic": 0.05, "roughness": 0.45, "dielectric_ior": 1.5}),
        cmd("appearance.assign", bodies=["scroll_encoder", "usb_c_port"], color="#b8c0cc", opacity=1.0,
            pbr={"metallic": 0.85, "roughness": 0.25, "dielectric_ior": 1.5}),
        # Translucent cyan/amber Future Wireless LiPo Battery Keep-Out Zone
        cmd("appearance.assign", bodies=["battery_keepout"], color="#3b9eff", opacity=0.35),
        # Virgin White PTFE Skates
        cmd("appearance.assign", bodies=["skate_fl", "skate_fr", "skate_rl", "skate_rr", "skate_heel", "skate_sensor"],
            color="#f2f4f7", opacity=1.0, pbr={"metallic": 0.0, "roughness": 0.22, "dielectric_ior": 1.38}),
    ]
    run_stage(client, "Phase C1: Studio PBR Materials & Appearances", pbr_cmds)

    # 2. Mark FDM Print Faces on all 3D-printable enclosure/mechanical parts!
    #    - lower_chassis prints flat on its bottom face Z=0.50
    #    - upper_shell prints inverted or upright on its flat seam rim Z=6.00 (flat seam rim gives clean bed adhesion!)
    #    - btn_left / btn_right print on their flat hinge/pad face or side edge
    #    - scroll_wheel prints flat on its side rim face X=-3.80
    #    - scroll_cradle prints flat on its bottom post face Z=6.65
    #    - btn_side_back / btn_side_fwd print flat on their inner flange face
    x_wb = interp_wall_x_left(-4.5, 21.5)
    x_wf = interp_wall_x_left(+10.5, 22.0)
    pf_cmds = [
        cmd("body.print_face", body="lower_chassis", point=[0.0, -35.0, 0.50]),
        cmd("body.print_face", body="upper_shell", point=[0.0, -58.0, 6.00]),
        cmd("body.print_face", body="btn_left", point=[-13.5, 13.0, 21.8]),
        cmd("body.print_face", body="btn_right", point=[+13.5, 13.0, 21.8]),
        # Flat rear/bottom end of internal retention flange (clear of stem) so contoured thumb buttons lay flat on bed!
        cmd("body.print_face", body="btn_side_back", point=[-26.10, -9.0, 21.5]),
        cmd("body.print_face", body="btn_side_fwd", point=[-24.90, +6.0, 22.0]),
        cmd("body.print_face", body="scroll_wheel", point=[-3.80, 30.0, 26.0]),
        cmd("body.print_face", body="scroll_cradle", point=[5.8, 15.8, 6.65]),
    ]
    run_stage(client, "Phase C2: FDM Print Face Tagging", pf_cmds)

    # 3. Organize into logical Assembly Components + Grounding + As-Built Joints!
    asm_cmds = [
        cmd("component.create", name="Lower_Chassis", parent="root", activate=False, grounded=True),
        cmd("component.create", name="Upper_Shell", parent="root", activate=False, grounded=False),
        cmd("component.create", name="Main_Buttons", parent="root", activate=False, grounded=False),
        cmd("component.create", name="Side_Buttons", parent="root", activate=False, grounded=False),
        cmd("component.create", name="Scroll_Wheel_Asm", parent="root", activate=False, grounded=False),
        cmd("component.create", name="Scroll_Cradle_Asm", parent="root", activate=False, grounded=False),
        cmd("component.create", name="Electronics_PCB", parent="root", activate=False, grounded=False),
        cmd("component.create", name="PTFE_Skates", parent="root", activate=False, grounded=False),
        cmd("component.move_bodies", component="Lower_Chassis", bodies=["lower_chassis"]),
        cmd("component.move_bodies", component="Upper_Shell", bodies=["upper_shell"]),
        cmd("component.move_bodies", component="Main_Buttons", bodies=["btn_left", "btn_right"]),
        cmd("component.move_bodies", component="Side_Buttons", bodies=["btn_side_back", "btn_side_fwd"]),
        cmd("component.move_bodies", component="Scroll_Wheel_Asm", bodies=["scroll_wheel"]),
        cmd("component.move_bodies", component="Scroll_Cradle_Asm", bodies=["scroll_cradle"]),
        cmd("component.move_bodies", component="Electronics_PCB", bodies=[
            "pcb_main", "sensor_pmw3360", "lens_lm19_lsi", "switch_left", "switch_right",
            "scroll_encoder", "switch_middle", "mcu_rp2040", "usb_c_port",
            "pcb_side_carrier", "switch_side_back", "switch_side_fwd", "battery_keepout",
        ]),
        cmd("component.move_bodies", component="PTFE_Skates", bodies=[
            "skate_fl", "skate_fr", "skate_rl", "skate_rr", "skate_heel", "skate_sensor",
        ]),
        cmd("occurrence.ground", occurrence="Lower_Chassis:1", grounded=True),
        # As-built mechanical joints
        cmd("joint.as_built", type="rigid", a="Lower_Chassis:1", b="PTFE_Skates:1",
            at={"point": [0, 0, 0.5], "z": [0, 0, 1]}, name="J_Skates_Fixed"),
        cmd("joint.as_built", type="rigid", a="Lower_Chassis:1", b="Electronics_PCB:1",
            at={"point": [0, 0, 5.0], "z": [0, 0, 1]}, name="J_PCB_Mounted"),
        cmd("joint.as_built", type="rigid", a="Lower_Chassis:1", b="Upper_Shell:1",
            at={"point": [0, 0, 6.0], "z": [0, 0, 1]}, name="J_Shell_Fastened"),
        cmd("joint.as_built", type="rigid", a="Upper_Shell:1", b="Main_Buttons:1",
            at={"point": [0, 13.0, 23.6], "z": [0, 0, 1]}, name="J_MainButtons_Anchored"),
        cmd("joint.as_built", type="rigid", a="Upper_Shell:1", b="Side_Buttons:1",
            at={"point": [-29.0, 3.0, 21.8], "z": [-1, 0, 0]}, name="J_SideButtons_Captive"),
        cmd("joint.as_built", type="rigid", a="Electronics_PCB:1", b="Scroll_Cradle_Asm:1",
            at={"point": [5.8, 15.8, 6.65], "z": [0, 0, 1]}, name="J_ScrollCradle_Pivot"),
        cmd("joint.as_built", type="revolute", a="Scroll_Cradle_Asm:1", b="Scroll_Wheel_Asm:1",
            at={"point": [0.0, 30.0, 17.6], "z": [1, 0, 0]}, name="J_ScrollWheel_Spin"),
    ]
    run_stage(client, "Phase C3: Assembly Components & Mechanical Joints", asm_cmds)


def run_validation_suite(client: SolidCraftMCPClient) -> dict[str, Any]:
    """Phase D: Run full SolidCraft validation suite and save structured JSON reports."""
    VAL_DIR.mkdir(parents=True, exist_ok=True)
    reports: dict[str, Any] = {}

    print("\n[VALIDATE] Running comprehensive SolidCraft engineering checks...")
    # 1. Measure all bodies
    reports["measure"] = client.measure()
    (VAL_DIR / "measure.json").write_text(json.dumps(reports["measure"], indent=2), encoding="utf-8")

    # 2. Full interference check across ALL body pairs
    reports["interference"] = client.call_command("inspect.interference", {})
    (VAL_DIR / "interference.json").write_text(json.dumps(reports["interference"], indent=2), encoding="utf-8")

    # 3. Minimum clearance check on critical moving pairs
    reports["clearance_buttons"] = client.call_command("inspect.clearance", {
        "bodies": ["btn_left", "btn_right", "scroll_wheel", "btn_side_back", "btn_side_fwd"],
        "clearance": 1.5,
    })
    (VAL_DIR / "clearance_moving_parts.json").write_text(json.dumps(reports["clearance_buttons"], indent=2), encoding="utf-8")

    # 4. Wall thickness check across all bodies (SolidCraft inspect.thickness returns per-body stats!)
    reports["thickness"] = client.call_command("inspect.thickness", {"min": "1.8 mm"})
    (VAL_DIR / "thickness.json").write_text(json.dumps(reports["thickness"], indent=2), encoding="utf-8")

    # 5. Holes & cylinder topology on chassis, upper shell, PCB
    reports["holes"] = {
        "lower_chassis": client.call_command("inspect.holes", {"body": "lower_chassis"}),
        "upper_shell": client.call_command("inspect.holes", {"body": "upper_shell"}),
        "pcb_main": client.call_command("inspect.holes", {"body": "pcb_main"}),
    }
    (VAL_DIR / "holes.json").write_text(json.dumps(reports["holes"], indent=2), encoding="utf-8")

    # 6. FDM Overhang & Print Faces check
    reports["overhang"] = {
        "lower_chassis": client.call_command("inspect.overhang.report", {"body": "lower_chassis", "angle": 45}),
        "upper_shell": client.call_command("inspect.overhang.report", {"body": "upper_shell", "angle": 45}),
    }
    reports["print_faces"] = client.call_command("body.print_faces", {})
    (VAL_DIR / "dfm_overhang_printfaces.json").write_text(json.dumps({
        "overhang": reports["overhang"],
        "print_faces": reports["print_faces"],
    }, indent=2), encoding="utf-8")

    # 7. Assembly Joint & Timeline Health Check
    reports["joints"] = client.call_command("joint.list", {})
    reports["design_health"] = client.inspect_design(measure=False, sketches=False)
    (VAL_DIR / "assembly_and_timeline.json").write_text(json.dumps({
        "joints": reports["joints"],
        "timeline_count": len(reports["design_health"].get("timeline", [])),
        "timeline_errors": [f for f in reports["design_health"].get("timeline", []) if f.get("error")],
        "timeline_warnings": [f for f in reports["design_health"].get("timeline", []) if f.get("warning")],
        "params_count": len(reports["design_health"].get("params", [])),
    }, indent=2), encoding="utf-8")

    # 8. Parametric Rebuild Test (vary mouse_length & shell_thickness, confirm clean rebuild, restore defaults!)
    print("  Testing parametric rebuilds (mouse_length=130, shell_thickness=2.1 -> restore)...")
    base_bbox = reports["measure"].get("total", {})
    rebuild_results = []
    for pname, test_val, default_val in [
        ("mouse_length", "130 mm", "122 mm"),
        ("shell_thickness", "2.1 mm", "1.9 mm"),
    ]:
        client.call_command("parameters.change", {"name": pname, "expression": test_val})
        m_test = client.measure(summary=True)
        d_test = client.inspect_design(measure=False, sketches=False)
        errs = [f for f in d_test.get("timeline", []) if f.get("error")]
        us_b = next((b for b in m_test.get("bodies", []) if b["name"] == "upper_shell"), {})
        rebuild_results.append({
            "parameter": pname,
            "test_value": test_val,
            "failed_features": len(errs),
            "errors": errs,
            "upper_shell_bbox": us_b.get("bbox"),
            "upper_shell_volume_mm3": us_b.get("volume_mm3"),
            "total_volume_mm3": m_test.get("total", {}).get("volume_mm3"),
        })
        client.call_command("parameters.change", {"name": pname, "expression": default_val})

    # Verify clean restore
    d_restored = client.inspect_design(measure=False, sketches=False)
    restored_errs = [f for f in d_restored.get("timeline", []) if f.get("error")]
    reports["parametric_rebuild"] = {
        "baseline_total": base_bbox,
        "tests": rebuild_results,
        "restored_failed_features": len(restored_errs),
    }
    (VAL_DIR / "parametric_rebuild.json").write_text(json.dumps(reports["parametric_rebuild"], indent=2), encoding="utf-8")

    return reports


def export_all_files(client: SolidCraftMCPClient) -> dict[str, int]:
    """Phase E: Save mouse_master.sc and export all required STEP, STL, and 3MF files."""
    CAD_DIR.mkdir(parents=True, exist_ok=True)
    MFG_DIR.mkdir(parents=True, exist_ok=True)

    master_sc = CAD_DIR / "mouse_master.sc"
    print(f"\n[EXPORT] Saving {master_sc}...")
    client.call_command("file.save", {"path": str(master_sc)})

    exports: list[tuple[Path, dict[str, Any]]] = [
        # CAD STEP exports
        (CAD_DIR / "mouse_assembly.step", {"overwrite": True}),
        (CAD_DIR / "mouse_upper_shell.step", {"bodies": ["upper_shell"], "overwrite": True}),
        (CAD_DIR / "mouse_lower_chassis.step", {"bodies": ["lower_chassis"], "overwrite": True}),
        (CAD_DIR / "mouse_buttons.step", {"bodies": ["btn_left", "btn_right", "btn_side_back", "btn_side_fwd"], "overwrite": True}),
        (CAD_DIR / "mouse_scroll_wheel.step", {"bodies": ["scroll_wheel", "scroll_cradle"], "overwrite": True}),
        # Manufacturing STL exports (standard quality = 0.024 mm chord, ideal for 0.12-0.20 mm FDM slicing!)
        (MFG_DIR / "mouse_upper_shell.stl", {"bodies": ["upper_shell"], "quality": "standard", "lay_on_print_faces": True, "overwrite": True}),
        (MFG_DIR / "mouse_lower_chassis.stl", {"bodies": ["lower_chassis"], "quality": "standard", "lay_on_print_faces": True, "overwrite": True}),
        (MFG_DIR / "mouse_buttons.stl", {"bodies": ["btn_left", "btn_right", "btn_side_back", "btn_side_fwd"], "quality": "standard", "lay_on_print_faces": True, "overwrite": True}),
        (MFG_DIR / "mouse_scroll_wheel.stl", {"bodies": ["scroll_wheel", "scroll_cradle"], "quality": "standard", "lay_on_print_faces": True, "overwrite": True}),
        # Combined 3D-printable 3MF plate (all 8 printable mechanical parts!)
        (MFG_DIR / "mouse_parts.3mf", {
            "bodies": ["lower_chassis", "upper_shell", "btn_left", "btn_right", "btn_side_back", "btn_side_fwd", "scroll_wheel", "scroll_cradle"],
            "quality": "standard",
            "lay_on_print_faces": True,
            "overwrite": True,
        }),
    ]

    sizes: dict[str, int] = {"mouse_master.sc": master_sc.stat().st_size if master_sc.exists() else 0}
    for out_path, opts in exports:
        print(f"  Exporting {out_path.name}...")
        client.call_command("file.export", {"path": str(out_path), **opts})
        sz = out_path.stat().st_size if out_path.exists() else 0
        sizes[out_path.name] = sz
        if sz == 0:
            raise RuntimeError(f"Export produced empty/missing file: {out_path}")

    (VAL_DIR / "export_manifest.json").write_text(json.dumps(sizes, indent=2), encoding="utf-8")
    return sizes


def validate_exported_steps_and_thickness() -> dict[str, Any]:
    """Re-import each exported STEP part cleanly to verify geometry validity & dedicated wall thickness."""
    print("\n[VALIDATE-PARTS] Re-importing exported STEP files for isolated thickness & closure checks...")
    step_checks: dict[str, Any] = {}
    for fname, min_t in [
        ("mouse_upper_shell.step", "1.8 mm"),
        ("mouse_lower_chassis.step", "1.65 mm"),
        ("mouse_buttons.step", "1.6 mm"),
        ("mouse_scroll_wheel.step", "1.2 mm"),
    ]:
        spath = CAD_DIR / fname
        with SolidCraftMCPClient(headless=True, in_file=str(spath)) as c:
            m = c.measure(summary=True)
            th = c.call_command("inspect.thickness", {"min": min_t})
            step_checks[fname] = {"measure": m, "thickness": th}
            for b in th.get("bodies", []):
                tn = b.get("thinnest") or {}
                print(f"  {fname} -> {b['body']}: measured={b['measured']} below_min={b['below_min']} thinnest={tn.get('thickness')} at {tn.get('point')}")
    (VAL_DIR / "step_reimport_and_thickness.json").write_text(json.dumps(step_checks, indent=2), encoding="utf-8")
    return step_checks


def main() -> None:
    t_start = time.time()
    with SolidCraftMCPClient(headless=True) as client:
        add_parameters(client)
        build_internal_hardware(client)
        build_lower_chassis(client)
        build_upper_shell(client)
        save_milestone(client, "phaseA_base_shell", export_step=False)

        build_buttons(client)
        build_scroll_wheel_and_cradle(client)
        save_milestone(client, "phaseB_buttons_wheel", export_step=False)

        organize_assembly_materials_printfaces(client)
        save_milestone(client, "phaseC_assembly_pbr", export_step=True)

        reports = run_validation_suite(client)
        sizes = export_all_files(client)
        save_milestone(client, "phaseE_final", export_step=False)

    step_checks = validate_exported_steps_and_thickness()

    print("\n================ BUILD & VALIDATION SUMMARY ================")
    print(f"Total elapsed: {time.time() - t_start:.1f}s")
    m = reports["measure"]
    print(f"Total bodies: {m.get('body_count')} | Total volume: {m.get('total', {}).get('volume_mm3', 0):.1f} mm³")
    print(f"Interference count: {reports['interference'].get('count')} (unchecked: {len(reports['interference'].get('unchecked', []))})")
    print(f"Print faces all_set: {reports['print_faces'].get('all_set')}")
    print("Parametric rebuild tests:")
    for t in reports["parametric_rebuild"]["tests"]:
        print(f"  - {t['parameter']}={t['test_value']}: failed={t['failed_features']} us_vol={t['upper_shell_volume_mm3']:.1f}")
    print("Exports:")
    for k, v in sizes.items():
        print(f"  - {k}: {v:,} bytes")


if __name__ == "__main__":
    main()
