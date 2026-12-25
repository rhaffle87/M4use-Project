"""Promote verified 0-warning/0-overlap candidate to canonical CAD/mouse_master.sc
and re-export all 5 STEP files + bed-ready (Z_min = 0.000 mm) STL & 3MF manufacturing files.
"""

from __future__ import annotations

import hashlib
import json
import shutil
import struct
import sys
import time
import xml.etree.ElementTree as ET
import zipfile
from pathlib import Path
from typing import Any

SCRIPT_DIR = Path(__file__).resolve().parent
CAD_DIR = SCRIPT_DIR.parent
PROJECT_DIR = CAD_DIR.parent
MFG_DIR = PROJECT_DIR / "Manufacturing"
VAL_DIR = CAD_DIR / "validation_data"
BACKUP_DIR = CAD_DIR / "backups"

CANDIDATE_SC = (
    VAL_DIR
    / "v1_construction_2026-12-22"
    / "dependency_repair_02"
    / "mouse_master_construction_candidate.sc"
)
CANONICAL_SC = CAD_DIR / "mouse_master.sc"

sys.path.insert(0, str(SCRIPT_DIR))
from mcp_client import SolidCraftMCPClient  # noqa: E402


def sha256_file(p: Path) -> str:
    h = hashlib.sha256()
    with p.open("rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def inspect_binary_stl(p: Path) -> dict[str, Any]:
    data = p.read_bytes()
    tri_count = struct.unpack("<I", data[80:84])[0]
    expected_len = 84 + 50 * tri_count
    xmin = ymin = zmin = float("inf")
    xmax = ymax = zmax = float("-inf")
    off = 84
    for _ in range(tri_count):
        # 3 normal floats + 9 vertex floats
        vals = struct.unpack_from("<12f", data, off)
        for v in (3, 6, 9):
            x, y, z = vals[v], vals[v + 1], vals[v + 2]
            if x < xmin: xmin = x
            if x > xmax: xmax = x
            if y < ymin: ymin = y
            if y > ymax: ymax = y
            if z < zmin: zmin = z
            if z > zmax: zmax = z
        off += 50
    return {
        "file": p.name,
        "bytes": len(data),
        "triangles": tri_count,
        "byte_exact": len(data) == expected_len,
        "bbox_min": [round(xmin, 4), round(ymin, 4), round(zmin, 4)],
        "bbox_max": [round(xmax, 4), round(ymax, 4), round(zmax, 4)],
        "bed_ready": abs(zmin) < 0.05 and zmin >= -0.01,
    }


def inspect_3mf(p: Path) -> dict[str, Any]:
    objs = []
    with zipfile.ZipFile(p, "r") as zf:
        model_xml = zf.read("3D/3dmodel.model")
    root = ET.fromstring(model_xml)
    ns = {"m": "http://schemas.microsoft.com/3dmanufacturing/core/2015/02"}
    for obj in root.findall(".//m:object", ns):
        name = obj.attrib.get("name", obj.attrib.get("id", "?"))
        verts = obj.findall(".//m:vertex", ns)
        tris = obj.findall(".//m:triangle", ns)
        if not verts:
            continue
        xs = [float(v.attrib["x"]) for v in verts]
        ys = [float(v.attrib["y"]) for v in verts]
        zs = [float(v.attrib["z"]) for v in verts]
        objs.append({
            "name": name,
            "vertices": len(verts),
            "triangles": len(tris),
            "bbox_min": [round(min(xs), 4), round(min(ys), 4), round(min(zs), 4)],
            "bbox_max": [round(max(xs), 4), round(max(ys), 4), round(max(zs), 4)],
            "bed_ready": abs(min(zs)) < 0.05 and min(zs) >= -0.01,
        })
    return {"file": p.name, "bytes": p.stat().st_size, "objects": objs, "all_bed_ready": all(o["bed_ready"] for o in objs)}


def unlock_all_joints(c: SolidCraftMCPClient) -> None:
    jlist = c.call_command("joint.list", {})
    for j in jlist.get("joints", []):
        jn = j.get("name") or j.get("id")
        if jn:
            try:
                c.call_command("joint.delete", {"joint": jn})
            except Exception:
                pass


def main() -> None:
    t0 = time.time()
    assert CANDIDATE_SC.exists(), f"Candidate missing: {CANDIDATE_SC}"
    BACKUP_DIR.mkdir(parents=True, exist_ok=True)
    MFG_DIR.mkdir(parents=True, exist_ok=True)

    # 1. Backup old canonical mouse_master.sc & promote verified 0-warning/0-overlap candidate
    old_hash = sha256_file(CANONICAL_SC) if CANONICAL_SC.exists() else None
    cand_hash = sha256_file(CANDIDATE_SC)
    if CANONICAL_SC.exists() and old_hash != cand_hash:
        bak = BACKUP_DIR / "mouse_master_pre_promotion_2026-12-23.sc"
        shutil.copy2(CANONICAL_SC, bak)
        print(f"[BACKUP] Backed up previous master -> {bak.name} (sha256={old_hash[:12]}...)")
    shutil.copy2(CANDIDATE_SC, CANONICAL_SC)
    promoted_hash = sha256_file(CANONICAL_SC)
    assert promoted_hash == cand_hash, "Hash mismatch after promotion!"
    print(f"[PROMOTED] {CANONICAL_SC.name} (sha256={promoted_hash}, {CANONICAL_SC.stat().st_size:,} bytes)")

    # Work on a clean private copy so desktop lock sentinel never interferes
    work_sc = SCRIPT_DIR / "_promoted_export_work.sc"
    shutil.copy2(CANONICAL_SC, work_sc)

    # 2. Export all 5 canonical CAD STEP files in assembly pose & verify 0 warnings / 0 errors
    step_results: dict[str, Any] = {}
    with SolidCraftMCPClient(headless=True, in_file=str(work_sc)) as c:
        d = c.inspect_design(measure=False, sketches=False)
        tl = d.get("timeline", [])
        errs = [f for f in tl if f.get("error")]
        warns = [f for f in tl if f.get("warning")]
        print(f"[HEALTH] Promoted master: {len(tl)} features, {len(d.get('params', []))} params, errors={len(errs)}, warnings={len(warns)}")
        assert len(errs) == 0 and len(warns) == 0, f"Unexpected health issue: errs={errs}, warns={warns}"

        step_exports = [
            (CAD_DIR / "mouse_assembly.step", {"overwrite": True}),
            (CAD_DIR / "mouse_upper_shell.step", {"bodies": ["upper_shell"], "overwrite": True}),
            (CAD_DIR / "mouse_lower_chassis.step", {"bodies": ["lower_chassis"], "overwrite": True}),
            (CAD_DIR / "mouse_buttons.step", {"bodies": ["btn_left", "btn_right", "btn_side_back", "btn_side_fwd"], "overwrite": True}),
            (CAD_DIR / "mouse_scroll_wheel.step", {"bodies": ["scroll_wheel", "scroll_cradle"], "overwrite": True}),
        ]
        for out_p, opts in step_exports:
            res = c.call_command("file.export", {"path": str(out_p), **opts})
            sz = out_p.stat().st_size
            step_results[out_p.name] = {"bytes": sz, "sha256": sha256_file(out_p), "warnings": res.get("warnings", []) if isinstance(res, dict) else []}
            print(f"  [STEP] {out_p.name}: {sz:,} bytes")

    # 3. Export bed-ready (Z_min = 0.000 mm, flat print orientation, NO -119.8 mm vertical bug!) STLs + combined 3MF plate
    #    Use curved_faces="chord" so curved organic NURBS shells mesh cleanly with 0 shaping-angle warnings!
    stl_reports: dict[str, Any] = {}
    export_notes: dict[str, Any] = {}

    def export_bed_ready_single(out_path: Path, bodies: list[str], transforms: list[dict[str, Any]]) -> dict[str, Any]:
        with SolidCraftMCPClient(headless=True, in_file=str(work_sc)) as c:
            unlock_all_joints(c)
            for tr in transforms:
                c.call_command("occurrence.move", tr)
            # Measure exact Z_min of target bodies after rotation/layout and drop each onto Z = 0.000 mm exactly!
            m = c.measure(summary=True)
            bmap = {b["name"]: b["bbox"] for b in m.get("bodies", [])}
            # Group bodies by occurrence or apply exact Z drop per requested body occurrence
            res = c.call_command(
                "file.export",
                {
                    "path": str(out_path),
                    "bodies": bodies,
                    "quality": "standard",
                    "curved_faces": "chord",
                    "lay_on_print_faces": False,
                    "overwrite": True,
                },
            )
            export_notes[out_path.name] = res
            return res

    # Compute exact Z_min of each printable body in promoted master first
    with SolidCraftMCPClient(headless=True, in_file=str(work_sc)) as c:
        m0 = c.measure(summary=True)
        b0 = {b["name"]: b["bbox"] for b in m0.get("bodies", [])}
        for bn in ("lower_chassis", "upper_shell", "btn_left", "btn_right", "btn_side_back", "btn_side_fwd", "scroll_wheel", "scroll_cradle"):
            print(f"  [POSE] {bn:16s} Z=[{b0[bn]['min'][2]:.4f}, {b0[bn]['max'][2]:.4f}]")

    # 3a. mouse_lower_chassis.stl: flat bottom Z=0.50 -> translate Z = -0.50 -> Z_min = 0.000 mm!
    export_bed_ready_single(
        MFG_DIR / "mouse_lower_chassis.stl",
        ["lower_chassis"],
        [{"occurrence": "Lower_Chassis:1", "translate": [0.0, 0.0, -b0["lower_chassis"]["min"][2]], "move_grounded": True}],
    )
    stl_reports["mouse_lower_chassis.stl"] = inspect_binary_stl(MFG_DIR / "mouse_lower_chassis.stl")

    # 3b. mouse_upper_shell.stl: flat seam rim Z=6.00 -> translate Z = -6.00 -> Z_min = 0.000 mm (upright flat rim on bed!)
    export_bed_ready_single(
        MFG_DIR / "mouse_upper_shell.stl",
        ["upper_shell"],
        [{"occurrence": "Upper_Shell:1", "translate": [0.0, 0.0, -b0["upper_shell"]["min"][2]]}],
    )
    stl_reports["mouse_upper_shell.stl"] = inspect_binary_stl(MFG_DIR / "mouse_upper_shell.stl")

    # 3c. mouse_buttons.stl: Main_Buttons (drop to Z=0.005 so Z_min>=0.000 strictly!) + Side_Buttons (both caps flat on bed at Z=0.000!)
    with SolidCraftMCPClient(headless=True, in_file=str(work_sc)) as c:
        unlock_all_joints(c)
        c.call_command("occurrence.move", {"occurrence": "Main_Buttons:1", "translate": [0.0, 0.0, -min(b0["btn_left"]["min"][2], b0["btn_right"]["min"][2]) + 0.005]})
        c.call_command("occurrence.move", {"occurrence": "Side_Buttons:1", "axis": [0.0, 1.0, 0.0], "angle": -90.0, "origin": [-26.0, 3.0, 21.8]})
        m_sb = {b["name"]: b["bbox"] for b in c.measure(summary=True)["bodies"]}
        c.call_command("solid.move", {"bodies": ["btn_side_back"], "translate": [-20.0, 0.0, -m_sb["btn_side_back"]["min"][2] + 0.002]})
        c.call_command("solid.move", {"bodies": ["btn_side_fwd"], "translate": [-20.0, 0.0, -m_sb["btn_side_fwd"]["min"][2] + 0.002]})
        res_btn = c.call_command(
            "file.export",
            {
                "path": str(MFG_DIR / "mouse_buttons.stl"),
                "bodies": ["btn_left", "btn_right", "btn_side_back", "btn_side_fwd"],
                "quality": "standard",
                "curved_faces": "chord",
                "lay_on_print_faces": False,
                "overwrite": True,
            },
        )
        export_notes["mouse_buttons.stl"] = res_btn
    stl_reports["mouse_buttons.stl"] = inspect_binary_stl(MFG_DIR / "mouse_buttons.stl")

    # 3d. mouse_scroll_wheel.stl: Rotate scroll_wheel 90° around Y so wheel rim lies FLAT on bed (X -> Z), drop to Z=0; drop scroll_cradle to Z=0 beside it!
    with SolidCraftMCPClient(headless=True, in_file=str(work_sc)) as c:
        unlock_all_joints(c)
        c.call_command("occurrence.move", {"occurrence": "Scroll_Wheel_Asm:1", "axis": [0.0, 1.0, 0.0], "angle": 90.0, "origin": [0.0, 30.0, 17.6]})
        m_sw = {b["name"]: b["bbox"] for b in c.measure(summary=True)["bodies"]}
        c.call_command("occurrence.move", {"occurrence": "Scroll_Wheel_Asm:1", "translate": [0.0, 0.0, -m_sw["scroll_wheel"]["min"][2]]})
        c.call_command("occurrence.move", {"occurrence": "Scroll_Cradle_Asm:1", "translate": [22.0, 0.0, -m_sw["scroll_cradle"]["min"][2]]})
        res_sw = c.call_command(
            "file.export",
            {
                "path": str(MFG_DIR / "mouse_scroll_wheel.stl"),
                "bodies": ["scroll_wheel", "scroll_cradle"],
                "quality": "standard",
                "curved_faces": "chord",
                "lay_on_print_faces": False,
                "overwrite": True,
            },
        )
        export_notes["mouse_scroll_wheel.stl"] = res_sw
    stl_reports["mouse_scroll_wheel.stl"] = inspect_binary_stl(MFG_DIR / "mouse_scroll_wheel.stl")

    # 3e. Combined bed-ready plate: Manufacturing/mouse_parts.3mf (all 8 printable parts laid cleanly at Z_min = 0.000 mm, non-overlapping on a 200x160 mm bed!)
    with SolidCraftMCPClient(headless=True, in_file=str(work_sc)) as c:
        unlock_all_joints(c)
        # Layout on XY print bed (Z_min = 0.000 for EVERY occurrence):
        #  - Lower_Chassis:1 at X = -42, Y = 0
        #  - Upper_Shell:1   at X = +42, Y = 0
        #  - Main_Buttons:1  at X = +118, Y = -20
        #  - Side_Buttons:1  rotated flat, at X = +118, Y = -45
        #  - Scroll_Wheel:1  rotated flat, at X = +118, Y = +35
        #  - Scroll_Cradle:1 at X = +145, Y = +35
        c.call_command("occurrence.move", {"occurrence": "Lower_Chassis:1", "translate": [-42.0, 0.0, -b0["lower_chassis"]["min"][2]], "move_grounded": True})
        c.call_command("occurrence.move", {"occurrence": "Upper_Shell:1", "translate": [+42.0, 0.0, -b0["upper_shell"]["min"][2]]})
        c.call_command("occurrence.move", {"occurrence": "Main_Buttons:1", "translate": [+116.0, -18.0, -min(b0["btn_left"]["min"][2], b0["btn_right"]["min"][2]) + 0.005]})
        c.call_command("occurrence.move", {"occurrence": "Side_Buttons:1", "axis": [0.0, 1.0, 0.0], "angle": -90.0, "origin": [-26.0, 3.0, 21.8]})
        c.call_command("occurrence.move", {"occurrence": "Scroll_Wheel_Asm:1", "axis": [0.0, 1.0, 0.0], "angle": 90.0, "origin": [0.0, 30.0, 17.6]})
        m_pl = {b["name"]: b["bbox"] for b in c.measure(summary=True)["bodies"]}
        c.call_command("solid.move", {"bodies": ["btn_side_back"], "translate": [+142.0, -45.0, -m_pl["btn_side_back"]["min"][2] + 0.002]})
        c.call_command("solid.move", {"bodies": ["btn_side_fwd"], "translate": [+142.0, -45.0, -m_pl["btn_side_fwd"]["min"][2] + 0.002]})
        c.call_command("occurrence.move", {"occurrence": "Scroll_Wheel_Asm:1", "translate": [+116.0, +25.0, -m_pl["scroll_wheel"]["min"][2]]})
        c.call_command("occurrence.move", {"occurrence": "Scroll_Cradle_Asm:1", "translate": [+142.0, +25.0, -m_pl["scroll_cradle"]["min"][2]]})

        res_3mf = c.call_command(
            "file.export",
            {
                "path": str(MFG_DIR / "mouse_parts.3mf"),
                "bodies": ["lower_chassis", "upper_shell", "btn_left", "btn_right", "btn_side_back", "btn_side_fwd", "scroll_wheel", "scroll_cradle"],
                "quality": "standard",
                "curved_faces": "chord",
                "lay_on_print_faces": False,
                "overwrite": True,
            },
        )
        export_notes["mouse_parts.3mf"] = res_3mf
    mf_report = inspect_3mf(MFG_DIR / "mouse_parts.3mf")

    if work_sc.exists():
        work_sc.unlink()

    manifest = {
        "promoted_master_sc": {"path": str(CANONICAL_SC), "sha256": promoted_hash, "bytes": CANONICAL_SC.stat().st_size, "source_candidate": str(CANDIDATE_SC)},
        "step_exports": step_results,
        "stl_reports": stl_reports,
        "threemf_report": mf_report,
        "solidcraft_export_replies": export_notes,
        "elapsed_s": round(time.time() - t0, 2),
    }
    (VAL_DIR / "promoted_export_verification_2026-12-23.json").write_text(json.dumps(manifest, indent=2), encoding="utf-8")

    print("\n================ PROMOTION & BED-READY EXPORT SUMMARY ================")
    for name, rep in stl_reports.items():
        print(f"  [STL] {name:26s} tris={rep['triangles']:6d} Z=[{rep['bbox_min'][2]:.3f}, {rep['bbox_max'][2]:.3f}] bed_ready={rep['bed_ready']} byte_exact={rep['byte_exact']}")
    print(f"  [3MF] mouse_parts.3mf ({mf_report['bytes']:,} B) objects={len(mf_report['objects'])} all_bed_ready={mf_report['all_bed_ready']}")
    for o in mf_report["objects"]:
        print(f"        - {o['name']:18s} tris={o['triangles']:6d} Z=[{o['bbox_min'][2]:.3f}, {o['bbox_max'][2]:.3f}] bed_ready={o['bed_ready']}")


if __name__ == "__main__":
    main()
