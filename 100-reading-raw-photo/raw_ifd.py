
import struct
from dataclasses import dataclass
from typing import Dict, Tuple, BinaryIO

@dataclass(frozen=True)
class IfdEntry:
    tag: int
    type: int
    count: int
    value_or_offset: int

# TIFF type sizes (bytes per component)
TIFF_TYPE_SIZES = {
    1: 1,  # BYTE
    2: 1,  # ASCII
    3: 2,  # SHORT
    4: 4,  # LONG
    5: 8,  # RATIONAL (two LONGs)
    6: 1,  # SBYTE
    7: 1,  # UNDEFINED
    8: 2,  # SSHORT
    9: 4,  # SLONG
    10: 8, # SRATIONAL
    11: 4, # FLOAT
    12: 8, # DOUBLE
}

# TIFF type -> struct format char (single component)
TIFF_STRUCT_FMT = {
    1: "B",   # BYTE
    3: "H",   # SHORT
    4: "I",   # LONG
    6: "b",   # SBYTE
    7: "B",   # UNDEFINED (treat as bytes)
    8: "h",   # SSHORT
    9: "i",   # SLONG
    11: "f",  # FLOAT
    12: "d",  # DOUBLE
}

TIFF_TYPE_NAMES = {
    1: "BYTE",
    2: "ASCII",
    3: "SHORT",
    4: "LONG",
    5: "RATIONAL",
    6: "SBYTE",
    7: "UNDEFINED",
    8: "SSHORT",
    9: "SLONG",
    10: "SRATIONAL",
    11: "FLOAT",
    12: "DOUBLE",
}

TIFF_TAG_MEANINGS = {
    0x0100: "ImageWidth (number of columns in the image)",
    0x0101: "ImageLength (number of rows in the image)",
    0x0102: "BitsPerSample (bits per component)",
    0x0103: "Compression method",
    0x010F: "Make (camera manufacturer)",
    0x0110: "Model (camera model)",
    0x0111: "StripOffsets (file offsets to image data)",
    0x0117: "StripByteCounts (number of bytes per strip)",
    0x014A: "SubIFDs (offsets to additional IFDs)",
    0x8769: "ExifIFDPointer (offset to EXIF IFD)",
}

def parse_ifd(f: BinaryIO, ifd_offset: int, endian: str) -> Tuple[Dict[int, IfdEntry], int]:
    if endian not in ("<", ">"):
        raise ValueError("endian must be '<' or '>'")

    # Seek to the start of IFD
    f.seek(ifd_offset)

    # Read number of directory entries (2 bytes)
    n_bytes = f.read(2)
    if len(n_bytes) != 2:
        raise ValueError("Failed to read IFD entry count (file too short or bad offset).")
    (num_entries,) = struct.unpack(endian + "H", n_bytes)
    print("num_entries:", num_entries)

    entries: Dict[int, IfdEntry] = {}
    # Each entry is 12 bytes
    for _ in range(num_entries):
        entry_bytes = f.read(12)
        if len(entry_bytes) != 12:
            raise ValueError("Failed to read a full 12-byte IFD entry (corrupt/truncated file).")
        tag, typ, count, value_or_offset = struct.unpack(endian + "HHII", entry_bytes)
        entries[tag] = IfdEntry(tag=tag, type=typ, count=count, value_or_offset=value_or_offset)
 
    # After entries, 4 bytes = next IFD offset
    next_bytes = f.read(4)
    if len(next_bytes) != 4:
        raise ValueError("Failed to read next IFD offset (corrupt/truncated file).")
    (next_ifd_offset,) = struct.unpack(endian + "I", next_bytes)
    return entries, next_ifd_offset

def read_tag_value(f, entry, endian: str):
    """
    Read/decode the value for a TIFF/CR2 IFD entry.
    - If total bytes <= 4: value is stored inline in entry.value_or_offset (TIFF rule)
    - Else: entry.value_or_offset is a file offset to the data

    Args:
        f: open binary file handle (rb)
        entry: IfdEntry(tag, type, count, value_or_offset)
        endian: '<' little-endian, '>' big-endian

    Returns:
        Decoded Python value:
          - ASCII -> str
          - UNDEFINED/BYTE arrays -> bytes
          - Numeric types -> int/float or list of them (if count > 1)
          - RATIONAL/SRATIONAL -> list of (num, den) pairs (or single pair if count==1)
    """
    if endian not in ("<", ">"):
        raise ValueError("endian must be '<' or '>'")

    typ = entry.type
    count = entry.count

    if count == 0:
        return None

    size_per = TIFF_TYPE_SIZES.get(typ)
    if size_per is None:
        # Unknown TIFF type; best effort: treat as offset and return raw bytes if possible.
        return None

    total_bytes = size_per * count

    # ---- Get raw bytes for the value(s) ----
    if total_bytes <= 4:
        # Inline storage: value_or_offset contains the bytes (padded to 4)
        packed_4 = struct.pack(endian + "I", entry.value_or_offset)
        raw = packed_4[:total_bytes]
    else:
        # Offset storage
        f.seek(entry.value_or_offset)
        raw = f.read(total_bytes)
        if len(raw) != total_bytes:
            raise ValueError(f"Failed to read tag 0x{entry.tag:04X}: expected {total_bytes} bytes, got {len(raw)}")

    # ---- Decode by type ----
    if typ == 2:  # ASCII
        # TIFF ASCII is NUL-terminated; strip trailing NULs/spaces
        return raw.split(b"\x00", 1)[0].decode("ascii", errors="replace")

    if typ in (5, 10):  # RATIONAL / SRATIONAL
        # Each rational is two (S)LONGs: numerator, denominator
        fmt = "I" if typ == 5 else "i"
        pair_size = 8
        pairs = []
        for i in range(0, len(raw), pair_size):
            num = struct.unpack(endian + fmt, raw[i:i+4])[0]
            den = struct.unpack(endian + fmt, raw[i+4:i+8])[0]
            pairs.append((num, den))
        return pairs[0] if count == 1 else pairs

    if typ == 7 and count > 1:
        # UNDEFINED often used for opaque blobs; return bytes
        return raw

    # Standard numeric scalar/arrays
    fmt_char = TIFF_STRUCT_FMT.get(typ)
    if fmt_char is None:
        # Fallback: return raw bytes
        return raw

    fmt = endian + (fmt_char * count)
    values = struct.unpack(fmt, raw)

    # Return scalar if count==1
    return values[0] if count == 1 else list(values)

def to_int_list(v):
    if v is None:
        return []
    if isinstance(v, (list, tuple)):
        return [int(x) for x in v]
    return [int(v)]

# DEPRECATED
def try_to_find_raw_sensor_data_offset(raw_ifd,ifd0_entries,endian):
    print("\nDoes IFD0 have SubIFDs tag (0x014A)?", 0x014A in ifd0_entries)
    print("Does IFD0 have ExifIFDPointer (0x8769)?", 0x8769 in ifd0_entries)
    TAG_EXIF_PTR = 0x8769
    exif_offset = int(raw_ifd.read_tag_value(f, ifd0_entries[TAG_EXIF_PTR], endian))
    print("EXIF IFD offset:", exif_offset)

    exif_entries, exif_next = raw_ifd.parse_ifd(f, exif_offset, endian)
    print("EXIF IFD parsed. next_ifd:", exif_next)
    print("EXIF IFD tags:", len(exif_entries))

    TAG_SUBIFDS = 0x014A
    TAG_STRIP_OFFSETS    = 0x0111
    TAG_STRIP_BYTECOUNTS = 0x0117
    TAG_TILE_OFFSETS     = 0x0144
    TAG_TILE_BYTECOUNTS  = 0x0145

    print("EXIF has SubIFDs (0x014A)?", TAG_SUBIFDS in exif_entries)
    print("EXIF has StripOffsets+ByteCounts?",
        (TAG_STRIP_OFFSETS in exif_entries) and (TAG_STRIP_BYTECOUNTS in exif_entries))
    print("EXIF has TileOffsets+TileByteCounts?",
        (TAG_TILE_OFFSETS in exif_entries) and (TAG_TILE_BYTECOUNTS in exif_entries))