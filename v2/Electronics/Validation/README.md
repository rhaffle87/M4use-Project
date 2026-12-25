# Validation scope and reproduction

Passing a host check is **not** a passing electronics release. Known open gates are recorded in `host_checks.json`; none is waived by treating an expected conflict as a test fixture. The canonical tree-membership check currently **fails**: new V1 validation files appeared outside this task's output scope after the snapshot. All 261 original snapshot files matched; this task did not edit/delete or adopt the additions. Counts and path groups are preserved in the JSON report, not silently excluded or re-baselined.

## Executed firmware tests

See [Firmware/README.md](../Firmware/README.md) and the [recorded host output](firmware_host_result.txt). GNU C 15.2.0 compiled the portable policy with warnings as errors in Release mode. CTest passed **1/1 test, 1,675 checks**: five CPI steps/default/wrap and every possible index, all three hand modes with simultaneous buttons/unknown input bits, and all 96 valid preference/link-state combinations plus invalid enum inputs. No embedded image was built, and no on-device test was run.

## Allocation and bookkeeping checker

From the project root:

```powershell
python Revision_V2/Electronics/Validation/validate_handoff.py --canonical-baseline E:/Temp/opencode/mouse-v2-research/canonical-before.json --output Revision_V2/Electronics/Validation/host_checks.json
ruff check --no-cache Revision_V2/Electronics/Validation
mypy --strict --cache-dir E:/Temp/opencode/mouse-v2-research/mypy-cache Revision_V2/Electronics/Validation/validate_handoff.py
bandit -r Revision_V2/Electronics/Validation -ll
```

Python 3.11+ and the standard library suffice for the checker; Ruff/MyPy/Bandit are optional development tools, not firmware dependencies. Omit `--canonical-baseline` to reproduce all but the scope snapshot check on another machine. The initial 261-file canonical snapshot is retained outside the deliverable at the path above. A missing snapshot means **NOT_RUN**, never an integrity pass. Only new V2 files are written; build/cache outputs go under the approved temporary directory.

Checks compare parent datums, module body dimensions/containment, the 6.5 mm inner-edge guard, nominal gaps, and **all 45 pairs of the ten supplied bounding boxes**. Three positive-volume allocation intersections are declared: the exploratory RF halo contains its module body, the USB space reservation includes PCB volume, and the halo overlaps the sensor. The last is an **open RF floorplan blocker** (191.475 mm³); the first two are intentional allocation semantics, not fitted-component collision passes. Zero overlap between remaining boxes does not cover missing parts or establish antenna safety.

The checker also audits proposed GPIO/pad uniqueness against a transcribed manufacturer map, restricted fast signals, 35 application + 3 reserved GPIO, ten spares, nominal charge/RGB arithmetic, local Markdown links and canonical `Electronics/` contents/membership. Snapshot content and directory membership are separate checks: any addition keeps the overall report at FAIL even when original hashes match. It does not verify external URLs, circuit correctness, SDK compilation, protection thresholds, selected LED behaviour or manufacturing fit.

## Numeric handoff results and remaining gates

- Main board allocation **44 × 73 × 1.6 mm**; battery keepout **27 × 36 × 7 mm** (not a cell specification).
- Module body **10.5 × 15.5 × 2.05 mm** fits the possible body zone; sensor X gap **1.55 mm**. RF clearance/orientation: **unqualified**, with the separate assumed halo conflict above.
- Board top to battery box: **3.4 mm**; wheel axle and DPI targets above board: **19.4 / 29.4 mm**. Actual optic/encoder/switch/lever stacks: **unqualified**.
- Charger arithmetic: proposed 5.90 kΩ/1% RISET gives about **133.75–166.92 mA**, only for a subsequently approved cell and safety implementation. Charge operation: **blocked**.
- LP5018 arithmetic: **5 mA/channel, 90 mA nominal full white**; battery 12 mA / configured USB 45 mA average firmware targets and headroom: **not implemented or measured**.

No schematic/ERC, routed PCB/DRC, exact shell/actuator interference test, capacity/weight/runtime measurement, USB power/compliance test, battery/NTC/protector fault test, RF test, sensor licensing approval or final-product certification passed in this task. See [architecture release gates](../architecture.md#7-release-gates) and [power safety](../power_and_safety.md).
