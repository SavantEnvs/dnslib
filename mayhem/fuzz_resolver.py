#!/usr/bin/env python3
"""Atheris harness: fuzzed zone text + fuzzed request packet -> ZoneResolver.resolve."""
import struct
import sys

import atheris

with atheris.instrument_imports(include=["dnslib"]):
    from dnslib.buffer import BufferError
    from dnslib.label import DNSLabelError
    from dnslib import DNSRecord, DNSError
    from dnslib.zoneresolver import ZoneResolver

# Malformed text is rejected by this hand-written lexer/parser with DNSError, ValueError, or (for token
# streams that end early / sections it never saw) IndexError, KeyError and AttributeError: those are
# its de-facto rejection signals, so they end the input. Any other exception type is a finding.
REJECTED = (DNSError, DNSLabelError, BufferError, ValueError, struct.error, IndexError, KeyError, AttributeError)


def TestOneInput(data):
    fdp = atheris.FuzzedDataProvider(data)
    glob = fdp.ConsumeBool()
    zone = fdp.ConsumeUnicodeNoSurrogates(fdp.ConsumeIntInRange(0, 600))
    packet = fdp.ConsumeBytes(fdp.remaining_bytes())
    try:
        resolver = ZoneResolver(zone, glob)
        request = DNSRecord.parse(packet)
    except REJECTED:
        return -1
    if not request.questions:
        return -1  # resolve() reads request.q, which needs a question
    try:
        resolver.resolve(request, None).pack()
    except REJECTED:
        return -1


def main():
    atheris.Setup(sys.argv, TestOneInput)
    atheris.Fuzz()


if __name__ == "__main__":
    main()
