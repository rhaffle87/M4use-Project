# Engineering Validation Report — OpenSource-Mouse

> **Historical baseline, not current acceptance.** The [current validation report](design_validation.md) supersedes any zero-interference or warning-free interpretation: the strict shell/side-button check fails, 12 CAD timeline warning flags remain in each reopened file, and integrated promotion/release are on HOLD. Original measurements and verdicts below are retained as historical evidence.

**Project:** OpenSource-Mouse (SolidCraft v0.68.0 Parametric Master Baseline)  
**Auditor:** `@helium-reviewer` (Stage 2 Independent CAD, DFM & Visual Audit)  
**Original Mechanical CAD Audit Date:** 2026-12-20  
**Electronics Handoff Addendum Date:** 2026-12-22 (Section 9)  
**Overall CAD Gate Status:** **ORIGINAL MECHANICAL SCOPE PASS; INTEGRATED ECAD–MCAD SCOPE FAIL** — *The completed 15-body ECAD check found one unintended lower-chassis/copper overlap (2.5175 mm3). Physical print and electrical bench testing are not performed; thickness/DFM limitations are recorded in Sections 5, 8–9.*

---

## 1. Executive Summary

| Check Category | Target / Requirement | Measured CAD Result | Status |
|---|---|---|---|
| **Closed Manifold Bodies** | All bodies closed, single-shell | **27 / 27 closed**, `shells = 1`, `open_bodies_skipped = 0` | **PASS** |
| **Original Mechanical Interference Check** | 0 unintended overlaps in the original report | **`count: 0`**, `pairs_not_checked: 0`, `pairs_excluded: 0`, `unchecked: []`; separate ECAD report has exclusions | **PASS (original scope)** |
| **Integrated ECAD–MCAD Interference Check** | No unintended collisions | **FAIL: 1 overlap**, `lower_chassis` ↔ `mouse_electronics_copper (47)`, `2.5175 mm3`; completed 15-body scope with `0` unchecked pairs | **FAIL** |
| **Optical Sensor Z-Stack** | `LM19-LSI` bottom `Z = 2.40 mm` | `lens_lm19_lsi` `Z = [2.40, 5.00] mm` (**exact**) | **PASS** |
| **Assembly Joints** | Valid DOF, 0 conflicts | **7 joints** (6 rigid, 1 revolute `J_ScrollWheel_Spin`), 0 conflicts/errors/floating | **PASS** |
| **Timeline Integrity** | 0 failed features | **335 features**, **`0 errors`**, 12 benign intermediate-body warnings | **PASS** |
| **Parametric Rebuild** | Clean rebuild on param edits | `mouse_length=130 mm` (`0` failed), `shell_thickness=2.1 mm` (`0` failed), restored (`0` failed) | **PASS** |
| **CAD & Mfg Exports** | All 11 required files valid | 6 CAD + 5 Mfg files verified non-empty; STEP re-import & STL/3MF structure valid | **PASS** |
| **Visual Exterior Audit** | Symmetric, clean, zero poke-through | 8/8 PBR renders inspected (`01`–`08`); all #16 polish fixes verified | **PASS** |

---

## 2. Measured Assembly & Part Dimensions (`measure.json`)

- **SolidCraft User Parameters:** `74` parameters (`assembly_and_timeline.json`, `params_count: 74`).
- **Outer Shell Envelope (excluding thumb caps):** `66.28 mm (W) × 122.00 mm (L) × 41.04 mm (H)` (target: `66.0 × 122.0 × 41.0 mm`).
- **Overall Assembly Bounding Box (including thumb caps):** `X = [-33.53, 34.10]` (`67.63 W`), `Y = [-61.00, 61.00]` (`122.00 L`), `Z = [0.00, 41.04]` (`41.04 H`).
- **Total Assembly Volume (all 27 solids incl. electronics & battery keep-out):** `59,146.06 mm³` (`76.30 g` at default `1.29 g/cm³`).
- **Total Printable Plastic Volume (8 enclosure parts):** **`43,079.06 mm³`** → `53.42 g` (PLA `1.24`), `54.71 g` (PETG `1.27`), `44.80 g` (ABS `1.04`), `46.09 g` (ASA `1.07`).

| Body | Closed / Shells | Bounding Size `X × Y × Z` (mm) | Volume (`mm³`) | Key Coordinate Check |
|---|---:|---|---:|---|
| `lower_chassis` | `True` / `1` | `63.90 × 122.00 × 7.00` | `16,919.58` | `Z = [0.50, 7.50]` (`1.50` alignment lip) |
| `upper_shell` | `True` / `1` | `66.28 × 122.00 × 35.04` | `18,919.28` | `Z = [6.00, 41.04]` |
| `btn_left` | `True` / `1` | `24.05 × 50.20 × 18.53` | `2,303.98` | Split at `Y = 18.5 mm` |
| `btn_right` | `True` / `1` | `25.21 × 50.20 × 17.58` | `2,049.86` | Split at `Y = 18.5 mm` |
| `btn_side_back` | `True` / `1` | `8.73 × 13.40 × 6.20` | `335.80` | `X = [-33.53, -24.80]`; historical CAD reference to FP `-24.70` |
| `btn_side_fwd` | `True` / `1` | `6.44 × 13.00 × 5.10` | `289.62` | `X = [-31.24, -24.80]`; see integrated near-gap result in Section 3 |
| `scroll_wheel` | `True` / `1` | `15.70 × 24.00 × 24.00` | `1,994.72` | `Y = [18.00, 42.00]`, `Z = [5.60, 29.60]` |
| `scroll_cradle` | `True` / `1` | `5.80 × 18.50 × 13.65` | `266.23` | Right pivot over `switch_middle` |
| `pcb_main` | `True` / `1` | `46.00 × 88.00 × 1.60` | `5,401.4` | `Z = [5.00, 6.60]` |
| `sensor_pmw3360` | `True` / `1` | `10.90 × 16.20 × 5.00` | `882.9` | Centered `(0, 0)`, `Z = [6.60, 11.60]` |
| `lens_lm19_lsi` | `True` / `1` | `10.90 × 16.20 × 2.60` | `459.1` | Centered `(0, 0)`, **`Z = [2.40, 5.00]`** |
| `switch_left` / `right` | `True` / `1` | `5.80 × 12.80 × 7.35` (ea.) | `487.3` (ea.) | Plunger FP `Z = 13.95` |
| `scroll_encoder` | `True` / `1` | `4.00 × 12.00 × 15.00` | `708.8` | `X = -7.20`, shaft `Z = 17.60` |
| `switch_middle` | `True` / `1` | `6.20 × 6.20 × 7.30` | `255.5` | `X = +8.50, Y = +30.00`, FP `Z = 13.90` |
| `mcu_rp2040` | `True` / `1` | `7.00 × 7.00 × 0.90` | `44.1` | Future `nRF52840` footprint parity |
| `usb_c_port` | `True` / `1` | `8.94 × 7.35 × 3.16` | `140.7` | Front face `Y = +57.50`, `Z = [6.60, 9.76]` |
| `pcb_side_carrier` | `True` / `1` | `1.60 × 28.00 × 12.00` | `537.6` | Vertical sub-PCB @ `X = -20.40` |
| `switch_side_back` / `fwd` | `True` / `1` | `3.50 × 8.60 × 4.80` (ea.) | `125.6` (ea.) | Plunger tips `X = -24.70` |
| `battery_keepout` | `True` / `1` | `24.00 × 37.00 × 6.50` | `5,772.0` | `Y = [-46.50, -9.50]`, `Z = [9.00, 15.50]` |
| `skate_*` (6 pcs) | `True` / `1` | Nominal footprints | `639.1` total | **Measured `Z = 0.78 mm`** *(0.02 mm glue clearance vs 0.80 mm spec)* |

---

## 3. Interference & Moving-Part Clearance Results

- **Full-Assembly Interference Check (`interference.json`):**
  - Bodies checked: `27` | Candidate pairs: `61` | Cleared: `38` | Intersected (zero-overlap verified): `23` | Below threshold: `1` | Excluded: `0` | **Interferences: `0`** (`unchecked: []`, `budget_exceeded: false`).
- **Moving-Part Clearance (`clearance_moving_parts.json`):**
  - 5 moving bodies tested, **`overlaps: []`**, `unchecked_count: 0`, `near: []`.
- **Switch Travel & Integrated Clearance:**
  - `switch_left`/`right` FP `Z = 13.95` → `btn_left`/`right` actuator stems clear `SB_FL/FR` boss tops (`Z = 11.60`) cleanly across `0.60 mm` travel.
  - Integrated ECAD–MCAD clearance (`CAD/validation_data/ecad_mcad_clearance.json`): `overlaps: []`; nearest reported gaps include `btn_side_fwd` / `D2LS-21 (2)` at approximately **`0.055 mm`** and `scroll_cradle` / `CMI627301D07 (2)` at approximately **`0.0442 mm`**. These are measured near gaps, not a `0.10 mm` preload specification.
  - `scroll_wheel` (`X = [-9.00, 6.70]` incl. axle, `Y = [18.00, 42.00]`, `Z = [5.60, 29.60]`) clears interior floor (`Z = 2.50`) by **`3.10 mm`**.

---

## 4. Hole Alignment & Fastener Verification (`holes.json`)

| Part | Hole Group | Qty | Dia (`mm`) | Depth (`mm`) | Coordinates `(X, Y, Z)` | Mating Match |
|---|---|---:|---:|---:|---|---|
| `lower_chassis` | Chassis through + `90° Ø4.2` csk | 4 | `2.30` | `5.50` (thru) | `(±18.5, -40.0, 0.5)`, `(±20.0, 48.0, 0.5)` | **Exact `0.000 mm` concentric** with `upper_shell` inserts |
| `upper_shell` | Heat-set insert blind pilot | 4 | `3.20` | `4.80` | `(±18.5, -40.0, 6.0)`, `(±20.0, 48.0, 6.0)` | M2 × 4 mm brass insert + `0.80 mm` relief |
| `lower_chassis` | PCB standoff blind pilot | 4 | `1.75` | `2.80` | `(±19.5, -26.5, 5.0)`, `(±19.5, 23.5, 5.0)` | **Exact `0.000 mm` concentric** with `pcb_main` holes |
| `pcb_main` | Mounting through-hole | 4 | `2.30` | `1.60` (thru) | `(±19.5, -26.5, 6.6)`, `(±19.5, 23.5, 6.6)` | M2 × 4 mm pan-head |
| `upper_shell` | Main button anchor pilot | 2 | `1.75` | `3.80` | `(±13.5, 13.0, 23.6)` | Secures `btn_left` / `btn_right` rear tabs |

*All holes report `off_normal: false`, `normal_deviation_deg: 0.0`, `unchecked: []`.*

---

## 5. Wall Thickness, DFM & Honest Ray-Probe Caveats (`thickness.json`, `step_reimport_and_thickness.json`)

The nominal shell wall thickness is **`1.90 mm`** (`base_wall_thickness = 2.00 mm`, `1.70 mm` beneath `0.30 mm` skate recesses). This is a design parameter, not a complete measured-wall guarantee. The automated SolidCraft ray-probe reports sampled only a small fraction of candidate points and left many points unmeasured. The recorded below-minimum samples include edge/step or corner-grazing results, but they must not be dismissed as non-blocking without a focused geometric inspection and physical print test:

- `lower_chassis`: `min = 0.300 mm` at `(6.0, -4.0, 0.5)` — vertical step face of the `0.30 mm` deep `skate_sensor` pocket (not a floor through-wall; pocket floor itself is `1.70 mm`).
- `upper_shell`: native `.sc` check sampled `1.462 mm` at `(27.36, 46.8, 11.6)` (skirt transition at `S10`); re-imported STEP check sampled `0.200 mm` at `(-28.74, 18.7, 14.5)` and reported `11` samples below its `1.8 mm` threshold with `6,446` points unmeasured. The coordinate is a suspected edge ray hit, not proof that the wall is acceptable.
- `btn_right`: `1.742 mm` at `(31.57, 19.3, 12.8)` (outer tapered split corner; `btn_left` sampled `2.470 mm`). The STEP re-import reports additional below-minimum samples for both buttons and `btn_side_back`/`btn_side_fwd`; see the source JSON for counts.
- `scroll_cradle`: `0.188 mm` at `(6.8, 27.8, 15.8)` (suspected corner-edge ray hit; the STEP report records `48` samples below its `1.2 mm` threshold).
- `scroll_wheel`: `0.600 mm` (hub/spoke fillet edge ray; the STEP report records `371` samples below its `1.2 mm` threshold).
- `skate_*` (`0.78 mm`), `mcu_rp2040` (`0.90 mm`), `pcb_main` (`1.60 mm`), `pcb_side_carrier` (`1.60 mm`), and switch/port bodies (`0.50–0.90 mm` plungers/tabs) are expected sub-1.8 mm hardware dimensions.
- **Note on `mouse_upper_shell.stl` export orientation:** `body.print_face` was set to `F147:start`, causing the standalone STL to export vertically (`Z: -119.80..2.20 mm`). Makers must lay `upper_shell` flat on the `Z = 6.00 mm` split seam in their slicer (flagged in [manufacturing_guide.md](file:///e:/Projects/3d-mouse/OpenSource-Mouse/Documentation/manufacturing_guide.md)).
- **Note on timeline warnings:** `assembly_and_timeline.json` records `335` features, **`0 errors`**, and **`12` intermediate warnings** caused by temporary helper bodies (`_us_int`, `_bl_int`, `_br_int`) prior to boolean skin-clipping and monolithic fusion into final closed single-shell bodies.

---

## 6. Parametric Rebuild Test (`parametric_rebuild.json`)

| Test Case | Applied Change | Failed Features | Errors | Measured Response |
|---|---|---:|---:|---|
| Baseline | Defaults (`122 mm`, `1.9 mm`) | `0` | `[]` | Total volume `59,146.06 mm³` |
| Stretch test | `mouse_length = 130 mm` | **`0`** | `[]` | `upper_shell` Y bbox updated cleanly to **`[-65.00, +65.00]`**; vol `61,761.12 mm³` |
| Wall test | `shell_thickness = 2.1 mm` | **`0`** | `[]` | `upper_shell` vol increased `18,919.28 → 20,402.49 mm³`; total `61,162.44 mm³` |
| Restore | Defaults restored | **`0`** | `[]` | Clean rebuild |

---

## 7. Export File Verification & Visual Inspection Summary

### 7.1 Independently Verified Export Manifest

| Directory | File | Size (Bytes) | Independent Verification |
|---|---|---:|---|
| `CAD\` | `mouse_master.sc` | `9,647,826` | Native parametric source (74 params, 335 features) |
| `CAD\` | `mouse_assembly.step` | `4,537,145` | Non-empty full assembly STEP |
| `CAD\` | `mouse_upper_shell.step` | `2,214,032` | Re-import: 1 closed solid, `18,919.3 mm³` |
| `CAD\` | `mouse_lower_chassis.step` | `663,430` | Re-import: 1 closed solid, `16,919.6 mm³` |
| `CAD\` | `mouse_buttons.step` | `957,743` | Re-import: 4 closed solids, `4,979.3 mm³` |
| `CAD\` | `mouse_scroll_wheel.step` | `277,096` | Re-import: 2 closed solids, `2,260.9 mm³` |
| `Manufacturing\` | `mouse_upper_shell.stl` | `12,643,484` | Valid binary STL (`252,868` tris, exact byte match) |
| `Manufacturing\` | `mouse_lower_chassis.stl` | `1,370,284` | Valid binary STL (`27,404` tris, exact byte match) |
| `Manufacturing\` | `mouse_buttons.stl` | `2,514,284` | Valid binary STL (`50,284` tris, exact byte match) |
| `Manufacturing\` | `mouse_scroll_wheel.stl` | `3,136,384` | Valid binary STL (`62,726` tris, exact byte match) |
| `Manufacturing\` | `mouse_parts.3mf` | `5,836,448` | Valid 3MF ZIP (`3D/3dmodel.model`, 8 named objects) |

### 7.2 Visual Render Inspection (`01`–`08`)
- `01_front_perspective.png` — Sleek ergonomic right-handed palm/claw profile, zero boss/stem poke-throughs, crisp bevelled bronze side buttons, clean USB-C nose aperture.
- `02_top_view.png` — Symmetric `Y = 18.5 mm` transverse button split, centered ribbed scroll wheel, clean palm taper. *(Minor visual observation: a thin green sliver of `pcb_main` is faintly visible straight down inside the right `0.80 mm` button-to-bezel gap; purely line-of-sight, zero interference—matte-black PCB soldermask hides it in production.)*
- `03_side_view.png` — Smooth thumb-wall contour, contoured side buttons protruding cleanly, uniform flat bottom seam.
- `04_bottom_view.png` — All 6 PTFE skates recessed cleanly, matching rounded-rect `skate_sensor` ring clears aperture uniformly, all 4 countersunk chassis screws fully exposed.
- `05_exploded_assembly.png` / `06_internal_layout.png` / `07_sensor_and_scroll_detail.png` / `08_mounting_details.png` — Clean internal packaging, T-notched PCB with clear sensor/wheel slots, vertical side sub-PCB & `D2LS-21` alignment, battery keep-out clearance, continuous reinforcement ribs, and 4 aligned standoffs/bosses.

---

## 8. What Was and Was Not Validated

**Validated within the original digital CAD scope:**
- Full bottom-up coordinate stack-up, optical `2.40 mm` Z-height, switch FP/OP & digital clearances, encoder shaft alignment, and future `602035` LiPo keep-out envelope.
- The original mechanical report records zero interferences across its checked 27 closed single-shell bodies, zero assembly joint conflicts, and exact concentricity of all 10 fastener/pilot holes.
- Parametric rebuild stability (`mouse_length` & `shell_thickness`), monolithic STEP re-imports, binary STL/3MF structural integrity, and visual audit of all 8 raytraced studio renders.
- **Not established by those checks:** complete minimum wall thickness, complete DFM overhang coverage, or collision-free integrated ECAD–MCAD geometry. See Sections 5 and 9.

**NOT Validated in the Original 2026-12-20 Mechanical CAD Scope:**
- **No physical 3D print test** was performed (real-world FDM warping, seam snap feel, button spring/flex stiffness, acoustic signature, hex shaft press-fit force, and heat-set insert pull-out strength remain untested).
- **No electrical bench test** was performed in that mechanical CAD audit. Section 9 records the fresh KiCad DRC rechecks performed on 2026-12-22. Physical cavity fit, SPI signal integrity, USB-C ESD/CC implementation, firmware polling, and real-world optical lift-off distance remain to be verified on physical hardware.
- **No fatigue, drop, or long-term creep testing** of `btn_left`/`btn_right` flex arms or `scroll_cradle` pivot has been conducted.

---

## 9. Electronics Handoff Addendum — 2026-12-22

This addendum corrects the electronics status without changing the original mechanical CAD validation scope or date above.

- **Routed designs and BOM:** `Electronics/KiCad/mouse_electronics.kicad_pcb` and `Electronics/KiCad/side_pcb/mouse_side_pcb.kicad_pcb`; `Electronics/BOM/bom.csv` lists 4-pin JST SH `SM04B-SRSS-TB` connectors at `J2` (line 14) and `SIDE:J1` (line 32).
- **Fresh DRC rechecks:** KiCad **10.0.9** reports dated **2026-12-22**, `Electronics/Validation/drc_report_recheck_main.json` for `mouse_electronics.kicad_pcb` and `Electronics/Validation/side_pcb_drc_report_recheck.json` for `mouse_side_pcb.kicad_pcb`, each reporting `violations: []` and `unconnected_items: []`. Both reports exclude five checks (`missing_courtyard`, `track_not_centered_on_via`, `tuning_profile_track_geometries`, `footprint_filters_mismatch`, and `footprint_type_mismatch`); this is not a complete design-rule or manufacturer validation.
- **Archived schematic ERC:** `Electronics/Validation/erc_report.json` contains **155 warnings** across 8 sheets and `side_pcb_erc_report.json` contains **10 warnings** across 1 sheet; all are marked `warning`, not errors. These reports also exclude four check categories. They are not clean ERC reports, and library/symbol consistency still needs review.
- **Completed integrated ECAD–MCAD check:** `CAD/validation_data/ecad_mcad_interference_full_mechanical.json` checks all **15 mechanical bodies** against **814 ECAD/other bodies** (1,518 candidate pairs), with `pairs_not_checked: 0`, `unchecked: []`, and `budget_exceeded: false`. It found **one unintended overlap**: `lower_chassis` ↔ `mouse_electronics_copper (47)`, **2.5175055 mm3**, with the collision bounding box at `X = [-22.25, 22.25]`, `Y = [-29.25, 26.25]`, `Z = [4.965, 5.000] mm`. This supersedes the older major-body report, which excluded 694 copper/pad/via slivers.
- **Earlier clearance limitation:** `ecad_mcad_clearance.json` covers only 9 mechanical bodies and excludes the two skate bodies. Its near gaps include `btn_side_fwd` / `D2LS-21 (2)` at approximately **0.055 mm** and `scroll_cradle` / `CMI627301D07 (2)` at approximately **0.0442 mm**; these are approximate measured gaps, not a `0.10 mm` preload requirement. The expected `Renders/09_ecad_mcad_pcb_integration.png` remains absent.
- **Fabrication file verification:** `Electronics/Manufacturing/scripts/regenerate_fabrication.py --verify-only` passed on 2026-12-22. It verified both PCB sources against the fresh DRC reports, exact Gerber/drill/ZIP membership, ZIP CRCs and byte-identical contents, drill counts, CPL files, PDF structure, and unchanged PCB/STEP/manifest SHA-256 hashes. Main board: 11 Gerbers, 169 PTH and 6 NPTH hits, 14 ZIP entries. Side board: 9 Gerbers, 8 PTH and 4 NPTH hits, 12 ZIP entries. This is file integrity only, not manufacturer approval.
- **Failed all-body ECAD re-check:** `CAD/validation_data/ecad_mcad_interference_all_bodies_timeout_2026-12-22.json` records an actual 829-body `inspect.interference` run. It checked 829 bodies but left **3,894 pairs unchecked** after the 240 s budget (`budget_exceeded: true`). Its `count: 0` is therefore **not a clearance result**. The raw report and SHA-256 are preserved beside the summary.
- **Source traceability:** `CAD/validation_data/validation_manifest_2026-12-22.json` records hashes and byte sizes for the integrated assembly, both PCB sources, both STEP files, and the component manifest.
- **Remaining validation limit:** Digital PCB DRC, fabrication file checks, and the limited ECAD–MCAD reports are not complete physical fit verification, manufacturer approval, or an electrical bench test. Complete ECAD–MCAD coverage, focused thickness inspection, and the missing integration render remain open. No physical print test or electrical bench test has been performed.
