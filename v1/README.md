# OpenSource-Mouse (V1)

A fully parametric, bottom-up engineered, FDM 3D-printable right-handed ergonomic computer mouse built in **SolidCraft v0.68.0** and **KiCad 10.0.9** (4-layer `JLC04161H-7628` main PCB + 2-layer chamfered side-button sub-PCB). Targets a **wired USB-C baseline** (`RP2040` + `PMW3360DM-T2QU` / `LM19-LSI`) with a reserved internal envelope (`24.0 × 37.0 × 6.5 mm`) for future wireless conversion (`nRF52840` + up to `602035` LiPo pouch).

> **Status: 100% Digital Fabrication Ready + RP2040 Firmware Host/ARM Verified — Physical Prototype & Supplier Checks Remaining.**  
> All V1 CAD, KiCad ERC/DRC/parity (`0` silk warnings; only `1` intentional `J1` edge-silk `lib_footprint_mismatch`), bed-ready STL/3MF, Gerber/CPL/STEP, and 3D ECAD–MCAD integration checks pass digitally (**V1 hardware is frozen**). Track A firmware (`Electronics/Firmware/`) passes host C11 CTest (`10,781` checks), `-fanalyzer`, `15/15` KiCad GPIO pin checks, and 3 ARM RP2040 `.uf2` builds (MIT, zero proprietary SROM); no physical 3D print, flashing, or electrical bench test has been performed yet. See [FABRICATION_CHECKLIST.md](FABRICATION_CHECKLIST.md), [design validation](Documentation/design_validation.md), [schematic review](Documentation/schematic_review.md), [PCB review](Documentation/pcb_review.md), and [firmware README](Electronics/Firmware/README.md). *(Ongoing V2 work lives in [../v2/](../v2/README.md).)*

![Front 3/4 Perspective](Renders/01_front_perspective.png)

---

## Key Specifications & Verified V1 Metrics

| Area | Metric / Value | Notes |
|---|---|---|
| **Form Factor** | Right-handed palm / relaxed claw | `122.0 L × 66.28 W × 41.04 H mm` shell (`67.63 W` incl. thumb caps) |
| **Mechanical CAD** | **348 features, 81 params, 0 warnings, 0 errors** | Promoted `CAD/mouse_master.sc`; **0 strict overlaps** across 351 pairs |
| **Printable Plastic** | 8 bed-ready parts (`43,043.5 mm³`) | `53.4 g` PLA / `54.7 g` PETG / `44.8 g` ABS / `46.1 g` ASA; all `Z_min ≥ 0.000 mm` |
| **Optical Sensor** | PixArt `PMW3360DM-T2QU` + `LM19-LSI` | Nominal `2.400 mm` lens Z; imported lens bottom `2.406 mm` (`[ASSUMED]` DXF / `R9=15 Ω`) |
| **Main PCB (4L)** | `JLC04161H-7628`, `46.0×88.0 mm`, `RP2040` | **0 ERC err/warn, 0 DRC err/unconnected, 0 ignored rules**; USB diff `0.000 mm` trunk / `0.100 mm` MCU skew |
| **Side PCB (2L)** | `28.0×12.0 mm` (`6.0×3.2 mm` chamfer), 2× `D2LS-21` | **0 ERC err/warn, 0 DRC err/warn/unconnected/parity** |
| **ECAD–MCAD 3D** | 15 mechanical × 817 ECAD world bodies | **`0` unintended overlaps** (`CAD/mouse_integrated_ecad_mcad.sc`, 2 intentional shaft engagements) |
| **Assembly Exports** | Gerber ZIPs, Excellon drills, CPL, BOM, STEP | Main CPL: **73 rows** (`J3/J4/H1–H4` excluded); Side CPL: **3 rows**; BOM: **31 lines** |
| **Firmware (Track A)** | `RP2040` C11 + Pico SDK `2.1.1` / TinyUSB (MIT) | **10,781/10,781 host checks**, `-fanalyzer` 3/3, **15/15 GPIO**, 3/3 ARM `.uf2` builds (**no SROM; not flashed**) |

---

## Render Showcase

| Top View | Left-Thumb Side Profile |
| :---: | :---: |
| ![Top View](Renders/02_top_view.png) | ![Side View](Renders/03_side_view.png) |

| Underside (Skates & Optical Aperture) | Exploded Mechanical Assembly |
| :---: | :---: |
| ![Bottom View](Renders/04_bottom_view.png) | ![Exploded Assembly](Renders/05_exploded_assembly.png) |

| Internal Hardware Layout | Sensor & Scroll Detail |
| :---: | :---: |
| ![Internal Layout](Renders/06_internal_layout.png) | ![Sensor & Scroll Detail](Renders/07_sensor_and_scroll_detail.png) |

| Mounting Bosses, Ribs & Alignment Lip | Real KiCad 10 3D ECAD–MCAD Integration |
| :---: | :---: |
| ![Mounting Details](Renders/08_mounting_details.png) | ![ECAD-MCAD Integration](Renders/09_ecad_mcad_pcb_integration.png) |

---

## Directory Map

### Documentation (`Documentation/` & `Electronics/Documentation/`)
- [design_validation.md](Documentation/design_validation.md) *(mirrored in `Electronics/Documentation/`)* — Consolidated V1 digital gate matrix & honest remaining physical gates
- [schematic_review.md](Documentation/schematic_review.md) *(mirrored in `Electronics/Documentation/`)* — Independent KiCad 10 ERC, parity, BOM/DNP & circuit review
- [pcb_review.md](Documentation/pcb_review.md) *(mirrored in `Electronics/Documentation/`)* — Independent DRC, bypass placement, USB 90 Ω diff-pair & ECAD–MCAD fit review
- [design_parameters.md](Documentation/design_parameters.md) / [component_specifications.md](Documentation/component_specifications.md) — Master coordinates, stack-up & specs
- [assembly_instructions.md](Documentation/assembly_instructions.md) / [manufacturing_guide.md](Documentation/manufacturing_guide.md) — BOM, assembly steps, FDM print settings
- [license_and_attribution.md](Documentation/license_and_attribution.md) / [research_sources.md](Documentation/research_sources.md) — Verified licenses & attributions

### Mechanical CAD & Manufacturing (`CAD/`, `Manufacturing/`)
- [mouse_master.sc](CAD/mouse_master.sc) — Promoted 0-warning / 0-overlap SolidCraft master (`9.51 MB`, 81 params)
- [mouse_integrated_ecad_mcad.sc](CAD/mouse_integrated_ecad_mcad.sc) — Final integrated enclosure + real KiCad 10 4L & 2L PCBs (`18.33 MB`)
- `CAD/mouse_{assembly,upper_shell,lower_chassis,buttons,scroll_wheel}.step` — Re-exported parametric STEPs
- [mouse_parts.3mf](Manufacturing/mouse_parts.3mf) — Bed-ready 8-part 3MF (`1.95 MB`, all `Z_min ∈ [0.000, 0.005] mm`)
- `Manufacturing/mouse_{upper_shell,lower_chassis,buttons,scroll_wheel}.stl` — Byte-exact, bed-ready binary STLs (`Z_min ≥ 0.000 mm`)

### Electronics & KiCad 10 (`Electronics/`)
- `Electronics/KiCad/mouse_electronics.{kicad_pro,kicad_sch,kicad_pcb}` (+ 7 hierarchical sheets) & `side_pcb/mouse_side_pcb.*`
- `Electronics/Libraries/{Symbols,Footprints,3D_Models}` — Project-local `${KIPRJMOD}` custom libraries (`Mouse_Custom.kicad_sym` reconciled)
- [bom.csv](Electronics/BOM/bom.csv) — Consolidated 31-line BOM (`J3`/`J4` DNP)
- `Electronics/Manufacturing/Gerber/*_jlcpcb_gerbers.zip`, `Drill/*`, `Assembly/*_cpl.csv`, `STEP/{mouse_pcb,mouse_side_pcb}.step`, `pcb_component_manifest.json`
- `Electronics/Validation/` — Fresh ERC/DRC reports, netlists, schematic PDFs, board stats & 3D renders
- `Electronics/Firmware/` — MIT `RP2040` firmware (`mouse_core`, `pmw3360`, Boot+Report 64B HID, `bin2uf2.py`), specs, `BENCH_ACCEPTANCE.md` & `RIGHTS.md` (zero proprietary SROM; host/ARM verified, **not flashed**)

---

## Licensing Summary
- **Mechanical CAD, KiCad Hardware, Exports & Docs:** Recommended **`CERN-OHL-P v2`** *(or `CERN-OHL-S v2` if copyleft preferred)*
- **Scripts / Standalone Firmware (`Pico SDK` + `TinyUSB`):** **`MIT`** / **`BSD-3-Clause`** *(QMK port: `GPLv2+/v3`)*
- Clean-room original design; see [license_and_attribution.md](Documentation/license_and_attribution.md) and [Electronics/Documentation/license_and_attribution.md](Electronics/Documentation/license_and_attribution.md).
