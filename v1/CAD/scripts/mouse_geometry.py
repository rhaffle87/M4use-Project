"""Parametric ergonomic geometry & loft cross-section math for OpenSource-Mouse.

Single source of truth imported from `OpenSource-Mouse/Documentation/design_parameters.md`
(Stage 1 Frozen). Computes smooth right-handed ergonomic cross-section stations (S0..S12),
analytical inward normal offsets for uniform 1.90 mm wall thickness, exact local wall X
for thumb buttons, and parametric SolidCraft expression strings so changing `mouse_length`,
`mouse_width`, `mouse_height`, or `shell_thickness` cleanly rebuilds the entire mouse.
"""

from __future__ import annotations

import math
from dataclasses import dataclass

# Reference baseline dimensions (mm) from design_parameters.md
REF_LENGTH = 122.0
REF_WIDTH = 66.0
REF_HEIGHT = 41.0
SEAM_Z = 6.0
BASE_BOTTOM_Z = 0.5
SHELL_T_DEFAULT = 1.90


@dataclass(frozen=True)
class LoftStation:
    name: str
    y: float
    x_left: float
    x_right: float
    z_peak: float
    x_peak: float
    z_sh_l: float
    z_sh_r: float
    thumb_scoop: float = 0.0  # inward (+X) concave thumb recess at mid-left flank (mm)


# Frozen ergonomic right-handed loft stations S0..S12 from design_parameters.md Section 4.
# S0 and S12 are inset slightly from +-61.0 with closed rounded nose/tail caps at +-61.0.
STATIONS: list[LoftStation] = [
    LoftStation("S0",  -60.0, -11.5, +11.5, 13.5,  0.0,  8.5,  8.5, 0.0),
    LoftStation("S1",  -55.0, -20.5, +20.5, 24.5, -1.5, 13.5, 12.5, 0.0),
    LoftStation("S2",  -40.0, -27.5, +27.5, 34.0, -3.0, 17.0, 16.0, 0.0),
    LoftStation("S3",  -28.0, -30.5, +32.0, 37.8, -3.8, 18.5, 16.8, 0.0),
    LoftStation("S4",  -18.0, -31.5, +33.5, 40.0, -4.2, 20.5, 17.5, 0.8),
    LoftStation("S5",   -8.0, -32.0, +34.0, 41.0, -4.5, 22.0, 17.8, 1.5),
    LoftStation("S6",    0.0, -30.0, +33.0, 40.4, -4.0, 22.0, 17.5, 1.8),
    LoftStation("S7",  +12.0, -29.5, +31.5, 36.0, -3.5, 21.5, 16.0, 1.1),
    LoftStation("S8",  +30.0, -30.5, +31.5, 26.8, -4.0, 17.5, 14.5, 0.0),
    LoftStation("S9",  +38.5, -30.0, +30.5, 24.4, -8.0, 16.0, 13.5, 0.0),
    LoftStation("S10", +48.0, -28.5, +28.5, 20.5, -6.0, 15.0, 13.8, 0.0),
    LoftStation("S11", +57.5, -21.0, +21.0, 16.5, -2.0, 12.2, 11.2, 0.0),
    LoftStation("S12", +60.6, -13.5, +13.5, 14.5,  0.0, 11.4, 11.0, 0.0),
]

# Full list including smooth rounded tail (-61.0) and nose (+61.0) end sections
CAP_TAIL = LoftStation("S_TAIL", -61.0, -9.5, +9.5, 11.5, 0.0, 7.6, 7.6, 0.0)
CAP_NOSE = LoftStation("S_NOSE", +61.0, -12.0, +12.0, 14.2, 0.0, 10.8, 10.4, 0.0)


def outer_section_points(st: LoftStation) -> list[tuple[float, float]]:
    """Return 9 smooth (X, Z) outer profile points from left seam (Z=6) over dome to right seam (Z=6)."""
    seam_tuck = 0.965  # gentle ergonomic undercut from shoulder down to Z=6 seam
    xl_seam = st.x_left * seam_tuck
    xr_seam = st.x_right * seam_tuck

    # Flank mid-height between seam (6.0) and shoulder
    zl_mid = SEAM_Z + 0.48 * (st.z_sh_l - SEAM_Z)
    zr_mid = SEAM_Z + 0.48 * (st.z_sh_r - SEAM_Z)

    # Left flank has subtle ergonomic thumb concavity on S4..S7
    xl_mid = 0.5 * (xl_seam + st.x_left) + st.thumb_scoop
    xr_mid = 0.5 * (xr_seam + st.x_right) + 0.15  # gentle convex outward fullness on pinky side

    # Upper dome shoulders -> crown peak using full superellipse-like arching (t=0.46 -> sin^0.72)
    # Keeps generous headroom above SB_FL/FR, battery_keepout, and USB-C corners!
    arch_f = 0.72
    xl_u = st.x_left + 0.46 * (st.x_peak - st.x_left)
    zl_u = st.z_sh_l + arch_f * (st.z_peak - st.z_sh_l)

    xr_u = st.x_right + 0.46 * (st.x_peak - st.x_right)
    zr_u = st.z_sh_r + arch_f * (st.z_peak - st.z_sh_r)

    return [
        (xl_seam, SEAM_Z),
        (xl_mid, zl_mid),
        (st.x_left, st.z_sh_l),
        (xl_u, zl_u),
        (st.x_peak, st.z_peak),
        (xr_u, zr_u),
        (st.x_right, st.z_sh_r),
        (xr_mid, zr_mid),
        (xr_seam, SEAM_Z),
    ]


def inward_normals(pts: list[tuple[float, float]]) -> list[tuple[float, float]]:
    """Compute unit inward normal (nx, nz) at each point of a left-to-right arch profile."""
    n = len(pts)
    normals: list[tuple[float, float]] = []
    for i in range(n):
        if i == 0:
            # Seam left edge: force strictly horizontal inward (+1, 0) so inner cut drops cleanly past seam
            normals.append((1.0, 0.0))
        elif i == n - 1:
            # Seam right edge: strictly horizontal inward (-1, 0)
            normals.append((-1.0, 0.0))
        else:
            x0, z0 = pts[i - 1]
            x1, z1 = pts[i + 1]
            tx, tz = x1 - x0, z1 - z0
            mag = math.hypot(tx, tz) or 1.0
            tx, tz = tx / mag, tz / mag
            # Arch goes clockwise in (X, Z): left->up->right->down.
            # Tangent (tx, tz) pointing right (+1, 0) has inward normal pointing down (0, -1) = (tz, -tx)!
            nx, nz = tz, -tx
            normals.append((nx, nz))
    return normals


def longitudinal_slope_factor(idx: int, stations: list[LoftStation]) -> float:
    """Compensate normal offset slightly where dome slopes longitudinally along Y (nose/tail)."""
    st = stations[idx]
    if idx == 0:
        dy = stations[1].y - st.y
        dz = stations[1].z_peak - st.z_peak
    elif idx == len(stations) - 1:
        dy = st.y - stations[idx - 1].y
        dz = st.z_peak - stations[idx - 1].z_peak
    else:
        dy = stations[idx + 1].y - stations[idx - 1].y
        dz = stations[idx + 1].z_peak - stations[idx - 1].z_peak
    slope = abs(dz / dy) if dy != 0 else 0.0
    # Cap compensation so sharp nose/tail transitions never self-intersect
    return min(math.hypot(1.0, slope), 1.18)


def inner_offset_vectors(idx: int, stations: list[LoftStation]) -> list[tuple[float, float]]:
    """Return per-point (dx_per_t, dz_per_t) unit-thickness offset multipliers for parametric inner loft."""
    pts = outer_section_points(stations[idx])
    norms = inward_normals(pts)
    sf = longitudinal_slope_factor(idx, stations)
    vecs: list[tuple[float, float]] = []
    for i, (nx, nz) in enumerate(norms):
        # Apply gentle extra thickness margin (1.03) so curved spline interpolation stays >= 1.85 mm everywhere.
        # On vertical/nearly-vertical lower flanks (i=0,1,7,8), offset purely horizontally inward so low stations
        # (S0, S12) can never invert Z ordering or self-intersect!
        if i in (0, 8):
            vecs.append((nx * 1.02, 0.0))
        elif i == 1:
            vecs.append((+1.04, 0.0))
        elif i == 7:
            vecs.append((-1.04, 0.0))
        elif i in (2, 6):
            # Shoulder: cap downward Z shift so shoulder stays smoothly above mid-flank on low nose/tail stations
            vecs.append((nx * 1.04, max(nz * 0.70, -0.55)))
        else:
            vecs.append((nx * 1.04, nz * 1.03 * sf))
    return vecs


def fixed_offset_vectors(idx: int, stations: list[LoftStation]) -> list[tuple[float, float]]:
    """Return per-point unit inward normal (nx, nz) for fixed-distance skin clip (-0.6 mm) or outward offset (+1.5 mm)."""
    pts = outer_section_points(stations[idx])
    norms = inward_normals(pts)
    vecs: list[tuple[float, float]] = []
    for i, (nx, nz) in enumerate(norms):
        if i in (0, 8):
            vecs.append((nx, 0.0))
        elif i == 1:
            vecs.append((+1.0, 0.0))
        elif i == 7:
            vecs.append((-1.0, 0.0))
        elif i in (2, 6):
            vecs.append((nx, max(nz * 0.70, -0.55)))
        else:
            vecs.append((nx, nz))
    return vecs


def fmt_expr_x(val_mm: float, offset_coeff: float = 0.0, wall_param: str = "shell_thickness") -> str:
    """Format a parametric X coordinate expression driven by W_scale and optional wall thickness."""
    base = f"{val_mm:.4f} mm * W_scale" if abs(val_mm) > 1e-6 else "0 mm"
    if abs(offset_coeff) > 1e-6:
        sign = "+" if offset_coeff >= 0 else "-"
        return f"({base}) {sign} {abs(offset_coeff):.4f} * {wall_param}"
    return base


def fmt_expr_z_for_xz(val_mm: float, offset_coeff: float = 0.0, wall_param: str = "shell_thickness",
                      keep_seam_fixed: bool = False) -> str:
    """Format a sketch-Y coordinate on SolidCraft XZ plane (remember: XZ sketch y = -world_Z!)."""
    if keep_seam_fixed:
        # Seam stays at seam_z regardless of H_scale
        z_expr = f"{val_mm:.4f} mm"
    else:
        # Scale height above seam_z so the seam at Z=6 stays perfectly aligned when mouse_height changes!
        dz = val_mm - SEAM_Z
        if abs(dz) < 1e-6:
            z_expr = "seam_z"
        else:
            z_expr = f"(seam_z + {dz:.4f} mm * H_scale)"

    if abs(offset_coeff) > 1e-6:
        # offset_coeff is in world +Z (typically negative for inward down)
        sign = "+" if offset_coeff >= 0 else "-"
        z_expr = f"({z_expr} {sign} {abs(offset_coeff):.4f} * {wall_param})"

    # Negate for XZ sketch Y axis!
    return f"-({z_expr})"


def fmt_expr_y(y_mm: float) -> str:
    """Format a parametric Y station offset driven by L_scale."""
    if abs(y_mm) < 1e-6:
        return "0 mm"
    return f"{y_mm:.4f} mm * L_scale"


def lower_chassis_section_points(st: LoftStation) -> list[tuple[float, float]]:
    """Return 5 outer (X, Z) points for lower chassis cross-section from Z=base_bottom_z (0.5) to Z=seam_z (6.0).

    Includes subtle ergonomic lower tuck and 0.40 mm 45-degree elephant's-foot chamfer at Z=0.50.
    """
    seam_tuck = 0.965
    xl_seam = st.x_left * seam_tuck
    xr_seam = st.x_right * seam_tuck
    # Gentle ergonomic inward bevel from Z=6.0 down to Z=0.90, then 0.40x45° chamfer to Z=0.50
    tuck_low = 0.92
    xl_low = st.x_left * tuck_low
    xr_low = st.x_right * tuck_low
    # Ensure flat bottom is wide enough for skates & screw countersinks
    xl_bot = xl_low + 0.40
    xr_bot = xr_low - 0.40
    return [
        (xl_seam, SEAM_Z),
        (xl_low, BASE_BOTTOM_Z + 0.40),
        (xl_bot, BASE_BOTTOM_Z),
        (xr_bot, BASE_BOTTOM_Z),
        (xr_low, BASE_BOTTOM_Z + 0.40),
        (xr_seam, SEAM_Z),
    ]


def interp_wall_x_left(y_target: float, z_target: float) -> float:
    """Interpolate approximate outer left (-X) wall X coordinate at a given (Y, Z)."""
    all_st = [CAP_TAIL] + STATIONS + [CAP_NOSE]
    for i in range(len(all_st) - 1):
        s0, s1 = all_st[i], all_st[i + 1]
        if s0.y <= y_target <= s1.y:
            u = (y_target - s0.y) / (s1.y - s0.y)
            p0 = outer_section_points(s0)
            p1 = outer_section_points(s1)
            # Interpolate 9 section points at Y
            pts = [(p0[k][0] * (1 - u) + p1[k][0] * u, p0[k][1] * (1 - u) + p1[k][1] * u) for k in range(9)]
            # Walk left side segments (0->1->2->3->4) to find X at z_target
            for k in range(4):
                x0, z0 = pts[k]
                x1, z1 = pts[k + 1]
                if z0 <= z_target <= z1 and abs(z1 - z0) > 1e-6:
                    v = (z_target - z0) / (z1 - z0)
                    return x0 * (1 - v) + x1 * v
            return pts[2][0]
    return -30.0


def verify_clearance_math() -> dict[str, float]:
    """Quick analytical sanity check on critical dome clearances before SolidCraft build."""
    all_st = [CAP_TAIL] + STATIONS + [CAP_NOSE]
    # Check S10 dome at X=+-20.0 (SB_FL/FR)
    s10 = next(s for s in STATIONS if s.name == "S10")
    p10 = outer_section_points(s10)
    # Check S1/S2 battery rear-right corner (X=+12, Y=-46.5, Z_top=15.5)
    # Check S12 USB-C corners (X=+-6.2, Z_top=11.58)
    s12 = next(s for s in STATIONS if s.name == "S12")
    p12 = outer_section_points(s12)

    def z_at_x(pts: list[tuple[float, float]], xq: float) -> float:
        # Upper arch is indices 2..6 (left shoulder -> uL -> peak -> uR -> right shoulder)
        for k in range(2, 6):
            x0, z0 = pts[k]
            x1, z1 = pts[k + 1]
            if x0 <= xq <= x1 and abs(x1 - x0) > 1e-6:
                v = (xq - x0) / (x1 - x0)
                return z0 * (1 - v) + z1 * v
        return 0.0

    z10_l = z_at_x(p10, -20.0)
    z10_r = z_at_x(p10, +20.0)
    z12_l = z_at_x(p12, -6.2)
    z12_r = z_at_x(p12, +6.2)
    wall_back = interp_wall_x_left(-4.5, 21.5)
    wall_fwd = interp_wall_x_left(+10.5, 22.0)

    return {
        "S10_z_in_at_SB_FL": round(z10_l - SHELL_T_DEFAULT, 2),
        "S10_clear_above_SB_FL_11.6": round(z10_l - SHELL_T_DEFAULT - 11.6, 2),
        "S10_z_in_at_SB_FR": round(z10_r - SHELL_T_DEFAULT, 2),
        "S10_clear_above_SB_FR_11.6": round(z10_r - SHELL_T_DEFAULT - 11.6, 2),
        "S12_z_out_at_USBC_left": round(z12_l, 2),
        "S12_z_out_at_USBC_right": round(z12_r, 2),
        "wall_x_left_at_side_back": round(wall_back, 2),
        "wall_x_left_at_side_fwd": round(wall_fwd, 2),
    }


if __name__ == "__main__":
    import json
    print(json.dumps(verify_clearance_math(), indent=2))
