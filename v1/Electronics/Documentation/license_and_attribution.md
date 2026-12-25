# Electrical License Verification & Attribution — OpenSource-Mouse

**Project:** OpenSource-Mouse (Electronics, PCB & Firmware Specifications)  
**Author:** `@helium-research`  
**Date:** 2026-12-20  
**Status:** Draft for `@helium-reviewer` Stage E1 Audit

---

## 1. Clean-Room & Originality Statement
All KiCad schematic architectures, PCB outlines, custom component footprints, BOM selections, power/impedance calculations, and firmware specifications under `OpenSource-Mouse\Electronics\` are **original engineering works** created bottom-up from publicly published datasheets and the frozen Stage 1 mechanical CAD (`OpenSource-Mouse\Documentation\design_parameters.md`). **No proprietary mouse PCBs or non-commercial (`CC BY-NC`) designs were copied.**

---

## 2. Recommended Licensing (Electronics & Future Firmware)

| Deliverable | Recommended License | Notes |
|---|---|---|
| KiCad Schematics, PCBs, Custom Libraries, Gerbers, BOM, Docs | **`CERN-OHL-P v2`** *(or `CERN-OHL-S v2` if copyleft preferred)* | Matches project mechanical CAD licensing recommendation. |
| Standalone `Pico SDK` / `TinyUSB` Firmware (recommended) | **`MIT`** or **`BSD-3-Clause`** | Fully compatible with `pico-sdk` (`BSD-3-Clause`) & `TinyUSB` (`MIT`); no copyleft constraints. |
| Optional `QMK` Firmware Port | **`GPLv2+` / `GPLv3`** | Required by QMK upstream license if distributing QMK binaries. |

---

## 3. Verified Third-Party References & Licenses

| Reference Project / Resource | URL | Verified License / Terms | Scope of Use |
|---|---|---|---|
| **Raspberry Pi `RP2040` Datasheet & *Hardware design with RP2040*** | https://datasheets.raspberrypi.com/rp2040/hardware-design-with-rp2040.pdf | Proprietary Raspberry Pi Trading Ltd terms (**explicitly permits adapting reference schematics for RP2040 boards**; documentation text/PDF not redistributed). | Reference for `12 MHz` crystal, `27 Ω` USB series termination, `1.1 V` LDO decoupling, `W25Q16JV` flash, `BOOTSEL`/`RUN`/`SWD`. |
| **Raspberry Pi `pico-sdk`** | https://github.com/raspberrypi/pico-sdk | **`BSD-3-Clause`** | Recommended firmware SDK target. |
| **TinyUSB Stack** | https://github.com/hathach/tinyusb | **`MIT License`** | Recommended USB 2.0 FS HID device stack. |
| **QMK Firmware** | https://github.com/qmk/qmk_firmware | **`GPLv2` / `GPLv3`** | Optional alternative firmware platform. |
| **PloopyCo — Ploopy Mouse** | https://github.com/ploopyco/mouse | **`CERN-OHL-S v2`** (hardware); **`GPLv2+/GPLv3`** (QMK firmware). | Prior-art reference for open-source mouse electronics; **zero files copied**. |
| **wareya — DIY-Gaming-Mouse** | https://github.com/wareya/DIY-Gaming-Mouse | **`SHL-2.1`** (hardware); **`Apache-2.0`** (firmware). | Prior-art reference for `RP2040` + `PMW3360` mouse PCB; **zero files copied**. |
| **siderakb — pmw3360-pcb** | https://github.com/siderakb/pmw3360-pcb | **`CERN-OHL-P v2`** (KiCad); **`GPLv2`** (QMK); **`Nordic-5-Clause`** (Nordic). | Reference for dual-voltage `PMW3360` design; **zero files copied**. |
| **badjeff — paw3395-pcb** | https://github.com/badjeff/paw3395-pcb | **`CERN-OHL-P v2`** | Future wireless sensor path reference (`PAW3395`). |
| **geoffgun15 — openmice** | https://github.com/geoffgun15/openmice | **`MIT License`** | Future wireless mouse reference. |
| **`pid.codes` Open-Source USB VID/PID** | https://pid.codes/ | Open-source VID `0x1209` allocation rules (project must be OSI/OHL open source). | Recommended VID/PID sourcing path for production open-source firmware. |
| **KiCad 10.0.9 Stock Libraries** | https://www.kicad.org/libraries/license/ | **`CC-BY-SA 4.0`** with **KiCad library exception** (designs using stock symbols/footprints are **not** forced share-alike). | Stock `RP2040`, passives, generic connectors, and verified pinout check. |
| **Manufacturer Datasheets** (PixArt, ST, TI, Diodes Inc., Winbond, Abracon, Omron, Kailh, TTC, HRO, JST, Bourns) | See [component_datasheets.md](file:///e:/Projects/3d-mouse/OpenSource-Mouse/Electronics/BOM/component_datasheets.md) | Proprietary datasheets (facts/parameters cited; PDFs **not** redistributed). | Electrical/mechanical specs only. |
