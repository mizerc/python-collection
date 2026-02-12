
import struct
from dataclasses import dataclass
from typing import Dict, Tuple, BinaryIO

def parse_cr2_header(file_bytes):
    if len(file_bytes) < 16:
        raise ValueError("File too small to be a valid CR2")

    # --- Byte order ---
    BYTE_ORDER_SLICE = slice(0, 2)
    TIFF_MAGIC_SLICE = slice(2, 4)
    byte_order = file_bytes[BYTE_ORDER_SLICE]
    print(byte_order.hex(" "))
    print(byte_order.decode("ascii"))
    if byte_order == b'II':
        endian = '<'   # little-endian
    elif byte_order == b'MM':
        endian = '>'   # big-endian
    else:
        raise ValueError("Not a TIFF-based file")

    # --- TIFF magic number ---
    tiff_magic = struct.unpack(endian + 'H', file_bytes[TIFF_MAGIC_SLICE])[0]
    if tiff_magic != 42:
        raise ValueError("Invalid TIFF magic number")

    # --- Offset to first IFD ---
    ifd_offset = struct.unpack(endian + 'I', file_bytes[4:8])[0]

    # --- Canon CR2 signature ---
    canon_id = file_bytes[8:10]
    cr2_version = struct.unpack(endian + 'H', file_bytes[10:12])[0]

    # THIS HAS THE ADDR/FILE-OFFSET-IN-BYTES OF THE RAW SENSOR DATA I WANT TO GET FROM THE FILE
    # ✅ CR2-specific: offset to RAW IFD (IFD3)
    raw_ifd_offset = struct.unpack(endian + "I", file_bytes[12:16])[0]

    return {
        "byte_order": byte_order.decode(),
        "endianness": "little" if endian == '<' else "big",
        "tiff_magic": tiff_magic,
        "ifd_offset": ifd_offset,
        "canon_id": canon_id.decode(errors="ignore"),
        "cr2_version": cr2_version,
          "raw_ifd_offset": raw_ifd_offset,
    }
