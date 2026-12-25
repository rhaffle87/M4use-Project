# Manufacturing Guide (FDM 3D Printing) — OpenSource-Mouse

**Project:** OpenSource-Mouse (8 plastic parts, corrected master solid volume `43,075.74 mm³`)  
**Target Process:** Desktop FDM / FFF (`0.4 mm` nozzle standard)  
**Updated:** 2026-12-22

**Release HOLD.** Settings below are prototype recommendations, not print or strength qualification. See [current validation](design_validation.md) for measured geometry, export checks and open manufacturing/electronics blockers.

**Unresolved fit finding:** a [strict exact clearance check](../CAD/validation_data/subthreshold_diagnostic_2026-12-22/README.md) finds **0.002378116532146031 mm³** overlap between `upper_shell` and `btn_side_fwd`, in both the current master and original/staged integrated CAD. The nominal side-button gaps below do not clear this local collision. Geometry correction and tolerance/motion qualification are still required; exports are not assembly approval.

---

## 1. Exported Manufacturing Files

| File | Contents | Format Details | Verified Status |
|---|---|---|---|
| [mouse_parts.3mf](../Manufacturing/mouse_parts.3mf) | Historical eight-part export | Not refreshed: contains old support geometry | **STALE — do not use for the corrected chassis.** Corrected candidate is unapproved because of mesh-quality warnings; saved orientations also require correction in a slicer |
| [mouse_lower_chassis.stl](../Manufacturing/mouse_lower_chassis.stl) | Corrected `lower_chassis` | `1,369,384` bytes (`27,386` tris) | Watertight, consistent winding, zero degenerates; print bounds `Z≈0.00..7.00 mm`. Physical print/strength not tested |
| [mouse_upper_shell.stl](../Manufacturing/mouse_upper_shell.stl) | `upper_shell` | `12.64 MB` (`252,868` tris) | **Re-orient in slicer (see Warning below!)** |
| [mouse_buttons.stl](../Manufacturing/mouse_buttons.stl) | `btn_left`, `btn_right`, `btn_side_back`, `btn_side_fwd` | `2.51 MB` (`50,284` tris) | Combined STL; split to objects in slicer |
| [mouse_scroll_wheel.stl](../Manufacturing/mouse_scroll_wheel.stl) | `scroll_wheel`, `scroll_cradle` | `3.14 MB` (`62,726` tris) | Combined STL; split to objects in slicer |

> [!WARNING]
> **Critical Slicer Orientation Check (`mouse_upper_shell.stl`):** SolidCraft's automatic `print_face` selection (`F147:start`) exported `mouse_upper_shell.stl` standing vertically along the `Y` axis (`bbox Z: -119.80..2.20 mm`) on its narrow nose/tail cap. **Do NOT print it in that vertical export pose**—it risks bed detachment and poor layer orientation along button split walls. Always re-orient `upper_shell` manually in your slicer using the recommendations in Section 2 below.

The corrected combined-3MF candidate preserves those saved print faces: upper shell minimum **−119.8 mm**, main buttons **−9.0 mm**, wheel **−5.2 mm**, side caps **−1.3 / −0.1 mm**. They are not bed-ready placements. Do not infer slicer readiness from watertight meshes. Only the corrected individual chassis STL and two STEP exports passed their export gates; see [export evidence](../CAD/validation_data/corrected_exports_2026-12-22/manifest.json).

The [single `finest` refinement](../Manufacturing/unapproved_standoff_correction_2026-12-22/refined_candidate.md) is also **unapproved**: all eight meshes pass the recorded fidelity/topology checks, but **32 faces still miss the unchanged 25° minimum triangle-angle target**. Its 45 exporter notices include 13 target-reaching shaping-bound notices. Below-bed placements remain **NOT_READY**; no further retry or automatic promotion was performed.

---

## 2. Recommended Print Orientations & Support Strategy

| Part | Recommended Bed Orientation | Supports Required | Adhesion / Notes |
|---|---|---|---|
| `lower_chassis` | **Flat on exterior bottom (`Z = 0.50` plane down)** | **No** (small `0.30 mm` skate pocket roofs bridge easily at `0.16–0.20 mm` layers) | Optional 3–4 mm skirt; verify first-layer Z-offset to preserve `0.30 mm` skate pocket depth and `90°` countersinks. |
| `upper_shell` | **Flat on `Z = 6.00 mm` split seam rim** (preferred for strong M2 bosses & smooth dome) *OR* tilted `15–20°` rear-down for reduced stair-stepping on palm peak | **Yes — Tree / Organic supports (Build Plate Only)** touching internal underside ceiling & USB-C bridge overhang (`>45°` per `dfm_overhang_printfaces.json`) | Add **5 mm outer brim** if tilted; use `0.12 mm` layer height (or adaptive layers) on upper dome for ergonomic surface finish. Set **support interface Z-distance = `0.20 mm`**. |
| `btn_left` / `btn_right` | **Split to individual objects**; outer cosmetic surface **angled upward `25–35°`** or printed flat on rear edge / internal support pad | **Tree supports (build plate only)** if angled | Keeps visible click surfaces smooth and aligns layer lines along bending flex path (stronger click life than vertical Z layers!). |
| `btn_side_back` / `btn_side_fwd` | **Flat on inner stem base (`X = -24.80` face) or sideways** | Optional minimal tree support under compound curve | Print slowly (`30–40 mm/s` outer wall) for crisp bevelled thumb profile. |
| `scroll_wheel` | **Flat on side hub face** | **No** (or tiny internal touchpoint under hex/pivot transition if needed) | `0.12 mm` layer height improves tread ridge crispness; tune horizontal expansion (`-0.02` to `+0.04 mm`) for snug `1.74 mm` hex press-fit on encoder shaft. |
| `scroll_cradle` | **Flat on broad side face** | Minimal / none | Print at **100% infill / 4 walls** for torsional stiffness when middle-clicking. |

---

## 3. Material & Slicer Settings Comparison (`0.4 mm` Nozzle)

| Parameter | PLA / PLA+ (Prototype / Rigidity) | PETG (Daily Use / Toughness) | ABS / ASA (Lightweight / Heat-Resistant) |
|---|---|---|---|
| **Est. Total Plastic Mass (8 parts)** | `53.42 g` | `54.71 g` | `44.80 g` (ABS) / `46.09 g` (ASA) |
| **Nozzle Temp** | `205–215 °C` | `235–245 °C` | `245–260 °C` (enclosed) |
| **Bed Temp** | `55–60 °C` | `75–85 °C` | `100–110 °C` |
| **Layer Height** | `0.16 mm` (structural) / `0.12 mm` (shell, wheel) | `0.16 mm` / `0.12 mm` | `0.16 mm` / `0.12 mm` |
| **Wall Loops / Perimeters** | `4–5` (`1.6–2.0 mm` solid wall!) | `4–5` | `4–5` |
| **Top / Bottom Layers** | `5–6` (`≥0.80–1.00 mm`) | `5–6` | `5–6` |
| **Infill** | `20–25%` Gyroid (most walls are solid perimeters) | `20–25%` Gyroid | `20–25%` Gyroid; `100%` on `scroll_cradle` |
| **Part Cooling Fan** | `100%` after layer 2 | `30–50%` | `0–20%` (prevents warping/delamination) |
| **Shrinkage Compensation** | `100.0%` | `100.1–100.2%` | **`100.5–100.8%`** *(verify M2 hole/PCB fit!)* |
| **Elephant's Foot Comp.** | `0.15–0.20 mm` | `0.15–0.20 mm` | `0.15–0.20 mm` |
| **Ironing** | Optional on `lower_chassis` skate pocket floor | Off | Off |

> [!TIP]
> **Button & Wheel Weight Note:** At `shell_thickness = 1.90 mm` and `0.4 mm` line width, 5 wall loops fill the entire shell cross-section solidly with zero hollow infill gaps—providing crisp click acoustics and strong torsional rigidity. If building a lighter ABS/ASA version, `mouse_upper_shell` and `lower_chassis` can be regenerated parametrically with `shell_thickness = 1.80 mm` and `base_wall_thickness = 1.80 mm` directly in `mouse_master.sc`.

---

## 4. Key DFM Design Rules & Tolerance Notes

- **Wall Thickness Targets:** Upper shell/button paddles target **`1.90 mm`** nominal (`1.80–2.00 mm` band); lower base target **`2.00 mm`**. These are not measured whole-part minimums. At the four corrected PCB pilot axes, local floor samples are **`1.365 mm` rear / `1.665 mm` front**; global minimum thickness and screw-retention strength remain unverified.
- **Mating Clearances:**
  - `lower_chassis` alignment lip to `upper_shell` skirt: **`0.30 mm`** per side.
  - Main L/R button split seam (`Y = 18.5 mm` & center bezel): **`0.80 mm`** nominal.
  - Side thumb button cutouts: **`0.40 mm`** per side around `btn_side_back` and `btn_side_fwd`.
  - Scroll wheel slot: `±4.5 mm` slot vs `±3.8 mm` wheel rim (`0.70 mm` side clearance, `1.30 mm` FDM-strong center bezel rails inside `±5.8 mm`).
- **Screw Boss Strength & Heat-Set Inserts:**
  - All 4 upper-shell bosses (`SB_RL`, `SB_RR`, `SB_FL`, `SB_FR`) use **`Ø7.00 mm OD` / `Ø3.20 mm ID`** (`1.90 mm` radial wall — prevents bulging/cracking during brass insert installation).
- Blind hole depth is **`4.80 mm`** for `4.00 mm` M2 inserts (`0.80 mm` melt relief), pending physical insert qualification.
- `lower_chassis` PCB supports (`PCB_M1..M4`) are **`Ø5.50 mm`**, top **`Z=4.965 mm`**, with four **`Ø1.75 × 2.80 mm`** blind pilots and **`1.875 mm`** nominal radial wall. The `0.035 mm` reduction accommodates imported bottom copper without moving the PCB substrate datum `Z=5.00 mm`. Qualify screw length, tapping torque and retention on a test print; no drill-out or strength approval is implied.
- **Overhangs (`inspect.overhang.report`):** `lower_chassis` reports 6 flat downward-facing pocket roof regions at `Z = 0.80 mm` (the `0.30 mm` PTFE skate recesses — these are supported by the build plate gap or print cleanly via standard `0.15–0.20 mm` bridging/support threshold settings; print-face orientation flat down minimizes distortion). `upper_shell` contains 26 faces exceeding `45°` (primarily the interior dome ceiling & USB-C cutout top bridge at `Z = 11.58 mm`), requiring tree/organic supports from the build plate only.

---

## 5. Post-Processing & Finishing

1. **Support Removal:** Twist/snap tree supports gently away from the `upper_shell` interior ceiling and USB-C port arch. Avoid nicking the `1.50 mm` seam alignment lip.
2. **Cosmetic Wet-Sanding (Optional for PLA/ABS):** For a silky palm finish, wet-sand `upper_shell`, `btn_left`, and `btn_right` progressively (`400 → 800 → 1200 grit`), avoiding button split edges to keep the `0.80 mm` gap uniform.
   - *ABS/ASA alternative:* Brief, careful acetone vapor smoothing (mask internal boss holes, button anchor pilots, and seam lip with Kapton tape so tolerances do not shrink).
3. **Hex Axle Test-Fit:** Test `scroll_wheel` on the encoder shaft *before* final assembly. If too loose (common with ABS shrinkage), apply one tiny strip of PTFE tape or adjust the axle scale slightly; if too tight, lightly kiss the 6 hex flats with a flat needle file.
4. **Seam & Optical Aperture Check:** Confirm no stray filament wisps obstruct the `10.0 × 12.0 mm` optical lens window or the `0.10 mm` switch plunger gaps before installing skates.
