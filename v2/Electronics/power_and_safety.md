# Power, charging and RGB constraints

**Architecture only. Not a battery charging circuit approved for construction.** References S09–S16 are in [wireless_sources.md](../Research/wireless_sources.md). No cell is selected; the CAD battery box includes swelling/wiring allowance and is not a cell drawing.

## Rails and source selection

1. USB-C USB2 sink: independent nominal 5.1 kΩ Rd on CC1/CC2; tie the duplicate USB2 data contacts appropriately, not CC1 to CC2. Select a real receptacle and its footprint, low-capacitance data ESD, VBUS protection/current limiting and shield treatment. Route USB D+/D− to a controlled 90 Ω differential target over a continuous reference/return plane. **Neither trace may cross an antenna no-ground region or any other return-plane split.** If the USB route conflicts with the antenna exclusion, re-floorplan the routing and/or module placement; do not waive either requirement. Obtain a fabricator stackup before calculating widths. Do not inherit the RP2040's 27 Ω resistors or old trace dimensions for the nRF USB interface. USB PD and 1.5/3 A Type-C advertisement detection are outside this prototype.
2. Protected VBUS feeds BQ24074 IN and module USB VBUS sensing/PHY supply. Account for **all** branches in USB current/inrush measurements, not only charger IN. Do not feed the host from the battery. Add reverse-current checks on every VBUS-connected protection/regulator path.
3. Qualified 1S 4.2 V Li-ion/Li-polymer pack feeds BAT through its correctly designed protection. BQ24074 OUT is VSYS: approximately battery voltage minus path loss when unplugged, 4.4 V typical / up to 4.5 V regulated when USB-powered under specified conditions. It is **not** a 3.3 V logic rail. Power the system from OUT, not directly from BAT, so system load does not defeat normal charge-termination measurement [S09].
4. TPS63031 converts VSYS to nominal **3V3** for module, I/O and RGB. Its input range covers the proposed normal system range. Reserve **200 mA output** as a design load budget; not a measured requirement or the chip's all-condition output rating. Qualify inductor saturation, capacitors/DC bias, compensation/layout, ripple and thermal margins from the actual datasheet/reference design. Use power-save mode only after checking its broader output accuracy and RF/sensor noise [S10].
5. Enabled TLV75519P-class LDO supplies nominal **1V9_SENSOR**. Reserve **25 mA** for the unqualified sensor domain initially; PAW3395 may reduce this after measurement. Sensor supply must stay inside the vendor's 1.8–2.1 V range during transients; steady-state nominal is insufficient. Translation and pull-ups must follow their domain and power sequence [S11, S14, S17].
6. LP5018 VCC and initially VLED use 3V3. A dedicated switchable LED supply is an alternative only after a fresh power/headroom design. Never use VSYS as an MCU GPIO pull-up rail.

Keep analog sensor supply routing short and away from buck-boost switching loops. Reserve top-side power circuitry at front-left, away from the pouch and RF allocation. Bottom components/THT tail lengths and all connector heights remain unqualified. A four-layer stackup with a reference plane is a direction, not a released stackup.

## Charge control and actual resistor arithmetic

BQ24074 is the discrete prototype direction because it supplies a separate system path, input-current selection, termination, safety timers and TS monitoring. It is a **charger, not a complete battery protector**. It does not itself know USB enumeration state [S09].

Use the manufacturer's `EN2, EN1` ordering:

- `00`: USB100, actual specified IN limit 90–100 mA (95 mA typical).
- `01`: USB500, actual specified IN limit 450–500 mA (475 mA typical).
- `10`: resistor-programmed ILIM, not an automatically authorized higher-current mode.
- `11`: standby/USB suspend; this is different from CE high.

Proposed reset state: external pulldowns on EN1/EN2 select USB100. CE is active low and must be **hardware-disabled** until the cell and temperature gates are satisfied. A pull-up to protected VBUS through an appropriately reviewed resistor, driven only through an isolating open-drain transistor/gate, is one possible CE-disable implementation; do not expose a Nordic GPIO to 5 V. A pull-up only to a late-starting 3.3 V rail may not disable charging throughout startup. The exact fail-safe gate is **not designed or validated here**. CHG/PGOOD are open drain, pulled up to 3V3.

Illustrative qualified-cell target: roughly **150 mA fast charge**, only after USB configuration permits 500 mA and safety checks pass:

- `RISET = 5.90 kΩ, 1%` gives `890 / 5900 = 0.15085 A` typical.
- Include KISET 797–975 AΩ and resistor tolerance: **133.75–166.92 mA**, not exactly 150 mA.
- A proposed ≤0.5 C design rule would need **at least 334 mAh** using the 166.92 mA upper value; round the provisional qualification floor to **340 mAh**, **and** require the selected pack to explicitly allow ≥167 mA charge. Capacity and this rule alone do not qualify a cell. No capacity is inferred from the keepout volume.
- ITERM left open selects default termination, approximately 10% of programmed fast charge in USB500 mode; nominal about **15.1 mA**. USB100 termination is different (about 3.3%), one reason not to charge opportunistically before configuration. Check pack termination requirements.
- Optional `RILIM = 4.99 kΩ, 1%` keeps an accidentally selected programmable mode in the 200–500 mA characterization band: nominal `1525/4990 = 305.6 mA`, corner range about **263.9–348.2 mA** using that band's KILIM values. It does **not** authorize exceeding unconfigured USB current. Normal firmware should not select `10`.
- Leave TMR at the documented default timer configuration (nominal 30 min precharge / 5 h fast charge), not shorted to ground, which disables timers. Verify the chosen pack and expected charge duration; DPPM/thermal limiting can alter effective timing. Never disable the safety timer merely to hide a failed charge.

Before configuration: charging disabled, RGB off, restrict active system consumption, and include module USB PHY/protection overhead. After configuration: permit USB500 and the qualified charge target, while system load is prioritized. On suspend: disable charge and RGB, enter the correct low-current/input-isolation state. Watchdog/reset/brownout must not latch an unsafe enable.

**Unresolved USB suspend corner:** EN=11 can remove USB power from OUT. With a missing/depleted/protection-tripped pack the MCU may lose power, then default EN pulldowns can re-enable USB100 and create a suspend/reboot loop. A hardware-retained suspend state or independently budgeted keep-alive/power-gating solution is required. It has not been drawn. Do not claim batteryless USB suspend compliance or unrestricted wired/charging operation until this is resolved and tested. Ordinary CE high alone leaves system draw active and is not a suspend solution.

## Temperature and cell protection — mandatory gates

- Require a traceable pack specification: chemistry, voltage tolerance including charger maximum, capacity, allowed charge/discharge currents, temperature limits, connector polarity, NTC curve/tolerance and mechanical swelling constraints. Prefer a protected pack whose **actual protection circuit** and ratings are known. Do not connect an unspecified bare pouch.
- Independently enforce overcharge, overdischarge, discharge/charge overcurrent and short-circuit interruption using a qualified pack protector. BQ29700 plus back-to-back external FETs is a reference option [S12], **not a completed design**. Its nominal 4.275/2.8 V thresholds are not automatically appropriate to the pack. Compute OCP from FET resistance across voltage/temperature and threshold tolerances, assess fault energy and recovery, and ensure no ground/USB/shield path bypasses low-side protection.
- Use a real pack-attached NTC at TS, not a fixed 10 kΩ “temperature OK” resistor. Open/short sensor and unplugged-pack faults must inhibit charge. CHG can remain low during a TS fault, so CHG alone is not proof of healthy charging [S09].
- The bare 103AT-type TS arrangement is approximately **0–50 °C nominal**. It cannot be advertised as a guaranteed 0–45 °C charging window; TI explicitly says the simple extra Rs/Rp network extends rather than tightens it. If the cell requires 0–45 °C, add an independently qualified tighter hardware window/inhibit solution, or choose a different charger/PMIC with suitable thresholds. Include IC/NTC/resistor tolerance and thermal lag. Do not silently raise the pack's allowed temperature.
- Firmware can additionally request a conservative **5–40 °C** charge window using an independent calibrated sensor/ADC and watchdog, but this is only a proposed secondary safeguard, **not an implemented function or a substitute for hardware limits**. TS's bias source must not be loaded by an unreviewed ADC network; use a separate sensor/network as needed.
- Target ordinary firmware low-battery shutdown around **3.2 V under a defined load** with hysteresis; hardware protection remains independent. Threshold calibration, startup recovery and load-sag policy are not implemented. RGB should be shed before tracking at low battery.

**As delivered, charging remains a blocked capability.** No code in this starter toggles charger enables. Do not populate an enabling bypass as a shortcut around the missing cell/temperature/suspend qualification.

## Power/thermal estimates (not measurements)

Preliminary 3V3 rail allocations: module/CPU/radio **25 mA**, sensor LDO input **25 mA**, other logic/translation **5 mA** = **55 mA** with RGB off. These are design allowances, not simultaneous manufacturer maxima. Add up to **120 mA** reserved RGB/driver load including margin, total **175 mA**, below the proposed **200 mA** converter design budget. Confirm transient peaks and real operating modes; no runtime or weight claim is made.

Illustrative conversion at RGB off: `3.3 V × 0.055 A = 0.1815 W`; assuming **85%** efficiency gives **0.214 W** input, or about **59 mA at 3.6 V** / **67 mA at 3.2 V**, before other leakage. The assumed efficiency is not a datasheet guarantee. With 175 mA rail load and 4.4 V VSYS, the same assumption gives roughly **154 mA VSYS**. Add worst proposed charge current 167 mA: approximately **321 mA IN-path load**, plus charger/direct-VBUS overhead, below USB500's 450 mA minimum current-limit value with provisional margin. This is not an enumeration/suspend current test.

At 5.25 V input and a 3.0 V pack, charge-path dissipation alone is approximately `(5.25−3.0) × 0.16692 = 0.376 W`. Add system-path dissipation and protection losses; use actual PCB copper/thermal resistance, enclosure temperature and battery proximity. The charger's junction thermal regulation near 125 °C protects silicon, not necessarily a skin-contact enclosure or pouch. Proposed prototype acceptance targets: **case surface ≤40 °C and pack ≤40 °C at 25 °C ambient during charge/play**, while never exceeding pack ratings at any tested ambient. These are targets, not passing measurements.

## Efficient symmetric RGB

Use six discrete common-anode RGB emitters (three per flank) with a single LP5018: exactly **18 constant-current channels**, no always-running addressable-LED serial chain. This allocates individual gradients to the two flank strips only; it does **not** establish a feed for the rear halo [S13].

The [industrial-design brief](../Research/industrial_design.md#light-material-and-construction) requires **three visible optical paths: two flank arcs plus a separate rear U-shaped halo**. **Rear-halo optical allocation is unresolved:** all six proposed emitters are assigned to the flanks, with no specified rear-halo source or optical coupling. Do not assume flank light feeds the halo across the specified dark breaks. The rear halo remains a requirement, not an implemented or intentionally omitted feature. Reconcile a shared optical feed versus reassigned/additional emitters before freezing the lighting allocation; any emitter/channel change requires review of channel count, current and power budgets. No optical-feed geometry or brightness uniformity has been validated.

`RIREF = 14.7 kΩ` gives `105 × 0.7 / 14700 = 5.0 mA` nominal per channel. Full nominal white is **90 mA LED current**, not 30 mA. Current error/tolerance at this operating point and actual driver overhead need characterization; 120 mA is a budget, not a certified hardware maximum. Firmware sum-of-duty targets: **≤12 mA average total on battery**, **≤45 mA on configured USB**, off in suspend/deep idle and by default. These targets are **not implemented** in the policy starter. Boot with EN held low; use hardware shutdown, not repeated I2C traffic, for sleep. Isolate any switched-domain bus against back-powering.

For 3V3 anodes, blue/green Vf plus sink headroom must remain below worst-case rail minimum. As an initial screen, demand low-Vf LED bins around **≤2.8 V at 5 mA**, then test over temperature, rail ripple/tolerance and LED variation; the datasheet's 20 mA VSAT condition is not a validated 5 mA guarantee. If the desired LEDs do not pass, change emitter/bin/current or add a separately designed switched boost rail. Do not promise full brightness/colour consistency from 3.3 V without that check.

## Required bench evidence before release

Measure attach inrush and every VBUS branch; unconfigured/configured/suspend current (including no pack, bad pack, reset and watchdog); enumeration and actual HID input while charging; rail extremes/startup/backfeed; NTC open/short and temperature corners; protector fault response; charger safety/termination/timer behaviour; copper and pouch temperatures at worst load; RGB current/headroom and RF desense with PWM/converter active. No ERC, DRC, battery, RF or USB compliance measurement was performed here.
