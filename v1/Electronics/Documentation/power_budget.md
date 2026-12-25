# Power Budget & Thermal Analysis — OpenSource-Mouse

**Project:** OpenSource-Mouse (Wired USB-C 5 V Baseline)  
**Author:** `@helium-research`  
**Date:** 2026-12-20  
**Status:** Draft for `@helium-reviewer` Stage E1 Audit

---

## 1. Current Budget by Power Rail (`USB 2.0 FS`; `bMaxPower = 100` = `200 mA`)

| Component / Load | Rail | Idle / Rest (mA) | Typical Active (mA) | Peak / Max (mA) | Provenance & Conditions |
|---|---|---:|---:|---:|---|
| `U1` `RP2040` core (`DVDD` 1.1 V via internal LDO) | `VDD3V3` | `~1.0` | `15.0` | `25.0` | `[VERIFIED]` ~12–15 mA typ @ 133 MHz; margin for PIO + USB |
| `U1` `RP2040` `IOVDD` + `USB_VDD` + `ADC_AVDD` | `VDD3V3` | `~0.5` | `5.0` | `15.0` | `[DERIVED]` USB FS TX bursts + SPI0 toggling |
| `U2` `W25Q16JV` QSPI NOR flash | `VDD3V3` | `0.05` | `6.0` | `25.0` | `[VERIFIED]` 4–15 mA typ; **`25 mA` max** @ 133 MHz Quad read |
| `U5` `PMW3360` digital I/O (`VDDIO`) | `VDD3V3` | `0.02` | `1.5` | `3.0` | `[DERIVED]` SPI0 signaling + pull-ups |
| `U5` `PMW3360` core + IR LED (`VDD` + `LED_P`) | `VDD1V9` | `0.06` | `18.0` | `25.0` | `[VERIFIED]` ~14–21 mA typ incl. `~12 mA` LED; Rest 1 `~61 µA` |
| `U3` `AP2112K-3.3` quiescent (`I_Q`) | `VBUS` | `0.06` | `0.06` | `0.08` | `[VERIFIED]` |
| `U4` `TLV75519P` quiescent (`I_Q`) | `VDD3V3` | `0.03` | `0.03` | `0.04` | `[VERIFIED]` |
| Buttons & encoder `10 kΩ` pull-ups (all 7 pressed) | `VDD3V3` | `0.00` | `0.33` | `2.31` | `[DERIVED]` `7 × (3.3 / 10k) = 2.31 mA` worst-case all held |
| Optional `LED1` status indicator | `VDD3V3` | `0.00` | `1.50` | `2.50` | `[DERIVED]` (DNP or dim indicator) |
| **Total `VDD1V9` Load** | `1.90 V` | **`0.06 mA`** | **`18.0 mA`** | **`25.0 mA`** | Powered from `VDD3V3` (`500 mA` LDO → **20× headroom**) |
| **Total `VDD3V3` Load (incl. `U4` input)** | `3.30 V` | **`1.66 mA`** | **`47.4 mA`** | **`97.9 mA`** | Powered from `VBUS` (`600 mA` LDO → **6.1× headroom**) |
| **Total `VBUS` (5.0 V) Draw** | `5.00 V` | **`1.72 mA`** | **`47.5 mA`** | **`98.0 mA`** | **`F1` = `500 mA` PPTC** |

### USB Compliance & Descriptor Margin
- **USB 2.0 Descriptor Allocation:** Use **`bMaxPower = 100` = `200 mA`**, consistent with `usb_hid_specification.md` (`100 × 2 mA` units). This descriptor value is **not a measured power result** and must be **bench-verified** before claiming USB compliance or host compatibility. The calculated `98.0 mA` peak above is an estimated budget, not a bench measurement.
- **Typical Power Consumption:** `5.0 V × 47.5 mA =` **`238 mW`** (`0.24 W`).
- **Peak Power Consumption:** `5.0 V × 98.0 mA =` **`490 mW`** (`0.49 W`).

*(USB Suspend note: per USB 2.0, suspended draw must drop `≤ 2.5 mA` — RP2040 dormant + PMW3360 power-down + LED1 off achieves `~1.7 mA` or lower; must be verified on bench!)*

---

## 2. LDO Thermal Dissipation Analysis (`T_amb_max = 40 °C` Enclosed Mouse Shell)

### `U3` — `AP2112K-3.3TRG1` (`SOT-23-5`, `θ_JA ≈ 184 °C/W` `[VERIFIED]`)
- **Typical:** $P_{typ} = (5.00 - 3.30) \times 0.0474 = \mathbf{80.6\text{ mW}}$  
  $\Delta T_{typ} = 0.0806 \times 184 = \mathbf{+14.8\,^\circ\text{C}} \implies T_J \approx 54.8\,^\circ\text{C}$
- **Peak (All worst-case simultaneous):** $P_{max} = (5.25 - 3.25) \times 0.0979 = \mathbf{195.8\text{ mW}}$  
  $\Delta T_{max} = 0.1958 \times 184 = \mathbf{+36.0\,^\circ\text{C}} \implies T_J \approx 76.0\,^\circ\text{C}$ (well below `125 °C` max operating junction!)

### `U4` — `TLV75519PDBVR` (`SOT-23-5`, `θ_JA ≈ 200 °C/W` conservative `[ASSUMED]`)
- **Typical:** $P_{typ} = (3.30 - 1.90) \times 0.0180 = \mathbf{25.2\text{ mW}}$  
  $\Delta T_{typ} = 0.0252 \times 200 = \mathbf{+5.0\,^\circ\text{C}} \implies T_J \approx 45.0\,^\circ\text{C}$
- **Peak:** $P_{max} = (3.35 - 1.88) \times 0.0250 = \mathbf{36.8\text{ mW}}$  
  $\Delta T_{max} = 0.0368 \times 200 = \mathbf{+7.4\,^\circ\text{C}} \implies T_J \approx 47.4\,^\circ\text{C}$

**Thermal Conclusion:** Both LDOs run barely warm to the touch inside a closed PLA/PETG/ABS mouse shell (`< 76 °C` absolute worst-case vs `125 °C` rating; no thermal vias required on SOT-23-5, though generous copper pours help).

---

## 3. Decoupling Capacitance Summary
| Rail / Pin Group | Capacitors (X5R/X7R MLCC, ≥10 V rated) | Placement Rule |
|---|---|---|
| `VBUS` (at `U3` IN) | **`1× 4.7 µF` + `1× 0.1 µF`** | Within 3 mm of `U3` Pin 1 (`4.8 µF ≤ 10 µF` USB 2.0 ceiling) |
| `VDD3V3` (at `U3` OUT) | `1× 10 µF` + `1× 0.1 µF` | Within 3 mm of `U3` Pin 5 |
| `U1` (`RP2040` `IOVDD`, `USB_VDD`, `ADC_AVDD`, `VREG_VIN`) | `6× 0.1 µF` (1 per pin cluster) + `1× 10 µF` | Tightly adjacent to each supply pin |
| `U1` (`VREG_VOUT` / `DVDD` 1.1 V) | `1× 1 µF` (Pin 45) + `2× 0.1 µF` (Pins 23, 50) | Minimal loop to `In1.Cu` GND |
| `U2` (`W25Q16JV` `VCC`) | `1× 0.1 µF` | Adjacent to Pin 8 |
| `VDD1V9` (at `U4` OUT & `U5` Pin 4) | `1× 10 µF` + `1× 1 µF` + `1× 0.1 µF` | Bulk at `U4`, `1 µF + 0.1 µF` right at `U5` Pin 4 |
| `U5` (`VDDIO` Pin 5) | `1× 1 µF` + `1× 0.1 µF` | Right at `U5` Pin 5 |
| `U5` (`VDDPIX` Pin 3) | **`1× 4.7 µF` + `1× 0.1 µF`** | **Critical:** shortest path directly to `GND` |

**Total Bulk Capacitance on `VBUS`:** **`4.8 µF`** (strictly below the USB 2.0 inrush limit of `10 µF` max; `AP2112K-3.3` requires `≥ 1 µF` input cap).
