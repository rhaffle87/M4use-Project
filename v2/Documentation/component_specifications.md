# V2 Component Specifications — Split-Arc Nocturne

**Project:** OpenSource-Mouse V2 (Bilateral Tri-Mode Wireless)  
**Author:** `@helium-research`  
**Date:** 2026-12-25  
**Status:** Frozen Candidate for `@helium-reviewer` Stage V2-1 Audit

> [!IMPORTANT]
> **Provenance Tags:** `[VERIFIED]` = manufacturer datasheet / KiCad 10.0.9 stock lib; `[DERIVED]` = computed from verified parameters; `[ASSUMED]` = conservative placeholder pending NDA datasheet / physical sample.

---

## 1. Key V2 Hardware Decisions

### 1.1 Wireless MCU Module: `Raytac MDBT50Q-1MV2` (`nRF52840`) `[VERIFIED]`
- **Body Dimensions:** `15.50 (L) × 10.50 (W) × 2.05 (H) mm`, 61-pad SMD (`48` GPIO, integrated 32 MHz XTAL + REG1 inductor + chip antenna) — **native KiCad 10.0.9 symbol, footprint, and STEP exist** (`RF_Module:MDBT50Q-1MV2` + `Raytac_MDBT50Q.step`).
- **RF Antenna Keepout Rule (Raytac Spec):** **Zero copper, zero ground planes, zero traces across ALL 4 PCB layers** under the antenna end (`X_sc = +17.50..+22.50, Y_sc = +8.50..+24.00`), aligned straight to the right board edge (`+X`).
- **Low-Frequency Clock:** External **`32.768 kHz`** SMD `3215` crystal (`P0.00 / XL1`, `P0.01 / XL2` + `2× 12 pF` C0G) for accurate BLE sleep timing.
- **Supply:** Normal-voltage `3.3 V` (`VDD = VDDH = 3.30 V`); `VBUS` pin fed from protected `VBUS_RAW/VBUS` (`5 V`) when USB is attached. **Never connect VSYS (4.4 V) or LiPo directly to `VDD`.**

### 1.2 Optical Sensor Decision: `PMW3360DM-T2QU` Prototype-Safe Baseline *(with `PAW3395` Upgrade Path)*
| Criterion | `PAW3395DM-T6QU` (Target Low-Power) | **`PMW3360DM-T2QU` (V2 Selected Prototype Baseline)** |
|---|---|---|
| Public Pinout / KiCad Footprint | `[ASSUMED]` NDA-gated; full pinout & SROM unverified publicly | **`[VERIFIED]`** Proven V1 footprint, public pinout, `QMK`/open drivers |
| Power (`VDD = 1.9 V`) | **`~1.7 mA` HP / `1.3 mA` LP** `[VERIFIED product page]` | `~18–23.4 mA` typ `[VERIFIED]` |
| `VDDIO` Voltage | `1.8–3.3 V` `[VERIFIED product page]` *(full pin limits NDA-gated)* | **`1.8–3.6 V`** (`3.3 V` directly compatible w/ `nRF52840`!) |
| Lens / Z-Height | `LM19-LSI` (`2.40 mm` target) | **`LM19-LSI` (`2.40 mm` verified in V1)** |
| **V2 Disposition** | **Deferred to Rev 2B (once NDA datasheet + SROM rights acquired)** | **ACTIVE V2 BASELINE** — zero fabricated pins, clean `1.9 V` switchable LDO (`U_LDO`) + reserved `SN74AXC` bypass/option pads so upgrading later needs no power-rail redesign! |

> [!TIP]
> **Why `PMW3360DM-T2QU` + `TLV75519PDBVR` (`1.9 V` switchable LDO) for V2 KiCad build?**  
> It guarantees **zero fabricated pin numbers**, reuses our verified V1 `PMW3360` KiCad footprint & `LM19-LSI` `2.40 mm` optical stack, runs `VDDIO = 3.3 V` directly with `MDBT50Q-1MV2` (`no level-shifter risk`), AND still retains the **switchable `1.9 V` rail (`SENSOR_RAIL_EN`)** plus power budget margin for an eventual drop-in `PAW3395` Rev 2B spin. Honest trade-off: shorter wireless runtime (`~15–20 h` est. on `500 mAh` cell vs `~100+ h` on `PAW3395`).

### 1.3 Power Path, Regulation & Safety ICs
| Ref / IC | MPN | Package | Key Verified Ratings | Tag |
|---|---|---|---|---|
| Charger / Power Path | TI **`BQ24074RGTR`** | `VQFN-16` (`3×3 mm`, `0.5 mm` pitch) | `1.5 A` DPPM Li-Ion charger, `OUT = 4.4 V` typ, `EN2/EN1` USB100/500/ILIM/Suspend, `TS` 103AT NTC (`0–50 °C` nom.), `RISET = 5.90 kΩ` (`150.8 mA` typ, `133.8–166.9 mA` corner), `RILIM = 4.99 kΩ` | `[VERIFIED]` |
| `3.3 V` Buck-Boost | TI **`TPS63031DSKR`** | `VSON-10` (`2.5×2.5 mm`, `DSK`) | `1.8–5.5 V` in, fixed **`3.30 V`** out, `25 µA I_Q`, `1 A` switch, `1.5–2.2 µH` shielded inductor | `[VERIFIED]` |
| `1.9 V` Sensor LDO | TI **`TLV75519PDBVR`** | `SOT-23-5` (`DBV`) | Fixed **`1.90 V ±1%`**, `500 mA`, `25 µA I_Q`, `EN` + active discharge | `[VERIFIED]` |
| RGB LED Driver | TI **`LP5018RSMR`** | **`VQFN-32`** (`4×4 mm`, `P0.4 mm`, `EP 2.8×2.8 mm`, RSM) | **18 constant-current sinks** (`OUT0–OUT17`; `19–24` NC!), I2C `400 kHz`, `29 kHz` PWM, `RIREF = 14.7 kΩ` → **`5.0 mA/ch`**, `1 µF` on `VCAP`. **Use KiCad stock `VQFN-32-1EP_4x4mm_P0.4mm_EP2.8x2.8mm_ThermalVias` (NOT VQFN-24!)** | `[VERIFIED]` |
| USB ESD Array | ST **`USBLC6-2SC6`** | `SOT-23-6L` | `0.6 pF` typ I/O cap, `±15 kV` air ESD | `[VERIFIED]` |
| USB PPTC Fuse | Bourns **`MF-FSMF050X-2`** | `0603` SMD | `500 mA` hold / `1.0 A` trip | `[VERIFIED]` |
| Battery Header + NTC | JST **`S2B-PH-SM4-TB`** (+ `J_NTC` 2-pin pad/header) | 2-pin `2.0 mm` SMD (`BAT+/−`) + 2-pin `J_NTC` (`TS/GND`) | For **qualified protected** `1S 3.7 V` LiPo (`≥340 mAh`, e.g. `602035` `500 mAh` + internal PCM + **separate 2-wire `103AT` NTC** connected to `J_NTC`!) | `[VERIFIED]` / `[ASSUMED cell]` |

> [!WARNING]
> **Battery & Charging Safety Gate (Mandatory Before Populating Charging Enable):**  
> - `BQ24074` is a **charger, NOT a cell protector**. Only connect a **protected `1S` LiPo pouch** (built-in overcharge/overdischarge/short protection + `103AT` NTC thermistor on `TS` — **never** a dummy fixed `10 kΩ` resistor!).  
> - Hardware `CE` (`~CE`, Pin 4) defaults **HIGH (disabled)** via pull-up until firmware safely enables `CHARGE_ARM` after USB500 enumeration & temperature checks.  
> - **Unresolved USB Suspend Corner:** `EN2=1, EN1=1` can shut off `OUT` when batteryless — documented honestly as a bench-qualification gate.

### 1.4 Electromechanical & Optical Lighting Components
- **USB-C:** HRO `TYPE-C-31-M-12` (`8.94×7.35×3.16 mm`), `2× 5.1 kΩ` independent Rd on `CC1/CC2` `[VERIFIED]`.
- **Main Clicks (`SW1, SW2`):** 2× Omron `D2FC-F-7N` (`12.8×5.8×6.5 mm`, `FP 7.35 mm`) `[VERIFIED]`.
- **Bilateral Side Buttons (`SW_L1/L2`, `SW_R1/R2`):** 4× Omron `D2LS-21` (`8.6×4.8×3.0 mm`, `0.6 N`) across mirrored `mouse_v2_side_left` & `mouse_v2_side_right` (`1.6×38×12 mm`), linked via 4-pin JST-SH `SM04B-SRSS-TB` (`1=GND, 2=REAR, 3=FRONT, 4=GND`) `[VERIFIED]`.
- **Scroll Encoder + Middle Click (`ENC1`, `SW3`):** Kailh `CEN98` `11 mm` + Kailh `CMI627301D07` mounted on elevated wheel carrier bridging `Z=15.0..26.0`, wired to main PCB `J_WHEEL` (`SM05B-SRSS-TB`, 5-pin `1.0 mm` JST-SH) `[VERIFIED]` / `[ASSUMED carrier]`.
- **DPI Switch (`SW_DPI`):** Tact/silent switch at `(0, 15)` driven by recessed `6×8 mm` top DPI cap (`Z≈35.8`) `[ASSUMED actuator]`.
- **Mode Switch (`SW_MODE`):** `SP3T` SMD slide switch (`PCM13` class) selecting `RF / AUTO(USB) / BLE` `[VERIFIED]`.
- **Flank RGB Emitters (`D_RGB1..D_RGB6`):** 6× common-anode SMD RGB LEDs (`0606`/`1616` class, `V_f ≤ 2.8 V @ 5 mA` screened) — **3 per flank arc**, powered by `LP5018` (`18 ch` exact). **Rear U-halo is unpowered/reserved.**
- **Skates & Fasteners:** 6× `0.80 mm` virgin PTFE skates in `0.30 mm` recesses; 4× M2×4 brass heat-set inserts + M2×8 ISO 10642 screws; 4× M2×4 PCB screws.
