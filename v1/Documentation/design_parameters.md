# Master Design Parameters & Coordinate System — OpenSource-Mouse

**Project:** OpenSource-Mouse (Fully Parametric Right-Handed Ergonomic Mouse)  
**Author:** `@helium-research`  
**Date:** 2026-12-20  
**Status:** Draft for `@helium-reviewer` Stage 1 Review — **SINGLE SOURCE OF TRUTH for `@cad-engineer`**

> [!IMPORTANT]
> Every CAD feature in SolidCraft (`mouse_master.sc`) MUST derive from the coordinate system, parametric formulas, and XYZ placement tables in this document. All dimensions are in **millimeters (mm)** unless explicitly stated otherwise.

---

## 1. Master Coordinate System (Right-Handed Cartesian, mm)

| Axis / Datum | Definition | Positive Direction | Numeric Anchor |
|---|---|---|---|
| **Origin `(0, 0, 0)`** | Projection of the optical sensor axis onto the desk/mousepad tracking plane | — | `(0.00, 0.00, 0.00)` |
| **X Axis (Lateral)** | Width across mouse | **+X = Right** (ring/pinky side); **-X = Left** (thumb / side-button side) | Centerline `X = 0.00` |
| **Y Axis (Longitudinal)** | Length along mouse | **+Y = Front** (buttons & USB-C port); **-Y = Rear** (palm tail) | `Y = -61.00` to `+61.00` |
| **Z Axis (Vertical)** | Height above desk | **+Z = Up** (toward palm hump) | Desk plane **`Z = 0.00`** |
| **Lower Chassis Bottom** | Exterior flat bottom of base plate | Above desk by `skate_protrusion` | **`Z = +0.50`** |
| **Lower Chassis Interior Floor** | Top face of base plate floor | `base_bottom_z + base_wall_thickness` | **`Z = +2.50`** |
| **Optical Lens Bottom Plane** | LM19-LSI bottom reference plane | Fixed PixArt spec above desk | **`Z = +2.40`** |
| **Main PCB Bottom / Top** | FR-4 bottom & component mounting plane | `pcb_bottom_z = 5.00`; `pcb_top_z = 6.60` | **`Z = +5.00` / `+6.60`** |
| **Scroll Wheel Axle Plane** | Centerline of encoder shaft | `pcb_top_z + encoder_height` | **`Z = +17.60`** |
| **Max Outer Palm Peak** | Highest point on upper shell crown | At `(X = -4.50, Y = -8.00)` | **`Z = +41.00`** |

```text
          +Z (Up)
            ^      [Palm Hump Peak: (-4.5, -8.0, 41.0)]
            |         ___________________
            |      .-'                   '-.
            |    .'     [Scroll Wheel]      '.
            |   /     (0, +30, +17.6)   O     \
            |  |   [Battery Keep-Out]  [L/R]   |__ [USB-C Front Exit]
            |  |       [Main PCB Z=5.0..6.6]       | (0, +57.5, +8.18)
  ----------+--+===================================+----> +Y (Front)
   -Y (Rear)|  [Skates Z=0.0]   [Lens Z=2.4]       |
            |  Base bottom Z=0.5                   |
   Desk Z=0 ===========================================
```

---

## 2. Editable SolidCraft User Parameters (Names, Formulas & Defaults)

`@cad-engineer` should create these exact SolidCraft user parameters (using `parameters.add` / equations where supported; document any tool-specific naming constraint).

### 2.1 Overall Envelope & Shell Parameters
| Parameter Name | Formula / Rule | Default (mm) | Purpose |
|---|---|---|---|
| `mouse_length` | Independent | `122.00` | Overall outer length (`-mouse_length/2` to `+mouse_length/2`) |
| `mouse_width` | Independent | `66.00` | Max outer width at palm swell (`Y = -8.0`) |
| `mouse_height` | Independent | `41.00` | Max outer height from desk `Z = 0` to palm crown peak |
| `shell_thickness` | Independent (range `1.8–2.0`) | `1.90` | Upper shell & button paddle nominal wall thickness |
| `base_wall_thickness` | Independent (range `1.8–2.2`) | `2.00` | Lower chassis floor thickness (leaves `1.70 mm` under skate recess) |
| `clearance_fit` | Independent | `0.30` | General FDM sliding / mating clearance (lip, cradle, shell seam) |
| `button_gap` | Independent | `0.80` | Split gap between L/R buttons and upper shell / center bezel |
| `side_btn_clearance` | Independent | `0.40` | Per-side radial gap around Forward/Back thumb caps in shell cutout |
| `seam_step_height` | Independent | `1.50` | Vertical overlap alignment lip around chassis-to-shell mating seam |

### 2.2 Hardware Datum & Stack-Up Parameters
| Parameter Name | Formula / Rule | Default (mm) | Purpose |
|---|---|---|---|
| `skate_thickness` | Independent | `0.80` | PTFE skate sheet thickness (change to `0.60` if using thin skates) |
| `skate_recess` | Independent | `0.30` | Skate pocket depth into lower chassis bottom |
| `skate_protrusion` | `skate_thickness - skate_recess` | `0.50` | Net ground clearance of lower chassis above desk |
| `base_bottom_z` | `skate_protrusion` | `0.50` | Z of flat lower chassis underside |
| `base_floor_top_z` | `base_bottom_z + base_wall_thickness` | `2.50` | Z of lower chassis interior floor |
| `lens_z_height` | PixArt `LM19-LSI` spec | `2.40` | Distance from desk `Z = 0` to bottom of optical lens |
| `pcb_thickness` | Independent (nominal mechanical envelope) | `1.60` | Nominal main/side PCB envelope, not the imported substrate thickness; see §3.1 |
| `pcb_bottom_z` | Independent (`>= base_floor_top_z + 2.1`) | `5.00` | Main PCB substrate underside datum, not the bottom of B.Cu |
| `pcb_top_z` | `pcb_bottom_z + pcb_thickness` | `6.60` | Nominal mechanical PCB top; imported substrate top is `6.5208` |
| `pcb_bottom_copper_thickness` | Independent | `0.035` | Imported B.Cu below the substrate datum; excludes solder mask and fabrication tolerance |
| `pcb_standoff_top_z` | `pcb_bottom_z - pcb_bottom_copper_thickness` | `4.965` | Corrected support plane; PCB and lens datums stay fixed |
| `sensor_x` | Independent | `0.00` | Optical sensor center X |
| `sensor_y` | Independent | `0.00` | Optical sensor center Y |
| `encoder_height` | Kailh/TTC spec (`9.0` or `11.0`) | `11.00` | Encoder height from `pcb_top_z` to shaft centerline |
| `wheel_x` | Independent | `0.00` | Scroll wheel center X |
| `wheel_y` | Independent | `30.00` | Scroll wheel axle center Y |
| `wheel_z` | `pcb_top_z + encoder_height` | `17.60` | Scroll wheel axle center Z |
| `wheel_od` | Independent | `24.00` | Scroll wheel outer diameter |
| `wheel_width` | Independent | `7.60` | Scroll wheel rim width |
| `main_sw_x` | Independent | `17.50` | Magnitude of L/R switch center X (`±17.50`) |
| `main_sw_y` | Independent | `35.00` | L/R switch body center Y (`plunger_y = main_sw_y + 3.50 = 38.50`) |
| `main_sw_fp` | Omron `D2FC-F-7N` spec | `7.35` | Switch free plunger height above `pcb_top_z` |
| `main_sw_op` | Omron `D2FC-F-7N` spec | `6.90` | Switch operating plunger height above `pcb_top_z` |
| `button_preload_gap` | Independent | `0.10` | Air gap between button actuator bottom and switch FP |
| `usb_c_face_y` | `mouse_length/2 - 3.50` | `57.50` | Recessed USB-C receptacle mating front face Y |
| `usb_c_center_z` | `pcb_top_z + 3.16/2` | `8.18` | Centerline Z of USB-C receptacle |

### 2.3 Fastener & Boss Parameters
| Parameter Name | Formula / Rule | Default (mm) | Purpose |
|---|---|---|---|
| `insert_hole_dia` | M2 heat-set insert spec | `3.20` | Blind pilot hole for M2×4 mm brass insert |
| `insert_hole_depth` | `4.0 + 0.8` | `4.80` | Insert depth + melt relief |
| `boss_od` | `insert_hole_dia + 2 * 1.90` | `7.00` | Upper shell screw boss outer diameter |
| `screw_clearance_dia` | M2 clearance | `2.30` | Through-hole in lower chassis & PCB |
| `screw_csk_dia` | ISO 10642 M2 flat-head | `4.20` | Counterbore/countersink OD in lower chassis bottom |
| `pcb_standoff_od` | Independent | `5.50` | PCB mounting standoff OD on lower chassis floor |
| `pcb_pilot_dia` | Self-tapping M2 in PLA/PETG | `1.75` | Pilot hole in PCB standoffs |
| `boss_rear_x` | Independent | `18.50` | Rear chassis boss `±X` coordinate |
| `boss_rear_y` | Independent | `-40.00` | Rear chassis boss `Y` coordinate |
| `boss_front_x` | Independent | `20.00` | Front chassis boss `±X` coordinate |
| `boss_front_y` | Independent | `48.00` | Front chassis boss `Y` coordinate |

---

## 3. Master Z Stack-Up Verification Table (Bottom-Up Sanity Check)

| Layer / Feature | Z Bottom (mm) | Z Top (mm) | Clearance / Delta Check |
|---|---|---|---|
| Desk / mousepad plane | `0.00` | `0.00` | Reference datum |
| PTFE Skates (6 pcs, `0.80` thick) | `0.00` | `0.80` | Contacts desk flatly |
| Lower chassis flat exterior floor | `0.50` | `2.50` | `0.50` ground clearance; `1.70` wall above `0.80` skate pockets |
| `LM19-LSI` lens bottom reference | `2.40` | `5.00` (env.) | **EXACT `2.40 mm` PixArt Z-height spec** |
| Under-PCB cavity (DIP pins / SMD) | `2.50` | `5.00` | `2.50 mm` clear (`>= 1.5 mm` trimmed DIP pins) |
| Main PCB (nominal mechanical envelope) | `5.00` | `6.60` | Nominal only; corrected supports contact imported B.Cu at `4.965`, `2.465 mm` above the floor |
| Scroll wheel bottom clearance | `5.60` | — | **`3.10 mm`** above interior floor (`2.50`), clears PCB via slot |
| `RP2040` / `nRF52840` MCU | `6.60` | `7.50` | `0.90 mm` tall package |
| `USB-C` receptacle (`TYPE-C-31-M-12`) | `6.60` | `9.76` | Center `8.18`; front cutout **`Z = 4.78..11.58`** (`6.80 H`) |
| `PMW3360` sensor body | `6.60` | `11.60` | Seated over PCB aperture |
| Battery keep-out (`602035` max) | `9.00` | `15.50` | **`1.50 mm`** clear above MCU (`7.50`); **`>= 4.24 mm`** below S1→S2 linear dome |
| Main click switch body / FP / OP | `6.60` | `13.10` / `13.95` / `13.50` | Button stem bottom at **`14.05`** (`0.10` air gap above FP) |
| Middle-click switch body / FP / OP | `6.60` | `13.90` / `13.90` / `13.70` | Cradle arm underside at **`13.95`** (`0.05` gap above FP) |
| Scroll wheel axle & rim | `17.60` (axis) | `29.60` (top) | **`4.10 mm`** protrusion above center bezel (`Z = 25.50`) |
| Side button switches (`D2LS-21`) | `19.10–24.40` | — | Vertically centered at `Z = 21.50` (Back) / `22.00` (Fwd) |
| L / R Button outer pad at `Y = +38.5` | `22.10` / `19.60` (in) | `24.00` / `21.50` (out) | L stem `8.05 mm`; R stem `5.55 mm` down to `Z = 14.05` |
| Palm hump peak (`-4.5, -8.0`) | `39.10` (in) | `41.00` (out) | `1.90 mm` uniform shell thickness |

### 3.1 Imported ECAD Geometry Versus Nominal Design Intent (2026-12-22)

The tables above and hardware placeholders below describe the **nominal mechanical model**, not measured component STEP geometry. Keep the main STEP translation at **`+5.00 mm`** and the optical target at **`2.40 mm`**.

- Imported substrate bbox: **`Z=5.0000..6.5208 mm`** (`1.5208 mm` thick).
- Imported B.Cu: **`Z=4.9650..5.0000 mm`**; F.Cu: **`Z=6.5208..6.5558 mm`**. External copper envelope: `1.5908 mm`.
- Imported lens bottom: **`2.4058 mm`**, `+0.0058 mm` from the `2.4000 mm` target. This is a STEP measurement, not an optical bench result.
- The KiCad board header says **`1.5688 mm`**, while the explicitly listed copper, dielectric and solder-mask layers sum to **`1.6108 mm`**. Neither is the imported substrate thickness. These inconsistent descriptions require manufacturer stack-up review; the PCB and STEP sources were not changed to hide the difference.
- The four support tops must be **`Z=4.965 mm`**, not `5.000 mm`; their **`Ø1.75 × 2.80 mm`** blind pilots move down with that plane to preserve depth. Solder mask/contact insulation, printer tolerance and actual assembled optical height remain unverified.
- Exact axial ray measurements beneath the corrected pilots give **`1.365 mm` rear** (above skate recesses) and **`1.665 mm` front** remaining floors. These local samples are not a whole-part wall-thickness or screw-strength guarantee; see `CAD/validation_data/standoff_master_batch_2026-12-22/independent_geometry_audit.json`.
- Measurement evidence: `CAD/validation_data/standoff_integrated_2026-12-22/before.json`. Check current correction evidence and `Documentation/design_validation.md` for release status; this parameter specification alone is not a passing validation report.

---

## 4. Upper Shell Outer Loft Stations (Ergonomic Right-Handed Contours)

Cross-sections are perpendicular to the `Y` axis (XZ planes), lofted smoothly from rear tail (`-61.0`) to front nose (`+61.0`). Left (`-X`) side includes a gentle concave thumb cradle between `Y = -18` and `+24 mm` around `Z = 10..24 mm`.

| Station | `Y` (mm) | `x_left` (mm) | `x_right` (mm) | Total Width (mm) | `z_peak` (mm) | `x_peak` (mm) | `z_shoulder_L` (mm) | `z_shoulder_R` (mm) | Feature / Check |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---|
| S0 | `-61.0` | `-10.0` | `+10.0` | `20.0` | `11.0` | `0.0` | `5.5` | `5.5` | Rear tail tip cap (rounded edge above base `Z = 0.5`) |
| S1 | `-55.0` | `-20.5` | `+20.5` | `41.0` | `24.5` | `-1.5` | `13.5` | `12.5` | Rear taper (raised for battery keep-out clearance) |
| S2 | `-40.0` | `-27.5` | `+27.5` | `55.0` | `34.0` | `-3.0` | `17.0` | `16.0` | **Clears `SB_RL/RR` (`±18.5, OD 7 → ±22.0`; inner `±25.6`)** |
| S3 | `-28.0` | `-30.5` | `+32.0` | `62.5` | `37.8` | `-3.8` | `18.5` | `16.8` | Battery keep-out center (`15.5` top vs `35.9` inner) |
| S4 | `-18.0` | `-31.5` | `+33.5` | `65.0` | `40.0` | `-4.2` | `19.5` | `17.5` | Start of concave thumb waist |
| S5 | `-8.0` | `-32.0` | `+34.0` | `66.0` | **`41.0`** | **`-4.5`** | `20.0` | `17.8` | **Max width (`66.0`) & Palm Hump Peak (`41.0`)** |
| S6 | `0.0` | `-30.0` | `+33.0` | `63.0` | `40.4` | `-4.0` | `20.0` | `17.5` | Sensor optical plane & thumb grip pinch waist |
| S7 | `+12.0` | `-29.5` | `+31.5` | `61.0` | `36.0` | `-3.5` | `18.5` | `16.0` | **Button split / hinge line** (L/R paddles start forward) |
| S8 | `+30.0` | `-30.5` | `+31.5` | `62.0` | `26.8` | `-4.0` | `17.0` | `14.5` | **Scroll wheel axle** (center bezel `Z = 25.5`, wheel top `29.6`) |
| S9 | `+38.5` | `-30.0` | `+30.5` | `60.5` | `24.4` | `-8.0` | `16.0` | `13.5` | **L/R switch plunger zone** (`L = 24.0`, `R = 21.5`) |
| S10 | `+48.0` | `-28.5` | `+28.5` | `57.0` | `20.5` | `-6.0` | `15.0` | `13.8` | **Clears `SB_FL/FR` (`Z_top=11.60`; button `z_in` `L=15.18 / R=13.55`)** |
| S11 | `+57.5` | `-21.0` | `+21.0` | `42.0` | `16.5` | `-2.0` | `12.0` | `11.0` | **USB-C mating face** (cutout `12.4 × 6.8` at `Z = 8.18`) |
| S12 | `+61.0` | `-13.5` | `+13.5` | `27.0` | `14.0` | `0.0` | `10.5` | `10.0` | Front nose tip cap (**`2.42 mm` center lip**, **`>=12.16 mm` linear @ `X=±6.2`** above USB-C `11.58`) |

> [!TIP]
> **Lower Chassis Seam Height:** Uniform planar split seam at **`Z = 6.00 mm`** with an inward `1.50 mm` tall step/alignment lip (`1.0 mm` thick, `0.30 mm` radial clearance!).
> - Check USB-C cutout at `Z = 8.18 mm` (**`Z = 4.78` to `11.58 mm`**): notches `1.22 mm` down into the lower chassis wall and `5.58 mm` up into the upper shell front wall — forming a snug, self-registering front port!
> - Check side buttons (`Z = 21.5–22.0 mm`): cleanly inside the upper shell wall, well above the `Z = 6.00 mm` seam!

---

## 5. Complete XYZ Component & Feature Placement Tables

### 5.1 Internal Hardware Bodies
| Body Name | Center `(X, Y, Z)` (mm) | Dimensions `X × Y × Z` (mm) | Key Alignment / Clearance |
|---|---|---|---|
| `pcb_main` | `(0.00, +13.50, 5.80)` | T-notched: `46.0 × 73.5` (`-30.5..+43.0`) + `29.0 × 14.5` (`+43.0..+57.5`) × `1.60` | Slot **`10×26.5`** @ `(0,+29.75)` (`Y=+16.5..+43.0`); aperture `12×12` @ `(0,0)`; 4× `Ø2.3` holes |
| `sensor_pmw3360` | `(0.00, 0.00, 9.10)` | `10.90 × 16.20 × 5.00` | Bottom seated at `pcb_top_z = 6.60`; top `11.60` |
| `lens_lm19_lsi` | `(0.00, 0.00, 3.70)` | `10.90 × 16.20 × 2.60` | **Bottom face EXACTLY `Z = 2.40`**; top meets PCB bottom `5.00` |
| `switch_left` | `(-17.50, +35.00, 9.85)` | `5.80 × 12.80 × 6.50` (body) | Plunger tip **`(-17.50, +38.50, 13.95)`** FP (`13.50` OP) |
| `switch_right` | `(+17.50, +35.00, 9.85)` | `5.80 × 12.80 × 6.50` (body) | Plunger tip **`(+17.50, +38.50, 13.95)`** FP (`13.50` OP) |
| `scroll_encoder` | `(-7.20, +30.00, 14.10)` | `4.00 × 12.00 × 15.00` | Shaft center `(-7.20, +30.00, 17.60)`; **`5.40 mm`** clear of `switch_left` |
| `switch_middle` | `(+8.50, +30.00, 10.25)` | `6.20 × 6.20 × 7.30` | Plunger FP top `Z = 13.90` (`OP = 13.70`); `3.00 mm` clear of `switch_right` |
| `mcu_rp2040` | `(0.00, -18.00, 7.05)` | `7.00 × 7.00 × 0.90` | Same footprint as future `nRF52840` |
| `usb_c_port` | `(0.00, +53.83, 8.18)` | `8.94 × 7.35 × 3.16` | Mating face `Y = +57.50`; `8.15 mm` clear of scroll wheel front |
| `pcb_side_carrier` | `(-20.40, +2.00, 22.00)` | `1.60 × 28.00 × 12.00` | Vertical sub-PCB facing `-X`; `7.60 mm` clear of battery |
| `switch_side_back` | `(-22.70, -4.50, 21.50)` | `3.00 × 8.60 × 4.80` | Plunger tip **`X = -24.70`** (FP) |
| `switch_side_fwd` | `(-22.70, +10.50, 22.00)` | `3.00 × 8.60 × 4.80` | Plunger tip **`X = -24.70`** (FP) |
| `battery_keepout` | `(0.00, -28.00, 12.25)` | `24.00 × 37.00 × 6.50` | Translucent envelope (`Y=-46.5..-9.5, Z=9.0..15.5`); `1.50` clear above MCU, `>=4.2` clear below S1→S2 linear dome, `1.40` behind sensor |

### 5.2 Fasteners, Bosses & Standoffs
| ID | Body Owner | Center `(X, Y)` (mm) | Z Span (mm) | Geometry Spec | Clearance Check |
|---|---|---|---|---|---|
| `SB_RL` | Upper Shell | `(-18.50, -40.00)` | `6.00` to shell | `Ø7.0 OD`, `Ø3.2 × 4.8` blind insert hole | `3.0 mm` clear of battery (`-12.0`); `6.0 mm` behind PCB |
| `SB_RR` | Upper Shell | `(+18.50, -40.00)` | `6.00` to shell | `Ø7.0 OD`, `Ø3.2 × 4.8` blind insert hole | `3.0 mm` clear of battery (`+12.0`); `6.0 mm` behind PCB |
| `SB_FL` | Upper Shell (fixed skirt) | `(-20.00, +48.00)` | `6.00` to **`11.60`** | `Ø7.0 OD`, `Ø3.2 × 4.8` blind insert hole (`0.80` cap) | `3.1 mm` front of `switch_left`; `2.0 mm` outside PCB nose; **`3.58 mm`** below `btn_left` `z_in` (`15.18`) |
| `SB_FR` | Upper Shell (fixed skirt) | `(+20.00, +48.00)` | `6.00` to **`11.60`** | `Ø7.0 OD`, `Ø3.2 × 4.8` blind insert hole (`0.80` cap) | `3.1 mm` front of `switch_right`; `2.0 mm` outside PCB nose; **`1.95 mm`** below `btn_right` `z_in` (`13.55`) |
| `ST_RL` | Lower Chassis | `(-18.50, -40.00)` | `2.50` to `6.00` | `Ø7.0 OD`, `Ø2.30 ID` M2 through-hole + `90° Ø4.2` csk (`Z=0.50..1.70`) | Continuous **`4.30 mm`** clamp column (`Z=1.70..6.00`) mating flush to `SB_RL` |
| `ST_RR` | Lower Chassis | `(+18.50, -40.00)` | `2.50` to `6.00` | `Ø7.0 OD`, `Ø2.30 ID` M2 through-hole + `90° Ø4.2` csk (`Z=0.50..1.70`) | Continuous **`4.30 mm`** clamp column mating flush to `SB_RR` |
| `ST_FL` | Lower Chassis | `(-20.00, +48.00)` | `2.50` to `6.00` | `Ø7.0 OD`, `Ø2.30 ID` M2 through-hole + `90° Ø4.2` csk (`Z=0.50..1.70`) | Continuous **`4.30 mm`** clamp column mating flush to `SB_FL` |
| `ST_FR` | Lower Chassis | `(+20.00, +48.00)` | `2.50` to `6.00` | `Ø7.0 OD`, `Ø2.30 ID` M2 through-hole + `90° Ø4.2` csk (`Z=0.50..1.70`) | Continuous **`4.30 mm`** clamp column mating flush to `SB_FR` |
| `PCB_M1` | Lower Chassis | `(-19.50, -26.50)` | `2.50` to `4.965` | `Ø5.5 OD`, `Ø1.75 × 2.80` blind pilot | Matches `pcb_main` hole `Ø2.3`; copper-aware support |
| `PCB_M2` | Lower Chassis | `(+19.50, -26.50)` | `2.50` to `4.965` | `Ø5.5 OD`, `Ø1.75 × 2.80` blind pilot | Matches `pcb_main` hole `Ø2.3`; copper-aware support |
| `PCB_M3` | Lower Chassis | `(-19.50, +23.50)` | `2.50` to `4.965` | `Ø5.5 OD`, `Ø1.75 × 2.80` blind pilot | `5.1 mm` behind `switch_left`; `10.3` left of encoder |
| `PCB_M4` | Lower Chassis | `(+19.50, +23.50)` | `2.50` to `4.965` | `Ø5.5 OD`, `Ø1.75 × 2.80` blind pilot | `5.1 mm` behind `switch_right`; `7.9` right of middle switch |

### 5.3 PTFE Skate Pads (All Clear of 4 Bottom Chassis Screws!)
| Skate ID | Center `(X, Y)` (mm) | Footprint Shape & Size (mm) | Recess Z Span | Desk Contact Z | Screw / Aperture Clearance |
|---|---|---|---|---|---|
| `skate_fl` | `(-19.00, +38.00)` | Rounded pill `10.0 × 11.0` (`R=4.0`) | `0.50` to `0.80` | `0.00` | `2.4 mm` clear of `ST_FL` csk |
| `skate_fr` | `(+19.00, +38.00)` | Rounded pill `10.0 × 11.0` (`R=4.0`) | `0.50` to `0.80` | `0.00` | `2.4 mm` clear of `ST_FR` csk |
| `skate_rl` | `(-19.00, -28.00)` | Rounded pill `10.0 × 12.0` (`R=4.0`) | `0.50` to `0.80` | `0.00` | `3.9 mm` clear of `ST_RL` csk |
| `skate_rr` | `(+19.00, -28.00)` | Rounded pill `10.0 × 12.0` (`R=4.0`) | `0.50` to `0.80` | `0.00` | `3.9 mm` clear of `ST_RR` csk |
| `skate_heel` | `(0.00, -49.50)` | Rounded pill `22.0 × 8.0` (`R=3.5`) | `0.50` to `0.80` | `0.00` | Prevents backward heel tipping |
| `skate_sensor` | `(0.00, 0.00)` | Rounded-rect ring **`OD 20.0×22.0 (R=5.0) / ID 12.4×14.4 (R=3.2)`** | `0.50` to `0.80` | `0.00` | **`1.20 mm`** flat bearing margin outside `10.0×12.0 (R=2.5)` aperture; `3.80 mm` skate band |

### 5.4 Click Buttons, Wheel & Side Button Caps
| Part | Extent / Center (mm) | Wall / Stem Details | Clearances |
|---|---|---|---|
| **Left Button** (`btn_left`) | `X: x_left(Y)` to `-6.0`; `Y: +12.5` to `+60.0` (above `Z = 12.0`) | Outer X **trimmed flush to loft silhouette** (not overhanging `±29.5` at S10–S12); curved top (`shell_thickness = 1.90`); hinged at `Y = +12.5`; plunger pad `5.0 × 5.0` at `(-17.50, +38.50)` ending `Z = 14.05` | `button_gap = 0.80`; `0.10` gap above switch FP; **`3.58 mm`** above `SB_FL` (`2.98` at bottom-out) |
| **Right Button** (`btn_right`) | `X: +6.0` to `x_right(Y)`; `Y: +12.5` to `+60.0` (above `Z = 12.0`) | Same architecture, outer X **trimmed flush to loft silhouette**; slightly lower ergonomic profile (`Z ≈ 21.5` at plunger pad); plunger pad ends `Z = 14.05` | `button_gap = 0.80`; `0.10` gap above switch FP; **`1.95 mm`** above `SB_FR` (`1.35` at bottom-out) |
| **Center Bezel Strip** (part of Upper Shell) | `X: -5.2` to `+5.2`; `Y: +12.5` to **`+61.0`** | Wheel cutout slot `X: -4.8` to `+4.8` (`9.6 W`), `Y: +16.5` to `+43.0` (`26.5 L`); continues smoothly to front nose tip above USB-C cutout (`Z = 11.58..14.00+`) | `1.0 mm` side gap & `1.0–1.5 mm` front/rear gap to wheel |
| **Scroll Wheel** (`scroll_wheel`) | Center `(0.00, +30.00, 17.60)` | `Ø24.00 OD × 7.60 W`; `1.74 mm` hex left shaft into encoder; `Ø2.40` right pivot stub | `3.10 mm` above chassis floor; `4.10 mm` crown protrusion |
| **Scroll Cradle** (`scroll_cradle`) | Right side `X = +4.2` to `+10.5`, `Y = +16.0` to `+34.0` | Pivots on rear pin near `(+5.6, +17.0, 13.0)`; supports wheel stub `(+5.6, +30.0, 17.6)`; pad presses `switch_middle` at `(+8.5, +30.0, 13.95)` | `0.05` gap above `CMI627301D07` FP |
| **Back Thumb Button** (`btn_side_back`) | Center `Y = -4.50, Z = 21.50`, **`X_outer = x_wall_L(-4.5, 21.5) - 1.80`** (~`-32.0` nom) | Derived from local loft wall `x_left` (`-31.13` @ shoulder, ~`-30.2` @ `Z=21.5`); `12.0 Y × 5.2 Z` cap (`2.0 mm` thick); stem inward to **`X = -24.80`** (~`5.2 mm` long) | `0.40 mm` per-side cutout gap; `0.10 mm` air gap to `SW_BACK` FP (`-24.70`) |
| **Fwd Thumb Button** (`btn_side_fwd`) | Center `Y = +10.50, Z = 22.00`, **`X_outer = x_wall_L(10.5, 22.0) - 1.80`** (~`-29.8` nom) | Derived from local loft wall `x_left` (`-29.56` @ shoulder, ~`-28.0` @ `Z=22.0`); `12.0 Y × 5.2 Z` cap (`2.0 mm` thick); stem inward to **`X = -24.80`** (~`3.0 mm` long) | `0.40 mm` per-side cutout gap; `0.10 mm` air gap to `SW_FWD` FP (`-24.70`) |

---

## 6. FDM 3D Printing Design Rules & Tolerances (PLA / PETG / ABS-ASA)

| Rule Category | Target Value | Engineering Rationale |
|---|---|---|
| Nozzle / Layer Height | `0.4 mm` nozzle; `0.16–0.20 mm` layers (`0.12 mm` for upper shell cosmetic finish) | Balances surface smoothness on ergonomic curves with print speed. |
| Nominal Shell Wall | **`1.90 mm`** (`1.80–2.00 mm` band) | 4–5 perimeters with 0.4 mm nozzle → fully solid walls, crisp acoustic damping, lightweight. |
| Base Floor Wall | **`2.00 mm`** (`1.70 mm` min at skate recess) | Resists flex under thumb/palm load and keeps optical Z-height rigid. |
| Minimum Rib Thickness | **`1.20 mm`** (3 perimeters) | Prevents hollow gaps between perimeters and prevents warping. |
| Mating Seam Clearance | **`0.30 mm`** per side | Reliable slip fit between lower chassis alignment lip and upper shell skirt across printers. |
| Moving Button Split Gap | **`0.80 mm`** nominal (`0.40 mm` for side button caps) | Eliminates rubbing even with minor elephant's foot or ABS/ASA shrinkage (~0.5–0.8%). |
| Overhang Limit (No Support) | **`≤ 45°`** from vertical | Keep internal ribs, chamfered countersinks, and screw boss gussets self-supporting. |
| Screw Boss Wall (M2 Insert) | **`1.90 mm`** radial (`Ø7.0 OD` / `Ø3.2 ID`) | Prevents cracking/bulging during heat-set insertion and torque loading. |
| Insert Blind Depth Margin | **`+0.80 mm`** beyond insert length | Gives molten plastic room to flow without clogging threads. |
| Elephant's Foot Chamfer | `0.40 × 45°` at bed-contact edges | Maintains exact ground clearance and button/skate edge dimensions. |
| Internal Reinforcement | `1.20 mm` wide gusset ribs tying all 4 screw bosses + sensor ring collar to base walls | Maximizes torsional stiffness without inflating mass. |

### 6.1 SolidCraft v0.68.0 Implementation Notes (per `#5` from `@cad-engineer`)
- **Shell Hollowing:** Use a **parametric inner-offset loft** with `operation: "cut"` instead of `solid.shell` (which rejects lofted/swept faces). Every loft station S0–S12 maintains positive inner span (`>= 16.2 mm` wide, `>= 2.1 mm` above seam `Z = 6.00`) to avoid self-intersecting offsets.
- **Cutouts on Curved Faces:** Execute wheel opening, button split gaps, side-button cutouts, and USB-C stadium cutout via **sketch-extrude cuts** rather than primitive booleans on curved faces.
- **Native Plastic & Verification Tools:** Prefer SolidCraft's `plastic.boss` / `plastic.lip`, `inspect.interference`, `inspect.clearance`, `inspect.thickness`, `inspect.overhang.report`, `inspect.parameter_sweep`, `explode.create`, and `body.print_face` where applicable.
- **Outer Envelope Clamping:** Stations S0–S12 define the upper ergonomic dome curving down to the uniform planar split seam at **`Z = 6.00 mm`** (lower chassis continues down to `Z = 0.50 mm` with a `0.40 × 45°` elephant's-foot chamfer / rounded lower skirt).
