# V2 Power Budget & Thermal Analysis — Split-Arc Nocturne

**Project:** OpenSource-Mouse V2 (`nRF52840` + `PMW3360` baseline + `BQ24074` + `TPS63031` + `LP5018`)  
**Author:** `@helium-research`  
**Date:** 2026-12-25  
**Status:** Frozen Candidate for `@helium-reviewer` Stage V2-1 Audit (Analytical Estimate — **Not Bench-Measured**)

---

## 1. Rail-by-Rail Current Budget (`VDD3V3 = 3.30 V`, `VDD1V9_SENS = 1.90 V`)

| Load / Subsystem | Rail | Deep Sleep (µA) | Active Typ (mA) | Active Peak (mA) | Notes / Provenance |
|---|---|---:|---:|---:|---|
| `U1` `MDBT50Q-1MV2` (`nRF52840` CPU + BLE/ESB) | `VDD3V3` | `~5` | `12.0` | `25.0` | `[VERIFIED]` product class / budget (radio TX peaks ~10–15 mA @ +4 dBm) |
| `U5` `PMW3360DM-T2QU` (`VDD + LED_P`) *(V2 baseline)* | `VDD1V9_SENS` | `0` (rail OFF) | `18.0` | `25.0` | `[VERIFIED]` (`PAW3395` Rev 2B drops this to **`1.7 mA`**!) |
| `U5` `VDDIO` + pull-ups | `VDD3V3` | `0` | `1.5` | `3.0` | `[DERIVED]` |
| `U4` `TLV75519P` (`I_Q`) | `VDD3V3` | `0.1` (EN=0) | `0.03` | `0.04` | `[VERIFIED]` |
| Switches / Encoder pull-ups | `VDD3V3` | `0` | `0.5` | `2.5` | `[DERIVED]` |
| `U6` `LP5018` + 6× Flank RGB LEDs (off / dim / full white) | `VDD3V3` | `10` | `12.0` (bat cap) | **`90.0`** (max white) | `[VERIFIED]` `RIREF = 14.7 kΩ` → `5 mA × 18 ch = 90 mA` |
| **Total `VDD3V3` (RGB Off)** | `3.30 V` | `~15 µA` | **`32.0 mA`** | **`55.5 mA`** | Fits `200 mA` `TPS63031` design budget (`3.6×` margin) |
| **Total `VDD3V3` (RGB Active: bat cap / full white)** | `3.30 V` | `~15 µA` | **`44.0 mA`** | **`145.5 mA`** | Below `200 mA` `TPS63031` budget |

### USB 5 V Input & Battery Charge Budget (`BQ24074` `USB500` Mode = `450 mA` min limit)
- `P_3V3_max = 3.30 V × 0.1455 A = 0.480 W` → at `η = 85%` assumed from `VSYS = 4.4 V`: **`I_VSYS ≈ 128 mA`**.
- Max programmed fast-charge (`RISET = 5.90 kΩ, 1%`): `I_CHG = 150.85 mA` typ (**`133.75–166.92 mA` corner** `[VERIFIED]`).
- **Combined USB-5V Total Draw (`I_SYS + I_CHG`):** `128 + 167 =` **`~295 mA`** (comfortably below `450 mA` min `USB500` hardware limit!).
- **Minimum Safe LiPo Capacity (`≤ 0.5 C` rule):** `166.92 / 0.5 = 334 mAh` → **`≥ 340 mAh`** qualified protected cell (e.g., `602035` `500 mAh` fits `27×36×7 mm` bay!).
- **USB `VBUS` Bulk Cap:** **`4.7 µF + 0.1 µF = 4.8 µF`** (strictly `≤ 10 µF` USB 2.0 inrush limit).

### Estimated Wireless Runtime (Analytical — `500 mAh` 3.7 V Cell, `85%` eff, `3.6 V` avg)
- **V2 Baseline (`PMW3360`, RGB Off):** `I_bat ≈ (3.3 × 32 mA) / (0.85 × 3.6) ≈ 34.5 mA` → **`~13–15 hours`** continuous active use (`~10 h` with `12 mA` RGB cap).
- **Rev 2B Target (`PAW3395`, RGB Off):** `I_bat ≈ (3.3 × 15 mA) / (0.85 × 3.6) ≈ 16.2 mA` → **`~28–31 hours`** continuous (plus aggressive rest modes push much higher).

---

## 2. Thermal Check (`T_amb = 25 °C` Enclosed Shell, Target `≤ 40 °C` Case/Pack)
- **`U2` `BQ24074` worst-case charging dissipation** (`5.25 V` in, `3.0 V` depleted cell, `166.9 mA`):  
  $P_{chg} = (5.25 - 3.0) \times 0.1669 = \mathbf{0.376\text{ W}}$ (+ `~0.08 W` DPPM path loss → `~0.46 W` peak during initial recovery). Keep generous copper pour under `VQFN-16` EP and away from LiPo pouch!
- **`U4` `TLV75519P` (`1.9 V` LDO, `25 mA` max):** $(3.3 - 1.9) \times 0.025 = \mathbf{35\text{ mW}}$ (`ΔT ≈ +7 °C`).
- **`U3` `TPS63031` (`85%` eff, `145.5 mA` peak):** $P_{loss} \approx 0.48 \times (1/0.85 - 1) = \mathbf{85\text{ mW}}$ (`ΔT < +10 °C`).

> [!IMPORTANT]
> **All numbers above are analytical estimates.** Actual `USB` suspend (`≤2.5 mA`), charge recovery thermals, `LP5018` `Vf` headroom (`≤2.8 V @ 5 mA`), and RF desense MUST be measured on the first physical PCB spin.
