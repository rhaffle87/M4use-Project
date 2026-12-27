# V2 PCB Review — Split-Arc Nocturne (`mouse_v2_electronics` + Mirrored Side PCBs)

**Status:** **Digital DRC Errors = `0` on all 3 boards (`ignored: []` on all 6 ERC/DRC reports)**  
**Stackup:** Main PCB 4-layer `JLC04161H-7628` (`1.6 mm`, `1 oz` outer / `0.5 oz` inner, `45.0 × 76.0 mm` T-wing, no scroll slot); Side L/R 2-layer FR-4 (`1.6 mm`, `38.0 × 12.0 mm` mirrored).

---

## 1. KiCad 10.0.9 DRC & Parity Summary (`ignored_checks: []`)

| Board | DRC Report | Errors | Warnings | Unconnected | Parity |
|---|---|---:|---:|---:|---:|
| Main 4L (`mouse_v2_electronics`) | `v2/Electronics/Validation/drc_report.json` | **`0`** | `100` *(disclosed)* | `1` *(disclosed GND shield island)* | `34` *(all intentional NC)* |
| Left Side 2L (`mouse_v2_side_left`) | `v2/Electronics/Validation/side_left_drc_report.json` | **`0`** | **`0`** | **`0`** | **`0`** |
| Right Side 2L (`mouse_v2_side_right`) | `v2/Electronics/Validation/side_right_drc_report.json` | **`0`** | **`0`** | **`0`** | **`0`** |

### Disclosed Main 4L DRC Items
- **`100` warnings:** `track_not_centered_on_via: 52`, `track_dangling: 17`, `via_dangling: 16`, `hole_to_hole: 13`, `lib_footprint_mismatch: 2` (intentional stripped silk on `J1` edge and `U1` RF antenna zone).
- **`1` unconnected item:** `Zone [GND] on In1.Cu -> Zone [GND] on F.Cu` — isolated `8.17 mm²` south shield pad island on `J_SIDE_L.MP` ringed by `In2.Cu`/`B.Cu` RGB routes. Twin `J_SIDE_L.MP` pad (`82.53, 99.20`) and connector pins `1`/`4` are solidly grounded to `In1.Cu` GND. **Zero signal or power nets are unconnected.**
- **`34` parity items:** All `34` are intentional `unconnected-(...)` NC pins (`0` non-NC conflicts).

---

## 2. Routing, RF Keepout & Signal Integrity Checks

| Check | Result | Notes |
|---|---|---|
| **USB 2.0 Diff Pair (`USB_DP`/`USB_DM`)** | `48.136 mm` / `48.136 mm`, **`F.Cu` only, `0` vias, `0.0000 mm` skew** | `0.210 mm` width / `0.127 mm` edge gap over `In1.Cu` GND; confirm `90 Ω ±10%` in JLCPCB Impedance Calculator before checkout. |
| **USB Connector Stub (`J1 -> D1`)** | `3.098 mm` / `3.098 mm` (`0.000 mm` skew) | Matched length path. |
| **`In1.Cu` GND Reference Plane** | **`0` non-GND signal tracks**, single unbroken GND plane | Excludes `12 × 12 mm` optical aperture and RF keepout. |
| **4L RF Antenna Keepout (`X_sc=18.90..22.50, Y_sc=8.50..24.00`)** | **`0` tracks, `0` vias, `0` copper zones across all 4 layers** | Starts at `X_sc=18.90` to clear `U1` side pads (`X_kc=118.50`). Also stripped of silkscreen. |
| **Bottom-Side Components (`B.Cu`)** | **`0` footprints (`0.00 mm`)** | Keeps underside clear of lower chassis ribs. |
| **CPL Exclusions (`mouse_v2_pcb_cpl.csv`)** | `105` rows (`J_SWD`, `H1–H4` excluded) | `7,638 B`, SHA-256 `8c5988017736ba0238a850e1fc1405463c10426c2ffd91cf2fdb0a36b32919b6`. |

---

## 3. Fabrication Export Hashes

| Artifact | Size (B) | SHA-256 |
|---|---:|---|
| `Manufacturing/Gerber/mouse_v2_pcb_jlcpcb_gerbers.zip` | `390,707` | `15c154475baabba0288b722cccd6c76386c66ed7674b1931220e213154107a6a` |
| `Manufacturing/Gerber/mouse_v2_side_left_jlcpcb_gerbers.zip` | `16,411` | `5294cb51f93607aa418151a6a25f5602ecac49ca4f149ec9ba1113a384a461c4` |
| `Manufacturing/Gerber/mouse_v2_side_right_jlcpcb_gerbers.zip` | `16,625` | `44c748718c440cf2db8faa659ad2b8765470d37f6a351f7666544f6e658039b9` |
| `Manufacturing/STEP/mouse_v2_pcb.step` | `38,692,675` | `d5292e77819ab62cc641a150b22e2bd1045bc5caed8e11e83031eaf33d1351a5` |
| `Manufacturing/STEP/mouse_v2_side_left.step` | `847,778` | `bce95fc122affdc81bdb691a97c334ede7301fcada263afc3cfd67bb1f8f0445` |
| `Manufacturing/STEP/mouse_v2_side_right.step` | `847,982` | `316462ec91c335c5e1ce44817bf84f74cad35e12fc1a98370196f5f545f1b816` |
| `Manufacturing/STEP/pcb_component_manifest.json` | `47,160` | `6c10e0a02d618f230385ae1a14ad6a2a9c7fb9908868a01392aa0ff50dfb1387` |

*(Stand-in stock 3D models used in STEP export for `J1`, `SW_DPI`, and `SW_RST`; `J_BAT`, `U2`, `U3`, `U4`, and `U6` have no STEP bodies and are verified via explicit envelope probe boxes in ECAD–MCAD integration. Minor silkscreen labels `SIDE LEFT/RIGHT` partially sit beneath `D2LS-21` bodies on sub-PCBs. No physical TDR impedance or RF range/detuning test has been performed yet.)*
