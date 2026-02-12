'''
Just to check the header to confirm it is jpg
'''
def parse_jpeg_sof(jpeg_bytes: bytes):

    # READ 2 BYTES (b0 and b1)
    if not jpeg_bytes.startswith(b"\xFF\xD8"):
        raise ValueError("Not a JPEG stream (missing SOI)")

    # READ THE REST OF BYTES (b2...bN-1)
    i = 2
    LAST_BYTE_POS = len(jpeg_bytes) - 1
    while i < LAST_BYTE_POS:
        # Skip until we find the next mark
        if jpeg_bytes[i] != 0xFF:
            i += 1
            continue

        while i < len(jpeg_bytes) and jpeg_bytes[i] == 0xFF:
            i += 1
        marker = jpeg_bytes[i]
        i += 1

        # Standalone markers (no length)
        if marker in (0xD8, 0xD9) or (0xD0 <= marker <= 0xD7):
            continue

        if i + 2 > len(jpeg_bytes):
            break

        seglen = int.from_bytes(jpeg_bytes[i:i+2], "big")
        seg = jpeg_bytes[i+2:i+seglen]
        i += seglen

        # SOF3 = lossless sequential Huffman
        if marker == 0xC3:
            precision = seg[0]
            height = int.from_bytes(seg[1:3], "big")
            width  = int.from_bytes(seg[3:5], "big")
            components = seg[5]
            return {"marker": "SOF3", "precision": precision, "width": width, "height": height, "components": components}

    return None


'''
DECODING JPG BYTES:
    JPEG lossless Huffman decoding
    Predictor reversal
    Multi-component interleave handling (you saw components: 4)
    Canon-specific reordering
    Bit unpacking to 14-bit integers
    ///
    TODO
'''
