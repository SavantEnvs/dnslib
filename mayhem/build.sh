#!/usr/bin/env bash
#
# mayhem/build.sh: dnslib is pure Python (no dependencies). The Atheris harnesses (mayhem/fuzz_*.py) and
# the test runner (mayhem/run_tests.py) run straight from the /mayhem source tree; Mayhem needs an ELF
# for each `cmd:`, so this compiles one tiny launcher per entry point (mayhem/launcher.c) that execs
# `python3 <script>` with PYTHONPATH=/mayhem. atheris itself is installed by the Dockerfile (needs the
# network and root); this script needs neither, so it is idempotent and air-gapped. There is no C code
# to instrument, so $SANITIZER_FLAGS is not applied to the launchers; the fuzzed Python is instrumented
# by atheris at run time.
set -euo pipefail

# clang rejects SOURCE_DATE_EPOCH='' (empty): it must be unset or a valid integer.
[ -n "${SOURCE_DATE_EPOCH:-}" ] || unset SOURCE_DATE_EPOCH

SRC="${SRC:-/mayhem}"
cd "$SRC"
: "${CC:=clang}"
: "${DEBUG_FLAGS:=-g -gdwarf-3}"

build_launcher() {
  local out="$1" script="$2"
  "$CC" $DEBUG_FLAGS -O1 -DPY_SCRIPT="\"$script\"" -o "$SRC/$out" mayhem/launcher.c
}

for t in parse zone dig resolver handler; do
  build_launcher "fuzz-$t" "$SRC/mayhem/fuzz_$t.py"
done
build_launcher dnslib-tests "$SRC/mayhem/run_tests.py"

# Untracked outputs of the build must be ignored so `git clean -ffdX` removes them.
echo "built: $(ls fuzz-* dnslib-tests | tr '\n' ' ')"
