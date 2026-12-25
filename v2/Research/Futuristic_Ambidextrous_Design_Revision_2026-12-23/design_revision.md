# V2 design revision — Split-Arc Nocturne

**2026-12-23 · Additive industrial-design proposal · No CAD or hardware change**

This is a new visual/interaction direction for the existing V2 concept, informed by the project's manufacturer-source research and the additive [modern premium benchmark](../Modern_Premium_Benchmark_2026-12-23/benchmark.md). It does not replace or silently amend earlier evidence. The native CAD model, firmware, electronics, geometry, source archive, and acceptance results are unchanged. V1 keeps priority; all recorded product and qualification HOLDs remain.

## Design intent

Make the mouse read as a single, low, precise instrument rather than a decorated gaming shell: **continuous graphite form, a bright central control spine, four discreet bilateral side controls, and three interrupted light paths**. The futuristic quality comes from controlled contrast, clean transitions, and purposeful illumination—not copied competitor geometry, fake vents, exposed “tech” parts, or a glowing surface everywhere.

“Premium” here describes a design target. It is not a price ranking, a validated coating, a material specification, or a manufacturing claim.

## Reference lessons applied

- **Corsair M75 Wireless:** its manual and launch material document controls on both sides, selectable handedness, three connection modes, and USB wired play while charging. This is the strongest functional precedent in the existing research set; borrow the *principle* of bilateral controls and a genuine wired-data mode, not its shell or button styling. [1]
- **ASUS ROG Pugio II:** official specifications/features document configurable magnetic side controls on both flanks and USB, Bluetooth, and 2.4 GHz operation. Treat this as a functional precedent, not proof of equal reach or a geometry template. [2]
- **Logitech G903 HERO:** official product information supports removable controls on either side, but the reviewed interface does not establish Bluetooth. It is a bilateral configurability reference, not evidence for all three transports. [3]
- **ASUS ROG Harpe II Ace / Razer Basilisk V3 Pro 35K:** manufacturer text offers useful counterpoints on matte finish, sidewall support, and controlled lighting. A “symmetrical” or “ambidextrous” category label does not by itself prove two usable buttons on each flank; the Basilisk is explicitly right-handed. [4]
- **2026 Logitech PRO X2 SUPERSTRIKE and Razer Viper V4 Pro announcements:** recent premium products show that modernity can come from refined click systems and structural detail. Their claims do not establish V2 performance, fit, weight, or materials; this proposal does not copy their mechanisms. [5]

Evidence and source limits are recorded in the [manufacturer benchmark](../Modern_Premium_Benchmark_2026-12-23/benchmark.md) and linked source notes below. No current street-price or “most expensive” ranking is claimed.

## Revised exterior and finish direction

### 1. Split-arc monocoque, with a quiet palm

- Retain the current nominal **124 × 66 × 40 mm** envelope and bilateral symmetry about X=0. Keep the established coordinate convention: +Y is the USB nose and Z is up.
- Use one continuous **deep graphite, fine-matte** palm crown, with two visually separate primary click paddles and a narrow satin-black central spine. Keep the palm area visually quiet so the wheel and DPI button are easy to find by touch.
- Use a restrained two-tone hierarchy: graphite main shell; slightly darker, low-gloss click paddles and side-control caps; translucent smoke diffusers. Avoid glossy piano-black expanses, decorative vents, fake carbon weave, copied logos, and actual metal trim near the unqualified RF antenna allocation.
- Carry the same surface breaks and cap treatment across both flanks. Do not make the left side look “primary” and the right side ornamental.

### 2. Four discreet side buttons, not two plus decoration

Keep the existing bilateral allocation: two independent physical buttons per flank, at the coordinated Y=-4/+14 mm positions. Keep the cap locations and dimensions in the existing proposal rather than inventing new geometry here.

Visually nest each pair in a shallow, continuous side channel. A subtly proud protective rail and a small tactile separation between front/rear caps should help distinguish them without turning the flank into a raised thumb shelf. Preserve the existing **0.3 mm rail/recess intention** as a target only; the actual rail, reach, lever, mechanism, switch travel, retention, and swept clearances have not been accepted. Both flanks must be physically operable and independently mapped in ambidextrous mode; unused-flank suppression in left/right profiles is optional software behavior, not a substitute for hardware.

### 3. Central wheel-to-DPI sequence

Keep the coordinated top layout, from rear to nose: **palm crown → recessed DPI button → scroll wheel → centered USB-C opening**.

- Wheel target remains center **[0, 41, 26] mm**, Ø20 × 7.4 mm, axis X.
- DPI target remains centered **[0, 15, ≈36] mm**, with the existing 6 × 8 mm footprint, in the clear top space behind the wheel.
- Retain the five requested software CPI stages: **400 / 800 / 1600 / 3200 / 6400**, default **800**. One debounced press advances one stage and wraps. It must not change hand profile, transport, or pairing state.
- Give the DPI key a shallow dish and a small tactile index so it remains discoverable by touch without a tall protruding button. A five-position micro-indicator may briefly show the selected stage; use a non-color-only cue as well. Any indicator window or light path is a future allocation, not present geometry or powered hardware. The prior proposed ≤1.2 s cue is a candidate interaction target, not an implemented behavior.

The stage values are settings, not a sensor-accuracy claim. Actual CPI must be measured through the selected sensor and firmware.

### 4. RGB as a thin halo, not a light show

Preserve the existing visual intention of **two narrow lower-flank arcs and one separate rear halo**, with dark breaks between them. Keep the paths flush/diffused and visually subordinate to the shell. Suggested behavior is **off by default**, with dim static color, subdued optional animation, and an explicit all-off state; animation should never be a permanent showcase.

There is an important implementation boundary: the current electronics proposal allocates six RGB emitters to the flank paths, while the rear halo feed is unresolved. Therefore:

- Show the rear path as **unpowered/reserved** in engineering renders and evidence until its feed, power budget, optical coupling, and service access are reviewed.
- Do not claim three powered zones, a working halo, an emitter count, battery runtime, or an RGB power result from the shell appearance.
- Keep decorative lighting independent of charging safety and status. If later powered, demonstrate diffusion and no directly visible LED dies over the agreed view-angle sweep.

### 5. Three distinct operating connections

Keep three explicit operating modes in the product brief:

1. **Bluetooth HID** for low-friction general use.
2. **Dedicated 2.4 GHz receiver HID** for the project's own receiver; no arbitrary third-party receiver compatibility is implied.
3. **USB-C wired HID while charging** when attached to a configured, awake USB host.

The nose port should remain centered and visually integrated into the front seam. The connector mouth, cable-overmold clearance, strain relief, data/charging behavior, charging protection, mode arbitration, antenna clearance, RF performance, and regulatory work remain unqualified. A charge-only power source must not be represented as a connected USB data host. No dock or wireless-charging feature is added.

## Proportions and fixed coordination references

This revision deliberately preserves the current coordinated targets instead of mixing them with earlier styling coordinates:

- Outer target: **124 × 66 × 40 mm**.
- Four side caps: centers **[±30.9, −4/+14, 20] mm**, size **2.2 × 13 × 5 mm**; proposed 5 mm projected separation per flank.
- Wheel: **[0,41,26] mm**, Ø20 × 7.4 mm; opening target X±4.2 / Y[29,53]. Its reported projected margins are not full moving clearances.
- DPI: **[0,15,≈36] mm**, 6 × 8 mm footprint; the current plan gives 10 mm projected separation to the wheel opening.
- Preserve optical target **Z=2.40 mm**, V1 old-board translation distinction, and the existing **25° print gate**. These design notes do not demonstrate those gates.

The authoritative coordination arithmetic and saved-geometry scope remain in the prior V2 records; this summary is not a replacement check.

## Next proof sequence (not performed)

1. Resolve the active V1 diagnostic/preservation gate before any CAD reopen or V2 native work. Do not restore or rebaseline the two retained backup versions.
2. On a separately authorized V2 candidate, establish **≥1.6 mm** structural walls, **≥0.4 mm** nominal static cap gaps, and **≥0.2 mm** qualified swept clearance. Existing local wall and guide-gap failures remain failures; visual refinement does not waive them.
3. Prove four caps, retention, mirrored linkages, real switch operating/overtravel limits, wheel support/encoder/click, and full interference accounting (no unchecked/truncated/budget remainder). Preserve typed-exact topology acceptance.
4. Rebuild and restore the specified length/width parameter cases; verify symmetry, sketch constraints, timeline, and saved/reopened state on the authorized candidate.
5. Bench-test each transport, including USB HID while charging, reconnection/mode transitions, and independent bilateral button mapping. Separately qualify RF/antenna, battery/charging, optical tracking, and the rear RGB feed.
6. Test reach and accidental opposite-flank presses with both hands on physical prototypes. CAD symmetry and competitor claims are not comfort evidence.
7. Validate finish coupons, light diffusion, serviceability, and the 25° print/orientation gate on actual prototype material before any manufacturing claim.

## Disposition

This is a **design revision proposal**, not a native CAD revision or a finished mouse. No model dimensions have been silently changed, no geometry has been accepted, and no transport, RGB path, material, comfort, production, or release gate is claimed to pass. All previous failures and HOLDs remain visible.

## Source notes

1. Corsair M75 Wireless manual and launch evidence: [industrial-design.md](../industrial_design.md) (C01–C03) and [premium-detail source evidence](../Premium_Detail_Update_2026-12-23/source_evidence.md) (C1–C3).
2. ASUS ROG Pugio II official specifications/features: [industrial-design.md](../industrial_design.md) (A01–A03).
3. Logitech G903 HERO official product page/setup evidence: [industrial-design.md](../industrial_design.md) (L01–L03).
4. ASUS ROG Harpe II Ace and Razer Basilisk V3 Pro 35K: [premium-detail source evidence](../Premium_Detail_Update_2026-12-23/source_evidence.md) (A1–A2, R1–R3).
5. Logitech PRO X2 SUPERSTRIKE and Razer Viper V4 Pro manufacturer announcements: [2026 design addendum](../modern_design_2026_addendum.md).
6. Existing bilateral controls, DPI policy, and transport architecture: [bilateral proposal](../Bilateral_Functional_Update_2026-12-23/revision_proposal.md) and [electronics architecture](../../Electronics/architecture.md). Existing geometry coordination and unresolved hardware reservations: [CAD handoff](../../Electronics/cad_handoff.md).
