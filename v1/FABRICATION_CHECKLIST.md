# V1 Fabrication & Bring-Up Checklist

**Digital status:** 100% digital gates verified (SolidCraft `0` warnings / `0` errors / `0` strict overlaps, KiCad 10.0.9 `0` ERC errors/warnings on both boards, `0` DRC errors / `0` unconnected items with all rules enabled, `0` unintended ECAD–MCAD overlaps across 15 mechanical × 817 ECAD bodies, bed-ready STL/3MF exports). **V1 hardware is frozen.** Track A firmware (`v1/Electronics/Firmware/`, MIT, zero proprietary SROM) passes host C11 CTest (`10,781` checks), `-fanalyzer` (`3/3`), `15/15` KiCad GPIO pin checks, `4/4` expected CMake gate rejections, and `3/3` ARM RP2040 `.uf2` builds (`rp2040` `41,472 B` / `81` blk, `rp2040_probe` `45,056 B` / `88` blk, `rp2040_mock_srom` `48,128 B` / `94` blk — synthetic compile-test only, **never flash**).

> Physical/supplier items below are the **only** checks remaining before mass production.

## 1. JLCPCB Main PCB Order (`v1/Electronics/`)
- **Gerber + Drill ZIP:** `v1/Electronics/Manufacturing/Gerber/mouse_pcb_jlcpcb_gerbers.zip`
- **BOM:** `v1/Electronics/BOM/bom.csv` (verify stock/LCSC codes at checkout)
- **CPL (Pick & Place):** `v1/Electronics/Manufacturing/Assembly/mouse_pcb_cpl.csv` (73 rows; `J3`, `J4`, `H1–H4` excluded)
- **Layers / Stackup:** **4-layer**, `JLC04161H-7628`, `1.6 mm` nominal (`1.6108 mm` incl. mask), `1 oz` outer / `0.5 oz` inner
- **Controlled Impedance:** Confirm **90 Ω ±10% USB differential pair** (`0.210 mm` width / `0.127 mm` edge gap over `In1.Cu` GND) in the **JLCPCB Impedance Calculator** prior to checkout.
- **Min Drill / Track:** `0.20 mm` drill / `0.100 mm` min track (`0.1366 mm` min clearance) — within JLCPCB 4L standard capability.
- **Board Outline / Cutouts:** T-notched `46.0 × 88.0 mm`, `10 × 26.5 mm` scroll slot, `12 × 12 mm` optical aperture, `4 × Ø2.3 mm` NPTH M2 mounting holes.

## 2. JLCPCB Side-Button Sub-PCB Order
- **Gerber + Drill ZIP:** `v1/Electronics/Manufacturing/Gerber/mouse_side_pcb_jlcpcb_gerbers.zip`
- **CPL:** `v1/Electronics/Manufacturing/Assembly/mouse_side_pcb_cpl.csv` (3 rows: `SW1`, `SW2`, `J1`)
- **Layers / Thickness:** **2-layer**, `1.6 mm` FR-4 (with `6.0 × 3.2 mm` front-top chamfer clearing `upper_shell`).
- **Harness:** Straight 4-pin `1.0 mm` pitch JST-SH cable (`J2` ↔ `SIDE:J1`, pins `1=GND, 2=BTN_BACK, 3=BTN_FORWARD, 4=GND`).

## 3. FDM 3D Printing (`v1/Manufacturing/`)
- **All-in-One Plate (recommended):** `v1/Manufacturing/mouse_parts.3mf` (8 named objects, all bed-ready `Z_min ∈ [0.000, 0.005] mm`)
- **Individual STLs (bed-ready `Z_min >= 0.000 mm`):** `mouse_lower_chassis.stl`, `mouse_upper_shell.stl`, `mouse_buttons.stl`, `mouse_scroll_wheel.stl`
- **Material & Settings:** PLA / PETG / ABS-ASA (`~53.4 g` PLA / `~44.8 g` ABS solid), `0.16 mm` layers, `0.4 mm` nozzle, 3–4 perimeters, 20–25% gyroid infill, tree supports on shell interior overhangs as detailed in [Documentation/manufacturing_guide.md](Documentation/manufacturing_guide.md).
- **Hardware Kit:** 4× M2×3.5 heat-set inserts (OD `3.2 mm`), 4× M2×6 ISO 10642 countersunk screws, 6× `0.8 mm` PTFE skates, `PMW3360DM-T2QU` + `LM19-LSI` lens, 2× Omron `D2FC-F-7N`, Kailh/TTC `11 mm` encoder, Kailh `CMI627301D07`, 2× Omron `D2LS-21`.

## 4. Pre-Production Sample & Physical Bench Checks
- [ ] Physically dry-fit a real `PMW3360DM-T2QU` + `LM19-LSI` lens against the staggered DIP land pattern and official PixArt DXF before large batch orders.
- [ ] Confirm LED drive current & surface tracking stability with `R9 = 15 Ω` on `VDD1V9` (adjust per PixArt app note if needed).
- [ ] Trim through-hole switch/encoder leads on `B.Cu` to **`≤ 1.5 mm`** after soldering so underside cavity clears chassis ribs/standoffs.
- [ ] Verify rails with current-limited supply before connecting USB host: `VBUS ≈ 5.0 V`, `VDD3V3 ≈ 3.30 V`, `VDD1V9 ≈ 1.90 V`, `DVDD ≈ 1.10 V`.
- [ ] Verify M2 heat-set insert retention, button preload/travel, scroll encoder detent/rotation, and lens-to-desk height (`2.40 mm` nominal).
- [ ] Flash & physically bench-test the verified `RP2040` firmware (`v1/Electronics/Firmware/`; see `BENCH_ACCEPTANCE.md` and `RIGHTS.md`), supply an authorized PixArt SROM externally (never commit SROM to git), and confirm production `pid.codes` / USB VID/PID allocation (dev builds use `0xCAFE:0x4000` only) before public release.

### Track A Firmware Build Artifacts (Independently Verified, Not Flashed)
| Build | `.bin` (B) | `.uf2` (B / blocks) | UF2 SHA-256 |
|---|---:|---:|---|
| `rp2040` (default, no SROM) | `20,552` | `41,472` / `81` | `798e8a44c3b23185d09f9638c7f0df70dd1f27b3f108e8be5090da6e01ccfad3` |
| `rp2040_probe` (read-only ID/diag) | `22,336` | `45,056` / `88` | `9fe7822450b611e3bc0bd9940ce3ec072f9fa8464093ea0833214d2e6a5a7430` |
| `rp2040_mock_srom` (**compile-test only — NEVER flash**) | `24,048` | `48,128` / `94` | `fb0155ec3c107f3b0db1f648565ad458101ec67c400fe2d3e0b13bf668db8dac` |
