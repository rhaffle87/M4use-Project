# V2 Design Validation Ledger — Split-Arc Nocturne

**Status:** **100% Digital Gates Verified** *(Mechanical CAD, KiCad 10 4L/2L PCBs, Real 3D ECAD–MCAD Integration, RF Keepout & Envelope Probes, Portable C11 Firmware Host Suite)*.  
**Honest Scope Boundary:** Digital checks do **not** replace physical FDM printing, PixArt DXF dry-fit, `BQ24074`/LiPo/`103AT` NTC thermal bench testing, TDR `90 Ω` verification, `2.4 GHz`/BLE RF detuning checks, or compiled/flashed `nRF Connect SDK` firmware testing.

---

## 1. Consolidated Digital Verification Matrix

| Gate | Tool / Source | Verified Result |
|---|---|---|
| **V2 SolidCraft Master (`mouse_v2_master.sc`)** | `SolidCraft v0.68.0` (`SOLIDCRAFT_GPU=cpu`) | **`454` features, `84` params, `40` bodies, `0` orphans, `0` errors, `0` warnings**, bilateral delta **`0.000001 mm`** |
| **Strict Mechanical Clearance** | `inspect.clearance` (`21` bodies, `tol=0`) | **`0` overlaps, `0` unchecked** (`18` intentional near `< 0.45 mm` gaps) |
| **All-Body Interference** | `inspect.interference` (`40` bodies) | **`count = 0, unchecked = 0`** |
| **Parametric Rebuild** | `mouse_length=132 mm`, `shell_thickness=2.1 mm` | **PASS** (rebuilt & restored cleanly) |
| **Manufacturing Exports** | 5 `.step`, 4 `.stl`, `mouse_v2_parts.3mf` | **14 objects**, all bed-ready (`Z_min ∈ [0.000, 0.005] mm`) |
| **KiCad 10 ERC (All 3 Boards)** | `kicad-cli 10.0.9` (`ignored: []`) | Main 4L + Side L/R: **`0` errors, `0` warnings** |
| **KiCad 10 DRC (Main 4L)** | `JLC04161H-7628`, `ignored: []` | **`0` errors**, `100` disclosed warnings, `1` disclosed `J_SIDE_L.MP` south GND shield island (`8.17 mm²`), `34` NC-only parity |
| **KiCad 10 DRC (Side L/R 2L)** | `38.0 × 12.0 mm` mirrored, `ignored: []` | **`0` errors, `0` warnings, `0` unconnected, `0` parity** |
| **USB 2.0 Diff Pair** | `USB_DP`/`USB_DM` (`F.Cu` only) | `48.136 mm` / `48.136 mm`, `0` vias, **`0.0000 mm` skew** (`0.210 W / 0.127 mm` gap) |
| **Exact 4L RF Keepout Solid Probe** | `X=18.9..22.5, Y=8.5..24.0, Z=4.9..12.0` | **`overlaps = 0, unchecked = 0`** (zero copper/tracks/vias/silk) |
| **Unmodeled Envelope Probes** | `J_BAT`, `U2`, `U3`, `U4`, `U6` vs `23` mechanical | **`overlaps = 0, unchecked = 0`** (`battery_keepout` at `Z=11.80..18.80 mm` clears `J_BAT` `11.10 mm` by `+0.70 mm`) |
| **Real 3D ECAD–MCAD Integration** | `mouse_v2_integrated_ecad_mcad.sc` (`1,643` bodies) | **`23` mech × `1,620` ECAD: `0` overlaps, `0` unchecked** (`inspect.interference` & `inspect.clearance` both PASS; `scroll_cradle` `Z_min=8.35 mm` clears `D1` `8.1558 mm`) |
| **Portable C11 Firmware Core** | `MinGW GCC 15.2.0` (`-std=c11 -Werror -fanalyzer`) | **`4/4` CTest PASS (`2,515` checks: `1,675+275+283+282`)**, `0` warnings/errors, zero proprietary SROM |
| **V2 Docs & 64B HID Descriptor** | Programmatic verification | `assembly_instructions`, `manufacturing_guide`, `firmware_architecture`, `usb_hid_specification` (**64-byte** 7-button HID descriptor) PASS |

---

## 2. Final CAD, Manufacturing & Integration Artifacts (SHA-256)

| Artifact | Size (B) | SHA-256 |
|---|---:|---|
| `v2/CAD/mouse_v2_master.sc` | `18,793,036` | `e37fca7aeb0f3d40b501381cb6df5d7602fded48504526b2d6360d0325ce52a8` |
| `v2/CAD/mouse_v2_integrated_ecad_mcad.sc` | `35,356,701` | `6b4720dd76f26559b60ce1d5e868aa6fe47ee3ef340de3ca15d37c657ebea55c` |
| `v2/CAD/mouse_v2_assembly.step` | `6,107,777` | `8ceffe282d106238994ddf84ade90e5622c54406ad37b12daf4d055645025df4` |
| `v2/CAD/mouse_v2_upper_shell.step` | `3,311,806` | `f1b9690beaa7f5e53d169c478fff9c7e2318508a7875a3ee28e0a2f3d7ad9132` |
| `v2/CAD/mouse_v2_lower_chassis.step` | `742,033` | `12c6bf8a640c9a94915ff9de1e4491f6ff8ef12cee476c2ed232f17da445f7de` |
| `v2/CAD/mouse_v2_buttons.step` | `1,284,060` | `daeb226e919fe26dff393fa89534a4ea036eb25918b262886921f6c5896eaaa1` |
| `v2/CAD/mouse_v2_scroll_wheel.step` | `285,249` | `4c01b366b6de534db06e843e6cf99a3687f7934ee055bfbaccc9aec8cccfd6a4` |
| `v2/Manufacturing/mouse_v2_parts.3mf` | `2,379,407` | `1f9e354c34d1b5ee457542b0de5be2d2d014b5d3d7b48e16d4bb0e7829959895` |
| `v2/Manufacturing/mouse_v2_lower_chassis.stl` | `819,584` | `6e496d3b0ea0a44bef7ab7b32755b678298af5100482f558c55db7298fe53d2b` |
| `v2/Manufacturing/mouse_v2_upper_shell.stl` | `2,072,984` | `62103d8d1e971b5f3cc604dc2b748623ffd26c6283dd0769a1968d3bdea6e5bd` |
| `v2/Manufacturing/mouse_v2_buttons.stl` | `2,803,684` | `31ce322334404a5c4ef832bf8dcca5428b8beaeb3bbef9de3bc56ac89ff13213` |
| `v2/Manufacturing/mouse_v2_scroll_wheel.stl` | `2,389,684` | `136f8c67812a55f13143c44f331fee462be872f18ab78323801b756a997ac0fa` |
| `v2/Renders/09_v2_ecad_mcad_pcb_integration.png` | `159,344` | `66ee296ab247a9fa968689363045bf72054954482d8b9c319897a184994fdf32` |

---

## 3. Disclosed Physical, Supplier & Target-Firmware Gates
- Protected 1S LiPo pouch + real `103AT` NTC + `BQ24074` pre-charge/suspend/thermal bench test (`~CE` default HIGH).
- JLCPCB Impedance Calculator confirmation (`90 Ω ±10%` on `JLC04161H-7628`) & stock/LCSC check.
- PixArt `PMW3360DM-T2QU` + `LM19-LSI` physical DXF dry-fit & `R9 = 15 Ω` bench test.
- `2.4 GHz` ESB / BLE RF range & detuning check with `side_pcb_right` installed.
- `nRF Connect SDK` v3.2.0 (`west`) target firmware build, flashing, `USB VID/PID` allocation, and `Nordic-5-Clause` / PixArt SROM licensing review.
- Physical FDM print fitment (`0.40 mm` static side-cap gap, `scroll_cradle` stiffness, M2 heat-set inserts, trimmed `≤ 1.5 mm` THT leads).
