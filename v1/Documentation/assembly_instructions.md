# Assembly Instructions — OpenSource-Mouse

**Project:** OpenSource-Mouse (Right-Handed Ergonomic, Wired USB-C Baseline with Modular Wireless Envelope)  
**Revision:** CAD Baseline v1.0 (`mouse_master.sc`, 27 solid bodies / 8 printable parts)  
**Date:** 2026-12-20  
**Updated:** 2026-12-22  

> [!IMPORTANT]
> These instructions reflect the verified SolidCraft CAD geometry (`design_parameters.md`, `holes.json`, `measure.json`). The earlier mechanical PCB envelopes are superseded by the routed designs `Electronics/KiCad/mouse_electronics.kicad_pcb` and `Electronics/KiCad/side_pcb/mouse_side_pcb.kicad_pcb`; use `Electronics/BOM/bom.csv` for fabrication and component placement, and confirm physical soldering clearances before final assembly.

---

## 1. Bill of Materials (BOM)

### 1.1 3D-Printed Enclosure Parts (8 parts, `43,079.06 mm³` solid total)

| Part Body Name | Qty | CAD Export File(s) | Volume (`mm³`) | Est. Solid Mass (PLA / ABS) |
|---|---:|---|---:|---:|
| `lower_chassis` | 1 | `mouse_lower_chassis.stl` / `.step`, `mouse_parts.3mf` | `16,919.58` | `20.98 g` / `17.60 g` |
| `upper_shell` | 1 | `mouse_upper_shell.stl` / `.step`, `mouse_parts.3mf` | `18,919.28` | `23.46 g` / `19.68 g` |
| `btn_left` | 1 | `mouse_buttons.stl` / `.step`, `mouse_parts.3mf` | `2,303.98` | `2.86 g` / `2.40 g` |
| `btn_right` | 1 | `mouse_buttons.stl` / `.step`, `mouse_parts.3mf` | `2,049.86` | `2.54 g` / `2.13 g` |
| `btn_side_back` | 1 | `mouse_buttons.stl` / `.step`, `mouse_parts.3mf` | `335.80` | `0.42 g` / `0.35 g` |
| `btn_side_fwd` | 1 | `mouse_buttons.stl` / `.step`, `mouse_parts.3mf` | `289.62` | `0.36 g` / `0.30 g` |
| `scroll_wheel` | 1 | `mouse_scroll_wheel.stl` / `.step`, `mouse_parts.3mf` | `1,994.72` | `2.47 g` / `2.07 g` |
| `scroll_cradle` | 1 | `mouse_scroll_wheel.stl` / `.step`, `mouse_parts.3mf` | `266.23` | `0.33 g` / `0.28 g` |

> **Note:** `mouse_buttons.stl` bundles all 4 button bodies (`btn_left`, `btn_right`, `btn_side_back`, `btn_side_fwd`), and `mouse_scroll_wheel.stl` bundles `scroll_wheel` + `scroll_cradle`. `mouse_parts.3mf` contains all 8 printable parts as separate named objects.

### 1.2 Fasteners & Consumables

| Item | Specification | Qty | Location / Notes |
|---|---|---:|---|
| Brass Heat-Set Inserts | M2 × `4.0 mm` length (`OD ~3.6 mm`, Ruthex / CNC Kitchen style) | 4 | Upper shell bosses `SB_RL`, `SB_RR`, `SB_FL`, `SB_FR` (`Ø3.20 × 4.80 mm` blind holes) |
| Chassis Screws | M2 × `8.0 mm` ISO 10642 flat-head countersunk | 4 | Through `lower_chassis` towers `ST_RL`, `ST_RR`, `ST_FL`, `ST_FR` (`Ø2.30` through, `90° Ø4.20` csk) |
| PCB Mounting Screws | M2 × `4.0 mm` pan-head self-tapping (plastic) | 4 | Through `pcb_main` (`Ø2.30`) into `PCB_M1..M4` (`Ø1.75 × 2.80` blind pilots) |
| Main Button Anchor Screws | M2 × `4.0 mm` pan-head self-tapping (plastic) | 2 | Securing `btn_left` / `btn_right` rear tabs to `upper_shell` pilots at `(±13.5, +13.0, 23.6)` (`Ø1.75 × 3.80`) |
| PTFE Mouse Skates | Virgin PTFE, `0.80 mm` thick (die-cut or universal `Ø6.5 mm` dots) | 6 pcs | `skate_fl`/`fr` (`10×11`), `skate_rl`/`rr` (`10×12`), `skate_heel` (`22×8`), `skate_sensor` ring (`OD 20×22 / ID 12.4×14.4`) |
| Optional Tire / O-Ring | Thin silicone band / tread ring (`Ø24 mm` wheel) | 1 | Optional extra grip on `scroll_wheel` |

### 1.3 Electronic Hardware (Baseline Wired USB-C)

| Subsystem | Part Number / Spec | Qty | Key Datum |
|---|---|---:|---|
| Main PCB | Routed custom FR-4; `Electronics/KiCad/mouse_electronics.kicad_pcb` + BOM | 1 | Use routed PCB geometry for fabrication |
| Side Sub-PCB | Routed vertical FR-4; `Electronics/KiCad/side_pcb/mouse_side_pcb.kicad_pcb` + BOM | 1 | Use routed PCB geometry for fabrication |
| Optical Sensor + Lens | PixArt `PMW3360DM-T2QU` + `LM19-LSI` lens | 1 set | `(0.00, 0.00)`, lens bottom **`Z=2.40 mm`** |
| Main Click Switches | Omron `D2FC-F-7N` (drop-in alt: Kailh GM 8.0) | 2 | `(±17.50, +35.00)`, plunger FP `Z=13.95` |
| Scroll Encoder | TTC Gold Dustproof / Kailh `CEN98` **11 mm** | 1 | `(-7.20, +30.00)`, shaft `Z=17.60`, `1.74 mm` hex core |
| Middle-Click Switch | Kailh Silent Square `CMI627301D07` | 1 | `(+8.50, +30.00)`, FP `Z=13.90` |
| Side Button Switches | Omron `D2LS-21` SMD | 2 | `SIDE:SW1` = BACK, `SIDE:SW2` = FWD; `(-22.70, -4.50, 21.50)` & `(-22.70, +10.50, 22.00)` |
| USB-C Receptacle | HRO `TYPE-C-31-M-12` (16-pin SMD/mid-mount) | 1 | Front face `Y=+57.50`, center `Z=8.18` |
| MCU (Wired) | Raspberry Pi `RP2040` (QFN-56) | 1 | Future wireless alt: Nordic `nRF52840` (aQFN73) |
| Interconnect | 4-pin JST SH `SM04B-SRSS-TB`, 1.00 mm pitch; mating 4-wire harness | 1 | Main `J2` ↔ side `J1` (`SIDE:J1` in `Electronics/BOM/bom.csv`) |
| Optional Future Battery | `402030` / `502030` / `602035` LiPo pouch (wireless revision only) | 0 | Keep-out `24.0×37.0×6.5 mm` (`Y=-46.5..-9.5, Z=9.0..15.5`) |

---

## 2. Tools Required

- Soldering iron + M2 heat-set insert tip (temperature-controlled, `210–230 °C` for PLA, `245–265 °C` for PETG/ABS/ASA)
- Precision hex / Torx / Phillips driver matching M2 fasteners (`1.3 mm` hex for ISO 10642 M2 countersunk)
- Flush wire cutters (mandatory for trimming through-hole switch pins to `≤1.5 mm` below PCB)
- Fine needle files or deburring tool (light cleanup on seam lip, scroll wheel slot, and `1.74 mm` hex stem)
- Tweezers (positioning `scroll_cradle`, side button caps, and PTFE skates)
- Isopropyl alcohol (IPA) + lint-free wipe (degreasing skate pockets prior to adhesion)
- Digital calipers (verifying `2.40 mm` optical lens-to-desk height and `0.80 mm` split gaps)

---

## 3. Step-by-Step Assembly Order

### Step 1 — Post-Print Dry Cleanup & Deburring
1. Remove any supports and brim from all 8 printed parts (see [manufacturing_guide.md](file:///e:/Projects/3d-mouse/OpenSource-Mouse/Documentation/manufacturing_guide.md)).
2. Lightly break any elephant's foot on the `lower_chassis` underside, `skate_*` pockets, and `btn_left` / `btn_right` split edges.
3. Dry-fit `btn_side_back` and `btn_side_fwd` through the left thumb cutouts in `upper_shell` and verify smooth sliding motion with no rubbing (`0.40 mm` nominal per-side clearance).
4. Dry-fit the `scroll_wheel` hexagonal left stem (`1.74 mm` AF nominal) into the encoder hollow hex core; lightly file flats if overly tight to avoid cracking the wheel hub.

### Step 2 — Install Heat-Set Inserts into `upper_shell`
1. Set your soldering iron to the filament-appropriate temperature and mount an M2 insert tip.
2. Press the **4× M2 × 4.0 mm brass heat-set inserts** straight and flush into the 4 blind boss holes (`Ø3.20 × 4.80 mm` deep, leaving `0.80 mm` melt relief):
   - Rear bosses: `SB_RL` `(-18.50, -40.00)` and `SB_RR` `(+18.50, -40.00)`
   - Front skirt bosses: `SB_FL` `(-20.00, +48.00)` and `SB_FR` `(+20.00, +48.00)`
3. Allow plastic to cool completely (`~60 s`) before driving any screws. Do not force or over-drive inserts past the boss face.

### Step 3 — Mount Main Buttons & Side Buttons in `upper_shell`
1. Position `btn_left` and `btn_right` onto the front upper-shell deck (aligned along the symmetric **`Y = 18.5 mm`** split seam with `0.80 mm` center bezel and perimeter gap).
2. Drive **2× M2 × 4.0 mm** self-tapping screws snugly into the rear button-anchor pilot holes (`US_BtnAnchorL/R` at `X = ±13.50, Y = +13.00, Z = 23.60`, `Ø1.75 × 3.80 mm`). Back off slightly if button flexure feels stiff; buttons must sit level and rebound cleanly.
3. Insert `btn_side_back` (rear, longer contoured cap, `Y = -4.50, Z = 21.50`) and `btn_side_fwd` (front, shorter cap, `Y = +10.50, Z = 22.00`) from inside the `upper_shell` thumb wall outward through their cutouts. Hold temporarily with a light strip of painter's tape on the exterior until the side sub-PCB captures them.

### Step 4 — Prepare Electronics & Verify Pin Trimming
1. **Solder & trim `pcb_main` components** (`RP2040`, `PMW3360DM-T2QU`, `D2FC-F-7N` L/R switches, 11 mm encoder on `-X`, `CMI627301D07` middle-click on `+X`, `TYPE-C-31-M-12` USB-C receptacle).
2. **CRITICAL:** Trim all through-hole pins protruding below `pcb_main` (especially Omron `D2FC-F-7N` and encoder anchor tabs) to **`≤1.50 mm` length**. Un-trimmed pins (`~2.1 mm`) leave only `0.40 mm` clearance above the interior floor (`Z = 2.50 mm`).
3. Seat the `LM19-LSI` optical lens onto the underside of `PMW3360DM-T2QU` (`Z = 2.40..5.00 mm`). Confirm it sits flush with its guide posts and free of dust or fingerprints.
4. Connect the 4-wire harness between `pcb_side_carrier` (with `SIDE:SW1` Back and `SIDE:SW2` Forward Omron `D2LS-21` switches soldered facing `-X`) and `pcb_main`, using the mating JST SH connectors at main `J2` and side `J1` (`SIDE:J1` in `Electronics/BOM/bom.csv`).

### Step 5 — Install `pcb_main` & Scroll Assembly into `lower_chassis`
1. Place `lower_chassis` flat on the bench. Verify the `0.30 mm` optical aperture collar and all 4 PCB standoffs (`PCB_M1..M4`, `Z = 2.50..5.00 mm`) are debris-free.
2. Lower `pcb_main` onto the 4 standoffs, guiding the `LM19-LSI` lens window squarely over the `10.0 × 12.0 mm` (`R = 2.5`) aperture and aligning the `TYPE-C-31-M-12` receptacle to the front chassis notch (`Z = 4.78..11.58`).
3. Fasten `pcb_main` using **4× M2 × 4.0 mm** pan-head screws into `PCB_M1..M4` (`Ø1.75 × 2.80 mm` pilot holes). Snug gently—do not strip printed threads.
4. Insert `scroll_wheel` down into the PCB slot (`X = -5.0..+5.0, Y = +16.5..+43.0`) and press the left hexagonal axle cleanly into the `scroll_encoder` core.
5. Seat `scroll_cradle` onto the right side of the wheel stub (`+5.60, +30.00, 17.60`) and engage its rear pivot above the `CMI627301D07` middle-click switch (`+8.50, +30.00, 13.90`). Spin the wheel and press down once to confirm tactile scroll steps and quiet middle-click actuation.

### Step 6 — Close Clamshell (`upper_shell` onto `lower_chassis`)
1. Slide `pcb_side_carrier` into the upper shell's internal side-PCB mount rails using the routed PCB geometry. Confirm both `D2LS-21` plungers actuate `btn_side_back` / `btn_side_fwd` without rubbing. The integrated ECAD–MCAD report records no overlaps and an approximately `0.055 mm` near gap for `btn_side_fwd` / `D2LS-21 (2)`; verify free travel during dry fit rather than assuming a preload.
2. Remove any temporary tape holding the side buttons. Check wire routing so the 4-wire harness lies clear of the `scroll_wheel` slot, `btn_left` stem, and `ST_RL/RR/FL/FR` screw towers.
3. Lower `upper_shell` straight down onto the `lower_chassis` alignment lip (`Z = 6.00 mm` seam, `1.50 mm` step overlap). Verify the USB-C nose seats cleanly around the receptacle and no wire is pinched.
4. Flip the mouse upside down and install **4× M2 × 8.0 mm** ISO 10642 countersunk screws through `ST_RL`, `ST_RR`, `ST_FL`, and `ST_FR`. Tighten gently in a diagonal pattern until heads sit flush beneath `Z = 0.50 mm`.
5. **Pre-skate click & feel check:** Click L/R main buttons, Forward/Back side buttons, scroll wheel, and middle click. Confirm crisp travel, zero rubbing, and no rattle.

### Step 7 — Install PTFE Skates & Final Optical Z-Height Check
1. Clean all 6 recessed skate pockets (`0.30 mm` deep) with IPA and let dry completely.
2. Apply the 6 PTFE skate pads (`0.80 mm` nominal thickness; `0.50 mm` net protrusion above `Z = 0.50 mm` chassis floor):
   - `skate_fl` / `skate_fr`: `10.0 × 11.0 mm` (`R = 4.0`) at `(±19.00, +38.00)`
   - `skate_rl` / `skate_rr`: `10.0 × 12.0 mm` (`R = 4.0`) at `(±19.00, -28.00)`
   - `skate_heel`: `22.0 × 8.0 mm` (`R = 3.5`) at `(0.00, -49.50)`
   - `skate_sensor`: rounded-rect ring `OD 20.0×22.0 / ID 12.4×14.4` around `(0.00, 0.00)`
3. Confirm none of the 4 chassis screw holes (`ST_*`) are covered by skates.
4. Place the mouse on a flat glass plate or hard mousepad and verify zero rocking and consistent **`2.40 ± 0.20 mm`** `LM19-LSI` optical lens-to-surface spacing.

---

## 4. Disassembly Procedure (Service / Future Wireless Upgrade)
1. **No skate removal required.** Unscrew all 4× M2 × 8.0 mm bottom chassis screws (`ST_RL`, `ST_RR`, `ST_FL`, `ST_FR`).
2. Gently lift `upper_shell` straight upward to clear the `1.50 mm` alignment lip and USB-C cutout.
3. Disconnect the 4-wire side-button harness before separating `upper_shell` completely.
4. For future wireless conversion, remove `pcb_main`, install the `nRF52840`-based PCB revision, and place up to a `602035` LiPo pouch cell inside the reserved `24.0 × 37.0 × 6.5 mm` keep-out envelope (`Y = -46.5..-9.5 mm`, `Z = 9.0..15.5 mm`).
