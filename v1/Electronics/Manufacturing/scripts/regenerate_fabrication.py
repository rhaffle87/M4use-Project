#!/usr/bin/env python3
"""Regenerate and verify fabrication outputs from the current KiCad PCB sources.

Run with the system Python (only the standard library is required):
    py Electronics/Manufacturing/scripts/regenerate_fabrication.py

KiCad must be installed at C:\\Program Files\\KiCad\\10.0\\bin. Existing PCB and
STEP sources are hashed before and after the run. Outputs are staged first and
published only after every export and ZIP passes validation. This is a file
generation check, not physical or manufacturer validation.
"""

from __future__ import annotations

import argparse
import csv
import hashlib
import json
import os
from pathlib import Path, PurePosixPath
import shutil
import subprocess
import sys
import tempfile
import zipfile

SCRIPT_DIR = Path(__file__).resolve().parent
ELECTRONICS_DIR = SCRIPT_DIR.parent.parent
PROJECT_DIR = ELECTRONICS_DIR.parent
MANUFACTURING_DIR = ELECTRONICS_DIR / "Manufacturing"
VALIDATION_DIR = ELECTRONICS_DIR / "Validation"
KICAD_CLI = Path(r"C:\Program Files\KiCad\10.0\bin\kicad-cli.exe")
TEMP_DIR = Path(r"E:\Temp\opencode")

BOARDS = (
    {
        "tag": "mouse_pcb",
        "source": ELECTRONICS_DIR / "KiCad/mouse_electronics.kicad_pcb",
        "source_name": "mouse_electronics",
        "layers": (
            "F.Cu", "In1.Cu", "In2.Cu", "B.Cu", "F.Paste", "B.Paste",
            "F.SilkS", "B.SilkS", "F.Mask", "B.Mask", "Edge.Cuts",
        ),
        "gerber_extensions": {
            "F.Cu": "gtl", "In1.Cu": "g1", "In2.Cu": "g2", "B.Cu": "gbl",
            "F.Paste": "gtp", "B.Paste": "gbp", "F.SilkS": "gto",
            "B.SilkS": "gbo", "F.Mask": "gts", "B.Mask": "gbs",
            "Edge.Cuts": "gm1",
        },
        "drill_layers": "1,4",
        "drc_report": VALIDATION_DIR / "drc_report_recheck_main.json",
    },
    {
        "tag": "mouse_side_pcb",
        "source": ELECTRONICS_DIR / "KiCad/side_pcb/mouse_side_pcb.kicad_pcb",
        "source_name": "mouse_side_pcb",
        "layers": (
            "F.Cu", "B.Cu", "F.Paste", "B.Paste", "F.SilkS", "B.SilkS",
            "F.Mask", "B.Mask", "Edge.Cuts",
        ),
        "gerber_extensions": {
            "F.Cu": "gtl", "B.Cu": "gbl", "F.Paste": "gtp", "B.Paste": "gbp",
            "F.SilkS": "gto", "B.SilkS": "gbo", "F.Mask": "gts",
            "B.Mask": "gbs", "Edge.Cuts": "gm1",
        },
        "drill_layers": "1,2",
        "drc_report": VALIDATION_DIR / "side_pcb_drc_report_recheck.json",
    },
)

PROTECTED_RELATIVE_PATHS = (
    "Electronics/KiCad/mouse_electronics.kicad_pcb",
    "Electronics/KiCad/side_pcb/mouse_side_pcb.kicad_pcb",
    "Electronics/Manufacturing/STEP/mouse_pcb.step",
    "Electronics/Manufacturing/STEP/mouse_side_pcb.step",
    "Electronics/Manufacturing/STEP/pcb_component_manifest.json",
)
EXPECTED_IGNORED_CHECKS = {
    "missing_courtyard",
    "track_not_centered_on_via",
    "tuning_profile_track_geometries",
    "footprint_filters_mismatch",
    "footprint_type_mismatch",
}


def sha256(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as stream:
        for chunk in iter(lambda: stream.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def protected_hashes() -> dict[str, str]:
    return {
        relative_path: sha256(PROJECT_DIR / PurePosixPath(relative_path))
        for relative_path in PROTECTED_RELATIVE_PATHS
    }


def require(condition: bool, message: str) -> None:
    if not condition:
        raise RuntimeError(message)


def run(command: list[str]) -> None:
    printable = subprocess.list2cmdline(command)
    print(f"$ {printable}", flush=True)
    result = subprocess.run(command, cwd=PROJECT_DIR, text=True, capture_output=True)
    if result.stdout:
        print(result.stdout.rstrip(), flush=True)
    if result.stderr:
        print(result.stderr.rstrip(), file=sys.stderr, flush=True)
    require(result.returncode == 0, f"Command failed ({result.returncode}): {printable}")


def validate_drc(board: dict) -> None:
    report_path = board["drc_report"]
    require(report_path.is_file(), f"Missing DRC report: {report_path}")
    report = json.loads(report_path.read_text(encoding="utf-8"))
    require(report.get("kicad_version") == "10.0.9", f"Wrong KiCad DRC version: {report_path}")
    require(report.get("source") == board["source"].name, f"DRC source mismatch: {report_path}")
    require(report.get("violations") == [], f"DRC violations present: {report_path}")
    require(report.get("unconnected_items") == [], f"DRC unconnected items present: {report_path}")
    ignored = report.get("ignored_checks", [])
    require({item.get("key") for item in ignored} == EXPECTED_IGNORED_CHECKS,
            f"Ignored-check list differs from the verified reports: {report_path}")
    print(f"DRC OK: {report_path.relative_to(PROJECT_DIR)} "
          f"(0 violations, 0 unconnected, {len(ignored)} ignored checks)")


def export_gerbers(board: dict, output_dir: Path) -> None:
    layers = ",".join(board["layers"])
    run([
        str(KICAD_CLI), "pcb", "export", "gerbers",
        "--output", str(output_dir), "--layers", layers,
        "--subtract-soldermask", "--use-drill-file-origin", str(board["source"]),
    ])


def export_drills(board: dict, drill_dir: Path) -> None:
    run([
        str(KICAD_CLI), "pcb", "export", "drill",
        "--output", str(drill_dir), "--format", "excellon",
        "--excellon-units", "mm", "--excellon-separate-th",
        "--generate-map", "--map-format", "pdf", "--drill-origin", "plot",
        str(board["source"]),
    ])


def export_positions(board: dict, assembly_dir: Path) -> None:
    output = assembly_dir / f"{board['tag']}_cpl.csv"
    run([
        str(KICAD_CLI), "pcb", "export", "pos", "--output", str(output),
        "--format", "csv", "--units", "mm", "--side", "both",
        "--use-drill-file-origin", str(board["source"]),
    ])


def export_assembly(board: dict, assembly_dir: Path) -> None:
    for side, layers in (
        ("top", "F.Fab,F.SilkS,Edge.Cuts"),
        ("bottom", "B.Fab,B.SilkS,Edge.Cuts"),
    ):
        output = assembly_dir / f"{board['tag']}_assembly_{side}.pdf"
        command = [
            str(KICAD_CLI), "pcb", "export", "pdf", "--output", str(output),
            "--layers", layers, "--mode-single",
        ]
        if side == "bottom":
            command.append("--mirror")
        command.append(str(board["source"]))
        run(command)


def export_stats(board: dict, destination: Path) -> None:
    run([
        str(KICAD_CLI), "pcb", "export", "stats", "--format", "report",
        "--units", "mm", "--output", str(destination), str(board["source"]),
    ])


def drill_hits(path: Path, function: str, layers: str) -> int:
    lines = path.read_text(encoding="utf-8").splitlines()
    require(lines and lines[0] == "M48", f"Not an Excellon file: {path}")
    require(any(line.startswith(f"; #@! TF.FileFunction,") and function in line
                and layers in line for line in lines), f"Wrong drill function: {path}")
    hits = sum(line.startswith(("X", "Y")) for line in lines)
    require(hits > 0, f"No drill hits: {path}")
    require(lines[-1] == "M30", f"Missing Excellon end marker: {path}")
    return hits


def validate_outputs(board: dict, gerber_dir: Path, drill_dir: Path,
                     assembly_dir: Path, stats_path: Path, archive_path: Path | None = None
                     ) -> tuple[int, int, int]:
    tag = board["tag"]
    source_name = board["source_name"]
    gerber_names = {
        f"{source_name}-{layer.replace('.', '_').replace('SilkS', 'Silkscreen')}.{extension}"
        for layer, extension in board["gerber_extensions"].items()
    }
    drill_names = {f"{source_name}-PTH.drl", f"{source_name}-NPTH.drl"}
    job_name = f"{source_name}-job.gbrjob"
    archive_names = gerber_names | drill_names | {job_name}

    actual_gerbers = {path.name for path in gerber_dir.iterdir() if path.is_file()}
    require(actual_gerbers == archive_names, (
        f"Gerber directory membership mismatch for {tag}: "
        f"missing={sorted(archive_names - actual_gerbers)}, "
        f"unexpected={sorted(actual_gerbers - archive_names)}"
    ))
    actual_drills = {path.name for path in drill_dir.iterdir() if path.is_file()}
    expected_drills = drill_names | {
        f"{source_name}-PTH-drl_map.pdf", f"{source_name}-NPTH-drl_map.pdf"
    }
    require(actual_drills == expected_drills,
            f"Drill directory membership mismatch for {tag}: {sorted(actual_drills)}")

    for path in gerber_dir.iterdir():
        require(path.stat().st_size > 0, f"Empty output: {path}")
        if path.suffix == ".gbrjob":
            job = json.loads(path.read_text(encoding="utf-8-sig"))
            require(job.get("Header", {}).get("GenerationSoftware", {}).get("Version") == "10.0.9",
                    f"Wrong job-file generator: {path}")
        elif path.suffix != ".drl":
            data = path.read_bytes()
            require(data.startswith(b"%TF.GenerationSoftware,KiCad,Pcbnew,10.0.9*%"),
                    f"Not a KiCad 10 Gerber file: {path}")
            require(b"%FSLAX" in data and b"%MOMM*%" in data and b"G04 APERTURE LIST*" in data,
                    f"Incomplete Gerber header: {path}")
    for path in drill_dir.iterdir():
        require(path.stat().st_size > 0, f"Empty output: {path}")

    pth_hits = drill_hits(drill_dir / f"{source_name}-PTH.drl", "Plated", board["drill_layers"])
    npth_hits = drill_hits(drill_dir / f"{source_name}-NPTH.drl", "NonPlated", board["drill_layers"])
    for filename in drill_names:
        require(hashlib.sha256((drill_dir / filename).read_bytes()).digest() ==
                hashlib.sha256((gerber_dir / filename).read_bytes()).digest(),
                f"Drill copy differs between Drill and Gerber: {filename}")

    with (assembly_dir / f"{tag}_cpl.csv").open(newline="", encoding="utf-8-sig") as stream:
        reader = csv.DictReader(stream)
        require(reader.fieldnames == ["Ref", "Val", "Package", "PosX", "PosY", "Rot", "Side"],
                f"Unexpected CPL columns: {reader.fieldnames}")
        positions = list(reader)
    require(positions, f"Empty CPL: {tag}")
    require({row["Side"] for row in positions} <= {"top", "bottom"}, f"Invalid CPL side: {tag}")
    for row in positions:
        for field in ("PosX", "PosY", "Rot"):
            float(row[field])

    pdf_paths = [assembly_dir / f"{tag}_assembly_{side}.pdf" for side in ("top", "bottom")]
    pdf_paths.extend(drill_dir.glob("*_drl_map.pdf"))
    for path in pdf_paths:
        data = path.read_bytes()
        require(data.startswith(b"%PDF-") and b"%%EOF" in data[-1024:],
                f"Invalid PDF structure: {path}")
    require(stats_path.read_text(encoding="utf-8-sig").startswith("PCB statistics report"),
            f"Invalid statistics report: {stats_path}")

    if archive_path is None:
        archive_path = MANUFACTURING_DIR / "Gerber" / f"{tag}_jlcpcb_gerbers.zip"
    with zipfile.ZipFile(archive_path) as archive:
        names = archive.namelist()
        require(len(names) == len(set(names)), f"Duplicate ZIP members: {archive_path}")
        require(set(names) == archive_names, (
            f"ZIP membership mismatch for {tag}: missing={sorted(archive_names - set(names))}, "
            f"unexpected={sorted(set(names) - archive_names)}"
        ))
        require(archive.testzip() is None, f"ZIP CRC failure: {archive_path}")
        for name in names:
            require(archive.read(name) == (gerber_dir / name).read_bytes(),
                    f"ZIP content differs from staged output: {name}")
    print(f"Verified {tag}: {len(gerber_names)} Gerbers, 1 job, 2 drill copies, "
          f"PTH hits={pth_hits}, NPTH hits={npth_hits}, CPL rows={len(positions)}, "
          f"ZIP entries={len(archive_names)}, CRC=OK")
    return len(gerber_names), pth_hits, npth_hits


def publish(staging: Path) -> None:
    """Replace only the directories/files authorized by the fabrication request."""
    for board in BOARDS:
        tag = board["tag"]
        for relative_dir in ("Gerber", "Drill"):
            source = staging / relative_dir / tag
            destination = MANUFACTURING_DIR / relative_dir / tag
            destination.parent.mkdir(parents=True, exist_ok=True)
            if destination.exists():
                shutil.rmtree(destination)
            shutil.copytree(source, destination)

        source_archive = staging / "Gerber" / f"{tag}_jlcpcb_gerbers.zip"
        destination_archive = MANUFACTURING_DIR / "Gerber" / source_archive.name
        shutil.copy2(source_archive, destination_archive)

        for suffix in ("cpl.csv", "assembly_top.pdf", "assembly_bottom.pdf"):
            shutil.copy2(staging / "Assembly" / f"{tag}_{suffix}",
                         MANUFACTURING_DIR / "Assembly" / f"{tag}_{suffix}")
        shutil.copy2(staging / "Validation" / f"{tag}_board_stats.txt",
                     VALIDATION_DIR / f"{tag}_board_stats.txt")


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--verify-only", action="store_true",
                        help="Validate current outputs without regenerating them.")
    args = parser.parse_args()

    require(KICAD_CLI.is_file(), f"KiCad CLI not found: {KICAD_CLI}")
    version = subprocess.run([str(KICAD_CLI), "version"], text=True, capture_output=True)
    require(version.returncode == 0 and version.stdout.strip() == "10.0.9",
            f"Unexpected KiCad version: {version.stdout.strip()} {version.stderr.strip()}")
    print(f"KiCad CLI: {KICAD_CLI} ({version.stdout.strip()})")

    before = protected_hashes()
    for board in BOARDS:
        require(board["source"].is_file(), f"Missing PCB source: {board['source']}")
        validate_drc(board)

    if args.verify_only:
        for board in BOARDS:
            validate_outputs(board, MANUFACTURING_DIR / "Gerber" / board["tag"],
                             MANUFACTURING_DIR / "Drill" / board["tag"],
                             MANUFACTURING_DIR / "Assembly",
                             VALIDATION_DIR / f"{board['tag']}_board_stats.txt")
    else:
        TEMP_DIR.mkdir(parents=True, exist_ok=True)
        with tempfile.TemporaryDirectory(prefix="mouse_fab_", dir=TEMP_DIR) as temp:
            staging = Path(temp)
            for relative_dir in ("Gerber", "Drill", "Assembly", "Validation"):
                (staging / relative_dir).mkdir()
            for board in BOARDS:
                tag = board["tag"]
                gerber_dir = staging / "Gerber" / tag
                drill_dir = staging / "Drill" / tag
                assembly_dir = staging / "Assembly"
                gerber_dir.mkdir()
                drill_dir.mkdir()
                print(f"\n=== Regenerating {tag} from {board['source']} ===", flush=True)
                export_gerbers(board, gerber_dir)
                export_drills(board, drill_dir)
                for drill_name in (f"{board['source_name']}-PTH.drl",
                                   f"{board['source_name']}-NPTH.drl"):
                    shutil.copy2(drill_dir / drill_name, gerber_dir / drill_name)
                export_positions(board, assembly_dir)
                export_assembly(board, assembly_dir)
                export_stats(board, staging / "Validation" / f"{tag}_board_stats.txt")

                # Build the archive from the same staged Gerber directory. The final
                # validation step checks membership, CRC, and byte-for-byte content.
                archive_path = staging / "Gerber" / f"{tag}_jlcpcb_gerbers.zip"
                with zipfile.ZipFile(archive_path, "w", compression=zipfile.ZIP_DEFLATED) as archive:
                    for path in sorted(gerber_dir.iterdir(), key=lambda item: item.name):
                        archive.write(path, arcname=path.name)
                validate_outputs(board, gerber_dir, drill_dir, assembly_dir,
                                 staging / "Validation" / f"{tag}_board_stats.txt",
                                 archive_path=archive_path)

            publish(staging)
            print("\nPublished staged outputs to Electronics/Manufacturing and Validation.")

    for board in BOARDS:
        validate_outputs(board, MANUFACTURING_DIR / "Gerber" / board["tag"],
                         MANUFACTURING_DIR / "Drill" / board["tag"],
                         MANUFACTURING_DIR / "Assembly",
                         VALIDATION_DIR / f"{board['tag']}_board_stats.txt")
    after = protected_hashes()
    require(after == before, "A protected PCB, STEP, or manifest file changed")
    print("\nProtected-input SHA-256 hashes unchanged:")
    for relative_path, digest in after.items():
        print(f"  {digest}  {relative_path}")
    print("All regeneration and verification checks passed. No physical or manufacturer validation performed.")
    return 0


if __name__ == "__main__":
    try:
        raise SystemExit(main())
    except (RuntimeError, OSError, ValueError, zipfile.BadZipFile) as error:
        print(f"ERROR: {error}", file=sys.stderr)
        raise SystemExit(1)
