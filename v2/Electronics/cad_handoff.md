# Parent CAD handoff — PROVISIONAL keepouts only

Use [cad_envelopes.json](cad_envelopes.json) for machine-readable numbers. No CAD solids were created by this electronics task; the parent owns their representation. No fabrication outlines, Gerbers, STEP parts or routed components are delivered.

## Datums accepted without translating the old PCB

X is left/right (+right), +Y is the cable nose, Z up; optical axis at X=Y=0. External target is 124 L × 66 W × 40 H mm, **not** a rectangular interior. Main board allocation X±22, Y[-18,55], Z[5,6.6] = **44 × 73 × 1.6 mm**. Retain lens-bottom target **Z=2.4 mm**; new sensor/lens mechanical compatibility has not been established. Do not apply the old board's +5 mm translation or old mounting holes.

**Coordination precedence — documentation only:** the [industrial-design brief](../Research/industrial_design.md#controls-and-cable-access) records earlier styling proposals: wheel axle Y=+31, DPI Y=+9, and rear/front side contacts Y=+5/+22 at X=±29.5. The parent's **later accepted electronics coordination targets take precedence for this handoff**: wheel centre [0,41,26], DPI centre [0,15,≈36], and side-cap centres Y=−4/+14, Z=20, outer X≈±32. `cad_envelopes.json` already follows those later targets and is unchanged. Preserve the earlier research as history; its opening positions, reach assumptions and wheel/DPI gap calculations must be reconciled against the later targets before any geometry freeze. This note establishes coordinate precedence, **not completed CAD, mechanism reconciliation or a clearance pass**. The external target remains **124 × 66 × 40 mm**.

Battery keepout X±13.5, Y[-48,-12], Z[10,17] = **27 × 36 × 7 mm** including swelling/wires, not a selected 7 mm-thick battery. Where it overlaps the main board in XY, the vertical gap to bare board top is **3.4 mm**; component, insulation, adhesive and assembly tolerances must fit inside that gap, not be added afterward.

Side boards are X[-24.6,-23] and X[23,24.6], Y[-14,24], Z[13,25]. Their **38 mm longitudinal / 12 mm vertical / 1.6 mm thickness** envelopes are mirrored. Caps at Y=-4/+14, Z=20, outer X≈±32 are control targets, not switch-plunger locations. Nominal cap-to-board-outside distance is about **7.4 mm**; symmetric levers/supports and travel still need design.

## Real module body versus antenna space

Recommended prototype module: **Raytac MDBT50Q-1MV2**, body **10.5 × 15.5 × 2.05 mm** [S02 in source register]. Candidate body X[7,17.5], Y[2,17.5], Z[6.6,8.65] fits inside the parent's possible X[5,21], Y[2,20], Z[6.6,12] zone. It is inside the main-board XY allocation, with inner-edge X=7 >6.5 guard and **1.55 mm** nominal X separation from the sensor body's X=5.45 edge. Body rotation/antenna-end orientation and landing pattern are **not qualified**.

**The antenna is not cleared by the body-fit result.** Manufacturer text requires an antenna-area no-ground region on every PCB layer and recommends board-edge placement [S02, S03]. Raster clearance/reference drawings could not be visually read in this session. Therefore no minimum vendor antenna-clearance dimension or approved orientation is asserted.

For parent space negotiation only, an intentionally separate **assumed exploration halo** adds 5 mm around the whole module in XY and 10 mm above it: X[2,22.5], Y[-3,22.5], Z[6.6,18.65]. This is **not** Raytac's required keepout and is neither necessary nor sufficient proof of RF performance. It overlaps the provisional sensor box by **191.475 mm³** in a bounding-box calculation and extends **0.5 mm** beyond the board's right edge in XY. This is a declared **open RF floorplan blocker**, not permission for physical interference and not a proposed board cutout.

Parent action: keep module body and RF reservation visibly distinct; do not freeze this interior placement. Evaluate an edge-facing module relocation/board-edge revision with actual antenna drawing, or the external-antenna variant with a separately qualified radiator/cable envelope. A rear location conflicts with the battery allocation; moving RF there blindly is not a resolution. Reserve plastic rather than metal/coating near the radiator; keep battery foil, screws, light-strip copper, flex/cables, buck-boost loops and USB cable effects in the RF review. RF detuning/desense testing remains necessary even after geometry passes.

## Tall controls and low electronics

Wheel centre [0,41,26], OD20, width7.4, axis X gives swept wheel bbox X±3.7, Y[31,51], Z[16,36]. This excludes axle, travel, encoder, cradle and wiring. Its axle is **19.4 mm above main-board top**, so an old 11 mm-height encoder cannot simply be assumed to reach it. Use a qualified raised carrier/daughterboard or mechanism; no part selected.

DPI centre target [0,15,≈36] is **29.4 mm above main-board top**. It needs a symmetric lever or a raised switch board; it is not a 29.4 mm-tall tact switch. Avoid wheel/DPI control interference and preserve required travel/clearance in the real shell.

Proposed front-left power circuit space X[-21,-6], Y[2,20], Z[6.6,10.6] is a **circuit allocation**, not the dimensions of BQ24074/TPS63031 alone. USB nose reservation X±6, Y[48,58], Z[5,11] is also unqualified; it extends beyond the board as connector/mating-space negotiation. Receptacle, solder tabs, cable plug, ESD and insertion loads need actual drawings. Do not inherit the canonical port's mating plane without checking.

All other placements, mounting holes, underside clearance, switch/battery connectors, RGB emitter/diffuser routing and assembly tolerances remain open. The analytic checks in Validation cover only supplied boxes and named scalar targets, not a full shell interference analysis, exact antenna clearance, manufacturing fit or optical alignment.
