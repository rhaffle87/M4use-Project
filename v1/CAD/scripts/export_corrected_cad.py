"""Export only the four standoff-affected files into a NEW staging directory.

No design edits, saves, promotion, or print-face repairs. Failed/unfinished runs
remain unapproved in evidence/manifest.json; existing exports are never touched.
Requires the locally installed numpy, trimesh and defusedxml for mesh validation.
"""

from __future__ import annotations

import argparse
import hashlib
import itertools
import json
import math
import re
import struct
import sys
import zipfile
from pathlib import Path
from typing import Any

from defusedxml import ElementTree as ET
from defusedxml.common import DefusedXmlException

from mcp_client import SolidCraftMCPClient

PLASTICS = (
    "lower_chassis", "upper_shell", "btn_left", "btn_right", "btn_side_back",
    "btn_side_fwd", "scroll_wheel", "scroll_cradle",
)
STEP_BBOX_MM = 1e-5
STEP_VOLUME_REL = 1e-5
MESH_VOLUME_REL = 0.005
CORE_NS = "http://schemas.microsoft.com/3dmanufacturing/core/2015/02"
NS = {"m": CORE_NS}
EXPORTS: tuple[tuple[str, dict[str, Any]], ...] = (
    ("CAD/mouse_assembly.step", {}),
    ("CAD/mouse_lower_chassis.step", {"bodies": ["lower_chassis"]}),
    ("Manufacturing/mouse_lower_chassis.stl", {
        "bodies": ["lower_chassis"], "quality": "standard", "lay_on_print_faces": True,
    }),
    ("Manufacturing/mouse_parts.3mf", {
        "bodies": list(PLASTICS), "quality": "standard", "lay_on_print_faces": True,
    }),
)


def require(condition: Any, message: str) -> None:
    if not condition:
        raise ValueError(message)


def number(value: Any) -> float:
    require(type(value) in (int, float) and math.isfinite(value), f"Not a finite number: {value!r}")
    return float(value)


def vector(value: Any) -> list[float]:
    require(isinstance(value, list) and len(value) == 3, "Expected a numeric 3-vector")
    return [number(v) for v in value]


def sha256(path: Path) -> str:
    with path.open("rb") as stream:
        return hashlib.file_digest(stream, "sha256").hexdigest()


def write_json(path: Path, data: Any) -> None:
    path.write_text(json.dumps(data, indent=2, allow_nan=False) + "\n", encoding="utf-8")


def validate_summary(summary: dict, input_hash: str) -> None:
    require(summary.get("output_sha256") == input_hash, "Correction summary does not match input SHA256")
    require(summary.get("changed_bodies") == ["lower_chassis"], "Correction changed other bodies")
    for key, expected in (
        ("body_count", 27), ("support_top_z_mm", 4.965), ("pilot_count", 4),
        ("pilot_diameter_mm", 1.75), ("pilot_depth_mm", 2.8),
    ):
        require(abs(number(summary.get(key)) - expected) <= 1e-9, f"Correction summary: wrong {key}")
    require(summary.get("all_body_interference_status") == "PASS", "Correction was not fully cleared")


def validate_interference(report: dict, expected_bodies: int = 27) -> None:
    for key in (
        "count", "interferences", "unchecked", "checked", "pairs_not_checked",
        "pairs_excluded", "budget_exceeded", "truncated", "skipped_pairs",
    ):
        require(key in report, f"Interference completeness unknown: missing {key}")
    require(type(report["checked"]) is int and report["checked"] == expected_bodies,
            "Interference did not check all 27 bodies")
    require(type(report["count"]) is int and report["count"] == 0, "Interference count is not zero")
    require(report["interferences"] == [] and report["unchecked"] == [], "Overlap or unchecked bodies")
    for key in ("pairs_not_checked", "pairs_excluded", "skipped_pairs"):
        require(type(report[key]) is int and report[key] == 0, f"Incomplete/excluded interference: {key}")
    for key in ("budget_exceeded", "truncated"):
        require(report[key] is False, f"Incomplete interference: {key}")


def measurements(report: dict, expected_count: int) -> dict[str, dict]:
    require(report.get("body_count") == expected_count, "Measured body count mismatch (possibly grouped STEP import)")
    for key in ("unmeasured_bodies", "warnings", "truncated"):
        require(not report.get(key), f"Incomplete measurements: {key}")
    bodies = report.get("bodies")
    require(isinstance(bodies, list) and len(bodies) == expected_count, "Measured body list incomplete")
    if not isinstance(bodies, list):
        raise ValueError("Measured body list unavailable")
    result = {}
    for body in bodies:
        name = body.get("name")
        require(isinstance(name, str) and name and name not in result, "Missing/duplicate measured body name")
        require(body.get("closed") is True, f"Open or unknown closure: {name}")
        require(number(body.get("volume_mm3")) > 0, f"Non-positive volume: {name}")
        bounds = body.get("bbox", {})
        lo, hi = vector(bounds.get("min")), vector(bounds.get("max"))
        require(all(a < b for a, b in zip(lo, hi)), f"Invalid bounds: {name}")
        result[name] = body
    total = report.get("total", {})
    require(not total.get("open_bodies_skipped"), "Measurement skipped open bodies")
    volume = sum(b["volume_mm3"] for b in result.values())
    require(math.isclose(number(total.get("volume_mm3")), volume, rel_tol=1e-10), "Measurement volume sum mismatch")
    return result


def step_solid_count(path: Path) -> int:
    # Do not count strings/comments mentioning entity names as topology.
    text = path.read_text(encoding="ascii")
    text = re.sub(r"/\*.*?\*/|'(?:''|[^'])*'", "''", text, flags=re.DOTALL)
    return len(re.findall(r"#\d+\s*=\s*(?:MANIFOLD_SOLID_BREP|BREP_WITH_VOIDS)\s*\(", text, re.IGNORECASE))


def compare_step(report: dict, reference: dict[str, dict], solid_count: int) -> dict:
    require(solid_count == len(reference), f"STEP has {solid_count} solid entities; expected {len(reference)}")
    actual = measurements(report, len(reference))
    require(actual.keys() == reference.keys(), "STEP changed/lost body names; grouped imports are not accepted")
    bbox_error = 0.0
    volume_error = 0.0
    for name, source in reference.items():
        target = actual[name]
        error = max(abs(a - b) for side in ("min", "max")
                    for a, b in zip(source["bbox"][side], target["bbox"][side]))
        rel = abs(target["volume_mm3"] - source["volume_mm3"]) / source["volume_mm3"]
        require(error <= STEP_BBOX_MM, f"STEP bounds changed: {name}: {error} mm")
        require(rel <= STEP_VOLUME_REL, f"STEP volume changed: {name}: {rel} relative")
        bbox_error, volume_error = max(bbox_error, error), max(volume_error, rel)
    source_total = sum(b["volume_mm3"] for b in reference.values())
    sum_rel = abs(report["total"]["volume_mm3"] - source_total) / source_total
    require(sum_rel <= STEP_VOLUME_REL, "STEP summed volume changed")
    return dict(status="PASS", solid_entities=solid_count, measured_bodies=len(actual),
                max_bbox_error_mm=bbox_error, max_body_volume_relative_error=volume_error,
                summed_volume_relative_error=sum_rel)


def print_reference(body: dict, face_name: str, topology: dict) -> dict:
    """Resolve the current mouse's axis-aligned print plane, including split caps.

    Arbitrary rotations cannot use transformed AABB corners as exact extents.
    Refuse them rather than invent a bounding-box tolerance or change print tags.
    """
    import numpy as np

    alias = face_name.split(":cap:high:")[0] + ":top" if ":cap:high:" in face_name else face_name
    faces = [f for f in topology["faces"] if f["name"].split("#")[0] == alias]
    require(faces, f"Unresolved print face: {body['name']}: {face_name}")
    normals = [np.array(vector(f.get("plane_normal"))) for f in faces]
    n = np.rint(normals[0])
    require(np.count_nonzero(n) == 1 and np.linalg.norm(n) == 1
            and all(np.allclose(a, n, atol=1e-8, rtol=0) for a in normals),
            f"Non-axis-aligned/ambiguous print plane: {body['name']}")
    points = [np.array(vector(f.get("point"))) for f in faces]
    require(all(abs(np.dot(n, p - points[0])) <= 1e-6 for p in points), "Split print faces are not coplanar")
    v = np.cross(n, [0, 0, -1])
    cosine = -n[2]
    if cosine == 1:
        rotation = np.eye(3)
    elif cosine == -1:
        rotation = np.diag([1, -1, -1])
    else:
        k = np.array([[0, -v[2], v[1]], [v[2], 0, -v[0]], [-v[1], v[0], 0]])
        rotation = np.eye(3) + k + k @ k
    com = rotation @ vector(body.get("center_of_mass"))
    translation = np.array([-com[0], -com[1], -(rotation @ points[0])[2]])
    box = body["bbox"]
    corners = np.array(list(itertools.product(*zip(box["min"], box["max"])))) @ rotation.T + translation
    bounds = np.array([corners.min(axis=0), corners.max(axis=0)])
    diagonal = np.linalg.norm(np.array(box["max"]) - box["min"])
    return dict(body=body["name"], face=face_name, resolved_face=alias, rotation=rotation.tolist(),
                translation_mm=translation.tolist(), bounds_mm=bounds.tolist(),
                bbox_tolerance_mm=float(2 * diagonal * 2e-4 + 2e-5),
                volume_mm3=body["volume_mm3"], volume_relative_tolerance=MESH_VOLUME_REL,
                below_bed_mm=float(max(0, -bounds[0, 2])))


def validate_mesh(vertices: Any, triangles: Any, reference: dict, *, weld: bool = False) -> dict:
    import numpy as np
    import trimesh

    v, f = np.asarray(vertices, dtype=np.float64), np.asarray(triangles)
    require(v.ndim == 2 and v.shape[1] == 3 and len(v) >= 4 and np.isfinite(v).all(), "Invalid mesh vertices")
    require(f.ndim == 2 and f.shape[1] == 3 and len(f) >= 4 and np.issubdtype(f.dtype, np.integer),
            "Invalid triangle array")
    require(f.min() >= 0 and f.max() < len(v), "Triangle index out of range")
    if weld:
        v, inverse = np.unique(v, axis=0, return_inverse=True)
        f = inverse[f]
    require(np.unique(f).size == len(v), "Unreferenced mesh vertices")
    cross = np.cross(v[f[:, 1]] - v[f[:, 0]], v[f[:, 2]] - v[f[:, 0]])
    areas = np.linalg.norm(cross, axis=1) / 2
    require(np.isfinite(areas).all() and (areas > 0).all(), "Degenerate triangle")
    mesh = trimesh.Trimesh(vertices=v, faces=f, process=False)
    require(mesh.is_watertight, "Mesh is not manifold/watertight")
    require(mesh.is_winding_consistent and mesh.is_volume, "Mesh winding/positive closed volume invalid")
    bbox_error = float(np.max(np.abs(mesh.bounds - np.array(reference["bounds_mm"]))))
    relative_error = abs(float(mesh.volume) - reference["volume_mm3"]) / reference["volume_mm3"]
    require(bbox_error <= reference["bbox_tolerance_mm"], f"Print-transformed mesh bounds changed: {bbox_error} mm")
    require(relative_error <= reference["volume_relative_tolerance"], f"Mesh volume changed: {relative_error} relative")
    return dict(status="PASS", vertices=len(v), triangles=len(f), degenerate_triangles=0,
                watertight=True, winding_consistent=True, bounds_mm=mesh.bounds.tolist(),
                volume_mm3=float(mesh.volume), bbox_error_mm=bbox_error,
                volume_relative_error=relative_error, below_bed_mm=float(max(0, -mesh.bounds[0, 2])))


def validate_stl(path: Path, reference: dict) -> dict:
    import numpy as np

    raw = path.read_bytes()
    require(len(raw) >= 84, "Binary STL header truncated")
    count = struct.unpack_from("<I", raw, 80)[0]
    require(count > 0 and len(raw) == 84 + 50 * count, "Binary STL triangle count/byte length mismatch")
    records = np.frombuffer(raw, dtype=np.dtype([
        ("normal", "<f4", (3,)), ("vertices", "<f4", (3, 3)), ("attribute", "<u2"),
    ]), offset=84, count=count)
    require(np.isfinite(records["normal"]).all(), "Nonfinite STL normal")
    result = validate_mesh(records["vertices"].reshape(-1, 3), np.arange(count * 3).reshape(-1, 3),
                           reference, weld=True)
    return {**result, "binary": True, "bytes": len(raw), "declared_triangles": count}


def validate_3mf(path: Path, references: dict[str, dict]) -> dict:
    import numpy as np

    with zipfile.ZipFile(path) as archive:
        require(len(archive.namelist()) == len(set(archive.namelist())), "Duplicate ZIP member")
        require(archive.testzip() is None, "3MF ZIP CRC failure")
        models = [n for n in archive.namelist() if n.lower().endswith(".model")]
        require(models == ["3D/3dmodel.model"], "Unknown/multiple 3MF model documents")
        xml = archive.read(models[0])
    try:
        root = ET.fromstring(xml, forbid_dtd=True, forbid_entities=True, forbid_external=True)
    except DefusedXmlException as exc:
        raise ValueError("3MF DTD/entities/external references forbidden") from exc
    require(root.tag == f"{{{CORE_NS}}}model" and root.get("unit") == "millimeter", "3MF units/namespace invalid")
    objects = root.findall("m:resources/m:object", NS)
    require(len(objects) == 8 and set(references) == set(PLASTICS), "3MF requires eight plastic meshes")
    names = [o.get("name") for o in objects]
    require(len(set(names)) == 8 and set(names) == set(references), "3MF missing/duplicate/wrong object names")
    ids = [o.get("id", "") for o in objects]
    require(len(set(ids)) == 8 and all(i.isdecimal() and int(i) > 0 for i in ids), "Invalid 3MF object IDs")
    build = root.findall("m:build/m:item", NS)
    require(len(build) == 8 and sorted(i.get("objectid", "") for i in build) == sorted(ids),
            "3MF build must contain each named mesh exactly once")
    results = {}
    for obj in objects:
        name = str(obj.get("name"))
        require(obj.get("type", "model") == "model" and obj.find("m:components", NS) is None,
                "Unsupported 3MF component/non-model object")
        meshes = obj.findall("m:mesh", NS)
        require(len(meshes) == 1, "3MF object must have exactly one mesh")
        v = np.array([[float(a.attrib[k]) for k in ("x", "y", "z")]
                      for a in meshes[0].findall("m:vertices/m:vertex", NS)], dtype=float)
        f = np.array([[int(a.attrib[k]) for k in ("v1", "v2", "v3")]
                      for a in meshes[0].findall("m:triangles/m:triangle", NS)], dtype=np.int64)
        item = next(i for i in build if i.get("objectid") == obj.get("id"))
        require(item.get("printable", "1") in ("1", "true"), "Nonprintable 3MF build item")
        transform = [float(x) for x in item.get("transform", "1 0 0 0 1 0 0 0 1 0 0 0").split()]
        require(len(transform) == 12 and all(math.isfinite(x) for x in transform), "Invalid 3MF build transform")
        matrix = np.array(transform).reshape(4, 3)
        rotation = matrix[:3]
        require(np.allclose(rotation.T @ rotation, np.eye(3), atol=1e-8, rtol=0)
                and abs(np.linalg.det(rotation) - 1) <= 1e-8, "3MF build transform is not rigid/right-handed")
        require(v.ndim == 2 and v.shape[1] == 3, "Invalid 3MF vertices")
        try:
            results[name] = {**validate_mesh(v @ rotation + matrix[3], f, references[name]),
                             "build_transform": transform}
        except ValueError as exc:
            results[name] = dict(status="FAIL", error=str(exc), build_transform=transform)
    status = "PASS" if all(r["status"] == "PASS" for r in results.values()) else "FAIL"
    return dict(status=status, zip_crc="PASS", unit="millimeter", mesh_objects=len(results), bodies=results)


def staging_paths(source: Path, summary: Path, output: Path, evidence: Path) -> tuple[Path, Path, Path, Path]:
    source, summary, output, evidence = (p.resolve() for p in (source, summary, output, evidence))
    require(source.is_file() and source.suffix.lower() == ".sc" and summary.is_file(), "Need existing .sc input and summary JSON")
    require(not output.exists() and not evidence.exists(), "Output and evidence directories must both be NEW")
    require(not (output == evidence or output in evidence.parents or evidence in output.parents),
            "Output and evidence directories must not overlap")
    require(all(root not in file.parents and root != file for root in (output, evidence) for file in (source, summary)),
            "Staging must not contain an input")
    return source, summary, output, evidence


def checked_client(path: Path) -> SolidCraftMCPClient:
    return SolidCraftMCPClient(headless=True, in_file=str(path), allow_path="E:/", param_check="strict")


def inspect_input(client: SolidCraftMCPClient, evidence: Path, prefix: str) -> dict:
    for skill, file in (("solidcraft-modeling", "SKILL.md"),
                        ("solidcraft-checking", "reference/check-loop.md")):
        ref = client.skill_reference(skill, file)
        write_json(evidence / f"{prefix}_{skill}_reference.json", ref)
    design = client.inspect_design(measure=False, sketches=False)
    write_json(evidence / f"{prefix}_design.json", design)
    require(isinstance(design.get("timeline"), list), "Unknown timeline status")
    require(not any(f.get("error") for f in design["timeline"]), "Failing input/import features")
    return design


def export_check(reply: dict) -> dict:
    require(isinstance(reply, dict) and not any(reply.get(k) for k in ("error", "failed")), "Export failed")
    warnings = reply.get("warnings", [])
    require(isinstance(warnings, list) and all(isinstance(w, str) for w in warnings), "Unknown export warnings")
    count = reply.get("warning_count", len(warnings))
    require(type(count) is int and count >= 0, "Unknown export warning count")
    return dict(status="WARNINGS" if warnings or count else "PASS", warnings=warnings, warning_count=count)


def validate_exports(output: Path, evidence: Path, reference: dict[str, dict],
                     print_refs: dict[str, dict], export_checks: dict[str, dict]) -> dict:
    """Check every staged file even when another file or the exporter warned.

    Also usable read-only on an interrupted run's outputs: it writes only numeric
    evidence, never re-exports, repairs geometry, or clears an exporter warning.
    """
    files: dict[str, dict[str, Any]] = {}
    for relative, _ in EXPORTS:
        path = output / relative
        try:
            if path.suffix == ".step":
                count = step_solid_count(path)
                print(f"Reimporting {relative}; expect {27 if 'assembly' in path.name else 1} closed solids.", flush=True)
                with checked_client(path) as client:
                    inspect_input(client, evidence, path.name)
                    report = client.measure()
                    write_json(evidence / f"{path.name}_measure.json", report)
                    ref = reference if "assembly" in path.name else {"lower_chassis": reference["lower_chassis"]}
                    result = compare_step(report, ref, count)
            elif path.suffix == ".stl":
                result = validate_stl(path, print_refs["lower_chassis"])
            else:
                result = validate_3mf(path, print_refs)
        except Exception as exc:
            result = dict(status="FAIL", error=f"{type(exc).__name__}: {exc}")
        write_json(evidence / f"{path.name}_validation.json", result)
        check = export_checks.get(relative, {"status": "UNKNOWN"})
        passed = result["status"] == "PASS" and check["status"] == "PASS"
        files[relative] = dict(status="PASS" if passed else "FAIL", export_check=check, validation=result)
        if path.is_file():
            files[relative].update(sha256=sha256(path), bytes=path.stat().st_size)
    return files


def run(source: Path, summary_path: Path, output: Path, evidence: Path) -> dict:
    source, summary_path, output, evidence = staging_paths(source, summary_path, output, evidence)
    evidence.mkdir(parents=True)
    original_hash = sha256(source)
    manifest: dict[str, Any] = dict(
        status="RUNNING", input=str(source), input_sha256=original_hash,
        validation_summary=str(summary_path), summary_sha256=sha256(summary_path), output_dir=str(output),
        files={}, checks={"correction_summary": "NOT_RUN", "interference": "NOT_RUN",
                          "input_unchanged": "NOT_RUN"},
        print_readiness="NOT_TESTED; saved print faces preserved, including below-bed geometry",
    )
    write_json(evidence / "manifest.json", manifest)
    try:
        summary = json.loads(summary_path.read_text(encoding="utf-8"))
        write_json(evidence / "correction_summary.json", summary)
        validate_summary(summary, original_hash)
        manifest["checks"]["correction_summary"] = "PASS"
        plan = dict(
            assembly_solids=27, chassis_solids=1, plastic_meshes=list(PLASTICS),
            support_top_z_mm=4.965, pilot_count=4, pilot_diameter_mm=1.75, pilot_depth_mm=2.8,
            interference=dict(checked=27, count=0, exclusions=0, unchecked=0, skipped=0),
            step_bbox_tolerance_mm=STEP_BBOX_MM, step_volume_relative_tolerance=STEP_VOLUME_REL,
            mesh_quality="standard", mesh_bbox_tolerance_mm="2 * input bbox diagonal * 2e-4 + 2e-5",
            mesh_volume_relative_tolerance=MESH_VOLUME_REL, mesh_degenerate_triangles=0,
            mesh_watertight=True, binary_stl_bytes="84 + 50 * triangle_count",
            print_transform="face normal to -Z; center of mass over XY origin; face plane Z=0",
            regeneration="NOT_RUN; correction summary binds input; exporter makes no edits",
        )
        write_json(evidence / "check_plan.json", plan)
        # Resolve validation dependencies BEFORE any CAD export; never install implicitly.
        import numpy  # noqa: F401
        import trimesh

        manifest["trimesh_version"] = trimesh.__version__
        export_checks = {}
        print("Measuring staged input and resolving saved print planes; no model edits or saves.", flush=True)
        with checked_client(source) as client:
            design = inspect_input(client, evidence, "input")
            measured = client.measure()
            write_json(evidence / "input_measure.json", measured)
            reference = measurements(measured, 27)
            require({b["name"] for b in design["bodies"]} == set(reference), "Design/measurement body scope mismatch")
            require(set(PLASTICS) <= reference.keys(), "Input plastic bodies missing")
            tags = client.call_command("body.print_faces", {"bodies": list(PLASTICS)})
            write_json(evidence / "print_faces.json", tags)
            require(tags.get("all_set") is True and len(tags.get("bodies", [])) == 8, "Print faces not all set")
            require({t["body"] for t in tags["bodies"]} == set(PLASTICS), "Print-face scope mismatch")
            print_refs = {}
            for tag in tags["bodies"]:
                require(tag.get("status") == "set" and tag.get("face"), "Unknown print face")
                body = tag["body"]
                topology = client.body_topology(body)
                write_json(evidence / f"print_topology_{body}.json", topology)
                print_refs[body] = print_reference(reference[body], tag["face"], topology)
            write_json(evidence / "print_transform_checks.json", print_refs)
            print("Checking ALL 27 bodies for interference with NO exclusions; must complete with zero overlaps.", flush=True)
            interference = client.call_command("inspect.interference", {
                "exclude_pairs": [], "skip_within": None, "ignore_thread_engagement": False, "budget_s": 240,
            })
            write_json(evidence / "interference_all.json", interference)
            validate_interference(interference)
            manifest["checks"]["interference"] = "PASS"
            require(sha256(source) == original_hash, "Input changed before export")
            output.mkdir(parents=True)
            for relative, options in EXPORTS:
                destination = output / relative
                destination.parent.mkdir(exist_ok=True)
                print(f"Exporting only {relative} to staging.", flush=True)
                reply = client.call_command("file.export", {
                    "path": str(destination), **options, "overwrite": False,
                })
                write_json(evidence / f"{destination.name}_export.json", reply)
                export_checks[relative] = export_check(reply)
                require(destination.is_file() and destination.stat().st_size > 0, f"Missing/empty export: {relative}")
        manifest["files"] = validate_exports(output, evidence, reference, print_refs, export_checks)
        failed = [name for name, entry in manifest["files"].items() if entry["status"] != "PASS"]
        require(not failed, f"Export validation failed: {failed}; see per-file validation reports")
        manifest["status"] = "PASS"
    except Exception as exc:
        manifest["status"] = "FAIL"
        manifest["error"] = f"{type(exc).__name__}: {exc}"
        raise
    finally:
        unchanged = source.is_file() and sha256(source) == original_hash
        manifest["checks"]["input_unchanged"] = "PASS" if unchanged else "FAIL"
        summary_unchanged = summary_path.is_file() and sha256(summary_path) == manifest["summary_sha256"]
        manifest["checks"]["summary_unchanged"] = "PASS" if summary_unchanged else "FAIL"
        if not unchanged or not summary_unchanged:
            manifest["status"] = "FAIL"
        for relative, _ in EXPORTS:
            path = output / relative
            entry = manifest["files"].setdefault(relative, {"status": "NOT_VALIDATED"})
            if path.is_file():
                current_hash = sha256(path)
                if entry.get("sha256", current_hash) != current_hash:
                    entry["status"] = "FAIL_CHANGED_AFTER_VALIDATION"
                    manifest["status"] = "FAIL"
                entry.update(sha256=current_hash, bytes=path.stat().st_size)
            elif entry["status"] == "PASS":
                entry["status"] = "FAIL_MISSING_AFTER_VALIDATION"
                manifest["status"] = "FAIL"
        write_json(evidence / "manifest.json", manifest)
    require(manifest["status"] == "PASS", "Input, summary or exports changed; see manifest.json")
    return manifest


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--input", type=Path, required=True)
    parser.add_argument("--output-dir", type=Path, required=True)
    parser.add_argument("--evidence", type=Path, required=True)
    parser.add_argument("--validation-summary", type=Path, required=True)
    args = parser.parse_args()
    try:
        result = run(args.input, args.validation_summary, args.output_dir, args.evidence)
    except Exception as exc:
        print(f"EXPORT NOT APPROVED: {exc}", file=sys.stderr)
        return 1
    print(f"{result['status']}: four staged exports checked; nothing promoted or saved as .sc.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
