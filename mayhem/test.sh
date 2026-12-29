#!/usr/bin/env bash
#
# mayhem/test.sh: RUN dnslib's own suite (dnslib/test_decode.py round trips over the recorded packet
# dumps, the module doctests, plus known-answer checks) through the launcher built by build.sh, and map
# its `RESULT passed=N failed=M skipped=K` line to CTRF. A neutered launcher prints no RESULT line, which
# counts as a failure.
set -uo pipefail
[ -n "${SOURCE_DATE_EPOCH:-}" ] || unset SOURCE_DATE_EPOCH
: "${SRC:=/mayhem}"
cd "$SRC"

emit_ctrf() {
  local tool="$1" passed="$2" failed="$3" skipped="${4:-0}" pending="${5:-0}" other="${6:-0}"
  local tests=$(( passed + failed + skipped + pending + other ))
  cat > "${CTRF_REPORT:-$SRC/ctrf-report.json}" <<JSON
{
  "results": {
    "tool": { "name": "$tool" },
    "summary": {
      "tests": $tests,
      "passed": $passed,
      "failed": $failed,
      "pending": $pending,
      "skipped": $skipped,
      "other": $other
    }
  }
}
JSON
  printf 'CTRF {"results":{"tool":{"name":"%s"},"summary":{"tests":%d,"passed":%d,"failed":%d,"pending":%d,"skipped":%d,"other":%d}}}\n' \
    "$tool" "$tests" "$passed" "$failed" "$pending" "$skipped" "$other"
  [ "$failed" -eq 0 ]
}

[ -x "$SRC/dnslib-tests" ] || { echo "dnslib-tests missing: mayhem/build.sh did not build it" >&2; exit 1; }
out=$("$SRC/dnslib-tests" 2>&1); rc=$?
echo "$out" | tail -15
line=$(echo "$out" | grep -E '^RESULT passed=[0-9]+ failed=[0-9]+ skipped=[0-9]+$' | tail -1)
if [ -z "$line" ]; then
  echo "no RESULT line from the test runner" >&2
  emit_ctrf "unittest+doctest" 0 1 0
  exit 1
fi
passed=$(sed -E 's/.*passed=([0-9]+).*/\1/' <<<"$line")
failed=$(sed -E 's/.*failed=([0-9]+).*/\1/' <<<"$line")
skipped=$(sed -E 's/.*skipped=([0-9]+).*/\1/' <<<"$line")
[ "$rc" -eq 0 ] || failed=$(( failed + 1 ))
[ "$passed" -gt 0 ] || failed=$(( failed + 1 ))
emit_ctrf "unittest+doctest" "$passed" "$failed" "$skipped"
