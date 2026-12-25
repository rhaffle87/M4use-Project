# Schematic Review — Main & Companion Side PCBs (V1 Post-Remediation)

**Project:** OpenSource-Mouse V1 (`mouse_electronics` 4L + `mouse_side_pcb` 2L)  
**Reviewer:** `@helium-reviewer` (Independent Stage E2/E3 Audit)  
**Date:** 2026-12-23  
**Status:** **Digital V1 Gates PASS** — *Physical bench & manufacturer approval still required (see Section 4).*

> [!NOTE]
> This review supersedes the Dec 22 pre-remediation findings after all P1 electrical remediations (`#55`) were completed and independently re-verified via `kicad-cli 10.0.9`. Active `Revision_V2/` work is tracked separately outside this V1 audit.

---

## 1. Independent ERC & Parity Results (`kicad-cli 10.0.9`)

Re-run independently on disk with `--severity-all`:

| Board | ERC Errors | ERC Warnings | Ignored Rule Categories | Connected-Net Regression vs Baseline |
|---|---:|---:|---:|---|
| **`mouse_electronics.kicad_sch`** (root + 7 sheets) | **`0`** | **`0`** | **`0`** | **`0` diffs** across all `274` main connected `(ref, pin)` nodes |
| **`mouse_side_pcb.kicad_sch`** (companion 2L) | **`0`** | **`0`** | **`0`** | **`0` diffs** across all `9` side connected `(ref, pin)` nodes |

- All 24 custom symbols (including embedded `W25Q16JVUXIQ` with Pin 9 EP) were reconciled cleanly into `Mouse_Custom.kicad_sym`, resolving the previous **154 main / 10 side `lib_symbol_mismatch` warnings** and **1 `lib_symbol_issues` warning** down to **0 errors and 0 warnings**.
- Critical nets preserved verbatim: `U4.3 (EN)` → `VDD3V3`, `U2.9 (EP)` → `GND`, `J2.MP` → `GND`, `SIDE:J1.MP` → `GND`.

---

## 2. BOM, DNP & Schematic/PCB Metadata Parity

- **Main PCB (`mouse_electronics`):** `kicad-cli pcb drc --schematic-parity` reports **19 `net_conflict` entries** — independently verified via Python inspection to be **100% intentional `unconnected-()` NC pins** (`J1.SBU1/SBU2`, `U1.GPIO21–25/27–29`, `U3.NC`, `U4.NC`, `U5.NC1/NC2/NC6/NC14/NC16`, `SW1.NC`, `SW2.NC`). **`0` footprint-ID, MPN, BOM, or DNP mismatches remain.**
- **Side PCB (`mouse_side_pcb`):** **`0` schematic parity findings.**
- **DNP & CPL Consistency:** `J3` (SWD pads) and `J4` (wireless expansion pads) are marked `DNP=Yes` in `Electronics/BOM/bom.csv` (31 lines) and excluded from assembly CPL. `H1–H4` mounting holes are excluded from BOM and CPL. Independent CSV check confirmed **`mouse_pcb_cpl.csv` = 73 rows** (`J3/J4/H1–H4` absent) and **`mouse_side_pcb_cpl.csv` = 3 rows** (`J1` bottom `+X`, `SW1/SW2` top `-X`).

---

## 3. Circuit Architecture Check (Verified vs Assumed)

- **USB-C Front End (`01_USB_C`):** `TYPE-C-31-M-12`, two separate `5.1 kΩ` 1% Rd pull-downs on `CC1`/`CC2`, `USBLC6-2SC6` ESD array right at connector, `500 mA` resettable PPTC `F1`, `0 Ω` shield-to-GND tie (`R1`). `[VERIFIED]`
- **Power Regulation (`06_Power_Management`):** `VBUS` capped at **`4.8 µF`** (`C26 = 4.7 µF + C27 = 0.1 µF ≤ 10 µF` USB 2.0 inrush ceiling) → `U3 AP2112K-3.3` (`VDD3V3`) → `U4 TLV75519PDBVR` (`VDD1V9 = 1.90 V`). Calculated worst-case draw `98.0 mA` (`bMaxPower = 100` → `200 mA`), `U3` max `T_J ≈ 76.0 °C`, `U4` max `T_J ≈ 47.4 °C`. `[VERIFIED datasheet / DERIVED thermal]`
- **MCU (`02_MCU`):** `RP2040` QFN-56, `W25Q16JVUXIQ` QSPI flash, `12 MHz` `ABM8-272-T3` crystal (`2× 15 pF` + `1 kΩ` `XOUT` damping), `27 Ω` USB series termination, `TESTEN` grounded, `DVDD` decoupled. `[VERIFIED]`
- **Optical Sensor (`03_Optical_Sensor`):** `PMW3360DM-T2QU` (`VDD = 1.9 V`, `VDDIO = 3.3 V`, `VDDPIX` decoupled locally, `SPI0 ≤ 2 MHz`). **`R9 = 15 Ω` on `LED_P` remains `[ASSUMED]`** pending PixArt official PDF / physical bench verification.
- **Switches & Scroll (`04_Mouse_Buttons`, `05_Scroll_Encoder`):** Omron `D2FC-F-7N` L/R, Kailh `CMI627301D07` middle, Kailh/TTC `11 mm` encoder, 2× Omron `D2LS-21` on `mouse_side_pcb` via 4-pin JST-SH (`SM04B-SRSS-TB`).

---

## 4. Open External / Non-Digital Items (Not Waived)

1. **`PMW3360DM-T2QU` + `LM19-LSI` physical verification `[ASSUMED]`:** Confirm exact staggered DIP land-pattern, pin-1-to-optical-axis offset, and `R9 = 15 Ω` IR LED drive against a physical sample and official PixArt DXF/datasheet before volume ordering.
2. **Stand-in 3D models:** `J1` (`TYPE-C-31-M-12`) and `SW4`/`SW5` (`TS-1187A`) use envelope-matched KiCad 10 stock STEPs (`USB4105`/`SKQG`) for 3D STEP/renders only; electrical footprints/pads are unchanged.
3. **Sourcing & Firmware:** Confirm `[VERIFY STOCK]` LCSC stock/pricing at checkout. Firmware remains specification-only (`Electronics/Firmware/`); USB VID/PID allocation (`pid.codes`) and `PMW3360` SROM blob licensing must be resolved prior to public firmware release.
4. **No physical bench test performed:** Power-on, USB enumeration/suspend current, LDO thermals, ESD immunity, and optical tracking/LOD remain untested.
