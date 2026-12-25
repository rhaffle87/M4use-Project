# V2 Electrical Architecture & PCB Layout Spec — Split-Arc Nocturne

**Project:** OpenSource-Mouse V2 (`mouse_v2_electronics` + mirrored `mouse_v2_side_left` & `mouse_v2_side_right`)  
**Author:** `@helium-research`  
**Date:** 2026-12-25  
**Status:** Frozen Candidate for `@helium-reviewer` Stage V2-1 Audit

---

## 1. System Block Diagram

```mermaid
flowchart LR
    USB["J1 USB-C (TYPE-C-31-M-12)<br/>2x 5.1k Rd on CC1/CC2"] --> ESD["D1 USBLC6-2SC6<br/>+ F1 500mA PPTC"]
    ESD --> CHG["U2 BQ24074RGTR<br/>Power-Path Charger"]
    BAT["J_BAT 1S Protected LiPo<br/>+ Real 103AT NTC (TS)"] <--> CHG
    CHG --> VSYS["VSYS (3.2-4.4V)"]
    VSYS --> BB["U3 TPS63031DSKR<br/>3.3V Buck-Boost"]
    BB --> VDD33["VDD3V3 (3.30V)"]
    VDD33 --> MCU["U1 MDBT50Q-1MV2<br/>nRF52840 + 32.768kHz"]
    VDD33 --> LDO["U4 TLV75519PDBVR<br/>Switchable 1.9V LDO"]
    LDO --> SENS["U5 PMW3360DM-T2QU<br/>VDD=1.9V, VDDIO=3.3V"]
    VDD33 --> RGB["U6 LP5018RSMR<br/>18ch I2C RGB Driver"]
    RGB --> LEDS["6x Flank RGB LEDs<br/>(3L + 3R; Rear Halo Unpowered)"]
    ESD -- "90Ω USB_Diff (F.Cu, 0 vias)" --> MCU
    MCU -- "SPI0 (<=2MHz)" --> SENS
    MCU -- "I2C0 (400kHz)" --> RGB
    MCU -- "J_WHEEL (5p JST-SH)" --> WHL["Elevated ENC1 + SW3"]
    MCU -- "J_SIDE_L / J_SIDE_R" --> SIDE["Mirrored Left/Right PCBs<br/>(2x D2LS-21 each)"]
```

---

## 2. Voltage Domains & Supply Rules

| Rail | Voltage | Source | Consumers | Design Rule |
|---|---:|---|---|---|
| `VBUS_RAW` / `VBUS` | `5.0 V` | `J1` → `F1` (`500 mA` PPTC) | `U2` (`BQ24074 IN`), `U1` (`VBUS` pin) | `4.7 µF + 0.1 µF` max on `VBUS` (`≤10 µF` USB ceiling) |
| `VBAT` | `3.0–4.2 V` | Protected `1S` LiPo (`J_BAT`) | `U2` (`BAT`), gated `BATTERY_ADC` divider | Protected cell + real `103AT` NTC mandatory |
| `VSYS` | `~3.2–4.4 V` | `U2` (`OUT` pins 10/11) | `U3` (`TPS63031` IN) ONLY | **Never tie `VSYS` to `nRF52840` `VDD` or GPIO!** |
| `VDD3V3` | **`3.30 V`** | `U3` (`TPS63031DSKR`) | `U1` (`VDD=VDDH`), `U4` IN, `U5` `VDDIO`, `U6` `VCC`/`VLED`, pull-ups | Local bypass `<= 3.0 mm` |
| `VDD1V9_SENS` | **`1.90 V ±1%`** | `U4` (`TLV75519PDBVR`, EN=`SENSOR_RAIL_EN`) | `U5` (`VDD` + `R_LED` → `LED_P`) | Disabled in deep sleep; `<100 mVp-p` noise |
| `VDDPIX` | Internal | `U5` Pin 3 | `4.7 µF + 0.1 µF` to GND ONLY | Shortest loop to `In1.Cu` GND |

---

## 3. Hierarchical Schematic Sheets (7 Sheets + Root + 2 Mirrored Side PCBs)

| Sheet | File | Key Circuits |
|---|---|---|
| **Root** | `mouse_v2_electronics.kicad_sch` | Top-level block diagram + `PWR_FLAG`s + net ties |
| **01** | `01_USB_C.kicad_sch` | `J1 TYPE-C-31-M-12`, **`2× 5.1 kΩ` separate Rd (`CC1/CC2`)**, `D1 USBLC6-2SC6`, `F1 500 mA PPTC`, shield `0 Ω`/RC |
| **02** | `02_MCU_RF.kicad_sch` | `U1 MDBT50Q-1MV2` (`VDD=VDDH=3.3V`, `VBUS=VBUS`, `DCCH` per Nordic ref), `32.768 kHz` `Y1` + `2×12 pF`, decoupling, USB direct diff lines (no RP2040 `27 Ω` resistors!) |
| **03** | `03_Optical_Sensor.kicad_sch` | `U5 PMW3360DM-T2QU` (`VDD=VDD1V9_SENS`, `VDDIO=VDD3V3`, `VDDPIX` `4.7 µF+0.1 µF`, `R_LED=15 Ω` `[ASSUMED]`, `10 kΩ` PU on `NCS`/`NRESET`/`MOTION`) |
| **04** | `04_Mouse_Buttons_DPI.kicad_sch` | `SW1` (L), `SW2` (R), `SW_DPI`, `J_SIDE_L` + `J_SIDE_R` (`SM04B-SRSS-TB`, `1=GND, 2=REAR, 3=FRONT, 4=GND`), `SW_MODE` (`SP3T`), `10 kΩ` PU |
| **05** | `05_Scroll_Encoder_RGB.kicad_sch` | `J_WHEEL` (`SM05B-SRSS-TB`: `GND, ENC_A, ENC_B, BTN_MIDDLE, GND`), `U6 LP5018RSMR` (`RIREF=14.7 kΩ` → `5 mA/ch`, `1 µF VCAP`, `ADDR0/1=GND`, `EN=RGB_EN` PD at reset), `6×` flank RGB LEDs (`D_L1..3, D_R1..3`) |
| **06** | `06_Power_Charger_LiPo.kicad_sch` | `U2 BQ24074RGTR` (`RISET=5.90 kΩ`, `RILIM=4.99 kΩ`, `EN1/EN2` PD default `USB100`, hardware-disabled `~CE` gate driven by `CHARGE_ARM`, `TS` wired to dedicated 2-pin `J_NTC` `(TS/GND)` for real pack `103AT` thermistor!), `U3 TPS63031DSKR` (`1.5–2.2 µH` inductor), `U4 TLV75519PDBVR`, `J_BAT` (`S2B-PH-SM4-TB` `BAT+/BAT−` @ `(+10.5, -6.5)`), `BATTERY_ADC` divider (`2×100 kΩ` gated) |
| **07** | `07_Programming_Debug.kicad_sch` | `SW_RST` (`P0.18`), `J_SWD` (DNP 4-pin `VDD, SWDIO, GND, SWDCLK`), test points `TP_VBUS, TP_VSYS, TP_3V3, TP_1V9, TP_GND, TP_BAT` |

**Companion Mirrored 2-Layer Side Boards (`1.60 mm` FR-4, `38.0 × 12.0 mm`):**
- `side_left/mouse_v2_side_left.{kicad_pro,kicad_sch,kicad_pcb}` — 2× `D2LS-21` facing `-X`, inward `SM04B-SRSS-TB` facing `+X`.
- `side_right/mouse_v2_side_right.{kicad_pro,kicad_sch,kicad_pcb}` — Mirrored geometry, 2× `D2LS-21` facing `+X`, inward `SM04B-SRSS-TB` facing `-X`.
- Connector pinout strictly documented on both silkscreens: `1=GND, 2=REAR, 3=FRONT, 4=GND`.

---

## 4. Confirmed Conflict-Free `MDBT50Q-1MV2` GPIO Mapping (`[VERIFIED]` vs KiCad 10 `RF_Module.kicad_sym`)

*(Reconciled from `v2/Electronics/pin_budget.csv`; dedicated `SWDIO=51`, `SWDCLK=53`, `USB_DM=34`, `USB_DP=35`, `VDD=28`, `VDDH=30`, `VBUS=32`, `DCCH=31`, `GND=1,2,15,33,55`.)*

| Function | GPIO | Pad | Function | GPIO | Pad |
|---|---|---:|---|---|---:|
| `SENSOR_SCK` | `P0.13` | 37 | `BTN_LEFT_REAR` | `P1.10` | 3 |
| `SENSOR_MOSI` | `P0.14` | 36 | `BTN_LEFT_FRONT` | `P1.11` | 4 |
| `SENSOR_MISO` | `P0.15` | 39 | `BTN_RIGHT_REAR` | `P1.12` | 5 |
| `SENSOR_NCS` | `P0.16` | 38 | `BTN_RIGHT_FRONT` | `P1.13` | 6 |
| `SENSOR_MOTION` | `P0.17` | 41 | `MODE_RF_N` | `P1.14` | 7 |
| `SENSOR_RESET_N` | `P0.20` | 44 | `MODE_BLE_N` | `P1.15` | 8 |
| `I2C_SDA` (`LP5018`) | `P0.24` | 48 | `CHARGER_EN1` | `P0.08` | 24 |
| `I2C_SCL` (`LP5018`) | `P0.25` | 49 | `CHARGER_EN2` | `P1.08` | 25 |
| `BTN_MAIN_LEFT` | `P0.11` | 27 | `CHARGE_ARM` | `P1.09` | 26 |
| `BTN_MAIN_RIGHT` | `P0.12` | 29 | `CHARGER_PGOOD_N` | `P1.01` | 61 |
| `BTN_MIDDLE` | `P0.27` | 16 | `CHARGER_CHG_N` | `P1.02` | 50 |
| `BTN_DPI` | `P0.26` | 19 | `RGB_EN` | `P0.21` | 43 |
| `ENC_A` | `P0.06` | 22 | `SENSOR_RAIL_EN` | `P0.22` | 46 |
| `ENC_B` | `P0.07` | 23 | `BATTERY_ADC` (`AIN0`) | `P0.02` | 11 |
| `LF_XL1` (32.768 kHz) | `P0.00` | 17 | `BATTERY_DIV_EN` | `P0.23` | 45 |
| `LF_XL2` (32.768 kHz) | `P0.01` | 18 | `PACK_TEMP_ADC` (`AIN1`) | `P0.03` | 9 |
| `RESET_N` | `P0.18` | 40 | `NC` (10 spare GPIOs) | `P0.04,05,09,10,19,28..31`, `P1.00,03..07` | marked NC |

*(RF-near restricted pins `P1.10..P1.15, P1.01..P1.02` carry ONLY slow DC/switch signals `< 10 kHz` per Raytac spec!)*

---

## 5. Stack-Up, `USB_Diff` & RF Keepout Rules
- **Stack-Up:** 4-layer JLCPCB **`JLC04161H-7628`** (`1.60 mm`, `0.2104 mm` prepreg, solid unbroken `In1.Cu` GND plane except optical aperture + RF keepout!).
- **`USB_Diff` (`90 Ω ±10%`):** **`0.210 mm W / 0.127 mm S`** (`0.337 mm` pitch), `F.Cu` only, **0 vias**, **`≤ 0.25 mm` skew**, **`≥ 0.30 mm` coplanar GND pullback**, **never crosses antenna keepout**! *(Re-verify exact width in JLCPCB Impedance Calculator before ordering.)*
- **RF Antenna Keep-Out (`F.Cu, In1.Cu, In2.Cu, B.Cu`):** `X_sc = +17.50..+22.50, Y_sc = +8.50..+24.00` — **100% void of copper, planes, vias, silkscreen, and components**!
- **KiCad ↔ SolidCraft Transform (`OX=100, OY=100`):** `X_sc = X_kc - 100.00`, `Y_sc = 100.00 - Y_kc`, `Z_sc = Z_step + 5.00`.
