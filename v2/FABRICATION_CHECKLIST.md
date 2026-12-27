# V2 Fabrication & Bring-Up Checklist — Split-Arc Nocturne

**Digital status:** **100% Digital Fabrication Ready** *(SolidCraft `454` features / `0` err / `0` warn / `0` strict overlaps / `0` unchecked, KiCad 10.0.9 `0` ERC err/warn on all 3 boards, `0` DRC errors with `ignored: []`, real 3D ECAD–MCAD `1,643` bodies `0` overlaps / `0` solid RF hits / `0` `J_BAT`/`U2–U6` envelope hits, bed-ready STL/3MF exports, and host-verified portable C11 firmware `4/4` CTest / `2,515` checks).*

> [!CAUTION]
> **Physical/safety gates in Section 5 MUST be signed off before attaching a LiPo cell or starting mass production.** `BQ24074` is a charger — **not** a cell protector.

---

## 1. JLCPCB Main PCB Order (`v2/Electronics/`)
- **Gerber + Drill ZIP:** `v2/Electronics/Manufacturing/Gerber/mouse_v2_pcb_jlcpcb_gerbers.zip` (`390,707 B`, SHA-256 `15c154475baabba0288b722cccd6c76386c66ed7674b1931220e213154107a6a`)
- **BOM / CPL:** `v2/Electronics/BOM/bom.csv` (`40` lines, `3,322 B`) / `v2/Electronics/Manufacturing/Assembly/mouse_v2_pcb_cpl.csv` (`105` rows; `J_SWD` & `H1–H4` excluded)
- **Layers / Stackup:** **4-layer**, `JLC04161H-7628`, `1.6 mm` nominal, `1 oz` outer / `0.5 oz` inner
- **Board Outline:** T-wing **`45.0 × 76.0 mm`** (`Y = -18.0..+58.0`, nose tongue `±17.5` at `Y = +38.0..+58.0`), `12.0 × 12.0 mm` optical aperture at `(0, 0)`, **no scroll-wheel PCB slot**, `4 × Ø2.30 mm` NPTH M2 holes (`±18.5, -14.0` and `±18.5, +34.0`)
- **4-Layer RF Antenna Keepout (`F.Cu`, `In1.Cu`, `In2.Cu`, `B.Cu`):** **`X_sc = +17.50..+22.50, Y_sc = +8.50..+24.00`** — confirm **0 copper, 0 ground pour, 0 vias, 0 silkscreen** in Gerber viewer before ordering
- **Controlled Impedance (`USB_Diff`):** Confirm **`90 Ω ±10%`** (`0.210 mm` width / `0.127 mm` edge gap on `F.Cu` over `In1.Cu` GND, `0` vias, `≤ 0.25 mm` skew) in the **JLCPCB Impedance Calculator** prior to checkout
- **Critical Footprint Check:** Verify `U6` (`LP5018RSMR`) uses **`VQFN-32-1EP_4x4mm_P0.4mm_EP2.8x2.8mm_ThermalVias`** (NOT VQFN-24)
- **Digital Metrics (ERC / DRC):** **`0/0` ERC, `0` DRC err (`ignored: []`)**, `100` disclosed warnings, `1` disclosed `J_SIDE_L.MP` south GND shield island (`8.17 mm²`), `34` NC-only parity; exact 4L solid RF probe `overlaps=0` (`X_sc=18.90..22.50, Y_sc=8.50..24.00`).

## 2. JLCPCB Mirrored Side-Button Sub-PCBs (`side_left` & `side_right`)
- **Gerber + Drill ZIPs / CPL:** `v2/Electronics/Manufacturing/Gerber/mouse_v2_side_left_jlcpcb_gerbers.zip` (`16,411 B`) & `mouse_v2_side_right_jlcpcb_gerbers.zip` (`16,625 B`) + mirrored CPLs
- **Layers / Thickness:** **2-layer**, `1.6 mm` FR-4, `38.0 × 12.0 mm` each
- **Populated Parts (each board):** `2×` Omron `D2LS-21` (`Y = -4 / +14, Z = 20`) + `1×` inward `SM04B-SRSS-TB` 4-pin `1.0 mm` JST-SH
- **Harness Pinout (verify silkscreen on both ends):** `1=GND, 2=REAR, 3=FRONT, 4=GND` (4-wire straight JST-SH cables to `J_SIDE_L` / `J_SIDE_R` at `±19.50, -2.00`)
- **Digital Metrics (ERC / DRC):** **`0/0` ERC, `0/0/0/0` DRC+parity (`ignored: []`)** on both mirrored boards.

## 3. FDM 3D Printing (`v2/Manufacturing/`)
- **All-in-One Plate:** `v2/Manufacturing/mouse_v2_parts.3mf` (`2,379,407 B`, `14` objects, all bed-ready, SHA-256 `1f9e354c34d1b5ee457542b0de5be2d2d014b5d3d7b48e16d4bb0e7829959895`)
- **Individual STLs (bed-ready `Z_min ≥ 0.000 mm`):** `mouse_v2_lower_chassis.stl` (`819,584 B`), `mouse_v2_upper_shell.stl` (`2,072,984 B`), `mouse_v2_buttons.stl` (`2,803,684 B`), `mouse_v2_scroll_wheel.stl` (`2,389,684 B`)
- **Material & Settings:** `0.4 mm` nozzle, `0.16 mm` layers (`0.12 mm` upper shell finish), `1.90 mm` shell wall / `2.00 mm` base floor / `≥ 1.60 mm` structural floor around diffuser channels, `0.40 mm` static side-cap gap (`≥ 0.20 mm` swept), `0.40 × 45°` elephant's-foot chamfer *(see [Documentation/manufacturing_guide.md](Documentation/manufacturing_guide.md))*
- **Translucent Smoke Diffusers:** 2× flank arcs (`Y = -35..+30, Z = 8.0`, powered) + 1× rear U-halo (`Y = -62..-39, Z = 8.0`, **unpowered/reserved**) separated by **`4.00 mm` solid dark breaks**
- **Mechanical Hardware Kit:**
  - `4×` M2×4 brass heat-set inserts (`OD 3.2 mm`) + `4×` M2×8 ISO 10642 countersunk screws (external access without peeling skates)
  - `4×` M2×4 PCB screws (self-tapping into `Ø1.75 × 2.80 mm` pilots on `Z = 4.965 mm` standoffs)
  - `6×` `0.80 mm` virgin PTFE skates (`0.30 mm` recesses; `0.50 mm` protrusion)
  - `PMW3360DM-T2QU` + `LM19-LSI` lens, `2×` Omron `D2FC-F-7N`, `4×` Omron `D2LS-21`, elevated `11 mm` `CEN98` encoder + `CMI627301D07` middle-click (via `J_WHEEL` 5-pin JST-SH), `SP3T` `SW_MODE` slide switch
  - Qualified **protected** `1S 3.7 V` LiPo pouch (`≥ 340 mAh`, e.g. `602035` `500 mAh` max `27×36×7 mm` bay) with **internal PCM** + **real 2-wire `103AT` NTC thermistor**

## 4. Digital CAD / ECAD–MCAD / Firmware Audit Snapshot
- **SolidCraft V2 Master (`mouse_v2_master.sc`):** **`18,793,036 B`, `454` features, `84` params, `40` bodies, `0` err, `0` warn, `0` strict overlaps / `0` unchecked**, bilateral delta `0.000001 mm` (SHA-256 `e37fca7aeb0f3d40b501381cb6df5d7602fded48504526b2d6360d0325ce52a8`)
- **ECAD–MCAD Integration (`mouse_v2_integrated_ecad_mcad.sc`):** **`35,356,701 B`, `1,643` bodies (`23` mech × `1,620` ECAD), `0` overlaps, `0` unchecked, `0` solid RF hits, `0` `J_BAT`/`U2–U6` envelope hits** (SHA-256 `6b4720dd76f26559b60ce1d5e868aa6fe47ee3ef340de3ca15d37c657ebea55c`)
- **Portable Firmware Core (`v2/Electronics/Firmware/`):** **Audited PASS** — `17` files, MIT, zero proprietary SROM; `Debug + -fanalyzer` (`-std=c11 -Wall -Wextra -Wpedantic -Werror -Wconversion -Wshadow`) = **`0` warnings / `0` errors**, **`4/4` CTest PASS (`2,515` checks: `1,675` policy [incl. 3 preferences × 32 link states] + `275` core + `283` LP5018 + `282` power_mgr)**; **host C11 only — no NCS `west` target build or flash yet**

## 5. Mandatory Physical Bench, Safety, RF & Supplier Gates
- [ ] **Protected LiPo + real NTC verification:** Confirm battery pouch includes integrated protection IC (overcharge / overdischarge / short) and **real `103AT` NTC** wired to `J_NTC` (`TS`/`GND`) — **never** fit a fixed `10 kΩ` dummy resistor. Verify `J_BAT` (`S2B-PH-SM4-TB`) polarity **before** plugging in any cell.
- [ ] **`BQ24074` pre-charge & USB Suspend check:** Verify hardware `~CE` defaults HIGH (charging disabled) at reset; confirm `RISET = 5.90 kΩ` (`133.75–166.92 mA` corner), `RILIM = 4.99 kΩ`, and test batteryless `USB Suspend` (`EN2=1, EN1=1`) behavior on the bench. Measure recovery thermal rise (`≤ 40 °C` case/pack target).
- [ ] **Rail bring-up (current-limited supply, battery disconnected):** Verify `VBUS ≈ 5.0 V`, `VSYS ≈ 4.4 V`, `VDD3V3 ≈ 3.30 V`, `VDD1V9_SENS ≈ 1.90 V` (`SENSOR_RAIL_EN` high/low), and confirm `VSYS` never reaches `nRF52840` `VDD` or GPIOs.
- [ ] **USB `VBUS` & `LP5018` RGB check:** Confirm `VBUS` bulk capacitance `4.8 µF ≤ 10 µF`; confirm `LP5018` RGB defaults OFF at boot, `RIREF = 14.7 kΩ` yields `5.0 mA/ch`, LED `V_f ≤ 2.8 V @ 5 mA` headroom holds, and rear U-halo remains unpowered.
- [ ] **RF range & detuning check:** Measure `2.4 GHz` ESB & BLE RSSI/packet loss in assembled shell, specifically checking detuning impact of `side_pcb_right` (`4.35 mm` vertical clearance above `MDBT50Q-1MV2`).
- [ ] **Optical dry-fit & tracking:** Physically dry-fit `PMW3360DM-T2QU` + `LM19-LSI` against official PixArt DXF, verify `2.40 mm` lens-to-desk height, and validate `R_LED = 15 Ω` current/tracking stability.
- [ ] **Mechanical FDM & actuation check:** Verify `0.40 mm` static / `≥ 0.20 mm` swept side-cap clearance, `25°` aspirational overhang print quality on Split-Arc features, elevated `Ø20` wheel carrier stiffness, DPI plunger travel, `SW_MODE` slot access, and M2 heat-set insert pullout.
- [ ] **Trim through-hole leads** on `B.Cu` to **`≤ 1.5 mm`** after soldering to preserve lower-chassis cavity clearance.
- [ ] **Target firmware, licensing & compliance:** Install `nRF Connect SDK` v3.2.0, compile/flash/test `mouse_v2_nrf52840`, verify `USB VID/PID` allocation, respect `Nordic-5-Clause` & PixArt SROM non-redistribution rules, and confirm wireless regulatory scope before any public/commercial distribution.
