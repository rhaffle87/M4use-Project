# Split-arc mouse — five premium-detail recommendations

**2026-12-23 · Research only · Product HOLD unchanged**

Evidence and exact quotations: [source_evidence.md](source_evidence.md). These are original design recommendations, not implemented corrections, competitor geometry to copy, or manufacture-ready instructions. The added references are **ASUS ROG Harpe II Ace** and **Razer Basilisk V3 Pro 35K**; the Corsair M75 WIRELESS remains the stronger functional reference.

## Baseline to preserve

Keep the nominal **124×66×40 mm** split-arc exterior and symmetry about X=0; +Y points to the cable nose, Z is up. Use the saved CAD/current check-plan datums, not historical early research coordinates:

- **Four side caps**, two per flank: centers **[±30.9, −4/+14, 20] mm**, size **2.2×13×5 mm**, outer faces X±32, with **5 mm** longitudinal separation.
- Wheel: **[0,41,26] mm**, OD20×width7.4, axis X; opening X±4.2/Y[29,53]. Nominal projected margins are **0.5 mm lateral / 2 mm longitudinal**, not proven moving clearance.
- One top DPI at **X0/Y15**, **6×8 mm** footprint and current top Z36: **10 mm** projected gap to the wheel opening. Preserve its top location; wall changes require its center/thickness to be rechecked.
- Preserve the **three unpowered guide bodies**: `RGBGuide_Left`, `RGBGuide_Right`, `RearHalo_Unpowered`. Electronics solids remain reservations, not fitted hardware.

The saved reopen report proves scoped preliminary geometry exists; it does **not** say “nothing has been built.” Conversely, its `SCOPED_SAVED_GEOMETRY_CHECKS_PASS_PRODUCT_HOLD` is not a full wall, moving-fit or working-mouse pass. Actual saved extents and the retained cavity warning are recorded in [local state evidence](source_evidence.md#local-state-evidence).

## 1. Correct inward geometry before adding exterior detail

**Evidence:** ASUS documents internal sidewall reinforcement rather than relying on appearance to prove stiffness [A1]. Our immediate blockers are the local wall and guide gaps [D3–D5], not a lack of visual features.

**Recommendation:** keep the exterior/control datums fixed while investigating the inner cavity and channel geometry. Do not borrow a commercial thin-wall, lightweight construction claim. The existing **2.3/2.5 mm wall-parameter trials are candidates only**, not prescribed successful repairs.

**Next-stage acceptance, not performed here:**

- Reproduce the inherited **1.249505926 mm** wall reading and investigate both flanks/channel ends. The arithmetic shortfall to **1.6 mm** is **0.350494074 mm**; that is a thickness deficit, not a validated surface-offset distance. Disclose missing rays and incomplete coverage.
- Resolve the inherited guide minimum of approximately **0.314665 mm** against **≥0.4 mm** nominal static clearance: about **0.085335 mm** short. Do not gain guide room by thinning structural material below its target, moving caps, enlarging the envelope or deleting the rear body.
- Preserve **≥0.4 mm cap perimeter gaps**, **≥0.5 mm wheel lateral gaps** and separately qualify **≥0.2 mm swept clearance** with real mechanisms/tolerances. Static non-interference alone cannot pass these gates.
- Recheck all **21 bodies**, retaining explicit justification for the sole provisional PCB/USB reservation exception and no unchecked/truncated/budget remainder. Rebuild/restore **L122/126, W64/68** on the actual corrected candidate; retain **35 zero-DOF sketches**, zero timeline errors and mirrored geometry. Numerically disposition the **0.4 mm service-gap passage** without hiding `InteriorCavity`'s warning; save/reopen verification belongs to a separately authorized CAD task.

## 2. Protect both flanks without turning four controls into two

**Evidence:** Corsair explicitly documents left/right forward/back controls and raised versus smooth non-clickable magnetic options [C1–C3]. ASUS's “right-handed symmetrical” shape and Basilisk's right-handed thumb-rest design are **not** equivalent bilateral precedents [A1, R1].

**Recommendation:** retain all four cap bodies and plan independently testable actuation/mapping on both flanks. Keep the **0.3 mm protective-rail/recess intention** from the earlier brief, but do not claim an existing rail or infer opposite-flank protection from symmetry. Within the clearance correction, preserve the existing exterior; if protection requires a new outer shape, separate that proposal for approval rather than quietly changing the envelope or cap positions. Corsair's non-clickable cover strategy is a lesson, not a replacement for these four controls. Optional unused-flank lockout may supplement, never substitute for, four physical mechanisms.

**Next-stage acceptance:** prove actual switch operating/overtravel limits, retention, tolerances and full-motion clearances; **0.5 mm proposed cap travel is not an approved switch stroke**. Then run the earlier formative both-hand trial: at least **6 evaluators**, including **3 habitual left-hand users**, targeting **zero accidental opposite-flank actuations per participant per hand in 10 minutes**. This small trial would not establish universal comfort.

## 3. Use fine matte and restrained contrast, not copied decoration

**Evidence:** Harpe II Ace explicitly specifies a smooth matte coating [A1]. Current M75 color names show an expressive-color option without establishing physical texture [C2]. The translucent chassis is specifically documented for Basilisk **Phantom Green**, not every Basilisk finish [R2].

**Recommendation:** retain an opaque fine-matte charcoal palm surface, slightly darker caps/rails and low-gloss diffusers as the original split-arc direction. Keep tactile differentiation local and bilaterally identical; avoid large glossy panels, fake carbon weave, ornamental vents, brand graphics or a translucent showcase of unfinished internals. Resolve seam continuity around the existing split paddles rather than adding cosmetic parts. Do not add conductive decorative coatings near an unresolved antenna allocation.

**Next-stage acceptance:** compare real finish coupons for glare, fingerprints, cleaning and grip, then both-hand handling samples. No numerical roughness/gloss specification, molding recipe, coating durability or material qualification is justified by these webpages. Keep fasteners/caps/guides serviceable without trapping them under decorative adhesive or skate removal. Finish changes must not conceal the wall/clearance failures in recommendation 1.

## 4. Keep three quiet light paths, with off as a genuine option

**Evidence:** Razer documents configurable underglow, with a specifically attributed **12-zone Phantom Green** example [R1–R2]; this is not a requirement to match its LED count. ASUS documents RGB-off operation [A1]. Corsair's published power conditions differ by transport and RGB state [C2–C3], so lighting cannot be treated as a free visual effect.

**Recommendation:** keep two narrow flank arcs plus the separate rear halo, not extra exterior zones. Retain the research intent of **1.2 mm exposed bands / 4 mm dark breaks**, pending dimensional confirmation. Reserve serviceable diffusion/baffling only after wall and guide room is proven. The earlier **2 mm internal guide / 1 mm opaque-baffle** figures remain allocation proposals, not verified fitted parts.

Specify **default-off, dim, static-color and off controls** as future behavior; do not claim they work. Keep the rear halo visibly identified as **unpowered** in evidence: its feed remains unresolved. No new LED, driver, circuit or battery selection is made here, and three visible paths do not imply three electrical channels.

**Next-stage acceptance:** resolve the rear feed through a reviewed optical/electrical allocation; demonstrate diffusion, dark breaks, lack of direct LED-die view over a defined seated-view sweep, and mechanical service access. Measure current/power in each implemented transport/lighting state before discussing runtime. A glowing render, commercial battery-life figure or zone count cannot pass these checks.

## 5. Put USB data plus charging and both radios ahead of RGB

**Evidence:** Corsair explicitly says it can play in **USB wired mode while charging** [C3]; its manual labels a data port/cable and separately documents Bluetooth and 2.4 GHz [C1]. Harpe II Ace also documents wired USB/BT/2.4 GHz [A1]. None establishes V2 hardware capability or V2's arbitration rules.

**Recommendation:** preserve centered USB access and the tri-mode requirement. Prioritize actual **USB HID data during charging**, **Bluetooth HID**, and **dedicated 2.4 GHz receiver HID** before decorative lighting or extra controls. A shell opening, cable connection, provisional radio box or host-side policy test is not implementation. Do not copy a competitor's radio component, qualification, polling or runtime claims.

**Next-stage acceptance:**

- Prove real receptacle/cable-overmold clearance and strain relief; the saved connector reservation is not a plug-fit result.
- Bench-test host input in each of the **three transports**, including wired HID while charging. Distinguish an enumerated USB data host from a charge-only supply; merely receiving USB power must not be reported as wired-data operation.
- Make USB-data precedence and transitions explicit in the existing policy/implementation review: test insertion/removal from both selected radio modes, charge-only attachment, reconnect and mode/pairing changes, with **zero duplicate or stuck input events** as the proposed transition criterion. Do not invent charge-only fallback or OFF-switch behavior from styling research; review and test those cases against the actual power/transport policy.
- Check primary-button swap and independent side-button mapping in both hand configurations. Separately qualify antenna keepouts, RF/coexistence, charging safety and battery integration; no Bluetooth qualification follows from this research.

## Decision and remaining limits

**Order:** fix measured wall/guide deficits first; preserve bilateral control feasibility and data/charging access throughout; qualify finish and powered light behavior only afterward. Modernity should come from the existing split-arc proportions, clear control hierarchy and disciplined light paths—not copied shells or additional hardware promises.

This update supplies evidence and **five recommendations only**. Wall coverage, guide clearance, cavity passage, retention, switch travel, wheel axle/support/encoder/click, real connector fit, rear optical feed, power/RF/transports, both-hand comfort and manufacture remain unqualified or unresolved. Existing research, task records, canonical documents, CAD and firmware are not edited by this update.
