#!/usr/bin/env python3
"""Atheris harness: request bytes -> DNSHandler.get_reply with a FixedResolver (UDP/TCP, truncation)."""
import struct
import sys
import types

import atheris

with atheris.instrument_imports(include=["dnslib"]):
    from dnslib.buffer import BufferError
    from dnslib.label import DNSLabelError
    from dnslib import DNSError, RR
    from dnslib.fixedresolver import FixedResolver
    from dnslib.server import DNSHandler, DNSLogger

ZONE = """
. 60 IN A 1.2.3.4
. 60 IN AAAA 2001:db8::1
. 60 IN MX 10 mail.example.com.
. 60 IN TXT "hello world"
"""
RESOLVER = FixedResolver(ZONE)
RESOLVER.rrs = list(RESOLVER.rrs)  # fromZone may be a one-shot generator; keep the answers fixed across inputs
LOGGER = DNSLogger("request,reply,truncated,error", prefix=False, logf=lambda *a: None)

# Malformed input is rejected with the library's own errors (DNSError, DNSLabelError, BufferError) or the ValueError family (UnicodeDecodeError from
# label/text decoding, bad numbers/tokens) and struct.error (short buffers). Anything else is a finding.
REJECTED = (DNSError, DNSLabelError, BufferError, ValueError, struct.error)


def TestOneInput(data):
    if not data:
        return -1
    proto = "udp" if data[0] & 1 else "tcp"
    h = object.__new__(DNSHandler)
    h.server = types.SimpleNamespace(resolver=RESOLVER, logger=LOGGER)
    h.protocol = proto
    h.udplen = 64 if data[0] & 2 else 0
    h.client_address = ("127.0.0.1", 53)
    try:
        h.get_reply(data[1:])
    except REJECTED:
        return -1


def main():
    atheris.Setup(sys.argv, TestOneInput)
    atheris.Fuzz()


if __name__ == "__main__":
    main()
