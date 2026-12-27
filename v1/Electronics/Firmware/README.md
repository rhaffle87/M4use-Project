# V1 Wired Firmware (`RP2040` + `PMW3360DM-T2QU`)

2026-12-27 · **MIT License (project-owned code)** · **software verification PASS; no hardware flashed or bench-tested**

Promoted from the audited 2026-12-22 validation scaffold and upgraded to match [`pin_mapping.md`](pin_mapping.md), [`firmware_architecture.md`](firmware_architecture.md), and [`usb_hid_specification.md`](usb_hid_specification.md). Existing specification `.md` files were kept intact.

## Implementation Summary

- **USB HID Boot + Report Mouse (`src/usb_descriptors.c`, `src/main.c`, `src/mouse_core.c`):**
  - `bInterfaceClass = 0x03`, `bInterfaceSubClass = 0x01` (Boot), `bInterfaceProtocol = 0x02` (Mouse), `EP1 IN = 0x81`, Interrupt, `wMaxPacketSize = 8`, `bInterval = 1` (`1 ms` polling request), `bMaxPower = 100` (`200 mA`, unmeasured).
  - 64-byte Report descriptor (Report ID-free: 5 buttons + 3-bit pad, 16-bit LE signed `dx/dy`, 8-bit signed `wheel`).
  - `tud_hid_set_protocol_cb()` switches between **3-byte Boot Mouse** (`buttons [0..2], int8 dx, int8 dy`) and **6-byte Report Mouse** while preserving pending wheel and Back/Forward button states.
  - Residual accumulation preserves deltas across busy/rejected USB report slots up to explicit `int32` saturation.
  - Development-only USB ID gate: without `MOUSE_DEVELOPMENT_USB_IDS=ON`, CMake requires valid 4-hex-digit `MOUSE_USB_VID` and `MOUSE_USB_PID` (neither `0x0000` nor `0xFFFF`). Dev mode uses unassigned TinyUSB example IDs `0xCAFE:0x4000` with a CMake warning — **never distribute with dev IDs**.
- **Inputs & Status LED (`src/main.c`, `src/mouse_core.c`):**
  - Active-low buttons (`GPIO6..11`: Left, Right, Middle, Back, Forward, DPI) with eager zero-latency debounce (`6 ms` per-channel lockout) sampled on a nominal `250 us` repeating timer.
  - Quadrature scroll wheel (`GPIO12..13`) state machine with configurable `MOUSE_WHEEL_TRANSITIONS` (`2` or `4`, default `4`) and `MOUSE_WHEEL_DIRECTION` (`1` or `-1`, default `1`) — **uncalibrated until bench-tested**.
  - Non-blocking `LED_STATUS` (`GPIO14`, active-high): OFF at idle/ready, `1/2/3` x `80 ms` pulses on DPI press (`800/1600/3200`), slow `100/900 ms` blink on `PMW_NEEDS_AUTHORIZED_SROM`, fast `100/100 ms` blink on fault.
- **PMW3360 SPI Mode 3 Driver (`src/pmw3360.c`, `src/pmw_pico.c`, `include/pmw3360.h`):**
  - `SPI0` Mode 3 (`CPOL=1, CPHA=1`), 8-bit MSB-first, `1.0 MHz` (strictly `<= 2.0 MHz`).
  - Default build leaves `GPIO0..5` untouched (`MOUSE_ENABLE_PMW_PROBE=OFF`).
  - Probe build (`-DMOUSE_ENABLE_PMW_PROBE=ON -DMOUSE_SENSOR_CIRCUIT_REVIEWED=ON`) executes reset (`>= 1 ms` low, `>= 50 ms` settle), SPI port toggle, `Power_Up_Reset` (`0x3A=0x5A`, `>= 50 ms`), motion register drain (`0x02..0x06`), and `Product_ID` (`0x00 == 0x42`) + `Inverse_Product_ID` (`0x3F == 0xBD`). Without an external SROM header, it stops safely at **`PMW_NEEDS_AUTHORIZED_SROM`** and links **zero** SROM upload/data or `Motion_Burst` symbols.
  - Clean external SROM hook via `-DMOUSE_EXTERNAL_SROM_HEADER=/path/to/authorized_srom.h`: `Config2=0x00` -> `SROM_Enable` (`0x13`: `0x1D`, `>= 10 ms`, `0x18`) -> single-CS `SROM_Load_Burst` (`0x62`, `>= 15 us` inter-byte gap) -> `SROM_ID` (`0x2A`) non-zero check (plus optional CRC-16-CCITT verification) -> `Config1` (`0x0F`, `800/1600/3200` CPI -> `7/15/31`) + `Lift_Config` (`0x63`, default `0x02` = 2 mm) -> `Motion_Burst` (`0x50`, 12-byte read with `t_SRAD_MOTBR >= 35 us`), axis sign/swap transform (`+X` right, default `Y` inverted for HID `+Y` down), and residual accumulation.
  - **Zero proprietary PixArt SROM data is committed to this repository.**
- **Standalone UF2 Generator (`scripts/bin2uf2.py`):**
  - Pure-Python MIT script converting raw RP2040 `.bin` to `.uf2` (family ID `0xe48bff56`, flash base `0x10000000`) with round-trip verification — no `picotool` required. Wired into CMake `POST_BUILD`.

## Verification Results (2026-12-27, software-only)

- **Host C11 CTest** (`MinGW GCC 15.2.0`, `-std=c11 -Wall -Wextra -Werror -Wpedantic -Wconversion -Wshadow`): **1/1 test (`10,781` checks) PASS** — debounce, quadrature, DPI/Config1 math, 6B Report & 3B Boot + 5000-step mixed conservation, 64B HID descriptor parser, axis transform, LED state machine, PMW SPI framing/delays/reentry/faults, 4094B mock SROM upload (`>= 15 us` gap) & CRC/ID faults, and 12B `Motion_Burst` (`>= 35 us` gap) + byte faults.
- **Static analysis** (`-fanalyzer` with strict warnings as errors): PASS on `src/mouse_core.c`, `src/pmw3360.c`, `tests/test_logic.c`.
- **KiCad XML pin check** (`kicad-cli 10.0.9` read-only exports + `scripts/evidence.py pins`): **15/15 GPIO mappings PASS** (SPI0, sensor IRQ/reset, 6 buttons, side PCB connector/switches, encoder + pull-ups, `LED_STATUS`, sensor rails, `W25Q16JVUXIQ`, `12 MHz` crystal).
- **Python checks** (`py_compile` + `ruff check scripts`): **PASS** (0 issues).
- **CMake gate rejections** (`scripts/validate.py gates`): **4/4 expected exit-1 rejections PASS** (`missing_usb_identity`, `probe_without_review`, `bad_wheel_setting`, `reserved_usb_identity`).
- **ARM RP2040 Builds** (`ARM GNU 10.3-2021.10`, `Pico SDK 2.1.1` `bddd20f9...`, `TinyUSB` `86ad6e56...`, `scripts/evidence.py binary`): **3/3 PASS** with `-ffunction-sections -fdata-sections`, `boot2 = 256 B` (`03000218` generic `03h`), `runtime_init_clocks` verified, real TinyUSB+DCD+`tud_hid_set_protocol_cb` symbols, and UF2 round-trip verified:

| Variant | `.text` / `.bin` (B) | `.bss` (B) | `.elf` (B) | `.uf2` (B / blocks) | UF2 SHA-256 |
|---|---:|---:|---:|---:|---|
| `rp2040` (default, no probe) | `20,552` | `2,864` | `640,436` | `41,472` (`81`) | `798e8a44c3b23185d09f9638c7f0df70dd1f27b3f108e8be5090da6e01ccfad3` |
| `rp2040_probe` (no SROM) | `22,336` | `2,864` | `686,496` | `45,056` (`88`) | `9fe7822450b611e3bc0bd9940ce3ec072f9fa8464093ea0833214d2e6a5a7430` |
| `rp2040_mock_srom` (synthetic compile test only) | `24,048` | `2,864` | `689,000` | `48,128` (`94`) | `fb0155ec3c107f3b0db1f648565ad458101ec67c400fe2d3e0b13bf668db8dac` |

> **WARNING:** `rp2040_mock_srom` uses a synthetic 64-byte dummy pattern generated inside gitignored `build/mock_srom/mock_srom.h`. It is **NOT** PixArt firmware and must **NEVER** be flashed to hardware. All physical checks in [`BENCH_ACCEPTANCE.md`](BENCH_ACCEPTANCE.md) remain **NOT RUN**.

## Reproduce

Run from `OpenSource-Mouse/v1/Electronics/Firmware/` (adjust dependency paths if different):

```powershell
python -X utf8 scripts/validate.py host --host-bin C:/ProgramData/mingw64/mingw64/bin
python -X utf8 scripts/validate.py analysis --host-bin C:/ProgramData/mingw64/mingw64/bin
& "C:/Program Files/KiCad/10.0/bin/kicad-cli.exe" sch export netlist --format kicadxml --output evidence/main.xml ../KiCad/mouse_electronics.kicad_sch
& "C:/Program Files/KiCad/10.0/bin/kicad-cli.exe" sch export netlist --format kicadxml --output evidence/side.xml ../KiCad/side_pcb/mouse_side_pcb.kicad_sch
python -X utf8 scripts/evidence.py pins
python -X utf8 scripts/validate.py target --sdk E:/Temp/opencode/v1-fw-deps/pico-sdk --toolchain E:/Temp/opencode/v1-fw-deps/toolchain/gcc-arm-none-eabi-10.3-2021.10
python -X utf8 scripts/validate.py gates --sdk E:/Temp/opencode/v1-fw-deps/pico-sdk --toolchain E:/Temp/opencode/v1-fw-deps/toolchain/gcc-arm-none-eabi-10.3-2021.10
python -X utf8 scripts/evidence.py binary
python -m py_compile scripts/validate.py scripts/evidence.py scripts/bin2uf2.py
python -m ruff check scripts
```

## Key Documents

- [`BENCH_ACCEPTANCE.md`](BENCH_ACCEPTANCE.md) — physical bench checklist (**all NOT RUN**)
- [`RIGHTS.md`](RIGHTS.md) — MIT license, Pico SDK/TinyUSB notices, SROM & USB ID blockers
- [`LICENSE`](LICENSE) — MIT License + third-party notices
