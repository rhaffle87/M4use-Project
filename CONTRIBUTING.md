# Contributing to M4use-Project

Thank you for helping improve **M4use-Project**!

## Repository Boundaries

- **`v1/` (Frozen Reference Baseline):** Complete wired USB-C ergonomic mouse (`RP2040` + `PMW3360/LM19-LSI`). Only submit bug fixes backed by physical prototype measurements, manufacturer DXF verification, or reproducible CAD/ERC/DRC checks.
- **`v2/` (Active Development):** Bilateral ambidextrous *Split-Arc Nocturne* tri-mode wireless mouse (`nRF52840 MDBT50Q-1MV2` + `BQ24074` + `TPS63031` + `LP5018` RGB + LiPo).

## Tooling Versions

- **Mechanical CAD:** SolidCraft `v0.68.0` (`SOLIDCRAFT_GPU=cpu` recommended on headless Windows hosts)
- **Electronics EDA:** KiCad `10.0.9` (`kicad-cli`, `pcbnew`)
- **Python:** `3.11+` / `3.13`

## Engineering Gates Required for Pull Requests

### Mechanical (`*/CAD/`, `*/Manufacturing/`)
- Parametric timeline builds with **0 feature errors** and **0 timeline warnings**.
- Strict zero-tolerance mechanical interference check reports **0 unintended overlaps**.
- Printable STLs and 3MFs must be **bed-ready (`Z_min >= 0.000 mm`)** and watertight.
- Verify parametric rebuildability when changing key driving parameters (`mouse_length`, `shell_thickness`).

### Electronics (`*/Electronics/`)
- `kicad-cli sch erc --severity-all` reports **0 errors and 0 warnings**.
- `kicad-cli pcb drc --severity-all --all-track-errors --schematic-parity` reports **0 errors, 0 unconnected items**, with **no ignored DRC categories**.
- Any intentional NC pin parity findings must be explicitly documented.
- Local bypass capacitors stay tight to supply pins (`<= 3 mm` target), and USB 2.0 differential pairs stay on `F.Cu` over unbroken GND with `<= 0.25 mm` skew.
- Regenerate Gerber ZIPs, Excellon drills, clean CPLs (excluding DNP & mounting holes), BOM, and 3D STEP models together.

### ECAD–MCAD Integration
- Import the real KiCad 3D STEP PCB(s) into SolidCraft (`Z_SolidCraft = Z_STEP + PCB_bottom_Z`) and confirm **0 unintended overlaps** across all mechanical × ECAD bodies (including copper, pads, and vias).

### Documentation Honesty
Always clearly separate what is:
- **Datasheet-verified**
- **Digital / CAD / ERC / DRC validated**
- **Physically printed / bench-tested** (never claim physical functionality without real hardware test logs!)

## Issues & Discussions

Open a GitHub Issue with the label `v1`, `v2`, `cad`, `pcb`, or `firmware`, attaching screenshots, exact coordinates/measurements, or KiCad/SolidCraft JSON reports where applicable.
