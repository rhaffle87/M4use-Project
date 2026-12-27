# SPDX-License-Identifier: MIT
"""Read-only KiCad netlist pin verification and ARM ELF/UF2 binary evidence checks."""
import argparse
import hashlib
import json
import re
import struct
import sys
import xml.etree.ElementTree as ET
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "evidence"
sys.path.insert(0, str(Path(__file__).resolve().parent))
import bin2uf2  # noqa: E402


def write(name, data):
    OUT.mkdir(exist_ok=True)
    (OUT / name).write_text(json.dumps(data, indent=2) + "\n", encoding="utf-8")


def digest(path):
    with path.open("rb") as stream:
        return hashlib.file_digest(stream, "sha256").hexdigest()


def net_nodes(path):
    tree = ET.parse(path)
    nets = {}
    for net in tree.findall(".//nets/net"):
        nodes = {(node.get("ref"), node.get("pin")) for node in net.findall("node")}
        nets[net.get("name")] = nodes
    components = {c.get("ref"): c.findtext("value") for c in tree.findall(".//components/comp")}
    return nets, components


def pins():
    main, components = net_nodes(OUT / "main.xml")
    side, _ = net_nodes(OUT / "side.xml")
    # U1 physical pins from RP2040 QFN-56 pin diagram; U5 from PixArt v1.30 p3.
    expected = [
        ("PMW_MISO", "PIN_PMW_MISO", 0, "2", ("U5", "12")),
        ("PMW_NCS", "PIN_PMW_NCS", 1, "3", ("U5", "13")),
        ("PMW_SCLK", "PIN_PMW_SCLK", 2, "4", ("U5", "10")),
        ("PMW_MOSI", "PIN_PMW_MOSI", 3, "5", ("U5", "11")),
        ("PMW_MOTION", "PIN_PMW_MOTION", 4, "6", ("U5", "9")),
        ("PMW_NRESET", "PIN_PMW_NRESET", 5, "7", ("U5", "7")),
        ("BTN_LEFT", "PIN_BTN_LEFT", 6, "8", ("SW1", "2")),
        ("BTN_RIGHT", "PIN_BTN_RIGHT", 7, "9", ("SW2", "2")),
        ("BTN_MIDDLE", "PIN_BTN_MIDDLE", 8, "11", ("SW3", "2")),
        ("BTN_BACK", "PIN_BTN_BACK", 9, "12", ("J2", "2")),
        ("BTN_FORWARD", "PIN_BTN_FORWARD", 10, "13", ("J2", "3")),
        ("BTN_DPI", "PIN_BTN_DPI", 11, "14", ("TP1", "1")),
        ("ENC_A", "PIN_ENC_A", 12, "15", ("ENC1", "A")),
        ("ENC_B", "PIN_ENC_B", 13, "16", ("ENC1", "B")),
        ("LED_STATUS", "PIN_LED_STATUS", 14, "17", ("R8", "1")),
    ]
    header = (ROOT / "include/board_pins.h").read_text(encoding="utf-8")
    results = []

    def require(net, *nodes, board=main):
        if not set(nodes).issubset(board[net]):
            raise SystemExit(f"Pin mismatch: {net} {nodes}")

    for net, name, gpio, package, peer in expected:
        require(net, ("U1", package), peer)
        if not re.search(rf"\b{name}\s*=\s*{gpio}\b", header):
            raise SystemExit(f"Header mismatch: {name}")
        results.append({"net": net, "gpio": gpio, "U1_pin": package, "peer": peer, "nodes": sorted(main[net])})
    for net in ("BTN_LEFT", "BTN_RIGHT", "BTN_MIDDLE", "BTN_BACK", "BTN_FORWARD", "BTN_DPI", "ENC_A", "ENC_B"):
        pulls = [ref for ref, pin in main[net] if ref.startswith("R") and pin == "2"]
        if len(pulls) != 1 or components[pulls[0]] != "10k":
            raise SystemExit(f"Pullup mismatch {net}")
        require("VDD3V3", (pulls[0], "1"))
    require("GND", ("SW1", "1"), ("SW2", "1"), ("SW3", "1"), ("ENC1", "C"), ("D2", "1"))
    require("LED_A", ("D2", "2"), ("R8", "2"))
    for signal, connector_pin, switch in (("BTN_BACK", "2", "SW1"), ("BTN_FORWARD", "3", "SW2")):
        matching = [net for net, nodes in side.items() if ("J1", connector_pin) in nodes]
        if len(matching) != 1:
            raise SystemExit(f"Side connector missing {signal}")
        require(matching[0], (switch, "2"), board=side)
        require("GND", (switch, "1"), ("J1", "1"), ("J1", "4"), board=side)
    require("VDD1V9", ("U5", "4"))
    require("VDD3V3", ("U5", "5"), ("U2", "8"))
    require("GND", ("U5", "8"), ("U2", "4"), ("U2", "9"))
    for net, mcu, flash in (
        ("QSPI_SCLK", "52", "6"),
        ("QSPI_SD0", "53", "5"),
        ("QSPI_SD1", "55", "2"),
        ("QSPI_SD2", "54", "3"),
        ("QSPI_SD3", "51", "7"),
        ("QSPI_SS_N", "56", "1"),
    ):
        require(net, ("U1", mcu), ("U2", flash))
    if components["U2"] != "W25Q16JVUXIQ" or components["Y1"] != "12MHz":
        raise SystemExit("Flash/crystal identity differs")
    write(
        "pin_map_check.json",
        {
            "pass": True,
            "gpio_count": len(results),
            "gpio": results,
            "flash": components["U2"],
            "crystal_value": components["Y1"],
            "main_xml_sha256": digest(OUT / "main.xml"),
            "side_xml_sha256": digest(OUT / "side.xml"),
            "limits": "Exported connectivity, not continuity/footprint/electrical qualification",
        },
    )
    print(f"PASS {len(results)} GPIO mappings, side connector/buttons, input pullups, LED polarity, sensor rails, flash nets")


def elf_symbols(path):
    data = path.read_bytes()
    if data[:7] != b"\x7fELF\x01\x01\x01" or struct.unpack_from("<H", data, 18)[0] != 40:
        raise SystemExit("Not a little-endian ARM ELF32 target")
    offset = struct.unpack_from("<I", data, 32)[0]
    entry_size, count = struct.unpack_from("<HH", data, 46)
    sections = [struct.unpack_from("<10I", data, offset + i * entry_size) for i in range(count)]
    symbols = {}
    for section in sections:
        if section[1] != 2:
            continue
        strings = sections[section[6]]
        names = data[strings[4] : strings[4] + strings[5]]
        for pos in range(section[4], section[4] + section[5], section[9]):
            name, address, size, _, _, index = struct.unpack_from("<IIIBBH", data, pos)
            if not (0 < index < len(sections)):
                continue
            label = names[name : names.find(b"\0", name)].decode("ascii")
            origin = sections[index]
            start = origin[4] + address - origin[3]
            symbols[label] = {"address": address, "size": size, "data": data[start : start + size]}
    return symbols


def binary():
    outputs = {}
    expected_report = bytes.fromhex(
        "05010902a1010901a10005091901290515002501950575018102950175038103"
        "05010930093116018026ff7f75109502810609381581257f750895018106c0c0"
    )
    for build in ("rp2040", "rp2040_probe", "rp2040_mock_srom"):
        path = ROOT / "build" / build / "mouse_v1.elf"
        bin_path = path.with_suffix(".bin")
        uf2_path = path.with_suffix(".uf2")
        syms = elf_symbols(path)
        report = syms["mouse_hid_descriptor"]["data"]
        device = syms["device"]["data"]
        config = syms["configuration"]["data"]
        if len(report) != 64 or len(device) != 18 or len(config) != 34:
            raise SystemExit(f"{build}: Descriptor length mismatch")
        if report != expected_report:
            raise SystemExit(f"{build}: Compiled report differs from the six-byte V1 report contract")
        if device[8:12] != b"\xfe\xca\x00\x40":
            raise SystemExit(f"{build}: Development USB identity mismatch")
        # Bus-powered (0x80), 200 mA (100 * 2 mA), HID Boot Mouse (Class=3, SubClass=1, Protocol=2).
        if config[7:9] != bytes([0x80, 100]) or config[14:17] != bytes([3, 1, 2]):
            raise SystemExit(f"{build}: Power/boot-mouse interface mismatch: {config[7:9].hex()} {config[14:17].hex()}")
        if config[27:] != bytes([7, 5, 0x81, 3, 8, 0, 1]):
            raise SystemExit(f"{build}: Endpoint mismatch")
        if not all(
            key in syms for key in ("tud_task_ext", "hidd_control_xfer_cb", "dcd_init", "tud_hid_set_protocol_cb")
        ):
            raise SystemExit(f"{build}: Real TinyUSB/RP2040 stack or SET_PROTOCOL callback missing")

        probe_present = "pmw_probe_step" in syms
        if probe_present != (build in ("rp2040_probe", "rp2040_mock_srom")):
            raise SystemExit(f"{build}: Default/probe binary gating mismatch")

        srom_data_syms = sorted(
            key for key in syms if "srom_data" in key.lower() or "mock_srom" in key.lower()
        )
        srom_fn_syms = sorted(key for key in syms if key in ("pmw_upload_srom", "pmw_srom_checksum"))
        burst_present = "pmw_motion_burst" in syms
        # Extract exact embedded data for non-BSS/non-code symbols cleanly; handle SROM data check.
        if build == "rp2040_mock_srom":
            if "pmw_upload_srom" not in syms or not burst_present or not srom_data_syms:
                raise SystemExit(f"{build}: Missing expected mock-SROM upload, data, or Motion_Burst symbol")
        else:
            if srom_data_syms:
                raise SystemExit(f"{build}: Unexpected embedded SROM data symbols: {srom_data_syms}")
            if burst_present:
                raise SystemExit(f"{build}: Unexpected Motion_Burst symbol without SROM image")

        boot2_bytes = syms["__boot2_end__"]["address"] - syms["__boot2_start__"]["address"]
        bin_bytes = bin_path.read_bytes()
        if boot2_bytes != 256 or not (256 < len(bin_bytes) < 2097152):
            raise SystemExit(f"{build}: Boot2 or 2 MiB flash extent mismatch")
        uf2_bytes = uf2_path.read_bytes()
        uf2_info = bin2uf2.verify_uf2_against_bin(uf2_bytes, bin_bytes)

        outputs[build] = {
            "pass": True,
            "elf_sha256": digest(path),
            "elf_bytes": path.stat().st_size,
            "bin_sha256": digest(bin_path),
            "bin_bytes": len(bin_bytes),
            "uf2": uf2_info,
            "report_hex": report.hex(),
            "device_hex": device.hex(),
            "configuration_hex": config.hex(),
            "hid_subclass_protocol": [config[15], config[16]],
            "ep1_in_interval_ms": config[33],
            "probe_present": probe_present,
            "motion_burst_present": burst_present,
            "srom_data_symbols": srom_data_syms,
            "srom_fn_symbols": srom_fn_syms,
            "real_tinyusb_and_dcd_symbols": True,
            "boot2_bytes": boot2_bytes,
        }
    write("binary_check.json", outputs)
    print("PASS all 3 ARM ELFs + UF2s: Boot+Report USB descriptors, TinyUSB+DCD, SET_PROTOCOL, gating, UF2 round-trip")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("action", choices=("pins", "binary"))
    args = parser.parse_args()
    {"pins": pins, "binary": binary}[args.action]()
