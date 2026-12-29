/* launcher.c: a tiny ELF that runs a Python entry point (an Atheris harness or the test runner).
 *
 * Mayhem needs every target `cmd:` to be an ELF, and dnslib is pure Python, so the harness is a .py.
 * This shim execs `python3 <PY_SCRIPT> <args...>`, passing libFuzzer/Atheris flags straight through,
 * with PYTHONPATH pointing at the /mayhem source tree so an edited dnslib is what runs (no reinstall).
 * Built with $DEBUG_FLAGS (DWARF <= 3) and dynamically linked so the sabotage check's LD_PRELOAD reaches it.
 */
#include <stdlib.h>
#include <unistd.h>

#ifndef PY_SCRIPT
#error "compile with -DPY_SCRIPT=\"/mayhem/mayhem/<script>.py\""
#endif

int main(int argc, char **argv) {
    char **nv = (char **)malloc((size_t)(argc + 2) * sizeof(char *));
    if (!nv) return 1;
    setenv("PYTHONPATH", "/mayhem", 1);
    nv[0] = (char *)"python3";
    nv[1] = (char *)PY_SCRIPT;
    for (int i = 1; i < argc; i++) nv[i + 1] = argv[i];
    nv[argc + 1] = NULL;
    execvp("python3", nv);
    return 127;
}
