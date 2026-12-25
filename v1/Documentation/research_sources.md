# Research Sources — Open-Source Parametric 3D Computer Mouse

**Project:** OpenSource-Mouse (Right-Handed Ergonomic, FDM 3D-Printable, Wired USB-C Baseline with Modular Wireless Envelope)  
**Author:** `@helium-research` (Research & Specification Engineer)  
**Date:** 2026-12-20  
**Status:** Draft for `@helium-reviewer` Stage 1 Review

> [!NOTE]
> Every repository URL, license tag, and datasheet dimension listed below was verified through web search during Phase 1 research. Where a proprietary datasheet PDF drawing (e.g., internal DXF shoulder offsets inside the LM19-LSI lens) could not be directly parsed, the gap is explicitly flagged as an **Engineering Assumption** rather than fabricated.

---

## 1. Open-Source Mouse & Hardware Reference Projects

| Project / Repository | URL | Focus & Relevance | Verified License | How Used in This Project |
|---|---|---|---|---|
| **Ploopy Mouse** (`ploopyco/mouse`) | https://github.com/ploopyco/mouse | Complete open-source 3D-printable computer mouse with PCB, schematics, CAD/STEP/STL, QMK firmware, and PMW3360 optical sensor reference. | **CERN-OHL-S v2** (hardware/CAD/PCB per `README.md` / `LICENSE.md`); QMK firmware in `qmk/qmk_firmware` under **GPLv2+** / **GPLv3**. | Conceptual benchmark for 3D-printable open-source mouse architecture & sensor/MCU ecosystem. **No CAD geometry copied.** |
| **Ploopy Adept Trackball** (`ploopyco/adept-trackball`) | https://github.com/ploopyco/adept-trackball | Modern RP2040-based Ploopy pointing device with QMK firmware and parametric/3D-printable shell patterns. | **CERN-OHL-S-2.0** (hardware/mechanical); **GPLv3** (firmware). | Dual-license structure reference and RP2040 ecosystem validation. |
| **Ploopy Classic / Classic 2 Trackball** (`ploopyco/classic-trackball`, `ploopyco/classic-2-trackball`) | https://github.com/ploopyco/classic-trackball | PMW3360 optical sensor KiCad layout and PCB assembly reference. | **CERN-OHL v2** (hardware); **GPLv3** (firmware). | Sensor integration pattern reference only. |
| **DIY Gaming Mouse** (`wareya/DIY-Gaming-Mouse`) | https://github.com/wareya/DIY-Gaming-Mouse | Complete open-source PMW3360 + RP2040 gaming mouse with KiCad PCB, 3D-printable shell (~55 g fingertip shape), and zero-latency firmware. | **Solderpad Hardware License v2.1 (SHL-2.1)** (hardware/CAD/PCB, Apache-2.0 compatible); **Apache-2.0** (firmware). | Reference confirming PMW3360 + RP2040 viability in a DIY 3D-printed shell. |
| **PMW3360 Breakout Board** (`siderakb/pmw3360-pcb`) | https://github.com/siderakb/pmw3360-pcb | Open-source PMW3360 breakout supporting 3.3 V / 1.8 V logic with QMK and Nordic firmware examples. | **CERN-OHL-P v2** (KiCad files); **GPLv2** (QMK); **Nordic-5-Clause** (Nordic firmware). | Electrical reference for dual-voltage / modular wired-to-wireless sensor interface. |
| **PAW3395 Breakout Board** (`badjeff/paw3395-pcb`) | https://github.com/badjeff/paw3395-pcb | Low-profile breakout board for PixArt PAW3395DM-T6QU / PAW3950DM-T5QU wireless-friendly optical sensors. | **CERN-OHL-P v2** | Future wireless upgrade path reference (lower power consumption vs PMW3360). |
| **OpenMice Wireless** (`geoffgun15/openmice`) | https://github.com/geoffgun15/openmice | Custom wireless PAW3395 mouse and receiver PCBs, web configurator, and firmware. | **MIT License** (upstream vendored KiCad libs retain original licenses). | Reference for wireless envelope planning. |

> [!WARNING]
> **Non-Commercial / Copy-Restricted Projects Excluded from Reuse:** Projects licensed under CC BY-NC-SA (e.g., various hobbyist ergonomic mouse shells) were intentionally excluded from direct design reuse to keep this project cleanly shareable under permissive/standard open-hardware terms. See [license_and_attribution.md](file:///e:/Projects/3d-mouse/OpenSource-Mouse/Documentation/license_and_attribution.md).

---

## 2. Component Datasheets & Mechanical Reference Sources

| Component | Part Number / Family | Reference Source / Distributor Link | Key Extracted Data |
|---|---|---|---|
| **Optical Sensor** | PixArt `PMW3360DM-T2QU` | PixArt official product page & distributor datasheets (LCSC, Codico, Keycapsss mirror, AllDashboard/Alldatasheet pinout) | 16-pin molded lead-frame DIP, integrated 850 nm IR LED, 4-wire SPI, 1.8–2.1 V VDD / 1.8–3.3 V VDDIO, nominal ~`16.20 × 10.90 mm` package envelope. |
| **Optical Lens** | PixArt `LM19-LSI` | PixArt PMW3360 / PMW3389 integration notes (Keycapsss, EPS Global, Codico) | 1:1 magnification optical lens; **2.4 mm** nominal Z-height from lens bottom reference plane to tracking surface; self-aligning guide posts. |
| **Main Click Microswitches** | Omron `D2FC-F-7N` (alt: Kailh GM 8.0) | Omron datasheet via RS Online, TME, Kamami, uElectronics | Body `12.8 × 5.8 × 6.5 mm`, pin pitch `5.08 mm`, plunger center `2.9 mm` from end edge, FP `7.35 mm`, OP `6.9 ± 0.2 mm`, pretravel ~`0.3 mm`, total travel ~`0.6 mm`. |
| **Scroll Wheel Encoder** | Kailh `CEN98` / TTC Gold Dustproof (`11 mm` height) | Kailh Switch catalog, TTC Switches catalog, FacFox encoder guide | Mounting height `11.0 mm` (PCB top to shaft center); hollow hex core aperture `1.74 ± 0.02 mm`; 3 signal pins + 2 mounting anchor legs. |
| **Middle-Click Switch** | Kailh Silent Square `CMI627301D07` | Kailh Switch catalog (`kailhswitch.com`, `kailhdz.com`) | Square footprint `6.2 × 6.2 mm`, free height `7.3 mm`, operating position `7.1 ± 0.2 mm`, force `70 ± 20 gf`. |
| **Side Button Switches** | Omron `D2LS-21` (SMD subminiature) | Omron official datasheet (`omron.com`), Mouser, Element14 | Body `8.6 × 4.8 × 3.0 mm`, FP `3.5 ± 0.2 mm`, operating force ~`0.6 N` (`61 gf`), 2-pin SMD. |
| **USB-C Receptacle** | HRO `TYPE-C-31-M-12` (16-pin SMD/mid-mount) | JLCPCB part page / Electronilab datasheet summary | Outer shell `8.94 mm (W) × 7.35 mm (D) × 3.16 mm (H)`. |
| **Wired MCU (Baseline)** | Raspberry Pi `RP2040` | Raspberry Pi RP2040 datasheet (QFN-56) | `7.0 × 7.0 × 0.9 mm` QFN-56 package. |
| **Wireless MCU (Future)** | Nordic `nRF52840` | Nordic Semiconductor datasheet (aQFN73) | `7.0 × 7.0 mm` aQFN73 package (identical footprint area to RP2040!). |
| **Future LiPo Battery** | `402030` / `502030` / `602035` LiPo pouch | Mouser, DNK Power, LiPolBattery spec tables | `402030`: `4×20×30 mm` (150–200 mAh); `502030`: `5×20×30 mm` (200–250 mAh); `602035`: `6×20×35 mm` (380–500 mAh, ~37 mm w/ PCM). |
| **PTFE Skates** | Universal `0.6–0.8 mm` virgin PTFE | X-Raypad, EspTiger, Addice guides | Standard thickness `0.8 mm` (alt `0.6 mm`); typical mouse recess `0.3–0.6 mm` depending on desired skate protrusion. |
| **Threaded Inserts** | M2 Brass Heat-Set Inserts (CNC Kitchen / Ruthex style) | 3DJake (CNC Kitchen specs), Grobotronics (Ruthex specs) | Insert OD ~`3.6 mm`, length `3.0–4.0 mm`; pilot hole `Ø3.1–3.2 mm` (+0.5–1.0 mm depth margin); min boss wall ~`1.3 mm` (`Ø6.0–7.0 mm` boss OD). |

---

## 3. Ergonomic Right-Handed Mouse Benchmarks (Medium Hand, Palm / Relaxed Claw)

No proprietary shells were copied or reverse-engineered. Publicly published external bounding dimensions of widely recognized medium-hand right-handed ergonomic mice were compared solely to validate target ergonomic proportions:

| Benchmark Class (Published Nominal Envelope) | Length (mm) | Width (mm) | Height (mm) | Hump / Profile Characteristic |
|---|---|---|---|---|
| **Zowie EC2 class** (medium ergo benchmark) | ~123 | ~65 | ~42 | Centrally biased palm hump, gentle rightward slope for natural pronation. |
| **Logitech G403 class** (high-hump ergo) | ~124 | ~68 | ~43 | Prominent rear-centered hump filling base of palm. |
| **Razer DeathAdder V3 HyperSpeed class** | ~122.2 | ~64.8 | ~41.3 | Compact right-handed palm/claw profile with streamlined front flares. |
| **This Project (`OpenSource-Mouse`) Target** | **122.0** | **66.0** | **41.0** | Right-handed palm/relaxed-claw; hump peak at `Y = -8.0 mm`, `X = -4.5 mm` (~8–10° natural rightward crown slope), gentle concave thumb waist on `-X`. |

### Key Ergonomic Design Takeaways
1. **Palm hump position:** Slightly behind mid-length (`Y = -8.0 mm`, ~43% forward from rear edge) fills the metacarpal arch without forcing the wrist upward.
2. **Crown asymmetry:** Offsetting the peak slightly left (`X = -4.5 mm`) produces a comfortable right-hand forearm neutral tilt; left click sits ~`2.5 mm` higher than right click at the finger pad zone.
3. **Side button reach:** Placing Forward/Backward button centers at `Y = +10.5 mm` and `Y = -4.5 mm` (`15.0 mm` center pitch, `Z ≈ 21.5–22.0 mm`) positions the thumb directly under the split without lifting the palm.
4. **Scroll wheel ergonomics:** Axle at `Y = +30.0 mm` with `4.1 mm` crown protrusion puts the top of the ribbed wheel comfortably between the index and middle finger distal joints.
5. **Parameterized envelope:** `mouse_length`, `mouse_width`, `mouse_height` are exposed as editable SolidCraft user parameters so makers with small or large hands can adjust the shell around the fixed hardware core.

---

## 4. Verification Caveats & Outstanding Physical Checks
- **PixArt LM19-LSI exact DXF cavity:** Because full PixArt mechanical DXFs are distributor-gated, the PCB aperture cutout and LM19-LSI shoulder height above `Z = 2.40 mm` are documented as **Verified Z-Height (`2.40 mm`) + Engineering Assumption Envelope**. A physical sample check is mandatory before ordering final production PCBs.
- **Kailh/TTC encoder exact housing lug coordinates:** Standard DIP pin spacing varies slightly between TTC Gold and Kailh CEN98 sub-models; the CAD body uses a conservative envelope (`12.0 Y × 4.0 X × 15.0 Z mm`) to ensure no enclosure collision.
- **Side-button daughterboard:** Dimensions are designed from first principles around verified Omron `D2LS-21` footprints (`8.6 × 4.8 × 3.0 mm`).
