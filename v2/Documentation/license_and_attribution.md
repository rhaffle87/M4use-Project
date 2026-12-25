# V2 License Verification & Attribution — Split-Arc Nocturne

**Project:** OpenSource-Mouse V2  
**Author:** `@helium-research`  
**Date:** 2026-12-25  
**Status:** Frozen Candidate for `@helium-reviewer` Stage V2-1 Audit

---

## 1. Originality Statement
All V2 Split-Arc Nocturne CAD geometry, mirror-symmetric contours, PCB layouts, schematics, and documentation are **original engineering works**. No competitor shells (Corsair M75, ASUS ROG Pugio II, Logitech G903, Razer Cobra/Viper) or proprietary PCBs were copied or traced; they were cited strictly as functional/dimensional benchmarks.

## 2. Recommended V2 Project Licenses
- **Mechanical CAD, STLs, 3MF, STEPs, KiCad Schematics/PCBs, Gerbers, Docs:** **`CERN-OHL-P v2`** (or `CERN-OHL-S v2` if copyleft preferred).
- **Project Firmware / Build Scripts:** **`MIT` / `BSD-3-Clause`** (for custom `Zephyr`/tooling files; note `nRF Connect SDK` components carry **`Nordic-5-Clause`** restricting use to Nordic ICs!).

## 3. Verified Third-Party References & Licenses
| Source / Project | URL | Verified License / Terms | Scope |
|---|---|---|---|
| **Nordic `nRF Connect SDK` v3.2.0** (`sdk-nrf`) | https://github.com/nrfconnect/sdk-nrf/tree/v3.2.0 | **`Nordic-5-Clause`** (Nordic ICs only) + per-file SPDX; `sdk-zephyr` **`Apache-2.0`** | Wireless SDK target baseline (no code bundled here) |
| **Raytac `MDBT50Q-1MV2`** | https://www.raytac.com/product/ins.php?index_id=24 | Proprietary datasheet (facts cited) | Dimensions, pinout, antenna keepout rule |
| **TI `BQ24074`, `TPS63031`, `TLV75519P`, `LP5018`** | https://www.ti.com | Proprietary datasheets (facts cited) | Power, charger, buck-boost, LDO, RGB driver specs |
| **PixArt `PMW3360DM-T2QU` / `PAW3395DM-T6QU`** | https://www.pixart.com | Proprietary datasheets (**SROM blobs NOT redistributed!**) | Baseline `PMW3360` & future `PAW3395` reference |
| **KiCad 10.0.9 Stock Libraries** | https://www.kicad.org/libraries/license/ | **`CC-BY-SA 4.0` w/ KiCad Library Exception** | Stock `MDBT50Q`, `BQ24074`, `TPS63031`, `TLV75519P`, `JST` |
| **OpenSource-Mouse V1** | `OpenSource-Mouse/v1/` | Project internal (`CERN-OHL-P v2`) | Proven FDM rules, `PMW3360`/switch/USB-C custom libs |
| **Corsair M75 / ASUS Pugio II / Logitech G903 / Razer Cobra Pro** | See [industrial_design.md](../Research/industrial_design.md) | Published manufacturer specs (facts only) | High-level ambidextrous/lighting benchmarks; zero copying |
