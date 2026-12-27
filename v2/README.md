# OpenSource-Mouse (V2 — Split-Arc Nocturne)

A strictly bilateral (`X = 0` mirror), parametric, FDM 3D-printable **tri-mode wireless** (`USB-C` / `2.4 GHz ESB` / `BLE`) computer mouse engineered in **SolidCraft v0.68.0** and **KiCad 10.0.9** (4-layer `JLC04161H-7628` main PCB with 4-layer RF antenna keepout + mirrored 2-layer L/R side-button sub-PCBs). Powered by a **Raytac `MDBT50Q-1MV2` (`nRF52840`)**, prototype-safe PixArt **`PMW3360DM-T2QU` + `LM19-LSI`** optical sensor (`PAW3395` Rev 2B upgrade path), TI **`BQ24074`** power-path charger, **`TPS63031`** `3.3 V` buck-boost, **`TLV75519P`** switchable `1.9 V` LDO, and **`LP5018`** 18-channel I2C RGB driver driving 6 flank LEDs behind translucent smoke diffusers (with an unpowered/reserved rear U-halo).

> **Status: 100% Digital Fabrication Ready — Prototype/Bench/RF/NCS Target Gates Remaining.**  
> All V2 mechanical CAD, KiCad 10 4L/2L PCBs, real 3D ECAD–MCAD integration (`0` overlaps, `0` unchecked, `0` solid RF keepout hits, `0` unmodeled envelope hits), bed-ready STL/3MF exports, JLCPCB Gerber/CPL/BOM/STEP packages, Stage V2-3 docs, and host-verified portable C11 firmware (`4/4` CTest, `2,515` checks) pass digitally. **No physical 3D print, battery/charging bench test, RF range/detuning test, or compiled/flashed NCS firmware run has been performed yet.** *(Frozen V1 wired baseline lives in [../v1/](../v1/README.md).)*

![V2 Front 3/4 Perspective](Renders/01_front_perspective.png)

---

## Key Specifications & Stage V2-2/V2-3 Verified Metrics

| Area | Spec / Metric | Notes |
|---|---|---|
| **Form Factor** | Bilateral ambidextrous (`X = 0` mirror) | `124.0 L × 66.0 W × 40.0 H mm` Split-Arc Nocturne |
| **Wireless MCU / RF** | `Raytac MDBT50Q-1MV2` (`nRF52840`) | Tri-mode USB-C / 2.4 GHz ESB / BLE; `32.768 kHz` LF XTAL; 4L RF keepout `X_sc = +17.50..+22.50, Y_sc = +8.50..+24.00` |
| **Optical Sensor** | `PMW3360DM-T2QU` + `LM19-LSI` | `2.40 mm` lens-to-desk Z datum; `VDD = 1.9 V` switchable (`TLV75519P`), `VDDIO = 3.3 V` (`PAW3395` Rev 2B path) |
| **Power & Charging** | `BQ24074` + `TPS63031` + `TLV75519P` | `RISET = 5.90 kΩ` (`133.75–166.92 mA` corner), `RILIM = 4.99 kΩ`, `VBUS` cap `4.8 µF ≤ 10 µF`, dedicated `J_NTC` (`103AT`) |
| **Lighting (Split-Arc)** | `LP5018RSMR` (`VQFN-32-1EP_4x4mm`) | `RIREF = 14.7 kΩ` (`5.0 mA/ch`, `90 mA` max white); 6 flank RGB LEDs (3L + 3R); **rear U-halo unpowered/reserved**; `4.0 mm` dark breaks |
| **Elevated Scroll & DPI** | `Ø20.0 × 7.4 mm` wheel + `6×8 mm` DPI cap | Wheel axle `[0, +41.0, 26.0]` (`9.4 mm` clear above PCB top via `J_WHEEL` 5-pin JST-SH); DPI `[0, +15.0, 35.8]` |
| **Mechanical CAD** | **454 features, 84 params, 0 warn, 0 err** | `CAD/mouse_v2_master.sc` (`18.79 MB`); **`0` strict overlaps / `0` unchecked** (`40` bodies, symmetry delta `0.000001 mm`) |
| **Printable Plastic** | **14 bed-ready objects (`mouse_v2_parts.3mf`)** | `2.38 MB` 3MF + 4 watertight STLs (`Z_min ∈ [0.000, 0.005] mm`) |
| **Main PCB (4L)** | `JLC04161H-7628`, `45.0 × 76.0 mm` T-wing | **`0/0` ERC, `0` DRC err, `ignored=[]`**, `100` disclosed warn, `1` disclosed `J_SIDE_L.MP` GND shield island (`8.17 mm²`), `34` NC-only parity; `USB_Diff` `0.0000 mm` skew, `0` vias |
| **Side PCBs (2L L/R)** | Mirrored `38.0 × 12.0 mm`, `2× D2LS-21` ea. | **`0/0` ERC, `0/0/0/0` DRC+parity** (`ignored=[]`); Gerber ZIPs `16.4 KB` / `16.6 KB` |
| **ECAD–MCAD 3D** | **1,643 world bodies (`23` mech × `1,620` ECAD)** | `CAD/mouse_v2_integrated_ecad_mcad.sc` (`35.36 MB`): **`0` overlaps, `0` unchecked, `0` solid RF hits, `0` `J_BAT`/`U2–U6` envelope hits** |
| **Assembly Exports** | Gerbers, Drills, CPL, BOM, 3 real STEPs | Main CPL: **`105` rows** (`J_SWD`, `H1–H4` excluded); BOM: **`40` lines**; `mouse_v2_pcb.step` `38.69 MB` |
| **Firmware (Host C11)** | `Electronics/Firmware/` (17 files, MIT) | **4/4 CTest PASS (`2,515` checks: `1,675+275+283+282`)**, `0` warn/err under `-fanalyzer`; **no local NCS `west` target build or flash yet** |

---

## Render Showcase *(populated as renders complete)*

| Top View (`X = 0` Symmetry) | Left Flank Profile & Smoke Diffuser |
| :---: | :---: |
| ![Top View](Renders/02_top_view.png) | ![Side View](Renders/03_side_view.png) |

| Underside (6× PTFE Skates, Aperture, `SW_MODE`) | Exploded Mechanical Assembly |
| :---: | :---: |
| ![Bottom View](Renders/04_bottom_view.png) | ![Exploded Assembly](Renders/05_exploded_assembly.png) |

| Internal Hardware Layout (T-Wing PCB + RF + Battery) | Elevated Scroll Cradle & Sensor Detail |
| :---: | :---: |
| ![Internal Layout](Renders/06_internal_layout.png) | ![Sensor & Scroll Detail](Renders/07_sensor_and_scroll_detail.png) |

| Mounting Bosses, Standoffs & Diffuser Channels | Real KiCad 10 3D ECAD–MCAD Integration |
| :---: | :---: |
| ![Mounting Details](Renders/08_mounting_details.png) | ![ECAD-MCAD Integration](Renders/09_v2_ecad_mcad_pcb_integration.png) |

---

## Power & Runtime Summary (Analytical — Not Bench-Measured)

| Operating State | `VDD3V3` Typ | `VDD3V3` Peak | Notes |
|---|---:|---:|---|
| Deep Sleep (`SENSOR_RAIL_EN = 0`) | `~15 µA` | — | `LP5018` off, `TLV75519P` disabled |
| Active (`PMW3360`, RGB Off) | `32.0 mA` | `55.5 mA` | Est. `~13–15 h` continuous on `500 mAh` 1S LiPo (`85%` eff) |
| Active (`PMW3360`, RGB Cap / Full White) | `44.0 mA` | `145.5 mA` | `12 mA` battery cap / `90 mA` max white (`5 mA × 18 ch`) |
| USB `5 V` Combined (`I_SYS + I_CHG`) | — | `~295 mA` | Below `450 mA` min `USB500` hardware limit (`BQ24074`) |

> See [Documentation/power_budget.md](Documentation/power_budget.md) for thermal estimates (`BQ24074` `~0.46 W` peak recovery) and Rev 2B `PAW3395` projections (`~28–31 h` continuous).

---

## Directory Map

### Documentation (`Documentation/` & `Electronics/Documentation/`)
- [design_parameters.md](Documentation/design_parameters.md) — Frozen Stage V2-1 master coordinates (`X = 0` bilateral), loft stations, RF keepout & SolidCraft↔KiCad transform
- [component_specifications.md](Documentation/component_specifications.md) — Verified ICs, switches, `PMW3360` baseline vs `PAW3395` upgrade path & battery safety gates
- [electrical_architecture.md](Documentation/electrical_architecture.md) — Block diagram, 7 hierarchical sheets, `MDBT50Q-1MV2` pin map & `JLC04161H-7628` rules
- [power_budget.md](Documentation/power_budget.md) — Rail currents, USB500 budget, thermal analysis & runtime estimates
- [license_and_attribution.md](Documentation/license_and_attribution.md) — `CERN-OHL-P v2` / `MIT` / `Nordic-5-Clause` license matrix
- [assembly_instructions.md](Documentation/assembly_instructions.md) · [manufacturing_guide.md](Documentation/manufacturing_guide.md) · [firmware_architecture.md](Documentation/firmware_architecture.md) · [usb_hid_specification.md](Documentation/usb_hid_specification.md) — Audited PASS (64B 7-button HID descriptor verified)
- [schematic_review.md](Documentation/schematic_review.md) · [pcb_review.md](Documentation/pcb_review.md) · [design_validation.md](Documentation/design_validation.md) *(mirrored in `Electronics/Documentation/`)* — Complete Stage V2-3 verified review & validation ledger
- [FABRICATION_CHECKLIST.md](FABRICATION_CHECKLIST.md) — JLCPCB 4L/2L order checklist, FDM guide & physical bench/RF/safety gates

### Mechanical CAD & Manufacturing (`CAD/`, `Manufacturing/`)
- [mouse_v2_master.sc](CAD/mouse_v2_master.sc) — Parametric SolidCraft master (`18.79 MB`, `454` features, `84` params, `0/0/0/0`)
- [mouse_v2_integrated_ecad_mcad.sc](CAD/mouse_v2_integrated_ecad_mcad.sc) — Enclosure + real KiCad 10 4L main & 2L L/R side PCBs (`35.36 MB`, `1,643` bodies, `0` overlaps)
- `CAD/mouse_v2_{assembly,upper_shell,lower_chassis,buttons,scroll_wheel}.step` — Parametric STEPs (verified)
- [mouse_v2_parts.3mf](Manufacturing/mouse_v2_parts.3mf) (`2.38 MB`, `14` objects) & `mouse_v2_{lower_chassis,upper_shell,buttons,scroll_wheel}.stl` — Bed-ready FDM exports (`Z_min ∈ [0.000, 0.005] mm`)

### Electronics, KiCad 10 & Firmware (`Electronics/`)
- `Electronics/KiCad/mouse_v2_electronics.{kicad_pro,kicad_sch,kicad_pcb}` (+ 7 hierarchical sheets `01`–`07`)
- `Electronics/KiCad/side_left/mouse_v2_side_left.*` & `side_right/mouse_v2_side_right.*` — Mirrored 2L side-button sub-PCBs
- `Electronics/Libraries/{Symbols,Footprints,3D_Models}` — Project-local `${KIPRJMOD}` libraries (`LP5018RSMR` verified `VQFN-32-1EP_4x4mm_P0.4mm_EP2.8x2.8mm_ThermalVias`)
- [bom.csv](Electronics/BOM/bom.csv) — Component BOM (`40` unique lines, `3,322 B`)
- `Electronics/Manufacturing/` — JLCPCB Gerber ZIPs (`390,707 B` main, `16,411 B` L, `16,625 B` R), Drills, CPL (`105` main rows), 3 real STEPs (`mouse_v2_pcb.step` `38.69 MB`) & `pcb_component_manifest.json`
- `Electronics/Validation/` — Fresh ERC/DRC reports (`ignored: []`), netlists, schematic PDFs & 3D renders
- `Electronics/Firmware/` — Portable C11 core + Zephyr/NCS target scaffolding (17 files, MIT; **4/4 CTest / 2,515 checks PASS, `-fanalyzer` 0 warn/err**; host-verified only, zero SROM)

---

## Licensing Summary
- **Mechanical CAD, KiCad Hardware, Exports & Docs:** **`CERN-OHL-P v2`**
- **Custom Firmware Modules & Build Scripts:** **`MIT`** *(note: external Nordic `nRF Connect SDK` carries **`Nordic-5-Clause`** restricting use to Nordic ICs; no proprietary SROM blobs are distributed).*
- Clean-room original design; see [license_and_attribution.md](Documentation/license_and_attribution.md).
