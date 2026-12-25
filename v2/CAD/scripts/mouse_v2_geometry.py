"""Strictly Bilateral (X=0 Mirror) Parametric Geometry for OpenSource-Mouse V2 — Split-Arc Nocturne.

Single source of truth imported from `v2/Documentation/design_parameters.md` (Stage V2-1 Frozen):
- Envelope: 124.0 L x 66.0 W x 40.0 H mm, strictly symmetric about X = 0 (0.000 mm asymmetry).
- Clamshell seam: uniform flat Z = 6.00 mm (bed-ready flat FDM print face).
- Shell wall: 1.90 mm nominal (analytical inward normal offset + longitudinal slope factor).
- Lower chassis floor: 2.00 mm (Z = 0.50..2.50 mm, 0.40x45 deg chamfer at bed contact).
- Exact bilateral flank contour with gentle ergonomic pinch waist at Y=0..+8, 1.20 mm smoke diffuser
  channels (powered left/right flanks Y=-35..+30 + unpowered rear U-halo Y=-62..-39 with 4 mm dark breaks).
"""

from __future__ import annotations

import math
from dataclasses import dataclass

REF_LENGTH = 124.0
REF_WIDTH = 66.0
REF_HEIGHT = 40.0
SEAM_Z = 6.0
BASE_BOTTOM_Z = 0.5
SHELL_T_DEFAULT = 1.90


@dataclass(frozen=True)
class BilateralStation:
    name: str
    y: float
    x_edge: float       # half-width (+X; -X is exact -x_edge)
    z_peak: float       # crown Z at X = 0
    z_sh: float         # bilateral shoulder Z at ±x_edge
    waist_scoop: float = 0.0  # symmetric subtle inward scoop at mid-flank (mm)


# Frozen Stage V2-1 stations S0..S13 (exact bilateral mirror about X=0)
STATIONS: list[BilateralStation] = [
    BilateralStation("S0",  -61.0, 11.5, 13.5,  8.5, 0.0),
    BilateralStation("S1",  -55.0, 21.5, 24.5, 13.5, 0.0),
    BilateralStation("S2",  -42.0, 28.5, 33.5, 17.5, 0.0),
    BilateralStation("S3",  -28.0, 32.0, 37.8, 19.2, 0.0),
    BilateralStation("S4",  -18.0, 32.8, 39.4, 20.0, 0.4),
    BilateralStation("S5",   -8.0, 33.0, 40.0, 20.5, 0.8),
    BilateralStation("S6",    0.0, 30.2, 39.2, 20.2, 1.1),
    BilateralStation("S7",  +15.0, 30.8, 36.2, 19.0, 0.5),
    BilateralStation("S8",  +24.0, 31.5, 33.0, 18.2, 0.0),
    BilateralStation("S9",  +33.0, 31.5, 29.2, 17.2, 0.0),
    BilateralStation("S10", +41.0, 30.5, 25.8, 16.0, 0.0),
    BilateralStation("S11", +49.0, 28.5, 21.2, 14.5, 0.0),
    BilateralStation("S12", +57.5, 21.5, 16.8, 12.5, 0.0),
    BilateralStation("S13", +61.5, 14.0, 14.4, 11.0, 0.0),
]

CAP_TAIL = BilateralStation("S_TAIL", -62.0,  9.8, 11.2,  7.6, 0.0)
CAP_NOSE = BilateralStation("S_NOSE", +62.0, 12.5, 14.0, 10.6, 0.0)


def outer_section_points(st: BilateralStation) -> list[tuple[float, float]]:
    """Return 9 strictly symmetric (X, Z) points from left seam (Z=6) over crown (X=0) to right seam (Z=6)."""
    seam_tuck = 0.962
    x_seam = st.x_edge * seam_tuck
    z_mid = SEAM_Z + 0.48 * (st.z_sh - SEAM_Z)
    x_mid = 0.5 * (x_seam + st.x_edge) - st.waist_scoop

    # Full superellipse-like arching (0.72) preserves generous headroom over SB_FL/FR, battery, and USB-C
    arch_f = 0.72
    x_u = st.x_edge * 0.54
    z_u = st.z_sh + arch_f * (st.z_peak - st.z_sh)

    return [
        (-x_seam, SEAM_Z),
        (-x_mid,  z_mid),
        (-st.x_edge, st.z_sh),
        (-x_u,    z_u),
        (0.0,     st.z_peak),
        (+x_u,    z_u),
        (+st.x_edge, st.z_sh),
        (+x_mid,  z_mid),
        (+x_seam, SEAM_Z),
    ]


def inward_normals(pts: list[tuple[float, float]]) -> list[tuple[float, float]]:
    """Compute strictly symmetric unit inward normals (nx, nz)."""
    n = len(pts)
    normals: list[tuple[float, float]] = []
    for i in range(n):
        if i == 0:
            normals.append((1.0, 0.0))
        elif i == n - 1:
            normals.append((-1.0, 0.0))
        elif i == n // 2:
            normals.append((0.0, -1.0))
        else:
            x0, z0 = pts[i - 1]
            x1, z1 = pts[i + 1]
            tx, tz = x1 - x0, z1 - z0
            mag = math.hypot(tx, tz) or 1.0
            normals.append((tz / mag, -tx / mag))
    return normals


def longitudinal_slope_factor(idx: int, stations: list[BilateralStation]) -> float:
    st = stations[idx]
    if idx == 0:
        dy, dz = stations[1].y - st.y, stations[1].z_peak - st.z_peak
    elif idx == len(stations) - 1:
        dy, dz = st.y - stations[idx - 1].y, st.z_peak - stations[idx - 1].z_peak
    else:
        dy, dz = stations[idx + 1].y - stations[idx - 1].y, stations[idx + 1].z_peak - stations[idx - 1].z_peak
    slope = abs(dz / dy) if dy != 0 else 0.0
    return min(math.hypot(1.0, slope), 1.18)


def inner_offset_vectors(idx: int, stations: list[BilateralStation]) -> list[tuple[float, float]]:
    pts = outer_section_points(stations[idx])
    norms = inward_normals(pts)
    sf = longitudinal_slope_factor(idx, stations)
    vecs: list[tuple[float, float]] = []
    for i, (nx, nz) in enumerate(norms):
        if i in (0, 8):
            vecs.append((nx * 1.02, 0.0))
        elif i == 1:
            vecs.append((+1.04, 0.0))
        elif i == 7:
            vecs.append((-1.04, 0.0))
        elif i in (2, 6):
            vecs.append((nx * 1.04, max(nz * 0.70, -0.55)))
        else:
            vecs.append((nx * 1.04, nz * 1.03 * sf))
    return vecs


def fixed_offset_vectors(idx: int, stations: list[BilateralStation]) -> list[tuple[float, float]]:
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
    base = f"{val_mm:.4f} mm * W_scale" if abs(val_mm) > 1e-6 else "0 mm"
    if abs(offset_coeff) > 1e-6:
        sign = "+" if offset_coeff >= 0 else "-"
        return f"({base}) {sign} {abs(offset_coeff):.4f} * {wall_param}"
    return base


def fmt_expr_z_for_xz(val_mm: float, offset_coeff: float = 0.0, wall_param: str = "shell_thickness",
                      keep_seam_fixed: bool = False) -> str:
    if keep_seam_fixed:
        z_expr = f"{val_mm:.4f} mm"
    else:
        dz = val_mm - SEAM_Z
        z_expr = "seam_z" if abs(dz) < 1e-6 else f"(seam_z + {dz:.4f} mm * H_scale)"
    if abs(offset_coeff) > 1e-6:
        sign = "+" if offset_coeff >= 0 else "-"
        z_expr = f"({z_expr} {sign} {abs(offset_coeff):.4f} * {wall_param})"
    return f"-({z_expr})"


def fmt_expr_y(y_mm: float) -> str:
    return "0 mm" if abs(y_mm) < 1e-6 else f"{y_mm:.4f} mm * L_scale"


def lower_chassis_section_points(st: BilateralStation) -> list[tuple[float, float]]:
    """6 symmetric (X, Z) points for lower chassis from Z=0.50 (with 0.40x45 deg chamfer) to Z=6.00."""
    x_seam = st.x_edge * 0.962
    x_low = st.x_edge * 0.918
    x_bot = x_low - 0.40
    return [
        (-x_seam, SEAM_Z),
        (-x_low,  BASE_BOTTOM_Z + 0.40),
        (-x_bot,  BASE_BOTTOM_Z),
        (+x_bot,  BASE_BOTTOM_Z),
        (+x_low,  BASE_BOTTOM_Z + 0.40),
        (+x_seam, SEAM_Z),
    ]


def interp_wall_x(y_target: float, z_target: float) -> float:
    """Return positive (+X) outer wall coordinate at (Y, Z). Left wall is exact -x."""
    all_st = [CAP_TAIL] + STATIONS + [CAP_NOSE]
    for i in range(len(all_st) - 1):
        s0, s1 = all_st[i], all_st[i + 1]
        if s0.y <= y_target <= s1.y:
            u = (y_target - s0.y) / (s1.y - s0.y)
            p0 = outer_section_points(s0)
            p1 = outer_section_points(s1)
            pts = [(p0[k][0] * (1 - u) + p1[k][0] * u, p0[k][1] * (1 - u) + p1[k][1] * u) for k in range(9)]
            # Right side segments: 8->7->6->5->4 (seam up to crown)
            for k in (8, 7, 6, 5):
                x0, z0 = pts[k]
                x1, z1 = pts[k - 1]
                if z0 <= z_target <= z1 and abs(z1 - z0) > 1e-6:
                    v = (z_target - z0) / (z1 - z0)
                    return x0 * (1 - v) + x1 * v
            return pts[6][0]
    return 30.0


def verify_clearance_math() -> dict[str, float]:
    """Analytical sanity check for V2 bilateral Split-Arc Nocturne clearances."""
    def z_at_x(st: BilateralStation, xq: float) -> float:
        pts = outer_section_points(st)
        for k in range(4, 8):
            x0, z0 = pts[k]
            x1, z1 = pts[k + 1]
            if x0 <= abs(xq) <= x1 and abs(x1 - x0) > 1e-6:
                v = (abs(xq) - x0) / (x1 - x0)
                return z0 * (1 - v) + z1 * v
        return 0.0

    s11 = next(s for s in STATIONS if s.name == "S11")
    s13 = next(s for s in STATIONS if s.name == "S13")
    s2 = next(s for s in STATIONS if s.name == "S2")
    z11_boss = z_at_x(s11, 21.5)
    z13_usbc = z_at_x(s13, 6.2)
    z2_bat = z_at_x(s2, 13.5)
    w_rear = interp_wall_x(-4.0, 20.0)
    w_fwd = interp_wall_x(+14.0, 20.0)
    return {
        "S11_z_in_at_SB_F_21.5": round(z11_boss - SHELL_T_DEFAULT, 2),
        "S11_clear_above_SB_F_11.6": round(z11_boss - SHELL_T_DEFAULT - 11.6, 2),
        "S13_z_out_at_USBC_6.2": round(z13_usbc, 2),
        "S2_z_in_at_Bat_13.5": round(z2_bat - SHELL_T_DEFAULT, 2),
        "wall_x_at_side_rear_Y-4_Z20": round(w_rear, 2),
        "wall_x_at_side_fwd_Y+14_Z20": round(w_fwd, 2),
    }


if __name__ == "__main__":
    import json
    print(json.dumps(verify_clearance_math(), indent=2))
