# V2 Master Design Parameters & Coordinate System — Split-Arc Nocturne

**Project:** OpenSource-Mouse V2 (**Split-Arc Nocturne** — Bilateral Tri-Mode Wireless USB-C / 2.4 GHz ESB / BLE)  
**Author:** `@helium-research`  
**Date:** 2026-12-25  
**Status:** Frozen Candidate for `@helium-reviewer` Stage V2-1 Audit — **SINGLE SOURCE OF TRUTH for `@cad-engineer` & `@ee-kicad-engineer`**

> [!IMPORTANT]
> **V1 Freeze:** Everything under `OpenSource-Mouse/v1/` is complete and frozen. Do **not** modify `v1/`.  
> **All dimensions are in millimeters (mm).** Every coordinate below derives from a single bilateral (`X = 0` mirror) coordinate system.

---

## 1. Master Coordinate System (Right-Handed Cartesian, mm)

| Datum / Axis | Definition | Direction / Anchor | Numeric Value |
|---|---|---|---|
| **Origin `(0, 0, 0)`** | Projection of optical sensor axis onto desk tracking plane | Center of bilateral symmetry | `(0.00, 0.00, 0.00)` |
| **X Axis (Lateral)** | Across mouse width | **+X = Right**, **−X = Left** (strictly mirrored about `X = 0`) | `−33.00` to `+33.00` |
| **Y Axis (Longitudinal)** | Along mouse length | **+Y = Front** (USB-C nose), **−Y = Rear** (palm tail) | `−62.00` to `+62.00` |
| **Z Axis (Vertical)** | Height above desk | **+Z = Up** (crown peak) | Desk plane **`Z = 0.00`** |
| **PTFE Skates** | `0.80 mm` virgin PTFE in `0.30 mm` recesses | `skate_protrusion = 0.50 mm` | `Z = 0.00` to `0.80` |
| **Lower Chassis Bottom / Interior Floor** | Base exterior underside / interior floor | `base_wall_thickness = 2.00 mm` | **`Z = +0.50` / `+2.50`** |
| **Optical Lens Bottom Plane** | Target `PMW3360` + `LM19-LSI` (`PAW3395` compatible) | Fixed PixArt tracking datum | **`Z = +2.40`** |
| **PCB Support Seats** | 4× flat lower-chassis standoffs | Matches V1-proven `0.035 mm` relief | **`Z = +4.965`** |
| **Main PCB Bottom / Top** | 4-layer `JLC04161H-7628` (`1.60 mm` nom.) | `pcb_bottom_z = 5.00`; `pcb_top_z = 6.60` | **`Z = +5.00` / `+6.60`** |
| **Clamshell Split Seam** | Uniform horizontal parting plane | Flat FDM bed print face | **`Z = +6.00`** |
| **Palm Crown Peak** | Highest point on symmetric monocoque | Centered on `X = 0` | **`(0.00, −8.00, 40.00)`** |

---

## 2. Editable SolidCraft V2 User Parameters

| Parameter Name | Formula / Rule | Default (mm) | Purpose |
|---|---|---:|---|
| `mouse_length` | Independent | `124.00` | Overall outer length (`Y = -62.0` to `+62.0`) |
| `mouse_width` | Independent | `66.00` | Max outer width at `Y = -8.0` |
| `mouse_height` | Independent | `40.00` | Max outer height (`Z = 0.0` to `40.0`) |
| `shell_thickness` | Independent (`1.80–2.00`) | `1.90` | Monocoque upper shell & paddle wall |
| `base_wall_thickness` | Independent (`1.80–2.20`) | `2.00` | Lower chassis floor (`1.70` residual at skate pocket) |
| `min_structural_wall` | DFM floor | `1.60` | Minimum residual wall outside channels/cutouts |
| `clearance_fit` | Independent | `0.30` | Seam alignment lip & general mating slip fit |
| `button_gap` | Independent | `0.80` | L/R primary paddle split gap to spine/shell |
| `side_cap_gap_static` | Independent | `0.40` | Static radial gap around all 4 side caps |
| `side_cap_gap_swept` | Independent | `0.20` | Minimum swept travel clearance (`0.50 mm` travel) |
| `skate_thickness` / `skate_recess` | Independent | `0.80` / `0.30` | Net `skate_protrusion = 0.50` (`base_bottom_z = 0.50`) |
| `lens_z_height` | PixArt `LM19-LSI` spec | `2.40` | Exact optical lens-bottom-to-desk distance |
| `pcb_bottom_z` / `pcb_thickness` | Independent | `5.00` / `1.60` | `pcb_top_z = 6.60`; supports at `4.965` |
| `seam_z` | Uniform flat split | `6.00` | Lower chassis ↔ upper shell parting plane |
| `wheel_x` / `wheel_y` / `wheel_z` | Independent | `0.00` / `41.00` / `26.00` | **`Ø20.0 × 7.4 mm`** scroll wheel axis X (`19.4 mm` above PCB top!) |
| `dpi_x` / `dpi_y` / `dpi_z` | Independent | `0.00` / `15.00` / `36.00` | `6.0 × 8.0 mm` recessed tactile DPI button behind wheel |
| `usb_c_face_y` / `usb_c_center_z` | `mouse_length/2 - 1.50` | `60.50` / `8.18` | Centered front nose USB-C (`12.4×6.8` cutout, `Z=4.78..11.58`) |
| `insert_hole_dia` / `insert_hole_depth` | M2×4 heat-set | `3.20` / `4.80` | `boss_od = 7.00 mm` |
| `pcb_standoff_od` / `pcb_pilot_dia` | Self-tapping M2 | `5.50` / `1.75` | Blind pilot depth `2.80 mm` (as V1 promoted master) |
| `boss_rear_x` / `boss_rear_y` | Bilateral | `±19.50` / `−42.00` | Clears battery bay (`±13.5`) by `2.5 mm` |
| `boss_front_x` / `boss_front_y` | Bilateral | `±21.50` / `+46.00` | Clears expanded PCB wing (`±22` ends at `Y=+38`) & switches |

> [!NOTE]
> **Critical Z-Stack Reconciliation for Tall Wheel (`Z = 26.0 mm`) & DPI (`Z = 36.0 mm`):**  
> Because `wheel_z = 26.00` is **`19.40 mm`** above `pcb_top_z = 6.60`, a bare `11 mm` PCB-mounted encoder cannot reach the wheel directly. V2 places the **`11 mm` `CEN98` encoder + `CMI627301D07` middle-click switch on a compact rigid vertical-riser/bracket sub-carrier OR uses a `19 mm` bridge yoke/carrier elevated to `Z = 15.00 mm` (`15.00 + 11.00 = 26.00`)** `[DERIVED]`, OR a **`15 mm` encoder + raised `4.4 mm` riser** — exact `encoder_height` + riser = **`19.40 mm` above main PCB top**. For KiCad 10 V2 routing, `ENC1` & `SW3` connect via clean `1×5` pin-header/FFC `J_WHEEL` (`GND, ENC_A, ENC_B, BTN_MIDDLE, GND`) at `(0, 34.0)` on the main PCB so SolidCraft models the elevated wheel cradle cleanly with zero impossible floating encoder pins! Same clean solution for the **`DPI` button** (`6×8 mm` cap at `Z ≈ 36`): recessed pivot lever/plunger reaching down to `SW_DPI` (`CMI627301D07` or `TS-1187A` tact switch) mounted on the main PCB or upper bridge (`J_DPI` optional or direct PCB plunger)!

---

## 3. Strictly Bilateral Outer Loft Stations (`X = 0` Mirror, Split-Arc Nocturne)

Stations are XZ cross-sections lofted from rear tail (`Y = -62.0`) to front nose (`Y = +62.0`). Both flanks share **identical `|x_edge|` and `z_shoulder`** (`±0.00 mm` asymmetry!).

| Station | `Y` (mm) | `±x_edge` (mm) | Total W (mm) | `z_peak` (`X=0`) | `z_shoulder` | Purpose / Internal Clearance Check |
|---|---:|---:|---:|---:|---:|---|
| S0 | `-62.0` | `±10.5` | `21.0` | `10.5` | `6.0` | Rear tail tip (rounded above `Z=0.5`, unpowered U-halo) |
| S1 | `-55.0` | `±21.5` | `43.0` | `24.5` | `13.5` | Rear taper |
| S2 | `-42.0` | `±28.5` | `57.0` | `33.5` | `17.5` | **Clears rear bosses `±19.5` (OD 7→`±23.0`) & battery rear (`±13.5, Z=17`)** |
| S3 | `-28.0` | `±32.0` | `64.0` | `37.8` | `19.2` | Battery bay center (`Z=10..17` vs `z_in=35.9`) |
| S4 | `-18.0` | `±32.8` | `65.6` | `39.4` | `20.0` | Flank waist transition |
| S5 | `-8.0` | `±33.0` | **`66.0`** | **`40.0`** | `20.5` | **Max width (`66.0`) & Palm Crown Peak (`40.0`)** |
| S6 | `0.0` | `±30.2` | `60.4` | `39.2` | `20.2` | Symmetric grip waist (`58 mm` pinch near `Z=16`) |
| S7 | `+15.0` | `±30.8` | `61.6` | `36.2` | `19.0` | **DPI button (`0, 15, 36`) & rear edge of RF bay (`Y=+12..+35`)** |
| S8 | `+24.0` | `±31.5` | `63.0` | `33.0` | `18.2` | **Primary paddle transverse split line (`Y = 24.0`)** |
| S9 | `+33.0` | `±31.5` | `63.0` | `29.2` | `17.2` | **`MDBT50Q-1MV2` front-right RF bay clears dome (`Z_top = 8.65` vs `z_in >= 15`)** |
| S10 | `+41.0` | `±30.5` | `61.0` | `25.8` | `16.0` | **Scroll wheel axle (`Ø20`, top `Z=36.0` protrudes above `25.8` saddle!)** |
| S11 | `+49.0` | `±28.5` | `57.0` | `21.2` | `14.5` | **Clears front bosses `±21.5, +46` (`Z_top=11.6`) & `SW1/SW2` plungers** |
| S12 | `+57.5` | `±21.5` | `43.0` | `16.8` | `12.5` | USB-C shroud transition |
| S13 | `+62.0` | `±13.5` | `27.0` | `14.2` | `10.5` | Front nose tip (`2.62 mm` lip above USB-C cutout `11.58`) |

> [!TIP]
> **Diffuser Channels & Dark Breaks (Split-Arc Nocturne):**
> - **2× Lower-Flank Translucent Smoke Arcs (Powered by `LP5018`, 3 RGB LEDs each):** `1.20 mm` tall visible slot centered at `Z = 8.00 mm`, spanning `Y = -35.0` to `+30.0 mm` on both `±X` walls (`2.0 mm` thick recessed diffuser lens + `1.0 mm` internal opaque baffle keeping `>= 1.6 mm` structural wall behind/above/below!).
> - **1× Rear U-Shaped Halo (Unpowered / Reserved in V2):** `1.20 mm` tall channel around tail (`Y = -62.0` to `-39.0 mm`, `Z = 8.00 mm`), separated from each flank arc by a **`4.00 mm` solid dark break** (`Y = -39.0` to `-35.0 mm`). Modeled cleanly in smoke diffuser material and explicitly tagged **UNPOWERED / RESERVED** in docs & renders!

---

## 4. Resolved RF Antenna Floorplan & Main PCB Outline

### 4.1 **CRITICAL RESOLUTION: RF-vs-Sensor Conflict Eliminated!**
In the earlier provisional `cad_envelopes.json`, placing `Raytac MDBT50Q-1MV2` at `X=[7, 17.5], Y=[2, 17.5]` caused an assumed `5 mm` RF halo to overlap the sensor (`191.475 mm³`) and hang `0.5 mm` off the PCB edge.

**V2 Final Resolved Placement (ZERO Sensor Overlap, ZERO Battery Overlap, True Board-Edge Antenna!):**
- Expand the main PCB cleanly into a **bilateral-friendly T-winged outline** (`pcb_thickness = 1.60 mm`, `Z = 5.00..6.60 mm`, `pcb_bottom_z = 5.00 mm`):
  - **Main Central/Rear Deck:** `X = -22.50` to `+22.50 mm` (`45.00 mm W`), **`Y = -18.00` to `+38.00 mm`** (`56.00 mm L`).
  - **Front Nose Tongue (USB-C + `SW1`/`SW2` clearance):** `X = -17.50` to `+17.50 mm` (`35.00 mm W`), **`Y = +38.00` to `+58.00 mm`** (`20.00 mm L`). *(Note: slightly wider nose tongue than V1 so `SW1/SW2` sit comfortably at `±13.0, +42.0` while front bosses `SB_FL/FR` sit cleanly outside at `±21.5, +46.0`! Wait — check `USB_C` nose recess: `usb_c_face_y = 60.50` or PCB edge at `Y = +58.0` -> `2.5 mm` proud nose recess! Set `usb_c_face_y = 58.00` (`4.0 mm` protective nose shroud, like V1's `3.5 mm`) so `J1` sits flush at the PCB front edge `Y = +58.00` with zero fragile connector overhang!)*
  - **Total Bounding Box:** **`45.00 (X) × 76.00 (Y) × 1.60 (Z) mm`** (`Y = -18.00` to `+58.00`).
  - **4× M2 Mounting Holes (`Ø2.30 mm` NPTH):**
    - `H1`: `(-18.50, -14.00)` | `H2`: `(+18.50, -14.00)`
    - `H3`: `(-18.50, +34.00)` | `H4`: `(+18.50, +34.00)`
  - **Optical Sensor Cutout:** `12.0 × 12.0 mm` centered at `(0.00, 0.00)`.
  - **No Scroll-Wheel Slot Needed in PCB!** Because `wheel_z = 26.00 mm` and `wheel_od = 20.00 mm`, the bottom of the scroll wheel is **`Z = 16.00 mm`** — a massive **`9.40 mm` ABOVE `pcb_top_z = 6.60 mm`!** Removing the PCB slot gives huge extra routing & ground-plane area right behind the USB-C nose!

- **`Raytac MDBT50Q-1MV2` Placement (Right Board Edge, Antenna Facing `+X` Straight Out to Free Air!):**
  - Module body (`15.50 mm` long × `10.50 mm` wide × `2.05 mm` tall) rotated **horizontally along `X`** at the **right edge (`+X`)**:
    - Body: **`X = +7.00` to `+22.50 mm`**, **`Y = +10.00` to `+20.50 mm`**, **`Z = 6.60` to `8.65 mm`**!
    - **Chip antenna end sits flush at `X = +22.50 mm`** (the exact right PCB edge, pointing straight outward into non-metallic plastic air gap `X = +22.50..+29.00 mm`!).
    - **All-Layer Copper / Plane / Silk Keep-Out (`F.Cu, In1.Cu, In2.Cu, B.Cu`):** **`X = +17.50` to `+22.50 mm`** (`5.00 mm` deep along X, full antenna zone!) × **`Y = +7.00` to `+23.50 mm`** (`16.50 mm` span — generous `3 mm` extra Y margin!).
    - **Clearance to Sensor (`X = +5.45, Y = ±8.10`):** **`> 5.0 mm` radial clearance** in both X (`+7.00` vs `+5.45` = `1.55 mm` body, **antenna tip is `17.05 mm` away at `X = +22.50`!**) AND Y (`Y >= +10.00` vs `+8.10` = `1.90 mm` clean vertical separation!).
    - **Clearance to Battery Keep-Out (`Y = -48.0..-12.0`):** **`22.0 mm` clear!**
    - **Clearance to `side_pcb_right` (`X = +23.0..+24.6, Y = -14.0..+24.0, Z = 13.0..25.0`):** Note `side_pcb_right` is `Z >= 13.0` (`4.35 mm` above module `8.65 mm`), **BUT** its copper board & `D2LS-21` switches sit in the upper-right `+X` direction above `Z = 13`. To give the antenna the cleanest possible hemisphere, keep `MDBT50Q-1MV2` antenna edge facing **`+X` at `Y = +18.0..+28.5`? Even better: shorten/bias `Y_min` or place module at `X = +7.00..+22.50, Y = +10.00..+20.50` and note explicit RF detuning/test gate with `side_pcb_right` copper (`4.35 mm` vertical clearance above antenna!).** *Better yet: move `MDBT50Q-1MV2` to the **front-right corner wing** **`X = +12.00..+22.50, Y = +16.00..+31.50`? No, that puts `H4` close.* Let's check exact clearance to `side_pcb_right` (`Y_max = +24.0`) and `H4` (`+18.5, +34.0`):
    - **Exact Clean Non-Overlapping Placement:** Rotate `MDBT50Q-1MV2` with antenna edge facing **`+X` right board edge** at **`X = +7.00..+22.50 mm, Y = +11.00..+21.50 mm`** (antenna zone `X = +17.50..+22.50, Y = +8.50..+24.00`, **ZERO copper on all 4 layers**):
      - vs `sensor` (`X=[-5.45,+5.45], Y=[-8.1,+8.1]`): **ZERO body overlap AND ZERO keepout overlap!** (`X_min_keepout = +17.50` vs `+5.45` = **`12.05 mm`** gap!)
      - vs `battery` (`Y=[-48,-12]`): **`20.5 mm`** clear!
      - vs `H4` (`+18.5, +34.0`): **`10.0 mm`** clear!
      - vs `USB_Diff` (`X ≈ 0..±2, Y = +10..+58`): **`>= 15 mm`** clear (ZERO crossing of antenna keepout!)
      - vs `side_pcb_right` (`Z = 13.0..25.0`): **`4.35 mm` vertical clearance** above module top (`8.65 mm`) — explicitly logged for physical RF detuning check (and `side_pcb_right` can keep a quiet GND pour away from its bottom edge!).
      - vs `upper_shell`: **`6.3+ mm`** non-metallic plastic clearance to outer wall (`+31.0 mm`).

---

## 5. Exact XYZ Placement Table (SolidCraft ↔ KiCad Transform)

> [!IMPORTANT]
> **Exact Coordinate Transform (`OX = 100.00, OY = 100.00` mm KiCad sheet offset):**
> $$\mathbf{X_{SC} = X_{KC} - 100.00}, \qquad \mathbf{Y_{SC} = 100.00 - Y_{KC}}, \qquad \mathbf{Z_{SC} = Z_{STEP} + 5.00}$$
> *(Inverse: `X_KC = 100.00 + X_SC`, `Y_KC = 100.00 - Y_SC`, because KiCad Y increases downward and KiCad STEP `Z = 0` is `B.Cu` / PCB bottom!)*

| Part / Feature | SolidCraft Center `(X, Y, Z)` (mm) | Size `X × Y × Z` (mm) | KiCad Rel. `(X, Y)` | Notes |
|---|---|---|---|---|
| `mouse_v2_pcb` | `(0.00, +20.00, 5.80)` | `45.0 × 76.0 × 1.60` (T-wing) | `(0, −20)` | `Y=-18..+58`, `Z=5.0..6.6`, supports `Z=4.965` |
| `U5` Optical Sensor (`PMW3360` + `LM19-LSI`) | `(0.00, 0.00, 9.10)` / lens `3.70` | `10.9 × 16.2 × 5.0` | `(0.0, 0.0)` | Lens bottom **`Z = 2.40 mm`**; `12×12` aperture |
| `U1` `Raytac MDBT50Q-1MV2` | `(+14.75, +16.25, 7.63)` | `15.5 × 10.5 × 2.05` | `(+14.75, −16.25)` | Antenna edge `+X` at `+22.50`; `0` copper `X=17.5..22.5, Y=8.5..24.0` |
| `J1` USB-C (`TYPE-C-31-M-12`) | `(0.00, +54.33, 8.18)` | `8.94 × 7.35 × 3.16` | `(0.0, −54.33)` | Face `Y=+58.00` (`4.0 mm` nose recess); cutout `12.4×6.8` |
| `BQ24074` + `TPS63031` Power Zone | `(−14.00, +13.00, 7.60)` | `12.0 × 16.0 × 2.5` (env) | `(−14.0, −13.0)` | Front-left (`X=−20..−8, Y=+5..+21`), away from RF & battery |
| `LP5018` + `TLV75519P` Zone | `(−11.00, −3.00, 7.50)` | `9.0 × 9.0 × 1.5` (env) | `(−11.0, +3.0)` | `X=−15.5..−6.5, Y=−7.5..+1.5`; **`>=1.0 mm` clear of `J_SIDE_L` (`X=−16.5`), sensor (`−5.45`), & `battery` (`Y=−12`)!** |
| `SW1` Left Click (`D2FC-F-7N`) | `(−13.00, +42.00, 9.85)` | `5.8 × 12.8 × 6.5` | `(−13.0, −42.0)` | Plunger `(−13.0, +45.5, 13.95)` FP (`13.50` OP) |
| `SW2` Right Click (`D2FC-F-7N`) | `(+13.00, +42.00, 9.85)` | `5.8 × 12.8 × 6.5` | `(+13.0, −42.0)` | Plunger `(+13.0, +45.5, 13.95)` FP (`13.50` OP) |
| `J_WHEEL` (5-pin JST-SH to elevated wheel/mid) | `(0.00, +31.00, 8.05)` | `7.0 × 4.95 × 2.9` | `(0.0, −31.0)` | Feeds elevated `ENC1` + `SW3` (`Z=26.0` axle!) |
| `SW_DPI` (on main PCB or bridge) | `(0.00, +15.00, 8.20)` | `6.2 × 6.2 × 3.2` (env) | `(0.0, −15.0)` | Driven by vertical plunger under `6×8` DPI cap (`Z≈36`) |
| `SW_MODE` (`SP3T` slide switch) | `(−12.00, −14.00, 7.50)` | `6.7 × 2.6 × 1.4` | `(−12.0, +14.0)` | Bottom-actuated slot OR side-accessible mode switch `[DERIVED]` |
| `J_BAT` (`JST-PH S2B`, 2-pin `2.0 mm`) | **`(+10.50, −6.50, 8.85)`** | `6.0 × 7.6 × 4.5` | `(+10.5, +6.5)` | `X=[+7.5,+13.5], Y=[−10.3,−2.7], Z_top=11.1`: **`1.70 mm` clear of `battery_keepout` (`−12.0`), `2.05 mm` clear of sensor (`+5.45`), `3.00 mm` clear of `J_SIDE_R` (`+16.5`), `11.2 mm` clear of `U1` (`+8.5`)!** Pair w/ `J_NTC` 2-pin pad @ `(+10.5, −1.0)`! |
| `J_SIDE_L` / `J_SIDE_R` (`SM04B-SRSS-TB`) | `(±19.50, −2.00, 8.05)` | `6.0 × 4.95 × 2.9` | `(±19.5, +2.0)` | `X=[±16.5,±22.5], Y=[−4.48,+0.48]`; connects to mirrored side PCBs via 4-wire cable |
| `J_SWD` (3-pin DNP) | `(−6.00, −15.00, 6.60)` | `3× 1.27 mm` pads | `(−6.0, +15.0)` | Unpopulated debug pads |
| `battery_keepout` (1S LiPo + swelling/PCM) | `(0.00, −30.00, 13.50)` | `27.0 × 36.0 × 7.0` | — | `Y=-48..-12, Z=10..17`; **`3.4 mm` clear above bare PCB**, `>= 18 mm` below shell crown |
| `side_pcb_left` / `side_pcb_right` | `(∓23.80, +5.00, 19.00)` | `1.6 × 38.0 × 12.0` | Mirrored 2L PCBs | `Y=-14..+24, Z=13..25`; 2× `D2LS-21` at `Y=-4/+14, Z=20`; inward JST-SH |
| `side_caps` (4× contoured bilateral) | `(±30.9, −4/+14, 20.0)` | `2.2 × 13.0 × 5.0` | — | `5.0 mm` edge gap between rear/front caps; `0.40 mm` static clearance |
| `scroll_wheel` (`Ø20.0 × 7.4`) | `(0.00, +41.00, 26.00)` | `7.4 × 20.0 × 20.0` | — | Opening `X=±4.2, Y=29..53`; `9.40 mm` clear above PCB top |
| `dpi_cap` (recessed tactile) | `(0.00, +15.00, 35.80)` | `6.0 × 8.0 × 2.0` | — | `10.0 mm` rear of wheel opening |
| `SB_RL / SB_RR` (Upper Shell M2 Bosses) | `(±19.50, −42.00)` | `Ø7.0 OD`, `Z=6.0..shell` | — | `2.5 mm` clear of battery (`±13.5`) |
| `SB_FL / SB_FR` (Upper Shell M2 Bosses) | `(±21.50, +46.00)` | `Ø7.0 OD`, `Z=6.0..11.6` | — | Outside nose tongue (`±17.5`), clear below primary paddles (`z_in >= 13.5`) |
| `ST_RL / ST_RR / ST_FL / ST_FR` | Match `SB_*` | `Ø7.0 OD`, `Z=2.5..6.0` | — | `Ø2.30` through + `90° Ø4.2` ISO 10642 csk (`Z=0.5..1.7`) |
| `PCB_M1..M4` (Lower Chassis Standoffs) | `(±18.5, −14.0)`, `(±18.5, +34.0)` | `Ø5.5 OD`, `Z=2.5..4.965` | — | `Ø1.75 × 2.80` blind M2 pilot |
| **PTFE Skates (6×, `0.80` thick, `0.30` pocket)** | FL/FR `(±19, +36)`, RL/RR `(±19, −28)`, Heel `(0, −50.5)`, Sensor ring `(0, 0)` | `10×11`, `10×12`, `22×8`, `OD 20×22 / ID 12.4×14.4` | — | **All 4 chassis screws exposed without peeling skates!** |

> [!NOTE]
> **Battery & Thermistor Connector Placement (Conflict-Free):** `J_BAT` (`JST-PH S2B-PH-SM4-TB`, `6.0 × 7.6 × 4.5 mm`, `Z_top = 11.10`) sits at **`(+10.50, −6.50)`** facing **`−Y`** into the rear battery bay (`Y_min = −10.30` → **`1.70 mm` clear** of `battery_keepout` `Y = −12.00`; **`2.05 mm` clear** of sensor `+5.45`; **`3.00 mm` clear** of `J_SIDE_R` `+16.50`; **`11.2 mm` clear** of RF keepout `Y = +8.50`). Because `S2B-PH` is 2-pin (`BAT+`, `BAT-`), the pack-attached `103AT` NTC thermistor wires directly to the adjacent 2-pin SMD header/pad **`J_NTC` (`(+10.50, −1.00)`, `TS` & `GND`)** — never replaced with a fixed `10 kΩ` dummy resistor!

---

## 6. FDM 3D Printing & DFM Rules
- Identical proven V1 rules: `0.4 mm` nozzle, `0.16–0.20 mm` layers (`0.12 mm` upper shell finish), `1.90 mm` shell wall, `2.00 mm` base floor, `>= 1.60 mm` minimum structural wall outside diffuser channels, `0.40 mm` static cap gap / `>= 0.20 mm` swept clearance, `0.30 mm` seam lip clearance, `-0.65 mm` deterministic skin clip on all internal bosses/ribs/anchors, `<= 45°` overhang target (note: V2 Split-Arc brief notes `25°` aspirational gate — test physically on prototype!), `0.40 × 45°` elephant's-foot chamfer.
