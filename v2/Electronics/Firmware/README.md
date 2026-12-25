# Host-tested firmware policy starter

This is a portable C11 **policy library**, not flashable nRF firmware. No SDK, BLE/ESB/USB stack, USB descriptor, optical driver/SROM, board configuration or receiver image is included. It never accesses hardware, enables charging or initializes a sensor. No cryptographic code is included.

## Implemented contract

- `mouse_policy_dpi(index)` returns `[400,800,1600,3200,6400]` CPI; default index 1 is 800. Invalid `uint8_t` indices return 800.
- `mouse_policy_next_dpi_index(index)` wraps 4→0; invalid indices reset to 1. Feed it one **debounced press event**, not a raw sampled button level. It does not program sensor registers.
- `mouse_policy_map_buttons(mode, pressed)` maps seven physical switch bits to HID button usages 1–7. AMBIDEXTROUS exposes both side pairs. RIGHT uses left-side back/forward; LEFT swaps primary/secondary and uses right-side back/forward. Unknown input bit 7 is ignored; invalid hand modes release all buttons. DPI is separate from this bitmap.
- `mouse_policy_select_transport(preference, links)` returns ready USB first, otherwise RF/BLE according to preference. USB must be present, configured and not suspended. AUTO uses RF before BLE. Explicit RF/BLE never falls back to the other radio. Invalid preference disables wireless, but does not suppress ready USB. No ready path returns NONE.

Defaults are compile-time constants; no persistent settings storage exists. Selection is stateless and O(1), as are DPI lookup/advance and button mapping. No memory allocation or vendor dependencies. The caller must synchronize settings/events and validate any externally stored enum before normal use.

## Reproduce on this Windows host

From the project root in PowerShell, using the existing GCC/MinGW and CMake:

```powershell
cmake -S Revision_V2/Electronics/Firmware -B E:/Temp/opencode/mouse-v2-research/host-build -G "MinGW Makefiles" -DCMAKE_BUILD_TYPE=Release
cmake --build E:/Temp/opencode/mouse-v2-research/host-build --parallel 2
ctest --test-dir E:/Temp/opencode/mouse-v2-research/host-build --output-on-failure --verbose
```

On other hosts, use a compiler-appropriate generator and an out-of-source build directory. The CMake target enables strict warnings as errors (`-Wall -Wextra -Wpedantic -Werror -Wconversion -Wshadow` with GCC; `/W4 /WX` is configured for MSVC but **not tested here**). Tests use explicit failure checks, not C `assert`, so Release/NDEBUG does not remove them.

Actual host run: GNU C 15.2.0, Release build, **1/1 CTest passed; 1,675 checks**. Coverage is exhaustive for all 256 possible DPI indices; 3 hand modes × 256 masks (384 physical combinations plus their unknown-bit variants); 3 wireless preferences × 32 link states (96 cases), plus invalid-enum cases and DPI cycling. The test oracle uses explicit HID-usage mappings and independent link-state truth-table logic. This is logical input-domain coverage, **not measured compiler branch coverage** or hardware validation.

## Embedded work still required

1. Install the researched NCS v3.2.0 toolchain/manifest; build the documented USB, BLE HIDS and ESB PTX/PRX samples independently for `nrf52840dk/nrf52840`. Neither `west` nor `arm-none-eabi-gcc` was available in this session. No embedded build was attempted or passed.
2. Obtain authorized sensor documentation/initialization data and rights; implement power-sequenced SPI, CPI setting, motion interrupts, polling/accumulation and lift detection against actual hardware.
3. Implement GPIO debounce, encoder, seven-button descriptors, signed motion/wheel reports and host settings. Flush all-buttons-up on host/hand changes and link loss; do not retain a held button when its mapping changes.
4. Implement actual mutually exclusive radio ownership and the project's matched receiver protocol with retry deduplication, input validation, button-release timeout and provisioning. The pure selector does not create links or make simultaneous BLE/ESB operation safe.
5. Add qualified power/USB-state, temperature/protection supervision and measured RGB current budgets. **USB routing readiness is not permission to charge or draw 500 mA.** Hardware safety interlocks and the batteryless suspend/reset corner remain open. RGB defaults off by proposed system policy; this library contains no LED driver or current limiter.
6. Target-build and bench-test both images. Host tests cannot prove report latency/rate, optical tracking, wireless security/range, USB charging interoperability, battery safety, sleep current or RF approval.
