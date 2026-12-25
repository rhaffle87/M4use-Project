# V2 industrial-design research and brief

Research date: **2026-12-22**. Scope: industrial design only; no CAD, electronics or firmware changes. Source IDs resolve to official URLs below and evidence records in `sources.json`.

**Later research/coordination:** [2026 premium-design addendum](modern_design_2026_addendum.md) adds verified Logitech PRO X2 SUPERSTRIKE and Razer Viper V4 Pro announcements and reconciles the later wheel/DPI/side-control coordinates. The earlier coordinates below remain historical proposals; use the addendum and electronics handoff for subsequent design work. V2 CAD remains paused behind V1.

## 1. Reference hierarchy — verified facts versus interpretation

These are selected precedents, **not a claim to identify the newest mice in 2026**. Dimensions are manufacturer-published **L × W × H**, not independently measured or necessarily identical width conventions.

1. **Corsair M75 Wireless — primary functional/form reference; 2024 generation.** Launched **2024-02-29**. Published size **128 × 65 × 42 mm**; 2.4 GHz SLIPSTREAM, Bluetooth 4.2 and USB-C; two-zone RGB. Its manual identifies left forward/back and right forward/back buttons and USB charging/data; Corsair's companion article documents magnetic caps that can sit protruding or flush. [C01–C03]
   - **Design interpretation:** strongest fit to bilateral controls plus tri-mode connectivity. Borrow the restrained, continuous shell treatment and protected opposite-hand controls as principles, not its silhouette, button outlines or lighting geometry. Do not copy its DPI location: V2 specifically needs a top button behind the wheel.
2. **ASUS ROG Pugio II — secondary bilateral/tri-mode precedent; 2020 generation.** ASUS's announcement is dated **2020-01-06** in its indexed official article; the article body could not be retrieved. Published size **126 × 57 × 40 mm**; USB-C wired, Bluetooth 5.1 and RF 2.4 GHz. Configurable magnetic buttons on both flanks allow up to four side buttons or none; ASUS lists three RGB zones. [A01–A03]
   - **Design interpretation:** useful evidence for flatter, configurable bilateral controls and serviceable covers. Reject the busy surface graphics and translucent showcase treatment for V2. Do not treat its quoted width as a measured grip width.
3. **Razer Cobra Pro — secondary contemporary lighting reference; 2023 generation, not a bilateral-control reference.** Announced **2023-06-29**. Published size **119.6 × 62.5 × 38.1 mm**; HyperSpeed 2.4 GHz, Bluetooth and USB-C wired connectivity; 11 individually programmable lighting zones with underglow. Razer explicitly calls the form **“right-handed symmetrical.”** [R01–R02]
   - **Design interpretation:** study controlled underglow and compact visual proportions; neither a symmetric-looking outline nor RGB establishes true ambidexterity. V2 must add mirrored functional controls rather than inherit this control layout.
4. **Logitech G903 HERO — older bilateral-control precedent, not the preferred exterior direction.** The HERO refresh was announced **2019-06-11**; this dates the refresh, not the original G903. Published size **130 × 67 × 40 mm**; official specifications list ambidextrous design, removable side buttons and supplied **2× left + 2× right** buttons. LIGHTSPEED receiver connectivity and USB charging/data are documented. [L01, L03]
   - **Design interpretation:** useful bilateral configurability, but reject its more segmented exterior and complex top-control cluster. **Not a tri-mode precedent:** the reviewed official specifications document LIGHTSPEED and USB, not Bluetooth. The conclusion that Bluetooth is unsupported is a supported-interface inference, not an explicit manufacturer “no Bluetooth” quote. The separately reviewed **G903 SE** guide corroborates full/left/right/no-side-button configurations and wired data, but its battery/sensor specifications must not be attributed to HERO. [L01–L02]

**Ranking decision:** M75 Wireless first for requirements fit; Pugio II next for bilateral/tri-mode controls; Cobra Pro next for lighting only; G903 last as a legacy control lesson. M75 Wireless (2024) and Cobra Pro (2023) are the more recent styling references **within this set**. Pugio II (2020) and G903 HERO (2019) are older precedents. This priority is original design judgment, not a source claim. The optional Viper V3 Pro is omitted to keep the evidence set focused.

## 2. Original V2 direction — proposed, not source-derived or validated

**Concept: “split-arc monocoque.”** A quiet, symmetric charcoal shell, two separate primary click paddles and a narrow central wheel/DPI spine. Futuristic character comes from continuous highlights, precise seams and three restrained light-guide paths—not extra fins, fake vents or copied brand signatures. All numbers below are **starting design targets**, not measurements of an existing V2 model or ergonomic certification.

### Envelope and symmetry

- **124 × 66 × 40 mm** maximum rigid-body envelope, including caps and light guides but excluding cable. CAD baseline tolerance: ±0.1 mm to these nominal dimensions; physical print tolerances require separate qualification.
- Retain the project's axis convention: **X lateral (+right), Y longitudinal (+front), Z up; desk Z=0**. Proposed envelope runs **Y=−62…+62** and **X=−33…+33**. Keep the sensor projection at `(0,0,0)` provisionally; electronics integration must approve it. These proposed V2 coordinates do not replace V1's documented datums.
- Crown peak at **(0, −8, 40)**; both flanks mirror about **X=0**, with **58 mm grip width at Y=0, Z=16**. No left-only thumb shelf, handed twist or lateral hump offset. Match left/right transverse profiles within **0.1 mm** in CAD.
- Target relaxed-claw/palm use without claiming universal hand fit. Validate both hands with physical mockups before freezing crown position and grip width.

### Controls and cable access

- **Exactly four side paddles: two per flank.** Initial thumb-contact centers: **(±29.5, +22, 20)** forward and **(±29.5, +5, 20)** back, mirrored. Each contact face is **13 mm longitudinal × 5 mm high**, giving a **4 mm edge-to-edge separation**. Blend supporting rail geometry to these targets; do not force the whole flank to a constant width.
- Recess each side contact **0.3 mm** below its adjacent protective rail to reduce ring/pinky activation. Keep identical mechanisms and reach on both sides. An optional firmware lockout of the unused flank may supplement, but must not replace, four physical buttons. Initial total cap-travel target **0.5 mm**, subject to the chosen switch's operating/overtravel limits and physical actuation tests.
- Wheel centered on **X=0**, axle provisionally **Y=+31**; reserve a visible opening **Y=+19…+43**, **8.4 mm** wide. Final wheel/encoder Z stack follows selected hardware, not this styling brief.
- **One top DPI button behind the wheel**, centered **X=0, Y=+9**, with a **6 × 8 mm** contact face. Its front edge at **Y=+13** leaves **6 mm** to the rear edge of the wheel opening. Recess the contact **0.4 mm** below its bezel; no substitute underside DPI-only arrangement.
- Primary click contact targets **X=±16, Y=+37**, with mirrored curvature and **0.8 mm nominal visual separation** from the center spine. Keep identical support geometry and force targets, to be established with switches.
- Front-centered **USB-C** opening at **X=0, Y=+62**; reserve an initial **12 × 7 mm** exterior access mouth with **1.5 mm maximum recess** to the connector face. This is an opening target, not connector dimensions or a proven plug fit. Check actual cable overmolds and strain relief without a proprietary forked plug.
- Bluetooth, 2.4 GHz receiver mode and **USB-C wired data while charging** are requirements, not styling-derived capabilities. Put a labeled **BT / OFF / 2.4G** selector and separate pairing control underneath; wired-mode arbitration belongs to the wireless/electronics design. Do not promise a radio chipset, battery capacity, runtime or polling rate here.

### Light, material and construction

- Use **two 1.2 mm visible light-guide arcs**, one per lower flank from approximately **Y=+30 to −35**, centered around **Z=8**. Add a separate **1.2 mm rear U-shaped halo** around the tail, with **4 mm dark breaks** separating it from each side arc. These are three visible paths; LED count/electrical zone count remains an electronics decision.
- Reserve **2 mm nominal internal light-guide thickness** and **1 mm opaque baffles** behind the illuminated slots. Require diffuse output with no directly visible LED dies at seated viewing angles. Provide dim/off and static-color modes; RGB brightness is subordinate to battery and thermal validation. No illuminated brand-logo copy.
- Proposed finish: fine-matte charcoal polymer, subtly contrasting black rails and low-gloss translucent diffusers; no large glossy panels or decorative carbon-fiber imitation. Consider PC/ABS for a future molded shell; use separately qualified printable polymers for prototypes. Do not assume printed and molded stiffness or tolerances are equivalent.
- Prototype starting walls: **1.9 mm upper shell**, **2.0 mm base**, and **≥1.6 mm residual structural wall** outside deliberate apertures; use coupon and section checks before thinning. Moving-cap perimeter clearance begins at **0.4 mm per side**, adjusted from measured printer capability. Keep **≥0.2 mm clearance through the full cap-travel sweep** after tolerance analysis.
- Use a removable upper cover and underside-accessible fasteners outside skate footprints. Keep light guides and side caps replaceable; do not trap them behind adhesive skates. Rounded palm-contact edges start at **R1.0 mm minimum**, subject to comfort testing.
- **No decorative metal ring, metal-coated shell or conductive paint near the antenna.** Reserve the antenna keepout exactly as specified by the wireless engineer/module manufacturer; no unsupported universal clearance distance is invented here. Existing electronic connector shields are a separate RF integration matter. This brief does not own wireless circuitry or its files.

## 3. Acceptance gates for the next design stage

All gates are **planned / not yet tested**; this research delivery is not a mechanical or electrical pass.

1. **Envelope/symmetry:** CAD bounding box **124 × 66 × 40 mm ±0.1 mm**; crown **X=0, Y=−8, Z=40**; mirrored flank/control deviation **≤0.1 mm**. Parameter trials **L=122/126 mm** and **W=64/68 mm** must rebuild without errors, preserve bilateral symmetry and retain required clearances before restoration to nominal.
2. **Controls:** count **2 side buttons per flank + 1 top DPI behind wheel**; wheel/DPI projected gap **≥6 mm** at nominal. Check all moving bodies through **0.5 mm proposed side-cap travel**, reconcile real switch travel, and report **zero unintended overlaps** with a complete collision check; record intentional actuator contacts separately.
3. **Thickness/fit:** minimum structural wall **≥1.6 mm** outside apertures; moving-part swept clearance **≥0.2 mm** at worst-case qualified tolerances. Validate LED/guide/baffle/PCB/antenna keepouts in the assembled model rather than screenshots alone.
4. **Handedness:** same functional reach test in both hands with at least **6 evaluators spanning hand sizes**, including at least **3 habitual left-hand users**. Initial usability criterion: **zero unintended opposite-flank actuations per participant per hand during a 10-minute mixed-use trial**. Failure triggers rail/recess/reach revision; this small trial is formative, not population-level proof.
5. **Ports/connectivity:** actual cable gauge/plug checks show **zero shell interference** for each selected USB-C cable; bench-test HID input in **all 3 transports** and wired data during charging. Firmware must expose primary-button swap and independent side-button mapping. RF keepout approval and coexistence/range testing are separate integration gates.
6. **Lighting/manufacture:** verify **2 side arcs + 1 rear halo**, nominal **1.2 mm** luminous width and **4 mm** dark breaks; no direct LED-die view in a defined seated viewing-angle sweep. Qualify slicer orientation, supports, cap fit and diffuser appearance on a physical prototype before production claims.

No price, battery-life, achieved mass, comfort, RF performance or manufacturing-readiness claim is made. No competitor geometry is proposed for tracing or reproduction.

## Official sources

- **C01** — [Corsair M75 and M75 Wireless: everything you need to know](https://www.corsair.com/us/en/explorer/gamer/mice/corsair-m75-and-m75-wireless-everything-you-need-to-know/) — comparative specifications.
- **C02** — [Corsair M75 Wireless manual](https://www.corsair.com/us/en/explorer/gamer/mice/m75-wireless/) — bilateral controls, side-button swapping, charging/data.
- **C03** — [Corsair M75 family launch](https://www.corsair.com/newsroom/press-release/corsair-makes-another-leap-in-fps-gaming-mice-with-new-additions-to-m75-family) — 2024-02-29 launch.
- **A01** — [ASUS ROG Pugio II specifications](https://rog.asus.com/mice-mouse-pads/mice/ambidextrous/rog-pugio-ii-model/spec/) — dimensions, connectivity.
- **A02** — [ASUS ROG Pugio II features, UK](https://rog.asus.com/uk/mice-mouse-pads/mice/ambidextrous/rog-pugio-ii-model/) — bilateral magnetic buttons, RGB comparison.
- **A03** — [ASUS Pugio II announcement](https://rog.asus.com/us/articles/the-rog-pugio-ii-is-an-upgraded-go-anywhere-do-anything-gaming-mouse/) — date from official search excerpt only; direct fetch returned HTTP 504.
- **L01** — [Logitech G903 HERO product page](https://www.logitechg.com/en-us/shop/p/g903-hero-wireless-gaming-mouse) — specifications and package contents, including embedded page data.
- **L02** — [Logitech G903 SE setup guide (PDF)](https://www.logitech.com/assets/65843/g903-lightspeed-wireless-gaming-mouse-qsg.pdf) — printed pages 4–6, 8; SE-specific corroboration only.
- **L03** — [Logitech HERO refresh announcement](https://ir.logitech.com/news/news-details/2019/Logitech-G-Expands-HERO-16K-Sensor-to-New-Line-Up-of-Gaming-Mice/default.aspx) — 2019-06-11 refresh.
- **R01** — [Razer Cobra Pro product page](https://www.razer.com/gaming-mice/razer-cobra-pro) — FAQ, connectivity, RGB and embedded Size specifications.
- **R02** — [Razer Cobra line announcement](https://www.razer.com/newsroom/product-news/the-razer-cobra-pro-and-razer-cobra-emerge-a-distinct-new-mouse-line-thats-perfect-for-play) — 2023-06-29 announcement.
