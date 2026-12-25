# Fabrication-readiness work plan

The user requested continued work toward fabrication readiness on 2026-12-22. Current product disposition is **HOLD**. Work is staged; no historical evidence is replaced and no manufacturing order is placed.

## 1. Mechanical root cause and bounded correction

- Inspect the forward side-button flange/cutout and dependencies of the 12 disconnected intermediate joins. Do not suppress warnings or remove functional geometry.
- Stage a minimal correction only if its function and downstream dependencies can be preserved. Keep 27 master bodies, PCB underside datum 5.00 mm, optical target 2.40 mm, four support tops 4.965 mm, and four 1.75 mm diameter by 2.80 mm blind pilots.
- Acceptance: zero feature errors; compare warning counts explicitly; strict overlap volume 0 mm³ with no unchecked mechanical pairs; measure actual gaps against the documented 0.40 mm side-cap target, without assuming that target applies to captive retention contact surfaces. All unrelated bodies unchanged within 1e-8 mm absolute / 1e-12 relative numerical tolerance. Driving-parameter roundtrip restores the baseline candidate.
- Verification: native inspect, feature/sketch dependency inspection, full interference plus strict clearance and per-body measurements. Failing candidates remain unpromoted.

## 2. Electronics candidate (parallel, isolated)

- Determine roots of ERC/parity findings and make only verified, connectivity-preserving candidate corrections in a new evidence directory.
- Acceptance: no suppressed or newly ignored checks; exact connected-pad net equivalence; unchanged canonical layouts. Native ERC/parity before/after reports must disclose all remaining findings.
- USB layout, bypass placement, stackup, sensor footprint and assembly metadata need their own qualified corrections, not cosmetic ERC cleanup.

## 3. Manufacturing decisions and exports

- Identify fixed versus missing printer/material/slicer and PCB/assembly process requirements.
- Earlier explicit cap on refined 3MF attempts remains in force pending user authorization. No new combined 3MF attempt, relaxed 25-degree gate, or print-pose change under that cap.
- After authorized geometry is accepted, regenerate dependent exports into a new package, verify closed solids / watertight meshes, bed placement, slicing and complete mechanical–ECAD scopes. Do not promote stale or failing files.

## 4. Release gate

- Distinguish a digitally checked prototype fabrication package from a functioning, physically qualified product.
- Physical fit, insert retention, switch travel, sensor optical performance and electrical bench tests require actual hardware; manufacturer stackup/impedance and DFM approval require supplier input.
- Stop for decisions, missing authoritative part data, or manual tests that only the user/supplier can provide. Never label unresolved findings as fabrication-ready.

No Git repository is present; evidence snapshots and hashes are the change history.

## Priority update — V1 before V2

The user explicitly prioritized completing V1 fabrication readiness before the V2 redesign and authorized a broad agent swarm. V2 research may continue in its isolated directory; V2 CAD work is paused. V1 work is divided into isolated lanes: intermediate CAD construction, side-button fits/travel, independent electrical verification, layout correction, library/parity correction, print preparation, firmware implementation, supplier/sensor evidence, and integrated interference coverage. Each lane must retain original inputs, produce measured evidence, and leave corrections unpromoted for integration review.

The earlier combined-3MF attempt cap and unchanged 25-degree mesher gate remain in force. The new priority request does not explicitly lift them. Missing supplier approvals and physical tests remain external gates, not findings that agents can certify away.

## Superseding continuation — 2026-12-23

The later user instruction authorizes **simultaneous isolated V1 completion and
V2 development**, with V1 retaining priority. This supersedes the earlier
V2-CAD pause above, not any release, preservation, print-attempt or physical
qualification gate. The parent owns V2 CAD and reconciliation; separate agents
own repaired-candidate motion, electrical integration and independent software
reviews. Their candidates cannot promote themselves.

Fresh V1 construction continuation is a scoped native pass, not reconstruction
of the old captures' missing provenance. Current measurements and remaining
HOLDs are indexed in
[the continuation disposition](v1_lane_review_2026-12-22.md#superseding-continuation-disposition--2026-12-23).

V2's saved split-arc model exists. Local wall/guide corrections are tested in
private headless processes, against immutable saved inputs, and rolled back
unless explicitly selected after checks. Research is not working tri-mode
hardware, an unpowered guide is not RGB implementation, and symmetry is not
physical both-hand qualification.
