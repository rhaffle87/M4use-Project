# Electrical Component Selection — OpenSource-Mouse

**Project:** OpenSource-Mouse (Wired USB-C Baseline + Modular Wireless Upgrade Header)  
**Author:** `@helium-research`  
**Date:** 2026-12-20  
**Status:** Draft for `@helium-reviewer` Stage E1 Audit

> [!NOTE]
> Prices are indicative **low-volume prototype unit prices (USD)** from LCSC / DigiKey / Mouser and fluctuate with stock and quantity. LCSC part numbers marked `[VERIFY STOCK]` must be re-confirmed at checkout before ordering PCBA.

---

## 1. Master Selected Bill of Materials (Wired Baseline)

| RefDes | Subsystem | Selected MPN | Manufacturer | Package | Qty | Est. Unit $ (USD) | LCSC / Sourcing Note | Rationale & License Status |
|---|---|---|---|---|---:|---:|---|---|
| `J1` | USB-C | `TYPE-C-31-M-12` | Korean Hroparts (HRO) | SMD-16P + 4 THT shield | 1 | $0.25 | LCSC `C165948` `[VERIFY STOCK]` | Matches frozen CAD nose envelope (`8.94×7.35×3.16 mm`). |
| `F1` | USB-C Protection | `MF-FSMF050X-2` *(alt: `0ZCJ0050FF2E`)* | Bourns *(alt: Bel Fuse)* | `0603` SMD *(alt `1206`)* | 1 | $0.12 | DigiKey / LCSC `[VERIFY STOCK]` | 500 mA hold / 1.0 A trip resettable PPTC fuse, 6 V max. |
| `D1` | USB ESD | `USBLC6-2SC6` | STMicroelectronics | `SOT-23-6L` | 1 | $0.18 | LCSC `C7519` `[VERIFY STOCK]` | Ultra-low cap (`~0.6 pF` typ I/O-GND), protects `D+`/`D-`/`VBUS` (`±15 kV` air IEC 61000-4-2). |
| `U1` | MCU | `RP2040` | Raspberry Pi Ltd | `QFN-56` (`7×7 mm`) | 1 | $0.70 | LCSC `C2040` `[VERIFY STOCK]` | Dual Cortex-M0+, PIO, native USB FS, QMK & Pico SDK (`BSD-3-Clause`/`GPLv3`). Same footprint area as future `nRF52840`. |
| `U2` | QSPI Flash | `W25Q16JVUXIQ` *(alt: `W25Q16JVSSIQ`)* | Winbond | `USON-8` (`2×3 mm`) *(alt `SOIC-8`)* | 1 | $0.30 | LCSC `[VERIFY STOCK]` | 16 Mbit (2 MB) NOR flash; official RP2040 reference part; compact USON-8 fits tight mouse PCB. |
| `Y1` | Crystal | `ABM8-272-T3` (12.000 MHz, 10 pF) | Abracon | `3225` (`3.2×2.5 mm`, 4-pad) | 1 | $0.35 | DigiKey / LCSC `[VERIFY STOCK]` | Official RP2040 ref crystal (`±30 ppm`, ESR `≤50 Ω`, `C_L=10 pF`). |
| `U3` | 3.3 V LDO | `AP2112K-3.3TRG1` | Diodes Incorporated | `SOT-23-5` (`SOT-25`) | 1 | $0.12 | LCSC `C51118` | 600 mA, low noise, `I_Q ≈ 55 µA`, `EN` pin, proven on RP2040 designs. |
| `U4` | 1.9 V LDO | `TLV75519PDBVR` | Texas Instruments | `SOT-23-5` (`DBV`) | 1 | $0.20 | LCSC `[VERIFY STOCK]` | Fixed **1.9 V** (±1%), 500 mA, `I_Q ≈ 25 µA`, PSRR `~52 dB @ 1 kHz`, matches PMW3360 nominal `VDD`. |
| `U5` | Optical Sensor | `PMW3360DM-T2QU` (+ `LM19-LSI` lens) | PixArt Imaging | 16-pin staggered DIP | 1 | $6.50–$9.00 | Niche suppliers / Mouser alt | Verified CAD Z-height (`2.40 mm` w/ `LM19-LSI`); high-precision 12,000 CPI optical tracking. |
| `SW1, SW2` | Main L/R Click | `D2FC-F-7N` *(alt: Kailh GM 8.0)* | Omron | THT 3-pin (`12.8×5.8×6.5`) | 2 | $0.45 | LCSC / DigiKey / Retail | Matches frozen CAD plunger (`FP 7.35 mm`, `2.90 mm` offset). |
| `SW3` | Middle Click | `CMI627301D07` | Kaihua (Kailh) | THT `6.2×6.2×7.3 mm` | 1 | $0.25 | Retail / LCSC `[VERIFY STOCK]` | Silent square damped switch (`70 gf`, `FP 7.30 mm`). |
| `ENC1` | Scroll Encoder | `CEN98` 11 mm *(alt: TTC Gold Dustproof 11 mm)* | Kailh / TTC | THT 3-pin + 2 anchor | 1 | $0.60 | Retail / LCSC `[VERIFY STOCK]` | **11.0 mm** shaft height, `1.74 mm` hollow hex core, matches frozen CAD `wheel_z=17.60`. |
| `SIDE:SW1, SIDE:SW2` | Side Buttons (on `mouse_side_pcb`) | `D2LS-21` | Omron | SMD 2-pin (`8.6×4.8×3.0`) | 2 | $0.55 | Mouser / DigiKey / LCSC | Light `0.6 N` (`61 gf`) actuation; `SIDE:SW1` = Back (`D2LS-21_BACK`), `SIDE:SW2` = Forward (`D2LS-21_FWD`). |
| `J2` (main) / `SIDE:J1` (side PCB `J1`) | Side-PCB Interconnect | `SM04B-SRSS-TB(LF)(SN)` (4-pin JST-SH 1.0 mm) | JST | SMD right-angle (`6.0×4.95×2.9`) | 2 | $0.20 | LCSC `C160404` | Main `J2` ↔ side `J1`; compact latching-friction wire-to-board (`GND`, `BTN_BACK`, `BTN_FWD`, spare/GND); 4-wire cable (`~35 mm`). |
| `SW4` | Main BOOTSEL Tact | `TS-1187A` | XKB | SMD 2-pin | 1 | $0.08 | LCSC `[VERIFY STOCK]` | `SW4` shorts `QSPI_SS_N` to GND via `1 kΩ` on boot for UF2 flashing. |
| `SW5` | Main Reset Tact | `TS-1187A` | XKB | SMD 2-pin | 1 | $0.08 | LCSC `[VERIFY STOCK]` | `SW5` pulls `RUN` to GND for hardware reset. |
| `J3` | Debug Header | `J_SWD_DNP` (value; DNP) | Generic | SMD pads (DNP), `1.27 mm` pitch | (1) | $0.00 | DNP by default | `SWCLK`, `GND`, `SWDIO` (accessible when shell opened). |
| `J4` | Wireless Expansion | `J_EXP_DNP` (value; DNP) | Generic | SMD pads (DNP), `1×8`, `1.27 mm` pitch | (1) | $0.00 | DNP by default | `VDD3V3`, `GND`, `VBAT_ADC`, `SPI1_RX/TX/SCK/CSN`, `WAKE` for future `nRF52840` module. |
| `LED1` | Status LED | `0603` Low-current green/blue LED (DNP opt.) | Generic | `0603` SMD | 1 | $0.02 | LCSC Basic | Internal DPI/power debug indicator. |
| Passives | R, C, FB | `0402`/`0603` 1% resistors, X5R/X7R MLCCs (`0.1 µF`, `1 µF`, `4.7 µF`, `10 µF`, `15 pF`), `27 Ω` USB series, `5.1 kΩ` CC Rd | Yageo / Murata / Samsung | `0402` / `0603` SMD | ~38 | $0.45 | JLCPCB Basic parts | Minimize JLCPCB extended-part feeder fees. |

**Estimated Electronics BOM Total (1× prototype, excl. PCB & PCBA):** **~$11.50–$14.50 USD** (dominated by `PMW3360DM-T2QU` sensor + `LM19-LSI` lens).  
**Estimated 4-Layer JLCPCB Bare PCB (`JLC04161H-7628`, 5 pcs, ENIG/HASL):** ~$7–$15 USD total batch (+ shipping).

---

## 2. Key Alternatives Considered & Trade-offs

| Subsystem | Chosen Part | Rejected Alternative | Reason for Choice |
|---|---|---|---|
| **MCU** | `RP2040` | `ATmega32U4` | RP2040 is ~4× cheaper, faster (133 MHz dual-core), has native PIO + drag-and-drop UF2 flashing, and shares a `7×7 mm` footprint area with future `nRF52840`. |
| **Optical Sensor** | `PMW3360DM-T2QU` + `LM19-LSI` | `PAW3395DM-T6QU` | Stage 1 mechanical CAD & `2.40 mm` aperture are frozen for `PMW3360` + `LM19-LSI`, and `PMW3360` has mature QMK/open-source driver support. `PAW3395` stays documented for the future wireless rev. |
| **1.9 V LDO** | `TLV75519PDBVR` | `XC6206P182MR` (`1.8 V`) | `1.8 V` sits on the absolute lower operating edge of `PMW3360` (`1.8–2.1 V`); **`1.9 V`** is the exact datasheet nominal center with wide noise margin. |
| **3.3 V LDO** | `AP2112K-3.3TRG1` | `AMS1117-3.3` | `AP2112K` has lower dropout (`~250 mV` vs `1.1 V`), lower `I_Q` (`55 µA` vs `5 mA`), smaller `SOT-23-5` footprint, and low noise. |
| **PCB Stack-Up** | **4-layer `JLC04161H-7628`** | 2-layer `1.6 mm` FR-4 | On 2-layer `1.6 mm`, 90 Ω USB diff pair traces require `~1.0–1.2 mm` width (fails routing around fine-pitch USB-C/QFN-56). 4-layer hits `~0.20–0.21 mm` 90 Ω microstrip with a solid unbroken `In1.Cu` GND plane. |
| **Side Interconnect** | 4-pin JST-SH (`SM04B-SRSS-TB`) | Soldered flying wires | Tool-less disconnect during shell maintenance/modding while staying tiny (`2.9 mm` tall). |

---

## 3. Verification & Open-Source Licensing Summary
- Hardware component datasheets are cited under factual engineering reference; PDFs are **not** redistributed.
- Electrical reference patterns checked against Raspberry Pi *Hardware design with RP2040* (allowed for RP2040 boards), `siderakb/pmw3360-pcb` (`CERN-OHL-P v2`), `wareya/DIY-Gaming-Mouse` (`SHL-2.1` / `Apache-2.0`), and `ploopyco/mouse` (`CERN-OHL-S v2`). See [license_and_attribution.md](file:///e:/Projects/3d-mouse/OpenSource-Mouse/Electronics/Documentation/license_and_attribution.md).
