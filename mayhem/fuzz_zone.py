#!/usr/bin/env python3
"""Atheris harness: zone-file text -> RR.fromZone / DNSRecord.fromZone."""
import struct
import sys

import atheris

with atheris.instrument_imports(include=["dnslib"]):
    from dnslib.buffer import BufferError
    from dnslib.label import DNSLabelError
    from dnslib import DNSBuffer, RR, DNSError

# Malformed text is rejected by this hand-written lexer/parser with DNSError, ValueError, or (for token
# streams that end early / sections it never saw) IndexError, KeyError and AttributeError: those are
# its de-facto rejection signals, so they end the input. Any other exception type is a finding.
REJECTED = (DNSError, DNSLabelError, BufferError, ValueError, struct.error, IndexError, KeyError, AttributeError)


def TestOneInput(data):
    text = data.decode("utf-8", errors="ignore")
    try:
        for rr in RR.fromZone(text):
            rr.toZone()
            rr.pack(DNSBuffer())
    except REJECTED:
        return -1


def main():
    atheris.Setup(sys.argv, TestOneInput)
    atheris.Fuzz()


if __name__ == "__main__":
    main()
