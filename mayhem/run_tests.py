#!/usr/bin/env python3
"""dnslib's own functional suite, run through one entry point so test.sh can map it to CTRF counts.

 * dnslib/test_decode.py: one round-trip test per packet dump in dnslib/test/ (parse, re-pack,
   zone-format compare against the recorded output).
 * the doctests of the dnslib modules (what upstream's run_tests.sh runs).
 * a few known-answer checks on parsing / zone text / packing.

Prints `RESULT passed=N failed=M skipped=K` as its last line.
"""
import binascii
import doctest
import glob
import importlib
import os
import sys
import unittest

ROOT = os.environ.get("SRC", "/mayhem")
sys.path.insert(0, ROOT)

from dnslib import DNSRecord, QTYPE, RR  # noqa: E402
from dnslib import test_decode as td  # noqa: E402

MODULES = ["dnslib", "dnslib.buffer", "dnslib.bit", "dnslib.label", "dnslib.bimap", "dnslib.dns", "dnslib.lex",
           "dnslib.server", "dnslib.digparser", "dnslib.ranges"]

# `dig`-captured MX answer for cloudflare.com (dnslib/test/cloudflare.com-MX)
MX_PACKET = binascii.unhexlify(
    "bafd818000010005000000000a636c6f7564666c61726503636f6d00000f0001c00c000f00010000239900160028066173706d78320a"
    "676f6f676c656d61696cc017c00c000f000100002399000b0032066173706d7833c035c00c000f0001000023990013000a056173706d"
    "78016c06676f6f676c65c017c00c000f0001000023990009001404616c7431c067c00c000f0001000023990009001e04616c7432c067")


class KnownAnswers(unittest.TestCase):
    def test_parse_mx_response(self):
        r = DNSRecord.parse(MX_PACKET)
        self.assertEqual(r.header.id, 0xBAFD)
        self.assertEqual(str(r.q.qname), "cloudflare.com.")
        self.assertEqual(r.q.qtype, QTYPE.MX)
        self.assertEqual(len(r.rr), 5)
        self.assertEqual(sorted((rr.rdata.preference, str(rr.rdata.label)) for rr in r.rr)[0],
                         (10, "aspmx.l.google.com."))

    def test_pack_roundtrip(self):
        self.assertEqual(DNSRecord.parse(MX_PACKET).pack(), MX_PACKET)

    def test_question_pack(self):
        q = DNSRecord.question("example.com", "A")
        q.header.id = 0x1234
        self.assertEqual(
            binascii.hexlify(q.pack()),
            b"123401000001000000000000" b"076578616d706c6503636f6d0000010001")

    def test_from_zone(self):
        rr = RR.fromZone("www.example.com. 60 IN A 1.2.3.4")[0]
        self.assertEqual((str(rr.rname), rr.ttl, rr.rtype, str(rr.rdata)),
                         ("www.example.com.", 60, QTYPE.A, "1.2.3.4"))
        self.assertEqual(rr.toZone().split(), ["www.example.com.", "60", "IN", "A", "1.2.3.4"])


def main():
    os.chdir(os.path.join(ROOT, "dnslib", "test"))
    for f in sorted(glob.glob("*")):
        if os.path.isfile(f):
            setattr(td.TestContainer, "test_%s" % f, td.test_generator(f))
    suite = unittest.TestSuite()
    suite.addTests(unittest.defaultTestLoader.loadTestsFromTestCase(td.TestContainer))
    suite.addTests(unittest.defaultTestLoader.loadTestsFromTestCase(KnownAnswers))
    res = unittest.TextTestRunner(verbosity=0).run(suite)
    passed = res.testsRun - len(res.failures) - len(res.errors) - len(res.skipped)
    failed = len(res.failures) + len(res.errors)
    skipped = len(res.skipped)
    for name in MODULES:
        mod = importlib.import_module(name)
        globs = dict(vars(mod))
        if name == "dnslib.bimap":
            # upstream runs `python dnslib/bimap.py`, where the doctest's TestError is __main__.TestError,
            # which is what its expected tracebacks name; imported, it would be dnslib.bimap.TestError.
            globs["__name__"] = "__main__"
        t = doctest.testmod(mod, globs=globs, optionflags=doctest.ELLIPSIS)
        passed += t.attempted - t.failed
        failed += t.failed
    print("RESULT passed=%d failed=%d skipped=%d" % (passed, failed, skipped))
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())
