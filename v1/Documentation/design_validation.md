# Design Validation Summary — OpenSource-Mouse V1 (Post-Remediation)

**Project:** OpenSource-Mouse V1 (SolidCraft 0.68.0 Mechanical + KiCad 10.0.9 Electronics)  
**Reviewer:** `@helium-reviewer` (Independent Stage E2/E3 Audit)  
**Date:** 2026-12-23  
**Digital V1 Gate Status:** **PASS (Zero Blocking Digital Defects)**  
**Physical / Production Release Status:** **NOT YET QUALIFIED** *(pending physical print, sample fit & bench tests below).*

> [!NOTE]
> This report reflects the promoted V1 mechanical master (`#54`), remediated KiCad 10.0.9 electronics (`#55`), and final 3D ECAD–MCAD integration (`#56`). Separate `Revision_V2/` and `tasks/` directories are managed independently by OpenCode and are outside this V1 validation scope.

---

## 1. Validation Status Matrix (Honest Separation of Evidence)

| Evidence Tier | Status | Details |
|---|---|---|
| **Datasheet-verified** | **PASS (with flagged `[ASSUMED]` items)** | `RP2040`, `W25Q16JVUXIQ`, `AP2112K-3.3`, `TLV75519P`, `USBLC6-2SC6`, `TYPE-C-31-M-12`, `D2FC-F-7N`, `CMI627301D07`, `D2LS-21`, `SM04B-SRSS-TB`, `ABM8-272-T3`, `PMW3360` `1.9V/3.3V` & `2.40 mm` lens Z. *Flagged `[ASSUMED]`: `PMW3360` DXF land pattern & `R9 = 15 Ω` LED resistor.* |
| **ERC / DRC / Parity / CAD-validated** | **PASS (Digital V1)** | Independently re-verified live on disk — see Section 2. |
| **Simulation-validated** | **NOT PERFORMED** | No SPICE/SI/TDR simulation, FEA structural analysis, or thermal CFD. |
| **Prototype-tested (Print / Bench)** | **NOT PERFORMED** | No physical 3D print test, PCB assembly, solder/continuity check, USB enumeration, optical tracking/LOD, or fatigue/drop test. |
| **Fully operational / Prod. approved** | **NOT GRANTED** | Requires prototype build, firmware implementation, licensing/VID-PID closure, and manufacturer DFM sign-off. |

---

## 2. Independently Re-Verified V1 Digital Gates

### 2.1 Mechanical CAD & Bed-Ready Manufacturing Exports (`#54`)
- **Promoted Master (`CAD/mouse_master.sc`):** `9,511,604 B`, `sha256=1293529904ed...`, **348 features, 81 parameters, 0 warnings, 0 errors, 0 strict zero-tolerance overlaps across all 351 pairs** (`Z = 4.965 mm` PCB supports, 4× `Ø1.75 × 2.80 mm` blind pilots). Pre-promotion backup preserved under `CAD/backups/`.
- **5 `.step` Exports Verified:** `mouse_assembly.step` (`4,539,914 B`), `mouse_upper_shell.step` (`2,214,581 B`), `mouse_lower_chassis.step` (`663,323 B`), `mouse_buttons.step` (`959,774 B`), `mouse_scroll_wheel.step` (`277,096 B`).
- **4 Binary `.stl` Exports (Independently Verified Byte-Exact & Bed-Ready):**
  - `mouse_upper_shell.stl`: `1,863,984 B`, `37,278` tris, `Z = [0.000, 35.034] mm`, `18,896.2 mm³` *(replaces historical `-119.8 mm` vertical pose!)*
  - `mouse_lower_chassis.stl`: `793,584 B`, `15,870` tris, `Z = [0.000, 7.000] mm`, `16,910.6 mm³`
  - `mouse_buttons.stl`: `1,866,084 B`, `37,320` tris, `Z = [0.001, 18.533] mm`, `4,975.7 mm³`
  - `mouse_scroll_wheel.stl`: `2,122,884 B`, `42,456` tris, `Z = [0.000, 17.547] mm`, `2,261.1 mm³`
  - **Total printable solid volume:** **`43,043.5 mm³`** → `53.4 g` PLA / `54.7 g` PETG / `44.8 g` ABS / `46.1 g` ASA.
- **Combined 3MF (`Manufacturing/mouse_parts.3mf`):** `1,946,601 B`, **8 named objects**, all **`Z_min ∈ [0.000, 0.005] mm`** (`all_bed_ready=True`). *(Note: exporter reports 21 minor mesh-angle notices <25° on curved/filleted faces; all meshes are closed & watertight.)*

### 2.2 KiCad 10.0.9 Electronics (`#55`)
- **Main 4L ERC / DRC:** **`0` ERC errors, `0` ERC warnings**; **`0` ignored DRC categories**; **`0` DRC errors, `0` unconnected items**, `3` minor silk/library-copy warnings; `19` parity entries = **100% intentional NC pins** (`0` footprint/MPN/BOM/DNP mismatches).
- **Side 2L ERC / DRC:** **`0` ERC errors, `0` ERC warnings**; **`0` DRC errors, `0` warnings, `0` unconnected items, `0` parity findings**.
- **USB 2.0 Diff Pair:** `F.Cu` only (`0` vias, unbroken `In1.Cu` GND), `0.210 mm W`, `0.127 mm` gap, **`0.000 mm` trunk skew**, **`0.100 mm` MCU skew**.
- **Bypass Placement & CPL:** `U3`/`U4` decouplers `1.90–3.49 mm` pad-to-cap-center; `mouse_pcb_cpl.csv` = **73 rows** (`J3/J4/H1–H4` excluded); `mouse_side_pcb_cpl.csv` = **3 rows**; `bom.csv` = **31 lines**.
- Detailed audits: [schematic_review.md](schematic_review.md), [pcb_review.md](pcb_review.md).

### 2.3 Final 3D ECAD–MCAD Integration (`#56`)
- **`CAD/mouse_integrated_ecad_mcad.sc`:** `18,330,767 B`, **15 mechanical + 817 ECAD world bodies = 832 total** (`Z_sc = Z_step + 5.00 mm`).
- **Mechanical-vs-ECAD Interference (`ecad_mcad_interference.json`):** **`count: 0`, `pairs_not_checked: 0`, `unchecked: []`, `passed: true`** (2 declared intentional exclusions: `scroll_wheel ↔ CEN98_11mm` / `(2)` hex shaft engagement).
- **Clearance Probe (`ecad_mcad_clearance.json`):** **`0` unintended overlaps**. Chamfered `mouse_side_pcb` clears `upper_shell` cleanly.
- **Visual Audit:** `Renders/09_ecad_mcad_pcb_integration.png` inspected — all parts aligned, clean chamfer clearance, clear optical aperture, unobstructed battery keep-out.
- **Honest Caveat:** Full `832×832` all-pairs run exceeded its 240s budget on internal ECAD-vs-ECAD pairs (`4,006` unchecked, `0` unintended overlaps found); internal KiCad stand-in STEP overlaps (`CEN98_11mm` / `PMW3360` lens vs PCB inside `KiCad_Main_PCB`) are recorded honestly.

---

## 3. Remaining External / Physical Gates Before Production
1. **Physical 3D print & mechanical fit** (seam lip, heat-set insert pull-out, `btn_left/right` flex feel, `btn_side_*` actuation, `scroll_wheel` press-fit & encoder detents, tolerance stack-up).
2. **PixArt `PMW3360` / `LM19-LSI` physical verification** (official DXF land-pattern, pin-1-to-optical-axis offset, `R9 = 15 Ω` LED drive, real-world lift-off distance).
3. **JLCPCB pre-order checks** (Impedance Calculator re-check on `JLC04161H-7628`, `[VERIFY STOCK]` LCSC parts, bare-board DFM sign-off).
4. **Firmware & electrical bench bring-up** (write/compile/flash `Pico SDK + TinyUSB` or `QMK` firmware, USB enumeration & suspend current `≤2.5 mA`, `pid.codes` VID/PID allocation, `PMW3360` SROM licensing, ESD/thermal bench check).
