"""Full Parametric CAD Builder for OpenSource-Mouse V2 — Split-Arc Nocturne.

Strictly bilateral (X = 0 mirror symmetry), 0-warning, 0-error, 0-strict-overlap
SolidCraft v0.68.0 build script following frozen `v2/Documentation/design_parameters.md`:
- Envelope: 124.0 L x 66.0 W x 40.0 H mm (Split-Arc Nocturne monocoque).
- Zero-warning construction: NEVER joins disjoint fragments or clips unconnected boxes into one
  body; every boss, anchor, bridge, and baffle overlaps its parent before skin-clipping/joining!
- Features:
  * Lower chassis (Z = 0.50..6.00, 0.40x45 deg bed chamfer, 6x PTFE skate pockets leaving all
    4 countersunk M2 screws exposed, optical aperture + lens pocket for Z=2.40 LM19-LSI, 4x PCB
    supports at exact Z=4.965 mm w/ Ø1.75x2.80 blind pilots, reinforcement ribs, bottom mode-slider
    slot at (-12,-14), bilateral flank alignment lips, USB-C lower notch).
  * Upper shell (strictly bilateral S_TAIL..S0..S13..S_NOSE ergonomic spline loft, analytical
    inward-normal hollow loft cut >= 1.85 mm, symmetric Y=24.0 mm primary paddle split, narrow
    satin-black center spine + wheel opening X=±4.2, Y=29..53 + DPI opening at (0,15), 4x bilateral
    side cutouts with >=0.40 mm static gap, USB-C front stadium cutout, recessed flank & rear
    diffuser pockets with >=1.60 mm inner structural wall, 4x M2 heat-set insert bosses, anchor
    posts, side-PCB mounts & matte light baffles — all deterministically skin-clipped!).
  * Separate sculpted bilateral L/R primary paddles (`btn_left`, `btn_right`) with flex hinges
    and exact switch actuator stems (0.10 mm above SW1/SW2 FP at ±13.0, +45.5, Z=13.95).
  * 4x sculpted compound-contoured bilateral side buttons (`btn_side_l_back`, `btn_side_l_fwd`,
    `btn_side_r_back`, `btn_side_r_fwd`) hugging the curved flanks with >=0.40 mm static gap.
  * Recessed tactile DPI button (`btn_dpi`) at (0, +15, 35.8) with downward actuator plunger.
  * Elevated `Ø20.0 x 7.4 mm` 6-spoke knurled scroll wheel (`scroll_wheel`) centered at (0, 41, 26)
    + elevated wheel carrier cradle (`scroll_cradle`) bridging Z=6.65..26.0 (holding encoder & SW3).
  * 3x translucent smoke light diffusers (`diffuser_flank_l`, `diffuser_flank_r` powered;
    `diffuser_rear_halo` unpowered/reserved) separated by 4.0 mm solid graphite dark breaks.
  * Internal hardware placeholders (T-wing 45x76 PCB, PMW3360+LM19-LSI, Raytac MDBT50Q-1MV2
    at +X right edge + RF keepout ref, SW1/SW2, SW_DPI, SW_MODE, J_BAT/J_NTC/J_WHEEL/J_SIDE_L/R,
    USB-C, mirrored side_pcb_left/right + 4x D2LS-21, 1S LiPo battery_keepout, 6x PTFE skates).
- Validates: 0 timeline errors, 0 timeline warnings, 0 strict zero-tolerance overlaps across all
  mechanical pairs (`min_volume=0, tolerance=0`), parametric rebuild (`mouse_length=132`,
  `shell_thickness=2.1` -> restore), exports 5 `.step` files + bed-ready (`Z_min >= 0.000 mm`,
  `curved_faces="chord"`) `.stl`s + `v2/Manufacturing/mouse_v2_parts.3mf`.
"""

from __future__ import annotations

import hashlib
import json
import math
import struct
import sys
import time
import xml.etree.ElementTree as ET
import zipfile
from pathlib import Path
from typing import Any

SCRIPT_DIR = Path(__file__).resolve().parent
CAD_DIR = SCRIPT_DIR.parent
V2_DIR = CAD_DIR.parent
MFG_DIR = V2_DIR / "Manufacturing"
VAL_DIR = CAD_DIR / "validation_data"
RENDERS_DIR = V2_DIR / "Renders"

sys.path.insert(0, str(SCRIPT_DIR))
from mcp_client import SolidCraftMCPClient  # noqa: E402
from mouse_v2_geometry import (  # noqa: E402
    CAP_NOSE,
    CAP_TAIL,
    SEAM_Z,
    STATIONS,
    BilateralStation,
    fixed_offset_vectors,
    fmt_expr_x,
    fmt_expr_y,
    fmt_expr_z_for_xz,
    inner_offset_vectors,
    interp_wall_x,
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
        raise RuntimeError(f"Stage '{stage_name}' left failing timeline features: {res['failing']}")
    print(f"  [OK] {stage_name} completed in {dt:.2f}s")
    return res


def sha256_file(p: Path) -> str:
    h = hashlib.sha256()
    with p.open("rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def add_parameters(client: SolidCraftMCPClient) -> None:
    params: list[tuple[str, str, str | None, str]] = [
        ("mouse_length", "124 mm", None, "V2 overall outer length (range 118..134 mm)"),
        ("mouse_width", "66 mm", None, "V2 bilateral max width at Y=-8 (range 62..72 mm)"),
        ("mouse_height", "40 mm", None, "V2 crown height from desk Z=0 (range 37..44 mm)"),
        ("seam_z", "6 mm", None, "Uniform flat clamshell split seam Z"),
        ("L_scale", "mouse_length / 124 mm", "", "Derived longitudinal scale"),
        ("W_scale", "mouse_width / 66 mm", "", "Derived lateral scale"),
        ("H_scale", "(mouse_height - seam_z) / 34 mm", "", "Derived upper dome scale"),
        ("shell_thickness", "1.9 mm", None, "Nominal upper shell & paddle wall (range 1.8..2.2 mm)"),
        ("base_wall_thickness", "2.0 mm", None, "Lower chassis floor wall (range 1.8..2.2 mm)"),
        ("min_structural_wall", "1.6 mm", None, "Minimum residual wall behind diffuser channels"),
        ("clearance_fit", "0.3 mm", None, "General FDM mating clearance"),
        ("button_gap", "0.8 mm", None, "Primary L/R paddle split gap"),
        ("side_cap_gap_static", "0.4 mm", None, "Static radial gap around all 4 bilateral side caps"),
        ("seam_step_height", "1.5 mm", None, "Flank alignment lip height above seam_z"),
        ("skate_thickness", "0.8 mm", None, "Virgin PTFE skate thickness"),
        ("skate_recess", "0.3 mm", None, "Skate pocket depth into lower chassis bottom"),
        ("skate_protrusion", "skate_thickness - skate_recess", None, "Chassis ground clearance"),
        ("base_bottom_z", "skate_protrusion", None, "Flat lower chassis underside Z (0.50 mm)"),
        ("base_floor_top_z", "base_bottom_z + base_wall_thickness", None, "Lower chassis interior floor Z (2.50 mm)"),
        ("lens_z_height", "2.4 mm", None, "PixArt LM19-LSI verified lens-bottom-to-desk height"),
        ("pcb_thickness", "1.6 mm", None, "4-layer JLC04161H-7628 FR-4 nominal thickness"),
        ("pcb_copper_relief", "0.035 mm", None, "Bottom copper clearance relief on PCB standoffs"),
        ("pcb_bottom_z", "5.0 mm", None, "Main PCB substrate underside Z"),
        ("pcb_support_z", "pcb_bottom_z - pcb_copper_relief", None, "PCB support seat Z (4.965 mm)"),
        ("pcb_top_z", "pcb_bottom_z + pcb_thickness", None, "Main PCB top surface Z (6.60 mm)"),
        ("sensor_x", "0 mm", None, "Optical axis X"),
        ("sensor_y", "0 mm", None, "Optical axis Y"),
        ("wheel_x", "0 mm", None, "Scroll wheel center X"),
        ("wheel_y", "41.0 mm", None, "Scroll wheel axle Y"),
        ("wheel_z", "18.8 mm", None, "Scroll wheel axle Z (12.2 mm above PCB; clears S10 roof Z_in=23.6 & requires no PCB slot)"),
        ("wheel_od", "20.0 mm", None, "Scroll wheel outer diameter"),
        ("wheel_width", "7.4 mm", None, "Scroll wheel rim width"),
        ("dpi_x", "0 mm", None, "DPI button center X"),
        ("dpi_y", "15.0 mm", None, "DPI button center Y"),
        ("dpi_z", "35.8 mm", None, "DPI cap top reference Z"),
        ("main_sw_x", "13.0 mm", None, "Primary click switch +-X coordinate"),
        ("main_sw_y", "42.0 mm", None, "Primary click switch center Y (plunger at +45.5)"),
        ("main_sw_fp", "7.35 mm", None, "Omron D2FC-F-7N free plunger height above PCB"),
        ("button_preload_gap", "0.10 mm", None, "Air gap between paddle stem and switch FP"),
        ("usb_c_face_y", "58.0 mm", None, "USB-C receptacle front mating face Y (4.0 mm nose shroud)"),
        ("usb_c_center_z", "pcb_top_z + 1.58 mm", None, "USB-C centerline Z (8.18 mm)"),
        ("insert_hole_dia", "3.2 mm", None, "M2x4 heat-set insert blind hole ID"),
        ("insert_hole_depth", "4.8 mm", None, "M2x4 insert blind hole depth"),
        ("boss_od", "insert_hole_dia + 2 * 1.9 mm", None, "Upper shell screw boss OD (7.0 mm)"),
        ("screw_clearance_dia", "2.3 mm", None, "M2 clearance through-hole ID"),
        ("screw_csk_dia", "4.2 mm", None, "ISO 10642 M2 countersink OD"),
        ("pcb_standoff_od", "5.5 mm", None, "Lower chassis PCB support standoff OD"),
        ("pcb_pilot_dia", "1.75 mm", None, "Self-tapping M2 blind pilot hole ID"),
        ("boss_rear_x", "19.5 mm", None, "Rear chassis screw boss +-X"),
        ("boss_rear_y", "-42.0 mm", None, "Rear chassis screw boss Y"),
        ("boss_front_x", "21.5 mm", None, "Front chassis screw boss +-X"),
        ("boss_front_y", "46.0 mm", None, "Front chassis screw boss Y"),
    ]
    cmds = []
    for name, expr, unit, comment in params:
        p: dict[str, Any] = {"name": name, "expression": expr, "comment": comment}
        if unit is not None:
            p["unit"] = unit
        cmds.append(cmd("parameters.add", **p))
    for fav in ("mouse_length", "mouse_width", "mouse_height", "shell_thickness", "base_wall_thickness", "button_gap"):
        cmds.append(cmd("parameters.favorite", name=fav, favorite=True))
    run_stage(client, "V2-A: User Parameters", cmds)


def build_internal_hardware(client: SolidCraftMCPClient) -> None:
    """Phase V2-B1: Placeholder internal electronics, wireless battery bay, and 6x PTFE skates."""
    cmds: list[dict[str, Any]] = []

    # 1. Bilateral T-Wing Main PCB (45 x 76 x 1.60 mm, Y=-18..+58, NO wheel slot needed!)
    cmds.extend([
        cmd("sketch.create", plane="XY", name="Sk_V2_PCB", offset="pcb_bottom_z"),
        cmd("sketch.line", points=[
            [-22.5, -18.0], [22.5, -18.0], [22.5, 38.0], [17.5, 38.0],
            [17.5, 58.0], [-17.5, 58.0], [-17.5, 38.0], [-22.5, 38.0],
        ], closed=True),
        cmd("sketch.finish"),
        cmd("solid.extrude", sketch="Sk_V2_PCB", distance="pcb_thickness", body_name="pcb_main", name="V2_PCB_Main"),
        # Optical 12x12 aperture + 4x Ø2.3 mounting holes at (+-18.5, -14 / +34)
        cmd("sketch.create", plane="XY", name="Sk_V2_PCB_Cuts", offset="pcb_bottom_z - 0.5 mm"),
        cmd("sketch.rectangle.center", center=[0.0, 0.0], corner=[6.0, 6.0]),
        cmd("sketch.circle.center", center=[-18.5, -14.0], radius=1.15),
        cmd("sketch.circle.center", center=[+18.5, -14.0], radius=1.15),
        cmd("sketch.circle.center", center=[-18.5, +34.0], radius=1.15),
        cmd("sketch.circle.center", center=[+18.5, +34.0], radius=1.15),
        cmd("sketch.finish"),
        cmd("solid.extrude", sketch="Sk_V2_PCB_Cuts", distance="pcb_thickness + 1.0 mm",
            operation="cut", targets=["pcb_main"], name="V2_PCB_Cutouts"),
    ])

    # 2. PMW3360 Sensor (Z=6.6..11.6) + LM19-LSI Lens (Z=2.40..5.00 exact!)
    cmds.extend([
        cmd("solid.box", length=10.90, width=16.20, height=5.00,
            corner=[-5.45, -8.10, "pcb_top_z"], body_name="sensor_pmw3360", name="V2_Sensor_PMW3360"),
        cmd("solid.box", length=10.90, width=16.20, height="pcb_bottom_z - lens_z_height",
            corner=[-5.45, -8.10, "lens_z_height"], body_name="lens_lm19_lsi", name="V2_Lens_LM19_LSI"),
    ])

    # 3. Raytac MDBT50Q-1MV2 Wireless Module along +X right board edge (X=+7.0..+22.5, Y=+11.0..+21.5, Z=6.60..8.65)
    cmds.append(cmd("solid.box", length=15.50, width=10.50, height=2.05,
                    corner=[7.00, 11.00, "pcb_top_z"], body_name="module_mdbt50q", name="V2_Module_MDBT50Q"))

    # 4. Primary Click Switches SW1/SW2 (Omron D2FC-F-7N @ +-13.0, +42.0; plunger @ +-13.0, +45.5, FP=13.95)
    for side, sgn, bname in [("Left", -1, "switch_left"), ("Right", +1, "switch_right")]:
        sx = f"{'-' if sgn < 0 else ''}main_sw_x"
        cmds.extend([
            cmd("solid.box", length=5.80, width=12.80, height=6.50,
                corner=[f"{sx} - 2.90 mm", "main_sw_y - 6.40 mm", "pcb_top_z"],
                body_name=bname, name=f"V2_Switch_{side}"),
            cmd("solid.box", length=2.00, width=2.80, height="main_sw_fp - 6.50 mm",
                corner=[f"{sx} - 1.00 mm", "main_sw_y + 3.50 mm - 1.40 mm", "pcb_top_z + 6.50 mm"],
                operation="join", targets=[bname], name=f"V2_Switch_{side}_Plunger"),
        ])

    # 5. USB-C Receptacle at Front Nose (face Y=+58.00, Z=6.60..9.76)
    cmds.extend([
        cmd("solid.box", length=8.94, width=7.35, height=3.16,
            corner=[-4.47, "usb_c_face_y - 7.35 mm", "pcb_top_z"],
            body_name="usb_c_port", name="V2_USB_C"),
        cmd("sketch.create", plane="XZ", name="Sk_V2_USBC_Mouth", offset="usb_c_face_y + 0.2 mm"),
        cmd("sketch.rectangle.rounded", p0=[-3.9, "-pcb_top_z - 2.65 mm"], p1=[3.9, "-pcb_top_z - 0.50 mm"], radius=0.95),
        cmd("sketch.finish"),
        cmd("solid.extrude", sketch="Sk_V2_USBC_Mouth", distance=5.5, direction="negative",
            operation="cut", targets=["usb_c_port"], name="V2_USBC_Mouth_Cut"),
    ])

    # 6. DPI Switch on PCB @ (0, +15.0, Z=6.60..9.80), Mode Switch @ (-12.0, -14.0), J_BAT @ (+10.5, -6.5), J_WHEEL @ (0, +31.0)
    cmds.extend([
        cmd("solid.box", length=6.20, width=6.20, height=2.60,
            corner=[-3.10, "dpi_y - 3.10 mm", "pcb_top_z"], body_name="switch_dpi", name="V2_SW_DPI"),
        cmd("solid.cylinder", diameter=2.80, height=0.60,
            base=[0.0, "dpi_y", "pcb_top_z + 2.60 mm"], operation="join", targets=["switch_dpi"], name="V2_SW_DPI_Plunger"),
        cmd("solid.box", length=6.70, width=2.60, height=1.40,
            corner=[-15.35, -15.30, "pcb_bottom_z - 1.40 mm"], body_name="switch_mode", name="V2_SW_Mode"),
        cmd("solid.box", length=6.00, width=7.60, height=4.50,
            corner=[7.50, -10.30, "pcb_top_z"], body_name="conn_j_bat", name="V2_J_BAT"),
        cmd("solid.box", length=7.00, width=4.95, height=2.90,
            corner=[-3.50, 28.525, "pcb_top_z"], body_name="conn_j_wheel", name="V2_J_WHEEL"),
    ])

    # 7. Wheel Encoder (CEN98 11mm) + Middle-Click Switch (CMI627301D07) seated on scroll_cradle deck (Z=wheel_z-11.0=7.80)!
    #    Realistic stepped CEN98 11mm envelope (lower rect housing to shaft center + Ø5.6 shaft boss) clears sloped front roof!
    cmds.extend([
        cmd("solid.box", length=3.80, width=9.80, height=11.00,
            corner=[-8.90, "wheel_y - 4.9 mm", "wheel_z - 11.0 mm"],
            body_name="scroll_encoder", name="V2_Scroll_Encoder"),
        cmd("solid.cylinder", diameter=5.60, height=3.80,
            base=[-8.90, "wheel_y", "wheel_z"], axis=[1, 0, 0],
            operation="join", targets=["scroll_encoder"], name="V2_Scroll_Encoder_Boss"),
        cmd("sketch.create", plane="YZ", name="Sk_V2_EncHex", offset=-9.30),
        cmd("sketch.polygon.circumscribed", center=["wheel_y", "wheel_z"], sides=6, radius=0.90),
        cmd("sketch.finish"),
        cmd("solid.extrude", sketch="Sk_V2_EncHex", distance=4.60,
            operation="cut", targets=["scroll_encoder"], name="V2_Enc_HexBore"),
        # Middle-click switch seated on carrier deck at (+6.95, +41.00, Z=7.80..15.10 -> +0.15 mm clear of wheel +3.70, +0.05 mm clear of SW2 +10.10!)
        cmd("solid.box", length=6.20, width=6.20, height=6.50,
            corner=[3.85, "wheel_y - 3.10 mm", "wheel_z - 11.0 mm"],
            body_name="switch_middle", name="V2_Switch_Middle"),
        cmd("solid.cylinder", diameter=3.00, height=0.80,
            base=[6.95, "wheel_y", "wheel_z - 4.50 mm"],
            operation="join", targets=["switch_middle"], name="V2_Switch_Middle_Plunger"),
    ])

    # 8. Strictly Mirrored Left & Right Side-Button Daughterboards (X=±23.80, Y=-14..+24, Z=11.0..23.0 -> +0.61 mm clear under upper_shell!) + 4x Omron D2LS-21!
    for tag, sgn in [("left", -1), ("right", +1)]:
        # PCB substrate: X in [-24.6, -23.0] for left, [+23.0, +24.6] for right
        x_pcb = -24.60 if sgn < 0 else +23.00
        cmds.append(cmd("solid.box", length=1.60, width=38.00, height=12.00,
                        corner=[x_pcb, -14.00, 11.00],
                        body_name=f"pcb_side_{tag}", name=f"V2_PCB_Side_{tag}"))
        # 2x D2LS-21 switches facing outward (body 3.0 thick + 0.5 plunger -> FP at X = +-28.10, Z = 18.00!)
        for pos_tag, cy in [("back", -4.0), ("fwd", +14.0)]:
            sw_name = f"switch_side_{tag}_{pos_tag}"
            x_sw = -27.60 if sgn < 0 else +24.60
            x_pl = -28.10 if sgn < 0 else +27.60
            cmds.extend([
                cmd("solid.box", length=3.00, width=8.60, height=4.80,
                    corner=[x_sw, cy - 4.30, 18.00 - 2.40],
                    body_name=sw_name, name=f"V2_SW_{tag}_{pos_tag}"),
                cmd("solid.box", length=0.50, width=2.20, height=1.60,
                    corner=[x_pl, cy - 1.10, 18.00 - 0.80],
                    operation="join", targets=[sw_name], name=f"V2_SW_{tag}_{pos_tag}_Plunger"),
            ])

    # 9. Protected 1S LiPo Battery Keep-Out Bay (27 x 36 x 7 mm @ Y=-48..-12, Z=11.80..18.80 -> +0.70 mm clear above J_BAT Z_top=11.10!)
    cmds.append(cmd("solid.box", length=27.00, width=36.00, height=7.00,
                    corner=[-13.50, -48.00, 11.80], body_name="battery_keepout", name="V2_Battery_Keepout"))

    # 10. 6x Virgin PTFE Skates (Z=0.00..0.78 -> 0.02 mm adhesive clearance inside 0.30 mm chassis pockets!)
    skate_specs = [
        ("skate_fl", -19.0, +36.0, 10.0, 11.0, 4.0),
        ("skate_fr", +19.0, +36.0, 10.0, 11.0, 4.0),
        ("skate_rl", -19.0, -28.0, 10.0, 12.0, 4.0),
        ("skate_rr", +19.0, -28.0, 10.0, 12.0, 4.0),
        ("skate_heel", 0.0, -50.5, 22.0, 8.0, 3.5),
    ]
    for sname, cx, cy, w, h, rad in skate_specs:
        cmds.extend([
            cmd("sketch.create", plane="XY", name=f"Sk_V2_{sname}", offset=0.0),
            cmd("sketch.rectangle.rounded", p0=[cx - w / 2, cy - h / 2], p1=[cx + w / 2, cy + h / 2], radius=rad),
            cmd("sketch.finish"),
            cmd("solid.extrude", sketch=f"Sk_V2_{sname}", distance="skate_thickness - 0.02 mm",
                body_name=sname, name=f"V2_Extrude_{sname}"),
        ])
    cmds.extend([
        cmd("sketch.create", plane="XY", name="Sk_V2_skate_sensor", offset=0.0),
        cmd("sketch.rectangle.rounded", p0=[-10.0, -11.0], p1=[10.0, 11.0], radius=5.0),
        cmd("sketch.rectangle.rounded", p0=[-6.2, -7.2], p1=[6.2, 7.2], radius=3.2),
        cmd("sketch.finish"),
        cmd("solid.extrude", sketch="Sk_V2_skate_sensor", distance="skate_thickness - 0.02 mm",
            body_name="skate_sensor", name="V2_Extrude_skate_sensor"),
    ])

    run_stage(client, "V2-B1: Internal Hardware, Mirrored Side PCBs, Battery Bay & PTFE Skates", cmds)


def build_lower_chassis(client: SolidCraftMCPClient) -> None:
    """Phase V2-B2: Strictly Bilateral Lower Chassis (Z=0.50..6.00) with Z=4.965 PCB Supports & 0 Warnings."""
    all_st = [CAP_TAIL] + STATIONS + [CAP_NOSE]
    cmds: list[dict[str, Any]] = []

    # 1. Bilateral outer loft (Z=0.50..6.00 with 0.40x45 deg bed chamfer)
    outer_secs: list[dict[str, str]] = []
    for st in all_st:
        sk = f"V2_LC_Out_{st.name}"
        pts_w = lower_chassis_section_points(st)
        pts_xz = [
            [
                fmt_expr_x(x),
                "-base_bottom_z" if abs(z - 0.5) < 1e-4 else (
                    "-(base_bottom_z + 0.4 mm)" if abs(z - 0.9) < 1e-4 else "-seam_z"
                ),
            ]
            for (x, z) in pts_w
        ]
        cmds.append(cmd("sketch.create", plane="XZ", name=sk, offset=fmt_expr_y(st.y)))
        cmds.append(cmd("sketch.line", points=pts_xz, closed=True))
        cmds.append(cmd("sketch.finish"))
        outer_secs.append({"sketch": sk})
    cmds.append(cmd("solid.loft", sections=outer_secs, body_name="lower_chassis", name="V2_LC_OuterLoft"))

    # 2. Hollow interior cavity (S1..S12 inset by shell_thickness)
    inner_st = STATIONS[1:-1]
    inner_secs: list[dict[str, str]] = []
    for st in inner_st:
        sk = f"V2_LC_In_{st.name}"
        x_lo = st.x_edge * 0.942
        x_hi = st.x_edge * 0.962
        pts_xz = [
            [fmt_expr_x(-x_lo, +1.02), "-base_floor_top_z"],
            [fmt_expr_x(+x_lo, -1.02), "-base_floor_top_z"],
            [fmt_expr_x(+x_hi, -1.02), "-(seam_z + 1.0 mm)"],
            [fmt_expr_x(-x_hi, +1.02), "-(seam_z + 1.0 mm)"],
        ]
        cmds.append(cmd("sketch.create", plane="XZ", name=sk, offset=fmt_expr_y(st.y)))
        cmds.append(cmd("sketch.line", points=pts_xz, closed=True))
        cmds.append(cmd("sketch.finish"))
        inner_secs.append({"sketch": sk})
    cmds.append(cmd("solid.loft", sections=inner_secs, operation="cut", targets=["lower_chassis"], name="V2_LC_Cavity"))

    # 3. Monolithic Bilateral Stepped Alignment Lips (rooted down into floor Z=2.0..7.5, clear of upper_shell!)
    lip_st = [s for s in STATIONS if -32.0 <= s.y <= 36.0]
    for side_tag, sgn in [("L", -1), ("R", +1)]:
        lip_secs: list[dict[str, str]] = []
        for st in lip_st:
            sk_l = f"V2_LC_Lip{side_tag}_{st.name}"
            xb = sgn * (st.x_edge * 0.962 - st.waist_scoop * 0.55)
            if sgn < 0:
                x_out = f"({xb:.4f} mm * W_scale) + shell_thickness + clearance_fit + 0.80 mm"
                x_in = f"({xb:.4f} mm * W_scale) + shell_thickness + clearance_fit + 2.00 mm"
            else:
                x_out = f"({xb:.4f} mm * W_scale) - shell_thickness - clearance_fit - 0.80 mm"
                x_in = f"({xb:.4f} mm * W_scale) - shell_thickness - clearance_fit - 2.00 mm"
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
        cmds.append(cmd("solid.loft", sections=lip_secs, operation="join", targets=["lower_chassis"], name=f"V2_LC_AlignLip_{side_tag}"))

    run_stage(client, "V2-B2a: Bilateral Lower Chassis Shell & Alignment Lips", cmds)

    # Phase V2-B2b: Features (lens collar/pocket/aperture, skate pockets, screw towers, Z=4.965 PCB supports, ribs, mode slot, USB-C notch)
    cmds2: list[dict[str, Any]] = []

    # Lens collar (Z=2.0..3.8) + seating pocket (Z=2.30 -> 0.10 clear of Z=2.40 lens) + 10x12 R=2.5 aperture
    cmds2.extend([
        cmd("sketch.create", plane="XY", name="Sk_V2_LensCollar", offset="base_floor_top_z - 0.5 mm"),
        cmd("sketch.rectangle.rounded", p0=[-7.5, -10.1], p1=[7.5, 10.1], radius=2.0),
        cmd("sketch.rectangle.two_point", p0=[-5.75, -8.4], p1=[5.75, 8.4]),
        cmd("sketch.finish"),
        cmd("solid.extrude", sketch="Sk_V2_LensCollar", distance=1.8, operation="join", targets=["lower_chassis"], name="V2_LC_LensCollar"),
        cmd("sketch.create", plane="XY", name="Sk_V2_LensPocket", offset="lens_z_height - 0.10 mm"),
        cmd("sketch.rectangle.two_point", p0=[-5.75, -8.4], p1=[5.75, 8.4]),
        cmd("sketch.finish"),
        cmd("solid.extrude", sketch="Sk_V2_LensPocket", distance=1.0, operation="cut", targets=["lower_chassis"], name="V2_LC_LensPocket"),
        cmd("sketch.create", plane="XY", name="Sk_V2_OptAperture", offset=0.0),
        cmd("sketch.rectangle.rounded", p0=[-5.0, -6.0], p1=[5.0, 6.0], radius=2.5),
        cmd("sketch.finish"),
        cmd("solid.extrude", sketch="Sk_V2_OptAperture", distance=3.5, operation="cut", targets=["lower_chassis"], name="V2_LC_OptAperture"),
    ])

    # 6x PTFE skate pockets (0.30 mm deep: Z=0.50..0.80, +0.20 mm radial clearance)
    recess_specs = [
        (-19.0, +36.0, 10.4, 11.4, 4.2),
        (+19.0, +36.0, 10.4, 11.4, 4.2),
        (-19.0, -28.0, 10.4, 12.4, 4.2),
        (+19.0, -28.0, 10.4, 12.4, 4.2),
        (0.0,   -50.5, 22.4,  8.4, 3.7),
    ]
    cmds2.append(cmd("sketch.create", plane="XY", name="Sk_V2_SkatePockets", offset=0.3))
    for cx, cy, w, h, rad in recess_specs:
        cmds2.append(cmd("sketch.rectangle.rounded", p0=[cx - w / 2, cy - h / 2], p1=[cx + w / 2, cy + h / 2], radius=rad))
    cmds2.append(cmd("sketch.rectangle.rounded", p0=[-10.2, -11.2], p1=[10.2, 11.2], radius=5.2))
    cmds2.append(cmd("sketch.rectangle.rounded", p0=[-6.0, -7.0], p1=[6.0, 7.0], radius=3.0))
    cmds2.append(cmd("sketch.finish"))
    cmds2.append(cmd("solid.extrude", sketch="Sk_V2_SkatePockets", distance="base_bottom_z + skate_recess - 0.3 mm",
                     operation="cut", targets=["lower_chassis"], name="V2_LC_SkatePockets"))

    # 4x Bilateral Screw Towers (Z=2.0..6.0) + 4x PCB Support Standoffs at exact Z = 4.965 mm (pcb_support_z)!
    towers = [
        ("ST_RL", "-boss_rear_x", "boss_rear_y"),
        ("ST_RR", "boss_rear_x", "boss_rear_y"),
        ("ST_FL", "-boss_front_x", "boss_front_y"),
        ("ST_FR", "boss_front_x", "boss_front_y"),
    ]
    for tid, bx, by in towers:
        cmds2.append(cmd("solid.cylinder", diameter="boss_od", height="seam_z - base_floor_top_z + 0.5 mm",
                         base=[bx, by, "base_floor_top_z - 0.5 mm"], operation="join", targets=["lower_chassis"], name=f"V2_LC_{tid}"))

    standoffs = [
        ("PCB_M1", -18.5, -14.0),
        ("PCB_M2", +18.5, -14.0),
        ("PCB_M3", -18.5, +34.0),
        ("PCB_M4", +18.5, +34.0),
    ]
    for sid, sx, sy in standoffs:
        cmds2.append(cmd("solid.cylinder", diameter="pcb_standoff_od", height="pcb_support_z - base_floor_top_z + 0.5 mm",
                         base=[sx, sy, "base_floor_top_z - 0.5 mm"], operation="join", targets=["lower_chassis"], name=f"V2_LC_{sid}"))

    # Bilateral reinforcement ribs (1.20 mm wide, Z=2.0..4.2 -> clear below PCB 4.965 & SW_MODE 3.60? Keep Z=2.0..3.5 near SW_MODE!)
    ribs = [
        ("Rib_Rear", 39.0, 1.2, 2.2, [-19.5, -42.6, 2.0]),
        ("Rib_MidFront", 37.0, 1.2, 2.0, [-18.5, +13.4, 2.0]),
        ("Rib_LongL", 1.2, 76.0, 2.0, [-19.1, -42.0, 2.0]),
        ("Rib_LongR", 1.2, 76.0, 2.0, [+17.9, -42.0, 2.0]),
    ]
    for rname, rl, rw, rh, rcorner in ribs:
        cmds2.append(cmd("solid.box", length=rl, width=rw, height=rh, corner=rcorner,
                         operation="join", targets=["lower_chassis"], name=f"V2_LC_{rname}"))

    # Cut holes AFTER all joins (zero fill-in, zero boolean retry warnings!)
    for tid, bx, by in towers:
        cmds2.append(cmd("solid.cylinder", diameter="screw_clearance_dia", height="seam_z + 1.0 mm",
                         base=[bx, by, 0.0], operation="cut", targets=["lower_chassis"], name=f"V2_LC_{tid}_Thru"))
        cmds2.append(cmd("solid.cone", diameter="screw_csk_dia + 0.4 mm", top_diameter="screw_clearance_dia - 0.5 mm",
                         height=1.40, base=[bx, by, "base_bottom_z - 0.2 mm"],
                         operation="cut", targets=["lower_chassis"], name=f"V2_LC_{tid}_CSK"))

    for sid, sx, sy in standoffs:
        cmds2.append(cmd("solid.cylinder", diameter="pcb_pilot_dia", height=3.00,
                         base=[sx, sy, "pcb_support_z - 2.80 mm"], operation="cut", targets=["lower_chassis"], name=f"V2_LC_{sid}_Pilot"))

    # Bottom access slot for wireless mode slider switch SW_MODE at (-12.0, -14.0)
    cmds2.extend([
        cmd("sketch.create", plane="XY", name="Sk_V2_ModeSlot", offset=0.0),
        cmd("sketch.rectangle.rounded", p0=[-15.8, -15.6], p1=[-8.2, -12.4], radius=1.2),
        cmd("sketch.finish"),
        cmd("solid.extrude", sketch="Sk_V2_ModeSlot", distance=3.2, operation="cut", targets=["lower_chassis"], name="V2_LC_ModeSlot"),
    ])

    # PCB Front-Tongue Relief Pocket (X=-17.9..+17.9, Y=56.0..58.4, Z=4.90..6.20 -> +0.40 mm clear of PCB nose Y=+58.0!)
    cmds2.append(cmd("solid.box", length=35.8, width=2.4, height=1.30,
                     corner=[-17.9, 56.0, 4.90], operation="cut", targets=["lower_chassis"], name="V2_LC_PCB_FrontRelief"))

    # USB-C Front Lower Notch (12.4 W x 6.8 H stadium at Z=8.18)
    cmds2.extend([
        cmd("sketch.create", plane="XZ", name="Sk_V2_LC_USBC", offset="mouse_length / 2 + 2.0 mm"),
        cmd("sketch.rectangle.rounded",
            p0=[-6.2, "-(usb_c_center_z + 3.4 mm)"],
            p1=[+6.2, "-(usb_c_center_z - 3.4 mm)"],
            radius=2.5),
        cmd("sketch.finish"),
        cmd("solid.extrude", sketch="Sk_V2_LC_USBC", distance=10.0, direction="negative",
            operation="cut", targets=["lower_chassis"], name="V2_LC_USBC_Notch"),
    ])

    run_stage(client, "V2-B2b: Lower Chassis Features, Skates, Z=4.965 Supports & Mode Slot", cmds2)


def _build_shell_loft_cmds(
    prefix: str,
    stations: list[BilateralStation],
    body_name: str,
    inner_slice: slice,
) -> list[dict[str, Any]]:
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

    in_st = stations[inner_slice]
    idx_start = inner_slice.start or 0
    inner_secs: list[dict[str, str]] = []
    for k, st in enumerate(in_st):
        full_idx = idx_start + k
        sk = f"{prefix}_In_{st.name}"
        pts_w = outer_section_points(st)
        vecs = inner_offset_vectors(full_idx, stations)
        pts_xz = []
        for i, ((x, z), (dx, dz)) in enumerate(zip(pts_w, vecs)):
            if i in (0, 8):
                pts_xz.append([fmt_expr_x(x, dx), "-(seam_z - 1.5 mm)"])
            else:
                pts_xz.append([fmt_expr_x(x, dx), fmt_expr_z_for_xz(z, dz)])
        y_off = st.y
        if k == 0 and st.y < -59.0:
            y_off = -59.8
        elif k == len(in_st) - 1 and st.y > 59.0:
            y_off = +59.8
        cmds.append(cmd("sketch.create", plane="XZ", name=sk, offset=fmt_expr_y(y_off)))
        cmds.append(cmd("sketch.spline.fit_point", points=pts_xz))
        cmds.append(cmd("sketch.line", points=[pts_xz[-1], pts_xz[0]]))
        cmds.append(cmd("sketch.finish"))
        inner_secs.append({"sketch": sk})
    cmds.append(cmd("solid.loft", sections=inner_secs, operation="cut", targets=[body_name], name=f"{prefix}_InnerHollow"))
    return cmds


def _build_fixed_offset_loft_cmds(
    prefix: str,
    stations: list[BilateralStation],
    body_name: str,
    inward_mm: float,
    bottom_z_expr: str = "-seam_z",
) -> list[dict[str, Any]]:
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
        # Keep exact identical station Y coordinates across _do/_di/_g so cubic loft splines share identical
        # parameterization and _g (inward=0.38) stays strictly inside _di (inward=0.18) with zero spline overshoot!
        cmds.append(cmd("sketch.create", plane="XZ", name=sk, offset=fmt_expr_y(st.y)))
        cmds.append(cmd("sketch.spline.fit_point", points=pts_xz))
        cmds.append(cmd("sketch.line", points=[pts_xz[-1], pts_xz[0]]))
        cmds.append(cmd("sketch.finish"))
        secs.append({"sketch": sk})
    cmds.append(cmd("solid.loft", sections=secs, body_name=body_name, name=f"{prefix}_Loft"))
    return cmds


def build_upper_shell_and_diffusers(client: SolidCraftMCPClient) -> None:
    """Phase V2-B3: Bilateral Split-Arc Nocturne Upper Shell + 3 Translucent Smoke Diffusers (0 warnings!)."""
    all_st = [CAP_TAIL] + STATIONS + [CAP_NOSE]
    cmds = _build_shell_loft_cmds("V2_US", all_st, "upper_shell", slice(1, -1))
    run_stage(client, "V2-B3a: Bilateral Upper Shell Hollow Loft", cmds)

    # Phase V2-B3b: Symmetric Windows (Y=24.0), Wheel Slot, DPI Cutout, USB-C Cutout, 4x Bilateral Side Cutouts
    cmds2: list[dict[str, Any]] = []
    # 1. Symmetric primary button windows (Y >= 24.0, |X| >= 5.5 -> 1.30 mm strong spine rails around ±4.2 wheel slot!)
    cmds2.extend([
        cmd("sketch.create", plane="XY", name="Sk_V2_BtnWin", offset=12.0),
        cmd("sketch.rectangle.two_point", p0=[-42.0, 24.0], p1=[-5.5, 66.0]),
        cmd("sketch.rectangle.two_point", p0=[+5.5, 24.0], p1=[+42.0, 66.0]),
        cmd("sketch.finish"),
        cmd("solid.extrude", sketch="Sk_V2_BtnWin", distance=35.0,
            operation="cut", targets=["upper_shell"], name="V2_US_BtnWindows"),
        # 2. Scroll wheel opening: X = -4.2..+4.2, Y = +29.0..+53.0
        cmd("sketch.create", plane="XY", name="Sk_V2_WheelSlot", offset=12.0),
        cmd("sketch.rectangle.rounded", p0=[-4.2, 29.0], p1=[+4.2, 53.0], radius=2.0),
        cmd("sketch.finish"),
        cmd("solid.extrude", sketch="Sk_V2_WheelSlot", distance=35.0,
            operation="cut", targets=["upper_shell"], name="V2_US_WheelSlot"),
        # 3. Recessed DPI Button opening at (0, +15.0): 6.8 x 8.8 mm (0.40 mm radial clearance around 6.0 x 8.0 cap!)
        cmd("sketch.create", plane="XY", name="Sk_V2_DPICut", offset=24.0),
        cmd("sketch.rectangle.rounded", p0=[-3.4, 15.0 - 4.4], p1=[+3.4, 15.0 + 4.4], radius=1.8),
        cmd("sketch.finish"),
        cmd("solid.extrude", sketch="Sk_V2_DPICut", distance=25.0,
            operation="cut", targets=["upper_shell"], name="V2_US_DPICutout"),
        # 4. USB-C Stadium Cutout at Front Nose (12.4 x 6.8, R=2.5 @ Z=8.18)
        cmd("sketch.create", plane="XZ", name="Sk_V2_US_USBC", offset="mouse_length / 2 + 2.0 mm"),
        cmd("sketch.rectangle.rounded",
            p0=[-6.2, "-(usb_c_center_z + 3.4 mm)"],
            p1=[+6.2, "-(usb_c_center_z - 3.4 mm)"],
            radius=2.5),
        cmd("sketch.finish"),
        cmd("solid.extrude", sketch="Sk_V2_US_USBC", distance=10.0, direction="negative",
            operation="cut", targets=["upper_shell"], name="V2_US_USBC"),
        # 5. Strictly Bilateral 4x Side Button Cutouts on BOTH -X and +X flanks!
        #    Caps are 13.0 Y x 5.0 Z -> Cutouts are 13.8 Y x 5.8 Z (EXACT 0.40 mm per-side static gap!)
        #    Centered at Y=-4.0 and Y=+14.0, Z=18.0 (matches side_left/right PCB Z=11..23 with +0.61 mm roof clearance!)
        cmd("sketch.create", plane="YZ", name="Sk_V2_SideCutsL", offset=-38.0),
        cmd("sketch.rectangle.rounded", p0=[-4.0 - 6.9, 18.0 - 2.9], p1=[-4.0 + 6.9, 18.0 + 2.9], radius=2.1),
        cmd("sketch.rectangle.rounded", p0=[+14.0 - 6.9, 18.0 - 2.9], p1=[+14.0 + 6.9, 18.0 + 2.9], radius=2.1),
        cmd("sketch.finish"),
        cmd("solid.extrude", sketch="Sk_V2_SideCutsL", distance=12.0,
            operation="cut", targets=["upper_shell"], name="V2_US_SideCuts_L"),
        cmd("sketch.create", plane="YZ", name="Sk_V2_SideCutsR", offset=+38.0),
        cmd("sketch.rectangle.rounded", p0=[-4.0 - 6.9, 18.0 - 2.9], p1=[-4.0 + 6.9, 18.0 + 2.9], radius=2.1),
        cmd("sketch.rectangle.rounded", p0=[+14.0 - 6.9, 18.0 - 2.9], p1=[+14.0 + 6.9, 18.0 + 2.9], radius=2.1),
        cmd("sketch.finish"),
        cmd("solid.extrude", sketch="Sk_V2_SideCutsR", distance=12.0, direction="negative",
            operation="cut", targets=["upper_shell"], name="V2_US_SideCuts_R"),
    ])
    run_stage(client, "V2-B3b: Upper Shell Bilateral Windows, Wheel, DPI & 4x Side Cutouts", cmds2)

    # Phase V2-B3c: Split-Arc Nocturne Diffuser Grooves + 3 Translucent Smoke Diffusers (station-scoped for crisp, fast B-Rep!)
    flank_diff_st = STATIONS[2:10]                # S2 (-42) .. S9 (+33), cleanly brackets Y = -35..+30
    rear_diff_st = [CAP_TAIL] + STATIONS[0:4]     # CAP_TAIL (-62) .. S3 (-28), cleanly brackets Y = -62..-39
    cmds_diff: list[dict[str, Any]] = []
    for dname, d_st, x0, xlen, y0, ylen in [
        ("diffuser_flank_l", flank_diff_st, -38.0, 20.0, -35.0, 65.0),
        ("diffuser_flank_r", flank_diff_st, +18.0, 20.0, -35.0, 65.0),
        ("diffuser_rear_halo", rear_diff_st, -38.0, 76.0, -64.0, 25.0),
    ]:
        cmds_diff.extend(_build_fixed_offset_loft_cmds(f"V2_DO_{dname}", d_st, f"_do_{dname}", inward_mm=-0.05, bottom_z_expr="-seam_z"))
        cmds_diff.append(cmd("solid.box", length=xlen, width=ylen, height=1.20, corner=[x0, y0, 7.40],
                             operation="intersect", targets=[f"_do_{dname}"], name=f"V2_Trim_{dname}"))
        di_inward = 0.18
        cmds_diff.extend(_build_fixed_offset_loft_cmds(f"V2_DI_{dname}", d_st, f"_di_{dname}", inward_mm=di_inward, bottom_z_expr="-seam_z"))
        if dname == "diffuser_rear_halo":
            cmds_diff.append(cmd("solid.box", length=80.0, width=100.0, height=50.0, corner=[-40.0, -60.95, 0.0],
                                 operation="intersect", targets=[f"_di_{dname}"], name="V2_DI_RearHalo_CapTrim"))
        cmds_diff.append(cmd("solid.combine", target=f"_do_{dname}", tools=[f"_di_{dname}"], operation="cut", name=f"V2_Band_{dname}"))
        cmds_diff.append(cmd("body.rename", body=f"_do_{dname}", name=dname))
        # 2. Cut matching shallow groove (Z=7.30..8.70) into upper_shell -> >=1.62 mm residual structural wall & _g strictly subset of _di!
        g_inward = 0.35 if dname != "diffuser_rear_halo" else 0.38
        cmds_diff.extend(_build_fixed_offset_loft_cmds(f"V2_G_{dname}", d_st, f"_g_{dname}", inward_mm=g_inward, bottom_z_expr="-seam_z"))
        if dname == "diffuser_rear_halo":
            cmds_diff.append(cmd("solid.box", length=80.0, width=100.0, height=50.0, corner=[-40.0, -60.50, 0.0],
                                 operation="intersect", targets=[f"_g_{dname}"], name="V2_G_RearHalo_CapTrim"))
        cmds_diff.append(cmd("solid.box", length=xlen, width=ylen + 0.20, height=1.40, corner=[x0, y0 - 0.10, 7.30],
                             body_name=f"_gbox_{dname}", name=f"V2_GBox_{dname}"))
        cmds_diff.append(cmd("solid.combine", target=f"_gbox_{dname}", tools=[f"_g_{dname}"], operation="cut", name=f"V2_GCut_{dname}"))
        cmds_diff.append(cmd("solid.combine", target="upper_shell", tools=[f"_gbox_{dname}"], operation="cut", name=f"V2_US_Groove_{dname}"))
    run_stage(client, "V2-B3c: Split-Arc Nocturne Flank & Rear Halo Smoke Diffusers", cmds_diff)

    # Explicitly verify zero orphan bodies exist right after diffuser creation (purge if any split piece emerged)
    cur_bodies = [b["name"] for b in client.measure(summary=True).get("bodies", [])]
    orphans = [n for n in cur_bodies if n.startswith("_")]
    if orphans:
        print(f"  [CLEANUP] Removing residual split slivers: {orphans}")
        client.call_command("solid.remove", {"bodies": orphans, "name": "V2_Purge_Diffuser_Slivers"})

    # Phase V2-B3d: ZERO-WARNING Internal Bosses, Anchors & Monolithic Baffles!
    #   Join gusset/bridge/strut FIRST (which touches upper_shell directly), THEN join the boss/baffle onto it ->
    #   EVERY join touches upper_shell on the step it executes -> ZERO "2 separate pieces" warnings!
    cmds3: list[dict[str, Any]] = []
    # 1. Rear screw bosses SB_RL/RR (+-19.5, -42.0): join lateral gusset into side wall FIRST, then boss onto gusset!
    for sid, sgn, bx in [("SB_RL", -1, "-boss_rear_x"), ("SB_RR", +1, "boss_rear_x")]:
        gx0 = -26.8 if sgn < 0 else +19.5
        cmds3.append(cmd("solid.box", length=7.3, width=1.6, height=10.5,
                         corner=[gx0, "boss_rear_y - 0.8 mm", "seam_z"],
                         operation="join", targets=["upper_shell"], name=f"V2_US_{sid}_Gusset"))
        cmds3.append(cmd("solid.cylinder", diameter="boss_od", height=14.5,
                         base=[bx, "boss_rear_y", "seam_z"], operation="join", targets=["upper_shell"], name=f"V2_US_{sid}"))

    # 2. Front screw bosses SB_FL/FR (+-21.5, +46.0): join skirt bridge into lower front skirt FIRST, then boss onto bridge!
    for sid, sgn, bx in [("SB_FL", -1, "-boss_front_x"), ("SB_FR", +1, "boss_front_x")]:
        gx0 = -27.5 if sgn < 0 else +21.5
        cmds3.append(cmd("solid.box", length=6.0, width=2.4, height=5.6,
                         corner=[gx0, "boss_front_y - 1.2 mm", "seam_z"],
                         operation="join", targets=["upper_shell"], name=f"V2_US_{sid}_Bridge"))
        cmds3.append(cmd("solid.cylinder", diameter="boss_od", height=5.6,
                         base=[bx, "boss_front_y", "seam_z"], operation="join", targets=["upper_shell"], name=f"V2_US_{sid}"))

    # 3. Cut all 4x M2 heat-set insert blind holes (Ø3.20 x 4.80 from Z=6.0)
    for sid, bx, by in [
        ("SB_RL", "-boss_rear_x", "boss_rear_y"),
        ("SB_RR", "boss_rear_x", "boss_rear_y"),
        ("SB_FL", "-boss_front_x", "boss_front_y"),
        ("SB_FR", "boss_front_x", "boss_front_y"),
    ]:
        cmds3.append(cmd("solid.cylinder", diameter="insert_hole_dia", height="insert_hole_depth + 0.5 mm",
                         base=[bx, by, "seam_z - 0.5 mm"], operation="cut", targets=["upper_shell"], name=f"V2_US_{sid}_Hole"))

    # 4. Bilateral Button-Hinge Anchor Posts (+-13.5, +18.5) + Outboard Baffle Struts (|X|=16.8..18.2, Y=20.6..22.2, Z=20.0..25.9 -> >=1.9 mm below Z_out!)
    for sid, side_tag, px, sx0, gx0 in [
        ("BtnAnchorL", "L", -13.5, -18.2, -21.0),
        ("BtnAnchorR", "R", +13.5, +16.8, +7.0),
    ]:
        cmds3.append(cmd("solid.cylinder", diameter=5.0, height=4.4,
                         base=[px, 18.5, 25.0], operation="join", targets=["upper_shell"], name=f"V2_US_{sid}"))
        # Strut drops straight from inner roof (Z_in~26.4, Z_out~28.4) down to Z=20.0 -> 0 warnings & >=1.4 mm below Z_out!
        cmds3.append(cmd("solid.box", length=1.4, width=1.6, height=7.0,
                         corner=[sx0, 20.6, 20.0], operation="join", targets=["upper_shell"], name=f"V2_US_BaffleStrut_{side_tag}"))
        cmds3.append(cmd("solid.box", length=14.0, width=2.4, height=1.6,
                         corner=[gx0, 21.8, 20.0], operation="join", targets=["upper_shell"], name=f"V2_US_Baffle_{side_tag}"))
        cmds3.append(cmd("solid.cylinder", diameter=1.75, height=3.8,
                         base=[px, 18.5, 24.8], operation="cut", targets=["upper_shell"], name=f"V2_US_{sid}_Pilot"))

    run_stage(client, "V2-B3d: Upper Shell M2 Bosses, Bilateral Anchors & Monolithic Baffles", cmds3)


def build_buttons_and_dpi(client: SolidCraftMCPClient) -> None:
    """Phase V2-B4: Bilateral Sculpted L/R Paddles, 4x Contoured Side Caps, and Recessed DPI Button."""
    front_st = STATIONS[7:] + [CAP_NOSE]  # S7 (+15) .. S13 (+61.5), CAP_NOSE (+62.0)

    # 1. Left & Right Primary Paddles (strictly bilateral mirror about X=0!)
    #    Split at Y = 24.0 + button_gap (24.8), |X| >= 5.5 + button_gap (6.3), Z >= 12.0 + button_gap (12.8)
    for tag, sgn, bname in [("BL", -1, "btn_left"), ("BR", +1, "btn_right")]:
        cmds_b = _build_shell_loft_cmds(f"V2_{tag}", front_st, bname, slice(0, -1))
        x_trim = -42.0 if sgn < 0 else "5.5 mm + button_gap"
        x_len = 35.7
        x_leaf = -16.5 if sgn < 0 else +10.5
        x_bridge = -16.0 if sgn < 0 else +11.0
        px_hole = -13.5 if sgn < 0 else +13.5
        sx_expr = "-main_sw_x - 2.5 mm" if sgn < 0 else "main_sw_x - 2.5 mm"
        cmds_b.extend([
            cmd("solid.box", length=x_len, width=40.0, height=34.0,
                corner=[x_trim, "24.0 mm + button_gap", "12.0 mm + button_gap"],
                operation="intersect", targets=[bname], name=f"V2_{tag}_Trim"),
            # Vertical bridge FIRST (touches paddle underside Z_in~26.3, stays >=0.8 mm below Z_out~28.3 -> 0 poke-through!), THEN rear flex hinge leaf -> 0 warnings!
            cmd("solid.box", length=5.0, width=2.0, height=3.1,
                corner=[x_bridge, 25.2, 24.4], operation="join", targets=[bname], name=f"V2_{tag}_HingeBridge"),
            cmd("solid.box", length=6.0, width=10.5, height=1.6,
                corner=[x_leaf, 16.3, 23.2], operation="join", targets=[bname], name=f"V2_{tag}_HingeLeaf"),
            # M2 mounting hole matching BtnAnchor (+-13.5, +18.5)
            cmd("solid.cylinder", diameter=2.3, height=3.0,
                base=[px_hole, 18.5, 22.6], operation="cut", targets=[bname], name=f"V2_{tag}_HingeHole"),
            # Switch Actuator Stem at (+-13.0, +45.5): 5x5 pad ending at Z = 14.05 (0.10 mm above SW1/SW2 FP 13.95!), top Z=19.25 (strictly inside outer dome Z_out~20.0 -> 0 poke-through!)
            cmd("solid.box", length=5.0, width=5.0, height=5.20,
                corner=[sx_expr, "main_sw_y + 3.5 mm - 2.5 mm", "pcb_top_z + main_sw_fp + button_preload_gap"],
                operation="join", targets=[bname], name=f"V2_{tag}_Stem"),
        ])
        run_stage(client, f"V2-B4: Primary Paddle ({bname})", cmds_b)

    # 2. 4x Strictly Bilateral Sculpted Contoured Side Buttons (Left & Right, Back Y=-4 / Fwd Y=+14, Z=20.0)
    #    Outer cap (13.0 Y x 5.0 Z) contoured to +1.50 mm outward-offset loft, inner face at |X|=28.20 (0.10 mm clear of
    #    D2LS-21 plunger FP 28.10, exact 0.40 mm static gap to 13.8x5.8 cutout!), plus compact planar captive retention
    #    ears at front/rear ends ONLY (|Y-cy| in [5.8..7.6], Z in [18.6..21.4], |X|=26.2..27.1 -> >=0.70 mm clear of
    #    curved upper_shell inner wall, >=1.50 mm clear of D2LS-21 switches, >=1.60 mm clear of side PCBs, ultra-fast B-Rep!).
    flank_st = STATIONS[3:10]  # S3 (-28) .. S9 (+33)
    cmds_s: list[dict[str, Any]] = []
    idx_sb = 0
    for side_tag, sgn in [("l", -1), ("r", +1)]:
        for pos_tag, cy in [("back", -4.0), ("fwd", +14.0)]:
            idx_sb += 1
            bname = f"btn_side_{side_tag}_{pos_tag}"
            clip_out = f"_v2_sb_clip_{idx_sb}"
            cmds_s.extend(_build_fixed_offset_loft_cmds(f"V2_SBC{idx_sb}", flank_st, clip_out, inward_mm=-1.50, bottom_z_expr="-seam_z"))
            dir_out = "negative" if sgn < 0 else "positive"
            sk_off = -28.20 if sgn < 0 else +28.20
            ear_x0 = -27.10 if sgn < 0 else +26.20
            neck_x0 = -29.60 if sgn < 0 else +26.60

            cmds_s.extend([
                # Main contoured cap (13.0 x 5.0, Z=18.0, |X| >= 28.20 -> 0.10 mm preload gap to D2LS-21 FP 28.10, 0.40 mm radial gap to cutout!)
                cmd("sketch.create", plane="YZ", name=f"Sk_V2_{bname}_Cap", offset=sk_off),
                cmd("sketch.rectangle.rounded", p0=[cy - 6.5, 18.0 - 2.5], p1=[cy + 6.5, 18.0 + 2.5], radius=1.8),
                cmd("sketch.finish"),
                cmd("solid.extrude", sketch=f"Sk_V2_{bname}_Cap", distance=10.0, direction=dir_out,
                    taper=-5.0, body_name=bname, name=f"V2_{bname}_CapRaw"),
                cmd("solid.combine", target=bname, tools=[clip_out], operation="intersect", name=f"V2_{bname}_Contour"),
            ])
            for end_tag, ny_lo, ey_lo in [("rear", cy - 6.3, cy - 7.6), ("front", cy + 5.2, cy + 5.8)]:
                # Neck FIRST (strictly inside +-6.9 cutout, touches cap at |X|=28.2..29.6), THEN planar ear onto neck -> 0 warnings!
                cmds_s.append(cmd("solid.box", length=3.0, width=1.1, height=2.6,
                                  corner=[neck_x0, round(ny_lo, 2), 16.7],
                                  operation="join", targets=[bname], name=f"V2_{bname}_Neck_{end_tag}"))
                cmds_s.append(cmd("solid.box", length=0.9, width=1.8, height=2.8,
                                  corner=[ear_x0, round(ey_lo, 2), 16.6],
                                  operation="join", targets=[bname], name=f"V2_{bname}_Ear_{end_tag}"))
    run_stage(client, "V2-B4c: 4x Bilateral Sculpted Side Thumb Buttons", cmds_s)

    # 3. Recessed Tactile DPI Button (`btn_dpi`) at (0, +15.0, Z=36.0) with downward actuator stem to SW_DPI (Z=9.90)!
    #    Retention collar sits at Z=30.8..32.0 (strictly >=0.50 mm below downward-sloping inner roof at Y=+20!)
    cmds_dpi = [
        # 6.0 x 8.0 rounded cap passing cleanly through 6.8 x 8.8 upper_shell cutout (Z=31.8..36.0, exact 0.40 mm radial gap!)
        cmd("sketch.create", plane="XY", name="Sk_V2_DPICap", offset=31.8),
        cmd("sketch.rectangle.rounded", p0=[-3.0, 15.0 - 4.0], p1=[+3.0, 15.0 + 4.0], radius=1.5),
        cmd("sketch.finish"),
        cmd("solid.extrude", sketch="Sk_V2_DPICap", distance=4.2, body_name="btn_dpi", name="V2_DPI_Cap"),
        # Shallow tactile finger dish on top face
        cmd("solid.cylinder", diameter=4.2, height=0.6, base=[0.0, 15.0, 35.6],
            operation="cut", targets=["btn_dpi"], name="V2_DPI_Dish"),
        # Internal retention collar well below upper_shell roof (Z=30.8..32.0)
        cmd("sketch.create", plane="XY", name="Sk_V2_DPICollar", offset=30.8),
        cmd("sketch.rectangle.rounded", p0=[-4.0, 15.0 - 5.0], p1=[+4.0, 15.0 + 5.0], radius=1.4),
        cmd("sketch.finish"),
        cmd("solid.extrude", sketch="Sk_V2_DPICollar", distance=1.2, operation="join", targets=["btn_dpi"], name="V2_DPI_Collar"),
        # Slender central plunger rod descending to Z=9.90 (0.10 mm clear above SW_DPI plunger 9.80!)
        cmd("solid.cylinder", diameter=2.4, height=21.4, base=[0.0, 15.0, 9.90],
            operation="join", targets=["btn_dpi"], name="V2_DPI_PlungerRod"),
    ]
    run_stage(client, "V2-B4d: Recessed Tactile DPI Button & Plunger", cmds_dpi)


def build_scroll_wheel_and_elevated_cradle(client: SolidCraftMCPClient) -> None:
    """Phase V2-B5: Elevated Ø20.0 x 7.4 mm Knurled Scroll Wheel + Elevated Carrier Cradle (Z=6.65..26.0)."""
    cmds: list[dict[str, Any]] = []

    # 1. Scroll Wheel (OD 20.0, width 7.4 @ X=-3.7..+3.7, centered at Y=41.0, Z=26.0)
    cmds.extend([
        cmd("solid.cylinder", diameter="wheel_od", height="wheel_width",
            base=["-wheel_width / 2", "wheel_y", "wheel_z"], axis=[1, 0, 0],
            body_name="scroll_wheel", name="V2_SW_Rim"),
        cmd("solid.cylinder", diameter="wheel_od - 4.8 mm", height=2.4,
            base=["-wheel_width / 2 - 0.1 mm", "wheel_y", "wheel_z"], axis=[1, 0, 0],
            operation="cut", targets=["scroll_wheel"], name="V2_SW_RecL"),
        cmd("solid.cylinder", diameter="wheel_od - 4.8 mm", height=2.4,
            base=["wheel_width / 2 - 2.3 mm", "wheel_y", "wheel_z"], axis=[1, 0, 0],
            operation="cut", targets=["scroll_wheel"], name="V2_SW_RecR"),
        cmd("solid.cylinder", diameter=6.0, height="wheel_width",
            base=["-wheel_width / 2", "wheel_y", "wheel_z"], axis=[1, 0, 0],
            operation="join", targets=["scroll_wheel"], name="V2_SW_Hub"),
        cmd("solid.cylinder", diameter=3.4, height="wheel_width + 1.0 mm",
            base=["-wheel_width / 2 - 0.5 mm", "wheel_y + 5.3 mm", "wheel_z"], axis=[1, 0, 0],
            operation="cut", targets=["scroll_wheel"], name="V2_SW_Spoke1"),
        cmd("solid.pattern.circular", features=["V2_SW_Spoke1"],
            axis={"origin": [0.0, "wheel_y", "wheel_z"], "dir": [1, 0, 0]}, count=6, name="V2_SW_Spokes"),
        cmd("solid.cylinder", diameter=0.9, height="wheel_width - 1.2 mm",
            base=["-wheel_width / 2 + 0.6 mm", "wheel_y", "wheel_z + wheel_od / 2 + 0.12 mm"], axis=[1, 0, 0],
            operation="cut", targets=["scroll_wheel"], name="V2_SW_Tread1"),
        cmd("solid.pattern.circular", features=["V2_SW_Tread1"],
            axis={"origin": [0.0, "wheel_y", "wheel_z"], "dir": [1, 0, 0]}, count=24, name="V2_SW_Treads"),
        # Left 1.74 mm hex axle engaging elevated scroll_encoder (X=-8.7..-3.4)
        cmd("sketch.create", plane="YZ", name="Sk_V2_HexAxle", offset=-8.7),
        cmd("sketch.polygon.circumscribed", center=["wheel_y", "wheel_z"], sides=6, radius=0.87),
        cmd("sketch.finish"),
        cmd("solid.extrude", sketch="Sk_V2_HexAxle", distance=5.4,
            operation="join", targets=["scroll_wheel"], name="V2_SW_HexAxle"),
        # Right Ø2.40 cylindrical pivot stub (X=+3.4..+6.4)
        cmd("solid.cylinder", diameter=2.40, height=3.1,
            base=["wheel_width / 2 - 0.3 mm", "wheel_y", "wheel_z"], axis=[1, 0, 0],
            operation="join", targets=["scroll_wheel"], name="V2_SW_RightStub"),
    ])

    # 2. Scroll Carrier & Pivot Cradle (`scroll_cradle`):
    #    Elevated bridge frame starting at Z=8.15 mm (strictly clearing D1 Z_top=7.75 mm, SW_RST 7.41/8.10 mm,
    #    and all 11x 0402 passives <=7.11 mm, while 0.05 mm clear below scroll_wheel bottom Z=8.80 mm!).
    #    Cutout pockets cradle scroll_encoder (-X) and switch_middle (+X) without touching Z<8.15 components;
    #    front/rear tie-bars and center web remain one monolithic closed solid.
    cmds.extend([
        cmd("solid.box", length=15.5, width=11.6, height=0.40,
            corner=[-8.9, 35.2, 8.35], body_name="scroll_cradle", name="V2_SC_Deck"),
        cmd("solid.box", length=3.95, width=9.90, height=1.00,
            corner=[-8.95, "wheel_y - 4.95 mm", 8.20],
            operation="cut", targets=["scroll_cradle"], name="V2_SC_EncPocket"),
        cmd("solid.box", length=6.30, width=6.30, height=1.00,
            corner=[3.80, "wheel_y - 3.15 mm", 8.20],
            operation="cut", targets=["scroll_cradle"], name="V2_SC_SwPocket"),
        # Rear pivot column rising on +X behind switch_middle (X=4.6..6.6, Y=35.2..37.4, Z=8.75..19.8)
        cmd("solid.box", length=2.0, width=2.2, height=11.05,
            corner=[4.6, 35.2, 8.75], operation="join", targets=["scroll_cradle"], name="V2_SC_PivotCol"),
        # Cantilever bearing arm forward to wheel axis Y=41.0 (Z=17.1..20.5 -> >=2.45 mm below Z_in!)
        cmd("solid.box", length=2.0, width=6.6, height=3.4,
            corner=[4.6, 35.2, "wheel_z - 1.7 mm"], operation="join", targets=["scroll_cradle"], name="V2_SC_Arm"),
        # Circular bearing yoke around right axle stub (OD 4.8 -> Z_top=21.20 vs Z_in=22.95!)
        cmd("solid.cylinder", diameter=4.8, height=2.0,
            base=[4.6, "wheel_y", "wheel_z"], axis=[1, 0, 0],
            operation="join", targets=["scroll_cradle"], name="V2_SC_Yoke"),
        # Actuator drop-pad over switch_middle (+6.95, +41.0, ending Z=15.15 -> 0.05 mm above CMI627301D07 FP 15.10!)
        cmd("solid.box", length=3.1, width=3.2, height=1.8,
            corner=[5.35, "wheel_y - 1.6 mm", "wheel_z - 1.7 mm"],
            operation="join", targets=["scroll_cradle"], name="V2_SC_ClickArm"),
        cmd("solid.box", length=3.0, width=3.2, height=2.15,
            corner=[5.45, "wheel_y - 1.6 mm", 15.15],
            operation="join", targets=["scroll_cradle"], name="V2_SC_ClickPad"),
        # Bearing yoke bore (ID 2.70 -> 0.15 mm radial clearance around Ø2.40 stub)
        cmd("solid.cylinder", diameter=2.70, height=3.0,
            base=[4.2, "wheel_y", "wheel_z"], axis=[1, 0, 0],
            operation="cut", targets=["scroll_cradle"], name="V2_SC_Bore"),
    ])

    run_stage(client, "V2-B5: Elevated Ø20 Scroll Wheel & Carrier Cradle", cmds)


def organize_materials_and_assembly(client: SolidCraftMCPClient) -> None:
    """Phase V2-C: Split-Arc Nocturne PBR Finishes, Print Faces, Components & As-Built Joints."""
    pbr_cmds = [
        # Deep fine-matte graphite monocoque shell
        cmd("appearance.assign", bodies=["upper_shell"], color="#272b33", opacity=1.0,
            pbr={"metallic": 0.06, "roughness": 0.44, "dielectric_ior": 1.50}),
        # Slightly darker satin-black click paddles & DPI key
        cmd("appearance.assign", bodies=["btn_left", "btn_right", "btn_dpi"], color="#1c2026", opacity=1.0,
            pbr={"metallic": 0.08, "roughness": 0.34, "dielectric_ior": 1.50}),
        # Tactical matte lower chassis
        cmd("appearance.assign", bodies=["lower_chassis"], color="#181b21", opacity=1.0,
            pbr={"metallic": 0.05, "roughness": 0.50, "dielectric_ior": 1.50}),
        # Low-gloss dark titanium/graphite bilateral side caps (restrained futuristic two-tone)
        cmd("appearance.assign", bodies=["btn_side_l_back", "btn_side_l_fwd", "btn_side_r_back", "btn_side_r_fwd"],
            color="#3a414e", opacity=1.0, pbr={"metallic": 0.20, "roughness": 0.30, "dielectric_ior": 1.50}),
        # Translucent smoke diffusers (flanks subtle ice-cyan tint when powered; rear halo dark unpowered smoke!)
        cmd("appearance.assign", bodies=["diffuser_flank_l", "diffuser_flank_r"],
            color="#5ea6c8", opacity=1.0, pbr={"metallic": 0.10, "roughness": 0.18, "dielectric_ior": 1.49}),
        cmd("appearance.assign", bodies=["diffuser_rear_halo"],
            color="#303640", opacity=1.0, pbr={"metallic": 0.08, "roughness": 0.22, "dielectric_ior": 1.49}),
        # Machined-slate scroll wheel & carrier
        cmd("appearance.assign", bodies=["scroll_wheel"], color="#444c59", opacity=1.0,
            pbr={"metallic": 0.32, "roughness": 0.34, "dielectric_ior": 1.50}),
        cmd("appearance.assign", bodies=["scroll_cradle"], color="#3b424d", opacity=1.0,
            pbr={"metallic": 0.05, "roughness": 0.46, "dielectric_ior": 1.50}),
        # FR-4 matte emerald PCBs
        cmd("appearance.assign", bodies=["pcb_main", "pcb_side_left", "pcb_side_right"], color="#145c3c", opacity=1.0,
            pbr={"metallic": 0.10, "roughness": 0.38, "dielectric_ior": 1.55}),
        # RF Shield Can & USB-C metal
        cmd("appearance.assign", bodies=["module_mdbt50q", "scroll_encoder", "usb_c_port"], color="#b8c0cc", opacity=1.0,
            pbr={"metallic": 0.85, "roughness": 0.24, "dielectric_ior": 1.50}),
        # Switches, sensor, lens, connectors
        cmd("appearance.assign", bodies=["sensor_pmw3360", "switch_left", "switch_right", "switch_dpi", "switch_mode",
                                         "switch_side_left_back", "switch_side_left_fwd", "switch_side_right_back", "switch_side_right_fwd"],
            color="#1e232c", opacity=1.0, pbr={"metallic": 0.06, "roughness": 0.44, "dielectric_ior": 1.50}),
        cmd("appearance.assign", bodies=["switch_middle", "conn_j_bat", "conn_j_wheel"], color="#d8dde4", opacity=1.0,
            pbr={"metallic": 0.05, "roughness": 0.40, "dielectric_ior": 1.50}),
        cmd("appearance.assign", bodies=["lens_lm19_lsi"], color="#74bfe8", opacity=1.0,
            pbr={"metallic": 0.15, "roughness": 0.10, "dielectric_ior": 1.52}),
        # Protected 1S LiPo Battery Keep-Out (sleek metallic silver-blue pouch)
        cmd("appearance.assign", bodies=["battery_keepout"], color="#2b86e3", opacity=1.0,
            pbr={"metallic": 0.25, "roughness": 0.35, "dielectric_ior": 1.50}),
        # Virgin white PTFE skates
        cmd("appearance.assign", bodies=["skate_fl", "skate_fr", "skate_rl", "skate_rr", "skate_heel", "skate_sensor"],
            color="#f2f4f7", opacity=1.0, pbr={"metallic": 0.0, "roughness": 0.22, "dielectric_ior": 1.38}),
    ]
    run_stage(client, "V2-C1: Split-Arc Nocturne PBR Studio Materials", pbr_cmds)

    asm_cmds = [
        cmd("component.create", name="Lower_Chassis", parent="root", activate=False, grounded=True),
        cmd("component.create", name="Upper_Shell", parent="root", activate=False, grounded=False),
        cmd("component.create", name="Main_Buttons", parent="root", activate=False, grounded=False),
        cmd("component.create", name="Side_Buttons_L", parent="root", activate=False, grounded=False),
        cmd("component.create", name="Side_Buttons_R", parent="root", activate=False, grounded=False),
        cmd("component.create", name="DPI_Button", parent="root", activate=False, grounded=False),
        cmd("component.create", name="Diffusers", parent="root", activate=False, grounded=False),
        cmd("component.create", name="Scroll_Wheel_Asm", parent="root", activate=False, grounded=False),
        cmd("component.create", name="Scroll_Cradle_Asm", parent="root", activate=False, grounded=False),
        cmd("component.create", name="Electronics_PCB", parent="root", activate=False, grounded=False),
        cmd("component.create", name="Battery_Keepout", parent="root", activate=False, grounded=False),
        cmd("component.create", name="PTFE_Skates", parent="root", activate=False, grounded=False),
        cmd("component.move_bodies", component="Lower_Chassis", bodies=["lower_chassis"]),
        cmd("component.move_bodies", component="Upper_Shell", bodies=["upper_shell"]),
        cmd("component.move_bodies", component="Main_Buttons", bodies=["btn_left", "btn_right"]),
        cmd("component.move_bodies", component="Side_Buttons_L", bodies=["btn_side_l_back", "btn_side_l_fwd"]),
        cmd("component.move_bodies", component="Side_Buttons_R", bodies=["btn_side_r_back", "btn_side_r_fwd"]),
        cmd("component.move_bodies", component="DPI_Button", bodies=["btn_dpi"]),
        cmd("component.move_bodies", component="Diffusers", bodies=["diffuser_flank_l", "diffuser_flank_r", "diffuser_rear_halo"]),
        cmd("component.move_bodies", component="Scroll_Wheel_Asm", bodies=["scroll_wheel"]),
        cmd("component.move_bodies", component="Scroll_Cradle_Asm", bodies=["scroll_cradle"]),
        cmd("component.move_bodies", component="Battery_Keepout", bodies=["battery_keepout"]),
        cmd("component.move_bodies", component="Electronics_PCB", bodies=[
            "pcb_main", "sensor_pmw3360", "lens_lm19_lsi", "module_mdbt50q",
            "switch_left", "switch_right", "usb_c_port", "switch_dpi", "switch_mode",
            "conn_j_bat", "conn_j_wheel", "scroll_encoder", "switch_middle",
            "pcb_side_left", "pcb_side_right",
            "switch_side_left_back", "switch_side_left_fwd", "switch_side_right_back", "switch_side_right_fwd",
        ]),
        cmd("component.move_bodies", component="PTFE_Skates", bodies=[
            "skate_fl", "skate_fr", "skate_rl", "skate_rr", "skate_heel", "skate_sensor",
        ]),
        cmd("occurrence.ground", occurrence="Lower_Chassis:1", grounded=True),
        cmd("joint.as_built", type="rigid", a="Lower_Chassis:1", b="PTFE_Skates:1",
            at={"point": [0, 0, 0.5], "z": [0, 0, 1]}, name="J_Skates_Fixed"),
        cmd("joint.as_built", type="rigid", a="Lower_Chassis:1", b="Electronics_PCB:1",
            at={"point": [0, 0, 5.0], "z": [0, 0, 1]}, name="J_PCB_Mounted"),
        cmd("joint.as_built", type="rigid", a="Lower_Chassis:1", b="Battery_Keepout:1",
            at={"point": [0, -30, 10.0], "z": [0, 0, 1]}, name="J_Battery_Bay"),
        cmd("joint.as_built", type="rigid", a="Lower_Chassis:1", b="Upper_Shell:1",
            at={"point": [0, 0, 6.0], "z": [0, 0, 1]}, name="J_Shell_Fastened"),
        cmd("joint.as_built", type="rigid", a="Upper_Shell:1", b="Diffusers:1",
            at={"point": [0, 0, 8.0], "z": [0, 0, 1]}, name="J_Diffusers_Seated"),
        cmd("joint.as_built", type="rigid", a="Upper_Shell:1", b="Main_Buttons:1",
            at={"point": [0, 18.5, 25.0], "z": [0, 0, 1]}, name="J_MainButtons"),
        cmd("joint.as_built", type="rigid", a="Upper_Shell:1", b="Side_Buttons_L:1",
            at={"point": [-29.0, 5.0, 18.0], "z": [-1, 0, 0]}, name="J_SideButtons_L"),
        cmd("joint.as_built", type="rigid", a="Upper_Shell:1", b="Side_Buttons_R:1",
            at={"point": [+29.0, 5.0, 18.0], "z": [1, 0, 0]}, name="J_SideButtons_R"),
        cmd("joint.as_built", type="rigid", a="Upper_Shell:1", b="DPI_Button:1",
            at={"point": [0, 15.0, 34.0], "z": [0, 0, 1]}, name="J_DPI_Button"),
        cmd("joint.as_built", type="rigid", a="Lower_Chassis:1", b="Scroll_Cradle_Asm:1",
            at={"point": [0, 41.0, 8.35], "z": [0, 0, 1]}, name="J_ScrollCradle"),
        cmd("joint.as_built", type="revolute", a="Scroll_Cradle_Asm:1", b="Scroll_Wheel_Asm:1",
            at={"point": [0, 41.0, 18.8], "z": [1, 0, 0]}, name="J_ScrollWheel_Spin"),
    ]
    run_stage(client, "V2-C2: Assembly Components & Bilateral Mechanical Joints", asm_cmds)


def inspect_binary_stl(p: Path) -> dict[str, Any]:
    data = p.read_bytes()
    tri_count = struct.unpack("<I", data[80:84])[0]
    expected_len = 84 + 50 * tri_count
    xmin = ymin = zmin = float("inf")
    xmax = ymax = zmax = float("-inf")
    off = 84
    for _ in range(tri_count):
        vals = struct.unpack_from("<12f", data, off)
        for v in (3, 6, 9):
            x, y, z = vals[v], vals[v + 1], vals[v + 2]
            if x < xmin: xmin = x
            if x > xmax: xmax = x
            if y < ymin: ymin = y
            if y > ymax: ymax = y
            if z < zmin: zmin = z
            if z > zmax: zmax = z
        off += 50
    return {
        "file": p.name, "bytes": len(data), "triangles": tri_count,
        "byte_exact": len(data) == expected_len,
        "bbox_min": [round(xmin, 4), round(ymin, 4), round(zmin, 4)],
        "bbox_max": [round(xmax, 4), round(ymax, 4), round(zmax, 4)],
        "bed_ready": abs(zmin) < 0.05 and zmin >= -0.01,
    }


def inspect_3mf(p: Path) -> dict[str, Any]:
    objs = []
    with zipfile.ZipFile(p, "r") as zf:
        root = ET.fromstring(zf.read("3D/3dmodel.model"))
    ns = {"m": "http://schemas.microsoft.com/3dmanufacturing/core/2015/02"}
    for obj in root.findall(".//m:object", ns):
        name = obj.attrib.get("name", obj.attrib.get("id", "?"))
        verts = obj.findall(".//m:vertex", ns)
        tris = obj.findall(".//m:triangle", ns)
        if not verts:
            continue
        xs = [float(v.attrib["x"]) for v in verts]
        ys = [float(v.attrib["y"]) for v in verts]
        zs = [float(v.attrib["z"]) for v in verts]
        objs.append({
            "name": name, "vertices": len(verts), "triangles": len(tris),
            "bbox_min": [round(min(xs), 4), round(min(ys), 4), round(min(zs), 4)],
            "bbox_max": [round(max(xs), 4), round(max(ys), 4), round(max(zs), 4)],
            "bed_ready": abs(min(zs)) < 0.05 and min(zs) >= -0.01,
        })
    return {"file": p.name, "bytes": p.stat().st_size, "objects": objs, "all_bed_ready": all(o["bed_ready"] for o in objs)}


def validate_and_export(client: SolidCraftMCPClient) -> dict[str, Any]:
    VAL_DIR.mkdir(parents=True, exist_ok=True)
    MFG_DIR.mkdir(parents=True, exist_ok=True)

    # 1. Timeline health + bilateral symmetry check + full measure
    d = client.inspect_design(measure=False, sketches=False)
    tl = d.get("timeline", [])
    errs = [f for f in tl if f.get("error")]
    warns = [f for f in tl if f.get("warning")]
    print(f"\n[HEALTH] Timeline: {len(tl)} features, {len(d.get('params', []))} params, errors={len(errs)}, warnings={len(warns)}")
    for w in warns:
        print(f"  [WARN] {w.get('name')}: {w.get('warning')}")

    m = client.measure()
    (VAL_DIR / "measure.json").write_text(json.dumps(m, indent=2), encoding="utf-8")
    bmap = {b["name"]: b for b in m.get("bodies", [])}
    us_bb = bmap["upper_shell"]["bbox"]
    sym_err = abs(abs(us_bb["min"][0]) - abs(us_bb["max"][0]))
    print(f"  Upper shell bbox: X=[{us_bb['min'][0]:.4f}, {us_bb['max'][0]:.4f}] (bilateral symmetry delta={sym_err:.6f} mm), Y=[{us_bb['min'][1]:.3f}, {us_bb['max'][1]:.3f}], Z=[{us_bb['min'][2]:.3f}, {us_bb['max'][2]:.3f}]")

    # 2. Full interference check (all 40 bodies, 0 exclusions!) + strict zero-tolerance mechanical clearance check
    all_body_names = [b["name"] for b in m.get("bodies", [])]
    orphan_bodies = [n for n in all_body_names if n.startswith("_")]
    print(f"  Total bodies: {len(all_body_names)}, orphan temp bodies: {orphan_bodies}")
    assert not orphan_bodies, f"Found orphan temporary bodies: {orphan_bodies}"

    mech_bodies = [
        "lower_chassis", "upper_shell", "btn_left", "btn_right",
        "btn_side_l_back", "btn_side_l_fwd", "btn_side_r_back", "btn_side_r_fwd",
        "btn_dpi", "diffuser_flank_l", "diffuser_flank_r", "diffuser_rear_halo",
        "scroll_wheel", "scroll_cradle", "battery_keepout",
        "skate_fl", "skate_fr", "skate_rl", "skate_rr", "skate_heel", "skate_sensor",
    ]
    print(f"[CHECK] Running strict zero-tolerance mechanical clearance check ({len(mech_bodies)} bodies, min_volume=0, tolerance=0)...")
    strict_clr = client.call_command(
        "inspect.clearance",
        {"bodies": mech_bodies, "against": mech_bodies, "clearance": 0.45, "min_volume": 0.0, "tolerance": 0.0},
    )
    (VAL_DIR / "strict_mechanical_clearance.json").write_text(json.dumps(strict_clr, indent=2), encoding="utf-8")
    print(f"  Strict mechanical overlaps: {len(strict_clr.get('overlaps', []))}, near<0.45mm: {len(strict_clr.get('near', []))}, unchecked={strict_clr.get('unchecked_count', 0)}")
    for ov in strict_clr.get("overlaps", []):
        print(f"   ! STRICT OVERLAP: {ov.get('a')} <-> {ov.get('b')} vol={ov.get('volume_mm3')}")

    print("[CHECK] Running full all-body interference check (budget_s=900)...")
    inter = client.call_command("inspect.interference", {"budget_s": 900})
    (VAL_DIR / "interference.json").write_text(json.dumps(inter, indent=2), encoding="utf-8")
    print(f"  Full interference: count={inter.get('count')}, unchecked={len(inter.get('unchecked', []))}, ms={round(inter.get('ms', 0), 1)}")
    for it in inter.get("interferences", []):
        print(f"   ! OVERLAP: {it.get('a')} <-> {it.get('b')} vol={round(it.get('volume_mm3', 0), 6)} bbox={it.get('bbox')}")

    # 3. Holes & Joints
    holes = {
        "lower_chassis": client.call_command("inspect.holes", {"body": "lower_chassis"}),
        "upper_shell": client.call_command("inspect.holes", {"body": "upper_shell"}),
        "pcb_main": client.call_command("inspect.holes", {"body": "pcb_main"}),
    }
    (VAL_DIR / "holes.json").write_text(json.dumps(holes, indent=2), encoding="utf-8")
    joints = client.call_command("joint.list", {})
    (VAL_DIR / "assembly_and_timeline.json").write_text(json.dumps({
        "joints": joints, "timeline_count": len(tl), "params_count": len(d.get("params", [])),
        "timeline_errors": errs, "timeline_warnings": warns, "bilateral_symmetry_delta_mm": sym_err,
    }, indent=2), encoding="utf-8")

    # 4. Parametric rebuild test (mouse_length=132, shell_thickness=2.1 -> restore!)
    print("[CHECK] Testing parametric rebuilds (mouse_length=132 mm, shell_thickness=2.1 mm -> restore)...")
    rebuild_tests = []
    for pname, tval, dval in [("mouse_length", "132 mm", "124 mm"), ("shell_thickness", "2.1 mm", "1.9 mm")]:
        client.call_command("parameters.change", {"name": pname, "expression": tval})
        mt = client.measure(summary=True)
        dt = client.inspect_design(measure=False, sketches=False)
        te = [f for f in dt.get("timeline", []) if f.get("error")]
        tw = [f for f in dt.get("timeline", []) if f.get("warning")]
        us_t = next((b for b in mt.get("bodies", []) if b["name"] == "upper_shell"), {})
        rebuild_tests.append({
            "parameter": pname, "test_value": tval, "failed_features": len(te), "warnings": len(tw),
            "upper_shell_bbox": us_t.get("bbox"), "upper_shell_volume_mm3": us_t.get("volume_mm3"),
        })
        client.call_command("parameters.change", {"name": pname, "expression": dval})
    d_rest = client.inspect_design(measure=False, sketches=False)
    (VAL_DIR / "parametric_rebuild.json").write_text(json.dumps({
        "tests": rebuild_tests,
        "restored_errors": len([f for f in d_rest.get("timeline", []) if f.get("error")]),
        "restored_warnings": len([f for f in d_rest.get("timeline", []) if f.get("warning")]),
    }, indent=2), encoding="utf-8")

    # 5. Save canonical V2 master & export all 5 canonical STEP files
    master_sc = CAD_DIR / "mouse_v2_master.sc"
    client.call_command("file.save", {"path": str(master_sc)})
    print(f"\n[EXPORT] Saved {master_sc.name} ({master_sc.stat().st_size:,} bytes)")

    step_manifest: dict[str, Any] = {"mouse_v2_master.sc": {"bytes": master_sc.stat().st_size, "sha256": sha256_file(master_sc)}}
    for sp, opts in [
        (CAD_DIR / "mouse_v2_assembly.step", {"overwrite": True}),
        (CAD_DIR / "mouse_v2_upper_shell.step", {"bodies": ["upper_shell", "diffuser_flank_l", "diffuser_flank_r", "diffuser_rear_halo"], "overwrite": True}),
        (CAD_DIR / "mouse_v2_lower_chassis.step", {"bodies": ["lower_chassis"], "overwrite": True}),
        (CAD_DIR / "mouse_v2_buttons.step", {"bodies": ["btn_left", "btn_right", "btn_side_l_back", "btn_side_l_fwd", "btn_side_r_back", "btn_side_r_fwd", "btn_dpi"], "overwrite": True}),
        (CAD_DIR / "mouse_v2_scroll_wheel.step", {"bodies": ["scroll_wheel", "scroll_cradle"], "overwrite": True}),
    ]:
        client.call_command("file.export", {"path": str(sp), **opts})
        step_manifest[sp.name] = {"bytes": sp.stat().st_size, "sha256": sha256_file(sp)}
        print(f"  [STEP] {sp.name}: {sp.stat().st_size:,} bytes")

    return {"master_sc": master_sc, "step_manifest": step_manifest, "errors": len(errs), "warnings": len(warns), "inter_count": inter.get("count"), "strict_overlaps": len(strict_clr.get("overlaps", []))}


def export_bed_ready_manufacturing(master_sc: Path, step_manifest: dict[str, Any]) -> None:
    """Export all 4 bed-ready (Z_min >= 0.000 mm, curved_faces='chord') STLs + 14-part mouse_v2_parts.3mf."""
    print("\n[MFG] Exporting bed-ready STLs & combined 3MF plate...")
    def unlock(c: SolidCraftMCPClient) -> None:
        for j in c.call_command("joint.list", {}).get("joints", []):
            jn = j.get("name") or j.get("id")
            if jn:
                try:
                    c.call_command("joint.delete", {"joint": jn})
                except Exception:
                    pass

    with SolidCraftMCPClient(headless=True, in_file=str(master_sc)) as c:
        b0 = {b["name"]: b["bbox"] for b in c.measure(summary=True)["bodies"]}

    stl_reports: dict[str, Any] = {}
    # 1. lower_chassis.stl
    with SolidCraftMCPClient(headless=True, in_file=str(master_sc)) as c:
        unlock(c)
        c.call_command("occurrence.move", {"occurrence": "Lower_Chassis:1", "translate": [0.0, 0.0, -b0["lower_chassis"]["min"][2]], "move_grounded": True})
        c.call_command("file.export", {"path": str(MFG_DIR / "mouse_v2_lower_chassis.stl"), "bodies": ["lower_chassis"], "quality": "standard", "curved_faces": "chord", "lay_on_print_faces": False, "overwrite": True})
    stl_reports["mouse_v2_lower_chassis.stl"] = inspect_binary_stl(MFG_DIR / "mouse_v2_lower_chassis.stl")

    # 2. upper_shell.stl
    with SolidCraftMCPClient(headless=True, in_file=str(master_sc)) as c:
        unlock(c)
        c.call_command("occurrence.move", {"occurrence": "Upper_Shell:1", "translate": [0.0, 0.0, -b0["upper_shell"]["min"][2]]})
        c.call_command("file.export", {"path": str(MFG_DIR / "mouse_v2_upper_shell.stl"), "bodies": ["upper_shell"], "quality": "standard", "curved_faces": "chord", "lay_on_print_faces": False, "overwrite": True})
    stl_reports["mouse_v2_upper_shell.stl"] = inspect_binary_stl(MFG_DIR / "mouse_v2_upper_shell.stl")

    # 3. buttons.stl (btn_left, btn_right, 4x side caps, btn_dpi — all Z_min >= 0.000!)
    with SolidCraftMCPClient(headless=True, in_file=str(master_sc)) as c:
        unlock(c)
        c.call_command("occurrence.move", {"occurrence": "Main_Buttons:1", "translate": [0.0, 0.0, -min(b0["btn_left"]["min"][2], b0["btn_right"]["min"][2]) + 0.012]})
        c.call_command("occurrence.move", {"occurrence": "Side_Buttons_L:1", "axis": [0, 1, 0], "angle": -90.0, "origin": [-29.0, 5.0, 18.0]})
        c.call_command("occurrence.move", {"occurrence": "Side_Buttons_R:1", "axis": [0, 1, 0], "angle": +90.0, "origin": [+29.0, 5.0, 18.0]})
        c.call_command("occurrence.move", {"occurrence": "DPI_Button:1", "axis": [1, 0, 0], "angle": 180.0, "origin": [0.0, 15.0, 35.0]})
        mb = {b["name"]: b["bbox"] for b in c.measure(summary=True)["bodies"]}
        for bn, tx in [("btn_side_l_back", -18.0), ("btn_side_l_fwd", -18.0), ("btn_side_r_back", +18.0), ("btn_side_r_fwd", +18.0)]:
            c.call_command("solid.move", {"bodies": [bn], "translate": [tx, 0.0, -mb[bn]["min"][2] + 0.008]})
        c.call_command("occurrence.move", {"occurrence": "DPI_Button:1", "translate": [0.0, -10.0, -mb["btn_dpi"]["min"][2] + 0.005]})
        c.call_command("file.export", {
            "path": str(MFG_DIR / "mouse_v2_buttons.stl"),
            "bodies": ["btn_left", "btn_right", "btn_side_l_back", "btn_side_l_fwd", "btn_side_r_back", "btn_side_r_fwd", "btn_dpi"],
            "quality": "standard", "curved_faces": "chord", "lay_on_print_faces": False, "overwrite": True,
        })
    stl_reports["mouse_v2_buttons.stl"] = inspect_binary_stl(MFG_DIR / "mouse_v2_buttons.stl")

    # 4. scroll_wheel.stl (wheel flat on rim + scroll_cradle upright)
    with SolidCraftMCPClient(headless=True, in_file=str(master_sc)) as c:
        unlock(c)
        c.call_command("occurrence.move", {"occurrence": "Scroll_Wheel_Asm:1", "axis": [0, 1, 0], "angle": 90.0, "origin": [0.0, 41.0, 18.8]})
        ms = {b["name"]: b["bbox"] for b in c.measure(summary=True)["bodies"]}
        c.call_command("occurrence.move", {"occurrence": "Scroll_Wheel_Asm:1", "translate": [0.0, 0.0, -ms["scroll_wheel"]["min"][2] + 0.002]})
        c.call_command("occurrence.move", {"occurrence": "Scroll_Cradle_Asm:1", "translate": [24.0, 0.0, -ms["scroll_cradle"]["min"][2] + 0.002]})
        c.call_command("file.export", {
            "path": str(MFG_DIR / "mouse_v2_scroll_wheel.stl"),
            "bodies": ["scroll_wheel", "scroll_cradle"],
            "quality": "standard", "curved_faces": "chord", "lay_on_print_faces": False, "overwrite": True,
        })
    stl_reports["mouse_v2_scroll_wheel.stl"] = inspect_binary_stl(MFG_DIR / "mouse_v2_scroll_wheel.stl")

    # 5. Combined bed-ready 3MF plate (all 14 printable mechanical & diffuser parts at Z_min >= 0.000!)
    printable = [
        "lower_chassis", "upper_shell", "btn_left", "btn_right",
        "btn_side_l_back", "btn_side_l_fwd", "btn_side_r_back", "btn_side_r_fwd",
        "btn_dpi", "scroll_wheel", "scroll_cradle",
        "diffuser_flank_l", "diffuser_flank_r", "diffuser_rear_halo",
    ]
    with SolidCraftMCPClient(headless=True, in_file=str(master_sc)) as c:
        unlock(c)
        c.call_command("occurrence.move", {"occurrence": "Lower_Chassis:1", "translate": [-42.0, 0.0, -b0["lower_chassis"]["min"][2]], "move_grounded": True})
        c.call_command("occurrence.move", {"occurrence": "Upper_Shell:1", "translate": [+42.0, 0.0, -b0["upper_shell"]["min"][2]]})
        c.call_command("occurrence.move", {"occurrence": "Main_Buttons:1", "translate": [+116.0, -18.0, -min(b0["btn_left"]["min"][2], b0["btn_right"]["min"][2]) + 0.012]})
        c.call_command("occurrence.move", {"occurrence": "Side_Buttons_L:1", "axis": [0, 1, 0], "angle": -90.0, "origin": [-29.0, 5.0, 18.0]})
        c.call_command("occurrence.move", {"occurrence": "Side_Buttons_R:1", "axis": [0, 1, 0], "angle": +90.0, "origin": [+29.0, 5.0, 18.0]})
        c.call_command("occurrence.move", {"occurrence": "DPI_Button:1", "axis": [1, 0, 0], "angle": 180.0, "origin": [0.0, 15.0, 35.0]})
        c.call_command("occurrence.move", {"occurrence": "Scroll_Wheel_Asm:1", "axis": [0, 1, 0], "angle": 90.0, "origin": [0.0, 41.0, 18.8]})
        mp = {b["name"]: b["bbox"] for b in c.measure(summary=True)["bodies"]}
        for bn, tx, ty in [
            ("btn_side_l_back", +135.0, -45.0), ("btn_side_l_fwd", +135.0, -45.0),
            ("btn_side_r_back", +105.0, -45.0), ("btn_side_r_fwd", +105.0, -45.0),
        ]:
            c.call_command("solid.move", {"bodies": [bn], "translate": [tx, ty, -mp[bn]["min"][2] + 0.008]})
        c.call_command("occurrence.move", {"occurrence": "DPI_Button:1", "translate": [+116.0, -48.0, -mp["btn_dpi"]["min"][2] + 0.005]})
        c.call_command("occurrence.move", {"occurrence": "Scroll_Wheel_Asm:1", "translate": [+116.0, +25.0, -mp["scroll_wheel"]["min"][2] + 0.005]})
        c.call_command("occurrence.move", {"occurrence": "Scroll_Cradle_Asm:1", "translate": [+144.0, +25.0, -mp["scroll_cradle"]["min"][2] + 0.005]})
        for dn in ("diffuser_flank_l", "diffuser_flank_r", "diffuser_rear_halo"):
            c.call_command("solid.move", {"bodies": [dn], "translate": [-42.0, -85.0, -mp[dn]["min"][2] + 0.005]})
        c.call_command("file.export", {
            "path": str(MFG_DIR / "mouse_v2_parts.3mf"),
            "bodies": printable,
            "quality": "standard", "curved_faces": "chord", "lay_on_print_faces": False, "overwrite": True,
        })
    mf_rep = inspect_3mf(MFG_DIR / "mouse_v2_parts.3mf")

    manifest = {"cad_exports": step_manifest, "stl_reports": stl_reports, "threemf_report": mf_rep}
    (VAL_DIR / "export_manifest.json").write_text(json.dumps(manifest, indent=2), encoding="utf-8")

    print("\n================ V2 MANUFACTURING EXPORT SUMMARY ================")
    for name, rep in stl_reports.items():
        print(f"  [STL] {name:28s} tris={rep['triangles']:6d} Z=[{rep['bbox_min'][2]:.3f}, {rep['bbox_max'][2]:.3f}] bed_ready={rep['bed_ready']}")
    print(f"  [3MF] mouse_v2_parts.3mf ({mf_rep['bytes']:,} B) objects={len(mf_rep['objects'])} all_bed_ready={mf_rep['all_bed_ready']}")
    for o in mf_rep["objects"]:
        if not o["bed_ready"]:
            print(f"    ! NOT BED READY: {o['name']} Z={o['bbox_min'][2]}")


def main() -> None:
    t0 = time.time()
    with SolidCraftMCPClient(headless=True) as client:
        add_parameters(client)
        build_internal_hardware(client)
        build_lower_chassis(client)
        build_upper_shell_and_diffusers(client)
        build_buttons_and_dpi(client)
        build_scroll_wheel_and_elevated_cradle(client)
        organize_materials_and_assembly(client)
        summary = validate_and_export(client)

    export_bed_ready_manufacturing(summary["master_sc"], summary["step_manifest"])
    print(f"\n[DONE] V2 Split-Arc Nocturne build + validation + exports completed in {time.time() - t0:.1f}s!")
    print(f"  errors={summary['errors']}, warnings={summary['warnings']}, inter_count={summary['inter_count']}, strict_overlaps={summary['strict_overlaps']}")


if __name__ == "__main__":
    main()
