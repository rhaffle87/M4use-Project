# V2 electronics — architecture and host-tested policy starter

**Status: proposal, not an implemented wireless mouse.** No V2 schematic, PCB routing, target firmware image, receiver hardware, sensor driver, or fabrication output is supplied. This task writes only the authorized new V2 paths; all 261 original canonical `Electronics/` snapshot files still match. Additional V1 validation files appeared in that tree and are preserved untouched; the membership check is explicitly failing, not reported as an unchanged tree.

## Deliverables

- [Architecture and implementation gates](architecture.md): tri-mode controller, symmetric controls, dongle and alternatives.
- [Power and charge safety](power_and_safety.md): rails, limits, calculations, unresolved protection/temperature work.
- [GPIO/pad allocation](pin_budget.csv): proposed module pads, not a netlist.
- [CAD handoff](cad_handoff.md) and [machine-readable allocations](cad_envelopes.json): all **PROVISIONAL keepouts**, aligned to the parent's new datums.
- [Firmware starter](Firmware/README.md): portable C policy only; host tests, not embedded integration.
- [Validation](Validation/README.md): reproducible host checks and generated evidence. RF clearance and lens/actuator integration remain open even when software checks pass.
- [Source register](../Research/wireless_sources.md): first-party sources S01–S18, access failures and licence limits.

## Conservative defaults

800 CPI; both flanks exposed as independent controls; USB HID takes precedence only when configured, present and not suspended. In automatic mode, ready proprietary radio precedes ready BLE; explicit BLE/RF selection restricts the wireless fallback. RGB starts off. This starter never enables a charger. Cell approval, hardware temperature/protection gates, and USB power-state handling are prerequisites for charging tests.

The preferred prototype direction is **nRF52840/Raytac MDBT50Q-1MV2 + a separate matching USB receiver**, with PAW3395 a conditional low-power sensor candidate. The module body fits the allocation; its RF placement does **not** yet have a passing qualification. This is not commercial-mouse equivalence, interoperability with other brands, or final-product approval.

## Recorded verification

- **PASS:** portable C Release build and 1,675 policy checks; Ruff, strict MyPy and Bandit on the handoff checker.
- **42/43 handoff checks pass:** all supplied box pairs, GPIO/pad bookkeeping, arithmetic and original-file hashes. **FAIL:** canonical directory membership (689 added V1 validation files at the recorded check); see [full report](Validation/host_checks.json).
- **Not cleared:** antenna placement, sensor documentation/rights and optical stack, cell/protection/temperature/USB-suspend safety, actuator fit, SDK target builds and physical validation. Research and host-policy delivery do not clear these engineering release gates.
