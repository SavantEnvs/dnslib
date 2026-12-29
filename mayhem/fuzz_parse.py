#!/usr/bin/env python3
"""Atheris harness: DNS wire-format packets -> DNSRecord.parse (+ repr / zone / pack round trip)."""
import struct
import sys

import atheris

with atheris.instrument_imports(include=["dnslib"]):
    from dnslib.buffer import BufferError
    from dnslib.label import DNSLabelError
    from dnslib import DNSRecord, DNSError

# Malformed input is rejected with the library's own errors (DNSError, DNSLabelError, BufferError) or the ValueError family (UnicodeDecodeError from
# label/text decoding, bad numbers/tokens) and struct.error (short buffers). Anything else is a finding.
REJECTED = (DNSError, DNSLabelError, BufferError, ValueError, struct.error)


def TestOneInput(data):
    try:
        rec = DNSRecord.parse(data)
        # A packet that parsed must render and re-encode like any other record. Names/text keep the raw
        # wire bytes, so rendering or re-packing can legitimately reject them (bad UTF-8, label > 63).
        str(rec)
        rec.toZone()
        DNSRecord.parse(rec.pack())
    except REJECTED:
        return -1


def main():
    atheris.Setup(sys.argv, TestOneInput)
    atheris.Fuzz()


if __name__ == "__main__":
    main()
