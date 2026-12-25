# V2 Electrical Component Selection — Split-Arc Nocturne

**Project:** OpenSource-Mouse V2 (Tri-Mode Wireless)  
**Author:** `@helium-research`  
**Date:** 2026-12-25  
**Status:** Frozen Candidate for `@helium-reviewer` Stage V2-1 Audit

| RefDes | Subsystem | Selected MPN | Manufacturer | Package | Qty | Est. $ (USD) | KiCad 10 Source | Notes |
|---|---|---|---|---|---:|---:|---|---|
| `U1` | MCU / RF | **`MDBT50Q-1MV2`** | Raytac (`nRF52840`) | SMD-61 (`10.5×15.5×2.05`) | 1 | ~$6.50 | Stock `RF_Module` | Chip antenna, 32 MHz + REG1 internal |
| `Y1` | LF XTAL | `32.768 kHz` (`7–12.5 pF`) | Generic / Abracon | SMD `3215` (`3.2×1.5`) | 1 | $0.25 | Stock `Crystal` | BLE sleep accuracy |
| `U2` | Charger/DPPM | **`BQ24074RGTR`** | TI | `VQFN-16` (`3×3`) | 1 | ~$2.17 | Stock `Battery_Management` | `150.8 mA` typ (`RISET=5.90k`), `103AT` TS |
| `U3` | 3.3 V Buck-Boost | **`TPS63031DSKR`** | TI | `VSON-10` (`2.5×2.5`) | 1 | ~$0.98 | Stock `Regulator_Switching` | Fixed `3.30 V`, `25 µA I_Q`, `1.5–2.2 µH` |
| `U4` | 1.9 V Sensor LDO | **`TLV75519PDBVR`** | TI | `SOT-23-5` (`DBV`) | 1 | ~$0.20 | Stock `Regulator_Linear` | Switchable `1.90 V` (`SENSOR_RAIL_EN`) |
| `U5` | Optical Sensor | **`PMW3360DM-T2QU`** (+ `LM19-LSI`) | PixArt | 16-pin DIP | 1 | ~$7.50 | Copied V1 `Mouse_Custom` | V2 prototype-safe baseline (`PAW3395` Rev 2B) |
| `U6` | RGB Driver | **`LP5018RSMR`** | TI | **`VQFN-32`** (`4×4`, `P0.4 mm`, `EP 2.8×2.8`, RSM) | 1 | ~$1.50 | Custom sym + stock **`VQFN-32-1EP_4x4mm_P0.4mm_EP2.8x2.8mm_ThermalVias`** | 18 ch exact (`6× RGB`, `5 mA/ch`) — **NOT VQFN-24!** |
| `J1` | USB-C | **`TYPE-C-31-M-12`** | HRO | SMD-16P | 1 | $0.25 | Stock `Connector_USB` | `2× 5.1 kΩ` Rd on `CC1/CC2` |
| `D1` | USB ESD | **`USBLC6-2SC6`** | ST | `SOT-23-6L` | 1 | $0.18 | Stock `Power_Protection` | `0.6 pF` typ |
| `F1` | USB PPTC | **`MF-FSMF050X-2`** | Bourns | `0603` SMD | 1 | $0.12 | Stock `Device` | `500 mA` hold |
| `SW1, SW2` | Main L/R Click | **`D2FC-F-7N`** | Omron | THT 3-pin | 2 | $0.45 | Copied V1 `Mouse_Custom` | `FP 7.35 mm` |
| `SW3` | Middle Click | **`CMI627301D07`** | Kailh | THT `6.2×6.2×7.3` | 1 | $0.25 | On elevated wheel carrier | Wired via `J_WHEEL` |
| `ENC1` | Scroll Encoder | **`CEN98` 11 mm** | Kailh / TTC | THT 3-pin + 2 | 1 | $0.60 | On elevated wheel carrier | Wired via `J_WHEEL` |
| `SW_L1/2, R1/2` | Side Buttons | **`D2LS-21`** | Omron | SMD 2-pin | 4 | $0.55 | Copied V1 `Mouse_Custom` | 2× per mirrored side PCB |
| `SW_DPI` | DPI Switch | `TS-1187A` / `CMI627301D07` | Generic | SMD/THT | 1 | $0.10 | Stock / V1 | Below `6×8` DPI cap |
| `SW_MODE` | Mode Selector | **`PCM13` SP3T** | C&K / Generic | SMD slide | 1 | $0.25 | Stock `Switch:SW_SP3T` | `RF / AUTO / BLE` |
| `SW_RST` | Reset Tact | `TS-1187A` | XKB | SMD `5.1×5.1` | 1 | $0.08 | Stock | `P0.18` reset |
| `J_BAT` / `J_NTC` | LiPo + NTC | **`S2B-PH-SM4-TB`** + 2-pin `J_NTC` | JST | 2-pin `2.0 mm` SMD + 2-pin pad | 1+1 | $0.15 | Stock `Connector_JST` | `BAT+/BAT−` on `J_BAT`; pack `103AT` NTC on `J_NTC` (`TS/GND`) |
| `J_SIDE_L/R` | Side Interconnect | **`SM04B-SRSS-TB`** | JST | 4-pin `1.0 mm` SMD | 4 | $0.20 | Stock `Connector_JST` | 2× main + 2× side boards |
| `J_WHEEL` | Wheel Carrier | **`SM05B-SRSS-TB`** | JST | 5-pin `1.0 mm` SMD | 1 | $0.22 | Stock `Connector_JST` | `GND, A, B, MID, GND` |
| `D_L1..3, R1..3` | Flank RGB LEDs | Low-`Vf` Common-Anode RGB (`Vf≤2.8 V @ 5 mA`) | Generic | `1616`/`0606` SMD | 6 | $0.12 | Stock `LED_SMD` | 3 per flank arc |
| `L1` | Buck-Boost Ind. | `2.2 µH` shielded (`≥1.5 A`) | Murata/Sunlord | `2520`/`2016` SMD | 1 | $0.20 | Stock `Device:L` | For `TPS63031` |
| Passives + DNP | R/C/SWD | `0402/0603` 1% + X5R/X7R MLCCs + `J_SWD` | Yageo/Murata | SMD | ~55 | $0.75 | Stock | Include `RISET=5.90k, RILIM=4.99k, RIREF=14.7k, 2×5.1k` |

**Est. Electronics BOM Total (1× prototype, excl. battery cell, 2nd receiver & PCB):** **~$25–$29 USD**.
