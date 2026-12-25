# Electrical Architecture & PCB Layout Specification — OpenSource-Mouse

**Project:** OpenSource-Mouse (Main PCB `mouse_electronics` + Companion Side PCB `mouse_side_pcb`)  
**Author:** `@helium-research`  
**Date:** 2026-12-20  
**Status:** Draft for `@helium-reviewer` Stage E1 Audit

---

## 1. System Block Diagram

```mermaid
flowchart LR
    USB["J1 USB-C (TYPE-C-31-M-12)<br/>2x 5.1k Rd on CC1/CC2"] --> ESD["D1 USBLC6-2SC6<br/>ESD TVS Array"]
    USB --> PTC["F1 500mA PPTC<br/>Fuse"]
    PTC --> VBUS["VBUS (5V)"]
    VBUS --> LDO33["U3 AP2112K-3.3<br/>VDD3V3 (3.3V, 600mA)"]
    LDO33 --> LDO19["U4 TLV75519P<br/>VDD1V9 (1.9V, 500mA)"]
    LDO33 --> MCU["U1 RP2040 (QFN-56)<br/>12MHz XTAL + Internal 1.1V DVDD"]
    LDO33 --> FLASH["U2 W25Q16JV (16Mbit QSPI)"]
    LDO33 --> SENSOR["U5 PMW3360DM-T2QU<br/>VDDIO=3.3V"]
    LDO19 --> SENSOR2["U5 PMW3360<br/>VDD=1.9V + LED_P"]
    ESD -- "90Ω Diff Pair<br/>+ 27Ω Series" --> MCU
    MCU -- "SPI0 (<=2MHz)<br/>MOTION, NRESET" --> SENSOR
    MCU -- "GPIO6..8" --> BTNS["SW1 Left, SW2 Right,<br/>SW3 Middle"]
    MCU -- "GPIO12..13" --> ENC["ENC1 Scroll Encoder (11mm)"]
    MCU -- "GPIO9..10 via J2" --> SIDE["mouse_side_pcb<br/>SIDE:SW1 Back, SIDE:SW2 Fwd (D2LS-21)"]
    MCU -. "SWCLK/SWDIO/RUN" .-> DBG["J3 SWD Header (DNP; value J_SWD_DNP)"]
    MCU -. "SPI1/UART/ADC0/3V3" .-> EXP["J4 Wireless Header (DNP; value J_EXP_DNP)"]
```

---

## 2. Voltage Domains & Naming Conventions

| Net Name | Nominal Voltage | Source | Consumers | Max Ripple / Rule |
|---|---:|---|---|---|
| `VBUS_RAW` | `5.0 V` (`4.75–5.25 V`) | USB-C `J1` (`A4/B4/A9/B9`) | `F1` PTC, `D1` TVS | Keep short at front nose |
| `VBUS` | `5.0 V` fused | After `F1` | `U3` (`AP2112K-3.3` VIN) | **`4.7 µF + 0.1 µF`** (`4.8 µF ≤ 10 µF` USB 2.0 inrush cap limit) at `U3` IN |
| `VDD3V3` | **`3.30 V ±1.5%`** | `U3` (`AP2112K-3.3`) | `U1` (`IOVDD`, `USB_VDD`, `ADC_AVDD`, `VREG_VIN`), `U2` Flash, `U4` IN, `U5` (`VDDIO`), pull-ups, `J4` expansion pads | Ferrite bead/star optional for `ADC_AVDD` |
| `VDD1V9` | **`1.90 V ±1%`** | `U4` (`TLV75519PDBVR`) | `U5` (`VDD` Pin 4 + `R_LED` → `LED_P` Pin 15) | `< 100 mVp-p` noise (`10 µF + 0.1 µF`) |
| `DVDD` (`1V1`) | **`1.10 V`** | `U1` internal LDO (`VREG_VOUT`) | `U1` `DVDD` pins (23, 50) only | **`1 µF` on Pin 45 + `0.1 µF` on each DVDD** |
| `VDDPIX` | Internal analog | `U5` Pin 3 | Decoupling ONLY (no external load!) | **`4.7 µF + 0.1 µF`** tightly at Pin 3 |
| `GND` | `0 V` | `J1` + unbroken `In1.Cu` plane | All return paths | Shield tied directly to `GND` at `J1` shell |

**Signal Naming Convention:** `UPPER_SNAKE_CASE`; active-low signals prefixed or suffixed clearly (`PMW_NCS`, `PMW_NRESET`, `PMW_MOTION`, `QSPI_SS_N`, `BTN_*`).

---

## 3. Hierarchical Schematic Sheet Specifications (7 Sheets + Root)

| Sheet | Filename | Key Circuit Contents & Design Rules |
|---|---|---|
| **Root** | `mouse_electronics.kicad_sch` | Top-level block symbols connecting all 7 sheets via hierarchical labels + power flags (`PWR_FLAG` on `VBUS_RAW`, `GND`). |
| **01** | `01_USB_C.kicad_sch` | `J1` (`TYPE-C-31-M-12`), **two separate `5.1 kΩ` 1% Rd resistors** (`CC1`, `CC2` to `GND`), `A6/B6` → `USB_DP_CONN`, `A7/B7` → `USB_DM_CONN`, `D1` (`USBLC6-2SC6`) immediately at port, `F1` (`500 mA` PPTC), `R_SH1` (`0 Ω` default / optional `1 MΩ // 4.7 nF` RC footprint) tying shell shield to `GND`. |
| **02** | `02_MCU.kicad_sch` | `U1` (`RP2040`), `U2` (`W25Q16JVUXIQ`, `0.1 µF` bypass, `10 kΩ` PU on `/CS`), `Y1` (`12 MHz`, `2× 15 pF` C0G load caps, `1 kΩ` series `R_XOUT`), `27 Ω` (1%) series termination resistors on `USB_DP`/`USB_DM` tightly near Pins 46–47, `TESTEN` (Pin 19) tied to `GND`, `1 µF` on `VREG_VOUT` (Pin 45), `0.1 µF` on every `IOVDD`/`DVDD`/`USB_VDD`/`ADC_AVDD` pin, `10 µF` local bulk, `LED1` (optional status LED w/ `1 kΩ`). |
| **03** | `03_Optical_Sensor.kicad_sch` | `U5` (`PMW3360DM-T2QU`), `VDD=VDD1V9` (`10 µF + 0.1 µF`), `VDDIO=VDD3V3` (`1 µF + 0.1 µF`), `VDDPIX` (`4.7 µF + 0.1 µF`), `R_LED` (`15 Ω` `0603` baseline `[ASSUMED — verify vs PixArt ref PDF]`) from `VDD1V9` to `LED_P`, `10 kΩ` pull-ups on `PMW_NCS`, `PMW_NRESET`, `PMW_MOTION`. |
| **04** | `04_Mouse_Buttons.kicad_sch` | `SW1` (Left, `D2FC-F-7N`), `SW2` (Right, `D2FC-F-7N`), `SW3` (Middle, `CMI627301D07`), `J2` (`SM04B-SRSS-TB` for Back/Fwd side buttons), `10 kΩ` pull-ups to `VDD3V3` + optional `10 nF` RC debounce caps (`DNP` or populated) on each button line; optional `TP_DPI` pad for `GPIO11`. |
| **05** | `05_Scroll_Encoder.kicad_sch` | `ENC1` (11 mm `CEN98`/TTC Gold): `COM` → `GND`, `A` → `ENC_A`, `B` → `ENC_B`, anchor legs → `GND`, `10 kΩ` pull-ups to `VDD3V3` + `10 nF` hardware glitch filter caps. |
| **06** | `06_Power_Management.kicad_sch` | `U3` (`AP2112K-3.3TRG1`: **`4.7 µF + 0.1 µF` IN**, `10 µF + 0.1 µF` OUT, `EN` tied to `VBUS`), `U4` (`TLV75519PDBVR`: `10 µF` IN, `10 µF + 0.1 µF` OUT, `EN` tied to `VDD3V3`), test points `TP_VBUS`, `TP_3V3`, `TP_1V9`, `TP_GND`. |
| **07** | `07_Programming_Debug.kicad_sch` | `SW4` (`BOOTSEL`; `QSPI_SS_N` → `1 kΩ` → GND), `SW5` (`RESET`; `RUN` → GND w/ `10 kΩ` PU + `100 nF` cap), `J3` (value `J_SWD_DNP`; `1×3` unpopulated `SWCLK`/`GND`/`SWDIO`), `J4` (value `J_EXP_DNP`; `1×8` unpopulated wireless expansion: `VDD3V3`, `GND`, `EXP_VBAT_ADC`, `SPI1_RX/TX/SCK/CSN`, `GPIO20`), spare test points. |

### Companion Side-Button Sub-PCB (`mouse_side_pcb`)
- Separate compact KiCad 10 project in `Electronics\KiCad\side_pcb\mouse_side_pcb.kicad_pro`:
  - Outline: **`28.0 mm (L) × 12.0 mm (H) × 1.6 mm` FR-4** (`[DERIVED]` from `design_parameters.md` `pcb_side_carrier`).
  - Components: `SIDE:SW1` (`D2LS-21_BACK`, Back), `SIDE:SW2` (`D2LS-21_FWD`, Forward), `SIDE:J1` (side-schematic reference `J1`, `SM04B-SRSS-TB`, 4-pin JST-SH).
  - **Mounting Face Rule:** `SIDE:J1` mounts on the **inward (`+X`) face** of `mouse_side_pcb` (opposite `SIDE:SW1`/`SIDE:SW2` facing `-X`), centered in `Y/Z` clear of `battery_keepout` (`X = -12.0 mm`) and `upper_shell` hinge tabs.
  - Pinout (main `J2` ↔ side `J1`/`SIDE:J1`, 1-to-1 straight cable): `1=GND, 2=BTN_BACK, 3=BTN_FORWARD, 4=GND` (shielded return).

---

## 4. PCB Stack-Up & USB 2.0 90 Ω Differential Impedance

**Selected Stack-Up: JLCPCB 4-Layer Standard `JLC04161H-7628` (`1.60 mm` nominal FR-4)**
- `L1 (F.Cu)`: 1 oz (`0.035 mm`) — Components, USB 90 Ω diff pair, SPI0, QSPI, short button routing.
- Prepreg `7628`: **`0.2104 mm`** thickness, `ε_r ≈ 4.4` `[VERIFIED JLCPCB spec]`.
- `L2 (In1.Cu)`: 0.5 oz (`0.0175 mm`) — **SOLID UNBROKEN `GND` REFERENCE PLANE** (cutout only at optical aperture & wheel slot!).
- Core: `~1.065 mm` FR-4.
- `L3 (In2.Cu)`: 0.5 oz (`0.0175 mm`) — Power pours (`VDD3V3`, `VDD1V9`) & low-speed button/switch traces.
- `L4 (B.Cu)`: 1 oz (`0.035 mm`) — `GND` pour + thermal stitching vias + rear test points (keep underside minimal near `2.50 mm` under-PCB cavity!).

**USB 2.0 Differential Pair Rules (`USB_Diff` netclass, non-coplanar microstrip over `In1.Cu` GND):**
- Target Impedance: **`90 Ω ±10%` differential**.
- **Starting Trace Width (`W`):** **`0.21 mm` (`8.3 mil`)** `[DERIVED]` (typical solder-mask-on JLCPCB `JLC04161H-7628` 90 Ω range **`0.20–0.21 mm`** / `8.0–8.3 mil` with `0.127 mm` / `5.0 mil` gap; **re-verify exact values in JLCPCB Impedance Calculator before ordering!**).
- **Trace Spacing (`S`):** **`0.127 mm` (`5.0 mil`)**.
- **Coplanar GND Pullback:** Keep `F.Cu` GND pour pulled back **`≥ 0.30 mm`** from `USB_DP`/`USB_DM` (or use `≥ 0.20 mm` if switching to coplanar formula).
- **Length Skew:** Match `D+`/`D-` within **`≤ 0.25 mm`** (for USB 2.0 FS 12 Mbps, `≤ 1 mm` is already generous).
- **Via Rule:** Route `USB_DP`/`USB_DM` continuously on `F.Cu` directly from `J1` → `D1` → `R_USB (27 Ω)` → `U1` (Pins 46/47) with **ZERO layer-change vias**!

### Standard Netclasses & JLCPCB Design Rules
| Netclass | Track Width (mm) | Clearance (mm) | Via Dia / Drill (mm) | Notes |
|---|---:|---:|---|---|
| `Default` | `0.20` | `0.15` | `0.60 / 0.30` | General GPIO, pull-ups, switches |
| `Power` (`VBUS`, `VDD3V3`, `VDD1V9`) | `0.35–0.50` | `0.15` | `0.60 / 0.30` | Low IR drop, star feed to `U5` |
| `USB_Diff` | `0.21` | `0.15` (`0.127` pair gap) | Avoid vias | 90 Ω differential pair |
| `SPI` (`PMW_*`, `QSPI_*`) | `0.18` | `0.15` | `0.50 / 0.25` | Keep short, unbroken `In1.Cu` GND below |

---

## 5. Exact Mechanical-to-KiCad PCB Coordinate Transform

> [!IMPORTANT]
> **Coordinate Transform Rule:** SolidCraft master origin `(0, 0, 0)` sits at the optical sensor center with **`+X` Right, `+Y` Front (USB-C), `+Z` Up**. KiCad PCB uses **Y-down** on screen. Setting the KiCad relative origin at the **optical sensor center** gives:
> $$\mathbf{X_{KiCad} = +X_{SolidCraft}}, \qquad \mathbf{Y_{KiCad} = -Y_{SolidCraft}}$$
> *(If using a sheet offset like `(X0, Y0) = (100.00, 100.00)` mm, add it: `(100 + X_sc, 100 - Y_sc)`.)*

| Feature / RefDes | SolidCraft `(X, Y)` (mm) | KiCad Rel. `(X, Y)` (mm) | KiCad Offset `(100,100)` | Note / Clearance |
|---|---:|---:|---:|---|
| `U5` (`PMW3360` optical axis) | `(0.00, 0.00)` | `(0.00, 0.00)` | `(100.00, 100.00)` | `12.0×12.0 mm` PCB cutout centered here |
| `J1` (`TYPE-C-31-M-12` body center) | `(0.00, +53.83)` | `(0.00, -53.83)` | `(100.00, 46.17)` | Front mating face at `Y_sc = +57.50` (`Y_kc = 42.50`) |
| `SW1` (`D2FC-F-7N` Left) | `(-17.50, +35.00)` | `(-17.50, -35.00)` | `(82.50, 65.00)` | Plunger at `Y_sc = +38.50` (`Y_kc = 61.50`) |
| `SW2` (`D2FC-F-7N` Right) | `(+17.50, +35.00)` | `(+17.50, -35.00)` | `(117.50, 65.00)` | Plunger at `Y_sc = +38.50` (`Y_kc = 61.50`) |
| `ENC1` (11 mm encoder) | `(-7.20, +30.00)` | `(-7.20, -30.00)` | `(92.80, 70.00)` | Shaft faces `+X` across scroll slot |
| `SW3` (`CMI627301D07` Middle) | `(+8.50, +30.00)` | `(+8.50, -30.00)` | `(108.50, 70.00)` | Under right scroll cradle pad |
| `U1` (`RP2040` QFN-56) | `(0.00, -18.00)` | `(0.00, +18.00)` | `(100.00, 118.00)` | Below future battery bay (`Z_top = 7.50 mm < 9.00`) |
| `PCB_M1..M4` (`Ø2.3 mm` NPTH/PTH) | `(±19.50, -26.50)`, `(±19.50, +23.50)` | `(±19.50, +26.50)`, `(±19.50, -23.50)` | `(80.5/119.5, 126.5/76.5)` | Exact concentric match to lower chassis standoffs |
| Main Deck `Edge.Cuts` | `X=±23.0, Y=-30.5..+43.0` | `X=±23.0, Y=-43.0..+30.5` | `X=77..123, Y=57..130.5` | `R=3.0 mm` outer corners |
| Nose Tongue `Edge.Cuts` | `X=±14.5, Y=+43.0..+57.5` | `X=±14.5, Y=-57.5..-43.0` | `X=85.5..114.5, Y=42.5..57` | Bypasses `SB_FL/FR (±20.0, +48.0)` |
| Scroll Wheel Slot Cutout | `X=±5.0, Y=+16.5..+43.0` | `X=±5.0, Y=-43.0..-16.5` | `X=95..105, Y=57..83.5` | `10.0×26.5 mm` |

**Height Envelope Keep-Outs (CRITICAL for SolidCraft 3D ECAD-MCAD):**
- Rear zone under `battery_keepout` (`X = ±12.0, Y_sc = -46.5..-9.5`): **keep component height `≤ 2.2 mm` above `pcb_top_z` (`Z ≤ 8.80 mm`)** so future `602035` LiPo cell (`Z = 9.00..15.50`) drops in cleanly!
- Bottom side (`B.Cu` facing `2.50 mm` under-PCB cavity): **keep SMD height `≤ 1.5 mm` and trim THT switch/encoder pins `≤ 1.5 mm`!**
