# Assembly Instructions — OpenSource-Mouse V2 (Split-Arc Nocturne)

**Project:** OpenSource-Mouse V2 (**Split-Arc Nocturne** — Bilateral Tri-Mode Wireless USB-C / 2.4 GHz ESB / BLE)  
**Design Baseline:** Stage V2-1 Frozen Specs ([design_parameters.md](file:///e:/Projects/3d-mouse/OpenSource-Mouse/v2/Documentation/design_parameters.md), [component_specifications.md](file:///e:/Projects/3d-mouse/OpenSource-Mouse/v2/Documentation/component_specifications.md), [electrical_architecture.md](file:///e:/Projects/3d-mouse/OpenSource-Mouse/v2/Documentation/electrical_architecture.md))  
**Date:** 2026-12-27  
**Status:** Pre-Prototype Assembly Procedure *(physical print, fit-check, and bench bring-up not yet performed — confirm final exported CAD volumes, PCB silkscreen orientations, and component clearances from Stage V2-2 audit before assembly!)*

> [!CAUTION]
> **Battery & Charging Safety Gate — READ BEFORE CONNECTING ANY LiPo CELL:**  
> - `BQ24074RGTR` (`U2`) is a **charger and power-path controller, NOT a standalone battery protector**. Connect **ONLY a qualified protected `1S` (`3.7 V` nom. / `4.2 V` max) LiPo pouch cell** (`≥ 340 mAh`, e.g., `602035` `500 mAh` with integrated PCM overcharge/overdischarge/short-circuit protection) **AND a real pack-attached `103AT` (`10 kΩ`) NTC thermistor** wired to `J_NTC` (`TS` / `GND`).  
> - **NEVER** substitute a fixed `10 kΩ` dummy resistor on `J_NTC`, and **NEVER** connect an unprotected bare pouch cell.  
> - Hardware `~CE` (Pin 4) must remain disabled until cell qualification, polarity, thermistor continuity, and USB500 enumeration checks pass.

---

## 1. Bill of Materials (BOM)

### 1.1 3D-Printed Mechanical & Diffuser Parts (`124.0 × 66.0 × 40.0 mm` bilateral envelope)

| Subsystem / Part Role | Qty | Finish / Material Target | Export Source (`v2/Manufacturing/`) | Notes |
|---|---:|---|---|---|
| `lower_chassis` | 1 | Deep matte graphite | `mouse_v2_lower_chassis.stl` / `mouse_v2_parts.3mf` | Flat seam `Z = 6.00 mm`, `2.00 mm` floor, `0.30 mm` skate pockets, `SW_MODE` slot |
| `upper_shell` | 1 | Deep matte graphite + satin-black central spine | `mouse_v2_upper_shell.stl` / `mouse_v2_parts.3mf` | `1.90 mm` nominal wall, `Y = 24.0 mm` paddle split, flank & rear diffuser channels |
| `btn_left` / `btn_right` (primary paddles) | 2 | Satin-black low-gloss | `mouse_v2_buttons.stl` / `mouse_v2_parts.3mf` | Strictly mirrored about `X = 0` |
| `btn_side_left_rear` / `front` | 2 | Low-gloss dark graphite | `mouse_v2_buttons.stl` / `mouse_v2_parts.3mf` | `2.2 × 13.0 × 5.0 mm` caps, `Y = -4 / +14 mm, Z = 20 mm` |
| `btn_side_right_rear` / `front` | 2 | Low-gloss dark graphite | `mouse_v2_buttons.stl` / `mouse_v2_parts.3mf` | Mirrored right-flank caps; independent functional buttons |
| `dpi_cap` | 1 | Satin-black, shallow dish | `mouse_v2_buttons.stl` / `mouse_v2_parts.3mf` | `6.0 × 8.0 mm` centered at `(0.00, +15.00, ~35.8)` |
| `scroll_wheel` (`Ø20.0 × 7.4 mm`) | 1 | Matte black (+ optional tire) | `mouse_v2_scroll_wheel.stl` / `mouse_v2_parts.3mf` | Axis X centered at `(0.00, +41.00, 26.00)` |
| `scroll_cradle` / elevated carrier | 1 | Structural opaque (100% infill) | `mouse_v2_scroll_wheel.stl` / `mouse_v2_parts.3mf` | Elevates `11 mm` `CEN98` encoder + `CMI627301D07` to `Z = 26.0 mm` axle |
| Flank diffusers (`L` & `R`, **powered**) | 2 | Translucent smoke diffuser | `mouse_v2_parts.3mf` *(check individual export)* | `1.20 mm` visible arc (`Y = -35..+30, Z = 8.0`), `3×` RGB LEDs per side |
| Rear U-halo diffuser (**unpowered/reserved**) | 1 | Translucent smoke diffuser | `mouse_v2_parts.3mf` *(check individual export)* | `Y = -62..-39, Z = 8.0`; `4.00 mm` dark breaks at `Y = -39..-35` |

> **Note:** Exact solid volumes, triangle counts, and bed-ready bounding boxes are confirmed in the Stage V2-2 validation report (`v2/CAD/validation_data/`). Do **not** mix V1 (`v1/Manufacturing/`) parts with V2.

### 1.2 Fasteners, Skates & Harnesses

| Item | Specification | Qty | Location / Key Datum |
|---|---|---:|---|
| Brass Heat-Set Inserts | M2 × `4.0 mm` (`OD ~3.6 mm`, Ruthex / CNC Kitchen) | 4 | `upper_shell` bosses `SB_RL/RR` `(±19.50, -42.00)` & `SB_FL/FR` `(±21.50, +46.00)`, pilot `Ø3.20 × 4.80 mm` |
| Chassis Clamping Screws | M2 × `8.0 mm` ISO 10642 flat-head countersunk | 4 | Through `ST_*` (`Ø2.30` through, `90° Ø4.20` csk, `Z = 0.50..1.70`) |
| Main PCB Screws | M2 × `4.0 mm` pan-head self-tapping (plastic) | 4 | Through `H1–H4` (`±18.50, -14.00` / `+34.00`) into `PCB_M1..M4` (`Ø1.75 × 2.80`, seat `Z = 4.965 mm`) |
| Primary Button Anchor Screws | M2 × `4.0 mm` pan-head self-tapping (verify final CAD) | 2 | Securing `btn_left`/`btn_right` behind `Y = 24.0 mm` split |
| PTFE Mouse Skates | Virgin PTFE, `0.80 mm` thick (die-cut or `Ø6.5 mm` dots) | 6 pcs | FL/FR `(±19, +36)` `10×11`; RL/RR `(±19, -28)` `10×12`; Heel `(0, -50.5)` `22×8`; Sensor ring `OD 20×22 / ID 12.4×14.4` |
| 4-Pin JST-SH Harness | `1.0 mm` pitch, straight 1-to-1 (`1=GND, 2=REAR, 3=FRONT, 4=GND`) | 2 | Main `J_SIDE_L` ↔ `side_left`, Main `J_SIDE_R` ↔ `side_right` |
| 5-Pin JST-SH Harness | `1.0 mm` pitch (`GND, ENC_A, ENC_B, BTN_MIDDLE, GND`) | 1 | Main `J_WHEEL` `(0, +31.0)` ↔ elevated wheel carrier |

### 1.3 Electronics Sub-Assemblies (See `v2/Electronics/BOM/component_selection.md` & `bom.csv`)

| Subsystem | Part / Board | Qty | Key Datum / Rule |
|---|---|---:|---|
| Main 4-Layer PCB | `mouse_v2_electronics` (`JLC04161H-7628`, `45×76×1.60 mm`) | 1 | `Y = -18..+58`, `Z = 5.00..6.60`, NO copper in RF keepout `X=+17.5..+22.5, Y=+8.5..+24.0` |
| Side Daughterboards (Mirrored 2L) | `mouse_v2_side_left` & `mouse_v2_side_right` (`38×12×1.60 mm`) | 1+1 | `X = ∓23.80, Y = -14..+24, Z = 13..25`; **mirrored — verify silkscreen L/R!** |
| RF MCU Module | Raytac `MDBT50Q-1MV2` (`nRF52840`, SMD-61) | 1 | `(+14.75, +16.25)`, antenna flush at `X = +22.50` facing `+X` free air |
| Optical Sensor + Lens | PixArt `PMW3360DM-T2QU` + `LM19-LSI` (`PAW3395` Rev 2B deferred) | 1 set | `(0.00, 0.00)`, lens bottom target **`Z = 2.40 mm`** |
| Main / Side / Wheel Switches | `2× D2FC-F-7N`, `4× D2LS-21`, `1× CMI627301D07`, `1× CEN98 11 mm`, `1× SW_DPI`, `1× PCM13 SP3T` | 1 set | `SW1/SW2` at `(±13.0, +42.0)`; `SW_MODE` accessible from base slot |
| Power / RGB / USB | `BQ24074RGTR`, `TPS63031DSKR`, `TLV75519PDBVR`, `LP5018RSMR` (`VQFN-32`), `6×` RGB LEDs, `TYPE-C-31-M-12`, `USBLC6-2SC6`, `MF-FSMF050X-2` | 1 set | `J_BAT` `(+10.50, -6.50)`, `J_NTC` `(+10.50, -1.00)`, `4.8 µF` max VBUS cap |
| Qualified `1S` LiPo Pack | Protected `3.7 V` pouch (`≥340 mAh`, e.g., `602035` `500 mAh` + `103AT` NTC) | 1 | Bay `27.0×36.0×7.0 mm` (`Y = -48..-12, Z = 10..17`) — **not included in PCB BOM** |

---

## 2. Tools Required

- Temperature-controlled soldering iron + **M2 heat-set insert tip** (`210–230 °C` PLA, `245–265 °C` PETG/ABS/ASA)
- `1.3 mm` hex driver (ISO 10642 M2 countersunk) + PH0/PH1 precision driver (M2 pan-head)
- Flush wire cutters (trimming THT switch/encoder pins to **`≤ 1.50 mm`** below PCB)
- Fine needle files / deburring blade, ESD-safe tweezers, Kapton tape, non-conductive battery foam pad (`~0.5 mm`)
- Digital multimeter (mandatory for pre-power continuity, polarity, short, and rail voltage checks!)
- Current-limited bench 5 V USB supply (recommended for initial bring-up) + IPA & lint-free wipes + digital calipers

---

## 3. Step-by-Step Assembly Order

### Step 1 — Post-Print Cleanup & Dry-Fit
1. Remove supports/brim from all printed parts; break elephant's foot on `lower_chassis`, skate pockets, diffuser slots, and button edges.
2. Dry-fit all **4 bilateral side caps** (`L/R rear & front`) into their side channels. Confirm smooth axial travel and **`≥ 0.40 mm`** static perimeter gap (`≥ 0.20 mm` swept clearance through `0.50 mm` target travel) with zero rubbing.
3. Dry-fit the `dpi_cap` at `(0.00, +15.00)` behind the wheel opening (`Y = 29..53 mm`, `10.0 mm` projected separation) and confirm smooth vertical travel.
4. Dry-fit the `scroll_wheel` (`Ø20.0 × 7.4 mm`) hex stem into the `CEN98` 11 mm encoder core; lightly dress hex flats if overly tight to avoid splitting the hub.

### Step 2 — Install M2 Heat-Set Inserts (`upper_shell`)
1. Press **4× M2 × 4.0 mm brass heat-set inserts** straight and flush into `upper_shell` blind holes (`Ø3.20 × 4.80 mm`):
   - Rear: `SB_RL` `(-19.50, -42.00)` and `SB_RR` `(+19.50, -42.00)`
   - Front skirt: `SB_FL` `(-21.50, +46.00)` and `SB_FR` `(+21.50, +46.00)`
2. Let cool completely (`~60 s`) before driving any screws.

### Step 3 — Install Translucent Smoke Diffusers & Internal Baffles
1. Seat the **left and right powered flank smoke diffusers** (`Y = -35..+30 mm, Z = 8.0 mm`) into the lower-flank slots behind the `1.0 mm` opaque baffles. Verify zero direct line-of-sight to the 6 RGB LED dies from seated viewing angles.
2. Seat the **rear U-shaped halo diffuser** (`Y = -62..-39 mm, Z = 8.0 mm`) and confirm the **`4.00 mm` opaque dark breaks** (`Y = -39..-35 mm`) cleanly isolate both flanks from the **unpowered/reserved** rear halo.

### Step 4 — Mount Bilateral Side Caps, Primary Paddles & DPI Cap
1. Install `btn_left` and `btn_right` onto the front upper-shell deck (symmetric **`Y = 24.0 mm`** split seam, `0.80 mm` nominal gaps to central satin-black spine). Fasten rear anchor screws gently and confirm crisp rebound.
2. Install `dpi_cap` and its vertical plunger/lever above `SW_DPI` (`X = 0.00, Y = +15.00`).
3. Insert all 4 side caps (`Y = -4 / +14 mm, Z = 20 mm`) from inside the shell outward; tack temporarily with low-residue painter's tape until the mirrored side daughterboards capture them.

### Step 5 — Prepare Electronics & Mandatory Pre-Power Safety Checks
1. **Inspect PCBs before soldering:** Confirm the **`MDBT50Q-1MV2` antenna keepout (`X = +17.5..+22.5, Y = +8.5..+24.0`) is completely free of copper, vias, metallic tape, and metal screws**, and confirm `LP5018RSMR` is `VQFN-32` (not VQFN-24).
2. **Trim THT leads:** Cut all through-hole pins protruding beneath `mouse_v2_electronics` (`SW1`, `SW2`, `U5` sensor legs) to **`≤ 1.50 mm`**. Clear flux residue away from the `PMW3360` optical window.
3. **Seat `LM19-LSI` lens** carefully under `PMW3360DM-T2QU` (`Z = 2.40..5.00 mm`), ensuring dust-free alignment posts.
4. **Pre-power multimeter checks (battery UNPLUGGED, USB UNPLUGGED):**
   - Measure resistance across `VBUS`→`GND`, `VSYS`→`GND`, `VDD3V3`→`GND`, `VDD1V9_SENS`→`GND`, and `VBAT`→`GND`: confirm **no dead shorts**.
   - Verify `J_BAT` polarity matches your qualified protected LiPo connector **before** plugging in! (Reverse polarity can permanently destroy `BQ24074` or cause cell damage.)
   - Measure `J_NTC` connected to the cell's real `103AT` thermistor (`~10 kΩ` at `25 °C`). **Abort charging bring-up if open, shorted, or non-NTC.**
   - Check `CC1` and `CC2` each measure `~5.1 kΩ` independently to `GND` (never shorted together!).
5. **First power-on (NO BATTERY connected, current-limited `5 V` USB):** Verify `VDD3V3 ≈ 3.30 V ±2%`, `USB` enumerates only after flashing firmware, and `U2 BQ24074` stays cool with `~CE` hardware-disabled.

### Step 6 — Install Main PCB, Side Sub-PCBs & Elevated Wheel Carrier
1. Drop `mouse_v2_electronics` onto the 4 lower-chassis standoffs (`PCB_M1..M4`, `Z = 4.965 mm`), centering `LM19-LSI` over the optical aperture and `TYPE-C-31-M-12` into the front nose notch (`Z = 4.78..11.58 mm`). Verify `SW_MODE` (`PCM13` SP3T) actuator engages the underside mode-selector cutout cleanly.
2. Fasten with **4× M2 × 4.0 mm** pan-head screws (snug lightly — do not strip printed pilots).
3. Plug the **5-pin JST-SH** harness into `J_WHEEL` (`0, +31.0`), seat the elevated wheel carrier (`Z = 15.0..26.0`), verify smooth wheel rotation and quiet `CMI627301D07` middle-click actuation.
4. Route the two **4-pin JST-SH** harnesses from `J_SIDE_L` / `J_SIDE_R` (`±19.50, -2.00`) to the **inward** connectors on `mouse_v2_side_left` (`+X` face) and `mouse_v2_side_right` (`-X` face), double-checking `1=GND, 2=REAR, 3=FRONT, 4=GND` orientation on both boards. Slide both side boards into their mirrored flank mounts (`X = ∓23.80`) and verify **zero** pinch on the `MDBT50Q-1MV2` antenna edge (`4.35 mm` vertical clearance above module top!).
5. Place the qualified protected `1S` LiPo pouch onto a non-conductive foam pad inside the rear bay (`Y = -48..-12, Z = 10..17 mm`, centered away from `BQ24074` thermal pad and far from the `+X` RF antenna!). Keep battery leads routed away from screw towers and moving buttons, then mate `J_BAT` (`+10.50, -6.50`) and `J_NTC` (`+10.50, -1.00`).

### Step 7 — Close Clamshell, Install Skates & Bring-Up Verification
1. Remove painter's tape holding the side caps. Verify all harnesses sit clear of `SB_*`/`ST_*` screw towers, wheel, and primary click stems.
2. Lower `upper_shell` straight onto `lower_chassis` at the `Z = 6.00 mm` alignment seam.
3. Flip upside down and drive **4× M2 × 8.0 mm** ISO 10642 countersunk screws diagonally until flush beneath `Z = 0.50 mm`.
4. Clean all 6 `0.30 mm` skate pockets with IPA and apply the **6× `0.80 mm` virgin PTFE skates**, leaving all 4 chassis screw holes fully accessible without peeling skates.
5. **Final mechanical & optical check:**
   - Actuate all 8 physical switches (L, R, Middle, DPI, Left Rear/Front, Right Rear/Front), scroll wheel, and `SW_MODE` slider. Zero rubbing, rattle, or unintended opposite-flank actuation.
   - Verify flat glass/pad seating with zero rocking and target **`2.40 ± 0.20 mm`** `LM19-LSI` lens-to-surface spacing.
   - Complete USB/BLE/ESB, charge-disable, temperature, and RF range/desense bench gates before enabling daily wireless charging use.
