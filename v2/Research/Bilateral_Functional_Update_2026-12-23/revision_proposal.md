# Split-arc V2 — bilateral interaction revision proposal

**2026-12-23 · Additive proposal only · Product HOLD unchanged**

The design remains an original **124 × 66 × 40 mm nominal**, symmetric split-arc mouse: fine-matte charcoal palm shell, darker separated paddles, four flank caps and narrow diffused lighting. This update adds interaction requirements from the [new source research](source_evidence.md); it does not repeat or supersede the [five existing mechanical/finish recommendations](../Premium_Detail_Update_2026-12-23/recommendations.md).

**No new CAD, firmware, circuit, target build, render or working mouse is delivered by this proposal.** Preliminary V2 geometry already exists; saying that this update is unbuilt does not erase that saved work. No accepted combined correction exists. V1 retains priority, and the unresolved preservation stop applies before any native readback or modeling.

## Preserve the current layout

Axes: X left/right, +Y cable nose, Z up. The [later electronics handoff](../../Electronics/cad_handoff.md) and [current check plan](../../CAD_SplitArc_2026-12-23/CHECK_PLAN.md) take precedence over early styling coordinates.

- **Four side caps:** centers `[±30.9, −4, 20]` and `[±30.9, 14, 20]` mm; each **2.2 × 13 × 5 mm**, with outer faces X±32. Each flank has **5 mm projected longitudinal separation**. Keep all four physical controls and mirrored mechanism requirements; optional unused-flank suppression must not remove them.
- **Wheel:** center `[0,41,26]` mm, **Ø20 × 7.4 mm**, axis X. Existing opening target is X±4.2 / Y[29,53]. Its **0.5 mm lateral / 2 mm longitudinal** projected margins omit supports, encoder, axle, click travel and tolerances.
- **Top DPI:** footprint **6 × 8 mm**, center X0/Y15, current top target Z36. Its Y[11,19] footprint leaves **10 mm projected separation** to the wheel opening's Y29 rear edge. Keep the top location; this arithmetic is not a curved-shell or swept-clearance check.
- Keep all three light-guide allocations: `RGBGuide_Left`, `RGBGuide_Right`, `RearHalo_Unpowered`. The **1.2 mm exposed bands / 4 mm dark breaks** remain intentions, not newly measured dimensions. All three are unpowered allocations; the rear feed is unresolved.
- Preserve optical target **Z2.40 mm**, without importing V1's old-board **+5.00 mm** translation or mounting-hole pattern into V2.

The saved preliminary extents are about **124 × 66.01161 × 40.02994 mm**, within the existing preliminary **0.05 mm per-coordinate** envelope tolerance, not exact nominal extents. This update changes neither those bytes nor their acceptance scope.

## Delta 1 — make bilateral function observable, not just symmetric

**Research basis:** D1's left/right forward/back overview; R2's insufficient combination of “ambidextrous” and total button count. The earlier Corsair evidence remains the stronger configurable-control precedent.

Keep the existing [policy contract](../../Electronics/architecture.md#3-gpio-controls-and-hid-semantics): AMBIDEXTROUS exposes left rear/front as HID **4/5**, right rear/front as **6/7**, with main left/right/middle as **1/2/3**. DPI is the **eighth physical switch**, handled locally rather than an eighth host mouse button. RIGHT and LEFT profiles may suppress the unused flank and swap primary/secondary appropriately; all four mechanisms remain installed and independently testable in AMBIDEXTROUS mode. Do not imply every host/application assigns browser actions to usages 6/7.

**New acceptance detail, not executed:** record a physical-control-to-host-event trace for all **7 host buttons × 3 transports × 3 hand profiles = 63 mapping cases**. Suppressed controls require an explicit zero-event result, not a skipped test. Add simultaneous opposite-flank and release-on-profile-change cases outside those 63 single-control cases. Require zero aliases between the four independent flank inputs in AMBIDEXTROUS mode and zero stuck/duplicate transitions. A source-level mapping test or symmetric shell alone cannot satisfy this hardware trace.

## Delta 2 — separate transport, power and configuration in the user interface

**Research basis:** D1 separately documents direct wired charging, wireless magnetic charging and Bluetooth-limited AWCC configuration. S1 names data/charging hardware separately from its radio setup.

Do not add a dock, magnetic connector, wireless charging coil or extra mode. Retain the three requested operating transports: **Bluetooth HID, proprietary 2.4 GHz receiver HID, USB-C HID while charging**. Preserve the existing rule that USB takes precedence only when **present, configured and not suspended**; external power alone is not USB readiness. Radio fallback and OFF/suspend behavior remain governed by the reviewed implementation/power policy, not this styling document.

**New acceptance detail, not executed:** label status and test records independently as `active transport`, `external power/charging state`, and `configuration channel availability`. A charge-only cable must never display or report “USB data connected”. Local DPI cycling and the selected hand profile must not depend on a vendor configurator being available over Bluetooth. Configurator parity across transports is not promised. Charging telemetry is not an implemented charger or current permission.

Test direct USB-host attachment and charge-only attachment separately from **each selected radio mode**, then detach/reconnect, suspend/resume, pair/re-pair and switch profiles while buttons are held. Require zero duplicate/stuck host events, correct old-host releases and no stale motion replay. Real receiver hardware, charging protection, RF/EMC and battery qualification remain separate gates.

## Delta 3 — keep top DPI immediate and pairing deliberate

**Research basis:** R2 explicitly places DPI underneath; D1 uses five color-coded stages; S1 deliberately gates CPI-assisted pairing with a mode-switch action. V2 keeps the user's top placement rather than copying either product's gesture/location.

Preserve **400 / 800 / 1600 / 3200 / 6400 CPI**, default **800**. One debounced top-button press advances exactly one stage, wraps after 6400, and never changes transport, hand profile or pairing state. These are requested software settings, not a sensor-accuracy claim. Pairing entry must be a separately deliberate, mode-gated action; its final gesture remains an implementation review item, with **no new underside geometry** prescribed here.

**New acceptance detail, not executed:** test **5 starting stages × 3 transports = 15 ordinary-press cases**, plus bounce, held-press, power-cycle/persistence-policy and pairing-entry cases separately. Confirm the applied CPI through the actual sensor path and calibrated motion testing, not only a stored variable. Entering pairing must cause **zero unintended DPI increments**. Do not silently rewrite existing persistence or fault policy to pass these tests.

## Delta 4 — status pulses should end; all-off should stay dark

**Research basis:** D1 and S1 return from charging indication to default lighting after a bounded interval; S2 documents configurable multi-zone lighting. The existing V2 direction is already default-off, not a permanently animated showcase.

**Original proposed behavior, not a manufacturer value:** when optional status feedback is enabled, show a DPI-stage cue for **at most 1.2 seconds**, then restore the user's previous decorative-light state. A non-color-only stage code should accompany color, with readability and distraction tested on a physical prototype. Routine charging feedback should also be finite; its timeout and priority need power/UI review, not a copied 10/12-second value. Repeated telemetry updates must not continually restart a routine charging animation.

Retain dim/static/off controls and default-off decorative RGB. A user-selected **all-off** state suppresses both decorative lighting and optional status flashes; charging safety must not depend on RGB. Pairing/fault indication needs a separately reviewed priority policy, not an unbounded RGB loop. No new top LED, diffuser aperture, emitter count or electrical channel is specified. Use only light paths that are eventually qualified and powered; the unpowered rear halo cannot be a required status output.

**New acceptance detail, not executed:** measure the implemented cue duration (**≤1.2 s**), exact restoration of the prior user state, zero flashes in all-off, and current in each implemented transport/light state. Evaluate both-hand visibility and non-color-only identification with real users. No runtime or battery-life claim follows from a brightness setting or competitor specification.

## Mechanical and evidence gates are unchanged

The interaction proposal cannot bypass the known failures:

- Existing inherited wall reading **1.249505926 mm < 1.6 mm** and guide gap about **0.314665 mm < 0.4 mm** remain failures. Local backing/rear/combined trials remain rejected or incomplete; favorable probes do not clear their broader failures or missing coverage.
- Real retention, switch linkage/operating/overtravel limits, **≥0.4 mm cap perimeter gap**, **≥0.2 mm qualified swept clearance**, wheel support/encoder/click and USB mating/strain relief are unresolved. The proposed **0.5 mm** cap travel is not approved switch stroke.
- Full multi-body interference must have zero unaccounted/unchecked pairs, no truncation/budget remainder and explicit reasons for any intended overlap. The provisional PCB/USB reservation exception is not real hardware fit.
- Recheck symmetry, zero-DOF sketches, complete walls and L122/126/W64/68 rebuild/restore behavior on any authorized candidate. Preserve the **typed-exact topology gate: zero scalar differences**. Small combined-state differences are not waived; an `exact` name is not measurement-path proof.
- Do not rerun the overwriting cache-comparison producer or repeat no-op/datum/seam experiments. The [bounded telemetry comparison](../../CAD_SplitArc_2026-12-23/source_face_measurement_diagnosis_01/followup_01/qualification_01/NEXT_COMPARISON.md) remains a proposal requiring explicit authorization and direct telemetry.

The [machine-readable proposal](proposal.json) separates design targets from pending native/hardware checks. Its arithmetic checks can pass without implying any geometry or hardware passed. The original matte form, serviceability, **25° print gate**, canonical archives, historical task text and every release HOLD remain unchanged.

## Next authorized boundary

Only additive documentation/source checks are performed now. Native V1 diagnostic reopen and V2 CAD experiments require explicit disposition of the changed historical backup, fresh isolation/preservation bindings and a separately approved prospective interval. Preserve both backup versions and the failed interval; neither restore nor rebaseline is inferred from “continue all”.
