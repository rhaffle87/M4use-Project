# V2 premium-design update — 2026 research, not built geometry

Researched **2026-12-22**. This supplements, rather than rewrites, the [original brief](industrial_design.md). V1 remains first priority; no V2 CAD or electrical implementation is claimed here.

## Newer official references

### Logitech G PRO X2 SUPERSTRIKE — February 10, 2026

[Official Logitech announcement](https://www.logitech.com/blog/2026/02/10/pro-x2-superstrike-the-fastest-fully-customizable-click-in-competitive-gaming-lands-february-10th), retrieved successfully as a full HTML page. Locators: article byline, HITS discussion, “What Sets the PRO X2 SUPERSTRIKE Apart?” and Siwoo quotation.

- **Manufacturer statements:** adjustable click actuation, rapid-trigger resets and click-haptic intensity; HITS uses inductive analogue sensing instead of conventional microswitches.
- **Source boundary:** the statement that its shell design remains the same as PRO X SUPERLIGHT 2 occurs in a player quotation, not a dimensional or independent geometry comparison. No comparative latency, battery-life, comfort or superiority claim is adopted as established fact.
- **Original V2 judgment:** perceived modernity need not mean extra exterior parts. Keep a quiet palm surface and clear control hierarchy. Retain conventional, replaceable prototype switches rather than adding unrequested haptics/analogue actuation. This source does not qualify V2's mechanisms or establish bilateral buttons, Bluetooth or RGB.

### Razer Viper V4 Pro — March 24, 2026

[Official Razer announcement](https://www.razer.com/newsroom/product-news/viper-v4-pro-gigantus-v2-pro), retrieved successfully as a full HTML page. Locators: byline, “Razer Viper V4 Pro: When the Best Gets Better,” “Built to Last” and “Shaped by Pros. Made to Clutch.”

- **Manufacturer statements:** developed for claw/fingertip grips; an optical scroll wheel and Gen-4 optical switches; reduced shell thickness and a more compact PCB with reinforced structural elements.
- **Source boundary:** reliability, mass, latency and polling claims are the manufacturer's product claims, not measurements of our design. No such performance target or capability is transferred to V2. The announcement does not establish the required two controls on each flank or Bluetooth.
- **Original V2 judgment:** resolve a continuous shell, deliberate click separation and internal reinforcement rather than using ornamental fins or exposed lattice. Do not thin the proposed 1.9 mm prototype shell merely because a commercial mouse uses a refined thin-wall construction. The actual V2 material, process and deflection must be tested.

These are **two confirmed 2026 releases**, not an exhaustive “latest/best/most expensive mouse” ranking. No retail-price comparison or uninspected visual similarity is asserted. Corsair M75 Wireless / ASUS Pugio II remain the better verified functional precedents for bilateral controls and tri-mode connectivity; Cobra Pro remains the lighting precedent. See the original source register for those facts.

## Revised design direction to carry into CAD

**Split-arc monocoque:** symmetric fine-matte charcoal palm shell; subtly darker primary paddles and protective side rails; narrow, diffused lower light paths. The futuristic character should come from continuous curvature and controlled seams, not a copied brand silhouette. “Premium” is a design intention, not a price, material-quality or production-finish certification.

1. **True ambidexterity:** mirror exterior form, mechanisms and button reach about X=0. Retain two physical controls per flank, not a left-only thumb cluster. Protective rails sit provisionally 0.3 mm proud of the contacts; firmware flank lockout is optional and never a substitute for the four controls.
2. **One clear top sequence, rear to front:** palm shell → recessed DPI → wheel → centered USB-C nose. Keep the DPI on top, not hidden underneath. Use the existing policy's proposed **400 / 800 / 1600 / 3200 / 6400 CPI**, default 800; these are software selections, not verified sensor accuracy or implemented hardware behaviour.
3. **Restrained RGB:** keep two 1.2 mm flank arcs plus the required separate rear halo, with 4 mm dark breaks. Start RGB off; allow dim/static/off modes. The six-emitter/18-channel proposal currently feeds only the flanks: **rear-halo feed is still unresolved**. Do not draw a glowing halo in a render as if its optical/electrical implementation exists. A dedicated rear source or demonstrated optical coupling needs a reviewed allocation and power check.
4. **Service rather than ornament:** removable cover, separately replaceable caps/diffusers, accessible underside fasteners outside skates; no bonded decorative metal rim or conductive paint around the radio antenna. Actual antenna geometry remains an open floorplan gate.
5. **Tri-mode intent:** retain Bluetooth, dedicated 2.4 GHz receiver, and USB-C HID data while charging. Shell openings, provisional module/battery boxes and host-tested policy do not implement these transports. Receiver hardware, embedded firmware, charging interlocks, antenna/EMC and battery qualification remain required.

## Reconciled control-layout arithmetic — proposal only

Axes remain X left/right, +Y cable nose, Z up. Envelope remains **124 × 66 × 40 mm**. The later [electronics coordination](../Electronics/cad_handoff.md) takes precedence over the earlier styling positions:

- Wheel center **[0,41,26] mm**, OD20 × width7.4, axis X; its undeformed swept box is X±3.7, Y[31,51], Z[16,36]. Axle, supports, encoder, click travel and tolerances are additional unresolved envelopes.
- Keep the earlier **24 × 8.4 mm** nominal wheel-opening target, now centered at Y41: Y[29,53], X±4.2. This gives nominal projected wheel-to-opening margins of **2 mm longitudinal / 0.5 mm lateral**. These are 2D allocation margins, not 3D or worst-case moving clearances.
- DPI contact **6 × 8 mm**, centered **[0,15,≈36]**: Y[11,19]. Wheel-opening rear edge Y29 minus DPI front edge Y19 gives **10 mm projected separation**, exceeding the original ≥6 mm target by 4 mm. A curved shell, bezel, lever and complete wheel motion still need CAD checks.
- Side contacts **13 mm longitudinal × 5 mm high**, centers Y−4/+14, Z20, outer X≈±32. Their Y intervals are [−10.5,2.5] / [7.5,20.5], giving **5 mm projected separation** per flank. They remain mirrored; the ±32 contact targets leave only **1 mm lateral envelope headroom** to ±33 before rail/curvature details. No rail/body fit is established by this arithmetic.
- Keep minimum structural-wall target **1.6 mm**, nominal upper/base walls **1.9/2.0 mm**, initial moving-cap perimeter gap **0.4 mm/side**, and target **≥0.2 mm swept clearance after a qualified tolerance stack**. The provisional 0.5 mm cap travel is not an approved D2LS switch stroke.

The later positions have **not** been frozen into geometry. The earlier research's Y31/Y9 and side Y5/Y22 placements remain preserved as history; do not mix their opening or reach calculations into the later layout.

## Next design proof, once V1 priority permits

Build an original parameter-driven symmetric model in `Revision_V2/`, leaving V1 originals and failed evidence untouched. Before saving a candidate: verify 124×66×40 mm envelope, mirrored controls, four side caps, one top DPI, explicit wheel/USB/light-guide openings, ≥1.6 mm residual walls, full-scope interference accounting, real switch travel and the L122/126/W64/68 parameter trials. Distinguish electronics keepouts from real parts and unresolved antenna/halo allocations from completed integration. Physical both-hand comfort, retention and all three working transports require separate hardware tests.
