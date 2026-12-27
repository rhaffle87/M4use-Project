# V2 Schematic Review — Split-Arc Nocturne (`mouse_v2_electronics`)

**Status:** **Digital ERC PASS (`0` errors, `0` warnings, `ignored: []`) across all 3 boards**  
**KiCad Version:** `10.0.9`  
**Boards Reviewed:**
- Main 4-layer PCB: `v2/Electronics/KiCad/mouse_v2_electronics.kicad_sch` + 7 hierarchical sheets (`01_USB_C` .. `07_Programming_Debug`)
- Left Side 2-layer PCB: `v2/Electronics/KiCad/side_left/mouse_v2_side_left.kicad_sch`
- Right Side 2-layer PCB: `v2/Electronics/KiCad/side_right/mouse_v2_side_right.kicad_sch`

---

## 1. ERC Verification Summary

| Board | ERC Report | Errors | Warnings | Ignored Checks |
|---|---|---:|---:|---|
| Main 4L (`mouse_v2_electronics`) | `v2/Electronics/Validation/erc_report.json` | **`0`** | **`0`** | **`[]` (none)** |
| Left Side 2L (`mouse_v2_side_left`) | `v2/Electronics/Validation/side_left_erc_report.json` | **`0`** | **`0`** | **`[]` (none)** |
| Right Side 2L (`mouse_v2_side_right`) | `v2/Electronics/Validation/side_right_erc_report.json` | **`0`** | **`0`** | **`[]` (none)** |

---

## 2. Critical Circuit & Stage V2-1 Spec Checks

| Block | Key Part / Value | Verification Status |
|---|---|---|
| **MCU & 2.4 GHz / BLE Radio** | `Raytac MDBT50Q-1MV2` (`nRF52840`) | Verified (`02_MCU_RF`); `32.768 kHz` LF XTAL fitted; internal DC/DC LC; SWD on `J_SWD` (DNP). |
| **Optical Sensor** | `PMW3360DM-T2QU` + `LM19-LSI` (`PAW3395` Rev 2B path) | Verified (`03_Optical_Sensor`); `VDD = 1.9 V` switchable (`TLV75519PDBVR`), `VDDIO = 3.3 V`. `[ASSUMED]` `R9 = 15 Ω` LED drive & official PixArt DXF dry-fit remain physical gates. |
| **USB-C Front End** | `HRO TYPE-C-31-M-12` + `USBLC6-2SC6` (`D1`) | Verified (`01_USB_C`); dual `5.1 kΩ` CC1/CC2 pulldowns; ESD protection directly adjacent to connector; `VBUS` bulk cap **`4.8 µF ≤ 10 µF`**. |
| **Battery Charger & Safety** | TI `BQ24074RGTR` (`U2`) | Verified (`06_Power_Charger_LiPo`); `RISET = 5.90 kΩ` (`133.75–166.92 mA` corner, `150.85 mA` typ), `RILIM = 4.99 kΩ` (`USB500` `< 450 mA` min limit), `~CE` defaults HIGH (disabled) at reset. **Note:** `BQ24074` is a charger only, NOT a cell protector — requires a protected 1S LiPo pouch with real `103AT` NTC on `J_NTC`. |
| **Power Connectors** | `J_BAT` (`S2B-PH-SM4-TB`) + `J_NTC` (`SM02B-SRSS-TB`) | Dedicated 2-pin battery header (`BAT+`/`BAT-`) + separate 2-pin `103AT` NTC header (`TS`/`GND`). Polarity must be verified before attaching any cell. |
| **System & Sensor Rails** | `TPS63031DSKR` (`U3`, `3.3 V`) + `TLV75519PDBVR` (`U4`, `1.9 V`) | `VSYS` isolated from `nRF52840` `VDD`/GPIOs. `SENSOR_RAIL_EN` cuts `1.9 V` rail in deep sleep. |
| **Split-Arc RGB Lighting** | TI `LP5018RSMR` (`U6`) | Verified exact package **`VQFN-32-1EP_4x4mm_P0.4mm_EP2.8x2.8mm_ThermalVias`** (NOT VQFN-24). `RIREF = 14.7 kΩ` (`5.0 mA/ch`, `90 mA` max white). Drives 6 flank RGB LEDs (3L + 3R); **rear U-halo is unpowered/reserved**. Default state OFF. |
| **Side Daughterboards** | Mirrored 2L L/R (`2× Omron D2LS-21` + `SM04B-SRSS-TB`) | Pinout `1=GND, 2=REAR, 3=FRONT, 4=GND` matched on both main (`J_SIDE_L`/`J_SIDE_R`) and side boards. |
| **BOM Sync** | `v2/Electronics/BOM/bom.csv` (`3,322 B`, `40` lines) | SHA-256 `bba563ca99083f7bbaddbdf5d999e6bebf1c5407d1469f7387b2ec55c92d4639`. |

---

## 3. Open Physical / Supplier Gates (Not Verified by ERC)

1. Confirm `J1` (`TYPE-C-31-M-12`) stock/LCSC codes and exact manufacturer pinout at order checkout.
2. Verify `PMW3360DM-T2QU` + `LM19-LSI` physical footprint against official PixArt DXF and bench-test `R9 = 15 Ω`.
3. Verify `BQ24074` batteryless `USB Suspend` (`EN2=1, EN1=1`) behavior, `103AT` NTC fault trips, and thermal rise (`≤ 40 °C` target) on real hardware.
4. Verify `LP5018` LED forward voltage headroom (`V_f ≤ 2.8 V @ 5 mA`) on actual RGB LED parts.
