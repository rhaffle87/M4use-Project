# SPDX-License-Identifier: MIT
"""Run reproducible bounded builds and retain every command/exit/output in evidence/."""
import argparse
import json
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "evidence"


def crc16_ccitt(data: bytes) -> int:
    crc = 0xFFFF
    for byte in data:
        crc ^= byte << 8
        for _ in range(8):
            if crc & 0x8000:
                crc = ((crc << 1) ^ 0x1021) & 0xFFFF
            else:
                crc = (crc << 1) & 0xFFFF
    return crc


def generate_mock_srom_header(dest: Path) -> Path:
    """Create a synthetic, non-proprietary header inside build/ for compile-path coverage."""
    dest.parent.mkdir(parents=True, exist_ok=True)
    payload = bytes(((i * 37 + 0x5A) & 0xFF) for i in range(64))
    crc = crc16_ccitt(payload)
    rows = []
    for i in range(0, len(payload), 16):
        rows.append("    " + ", ".join(f"0x{b:02X}u" for b in payload[i : i + 16]))
    content = "\n".join(
        [
            "/* SYNTHETIC COMPILE-TEST MOCK ONLY — NOT A PIXART SROM — NEVER FLASH */",
            "#ifndef MOUSE_MOCK_SROM_H",
            "#define MOUSE_MOCK_SROM_H",
            "#include <stddef.h>",
            "#include <stdint.h>",
            "static const uint8_t pmw_mock_srom_data[] = {",
            ",\n".join(rows),
            "};",
            "#define PMW_SROM_DATA pmw_mock_srom_data",
            "#define PMW_SROM_LENGTH (sizeof(pmw_mock_srom_data))",
            "#define PMW_SROM_EXPECTED_ID 0x04u",
            f"#define PMW_SROM_EXPECTED_CRC16 0x{crc:04X}u",
            "#endif",
            "",
        ]
    )
    dest.write_text(content, encoding="utf-8")
    return dest


def run(name, command, expected=0, diagnostic=None):
    print(f"RUN {name}: {subprocess.list2cmdline(command)}", flush=True)
    result = subprocess.run(
        command,
        cwd=ROOT,
        capture_output=True,
        text=True,
        encoding="utf-8",
        errors="replace",
        timeout=240,
        check=False,
    )
    record = {
        "command": command,
        "cwd": str(ROOT),
        "exit": result.returncode,
        "expected_exit": expected,
        "expected_diagnostic": diagnostic,
        "stdout": result.stdout,
        "stderr": result.stderr,
    }
    (OUT / f"{name}.json").write_text(json.dumps(record, indent=2) + "\n", encoding="utf-8")
    print(result.stdout, end="")
    print(result.stderr, end="", file=sys.stderr)
    if result.returncode != expected:
        raise SystemExit(f"FAILED {name}: exit {result.returncode}, wanted {expected}")
    if diagnostic and diagnostic not in result.stdout + result.stderr:
        raise SystemExit(f"FAILED {name}: expected diagnostic not found: {diagnostic}")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("mode", choices=("host", "target", "gates", "analysis"))
    parser.add_argument("--sdk", type=Path)
    parser.add_argument("--toolchain", type=Path)
    parser.add_argument("--host-bin", type=Path)
    args = parser.parse_args()
    OUT.mkdir(exist_ok=True)
    host_options = ["-DMOUSE_HOST_TESTS=ON", "-DCMAKE_BUILD_TYPE=Debug"]
    if args.host_bin:
        host_options += [
            f"-DCMAKE_C_COMPILER={(args.host_bin / 'gcc.exe').as_posix()}",
            f"-DCMAKE_CXX_COMPILER={(args.host_bin / 'g++.exe').as_posix()}",
        ]
    target_options = [
        f"-DPICO_SDK_PATH={args.sdk}",
        f"-DPICO_TOOLCHAIN_PATH={args.toolchain}",
        "-DPICO_NO_PICOTOOL=ON",
        "-DCMAKE_BUILD_TYPE=Release",
    ]
    if args.mode == "host":
        run("host_configure", ["cmake", "-S", ".", "-B", "build/host", "-G", "Ninja", *host_options])
        run("host_build", ["cmake", "--build", "build/host", "--clean-first", "--parallel", "4"])
        run("host_tests", ["ctest", "--test-dir", "build/host", "--output-on-failure", "-V"])
    elif args.mode == "target":
        if not args.sdk or not args.toolchain:
            parser.error("target requires --sdk and --toolchain")
        mock_header = generate_mock_srom_header(ROOT / "build" / "mock_srom" / "mock_srom.h")
        for variant in ("rp2040", "rp2040_probe", "rp2040_mock_srom"):
            options = [
                "-DMOUSE_DEVELOPMENT_USB_IDS=ON",
                "-DMOUSE_USB_VID=",
                "-DMOUSE_USB_PID=",
                "-DMOUSE_WHEEL_TRANSITIONS=4",
                "-DMOUSE_WHEEL_DIRECTION=1",
                "-DMOUSE_AXIS_SIGN_X=1",
                "-DMOUSE_AXIS_SIGN_Y=-1",
                "-DMOUSE_AXIS_SWAP_XY=OFF",
                "-DMOUSE_PMW_LOD_CONFIG=0x02",
            ]
            if variant == "rp2040_probe":
                # Compile-only gate coverage, NEVER an electrical review or permission to flash.
                options += [
                    "-DMOUSE_ENABLE_PMW_PROBE=ON",
                    "-DMOUSE_SENSOR_CIRCUIT_REVIEWED=ON",
                    "-DMOUSE_EXTERNAL_SROM_HEADER=",
                ]
            elif variant == "rp2040_mock_srom":
                # Synthetic mock SROM compile-path check ONLY; NEVER flash.
                options += [
                    "-DMOUSE_ENABLE_PMW_PROBE=ON",
                    "-DMOUSE_SENSOR_CIRCUIT_REVIEWED=ON",
                    f"-DMOUSE_EXTERNAL_SROM_HEADER={mock_header.as_posix()}",
                ]
            else:
                options += [
                    "-DMOUSE_ENABLE_PMW_PROBE=OFF",
                    "-DMOUSE_SENSOR_CIRCUIT_REVIEWED=OFF",
                    "-DMOUSE_EXTERNAL_SROM_HEADER=",
                ]
            run(
                f"{variant}_configure",
                ["cmake", "-S", ".", "-B", f"build/{variant}", "-G", "Ninja", *target_options, *options],
            )
            run(
                f"{variant}_build",
                ["cmake", "--build", f"build/{variant}", "--clean-first", "--parallel", "4"],
            )
            run(
                f"{variant}_size",
                [str(args.toolchain / "bin/arm-none-eabi-size.exe"), f"build/{variant}/mouse_v1.elf"],
            )
            objdump = str(args.toolchain / "bin/arm-none-eabi-objdump.exe")
            run(
                f"{variant}_boot2_disassembly",
                [objdump, "-d", f"build/{variant}/pico-sdk/src/rp2040/boot_stage2/bs2_default.elf"],
                diagnostic="03000218",
            )
            run(
                f"{variant}_clock_disassembly",
                [objdump, "-d", "--disassemble=runtime_init_clocks", f"build/{variant}/mouse_v1.elf"],
                diagnostic="<runtime_init_clocks>",
            )
    elif args.mode == "gates":
        if not args.sdk or not args.toolchain:
            parser.error("gates requires --sdk and --toolchain")
        for name, flags, diagnostic in (
            ("missing_usb_identity", [], "Supply MOUSE_USB_VID"),
            (
                "probe_without_review",
                ["-DMOUSE_DEVELOPMENT_USB_IDS=ON", "-DMOUSE_ENABLE_PMW_PROBE=ON"],
                "Sensor probe requires MOUSE_SENSOR_CIRCUIT_REVIEWED",
            ),
            (
                "bad_wheel_setting",
                ["-DMOUSE_DEVELOPMENT_USB_IDS=ON", "-DMOUSE_WHEEL_TRANSITIONS=3"],
                "Invalid wheel calibration",
            ),
            (
                "reserved_usb_identity",
                ["-DMOUSE_USB_VID=0x0000", "-DMOUSE_USB_PID=0x0001"],
                "MOUSE_USB_VID is reserved/invalid",
            ),
        ):
            run(
                f"gate_{name}",
                [
                    "cmake",
                    "-S",
                    ".",
                    "-B",
                    f"build/gate_{name}",
                    "-G",
                    "Ninja",
                    *target_options,
                    "-DMOUSE_DEVELOPMENT_USB_IDS=OFF",
                    "-DMOUSE_USB_VID=",
                    "-DMOUSE_USB_PID=",
                    "-DMOUSE_ENABLE_PMW_PROBE=OFF",
                    "-DMOUSE_SENSOR_CIRCUIT_REVIEWED=OFF",
                    "-DMOUSE_EXTERNAL_SROM_HEADER=",
                    "-DMOUSE_WHEEL_TRANSITIONS=4",
                    "-DMOUSE_WHEEL_DIRECTION=1",
                    *flags,
                ],
                expected=1,
                diagnostic=diagnostic,
            )
    else:
        compiler = str(args.host_bin / "gcc.exe") if args.host_bin else "gcc"
        for source in ("src/mouse_core.c", "src/pmw3360.c", "tests/test_logic.c"):
            run(
                "analyzer_" + Path(source).stem,
                [
                    compiler,
                    "-std=c11",
                    "-Wall",
                    "-Wextra",
                    "-Werror",
                    "-Wpedantic",
                    "-Wconversion",
                    "-Wshadow",
                    "-fanalyzer",
                    "-I",
                    "include",
                    "-c",
                    source,
                    "-o",
                    f"build/host/analyzer_{Path(source).stem}.o",
                ],
            )


if __name__ == "__main__":
    main()
