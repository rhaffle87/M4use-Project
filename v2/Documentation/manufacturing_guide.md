# Manufacturing Guide (FDM 3D Printing & JLCPCB 4L/2L PCB) — OpenSource-Mouse V2

**Project:** OpenSource-Mouse V2 (**Split-Arc Nocturne** — Bilateral Tri-Mode Wireless)  
**Design Baseline:** Stage V2-1 Frozen Specs ([design_parameters.md](file:///e:/Projects/3d-mouse/OpenSource-Mouse/v2/Documentation/design_parameters.md), [electrical_architecture.md](file:///e:/Projects/3d-mouse/OpenSource-Mouse/v2/Documentation/electrical_architecture.md))  
**Date:** 2026-12-27  
**Status:** Prototype Manufacturing Guide *(digital Stage V2-2 exports pending final audit; **no physical print, PCB spin, impedance measurement, or RF certification performed**)*

---

## 1. FDM 3D Printing Guide (`0.4 mm` Nozzle Standard)

### 1.1 Expected Manufacturing Files (`v2/Manufacturing/`)
- `mouse_lower_chassis.stl` — Lower base plate (`2.00 mm` floor, `0.30 mm` skate pockets, `Z = 4.965 mm` PCB seats, `SW_MODE` slot)
- `mouse_upper_shell.stl` — Bilateral monocoque shell (`1.90 mm` nominal wall, diffuser channels, dark breaks, `Y = 24.0` split)
- `mouse_buttons.stl` — Bundled primary paddles (`btn_left/right`), 4× bilateral side caps, and `dpi_cap` (split to objects in slicer!)
- `mouse_scroll_wheel.stl` — `Ø20.0 × 7.4 mm` wheel + elevated cradle/carrier (split to objects in slicer!)
- `mouse_v2_parts.3mf` — Combined named multi-object build plate *(verify `Z_min >= 0.000 mm` bed-ready coordinates before slicing!)*

### 1.2 Recommended Orientations & Supports
| Part | Bed Orientation | Supports | Notes |
|---|---|---|---|
| `lower_chassis` | Flat on exterior underside (`Z = 0.50` down) | **No** (`0.30 mm` skate pocket roofs bridge easily) | `0.16 mm` layers; verify first-layer Z-offset so countersinks & pockets hold depth |
| `upper_shell` | **Flat on `Z = 6.00 mm` split seam rim** | **Yes — Tree/Organic (Build Plate Only)** for internal dome ceiling & USB-C arch (`>45°`) | `0.12–0.16 mm` layers for smooth crown finish; `0.20 mm` support Z-distance; avoid metallic/carbon-filled filaments near `+X` RF antenna! |
| `btn_left` / `btn_right` | Individual objects; outer surface angled `25–35°` upward (or flat rear tab) | Tree supports (build plate only) if angled | Aligns layer lines with click bending axis for longer flex life |
| 4× Side caps & `dpi_cap` | Flat on inner stem base (or vertical side edge) | Minimal tree support under curved outer lip | `30–40 mm/s` outer wall to preserve `0.40 mm` static clearance & tactile chamfer |
| `scroll_wheel` | Flat on hub side face | **No** | `0.12 mm` layers for tread ridges; tune horizontal expansion for snug `1.74 mm` hex fit |
| Elevated `scroll_cradle` | Flat on broadest planar face | Minimal / none | **100% infill / 4–5 walls** for stiff middle-click actuation |
| Diffusers (2× flank, 1× rear halo) | Flat along longitudinal strip | **No** | **Translucent smoke / clear PETG or neutral resin**, `100%` infill, slow print (`35 mm/s`) for even light diffusion; avoid dark carbon/opaque pigments |

### 1.3 Filament & Slicer Parameters
| Parameter | PLA / PLA+ (Fit Prototype) | PETG (Daily Toughness & Diffusers) | ABS / ASA (Lightweight / Heat-Resistant) |
|---|---|---|---|
| **RF Safety Warning** | **OK** (non-conductive) | **OK** (non-conductive) | **OK** *(avoid CF-filled, metal-filled, or conductive coatings near `MDBT50Q` antenna!)* |
| **Nozzle / Bed Temp** | `205–215 °C` / `55–60 °C` | `235–245 °C` / `75–85 °C` | `245–260 °C` / `100–110 °C` (enclosed) |
| **Layer Height** | `0.16 mm` structural / `0.12 mm` cosmetic | `0.16 mm` / `0.12 mm` | `0.16 mm` / `0.12 mm` |
| **Perimeters / Walls** | `4–5` (`1.6–2.0 mm` solid walls) | `4–5` | `4–5` |
| **Top / Bottom / Infill** | `5–6` / `20–25%` Gyroid | `5–6` / `20–25%` Gyroid | `5–6` / `20–25%` Gyroid (`100%` on cradle & diffusers) |
| **Part Cooling** | `100%` after layer 2 | `30–50%` | `0–20%` |
| **Shrinkage Compensation** | `100.0%` | `100.1–100.2%` | **`100.5–100.8%`** *(verify M2 pilots & PCB fit!)* |
| **Elephant's Foot Comp.** | `0.15–0.20 mm` | `0.15–0.20 mm` | `0.15–0.20 mm` |

### 1.4 Critical V2 Mechanical DFM Rules
- **Minimum walls:** `1.90 mm` upper shell, `2.00 mm` base floor, **`≥ 1.60 mm`** residual structural wall outside diffuser slots, `SW_MODE` slot, and side channels.
- **Moving clearances:** `0.80 mm` primary paddle split, **`≥ 0.40 mm`** static side-cap gap, **`≥ 0.20 mm`** swept clearance through `0.50 mm` target travel, `0.30 mm` seam slip-fit lip.
- **Bosses:** Upper M2 insert bosses `Ø7.00 OD / Ø3.20 × 4.80 mm` blind hole (`1.90 mm` radial wall, `0.80 mm` melt relief); lower PCB standoffs `Ø5.50 OD / Ø1.75 × 2.80 mm` blind pilot seated at `Z = 4.965 mm`.
- **Overhang note:** `upper_shell` interior ceiling & USB-C bridge exceed `45°` (requires build-plate-only tree supports). Note the V2 Split-Arc brief lists a stricter `25°` aspirational print-angle gate for physical qualification coupons; validate physically before claiming production readiness.

---

## 2. PCB Fabrication Guide (JLCPCB)

Three separate KiCad 10 boards are fabricated for each V2 mouse (plus a future separate `nRF52840` PRX receiver board, not yet designed):

| Board | Layers & Stack-Up | Nominal Thickness | Finish | Size (`mm`) | Export Pack (`v2/Electronics/Manufacturing/Gerber/`) |
|---|---|---:|---|---|---|
| **`mouse_v2_electronics`** (Main) | **4-layer `JLC04161H-7628`** | **`1.60 mm`** | **ENIG** (recommended for `QFN`/`VSON`/fine-pitch `0.4 mm` `LP5018`) | `45.0 × 76.0` (T-wing) | `mouse_v2_pcb_jlcpcb_gerbers.zip` |
| **`mouse_v2_side_left`** | 2-layer standard FR-4 | `1.60 mm` | HASL Lead-Free or ENIG | `38.0 × 12.0` | `mouse_v2_side_left_jlcpcb_gerbers.zip` |
| **`mouse_v2_side_right`** | 2-layer standard FR-4 | `1.60 mm` | HASL Lead-Free or ENIG | `38.0 × 12.0` | `mouse_v2_side_right_jlcpcb_gerbers.zip` |

### 2.1 Mandatory Main 4-Layer Order Settings (`JLC04161H-7628`)
1. **Layers:** `4` — `L1 (F.Cu, 1 oz)`: components, `USB_Diff`, `SPI0`, `I2C0`; `L2 (In1.Cu, 0.5 oz)`: **unbroken solid `GND` plane** (except optical cutout & RF keepout); `L3 (In2.Cu, 0.5 oz)`: `VDD3V3`/power pours & low-speed routing; `L4 (B.Cu, 1 oz)`: `GND` pour & minimal underside features (`≤ 1.5 mm` height / trimmed THT pins!).
2. **Prepreg / Impedance Control:** Select **`JLC04161H-7628`** (`0.2104 mm` prepreg, `ε_r ≈ 4.4`). **Re-verify `USB_Diff` (`90 Ω ±10%` differential) in JLCPCB's Impedance Calculator before ordering!** Baseline routed values: **`W = 0.210 mm`, `S = 0.127 mm`**, `F.Cu` only, `0` vias, `≤ 0.25 mm` skew, `≥ 0.30 mm` coplanar GND pullback.
3. **RF Antenna Keep-Out Inspection (CRITICAL):** Open the Gerber viewer and verify **`X_sc = +17.50..+22.50, Y_sc = +8.50..+24.00`** is **100% void of copper, ground planes, vias, silkscreen, and solder-mask-covered traces on ALL 4 layers** right up to the `+X` board edge.
4. **Surface Finish & Stencil:** Choose **ENIG** (flat pads essential for `LP5018RSMR` `VQFN-32 P0.4 mm`, `BQ24074` `VQFN-16`, `TPS63031` `VSON-10`, and `MDBT50Q-1MV2` castellations/bottom pads) and order a **frameless stainless stencil** (`0.12 mm` thickness) if hand-assembling SMD with reflow hotplate/oven.
5. **Pre-Order Verification:** Inspect Excellon PTH/NPTH drills (`4× Ø2.30 mm` NPTH mounting holes, `12.0 × 12.0 mm` optical cutout, `USB-C` shield slots), CPL centroids (`v2/Electronics/Manufacturing/Assembly/`), and verify `J_SWD`/unpopulated mounting holes are excluded from PCBA placement.

### 2.2 External Supplier & Regulatory Checks Before Production
- Confirm `PMW3360DM-T2QU` + `LM19-LSI` physical footprint/pin-1 alignment and `R_LED` (`15 Ω` baseline `[ASSUMED]`) against a physical sample and PixArt documentation.
- Qualify the `1S` protected LiPo pouch + real `103AT` NTC, `BQ24074` thermal/charge curve, and USB suspend/batteryless behavior.
- Note that Raytac's `MDBT50Q-1MV2` module certifications do **not** replace final-product FCC/CE/IC/Bluetooth SIG compliance testing for a commercial wireless mouse.
