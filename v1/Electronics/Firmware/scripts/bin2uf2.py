# SPDX-License-Identifier: MIT
"""Convert a raw RP2040 flash binary (.bin) into a UF2 image (no picotool required).

UF2 specification:
  https://github.com/microsoft/uf2
RP2040 family ID:
  0xE48BFF56
"""
import argparse
import hashlib
import struct
import sys
from pathlib import Path

UF2_MAGIC_START0 = 0x0A324655
UF2_MAGIC_START1 = 0x9E5D5157
UF2_MAGIC_END = 0x0AB16F30
UF2_FLAG_FAMILY_ID_PRESENT = 0x00002000
RP2040_FAMILY_ID = 0xE48BFF56
RP2040_FLASH_BASE = 0x10000000
RP2040_FLASH_MAX_BYTES = 2 * 1024 * 1024
UF2_BLOCK_SIZE = 512
UF2_PAYLOAD_SIZE = 256
UF2_DATA_FIELD_SIZE = 476


def bin_to_uf2(
    data: bytes,
    base_addr: int = RP2040_FLASH_BASE,
    family_id: int = RP2040_FAMILY_ID,
    max_bytes: int = RP2040_FLASH_MAX_BYTES,
) -> bytes:
    if not data:
        raise ValueError("Input binary is empty")
    if len(data) > max_bytes:
        raise ValueError(f"Input binary ({len(data)} bytes) exceeds max flash size ({max_bytes} bytes)")
    if base_addr % UF2_PAYLOAD_SIZE != 0:
        raise ValueError(f"Base address 0x{base_addr:08x} is not {UF2_PAYLOAD_SIZE}-byte aligned")

    num_blocks = (len(data) + UF2_PAYLOAD_SIZE - 1) // UF2_PAYLOAD_SIZE
    out = bytearray(num_blocks * UF2_BLOCK_SIZE)
    for block_no in range(num_blocks):
        offset = block_no * UF2_PAYLOAD_SIZE
        chunk = data[offset : offset + UF2_PAYLOAD_SIZE]
        padded_data = chunk.ljust(UF2_DATA_FIELD_SIZE, b"\x00")
        header = struct.pack(
            "<8I",
            UF2_MAGIC_START0,
            UF2_MAGIC_START1,
            UF2_FLAG_FAMILY_ID_PRESENT,
            base_addr + offset,
            UF2_PAYLOAD_SIZE,
            block_no,
            num_blocks,
            family_id,
        )
        block_offset = block_no * UF2_BLOCK_SIZE
        out[block_offset : block_offset + 32] = header
        out[block_offset + 32 : block_offset + 508] = padded_data
        struct.pack_into("<I", out, block_offset + 508, UF2_MAGIC_END)
    return bytes(out)


def verify_uf2_against_bin(
    uf2_data: bytes,
    bin_data: bytes,
    base_addr: int = RP2040_FLASH_BASE,
    family_id: int = RP2040_FAMILY_ID,
) -> dict:
    if not uf2_data or len(uf2_data) % UF2_BLOCK_SIZE != 0:
        raise ValueError("UF2 size is zero or not a multiple of 512 bytes")
    num_blocks = len(uf2_data) // UF2_BLOCK_SIZE
    reconstructed = bytearray()
    for block_no in range(num_blocks):
        start = block_no * UF2_BLOCK_SIZE
        block = uf2_data[start : start + UF2_BLOCK_SIZE]
        m0, m1, flags, addr, pay_len, bno, nblocks, fid = struct.unpack_from("<8I", block, 0)
        (mend,) = struct.unpack_from("<I", block, 508)
        if m0 != UF2_MAGIC_START0 or m1 != UF2_MAGIC_START1 or mend != UF2_MAGIC_END:
            raise ValueError(f"Bad UF2 magic in block {block_no}")
        if (flags & UF2_FLAG_FAMILY_ID_PRESENT) == 0 or fid != family_id:
            raise ValueError(f"Bad UF2 family ID in block {block_no}: 0x{fid:08x}")
        if addr != base_addr + block_no * UF2_PAYLOAD_SIZE:
            raise ValueError(f"Bad target address in block {block_no}: 0x{addr:08x}")
        if pay_len != UF2_PAYLOAD_SIZE:
            raise ValueError(f"Unexpected payload size in block {block_no}: {pay_len}")
        if bno != block_no or nblocks != num_blocks:
            raise ValueError(f"Bad block numbering in block {block_no}: {bno}/{nblocks}")
        reconstructed.extend(block[32 : 32 + pay_len])
    trimmed = bytes(reconstructed[: len(bin_data)])
    if trimmed != bin_data:
        raise ValueError("UF2 payload does not match input .bin byte-for-byte")
    trailing = bytes(reconstructed[len(bin_data) :])
    if any(trailing):
        raise ValueError("UF2 trailing padding contains non-zero bytes")
    return {
        "blocks": num_blocks,
        "uf2_bytes": len(uf2_data),
        "family_id": f"0x{family_id:08x}",
        "base_addr": f"0x{base_addr:08x}",
        "uf2_sha256": hashlib.sha256(uf2_data).hexdigest(),
        "roundtrip_bin_match": True,
    }


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Convert RP2040 .bin to .uf2 (family 0xe48bff56)")
    parser.add_argument("input_bin", type=Path, help="Path to input raw .bin file")
    parser.add_argument("output_uf2", type=Path, help="Path to output .uf2 file")
    parser.add_argument(
        "--base-addr",
        type=lambda s: int(s, 0),
        default=RP2040_FLASH_BASE,
        help="Flash base address (default: 0x10000000)",
    )
    parser.add_argument(
        "--family-id",
        type=lambda s: int(s, 0),
        default=RP2040_FAMILY_ID,
        help="UF2 family ID (default: 0xe48bff56)",
    )
    args = parser.parse_args(argv)

    bin_data = args.input_bin.read_bytes()
    uf2_data = bin_to_uf2(bin_data, base_addr=args.base_addr, family_id=args.family_id)
    verify_uf2_against_bin(uf2_data, bin_data, base_addr=args.base_addr, family_id=args.family_id)
    args.output_uf2.parent.mkdir(parents=True, exist_ok=True)
    args.output_uf2.write_bytes(uf2_data)
    blocks = len(uf2_data) // UF2_BLOCK_SIZE
    print(f"Wrote {args.output_uf2} ({len(uf2_data)} bytes, {blocks} blocks, family 0x{args.family_id:08x})")
    return 0


if __name__ == "__main__":
    sys.exit(main())
