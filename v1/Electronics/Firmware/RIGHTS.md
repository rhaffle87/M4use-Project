# Rights and distribution disposition

2026-12-26 · **software source promoted under MIT; NOT cleared as a finished hardware/SROM firmware product**

## Project-owned firmware source license: MIT

Consistent with the repository root [`OpenSource-Mouse/LICENSE`](../../../LICENSE) (dual-scope model: CERN-OHL-P v2 for hardware/CAD/PCB/docs, MIT for software/scripts), original source files, tests, CMake files, and Python scripts under `v1/Electronics/Firmware/` are licensed under the **MIT License**. See [`LICENSE`](LICENSE) in this directory.

## Dependencies linked externally (not vendored)

- **Pico SDK 2.1.1** (`bddd20f928ce76142793bef434d4f75f4af6e433`, `https://github.com/raspberrypi/pico-sdk`): **BSD-3-Clause**, Copyright Raspberry Pi (Trading) Ltd. Retain notices/conditions/disclaimer and per-file attributions (including boot stage 2) in any source or binary redistribution.
- **TinyUSB** (`86ad6e56c1700e85f1c5678607a762cfe3aa2f47`, `https://github.com/hathach/tinyusb`): **MIT License**, Copyright (c) 2019 Ha Thach (tinyusb.org). Retain copyright and permission notice in copies or substantial portions.
- **ARM GNU 10.3-2021.10** supplies compiler/newlib/GCC runtime libraries. Before distributing compiled binaries, complete a link-map-based inventory and include all applicable GCC runtime exception and newlib notices.
- Host build/verification tools (MinGW GCC, CMake, Ninja, Python, Ruff, KiCad CLI) are external and not redistributed.

Generated ELF, BIN, and UF2 files in `build/` link third-party SDK/TinyUSB/toolchain code and are local verification artifacts only, not a cleared public release package.

## Proprietary PixArt SROM: NOT committed to this repository

- **Zero proprietary PixArt SROM bytes** are committed, copied, embedded, or redistributed in this repository.
- The driver provides a clean compile-time external hook (`-DMOUSE_EXTERNAL_SROM_HEADER=/path/to/authorized_srom.h`). When unset (the default), probe builds stop safely at `PMW_NEEDS_AUTHORIZED_SROM` and emit no SROM symbols.
- `scripts/validate.py target` generates a **synthetic dummy byte pattern** inside `build/mock_srom/mock_srom.h` (gitignored, outside `src/`/`include/`) solely to compile-check the `pmw_upload_srom()` -> `Config1` -> `Lift_Config` -> `Motion_Burst` code path. That synthetic file is **not** PixArt firmware and must **never** be flashed to hardware.
- Before shipping or flashing optical tracking firmware, obtain an authorized PMW3360 SROM image, verify its license/redistribution terms, and keep proprietary blobs out of public version control unless explicitly authorized by the rights holder.

## QMK reference

No QMK source files or QMK SROM arrays were copied into or linked with this firmware.

## USB identity: development-only gate

- No VID/PID allocation is claimed. Draft `0x1209:0x0001` from `usb_hid_specification.md` is not adopted in code.
- Without explicit `-DMOUSE_DEVELOPMENT_USB_IDS=ON`, CMake rejects builds missing a valid 4-hex-digit non-zero/non-`0xFFFF` `MOUSE_USB_VID` and `MOUSE_USB_PID`.
- With `MOUSE_DEVELOPMENT_USB_IDS=ON`, builds use unassigned TinyUSB example IDs **`0xCAFE:0x4000`** with a loud CMake warning. Obtain an authorized VID/PID before public release or distribution.

## Hardware and bench status

No firmware artifact here has been flashed to physical silicon or bench-tested. All items in [`BENCH_ACCEPTANCE.md`](BENCH_ACCEPTANCE.md) remain `NOT RUN`. Passing host tests, static analysis, and ARM compilation do not grant fabrication, electrical-safety, USB-IF, or optical-performance approval.
