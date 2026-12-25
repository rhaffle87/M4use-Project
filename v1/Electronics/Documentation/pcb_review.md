# PCB Review — Main 4L & Companion Side 2L Boards (V1 Post-Remediation)

**Project:** OpenSource-Mouse V1 (`mouse_electronics.kicad_pcb` + `mouse_side_pcb.kicad_pcb`)  
**Reviewer:** `@helium-reviewer` (Independent Stage E2/E3 Audit)  
**Date:** 2026-12-23  
**Status:** **Digital V1 PCB Gates PASS** — *Physical fabrication/impedance/sample verification still required before volume production.*

> [!NOTE]
> Re-audited independently via `kicad-cli 10.0.9` and Python `pcbnew` after P1 electrical remediations (`#55`) and M-Fix 2 ECAD–MCAD integration (`#56`). `Revision_V2/` is tracked separately outside this V1 audit.

---

## 1. Independent DRC & Rule Audit (`kicad-cli 10.0.9`)

Both `.kicad_pro` files were verified directly: **`ignored: []`** (all 5 previously ignored routing-DRC categories — `missing_courtyard`, `track_not_centered_on_via`, `tuning_profile_track_geometries`, `footprint_filters_mismatch`, `footprint_type_mismatch` — are **re-enabled and enforced**).

| Board | Stack-Up / Size | DRC Errors | DRC Warnings | Unconnected | Schematic Parity |
|---|---|---:|---:|---:|---|
| **`mouse_electronics.kicad_pcb`** | 4L `JLC04161H-7628`, `46.0×88.0 mm` | **`0`** | `3` *(minor)* | **`0`** | `19` *(all intentional NC pins)* |
| **`mouse_side_pcb.kicad_pcb`** | 2L `1.6 mm`, `28.0×12.0 mm` (`6.0×3.2 mm` chamfer) | **`0`** | **`0`** | **`0`** | **`0`** |

The **3 minor main-board warnings** are cosmetic only:
1. `lib_footprint_mismatch` on `J1` (`USB_C_Receptacle_HRO_TYPE-C-31-M-12`, silk-stripped copy vs stock library).
2. `2× silk_overlap` (silkscreen clearance).

Configured project rules verified in `.kicad_pro`:
- **Main 4L:** `min_clearance = 0.10 mm`, `min_track_width = 0.10 mm`, `min_via_diameter = 0.45 mm`, `min_through_hole_diameter = 0.20 mm`; netclasses `Default (0.127/0.10)`, `Power (0.30/0.10)`, `SPI (0.127/0.10)`, `USB_Diff (0.21/0.127, gap 0.127)`.
- **Side 2L:** `min_clearance = 0.127 mm`, `min_track_width = 0.127 mm`, `min_via_diameter = 0.50 mm`, `min_through_hole_diameter = 0.25 mm`.

---

## 2. Bypass Capacitor Placement (Independently Measured via `pcbnew`)

Measured from regulator/cluster pad center to capacitor origin:

| Rail / Pin | Capacitor | Measured Distance (Pad→Cap Center) | Note |
|---|---|---:|---|
| `U3.1` (`VBUS` IN) | `C27` (`0.1 µF`) / `C26` (`4.7 µF`) | **`1.90 mm` / `2.73 mm`** | Both `≤ 3.0 mm` (`4.8 µF ≤ 10 µF` USB limit) |
| `U3.5` (`VDD3V3` OUT) | `C31` (`0.1 µF`) / `C30` (`10 µF`) | **`1.93 mm` / `3.03 mm`** | Pad-to-pad `C30` is `2.62 mm` |
| `U4.1` (`VDD3V3` IN) | `C29` (`0.1 µF`) / `C3` (`10 µF`) | **`2.46 mm` / `3.49 mm`** | Pad-to-pad `C3` is `2.94 mm` |
| `U4.5` (`VDD1V9` OUT) | `C33` (`0.1 µF`) / `C32` (`10 µF`) | **`2.05 mm` / `2.97 mm`** | Both `≤ 3.0 mm` |
| `U1` `DVDD` / `U5.4` | `C10/C11/C12`, `C16` | `2.63–3.37 mm`, `2.06 mm` | Per `#55`; `battery_keepout_violations: []` |

---

## 3. USB 2.0 90 Ω Differential Pair Verification (`pcbnew`)

All USB differential segments reside strictly on **`F.Cu`** (**`0` vias**, unbroken `In1.Cu` GND reference plane underneath):

| Segment Net | Length (mm) | Trace Width (mm) | Skew |
|---|---:|---:|---|
| `USB_DP` / `USB_DM` (trunk) | **`80.1525` / `80.1525`** | `0.210` / `0.210` | **`0.000 mm`** *(exact match!)* |
| `USB_DP_MCU` / `USB_DM_MCU` | **`4.3525` / `4.4525`** | `0.210` / `0.210` | **`0.100 mm`** |
| `USB_DP_CONN` / `USB_DM_CONN` | `6.1075` / `6.5725` | `0.150` / `0.150, 0.105` | `0.465 mm` *(connector fanout neckdown)* |

- Redundant `0.0005 mm` MCU stubs are removed.
- Trunk + MCU (`B-row`) skew is **`0.100 mm`** (`≤ 0.25 mm` design target). Connector-side total skew is well inside USB 2.0 Full Speed (`12 Mbps`) tolerance.
- **Note:** Confirm exact `0.210 mm W / 0.127 mm S` controlled-impedance values in the **JLCPCB Impedance Calculator** for `JLC04161H-7628` before ordering production impedance-controlled boards.

---

## 4. ECAD–MCAD 3D Fit & Side-PCB Chamfer Resolution

- **Main 4L PCB (`mouse_pcb.step`) & Side 2L PCB (`mouse_side_pcb.step`):** Integrated at exact `Z_sc = Z_step + 5.00 mm` (substrate `Z = [5.000, 6.521]`, lens bottom `Z = 2.406 mm` vs `2.400 mm` nominal) and vertical side transform `[-19.65, 2.00, 21.50]`.
- The previous `1.158 mm³` `upper_shell ↔ mouse_side_pcb_PCB` collision is **resolved** by the **`6.0 × 3.2 mm` front-top corner chamfer** on `mouse_side_pcb`.
- `CAD/validation_data/ecad_mcad_interference.json`: **`count: 0`, `pairs_not_checked: 0`, `unchecked: []`, `passed: true`** across **15 mechanical × 817 ECAD world bodies** (2 intentional exclusions declared: `scroll_wheel ↔ CEN98_11mm` and `CEN98_11mm (2)` `1.74 mm` hex-shaft engagement).
- Visual audit of `Renders/09_ecad_mcad_pcb_integration.png` confirms clean seating, clear chamfer clearance, unobstructed optical window, and proper alignment of `USB-C`, switches, encoder, wheel, and battery keep-out.

---

## 5. Fabrication Package Verification

- **Gerber ZIPs:** `mouse_pcb_jlcpcb_gerbers.zip` (`193,275 B`, 4L + masks/paste/silk/Edge.Cuts + Excellon PTH/NPTH `.drl` + `gbrjob`), `mouse_side_pcb_jlcpcb_gerbers.zip` (`15,757 B`, 2L + drills).
- **CPL CSVs:** `mouse_pcb_cpl.csv` = **73 populated rows** (`J3`, `J4`, `H1–H4` excluded); `mouse_side_pcb_cpl.csv` = **3 rows**.
- **External / Unverified:** Manufacturer DFM review, physical PCB impedance coupon/TDR, `PMW3360` physical footprint fit, QFN soldering/voiding, and electrical bench testing have **not** been performed.
