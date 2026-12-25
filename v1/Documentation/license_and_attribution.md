# License Verification & Attribution — OpenSource-Mouse

**Project:** OpenSource-Mouse (Open-Source Parametric 3D Computer Mouse)  
**Author:** `@helium-research`  
**Date:** 2026-12-20  
**Status:** Draft for `@helium-reviewer` Stage 1 Review

---

## 1. Project Originality & Clean-Room Statement
All mechanical CAD geometry, parameter tables, loft profiles, internal support structures, button flexures, scroll wheel assembly, and documentation in `OpenSource-Mouse` are **original works** authored from scratch using publicly documented electronic component datasheets and general ergonomic benchmarks. **No proprietary mouse CAD files, scanned shells, or non-commercial (CC BY-NC) designs were copied or derived from.**

---

## 2. Recommended Licensing for This Project
Because hardware CAD files and future firmware/scripts serve different ecosystems, this project recommends a standard open-hardware split license matching established community practices:

| Deliverable Type | Recommended License | Rationale |
|---|---|---|
| **Mechanical CAD, STLs, 3MF, STEPs, Documentation** | **CERN-OHL-P v2** (Permissive) *(or `CERN-OHL-S v2` if share-alike is preferred by project maintainer)* | Purpose-built for open-source hardware; cleanly supports modification, manufacturing, and attribution without software-license ambiguity. |
| **CAD Automation / MCP Python Scripts & Future Firmware** | **MIT License** (scripts) / **GPLv3** (if later integrating QMK firmware) | Standard permissive license for build tooling; QMK-derived firmware must comply with GPLv2+/GPLv3. |

---

## 3. Verified Third-Party Reference & Attribution Table

| Project / Organization | Repository / Source URL | Verified License | Attribution & Usage Scope |
|---|---|---|---|
| **PloopyCo — Ploopy Mouse** | https://github.com/ploopyco/mouse | **CERN-OHL-S v2** (repo hardware/CAD per README); QMK firmware under **GPLv2+/GPLv3** (`qmk/qmk_firmware`). | Cited for open-source mouse architecture & PMW3360/QMK community context. **Zero files copied.** |
| **PloopyCo — Ploopy Adept Trackball** | https://github.com/ploopyco/adept-trackball | **CERN-OHL-S-2.0** (hardware); **GPLv3** (firmware). | Cited for RP2040 + QMK + dual-license open-hardware pattern. **Zero files copied.** |
| **PloopyCo — Classic / Classic 2 Trackball** | https://github.com/ploopyco/classic-trackball <br> https://github.com/ploopyco/classic-2-trackball | **CERN-OHL v2** (hardware); **GPLv3** (firmware). | Cited for PMW3360 optical integration context. **Zero files copied.** |
| **wareya — DIY-Gaming-Mouse** | https://github.com/wareya/DIY-Gaming-Mouse | **Solderpad Hardware License v2.1 (SHL-2.1)** (hardware); **Apache-2.0** (firmware). | Cited as prior art demonstrating PMW3360 + RP2040 in a 3D-printed shell. **Zero files copied.** |
| **siderakb — pmw3360-pcb** | https://github.com/siderakb/pmw3360-pcb | **CERN-OHL-P v2** (KiCad); **GPLv2** (QMK); **Nordic-5-Clause** (Nordic code). | Cited for dual-voltage (`3.3 V / 1.8 V`) PMW3360 reference. **Zero files copied.** |
| **badjeff — paw3395-pcb** | https://github.com/badjeff/paw3395-pcb | **CERN-OHL-P v2** | Cited for future wireless low-power sensor upgrade path. **Zero files copied.** |
| **geoffgun15 — openmice** | https://github.com/geoffgun15/openmice | **MIT License** (vendored KiCad libs keep upstream licenses). | Cited for wireless PAW3395 enclosure/PCB context. **Zero files copied.** |
| **PixArt Imaging** | Official PMW3360DM-T2QU & LM19-LSI documentation | Proprietary manufacturer datasheet (facts/dimensions cited under fair engineering reference; PDFs **not** redistributed). | Used solely for component mechanical envelope, pinout, and 2.40 mm Z-height spec. |
| **Omron Electronic Components** | Official `D2FC-F-7N` & `D2LS-21` datasheets | Proprietary manufacturer datasheet (facts/dimensions cited; PDFs **not** redistributed). | Used solely for switch body, pin pitch, plunger offset, and actuation travel specs. |
| **Kaihua Electronics (Kailh)** | Official `CEN98` encoder & `CMI627301D07` specs | Proprietary manufacturer datasheet (facts/dimensions cited; PDFs **not** redistributed). | Used solely for encoder height, hex shaft aperture, and middle-click switch dims. |
| **TTC Switches** | Official Gold Dustproof encoder catalog | Proprietary manufacturer specification (facts/dimensions cited). | Cited as drop-in alternate to Kailh CEN98 11 mm encoder. |
| **Korean Hroparts Elec (HRO)** | `TYPE-C-31-M-12` datasheet | Proprietary manufacturer specification (facts/dimensions cited). | Used solely for USB-C receptacle outer dimensions. |
| **Raspberry Pi Ltd / Nordic Semiconductor** | `RP2040` QFN-56 & `nRF52840` aQFN73 datasheets | Proprietary manufacturer documentation (facts/dimensions cited). | Used solely for `7.0 × 7.0 mm` MCU footprint verification. |

---

## 4. Trademark Notice
Product and brand names mentioned in [research_sources.md](file:///e:/Projects/3d-mouse/OpenSource-Mouse/Documentation/research_sources.md) and [component_specifications.md](file:///e:/Projects/3d-mouse/OpenSource-Mouse/Documentation/component_specifications.md) (e.g., PixArt, Omron, Kailh, TTC, Raspberry Pi, Nordic Semiconductor, Zowie, Logitech, Razer, CNC Kitchen, Ruthex) are trademarks of their respective owners and are used strictly for technical identification and ergonomic dimension benchmarking.
