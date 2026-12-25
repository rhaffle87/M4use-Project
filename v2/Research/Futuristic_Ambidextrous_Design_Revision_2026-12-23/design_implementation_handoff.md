# V2 design-to-build handoff — Split-Arc Nocturne

**2026-12-23 · Additive design handoff · Proposal, not a CAD or hardware revision**

This handoff translates the existing manufacturer research and Split-Arc Nocturne proposal into a single brief for a future authorized V2 implementation. It creates no CAD, firmware, circuit, render, manufacturing output, or product acceptance. V1 remains first priority; the preservation stop and existing V2 HOLDs remain in force.

## Design decision

Build toward an original, low-profile, bilateral mouse with a quiet graphite body and a clear centerline control spine. The premium/futuristic character should come from continuous curvature, tight visual alignment, fine-matte/satin contrast, deliberate touch cues, and three narrow interrupted light paths—not exposed electronics, fake vents, a copied competitor silhouette, or a bright full-shell glow.

**Visual palette (digital design targets only):** deep graphite palm shell; near-black, slightly lower-gloss click paddles and protective rails; smoked, flush diffusers; one restrained configurable light color. Avoid decorative metal or conductive coatings near the still-unqualified antenna area. These are art-direction choices, not material, coating, gloss, RF, or production specifications.

## What the research supports

- **Functional precedent:** Corsair M75 Wireless is the clearest researched precedent for controls on both flanks and USB wired operation while charging. ASUS ROG Pugio II supports the bilateral/tri-mode direction, but its reviewed text does not prove wired HID during charging. These are functional lessons only; do not copy either shell or control styling. [Manufacturer benchmark](../Modern_Premium_Benchmark_2026-12-23/benchmark.md)
- **Finish and light:** ASUS ROG Harpe II Ace explicitly describes a matte coating, while Razer Cobra Pro documents configurable multi-zone lighting but is right-handed. Use those as bounded finish/lighting references, not bilateral templates or proof of V2 behavior. Keep lighting subordinate and optional.
- **Recent premium direction:** the 2026 Logitech PRO X2 SUPERSTRIKE and Razer Viper V4 Pro announcements emphasize click-system and structural refinement. They do not establish V2 latency, durability, comfort, materials, wireless modes, or bilateral controls; no such claims transfer to V2. [2026 design addendum](../modern_design_2026_addendum.md)
- **Original design judgment:** preserve a symmetric, serviceable split-arc exterior and avoid copying brand signatures. Competitor “ambidextrous” labels, total button counts, weights, battery figures, and RGB-zone counts are not substitutes for V2-specific fit or bench evidence.

## Exterior and control layout to carry forward

Use the later electronics coordination datums; earlier Y=31/Y=9 wheel/DPI and Y=5/Y=22 side-control positions are historical and must not be mixed into this layout. Axes are X left/right, +Y toward the USB nose, Z up.

- **Envelope:** nominal 124 × 66 × 40 mm, mirrored about X=0. Keep the palm crown visually quiet and the left/right surfaces, rails, and control treatment equivalent.
- **Side controls:** exactly four independent physical controls: two on each flank. Retain existing proposed cap centers [±30.9, −4, 20] and [±30.9, 14, 20] mm, each 2.2 × 13 × 5 mm. The proposed 0.3 mm rail/recess and 0.5 mm cap motion are styling/mechanism targets, not approved switch geometry or travel. Do not delete either pair or make one side decorative.
- **Top sequence, rear to front:** palm crown → one recessed top DPI key → scroll wheel → centered USB-C opening. DPI remains at [0, 15, ≈36] mm with a 6 × 8 mm contact target. Wheel remains at [0, 41, 26] mm, Ø20 × 7.4 mm, axis X. Preserve tactile distinction without adding a tall control or placing DPI underneath.
- **Port:** centered USB-C at the nose. The shell mouth, plug/overmold, strain relief, connector and cable clearances remain to be established from actual parts; the provisional opening/allocation is not a fit result.
- **Service:** keep the cover, four side caps and diffusers serviceable; avoid trapping service parts under skates or decorative adhesive. Keep RF-sensitive areas free of proposed metal trim until the real antenna layout is approved.

## Interaction contract for a future implementation

- **DPI:** five selectable settings, 400 / 800 / 1600 / 3200 / 6400 CPI; default 800. One debounced top-button press advances one setting and wraps. DPI selection must not change hand mode, transport, or pairing. These are software targets, not verified sensor accuracy.
- **Hand use:** ambidextrous default exposes all seven host buttons: left/right primary, middle, and four independent side controls. Optional right/left profiles may remap primaries and suppress the unused flank, but never replace the four physical switches. Physical reach and accidental-actuation testing in both hands is still required.
- **Three transports:** Bluetooth HID; a project-specific 2.4 GHz receiver HID (not arbitrary third-party receiver compatibility); and USB-C HID while charging. USB is ready only with a present, configured, non-suspended data host; charging power alone is not USB HID. A real host/charger bench test is required before claiming any mode works.
- **Lighting:** retain two narrow lower-flank paths and one visually separate rear halo, with dark breaks and flush diffusion. Proposed visible band is 1.2 mm with 4 mm dark breaks; these remain design allocations. Default-off/dim/static/off are desired behaviors, not implemented features. Existing electronics proposes six RGB emitters for the flank paths; the rear-halo feed, power, coupling and service arrangement remain unresolved. The rear halo must be shown as unpowered in engineering evidence until that is resolved.

## Build and proof order

1. **Authorization and preservation:** do not reopen or edit native V2 CAD under the current read-only V1 diagnostic boundary. Preserve both historical backups and the failed interval. Any new native V2 work needs explicit scope and a fresh isolated candidate; it must not repair or rebaseline V1 evidence.
2. **Mechanical blockers before styling polish:** resolve and remeasure the recorded **1.249505926 mm** local wall against the **≥1.6 mm** structural target, and the approximately **0.314665 mm** guide gap against the **≥0.4 mm** nominal target. Existing failure evidence remains failure until a separately accepted correction is measured.
3. **Mechanisms and complete fit:** prove four retained, mirrored side mechanisms, switch limits, cap retention, at least **0.2 mm** qualified swept clearance, the wheel support/encoder/click stack, connector mating and strain relief. Run full-model interference accounting with no unchecked, truncated, or budget-exceeded remainder; explain every intentional overlap.
4. **Parameter and symmetry proof:** on the authorized candidate, retain the 124 × 66 × 40 mm target and existing coordinate tolerance; rebuild L=122/126 mm and W=64/68 mm, inspect the actual result, then restore nominal. Verify mirrored controls, solved sketches, wall coverage, saved/reopened state, and the current exactness requirements.
5. **Appearance and human factors:** qualify real finish samples and light diffusion; show no directly visible LED dies over a defined view-angle sweep. Test both hands with at least six evaluators, including three habitual left-hand users; the formative target is zero unintended opposite-flank activations per participant per hand during a 10-minute mixed-use trial. This is not population-level comfort proof.
6. **Electronics and product claims:** bench-test each of the three transports, USB HID while charging, mode transitions, DPI application through the selected sensor, independent bilateral button mapping, RF/antenna performance, charging safety and battery behavior. Measure RGB current by implemented state before making runtime claims. Software policy tests alone do not pass hardware gates.

## Current evidence boundary

The saved V2 reopen report is explicitly `SCOPED_SAVED_GEOMETRY_CHECKS_PASS_PRODUCT_HOLD`. It records 35 zero-DOF sketches, preliminary control/envelope checks and a static interference run, but also retains an `InteriorCavity` warning; it does not prove full wall coverage, moving fit, switch function, optical performance, plug fit, antenna integration, powered lighting, working transports, comfort, or manufacturability. Separately, the real-SDK validation lane reports **native compilation BLOCKED**. This handoff neither changes nor upgrades either result.

## Source of truth for implementation

- [Split-Arc Nocturne design revision](design_revision.md) — visual/interaction proposal.
- [Modern premium benchmark](../Modern_Premium_Benchmark_2026-12-23/benchmark.md) — official-manufacturer comparison and evidence limits.
- [2026 premium-design addendum](../modern_design_2026_addendum.md) — recent Logitech/Razer announcements and original design interpretation.
- [Electronics CAD handoff](../../Electronics/cad_handoff.md) and [electronics architecture](../../Electronics/architecture.md) — provisional coordinates, allocations, and transport/controls plan.
- [V2 CAD check plan](../../CAD_SplitArc_2026-12-23/CHECK_PLAN.md) and [saved reopen report](../../CAD_SplitArc_2026-12-23/native_reopen_01/report.json) — current scoped geometry evidence and gates.
- [V1 diagnostic authorization](../../../v1/Documentation/V1_Isolated_CAD_Validation_2026-12-23/AUTHORIZATION.md) — preservation and current native-work boundary.

**Disposition:** this is an implementation handoff for a future authorized stage, not a revised native model, verified circuit, working wireless mouse, or release-ready design. All known failures, unresolved engineering decisions, and product HOLDs remain open.
