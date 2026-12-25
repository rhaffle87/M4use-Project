# V2 electronics architecture

Status: researched proposal, 2026-12-22. References S01–S18 resolve in [the source register](../Research/wireless_sources.md). “Selected direction” means an engineering recommendation, not a purchased or qualified component.

## 1. Functional contract

New electronics must support two main clicks, wheel click/rotation, a DPI button behind the wheel, **two independent buttons on each flank**, and symmetric RGB strips. Neither the single-sided canonical side PCB nor its wired RP2040 design meets that contract unchanged.

Use one nRF52840 in the mouse for USB device, BLE HOGP and a project-specific 2.4 GHz mode. The proprietary receiver uses a second nRF52840, receives ESB packets, and enumerates as a USB HID mouse. There is no claim that an arbitrary Nordic, Logitech, Razer or other receiver will work. The 1/2 Mbit/s radio bitrate is not the host report rate or end-to-end latency [S01, S04–S07].

```mermaid
flowchart LR
  USB[USB-C USB2 sink] --> ESD[ESD / input protection]
  ESD --> CHG[BQ24074 power path]
  PACK[Qualified protected 1S pack + NTC] <--> CHG
  CHG --> SYS[VSYS battery or about 4.4 V]
  SYS --> BB[TPS63031 3.3 V]
  BB --> MCU[Raytac nRF52840 module]
  BB --> LDO[Switchable 1.9 V sensor domain]
  LDO --> SENSOR[Conditional PAW3395 + matched lens]
  MCU <--> SHIFT[Fixed-direction level translation]
  SHIFT <--> SENSOR
  BB --> RGB[LP5018 + six discrete RGB emitters]
  MCU --> RGB
  KEYS[8 switches + encoder A/B + mode selector] --> MCU
  ESD -- USB data / host VBUS --> MCU
  MCU -. BLE HOGP .-> HOST[BLE host]
  MCU -. Project ESB .-> RX[nRF52840 receiver]
  RX --> HID[USB HID host]
```

Diagram arrows express functional domains, **not** pin-level circuitry. In particular, USB data does not pass through the battery charger.

## 2. Controller recommendation and supply

MDBT50Q-1MV2 reduces first-prototype RF/crystal assembly risk and exposes ample GPIO. Its verified body is 10.5 × 15.5 × 2.05 mm. Internal 32 MHz crystal and REG1 inductor are documented [S02]. Use the normal-voltage 3.3 V supply configuration: VDD and VDDH on the regulated domain according to the complete Raytac/Nordic reference circuit; **do not** put VSYS, battery, or 5 V on a normal-voltage VDD pin. Supply its VBUS pin from protected host VBUS when attached, not from the battery. Audit DCCH, decoupling and reference-circuit figures before schematic release; those raster figures were not visually validated here [S01–S03].

Reserve P0.00/P0.01 for an external 32.768 kHz crystal/load network, with final crystal/clock configuration and BLE accuracy validation outstanding. Do not assume the module contains this low-frequency crystal. Keep SWD accessible and P0.18 as reset. No external QSPI flash is required by this proposal; bootloader/image sizing still needs a real target build.

## 3. GPIO, controls and HID semantics

[pin_budget.csv](pin_budget.csv) assigns **35 application GPIO**, plus P0.00/P0.01 and P0.18 reserved, leaving **10 of 48** module GPIO unassigned. SWD and USB D+/D− have dedicated pads and are outside that GPIO count. Seven of the application GPIO serve host mouse buttons; DPI is the eighth physical switch and stays local. A two-input wireless-mode selector and two spare safety-monitor allocations are included.

The ten unassigned GPIO include P0.09/P0.10, which default to NFC functions and need the documented UICR configuration before reuse as ordinary GPIO; they are not two extra unrestricted fast-bus pins. Package-level spare count is not a routed escape or connector-fit guarantee.

Fast SPI and I2C use unrestricted P0.13–P0.17, P0.20, P0.21, P0.24 and P0.25. RF-near restricted pads are used only for slow switch/status/ADC signals at standard drive. The CSV's GPIO and module-pad namespaces are intentionally distinct [S02]. ADC sample rate, edge rates and pull currents must be reviewed as well as nominal bus frequency.

Each side board has two switches centred at Y=-4/+14 mm, Z=20 mm. Use mirrored geometry, identical switch effort/travel targets, and independent left/right connectors. Proposed connector signals per side: GND, rear button, front button, GND. Choose keyed orientation and explicitly document mirrored assembly; a mirrored board is not automatically the same pinout. No connector or switch package is qualified here.

Policy modes implemented in the starter:

- **AMBIDEXTROUS** (default): physical left/right main clicks map to HID buttons 1/2; middle to 3; left rear/front to 4/5; right rear/front to 6/7. All four side buttons work independently.
- **RIGHT**: conventional main clicks; left rear/front become back/forward; opposite flank suppressed to avoid accidental ring-finger input.
- **LEFT**: physical right becomes primary, physical left secondary; right rear/front become back/forward; opposite flank suppressed.

HID button usages 4/5 commonly become browser back/forward but host behaviour is not guaranteed. Descriptor must expose seven buttons; starter mapping is **not** a descriptor or USB implementation. DPI cycles 400, 800, 1600, 3200, 6400; a debounced press event must call the policy exactly once. Wheel remains a relative signed axis; no motion-axis inversion is implied by hand mode.

## 4. Sensor decision and stop gate

PAW3395 is the preferred **conditional** candidate: its official page lists 1.7 mA HP / 1.3 mA LP versus PMW3360's 23.4 mA run current [S17, S18]. These are manufacturer operating points, not measured V2 system currents or a matched-condition battery-life comparison. PMW3360 is a higher-power fallback for an authorized documented prototype, not a drop-in footprint/firmware replacement.

Allocate 1.9 V for sensor core, with an optional separately reviewed I/O domain. Until complete vendor documentation establishes VDDIO and thresholds, budget fixed-direction dual-rail translation on all six planned signals: SCK, MOSI, NCS, optional reset outward; MISO and motion inward. AXC-family supply isolation is a candidate technique, not a validated translator circuit [S14]. Confirm sensor I/O supports the chosen low-side rail; do not assume the product-page “operating voltage” specifies all pins. Keep inactive-domain GPIO high-impedance and prevent back-powering.

**Before any sensor schematic/firmware release obtain:** complete pinout and electrical limits; matched lens drawing and mounting tolerances; illumination/reference circuitry; initialization/register/SPI timing documents; access to the required firmware/SROM; explicit distribution rights for anything shipped. No sensor driver, SROM bytes, guessed register sequences or old 15 Ω LED resistor are supplied. If rights remain unavailable, ship neither a sensor blob nor a claim of a fully redistributable working optical mouse. Open driver licensing does not license its third-party blobs.

Retain the parent's nominal lens-bottom Z=2.4 mm as a **target**. The new PCB top is Z=6.6 mm, not the old layout translated upward. A product page mentioning the same lens does not prove this complete optical stack fits.

## 5. Transport and receiver implementation plan

Research baseline: NCS v3.2.0 / sdk-nrf commit `5dcc6bd39b0fb898431aadf595a5214c9e5466e9`; follow its west manifest, including Zephyr ncs-v3.2.0 [S08]. This is a pinned starting point, not the newest-version claim.

USB readiness requires VBUS present AND host configuration complete AND not suspended. A charging-only cable is not USB HID readiness. USB wins over either wireless selector mode. Without USB, AUTO chooses ready ESB then ready BLE; RF/BLE selector modes permit only their selected wireless path. No path ready means no report. USB suspend may permit the selected wireless path only under explicit power policy; this does not authorize drawing active USB current.

Use mutually exclusive radio operation first. Stop and release BLE stack/radio ownership before enabling ESB; reverse in the other direction. A reboot into the selected wireless personality is an acceptable prototype limitation. Running stock BLE and ESB concurrently is **not** established by their separate samples; ESB owns RADIO, timer/PPI and IRQ resources [S04]. A validated timeslot/coexistence implementation would be a separate project.

Implement PTX in mouse and PRX in receiver using S05 as bring-up examples. Define and version the project payload; serialize fields explicitly rather than transmitting a C struct. Plan button bitmap, signed dx/dy, wheel, sequence/session identifier and status; exact wire format remains unimplemented. Receiver must reject malformed/unknown-length/version input, deduplicate retries, bound accumulated motion, and release all buttons after a bounded link-loss timeout. Pairing state, host permissions and USB identity must be project-specific. Do not reuse sample identities in a distributed device.

ESB acknowledgements/retries provide delivery mechanisms, not input authentication. Before deployment use established SDK security libraries and a reviewed provisioning/authentication/replay-protection design; no custom cryptographic algorithm is proposed or implemented. Prototype radio is not to be described as secure solely because addresses are unique. No cryptanalysis is performed.

USB FS 1 ms polling is a **target** to validate; start radio bring-up at a relaxed interval, then measure 125/500/1000 Hz settings, jitter, loss/retry behaviour, and actual click-to-host timing under interference. BLE connection interval and host scheduling are separately negotiated; do not promise USB-like 1 ms BLE delivery. Keep motion accumulation, button release and host-switch report flushing outside the pure selector function. On transport/hand-mode changes, send all-buttons-up on the old usable host and reset/report state on the new one; tests here do not exercise that integration.

## 6. Tradeoffs and openness

- **Bare nRF52840:** smaller placement freedom than this module plus keepout, but RF matching, antenna design, crystal/layout review, assembly and certification burden move into the project. Not selected for first spin.
- **External-antenna Raytac variant:** could move the radiator away from the sensor/battery, but needs real antenna/cable/connector envelopes, antenna gain/approval review, clearance and strain relief [S03]. Not a magic fit fix.
- **nRF52833:** potential receiver cost alternative; verify package, RAM/flash, USB and SDK support separately. Same nRF52840 at both ends minimizes initial variants. No quoted cost savings or drop-in claim.
- **RP2040 plus radio coprocessor:** retains some wired work but adds processor/interconnect/power and firmware ownership complexity; canonical board was not designed for this complete tri-mode system.
- **nPM1300 versus discrete charger/buck-boost/LDO:** integrated control and lower-power options deserve comparison, but require different circuitry, firmware and rail/headroom analysis [S16]. No pin-compatible substitution.
- **NCS versus a larger desktop/reference or keyboard firmware framework:** NCS has documented ESB/BLE/USB building blocks. Existing firmware frameworks may simplify settings/HID but do not automatically supply the required proprietary receiver, seven-button descriptor or sensor redistribution rights. No community code was copied.

Open mechanical/electrical source files can coexist with silicon and restricted SDK components; do not label the complete deliverable unrestricted “fully open firmware” until per-component licence and sensor-blob review passes. Original-file licensing remains an owner decision. No purchases, signup, fabrication or certification submissions were made.

## 7. Release gates

1. Parent approves module/antenna re-floorplan and optical/actuator stack; presently unresolved.
2. Authorized sensor documentation and redistributable initialization path established.
3. Cell, protection, temperature window and USB suspend/reset behaviour qualified; see safety document.
4. Actual schematic/ERC, routed PCB/DRC, footprint-pad audit and independent electrical review.
5. Target builds for separate USB/BLE/ESB bring-up, then integrated mouse and receiver images; none built here.
6. Bench rail/noise/thermal, wired data while charging, batteryless operation, suspend/inrush/backfeed, RF range/desense, receiver loss safety and OS HID tests.
7. Final regulatory, Bluetooth/USB identity and licence review. Module certificates and host-unit tests do not satisfy these gates.
