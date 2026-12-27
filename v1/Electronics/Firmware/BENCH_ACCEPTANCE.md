# Bench acceptance — all physical items NOT RUN

2026-12-26 · no hardware available · **not authorization to power, flash, fabricate, or order**

Checkboxes below are future acceptance gates, not a test record. An authorized engineer must first approve the circuit, fixture, instrumentation, supply limits, and safe stop conditions. Record board/BOM revision, actual parts/stepping, software configuration and binary digest, operator/date, instrument setup, raw traces, numerical results, and a pass/fail decision for every check. Never replace “not run” with a compiler result.

## 0. Prerequisites before any powered work

- [ ] Resolve or explicitly disposition hardware/layout/BOM HOLDs (sensor/lens/package/reference circuit, symbol authority and pin endpoints, layout/USB/power placement, and supplier stackup/design-rule/assembly policy). Firmware cannot close these.
- [ ] Confirm exact assembled `U1` RP2040, `U2` W25Q16JVUXIQ, `Y1` 12 MHz, `U5` PMW3360DM-T2QU and lens against qualified documents. Verify continuity and absence of shorts on power, all used GPIO, USB, reset/BOOTSEL, SWD, and flash pins using an approved unpowered procedure.
- [ ] Approve actual supply tolerances, ramp/current limits, and absolute maxima for each populated component. Expected rail names are `3.3 V` and `1.9 V`; treat `U5` `VDDPIX` as an output, not an external supply input.
- [ ] Resolve USB VID/PID permission for bench use and release licensing/SROM decisions. Compile-only development IDs (`0xCAFE:0x4000`) and `MOUSE_SENSOR_CIRCUIT_REVIEWED=ON` do not satisfy this gate.
- [ ] Approve recovery/flashing procedure and fixture pin order. Drag-and-drop UF2 (`mouse_v1.uf2`, family `0xe48bff56`) is generated via `scripts/bin2uf2.py` and verified by round-trip against `.bin`, **not yet flashed to physical RP2040 bootrom**. Start only with a separately authorized default/no-probe image.

## 1. Power, boot, and default non-interference

- [ ] Use the engineer-approved current-limited setup; measure startup/running rails, ramp, temperature, current, and absence of backpower against pre-approved limits.
- [ ] Demonstrate cold boot, reset, and recovery with the exact flash population and crystal. Confirm `120 MHz` system / `48 MHz` USB clocks by measurement; firmware constants are not measured clocks.
- [ ] Verify standard `03h` flash reads/divider 4 (nominal `30 MHz` after system startup) across approved operating conditions.
- [ ] Verify application code does not drive sensor `GPIO0..5` in the default build; distinguish board pull-ups/reset defaults from active firmware drive. Verify `GPIO14` (`LED_STATUS`) remains OFF at idle and emits `1/2/3` short `80 ms` pulses on DPI button presses.

## 2. USB enumeration, Boot+Report protocol, and controls

- [ ] Capture actual device/configuration/HID/report/string descriptors. Expect: `EP0 = 64 B`; HID `bInterfaceClass = 0x03`, **`bInterfaceSubClass = 0x01`, `bInterfaceProtocol = 0x02`** (Boot Mouse); `EP1 IN = 0x81`, Interrupt, `wMaxPacketSize = 8`, `bInterval = 1`; report descriptor = `64 B`; Report-mode payload = `6 B` (no Report ID); no remote-wakeup advertisement (`bmAttributes = 0x80`). Confirm approved VID/PID.
- [ ] Verify BIOS/UEFI or host **`SET_PROTOCOL(0 = Boot)`** switching to **3-byte Boot Mouse format** (`buttons [bits 0..2], int8 dx, int8 dy`), and **`SET_PROTOCOL(1 = Report)`** switching back to **6-byte Report Mouse format** without losing pending wheel or Back/Forward button states.
- [ ] Verify five buttons and wheel in the actual OS/HID parser on target Windows/Linux/macOS versions; test reconnect, reset, hubs, and suspend/resume.
- [ ] Exercise `GET_REPORT` (ID `0`, `INPUT`) in both Boot (`3 B`) and Report (`6 B`) modes, short lengths, `SET_IDLE`/`GET_IDLE`, and reset/re-enumeration idle/protocol reset. Confirm `GET_REPORT` returns current buttons and zero relative deltas without draining interrupt-report residuals.
- [ ] Measure pre-configuration, configured, suspend, and reconnect current against USB requirements and approved power budget. Descriptor `200 mA` (`bMaxPower = 100`) is unmeasured; low-power suspend is not implemented.

## 3. Inputs, scheduling, and backpressure

- [ ] Capture nominal **`250 us`** sampling cadence and jitter while USB is idle/busy and during authorized sensor SPI activity.
- [ ] For all six active-low channels (`GPIO6..11`), verify press/release, eager first-sample response, `6 ms` lockout, independent simultaneous inputs, bounce waveforms, held-at-start input, and reconnect snapshot.
- [ ] For the fitted encoder (`GPIO12..13`), compare electrical transitions and emitted wheel counts in both directions, reversals, bounce, and max wheel speed. Select `MOUSE_WHEEL_TRANSITIONS` (`2` or `4`) and `MOUSE_WHEEL_DIRECTION` (`1` or `-1`) from bench data.
- [ ] Verify one DPI preset-index advance per accepted press through `800 -> 1600 -> 3200 -> 800` (`Config1` values `7 / 15 / 31` when SROM/READY is active) plus `1/2/3` non-blocking `LED_STATUS` pulses.
- [ ] Capture host bus/service/report timing under load. `bInterval = 1` does not guarantee every report completes within `1 ms`.
- [ ] Exercise report backpressure and residual conservation across both Report (`XY +-32767, wheel +-127`) and Boot (`XY +-127`) modes.

## 4. Gated PMW3360 probe — only after separate electrical approval

- [ ] Obtain authoritative PixArt programming confirmation of SPI mode/address semantics, reset/drain/ID sequence, expected IDs, and supply/reset timing.
- [ ] Measure SPI Mode 3 (`CPOL=1, CPHA=1`), 8-bit MSB-first, `1.0 MHz` (strictly `<= 2.0 MHz`); `NCS` setup `>= 120 ns`; ordinary read address/data `>= 160 us`; write hold `>= 35 us`; write/read gaps `>= 180/20 us`.
- [ ] Measure reset-low `>= 1 ms`, post-deassert wait `>= 50 ms`, and post-`Power_Up_Reset` (`0x3A=0x5A`) wait `>= 50 ms`.
- [ ] Confirm `Product_ID` (`0x00`) `== 0x42` and `Inverse_Product_ID` (`0x3F`) `== 0xBD`. Without an authorized external SROM, verify the probe stops at `PMW_NEEDS_AUTHORIZED_SROM` and `LED_STATUS` emits the slow `100 ms ON / 900 ms OFF` pulse (or fast `100 ms ON / 100 ms OFF` on `PMW_ID_MISMATCH` / `PMW_IO_ERROR`).
- [ ] Test absent-sensor/wiring fault behavior on a pre-approved fixture; note Pico SDK blocking SPI transfer has no hardware timeout.

## 5. External SROM, optical runtime, and release — blocked by missing authorized SROM/rights

- [ ] Obtain an authorized PMW3360 SROM image/version and redistribution/use terms. **Do not flash the synthetic `build/mock_srom/mock_srom.h` compile-test image.**
- [ ] With an authorized external SROM header passed via `-DMOUSE_EXTERNAL_SROM_HEADER=...`, verify `SROM_Enable` (`0x13`) `0x1D -> >=10 ms -> 0x18`, single-CS `SROM_Load_Burst` (`0x62`) with `>= 15 us` inter-byte gap, `SROM_ID` (`0x2A`) non-zero match, `Config1` (`0x0F`), and `Lift_Config` (`0x63`).
- [ ] Verify `Motion_Burst` (`0x50`) 12-byte read with `t_SRAD_MOTBR >= 35 us`, axis sign/swap mapping (`+X` right, HID `+Y` down), lens working distance, surface tracking, lift-off distance, and fast-flick tracking.
- [ ] Complete license/notices/link-map inventory, authorized USB VID/PID allocation, USB conformance/suspend qualification, UF2 flashing recovery validation, and explicit design-owner release approval.
