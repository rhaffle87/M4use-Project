# M4use-Project

[![Hardware License: CERN-OHL-P v2](https://img.shields.io/badge/hardware-CERN--OHL--P--v2-blue.svg)](LICENSE)
[![Scripts License: MIT](https://img.shields.io/badge/scripts-MIT-green.svg)](LICENSE)
[![CAD: SolidCraft 0.68](https://img.shields.io/badge/CAD-SolidCraft%20v0.68-334155.svg)](v1/CAD/)
[![EDA: KiCad 10](https://img.shields.io/badge/EDA-KiCad%2010.0.9-314CB0.svg)](v1/Electronics/KiCad/)
[![V1 Status: Digital Fab Ready](https://img.shields.io/badge/V1-Digital%20Fab%20Ready-success.svg)](v1/FABRICATION_CHECKLIST.md)
[![V2 Status: Digital Fab Ready](https://img.shields.io/badge/V2-Digital%20Fab%20Ready-success.svg)](v2/FABRICATION_CHECKLIST.md)

**M4use-Project** is an open-source, fully parametric computer mouse engineered bottom-up in **SolidCraft v0.68.0** (organic ergonomic CAD & FDM 3D printing) and **KiCad 10.0.9** (multi-layer schematics, PCB layout, controlled-impedance USB routing, Gerbers & 3D STEP integration).

![M4use-Project V1 Front 3/4 Perspective](v1/Renders/01_front_perspective.png)

---

## Visual Showcase (V1)

| Exploded Mechanical Assembly | Real KiCad 4L PCB in SolidCraft (ECAD–MCAD) |
| :---: | :---: |
| ![Exploded Assembly](v1/Renders/05_exploded_assembly.png) | ![ECAD-MCAD Integration](v1/Renders/09_ecad_mcad_pcb_integration.png) |

| KiCad 10 Main PCB (4-Layer `JLC04161H-7628`) | Underside (PTFE Skates & Optical Aperture) |
| :---: | :---: |
| ![KiCad 3D PCB](v1/Electronics/Validation/pcb_3d_iso.png) | ![Bottom View](v1/Renders/04_bottom_view.png) |

---

## Hardware Generations

| Feature | **V1 — Wired Ergonomic** (`v1/`) | **V2 — Split-Arc Nocturne** (`v2/`) |
|---|---|---|
| **Form Factor** | Right-handed palm / relaxed claw (`122 × 66.3 × 41.0 mm`) | Bilateral ambidextrous (`124 × 66 × 40 mm`) |
| **Connectivity** | Wired USB-C (`1000 Hz` target) + wireless keepout | Tri-mode: USB-C + 2.4 GHz + BLE |
| **MCU / Radio** | `RP2040` + `W25Q16JV` | `nRF52840` (`Raytac MDBT50Q-1MV2`) |
| **Optical Sensor** | PixArt `PMW3360DM-T2QU` + `LM19-LSI` (`2.40 mm` Z) | `PMW3360DM-T2QU` baseline (`PAW3395` Rev 2B path) |
| **Power & RGB** | USB `5 V` → `3.3 V` + `1.9 V` LDOs (`98 mA` peak) | `BQ24074` LiPo charger + `TPS63031` + `TLV75519P` + `LP5018` RGB |
| **PCBs** | 4L main + 2L left side sub-PCB | 4L main (RF keepout) + mirrored 2L L/R side sub-PCBs |
| **Digital Status** | **100% Digital Fab Ready + Firmware Host/ARM Verified** (`0` ERC/DRC err, `0` overlaps; `10,781` host checks + `3` `.uf2`) | **100% Digital Fab Ready + Portable C11 Verified** (`0` ERC/DRC err, `0` ECAD–MCAD overlaps, `0` RF hits; `2,515` host checks) |

---

## V1 Ready-to-Fabricate Files

| Category | File | Notes |
|---|---|---|
| **3D Print Plate (FDM)** | [`v1/Manufacturing/mouse_parts.3mf`](v1/Manufacturing/mouse_parts.3mf) | All 8 named parts, bed-ready (`Z_min ∈ [0.000, 0.005] mm`) |
| **Individual STLs** | [`lower_chassis`](v1/Manufacturing/mouse_lower_chassis.stl) · [`upper_shell`](v1/Manufacturing/mouse_upper_shell.stl) · [`buttons`](v1/Manufacturing/mouse_buttons.stl) · [`scroll_wheel`](v1/Manufacturing/mouse_scroll_wheel.stl) | All watertight & bed-ready (`Z_min >= 0.000 mm`) |
| **Main PCB Gerbers + Drill** | [`v1/Electronics/Manufacturing/Gerber/mouse_pcb_jlcpcb_gerbers.zip`](v1/Electronics/Manufacturing/Gerber/mouse_pcb_jlcpcb_gerbers.zip) | 4L `JLC04161H-7628`, `1.6 mm`, `90 Ω` USB diff pair |
| **Side PCB Gerbers + Drill** | [`v1/Electronics/Manufacturing/Gerber/mouse_side_pcb_jlcpcb_gerbers.zip`](v1/Electronics/Manufacturing/Gerber/mouse_side_pcb_jlcpcb_gerbers.zip) | 2L `1.6 mm`, `6.0 × 3.2 mm` dome-clearance chamfer |
| **BOM & Pick-and-Place** | [`bom.csv`](v1/Electronics/BOM/bom.csv) · [`main CPL`](v1/Electronics/Manufacturing/Assembly/mouse_pcb_cpl.csv) · [`side CPL`](v1/Electronics/Manufacturing/Assembly/mouse_side_pcb_cpl.csv) | 73 main rows (`J3`/`J4`/`H1–H4` excluded), 3 side rows |
| **CAD STEP & Masters** | [`mouse_master.sc`](v1/CAD/mouse_master.sc) · [`mouse_integrated_ecad_mcad.sc`](v1/CAD/mouse_integrated_ecad_mcad.sc) · [`mouse_assembly.step`](v1/CAD/mouse_assembly.step) · [`mouse_pcb.step`](v1/Electronics/Manufacturing/STEP/mouse_pcb.step) | Fully parametric & editable |
| **Order & Bring-Up Guide** | [`v1/FABRICATION_CHECKLIST.md`](v1/FABRICATION_CHECKLIST.md) | JLCPCB settings, FDM print guide & bench checklist |

### Verified V1 Digital Metrics
- **Mechanical CAD (`mouse_master.sc`):** `348` features · `81` parameters · `0` errors · `0` warnings · `0` strict overlaps across `351` pairs.
- **KiCad 10 ERC (Main & Side):** `0` errors · `0` warnings (`0` netlist diffs across `274` main + `9` side nodes).
- **KiCad 10 DRC (`ignored: []`):** Main 4L = `0` errors, `0` unconnected, `0` silk warnings (`1` `J1` edge-silk `lib_footprint_mismatch`, `19` intentional NC parity pins); Side 2L = `0` errors, `0` warnings, `0` unconnected, `0` parity issues.
- **USB 2.0 Diff Pair:** `F.Cu` only · `0` vias · `0.210 mm` width · `0.127 mm` edge gap · `0.000 mm` trunk skew · `0.100 mm` MCU skew.
- **3D ECAD–MCAD Integration:** `832` world bodies (`15` mechanical × `817` ECAD incl. copper/pads/vias) → **`0` unintended overlaps**.

> **Honest Validation Boundary:** All V1 **digital** gates pass. No physical 3D print, PixArt DXF physical dry-fit, `R9 = 15 Ω` bench test, JLCPCB impedance sign-off, or compiled/flashed firmware test has been performed yet. See [`v1/Documentation/design_validation.md`](v1/Documentation/design_validation.md) and [`v1/FABRICATION_CHECKLIST.md`](v1/FABRICATION_CHECKLIST.md).

---

## Repository Structure

```text
M4use-Project/
├── README.md                 # Project overview & quick links
├── LICENSE                   # Dual-scope license (CERN-OHL-P v2 + MIT)
├── CONTRIBUTING.md           # CAD/PCB engineering contribution guide
├── .gitignore                # Ignores _archive/, lock files, caches, backups
├── v1/                       # Complete & frozen V1 wired mouse package
│   ├── README.md
│   ├── FABRICATION_CHECKLIST.md
│   ├── CAD/                  # SolidCraft masters, 5 STEPs, scripts/, validation_data/
│   ├── Electronics/          # KiCad 10 4L main + 2L side, Libraries/, BOM/, Manufacturing/, Validation/
│   ├── Manufacturing/        # 4 bed-ready STLs + 8-part mouse_parts.3mf
│   ├── Documentation/        # 10 canonical engineering & review docs
│   └── Renders/              # 01–09 studio & ECAD-MCAD renders
├── v2/                       # Complete V2 Split-Arc Nocturne wireless mouse package
│   ├── README.md
│   ├── FABRICATION_CHECKLIST.md
│   ├── CAD/                  # SolidCraft masters, 5 STEPs, scripts/, validation_data/
│   ├── Electronics/          # KiCad 10 4L main + L/R side, Libraries/, BOM/, Manufacturing/, Validation/, Firmware/
│   ├── Manufacturing/        # 4 bed-ready STLs + 14-object mouse_v2_parts.3mf
│   ├── Documentation/        # Stage V2-1 specs + V2-3 guides & review/validation docs
│   ├── Research/             # Industrial design & wireless benchmarks
│   └── Renders/              # 01–09 studio & ECAD-MCAD renders
└── tasks/                    # Shared plan.md & todo.md tracker
```

---

## License & Attribution

- **Hardware, CAD, PCB, Manufacturing & Docs:** **CERN-OHL-P v2**
- **Automation & Build Scripts:** **MIT License**
- Third-party references (Ploopy, PixArt, Raspberry Pi RP2040, Nordic nRF52840, KiCad, SolidCraft) and licenses are documented in [`v1/Documentation/license_and_attribution.md`](v1/Documentation/license_and_attribution.md) and [`v2/Documentation/license_and_attribution.md`](v2/Documentation/license_and_attribution.md).

V1 `RP2040` wired firmware (`v1/Electronics/Firmware/`, MIT) passes `10,781` host checks, `-fanalyzer`, `15/15` KiCad GPIO checks, and `3/3` ARM `.uf2` builds (no proprietary SROM; not flashed). V2 portable C11 firmware (`v2/Electronics/Firmware/`, MIT) passes `4/4` CTest (`2,515` checks) and `-fanalyzer` (NCS `west` target build pending). Contributions are welcome — see [`CONTRIBUTING.md`](CONTRIBUTING.md).
