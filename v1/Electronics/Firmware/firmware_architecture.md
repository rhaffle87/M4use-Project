# Firmware Architecture Specification — OpenSource-Mouse

**Project:** OpenSource-Mouse (`RP2040` + `PMW3360DM-T2QU` Wired USB-C)  
**Author:** `@helium-research`  
**Date:** 2026-12-20  
**Status:** **Specification Only** — Not yet compiled or bench-tested!

---

## 1. Platform Comparison & Recommendation

| Option | License | Polling Latency / Control | Effort & Tooling | Recommendation |
|---|---|---|---|---|
| **`Pico SDK` + `TinyUSB` (C/C++)** | `BSD-3-Clause` + `MIT` | Direct 1000 Hz USB FS control, zero-latency eager debouncing, exact SPI timing (`1 µs` CS-to-SCLK), tiny RAM/flash footprint. | Medium (CMake + `arm-none-eabi-gcc`); clean single repo. | **PRIMARY RECOMMENDATION** for lean, ultra-low-latency open-source mouse firmware. |
| **`QMK Firmware`** | `GPLv2` / `GPLv3` | Built-in `pmw3360` pointing device driver, VIA/keymaps, community ecosystem (used by Ploopy). | Low initial bring-up; larger framework, GPL copyleft. | **SUPPORTED ALTERNATIVE** for users wanting QMK/VIA GUI remapping. |

---

## 2. Boot, Initialization & `PMW3360` SPI Bring-Up Sequence

1. **System Clock & USB Init:** Configure `RP2040` PLL to `120 MHz` or `133 MHz` (from `12 MHz` crystal); initialize `TinyUSB` HID mouse device (`1000 Hz`, `bInterval = 1`).
2. **GPIO & Interrupts:** Configure buttons (`GPIO6..11`) and encoder (`GPIO12..13`) as inputs with pull-ups (hardware `10 kΩ` present). Set `PMW_NCS = 1`, `PMW_NRESET = 1`.
3. **SPI0 Setup:** Configure `SPI0` to **Mode 3 (`CPOL = 1, CPHA = 1`), 8-bit, MSB-first, `f_SCLK = 1.0–2.0 MHz`** (strictly `≤ 2.0 MHz` per datasheet `[VERIFIED]`).
4. **`PMW3360` Power-Up & SROM Upload:**
   - Pulse `PMW_NRESET` LOW `≥ 1 ms`, then wait `≥ 50 ms` (`t_SWW` / wake-up).
   - Toggle `NCS` HIGH → LOW → HIGH (`≥ 40 µs` reset SPI port).
   - Write `0x5A` to `Power_Up_Reset` (`0x3A`), wait `≥ 50 ms`.
   - Read registers `0x02..0x06` to clear motion buffer.
   - Verify **`Product_ID` (`0x00`) == `0x42`** `[VERIFIED]` (halt/blink status LED if mismatch!).
   - Upload **`4094`-byte PixArt SROM** patch (via `SROM_Enable` `0x13` + `SROM_Load_Burst` `0x62`, honoring `≥ 15 µs` inter-byte delay per PixArt app note; check `SROM_ID` `0x2A` non-zero!). *(Note: verify exact SROM license/source before committing binary blob into a public repo.)*
   - Configure default CPI (e.g., `800 / 1600 / 3200 CPI` via `Config1` `0x0F`, step `100 CPI`) and lift-off distance (`Lift_Config` `0x63` — default `2 mm` LOD).
   - Enable `Motion_Burst` (`0x50`) mode.

---

## 3. Main 1000 Hz Polling & Sensor Burst-Read Loop

Every `1 ms` USB SOF / hardware timer tick (or `GPIO4 PMW_MOTION` edge-triggered flag):
1. **Eager Zero-Latency Button Debouncing:**
   - On state change edge (`pressed` or `released`), transmit immediately on the next USB report and lock out further transitions on that button for **`T_debounce = 5–8 ms`** (eliminates double-click chatter without adding input delay on the first edge!).
2. **Quadrature Scroll Wheel Decoding:**
   - State-machine transition table on `(ENC_A, ENC_B)` sampled at `≥ 2–4 kHz` (or PIO state machine / GPIO edge IRQ) prevents false ticks from mechanical bounce; emit `±1` wheel delta per detent (4 transitions or 2 transitions depending on `CEN98`/TTC detent count).
3. **PMW3360 `Motion_Burst` Read (`0x50`):**
   - Assert `NCS = 0`, wait `≥ 120 ns` (`t_NCS-SCLK`), send `0x50`, wait `≥ 35 µs` (`t_SRAD_MOTBR`), clock out **12 bytes** (or minimum 6 bytes: `[Motion, Observation, Delta_X_L, Delta_X_H, Delta_Y_L, Delta_Y_H]`), deassert `NCS = 1`.
   - Combine signed 16-bit little-endian `int16_t dx, dy` and orient signs to match physical `+X` Right / `+Y` Front motion!
   - Accumulate residuals if a report slot is still busy in USB IN endpoint (never drop delta counts!).
4. **Transmit HID Report** via `tud_hid_report()` when any button, wheel, or `dx/dy` changed.

---

## 4. Flashing, Debug & Future Wireless Migration

- **End-User Firmware Update:** Hold `SW4` (`BOOTSEL`) while plugging in USB-C (or pressing `SW5` (`RESET`)), mount `RPI-RP2` mass-storage drive, drag-and-drop `opensource_mouse.uf2`.
- **Developer Debugging:** 3-pin `J3` (`SWCLK`, `GND`, `SWDIO`; value `J_SWD_DNP`) works with Raspberry Pi Debug Probe / CMSIS-DAP + OpenOCD/GDB.
- **Future Wireless Migration (`nRF52840` + `ZMK` / `nRF Connect SDK`):**
  - Replace `U1` (`RP2040`, `7×7 mm`) with `nRF52840` (`aQFN73`, `7×7 mm`) + `PAW3395` low-power sensor on Rev 2 PCB (or plug an external BLE/2.4 GHz radio module onto `J4` `SPI1` + `VBAT_ADC`; value `J_EXP_DNP`!).
  - Target `ZMK` (MIT) or custom `nRF52` ESB 1000 Hz dongle firmware with `602035` LiPo cell in reserved CAD bay (`Z = 9.0..15.5 mm`).

> [!WARNING]
> **Status Disclaimer:** This document specifies firmware architecture only. No C/C++ firmware code has been written, compiled, flashed, or hardware-bench-tested in this phase.
