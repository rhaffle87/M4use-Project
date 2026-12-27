# OpenSource-Mouse V2 — Portable C11 Firmware Core & Zephyr/NCS Scaffolding

**License:** MIT (matching repository root `LICENSE`) — zero proprietary sensor SROM blobs are included.

This directory contains a **host-verified, strict-C11 portable firmware core** aligned with the frozen Stage V2-1 specs (`v2/Documentation/electrical_architecture.md`, `v2/Documentation/component_specifications.md`, `v2/Documentation/power_budget.md`) plus **unbuilt Zephyr / nRF Connect SDK (`NCS v3.2.0` target) scaffolding** for the `Raytac MDBT50Q-1MV2` (`nRF52840`).

> **Honest status:** Neither `west`, `arm-none-eabi-gcc`, nor the Nordic nRF Connect SDK is installed in this local Windows host environment. Only host C11 builds, CTest suites, and GCC `-fanalyzer` static analysis were executed here. No embedded image has been compiled, flashed, or bench-tested on physical V2 hardware.

## Directory Layout

```text
v2/Electronics/Firmware/
├── CMakeLists.txt                              # Strict C11 host build + CTest + optional -fanalyzer
├── README.md
├── include/
│   ├── mouse_policy.h                          # DPI steps, bilateral 7-btn mapping, transport selector
│   ├── mouse_v2_core.h                         # Debounce, quadrature, SW_MODE, flush, residual HID packer
│   ├── lp5018_ctrl.h                           # TI LP5018RSMR reg map & current-limited 6-flank RGB FSM
│   └── power_mgr.h                             # TI BQ24074RGTR + 103AT NTC + USB500 + LiPo interlocks
├── src/
│   ├── mouse_policy.c
│   ├── mouse_v2_core.c
│   ├── lp5018_ctrl.c
│   └── power_mgr.c
├── tests/
│   ├── test_policy.c                           # 1,675 checks
│   ├── test_core.c                             #   275 checks
│   ├── test_lp5018.c                           #   283 checks
│   └── test_power_mgr.c                        #   282 checks
└── zephyr/                                     # Unbuilt NCS target scaffolding (no main.c / SROM yet)
    ├── CMakeLists.txt
    ├── prj.conf
    └── boards/
        └── mouse_v2_nrf52840.overlay           # MDBT50Q-1MV2 pin map from electrical_architecture.md
```

## Module Contracts

1. **`mouse_policy.{h,c}`** — DPI lookup/cycle (`400 / 800 / 1600 / 3200 / 6400` CPI, default index `1 = 800`); 7-button bilateral mapping (`AMBIDEXTROUS`, `RIGHT`, `LEFT`; unknown bit 7 ignored, invalid mode returns `0`); stateless tri-mode transport selector (`USB > AUTO(RF>BLE) / RF / BLE / NONE`; USB requires `present && configured && !suspended`).
2. **`mouse_v2_core.{h,c}`** — Independent 8-channel (7 buttons + DPI) eager debouncer with wrap-safe `uint32_t` lockout window; Gray-code quadrature scroll decoder with diagonal-jump noise rejection and selectable inversion/counts-per-detent; active-low SP3T `SW_MODE` (`MODE_RF_N`/`MODE_BLE_N`) decoder with contradictory-low fault flag; all-buttons-up flush on hand-mode change, transport switch, or link loss (discarding stale motion on link loss); residual-preserving symmetric 16-bit XY (`[-32767, +32767]`) + 8-bit wheel (`[-127, +127]`) 6-byte little-endian HID report packer (`[buttons, dx_lo, dx_hi, dy_lo, dy_hi, wheel]`).
3. **`lp5018_ctrl.{h,c}`** — Verified TI `LP5018RSMR` I2C register map (`0x28` for `ADDR1=ADDR0=GND`, broadcast `0x3C`, `DEVICE_CONFIG0` `0x00` `Chip_EN=0x40`, `DEVICE_CONFIG1` `0x01`, `LED0..5_BRIGHTNESS` `0x07..0x0C`, `OUT0..17_COLOR` `0x0F..0x20`, `RESET` `0x27=0xFF`); strictly **OFF by default** (`RGB_EN=false`, `Chip_EN=0`); `LP5018_ZONE_REAR_HALO` rejected with `LP5018_ERR_UNPOWERED_ZONE` (rear U-halo unpowered in V2 hardware); conservative integer ceiling current model (`RIREF=14.7 kOhm` -> `5 mA/ch`, `90 mA` max white, `12 mA` battery cap, `0 mA` suspend/low-bat/thermal-off); glitch-free write order (`CFG1 -> BRIGHTNESS -> COLOR -> CFG0(Chip_EN)`); automatic `RGB_EN` shutoff on any I2C error.
4. **`power_mgr.{h,c}`** — TI `BQ24074RGTR` `EN2/EN1` truth table (`USB100`, `USB500`, `ILIM`, `SUSPEND`); fail-safe `CHARGE_ARM` (`~CE` gate) defaulting **disarmed**; `103AT` NTC thermal window with firmware hysteresis (`2.0..45.0 C` arm window, `5.0..42.0 C` resume, open/short/missing faults); USB-500mA (`450 mA` min hardware limit) budget interlock reserving `167 mA` (`RISET=5.90 kOhm, 1%` corner) and dynamically trimming RGB headroom (or disarming charge + zeroing RGB when over budget); protected `>=340 mAh` cell qualification gate (`<=0.5 C` rule); unconfigured-USB RGB shutoff to protect `USB100`; `1S` LiPo voltage thresholds with hysteresis (`<=3200 mV` critical, `<=3450 mV` low, `>4250 mV` OVP, `<2500 mV` charge lockout); unresolved batteryless USB suspend corner guard (`PWR_FAULT_BATTERYLESS_SUSPEND`, holds `USB100` instead of opening input FET); `SENSOR_RAIL_EN` (`TLV75519P`) and `BATTERY_DIV_EN` gating.
5. **`zephyr/`** — Baseline `prj.conf`, `CMakeLists.txt`, and `boards/mouse_v2_nrf52840.overlay` mapped strictly to `v2/Documentation/electrical_architecture.md`. Note: `P0.04,05,09,10,19,28..31` and `P1.00,03..07` are left unallocated (`NC` per `electrical_architecture.md`, superseding earlier proposed allocations in `pin_budget.csv`).

## Reproduce Host Verification (Windows PowerShell 5.1)

Requires `MinGW GCC 15.2.0` (`C:/ProgramData/mingw64/mingw64/bin`), `CMake >= 3.20`, and `Ninja`. Out-of-source temp build directories are used so no build artifacts remain in the repository.

```powershell
$env:Path = "C:\ProgramData\mingw64\mingw64\bin;" + $env:Path
$src = "e:\Projects\3d-mouse\OpenSource-Mouse\v2\Electronics\Firmware"
$rel = "$env:TEMP\mouse_v2_fw_release"
$ana = "$env:TEMP\mouse_v2_fw_analyzer"

# 1. Release build + CTest (strict C11: -Wall -Wextra -Wpedantic -Werror -Wconversion -Wshadow)
cmake -S $src -B $rel -G Ninja -DCMAKE_BUILD_TYPE=Release
cmake --build $rel --parallel
ctest --test-dir $rel --output-on-failure --verbose

# 2. Debug + GCC -fanalyzer static analysis + CTest
cmake -S $src -B $ana -G Ninja -DCMAKE_BUILD_TYPE=Debug -DMOUSE_V2_ENABLE_ANALYZER=ON
cmake --build $ana --parallel
ctest --test-dir $ana --output-on-failure --verbose

# Clean up temp dirs
Remove-Item -Recurse -Force $rel, $ana
```

## Verified Host Results

- **Compiler / Tools:** GNU C `15.2.0` (MinGW-w64), CMake `4.1.2`, Ninja `1.13.0`
- **Strict Flags:** `-std=c11 -Wall -Wextra -Wpedantic -Werror -Wconversion -Wshadow` (0 warnings, 0 errors)
- **Static Analysis:** GCC `-fanalyzer` enabled across all 4 library modules and 4 test executables (0 warnings, 0 errors)
- **CTest (Release & Analyzer):** **4/4 executables passed; `2,515` total checks**
  - `test_policy`: `1,675` checks PASS
  - `test_core`: `275` checks PASS
  - `test_lp5018`: `283` checks PASS
  - `test_power_mgr`: `282` checks PASS

## Remaining Work for Physical Hardware Bring-Up

1. Install NCS `v3.2.0` (`west` + `arm-none-eabi-gcc`) and validate `zephyr/prj.conf` + `zephyr/boards/mouse_v2_nrf52840.overlay` bindings against the exact installed Zephyr release.
2. Implement `zephyr/src/main.c` integrating mutually exclusive BLE HIDS / 2.4 GHz ESB PTX, USB HID Boot+Report, hardware SPI/I2C/SAADC adapters, and an authorized optical sensor driver (no proprietary SROM committed).
3. Bench-verify `BQ24074` charging thermals, `103AT` NTC cutout/resume, batteryless USB suspend corner, `LP5018` `Vf` headroom at `5 mA/ch`, sleep current, RF range/regulatory compliance, and end-to-end HID latency on the physical V2 PCB spin.
