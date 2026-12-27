# Firmware Architecture Specification — OpenSource-Mouse V2 (Split-Arc Nocturne)

**Project:** OpenSource-Mouse V2 (`Raytac MDBT50Q-1MV2` / `nRF52840` + `PMW3360DM-T2QU` baseline + `LP5018RSMR` + `BQ24074RGTR`)  
**Author:** `@helium-research`  
**Date:** 2026-12-27  
**Status:** **Architecture Specification Only** — Portable C11 policy/core logic is built & host-tested separately under `v2/Electronics/Firmware/`; **nRF Connect SDK (`west` / Zephyr) target firmware has NOT been compiled, flashed, or hardware-bench-tested** (no NCS toolchain installed locally, and no proprietary PixArt SROM is committed).

---

## 1. Platform & SDK Baseline

| Component | Baseline Selection | License | Status |
|---|---|---|---|
| **Wireless Target SDK** | **nRF Connect SDK `v3.2.0`** (`sdk-nrf` commit `5dcc6bd39b0fb898431aadf595a5214c9e5466e9`, Zephyr `ncs-v3.2.0`) | `Nordic-5-Clause` (Nordic ICs only) + `Apache-2.0` (Zephyr) | Pinned architecture reference; **not built locally** |
| **Portable Core / Policy** | Standalone C11 (`-Wall -Wextra -Wpedantic -Werror -Wconversion -Wshadow`) in `v2/Electronics/Firmware/` | `MIT` (matching root `LICENSE`) | Host-tested via CTest / MinGW GCC |
| **Radio Transports** | USB 2.0 FS HID + **BLE HOGP** + **Project-specific Nordic ESB** (2.4 GHz PTX → `nRF52840` PRX dongle) | `Nordic-5-Clause` / project MIT | **Mutually exclusive radio ownership** (BLE or ESB, not concurrent!) |

> [!NOTE]
> **Why Mutually Exclusive BLE / ESB?** In NCS `v3.2.0`, Enhanced ShockBurst (ESB) claims exclusive ownership of `RADIO`, timers, PPI, and IRQs. Stopping and releasing one stack (or rebooting into the selected wireless personality) avoids unproven timeslot coexistence complexity for V2 prototypes.

---

## 2. Exact `MDBT50Q-1MV2` Hardware Pin Mapping (`[VERIFIED]` vs KiCad 10 `RF_Module.kicad_sym`)

*(Synced verbatim to frozen Stage V2-1 [electrical_architecture.md](file:///e:/Projects/3d-mouse/OpenSource-Mouse/v2/Documentation/electrical_architecture.md). Dedicated pads: `SWDIO=51`, `SWDCLK=53`, `USB_DM=34`, `USB_DP=35`, `VDD=28`, `VDDH=30`, `VBUS=32`, `DCCH=31`, `GND=1,2,15,33,55`.)*

| Function | GPIO | Module Pad | Dir | Active / Bus | Notes |
|---|---|---:|---|---|---|
| `SENSOR_SCK` | `P0.13` | 37 | Out | SPI0 (`≤2.0 MHz`) | `PMW3360` Mode 3 (`CPOL=1, CPHA=1`) |
| `SENSOR_MOSI` | `P0.14` | 36 | Out | SPI0 | To `U5` Pin 11 |
| `SENSOR_MISO` | `P0.15` | 39 | In | SPI0 | From `U5` Pin 12 |
| `SENSOR_NCS` | `P0.16` | 38 | Out | Active LOW | `10 kΩ` ext PU to `VDD3V3` |
| `SENSOR_MOTION` | `P0.17` | 41 | In | Active LOW IRQ | Wake / motion burst trigger |
| `SENSOR_RESET_N` | `P0.20` | 44 | Out | Active LOW | `10 kΩ` ext PU |
| `I2C_SDA` | `P0.24` | 48 | Bi | I2C0 (`400 kHz`) | `LP5018RSMR` data (`ADDR0/1=GND`) |
| `I2C_SCL` | `P0.25` | 49 | Out | I2C0 (`400 kHz`) | `LP5018RSMR` clock |
| `BTN_MAIN_LEFT` / `RIGHT` | `P0.11` / `P0.12` | 27 / 29 | In | Active LOW | `SW1` / `SW2` (`D2FC-F-7N`) |
| `BTN_MIDDLE` / `BTN_DPI` | `P0.27` / `P0.26` | 16 / 19 | In | Active LOW | `SW3` (`J_WHEEL`) / `SW_DPI` local |
| `ENC_A` / `ENC_B` | `P0.06` / `P0.07` | 22 / 23 | In | Quadrature | `CEN98` 11 mm via `J_WHEEL` |
| `BTN_LEFT_REAR` / `FRONT` | `P1.10` / `P1.11` | 3 / 4 | In | Active LOW | `side_left` via `J_SIDE_L` (RF-near, slow only!) |
| `BTN_RIGHT_REAR` / `FRONT` | `P1.12` / `P1.13` | 5 / 6 | In | Active LOW | `side_right` via `J_SIDE_R` (RF-near, slow only!) |
| `MODE_RF_N` / `MODE_BLE_N` | `P1.14` / `P1.15` | 7 / 8 | In | Active LOW | 3-pos `PCM13` slide switch (`RF / AUTO / BLE`, slow only!) |
| `CHARGER_EN1` / `EN2` | `P0.08` / `P1.08` | 24 / 25 | Out | Slow | Reset PD → `USB100` (`EN2,EN1 = 00`); `01 = USB500` |
| `CHARGE_ARM` | `P1.09` | 26 | Out | Slow | Isolating gate for `BQ24074 ~CE` (never direct 5 V!) |
| `CHARGER_PGOOD_N` / `CHG_N` | `P1.01` / `P1.02` | 61 / 50 | In | Open-drain PU | `CHG` alone is NOT temp approval! |
| `RGB_EN` | `P0.21` | 43 | Out | Active HIGH | Hardware PD → **OFF at boot/reset** |
| `SENSOR_RAIL_EN` | `P0.22` | 46 | Out | Active HIGH | Enables `TLV75519PDBVR` (`1.9 V` domain) |
| `BATTERY_ADC` / `DIV_EN` | `P0.02` / `P0.23` | 11 / 45 | AI / Out | `AIN0` / Gated | `2×100 kΩ` divider gated off in sleep |
| `PACK_TEMP_ADC` | `P0.03` | 9 | AI | `AIN1` | Independent pack temp sense (never loads `TS`!) |
| `LF_XL1` / `LF_XL2` | `P0.00` / `P0.01` | 17 / 18 | Analog | `32.768 kHz` | External LF crystal + `2×12 pF` |
| `RESET_N` | `P0.18` | 40 | In | Active LOW | System reset (`UICR` pin reset) |

---

## 3. Core Policies, Transport Arbitration & Safety State Machines

### 3.1 Transport Priority & Fail-Safe Button Release
- **USB Readiness:** Requires `VBUS` present **AND** host USB enumeration complete **AND** not suspended. A charge-only USB wall brick is **not** USB HID readiness.
- **Arbitration Order:** Ready USB wired HID **always wins** over wireless selector modes. When USB is unavailable:
  - `AUTO` (`MODE_RF_N=1, MODE_BLE_N=1`): chooses ready ESB, else ready BLE.
  - `RF` (`MODE_RF_N=0`): permits ESB only.
  - `BLE` (`MODE_BLE_N=0`): permits BLE HOGP only.
- **All-Buttons-Up Flush:** On any transport switch, hand-mode change, USB disconnect, or ESB receiver link-loss timeout, transmit an explicit **all-buttons-up report** (`buttons = 0, dx = 0, dy = 0, wheel = 0`) and reset accumulated motion residuals to prevent stuck clicks.

### 3.2 Bilateral Hand-Mode & DPI Policy (`mouse_policy.c`)
- **`AMBIDEXTROUS` (default):** Main L/R → Buttons `1/2`, Middle → `3`, Left rear/front → `4/5`, Right rear/front → `6/7` (all 4 side buttons independently mapped!).
- **`RIGHT`:** Main L/R → `1/2`, Middle → `3`, Left rear/front → `4/5`; right flank suppressed to prevent accidental ring-finger clicks.
- **`LEFT`:** Main R/L swapped (`R→1, L→2`), Middle → `3`, Right rear/front → `4/5`; left flank suppressed.
- **DPI Cycle (`SW_DPI`):** Local debounced press cycles **`400 → 800 → 1600 → 3200 → 6400`** (default **`800 CPI`**) and wraps; never alters hand mode or transport state.

### 3.3 `PMW3360` Optical Sensor Bring-Up (`Rev 2B: PAW3395`)
- Power `SENSOR_RAIL_EN = 1` → wait rail settle → SPI Mode 3 (`≤ 2.0 MHz`) → reset sequence → verify `Product_ID (0x00) == 0x42` → optional external authorized 4094-byte SROM upload hook (**no proprietary PixArt SROM committed to repo!**) → `Config1 (0x0F)` CPI → `Motion_Burst (0x50)` 12-byte read (`t_SRAD_MOTBR ≥ 35 µs`) with residual-preserving 16-bit XY deltas.
- **Deep Sleep:** Set `SENSOR_RAIL_EN = 0`, drive SPI outputs high-Z/low to prevent back-powering `VDDIO`.
- **Rev 2B `PAW3395` Migration:** Requires NDA datasheet, authorized SROM rights, and (if `VDDIO = 1.9 V`) fixed-direction dual-rail translation (`SN74AXC4T774` + `SN74AXC2T45`).

### 3.4 `LP5018RSMR` RGB Power-Budget Policy (Default OFF!)
- Boot with `RGB_EN = 0` (`LP5018` hardware shutdown, `~10 µA` typ).
- `RIREF = 14.7 kΩ` sets `5.0 mA/ch` nominal × **18 channels** (`6×` flank RGB LEDs, `3L + 3R`; **rear U-halo is unpowered/reserved in V2**).
- Firmware enforces sum-of-duty current caps:
  - **All-OFF (default)**
  - **Battery mode cap:** **`≤ 12 mA`** average total
  - **Configured USB500 cap:** **`≤ 45 mA`** average total
  - **USB suspend / deep idle / low battery (`< 3.2 V`):** **forced OFF (`RGB_EN = 0`)**

### 3.5 Charger & Battery Safety Policy (`BQ24074RGTR`)
- Default hardware state: `EN2,EN1 = 00` (`USB100`), `CHARGE_ARM = 0` (`~CE` disabled).
- Charging may be armed **only** when: USB500 is enumerated & not suspended, pack is qualified/present, hardware `TS` window (`103AT`, `~0–50 °C` nom.) reports healthy, and secondary firmware temperature check is inside conservative **`5–40 °C`** window.
- **Unresolved Suspend Corner:** As documented in [power_and_safety.md](file:///e:/Projects/3d-mouse/OpenSource-Mouse/v2/Electronics/power_and_safety.md), pulling `EN2,EN1 = 11` (suspend) without a battery can drop `VSYS` and trigger a reset loop — requires bench verification before shipping.
- **ESB Security Note:** Nordic ESB provides CRC/ACK/retry, **not** cryptographic authentication. Production wireless mice must layer reviewed encryption/anti-replay provisioning (e.g., SDK crypto libraries, never custom crypto).
