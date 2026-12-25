# Component Specifications — OpenSource-Mouse

**Project:** OpenSource-Mouse (Wired USB-C Baseline + Modular Wireless Envelope)  
**Author:** `@helium-research`  
**Date:** 2026-12-20  
**Status:** Draft for `@helium-reviewer` Stage 1 Review

> [!IMPORTANT]
> **Data Provenance Tag Legend**  
> - **`[VERIFIED]`** — Confirmed directly from manufacturer datasheet or published open-source specification.  
> - **`[DERIVED]`** — Computed mathematically from `[VERIFIED]` dimensions and assembly stack-up.  
> - **`[ASSUMED]`** — Engineering estimate or conservative envelope where verified dimensions are unavailable. Historical PCB envelope values are superseded by the routed KiCad designs and BOM cited below; do not use them for fabrication.

---

## 1. Master Hardware Stack Summary

| Subsystem | Selected Component | Qty | Tag | Key Envelope (`X × Y × Z`, mm) | Primary Notes |
|---|---|---|---|---|---|
| Optical Sensor | PixArt `PMW3360DM-T2QU` | 1 | `[VERIFIED]` / `[ASSUMED]` | `10.90 × 16.20 × 5.00` (body est.) | 16-pin molded lead-frame DIP, integrated 850 nm IR LED |
| Optical Lens | PixArt `LM19-LSI` | 1 | `[VERIFIED]` / `[ASSUMED]` | `10.90 × 16.20 × 2.60` (stack) | **2.40 mm** lens-to-surface Z-height `[VERIFIED]` |
| Main Click Switches | Omron `D2FC-F-7N` (alt: Kailh GM 8.0) | 2 | `[VERIFIED]` | `5.80 × 12.80 × 6.50` (body) | Plunger FP `7.35 mm`, OP `6.90 ± 0.2 mm`, pitch `5.08 mm` |
| Scroll Encoder | TTC Gold Dustproof / Kailh `CEN98` **11 mm** | 1 | `[VERIFIED]` / `[ASSUMED]` | `4.00 × 12.00 × 15.00` (env.) | **11.0 mm** shaft center height `[VERIFIED]`; `1.74 mm` hex core |
| Middle-Click Switch | Kailh Silent Square `CMI627301D07` | 1 | `[VERIFIED]` | `6.20 × 6.20 × 7.30` (FP) | OP `7.10 ± 0.2 mm`, `70 ± 20 gf` |
| Side Button Switches | Omron `D2LS-21` (SMD) | 2 | `[VERIFIED]` | `3.00 × 8.60 × 4.80` (mounted vert.) | FP `3.50 ± 0.2 mm`, `0.6 N` (`61 gf`), mounted on vertical sub-PCB |
| USB-C Receptacle | HRO `TYPE-C-31-M-12` (16-pin) | 1 | `[VERIFIED]` | `8.94 × 7.35 × 3.16` | Mid/top-mount SMD receptacle at front nose |
| MCU (Wired Baseline) | Raspberry Pi `RP2040` (QFN-56) | 1 | `[VERIFIED]` | `7.00 × 7.00 × 0.90` | Same `7 × 7 mm` footprint as wireless `nRF52840` |
| Wireless MCU (Future) | Nordic `nRF52840` (aQFN73) | (0) | `[VERIFIED]` | `7.00 × 7.00 × 0.90` | Reserved upgrade path |
| Wireless Battery (Future) | LiPo pouch (`402030` / `502030` / **`602035`**) | (0) | `[VERIFIED]` | Keep-out `24.0 × 37.0 × 6.5` | Accommodates up to `602035` (`6×20×35 mm` + PCM) |
| Main PCB | Routed KiCad PCB; historical mechanical envelope superseded | 1 | Routed design / BOM | See `Electronics/KiCad/mouse_electronics.kicad_pcb` for geometry and `Electronics/BOM/bom.csv` for components | Do not use the historical envelope for fabrication |
| Side Sub-PCB | Routed vertical KiCad PCB; historical mechanical envelope superseded | 1 | Routed design / BOM | See `Electronics/KiCad/side_pcb/mouse_side_pcb.kicad_pcb` for geometry and the BOM for components | 4-pin JST SH interconnect at `SIDE:J1` |
| Scroll Wheel | Custom 3D-printed/rubber-rimmed wheel | 1 | `[ASSUMED]` | `7.60 × Ø24.00` (`1.74 mm` hex axle) | Fits 11 mm encoder core + right pivot cradle |
| PTFE Skates | Virgin PTFE die-cut/pill + sensor ring | 6 pcs | `[VERIFIED]` / `[ASSUMED]` | `0.80 mm` thick (recess `0.30 mm`) | `0.50 mm` net protrusion above chassis bottom |
| Chassis Inserts | M2 brass heat-set inserts (`M2 × 4 mm`) | 4 | `[VERIFIED]` | `Ø3.6 × 4.0` (pilot `Ø3.2`, depth `4.8`) | Min boss OD `7.0 mm` |
| Chassis Screws | M2 × 8 mm flat-head countersunk (ISO 10642) | 4 | `[ASSUMED]` | `Ø2.0 × 8.0` (head `Ø3.8 × 1.2`) | Recessed flush into lower chassis floor |
| PCB Screws | M2 × 4 mm pan-head self-tapping / insert | 4 | `[ASSUMED]` | `Ø2.0 × 4.0` | Secures main PCB to lower chassis standoffs |

---

## 2. Detailed Component Specifications

### 2.1 Optical Sensor & Lens: PixArt `PMW3360DM-T2QU` + `LM19-LSI`
- **Sensor Package:** 16-pin molded lead-frame DIP, integrated 850 nm IR LED illumination source `[VERIFIED]`.
- **Optical Interface:** 4-wire SPI (`SCLK`, `MOSI`, `MISO`, `NCS`), active-low `NRESET`, `MOTION` interrupt `[VERIFIED]`.
- **Supply Voltages:** `VDD = 1.8–2.1 V` (core), `VDDIO = 1.8–3.3 V` (digital I/O) `[VERIFIED]`.
- **Nominal Horizontal Package Envelope:** **`10.90 mm (X) × 16.20 mm (Y)`** `[VERIFIED]` (oriented along Y for narrow mouse footprint).
- **Sensor Body Height Above PCB Top:** **`5.00 mm`** max envelope `[ASSUMED]` (typical molded DIP optical stack ~4.1–5.0 mm).
- **LM19-LSI Lens Z-Height (CRITICAL):** **`2.40 mm`** nominal vertical distance from the bottom reference plane of the LM19-LSI lens to the desk/mousepad tracking surface (`Z = 0.00 mm`) `[VERIFIED]`.
  - Recommended tracking tolerance: maintain `2.40 ± 0.20 mm` across desk/pad contact `[DERIVED]`.
  - Assembly rule: lower chassis features a rigid aperture ring/skirt around the lens window, and PTFE skates surround the aperture closely to stabilize Z-height on soft cloth pads `[VERIFIED]`.
- **LM19-LSI Vertical Body Stack:** Spans from `Z = 2.40 mm` (lens bottom reference) up to `pcb_bottom_z = 5.00 mm` (**`2.60 mm`** internal cavity allowance) `[ASSUMED]`.
- **PCB Optical Cutout / Aperture:** Rectangular cutout **`12.0 mm (X) × 12.0 mm (Y)`** centered at optical axis `(sensor_x, sensor_y)` = `(0.00, 0.00)` `[ASSUMED]` (verify against physical LM19-LSI flange & guide-post positions before fabricating production PCB).
- **Lower Chassis Bottom Aperture:** Rounded rectangular window **`10.0 mm (X) × 12.0 mm (Y)`** (`R = 2.5 mm` corners) centered at `(0.00, 0.00)` in the lower chassis bottom plate (`Z = 0.50` to `2.50 mm`), surrounded by the **rounded-rect sensor ring PTFE skate** (`OD 20.0 × 22.0, R = 5.0` / `ID 12.4 × 14.4, R = 3.2`, giving `1.20 mm` flat margin outside the aperture) `[ASSUMED]`.

**16-Pin Summary (`PMW3360DM-T2QU`, `[VERIFIED]`):**
| Pin | Signal | Pin | Signal |
|---|---|---|---|
| 1 | NC | 9 | MOTION |
| 2 | NC | 10 | SCLK |
| 3 | VDDPIX | 11 | MOSI |
| 4 | VDD | 12 | MISO |
| 5 | VDDIO | 13 | NCS |
| 6 | NC | 14 | NC |
| 7 | NRESET | 15 | LED_P |
| 8 | GND | 16 | NC |

---

### 2.2 Main Click Microswitches: Omron `D2FC-F-7N` (Drop-in alt: Kailh GM 8.0)
- **Body Dimensions (`W × L × H`):** **`5.80 × 12.80 × 6.50 mm`** (tolerance `±0.15 mm`) `[VERIFIED]`.
- **Terminal Layout:** 3 straight through-hole pins (`COM`, `NO`, `Dummy/Anchor`), **`5.08 ± 0.1 mm`** pin pitch, recommended PCB hole `Ø1.2–1.4 mm` `[VERIFIED]`.
- **Total Height (with un-trimmed pins):** ~`10.2 mm` → pins protrude ~`3.7 mm` below switch base (~`2.1 mm` below `1.6 mm` PCB; trim to `≤1.5 mm` during assembly so pins clear lower chassis floor at `2.50 mm` below `pcb_bottom_z = 5.00 mm`) `[VERIFIED]` / `[DERIVED]`.
- **Plunger Position Along Length:** **`2.90 mm`** from front edge of `12.80 mm` body `[VERIFIED]`.
- **Plunger Free Position (FP):** **`7.35 mm`** above PCB top seating plane `[VERIFIED]`.
- **Plunger Operating Position (OP):** **`6.90 ± 0.20 mm`** above PCB top seating plane `[VERIFIED]`.
- **Pretravel / Total Travel:** `~0.30 mm (±0.20 mm)` pretravel / `~0.60 mm` total travel `[VERIFIED]`.
- **Orientation in Mouse:** Length along `Y` axis, plunger oriented toward front (`+Y`), centered at `X = ±17.50 mm`.

---

### 2.3 Scroll Wheel Encoder: TTC Gold Dustproof / Kailh `CEN98` **11 mm**
- **Mounting Height:** **`11.00 mm`** (measured vertically from PCB top surface to center of hollow hex core shaft) `[VERIFIED]`.
- **Hollow Hex Core Aperture:** **`1.74 ± 0.02 mm`** across flats `[VERIFIED]`.
- **Detent Torque / Lifespan:** Kailh `CEN98`: ~`20–40 gf·cm`, `300k–800k` cycles; TTC Gold Dustproof: ~`15–30 gf·cm`, `~3M` cycles `[VERIFIED]`.
- **Pin Configuration:** 3 signal DIP pins (`2.54 mm` standard pitch region) + 2 mechanical solder anchor tabs `[VERIFIED]`.
- **Conservative Housing Envelope (`X × Y × Z`):** **`4.00 × 12.00 × 15.00 mm`** `[ASSUMED]` (typical metal shell is ~`2.2–2.5 mm` thick + mounting tabs/clearance).
- **Mounting Position:** Left (`-X`) side of the scroll wheel so the right (`+X`) side holds the pivot cradle arm and middle-click switch.

---

### 2.4 Middle-Click Switch: Kailh Silent Square `CMI627301D07`
- **Body Dimensions (`X × Y`):** **`6.20 × 6.20 mm`** `[VERIFIED]`.
- **Free Position Height (FP):** **`7.30 mm`** above PCB top seating plane `[VERIFIED]`.
- **Operating Position (OP):** **`7.10 ± 0.20 mm`** above PCB top seating plane `[VERIFIED]`.
- **Operating Force:** `70 ± 20 gf` `[VERIFIED]`.
- **Lifespan:** ~`3 million` cycles `[VERIFIED]`.
- **Rating:** Low-current signal switching (e.g., `50 mA / 12 VDC`) `[VERIFIED]`.
- **Note:** Quiet damped actuation prevents harsh click echo through the hollow scroll cradle.

---

### 2.5 Side Button Switches (Forward & Backward): Omron `D2LS-21`
- **Package Type:** 2-pin ultra-subminiature SMD microswitch `[VERIFIED]`.
- **Body Dimensions (upright datasheet orientation):** **`8.60 (L) × 4.80 (W) × 3.00 (H) mm`** (`±0.15 mm`; overall gull-wing pads extend wider up to ~`11.2 × 11.8 mm` nominal courtyard) `[VERIFIED]`.
- **Plunger Free Position (FP):** **`3.50 ± 0.20 mm`** above sub-PCB seating surface `[VERIFIED]`.
- **Operating Force:** **`~0.6 N (61 gf)`** (blue-dot `D2LS-21`; heavier white-dot `D2LS-11` is `1.2 N`) `[VERIFIED]`.
- **Mounted Orientation:** Rotated vertically onto the **side-button sub-PCB** (`X` normal facing `-X` outward toward the left thumb wall):
  - `3.00 mm` body depth along `X` (`0.50 mm` plunger protrusion → `3.50 mm` FP along `-X`)
  - `8.60 mm` body length along `Y`
  - `4.80 mm` body height along `Z`

---

### 2.6 USB-C Receptacle: HRO `TYPE-C-31-M-12` (16-pin)
- **Outer Shell Dimensions (`W × D × H`):** **`8.94 × 7.35 × 3.16 mm`** (`±0.15 mm`) `[VERIFIED]`.
- **Mounting Style:** Top-mount SMD with 4 through-hole shield anchor legs (rear/front edge pins).
- **Front Shell Cutout Clearance:** **`12.40 mm (W) × 6.80 mm (H)`** (`R = 2.5 mm` stadium profile) centered on the receptacle centerline (`X = 0.00, Z = 8.18 mm`) to accept standard USB-C cable overmolds `[ASSUMED]`.
- **Mating Face Offset:** Recessed **`3.50 mm`** behind the outer front nose tip (`Y = +61.00 mm` → mating face at `Y = +57.50 mm`) to protect the connector from lateral shear `[DERIVED]`.

---

### 2.7 Microcontrollers & Future Wireless Envelope
- **Baseline Wired MCU:** Raspberry Pi **`RP2040`**, QFN-56, **`7.00 × 7.00 × 0.90 mm`** `[VERIFIED]`. Runs QMK or custom zero-latency USB HID firmware (1000 Hz polling).
- **Future Wireless MCU:** Nordic **`nRF52840`**, aQFN73, **`7.00 × 7.00 × 0.90 mm`** `[VERIFIED]` (note: same square PCB area simplifies future wireless PCB revision!).
- **Future Wireless LiPo Battery Keep-Out Volume:** **`24.00 (X) × 37.00 (Y) × 6.50 (Z) mm`** `[DERIVED]` positioned behind the optical sensor (`Y = -46.50` to `-9.50 mm`) and elevated above the MCU zone (`Z = 9.00` to `15.50 mm`, `1.50 mm` clear above MCU, `>= 4.24 mm` below S1→S2 linear dome).
  - Fits any of the following standard pouch cells `[VERIFIED]`:
    - `402030` (`4.0 × 20.0 × 30.0–32.0 mm`, 150–200 mAh)
    - `502030` (`5.0 × 20.0 × 30.0–32.0 mm`, 200–250 mAh)
    - `602035` (`6.0 × 20.0 × 35.0–37.0 mm`, 380–500 mAh)
  - Note: No battery is installed in the wired baseline; CAD models a translucent keep-out solid body to guarantee future drop-in clearance.

---

### 2.8 Custom Main PCB & Side Sub-PCB (Historical Mechanical Envelopes — Superseded)
> [!NOTE]
> The mechanical PCB outlines below are retained only as historical CAD references and are **superseded by the routed KiCad designs**. Fabrication and component selection must use `Electronics/KiCad/mouse_electronics.kicad_pcb`, `Electronics/KiCad/side_pcb/mouse_side_pcb.kicad_pcb`, and `Electronics/BOM/bom.csv`; do not fabricate from these `[ASSUMED]` envelope dimensions. The electrical connector references are `J2` and `SIDE:J1`, each a 4-pin JST SH `SM04B-SRSS-TB`.

- **Main PCB Outline:** T-notched FR-4, **`1.60 mm` thick** (standard FR-4 `[VERIFIED]`):
  - Rear/mid main deck: `X = -23.00` to `+23.00 mm` (`46.00 mm W`), `Y = -30.50` to `+43.00 mm` (`73.50 mm L`), corner fillets `R = 3.0 mm`.
  - Front USB-C tongue: `X = -14.50` to `+14.50 mm` (`29.00 mm W`), `Y = +43.00` to `+57.50 mm` (`14.50 mm L`), corner fillets `R = 2.0 mm`.
  - **Total Bounding Box:** `46.00 × 88.00 × 1.60 mm`.
  - **Cutout 1 (Scroll Wheel Slot):** `X = -5.00` to `+5.00 mm` (`10.00 mm W`), `Y = +16.50` to `+43.00 mm` (`26.50 mm L`).
  - **Cutout 2 (Optical Sensor Aperture):** `X = -6.00` to `+6.00 mm` (`12.00 mm W`), `Y = -6.00` to `+6.00 mm` (`12.00 mm L`).
  - **4× Mounting Holes:** `Ø2.30 mm` (M2 clearance) at `(±19.50, -26.50)` and `(±19.50, +23.50)`.
- **Side-Button Vertical Sub-PCB (Historical CAD Reference):** The former mechanical reference was FR-4, **`1.60 mm` thick**, **`28.00 mm (Y) × 12.00 mm (Z)`**, centered at `X = -20.40 mm`, `Y = +2.00 mm`, `Z = 22.00 mm`; this envelope is superseded by the routed side PCB cited above. The routed designs use a **4-pin JST SH `SM04B-SRSS-TB`** interconnect at `SIDE:J1` / `J2` per `Electronics/BOM/bom.csv`.

---

### 2.9 Scroll Wheel Assembly (Custom Printable Part)
- **Outer Diameter (OD):** **`24.00 mm`** (radius `12.00 mm`, rubber O-ring groove optional) `[ASSUMED]`.
- **Wheel Width (Rim):** **`7.60 mm`** (`X = -3.80` to `+3.80 mm`) `[ASSUMED]`.
- **Hub / Spokes:** 6-spoke minimalist hub with knurled/ribbed tread (`24` ridges around circumference).
- **Axle (Left):** Hexagonal stem **`1.74 mm`** across flats (print with test-fit tuning `1.68–1.76 mm` for FDM press-fit into TTC/Kailh encoder core) `[VERIFIED]` / `[ASSUMED]`.
- **Axle (Right):** Cylindrical stub `Ø2.40 mm` resting in the **pivotable scroll cradle** right bearing yoke.
- **Scroll Cradle:** U-shaped / L-arm bracket anchored to the lower chassis/PCB rear pivot post behind the wheel, carrying the right axle stub at `(X = +5.60, Y = +30.00, Z = 17.60)` and pressing down onto the `CMI627301D07` middle-click plunger at `(X = +8.50, Y = +30.00, Z = 13.90)` `[DERIVED]`.

---

### 2.10 PTFE Skates & Fasteners
- **PTFE Skates:** **`0.80 mm`** thick virgin white PTFE `[VERIFIED]`; seated inside **`0.30 mm`** deep flat pockets in the lower chassis bottom (`Z = 0.50 mm` → pocket floor `Z = 0.80 mm`), giving **`0.50 mm`** net protrusion (`Z = 0.00 mm` desk contact) `[DERIVED]`.
  - Compatible with **`0.60 mm`** skates if pocket depth is adjusted via `skate_recess = 0.10 mm` (parametric!).
  - Alternative universal `Ø6.5 mm` dot skates `[VERIFIED]` can be applied inside any of the flat skate pockets without rubbing.
- **Chassis Fasteners (4×):** M2 brass heat-set inserts (`OD ~3.6 mm`, length `4.0 mm`; pilot hole `Ø3.20 mm`, blind depth `4.80 mm`; boss OD `7.00 mm` `[VERIFIED]`) paired with M2 × 8 mm countersunk flat-head screws (ISO 10642) inserted from underneath the lower chassis. **All 4 chassis screws are accessible without peeling any PTFE skate!**
- **PCB Fasteners (4×):** M2 × 4 mm pan-head screws (self-tapping into `Ø1.75 mm` FDM pilot holes in `Ø5.50 mm` standoffs, or M2 heat-set inserts if user widens standoff OD).
