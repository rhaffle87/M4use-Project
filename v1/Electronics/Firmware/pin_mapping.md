# RP2040 GPIO & Pin Mapping — OpenSource-Mouse

**MCU:** Raspberry Pi `RP2040` (`QFN-56`, `7×7 mm`)  
**Pinout Verification:** Cross-checked 100% against KiCad 10.0.9 `MCU_RaspberryPi.kicad_sym` (`[VERIFIED]`).  
**Author:** `@helium-research`  
**Date:** 2026-12-20  
**Status:** Draft for `@helium-reviewer` Stage E1 Audit — **Conflict-Free Mapping**

---

## 1. Functional Signal & GPIO Allocation Table

| QFN-56 Pin | RP2040 Name | Net Name | Dir | Active Level | Pull / Filter | Voltage | Schematic Sheet | Connected To / Notes |
|---:|---|---|---|---|---|---|---|---|
| 2 | `GPIO0` | `PMW_MISO` | In | High/Low | None | `3.3 V` | `03_Optical_Sensor` | `SPI0_RX` ← `U5` Pin 12 (`MISO`) |
| 3 | `GPIO1` | `PMW_NCS` | Out | **Low** | `10 kΩ` ext PU | `3.3 V` | `03_Optical_Sensor` | Manual CS → `U5` Pin 13 (`NCS`) |
| 4 | `GPIO2` | `PMW_SCLK` | Out | — | None | `3.3 V` | `03_Optical_Sensor` | `SPI0_SCK` (`≤ 2.0 MHz`) → `U5` Pin 10 |
| 5 | `GPIO3` | `PMW_MOSI` | Out | — | None | `3.3 V` | `03_Optical_Sensor` | `SPI0_TX` → `U5` Pin 11 (`MOSI`) |
| 6 | `GPIO4` | `PMW_MOTION` | In | **Low** | `10 kΩ` ext PU | `3.3 V` | `03_Optical_Sensor` | Motion interrupt ← `U5` Pin 9 |
| 7 | `GPIO5` | `PMW_NRESET` | Out | **Low** | `10 kΩ` ext PU | `3.3 V` | `03_Optical_Sensor` | Reset → `U5` Pin 7 |
| 8 | `GPIO6` | `BTN_LEFT` | In | **Low** | `10 kΩ` PU (+ `10 nF` opt) | `3.3 V` | `04_Mouse_Buttons` | `SW1` (`D2FC-F-7N`) NO → GND |
| 9 | `GPIO7` | `BTN_RIGHT` | In | **Low** | `10 kΩ` PU (+ `10 nF` opt) | `3.3 V` | `04_Mouse_Buttons` | `SW2` (`D2FC-F-7N`) NO → GND |
| 11 | `GPIO8` | `BTN_MIDDLE` | In | **Low** | `10 kΩ` PU (+ `10 nF` opt) | `3.3 V` | `04_Mouse_Buttons` | `SW3` (`CMI627301D07`) → GND |
| 12 | `GPIO9` | `BTN_BACK` | In | **Low** | `10 kΩ` PU (+ `10 nF` opt) | `3.3 V` | `04_Mouse_Buttons` / side PCB | `J2` Pin 2 → `SIDE:J1` Pin 2 → `SIDE:SW1` (`D2LS-21_BACK`) |
| 13 | `GPIO10` | `BTN_FORWARD` | In | **Low** | `10 kΩ` PU (+ `10 nF` opt) | `3.3 V` | `04_Mouse_Buttons` / side PCB | `J2` Pin 3 → `SIDE:J1` Pin 3 → `SIDE:SW2` (`D2LS-21_FWD`) |
| 14 | `GPIO11` | `BTN_DPI` | In | **Low** | `10 kΩ` PU (or internal) | `3.3 V` | `04_Mouse_Buttons` | Reserved test pad `TP_DPI` (DNP switch) |
| 15 | `GPIO12` | `ENC_A` | In | **Low** | `10 kΩ` PU + `10 nF` RC | `3.3 V` | `05_Scroll_Encoder` | `ENC1` quadrature phase A |
| 16 | `GPIO13` | `ENC_B` | In | **Low** | `10 kΩ` PU + `10 nF` RC | `3.3 V` | `05_Scroll_Encoder` | `ENC1` quadrature phase B |
| 17 | `GPIO14` | `LED_STATUS` | Out | High | `1 kΩ` series | `3.3 V` | `02_MCU` | Optional `LED1` (DPI/debug, DNP opt) |
| 18 | `GPIO15` | `TP_GP15` | — | — | NC | `3.3 V` | `07_Programming_Debug` | Spare test point |
| 27 | `GPIO16` | `EXP_SPI1_RX` | Bi | — | None | `3.3 V` | `07_Programming_Debug` | `J4` Pin 4 (`SPI1_RX` / `UART0_TX`) |
| 28 | `GPIO17` | `EXP_SPI1_CSN` | Bi | **Low** | None | `3.3 V` | `07_Programming_Debug` | `J4` Pin 5 (`SPI1_CSn` / `UART0_RX`) |
| 29 | `GPIO18` | `EXP_SPI1_SCK` | Bi | — | None | `3.3 V` | `07_Programming_Debug` | `J4` Pin 6 (`SPI1_SCK`) |
| 30 | `GPIO19` | `EXP_SPI1_TX` | Bi | — | None | `3.3 V` | `07_Programming_Debug` | `J4` Pin 7 (`SPI1_TX`) |
| 31 | `GPIO20` | `EXP_WAKE` | Bi | — | None | `3.3 V` | `07_Programming_Debug` | `J4` Pin 8 (wireless IRQ / wake) |
| 32 | `GPIO21` | `NC_GP21` | — | — | No Connect | `3.3 V` | `02_MCU` | Unused (mark KiCad `no_connect`) |
| 34–37 | `GPIO22..25` | `NC_GP22..25` | — | — | No Connect | `3.3 V` | `02_MCU` | Unused (mark KiCad `no_connect`) |
| 38 | `GPIO26/ADC0` | `EXP_VBAT_ADC` | In | Analog | None | `0–3.3 V` | `07_Programming_Debug` | `J4` Pin 3 (future LiPo divider) |
| 39–41 | `GPIO27..29` | `NC_GP27..29` | — | — | No Connect | `3.3 V` | `02_MCU` | Unused (mark KiCad `no_connect`) |

---

## 2. Dedicated System, Power, Clock, USB & Flash Pins

| QFN-56 Pin(s) | RP2040 Name | Net Name | Notes / Required External Parts |
|---:|---|---|---|
| 1, 10, 22, 33, 42, 49 | `IOVDD` | `VDD3V3` | `0.1 µF` decoupling close to each pin cluster + `10 µF` bulk |
| 23, 50 | `DVDD` | `DVDD_1V1` | Fed from Pin 45 (`VREG_VOUT`); `0.1 µF` at each pin |
| 43 | `ADC_AVDD` | `VDD3V3` | `0.1 µF` local decoupling |
| 44 | `VREG_VIN` | `VDD3V3` | `1 µF` / `0.1 µF` decoupling |
| 45 | `VREG_VOUT` | `DVDD_1V1` | **`1 µF`** ceramic cap to GND (internal LDO output) |
| 48 | `USB_VDD` | `VDD3V3` | `0.1 µF` local decoupling |
| 19 | `TESTEN` | `GND` | **MUST tie directly to GND** |
| 20 | `XIN` | `XTAL_IN` | `Y1` 12 MHz + `15 pF` C0G to GND |
| 21 | `XOUT` | `XTAL_OUT` | `1 kΩ` series damping resistor → `Y1` + `15 pF` C0G to GND |
| 24 | `SWCLK` | `SWCLK` | `J3` Pin 1 (value `J_SWD_DNP`) |
| 25 | `SWDIO` | `SWDIO` | `J3` Pin 3 (value `J_SWD_DNP`) |
| 26 | `RUN` | `MCU_RUN` | `10 kΩ` PU to `VDD3V3`, `SW5` (`RESET`) to GND, `100 nF` to GND |
| 46 | `USB_DM` | `USB_DM_MCU` | `27 Ω` (1%) series resistor → `USB_DM` (`D1` / `J1`) |
| 47 | `USB_DP` | `USB_DP_MCU` | `27 Ω` (1%) series resistor → `USB_DP` (`D1` / `J1`) |
| 51 | `QSPI_SD3` | `QSPI_SD3` | `U2` Pin 7 (`/HOLD`) |
| 52 | `QSPI_SCLK` | `QSPI_SCLK` | `U2` Pin 6 (`CLK`) |
| 53 | `QSPI_SD0` | `QSPI_SD0` | `U2` Pin 5 (`DI`) |
| 54 | `QSPI_SD2` | `QSPI_SD2` | `U2` Pin 3 (`/WP`) |
| 55 | `QSPI_SD1` | `QSPI_SD1` | `U2` Pin 2 (`DO`) |
| 56 | `~{QSPI_SS}` | `QSPI_SS_N` | `U2` Pin 1 (`/CS`), `10 kΩ` PU to `VDD3V3`, `SW4` (`BOOTSEL`) via `1 kΩ` to GND |
| 57 | `GND` (ePad) | `GND` | Exposed thermal pad, via array to `In1.Cu` GND plane |
