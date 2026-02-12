print("READING RAW PHOTO DATA FROM CANON DSLR CR2 FORMAT")

import raw_header
import raw_ifd
import jpg_parser

with open("RAW_PHOTO.CR2", "rb") as f:
    # file_bytes = f.read()

    # (1) PARSE HEADER
    header_bytes = f.read(16)
    header_parsed = raw_header.parse_cr2_header(header_bytes)
    # print(header_parsed)

    # (2) EXTRACT LIST OF IFD ENTRIES:
    ifd_offset = header_parsed["ifd_offset"]
    endian = "<" if header_parsed["endianness"] == "little" else ">"
    ifd0_entries, next_ifd = raw_ifd.parse_ifd(f, ifd_offset, endian)
    for tag, entry in ifd0_entries.items():
        try:
            val = raw_ifd.read_tag_value(f, entry, endian)
        except Exception as e:
            val = f"<error: {e}>"
        # PRINT the TIFF/CR2 Image File Directory (IFD) entry.
        tag_name = raw_ifd.TIFF_TAG_MEANINGS.get(tag, "UNKNOW_TAG_MEANING")
        # print(
        #     f"TAG: {hex(tag)} ({tag_name})"
        #     f" | TYPE: {raw_ifd.TIFF_TYPE_NAMES.get(entry.type, 'UNKNOWN')} ({entry.type})"
        #     f" | COUNT: {entry.count}"
        #     f" | VALUE: {val}"
        # )

    # (3) HERE LETS TRY TO FIND THE OFFSET/ADDR OF THE RAW SENSOR DATA
    # GET THE OFFSET of the IFD_TABLE WITH RAW DATA from the HEADER that we PARSED BEFORE
    # GPT FAILED TO GIVE THIS INFO, I FOUND FROM THE COMMUNITY AT http://lclevy.free.fr/cr2/
    raw_ifd_offset = header_parsed["raw_ifd_offset"]  # 46758
    ifd3_entries, ifd3_next = raw_ifd.parse_ifd(f, raw_ifd_offset, endian)
    print("RAW IFD (IFD3) offset:", raw_ifd_offset)
    print("IFD3 num entries:", len(ifd3_entries), "next_ifd:", ifd3_next)
    print("\n--- IFD3 (RAW) entries ---")
    for tag, entry in ifd3_entries.items():
        try:
            val = raw_ifd.read_tag_value(f, entry, endian)
        except Exception as e:
            val = f"<error: {e}>"
        tag_name = raw_ifd.TIFF_TAG_MEANINGS.get(tag, "UNKNOWN_TAG_MEANING")
        print(
            f"TAG: {hex(tag)} ({tag_name})"
            f" | TYPE: {raw_ifd.TIFF_TYPE_NAMES.get(entry.type, 'UNKNOWN')} ({entry.type})"
            f" | COUNT: {entry.count}"
            f" | VALUE: {val}"
        )

        '''
        --- IFD3 (RAW) entries ---
        TAG: 0x103 (Compression method) | TYPE: SHORT (3) | COUNT: 1 | VALUE: 6
        >> 0x0103 Compression = 6 → the RAW data is JPEG-compressed (TIFF compression code 6 = “JPEG (old-style)”). In CR2 this is typically lossless JPEG wrapping the sensor samples.

        TAG: 0x111 (StripOffsets (file offsets to image data)) | TYPE: LONG (4) | COUNT: 1 | VALUE: 4564340
        >> 0x0111 StripOffsets = 4564340 → the RAW payload starts at byte 4,564,340

        TAG: 0x117 (StripByteCounts (number of bytes per strip)) | TYPE: LONG (4) | COUNT: 1 | VALUE: 22434578
        >> 0x0117 StripByteCounts = 22434578 → the payload length is 22,434,578 bytes

        TAG: 0xc5d8 (UNKNOWN_TAG_MEANING) | TYPE: LONG (4) | COUNT: 1 | VALUE: 1
        TAG: 0xc5e0 (UNKNOWN_TAG_MEANING) | TYPE: LONG (4) | COUNT: 1 | VALUE: 3
        
        TAG: 0xc640 (UNKNOWN_TAG_MEANING) | TYPE: SHORT (3) | COUNT: 3 | VALUE: [2, 1728, 1888]
        >> 0xC640 value [2, 1728, 1888] strongly looks like (bits per sample, width, height)
        >> 2 = 14 bits, width 1728, height 1888

        TAG: 0xc6c5 (UNKNOWN_TAG_MEANING) | TYPE: LONG (4) | COUNT: 1 | VALUE: 1
        '''
        strip_offset = raw_ifd.read_tag_value(f, ifd3_entries[0x0111], endian)
        strip_count  = raw_ifd.read_tag_value(f, ifd3_entries[0x0117], endian)
        f.seek(strip_offset)
        raw_stream = f.read(strip_count)
        print("RAW stream bytes:", len(raw_stream))
        print("First 16 bytes:", raw_stream[:16].hex(" "))
        print("Starts with FF D8?", raw_stream[:2] == b"\xFF\xD8")

        info = jpg_parser.parse_jpeg_sof(raw_stream)
        print(info)

        ''''
        Starts with FF D8? True
        {'marker': 'SOF3', 'precision': 14, 'width': 1336, 'height': 3516, 'components': 4}

        >>>
        SOF3 (0xFFC3) = Lossless JPEG
        Confirms Canon is using lossless JPEG compression for RAW
        This matches TIFF Compression = 6 from IFD3
        Lossless JPEG stores data in coding units that do not map 1:1 to the visible image dimensions.
        So these dimensions describe how the JPEG bitstream is laid out, not how you’ll eventually display the image.

        >>>
        SENSOR DATA IS HERE!
        Each sample is 14 bits
        Typical for Canon DSLRs
        Sensor values range: 0–16383
        This matches Canon private metadata and is exactly what we expect.

        >>>
        The sensor values (14bits) are encoded as lossless JPEG–compressed.
        So we must decode it first into actual numeric samples.

        Each SENSOR value is a 14-bit ADC measurement
        proportional to photons hitting that photosite
        still mosaiced (Bayer pattern) (more GREEN sensor than RED/BLUE filters)
        '''