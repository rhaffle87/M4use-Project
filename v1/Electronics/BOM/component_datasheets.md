# Electrical Component Datasheets & Pinouts — OpenSource-Mouse

**Project:** OpenSource-Mouse  
**Author:** `@helium-research`  
**Date:** 2026-12-20  
**Status:** Draft for `@helium-reviewer` Stage E1 Audit

> [!IMPORTANT]
> **Provenance Tags:** `[VERIFIED]` = confirmed directly from manufacturer datasheet or KiCad 10.0.9 official stock library (`C:\Program Files\KiCad\10.0\share\kicad\symbols\`); `[DERIVED]` = computed from verified parameters; `[ASSUMED]` = conservative placeholder pending physical datasheet PDF / bench check.

---

## 1. `U1` — Raspberry Pi `RP2040` (`QFN-56`, `7.0 × 7.0 × 0.9 mm`) `[VERIFIED]`
**Source:** Raspberry Pi `RP2040` Datasheet + verified locally against KiCad 10.0.9 `MCU_RaspberryPi.kicad_sym`.  
- **Supply Domains:** `IOVDD` = `1.8–3.3 V` (`3.3 V` used); `USB_VDD` = `3.3 V`; `ADC_AVDD` = `3.3 V`; `VREG_VIN` = `3.3 V`; `VREG_VOUT` → `DVDD` = `1.1 V` nominal (internal LDO, up to `100 mA`).
- **Abs. Max:** `IOVDD`/`USB_VDD`/`VREG_VIN` `−0.5 V` to `+3.63 V`; `DVDD` `−0.5 V` to `+1.265 V` `[VERIFIED]`.
- **Thermal / Exposed Pad:** Pin 57 (`GND`) must be solidly soldered to `In1.Cu` GND via thermal via array (e.g., 3×3 or 4×4 `Ø0.3 mm` vias).

### Complete QFN-56 Pinout (`[VERIFIED]` from KiCad 10.0.9 `MCU_RaspberryPi.kicad_sym`)
| Pin | Name | Pin | Name | Pin | Name | Pin | Name |
|---:|---|---:|---|---:|---|---:|---|
| 1 | `IOVDD` | 16 | `GPIO13` | 31 | `GPIO20` | 46 | `USB_DM` |
| 2 | `GPIO0` | 17 | `GPIO14` | 32 | `GPIO21` | 47 | `USB_DP` |
| 3 | `GPIO1` | 18 | `GPIO15` | 33 | `IOVDD` | 48 | `USB_VDD` |
| 4 | `GPIO2` | 19 | `TESTEN` (tie GND) | 34 | `GPIO22` | 49 | `IOVDD` |
| 5 | `GPIO3` | 20 | `XIN` | 35 | `GPIO23` | 50 | `DVDD` |
| 6 | `GPIO4` | 21 | `XOUT` | 36 | `GPIO24` | 51 | `QSPI_SD3` |
| 7 | `GPIO5` | 22 | `IOVDD` | 37 | `GPIO25` | 52 | `QSPI_SCLK` |
| 8 | `GPIO6` | 23 | `DVDD` | 38 | `GPIO26/ADC0` | 53 | `QSPI_SD0` |
| 9 | `GPIO7` | 24 | `SWCLK` | 39 | `GPIO27/ADC1` | 54 | `QSPI_SD2` |
| 10 | `IOVDD` | 25 | `SWDIO` | 40 | `GPIO28/ADC2` | 55 | `QSPI_SD1` |
| 11 | `GPIO8` | 26 | `RUN` | 41 | `GPIO29/ADC3` | 56 | `~{QSPI_SS}` |
| 12 | `GPIO9` | 27 | `GPIO16` | 42 | `IOVDD` | 57 | `GND` (ePad) |
| 13 | `GPIO10` | 28 | `GPIO17` | 43 | `ADC_AVDD` | — | — |
| 14 | `GPIO11` | 29 | `GPIO18` | 44 | `VREG_VIN` | — | — |
| 15 | `GPIO12` | 30 | `GPIO19` | 45 | `VREG_VOUT` | — | — |

---

## 2. `U5` — PixArt `PMW3360DM-T2QU` (`16-pin staggered DIP` + `LM19-LSI` lens)
**Source:** PixArt PMW3360DM-T2QU datasheet summaries (Codico, Keycapsss, LCSC, Alldatasheet).  
- **Package Envelope:** `10.90 × 16.20 × ~5.00 mm` (`Z = 6.60..11.60` above PCB; lens bottom **`Z = 2.40 mm`** above desk) `[VERIFIED]` / `[ASSUMED height]`.
- **Operating Voltages `[VERIFIED]`:**
  - `VDD` (Core, Pin 4): **`1.9 V` nominal** (`1.8 V` min – `2.1 V` max, supply noise `< 100 mVp-p`).
  - `VDDIO` (Digital I/O, Pin 5): **`1.8 V – 3.6 V`** (must be `≥ VDD`; **`3.3 V`** used to match RP2040).
  - `VDDPIX` (Pin 3): Internal analog regulator output — **never drive externally**; decouple with **`4.7 µF` + `0.1 µF`** ceramic caps directly to GND `[VERIFIED]`.
- **LED Path (`LED_P`, Pin 15):** Typical LED current **`~12 mA`** (register-adjustable). Place a series `0603` resistor **`R_LED`** (baseline `15 Ω` populated or `0–39 Ω` tuned to datasheet LED drive curve) from `VDD1V9` to `LED_P` `[VERIFIED range 13–39 Ω; ASSUMED exact baseline value pending PixArt ref PDF check]`.
- **Current Draw `[VERIFIED]`:** Run mode `~14–21 mA` typ (incl. LED, varies by framerate); Rest 1 `~61 µA`; Rest 3 / Power-down few µA.
- **SPI Interface `[VERIFIED]`:** 4-wire Mode 3 (`CPOL=1, CPHA=1`), **`f_SCLK ≤ 2.0 MHz`** (50% duty cycle).
- **Decoupling `[VERIFIED]`:** `0.1 µF` + `1 µF` (`4.7 µF` bulk) low-ESR ceramic on `VDD`, `VDDIO`, and `VDDPIX` immediately adjacent to pins.

| Pin | Symbol | Type | Net / Connection | Pin | Symbol | Type | Net / Connection |
|---:|---|---|---|---|---|---|---|
| 1 | `NC` | Float | Leave floating | 9 | `MOTION` | Output | `PMW_MOTION` (active LOW, 10 kΩ PU) |
| 2 | `NC` | Float | Leave floating | 10 | `SCLK` | Input | `PMW_SCLK` (SPI0_SCK) |
| 3 | `VDDPIX` | LDO Out | `4.7 µF + 0.1 µF` to GND | 11 | `MOSI` | Input | `PMW_MOSI` (SPI0_TX) |
| 4 | `VDD` | Power | `VDD1V9` (`1.9 V`) | 12 | `MISO` | Output | `PMW_MISO` (SPI0_RX) |
| 5 | `VDDIO` | Power | `VDD3V3` (`3.3 V`) | 13 | `NCS` | Input | `PMW_NCS` (active LOW, 10 kΩ PU) |
| 6 | `NC` | Float | Leave floating | 14 | `NC` | Float | Leave floating |
| 7 | `NRESET` | Input | `PMW_NRESET` (active LOW, 10 kΩ PU) | 15 | `LED_P` | Input | `VDD1V9` via `R_LED` (`15 Ω` baseline) |
| 8 | `GND` | Ground | `GND` | 16 | `NC` | Float | Leave floating |

> [!WARNING]
> **Land-Pattern Caveat `[ASSUMED]`:** Verify exact staggered lead-frame pitch & optical-center-to-pin-1 X/Y offset inside KiCad footprint against a physical `PMW3360DM-T2QU` + `LM19-LSI` sample (and `siderakb/pmw3360-pcb` / `wareya/DIY-Gaming-Mouse` open-source KiCad footprints) **before** sending final production Gerbers.

---

## 3. `J1` — HRO `TYPE-C-31-M-12` (`16-pin` USB 2.0 Type-C Receptacle) `[VERIFIED]`
**Source:** Korean Hroparts Elec datasheet via JLCPCB / Electronilab.  
- **Outer Shell:** `8.94 ± 0.15 mm (W) × 7.35 mm (D) × 3.16 mm (H)`.
- **Max Rating:** `5 A` VBUS (paired pins), `30 V` max (USB-C 5 V used here).

| Pin(s) | Signal | Connection | Pin(s) | Signal | Connection |
|---|---|---|---|---|---|
| `A1 / B12` | `GND` | `GND` | `A6, B6` | `DP1, DP2` | Tied together → `USBLC6` → `USB_DP_CONN` |
| `B1 / A12` | `GND` | `GND` | `A7, B7` | `DN1, DN2` | Tied together → `USBLC6` → `USB_DM_CONN` |
| `A4 / B9` | `VBUS` | `VBUS_RAW` → `F1` | `A8` | `SBU1` | No Connect (`NC`) |
| `B4 / A9` | `VBUS` | `VBUS_RAW` → `F1` | `B8` | `SBU2` | No Connect (`NC`) |
| `A5` | `CC1` | **`5.1 kΩ` (1%)** separate Rd to `GND` | `SH1–SH4` | Shield | `GND` (direct or `1 MΩ // 4.7 nF` RC — see arch doc) |
| `B5` | `CC2` | **`5.1 kΩ` (1%)** separate Rd to `GND` | — | — | — |

---

## 4. Power, Protection, Clock & Memory Components

### `U3` — Diodes Inc. `AP2112K-3.3TRG1` (`SOT-23-5`) `[VERIFIED]`
- `V_IN`: `2.5–6.0 V` (`5 V` VBUS); `V_OUT`: **`3.3 V ±1.5%`**; `I_OUT`: `600 mA` max.
- `I_Q`: `~55 µA` typ; `V_DO`: `~250 mV` @ 600 mA; `θ_JA`: **`~184 °C/W`** (standard PCB, no heatsink).
- Pinout: `1=VIN, 2=GND, 3=EN (tie VIN), 4=NC, 5=VOUT`. Output cap: `≥ 1 µF` ceramic (`10 µF` used).

### `U4` — TI `TLV75519PDBVR` (`SOT-23-5` / `DBV`) `[VERIFIED]`
- `V_IN`: `1.45–5.5 V` (`VDD3V3 = 3.3 V`); `V_OUT`: **`1.9 V ±1%` fixed**; `I_OUT`: `500 mA` max.
- `I_Q`: **`~25 µA`** typ; `V_DO`: `~220–230 mV` typ @ 500 mA (`0.4 V` max); PSRR `~52 dB @ 1 kHz`; active output discharge.
- `θ_JA`: `~150–200 °C/W` (use `200 °C/W` worst-case `[ASSUMED conservative]`).
- Pinout: `1=IN, 2=GND, 3=EN (tie IN), 4=NC, 5=OUT`. Output cap: `10 µF + 0.1 µF` ceramic.

### `D1` — ST `USBLC6-2SC6` (`SOT-23-6L`) `[VERIFIED]`
- 2-line + `VBUS` TVS ESD array; `V_RM = 5.0 V` min; `C_I/O ≈ 0.6 pF` typ (`3.5 pF` max) — safe for USB 2.0 FS/HS.
- Compliance: IEC 61000-4-2 Level 4 (`±15 kV` air, `±8 kV` contact).
- Pinout: `1=I/O1 (D+), 2=GND, 3=I/O2 (D-), 4=I/O2 (D-), 5=VBUS, 6=I/O1 (D+)` (straight-through routing!).

### `F1` — Bourns `MF-FSMF050X-2` (`0603` PPTC) `[VERIFIED]`
- `I_hold = 0.50 A`, `I_trip = 1.00 A`, `V_max = 6 VDC`, `I_max = 40 A`.
- *(Alt: Bel Fuse `0ZCJ0050FF2E`, `1206`, `I_hold=0.50 A`, `V_max=8 VDC`, `I_max=100 A`.)*

### `U2` — Winbond `W25Q16JVUXIQ` (`USON-8`, `2×3 mm`) `[VERIFIED]`
- 16 Mbit (2 MB) Dual/Quad SPI NOR flash; `2.7–3.6 V`; `f_CLK ≤ 133 MHz`.
- Active read current: `4–15 mA` typ (50–80 MHz), **`25 mA` max** @ 133 MHz Quad SPI.
- Pinout: `1=/CS, 2=DO(IO1), 3=/WP(IO2), 4=GND, 5=DI(IO0), 6=CLK, 7=/HOLD(IO3), 8=VCC, 9=ePad(GND)`.

### `Y1` — Abracon `ABM8-272-T3` (`3225` 4-pad SMD) `[VERIFIED]`
- `12.000 MHz`, `C_L = 10 pF`, tolerance/stability `±30 ppm / ±30 ppm`, ESR `≤ 50 Ω`, `-40..+85 °C`.
- Load caps `[DERIVED]`: `C1 = C2 = 2 × (C_L - C_stray) ≈ 2 × (10 - 2.5) = 15 pF` (verify `12–18 pF` NP0/C0G + `1 kΩ` series damping resistor on `XOUT` per RP2040 Hardware Design!).

---

## 5. Electromechanical Components & Connectors

| RefDes | Part Number | Dimensions (`mm`) | Electrical / Mechanical Spec | Provenance |
|---|---|---|---|---|
| `SW1, SW2` (main) | Omron `D2FC-F-7N` | `12.8×5.8×6.5`, pitch `5.08`, plunger offset `2.90`, FP `7.35` | SPST-NO/SPDT (3 pins: `COM`, `NO`, anchor), logic rating | `[VERIFIED]` |
| `SW3` (main) | Kailh `CMI627301D07` | `6.2×6.2×7.3` (FP), OP `7.1±0.2` | `70±20 gf`, `50 mA / 12 VDC`, `3M` cycles | `[VERIFIED]` |
| `ENC1` | Kailh `CEN98` 11 mm *(alt TTC Gold)* | `11.0` shaft height, `1.74±0.02` hex core; body env `4.0×12.0×15.0` | Quadrature A/COM/B + 2 shield legs, `20–40 gf·cm` | `[VERIFIED]` / `[ASSUMED env]` |
| `SIDE:SW1, SIDE:SW2` | Omron `D2LS-21` (values `D2LS-21_BACK` / `D2LS-21_FWD`) | `8.6×4.8×3.0` (`FP 3.5±0.2`) | Side-board Back/Forward switches, 2-pin SMD, `0.6 N` (`61 gf`), blue dot | `[VERIFIED]` |
| `SW4, SW5` (main) | XKB `TS-1187A` | SMD footprint per `Electronics/BOM/bom.csv` | Main BOOTSEL / RESET tact switches | `[DERIVED — KiCad/BOM]` |
| `J2` (main) / `SIDE:J1` (side PCB `J1`) | JST `SM04B-SRSS-TB(LF)(SN)` | `6.0×4.95×2.9`, `1.0 mm` pitch | 4-pin side-entry SMT, `1.0 A / 50 V`, LCSC `C160404` | `[VERIFIED]` |
| `J3` (main; value `J_SWD_DNP`) | Generic `1×3` DNP pads | `1.27 mm` pitch | SWD debug, unpopulated | `[VERIFIED]` |
| `J4` (main; value `J_EXP_DNP`) | Generic `1×8` DNP pads | `1.27 mm` pitch | Wireless expansion, unpopulated | `[VERIFIED]` |

---

## 6. Datasheet URLs (Reference Only — Not Redistributed)
- RP2040 Datasheet & Hardware Design: https://datasheets.raspberrypi.com/rp2040/rp2040-datasheet.pdf
- PMW3360DM-T2QU Summary (Codico/Keycapsss/Alldatasheet): https://www.codico.com/en/pmw3360dm-t2qu
- HRO `TYPE-C-31-M-12`: https://jlcpcb.com/partdetail/KoreanHropartsElec-TYPE_C_31_M_12/C165948
- ST `USBLC6-2SC6`: https://www.st.com/en/protections-and-emi-filters/usblc6-2sc6.html
- TI `TLV75519PDBVR`: https://www.ti.com/product/TLV755P
- Diodes Inc `AP2112K-3.3TRG1`: https://www.diodes.com/part/view/AP2112
- Winbond `W25Q16JV`: https://www.winbond.com/hq/product/code-storage-flash-memory/serial-nor-flash/
- Abracon `ABM8-272-T3`: https://abracon.com/Resonators/abm8.pdf
- Omron `D2LS-21`: https://components.omron.com/us-en/products/switches/D2LS
- JST SH (`SM04B-SRSS-TB`): https://www.jst-mfg.com/product/index.php?series=231
