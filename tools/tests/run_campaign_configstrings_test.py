"""Run the actual CL configstring repacker against both paired SP layouts."""
import argparse
from pathlib import Path
import re
import subprocess
import tempfile

ROOT = Path(__file__).resolve().parents[2]

HOST = r"""
#include <assert.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
enum { ERR_DROP = 1, CS_SYSTEMINFO = 1 };
static struct { gameState_t gameState; } cl;
static gameState_t saved;
static char key[16], value[MAX_GAMESTATE_CHARS];
static unsigned errors, systemChanges, ambientChanges;
static char *Cmd_Argv(int i) { assert(i == 1); return key; }
static char *Cmd_ArgsFrom(int i) { assert(i == 2); return value; }
static void Com_Error(int code, const char *why, ...) {
    assert(code == ERR_DROP && why && *why);
    ++errors;
}
static void CL_SystemInfoChanged(void) {
    assert(!strcmp(value, cl.gameState.stringData+cl.gameState.stringOffsets[CS_SYSTEMINFO]));
    ++systemChanges;
}
static void CL_Cod1AmbientSystemInfoChanged(void) {
    assert(systemChanges == ambientChanges+1);
    ++ambientChanges;
}
"""

TEST = r"""
static void put(int slot, int n, int ch) {
    snprintf(key, sizeof(key), "%d", slot);
    memset(value, ch, n);
    value[n] = 0;
    CL_ConfigstringModified();
}
int main(void) {
    const int blocks=(MAX_GAMESTATE_CHARS-1002)/1000;
    const int info=MAX_GAMESTATE_CHARS-1003-1000*blocks;
    cl.gameState.dataCount = 1;
    assert((MAX_GAMESTATE_CHARS == 65536 && MAX_CONFIGSTRINGS == 2560) ||
           (MAX_GAMESTATE_CHARS == 196608 && MAX_CONFIGSTRINGS == 3072));
    assert(blocks+2 < MAX_CONFIGSTRINGS && info>0 && info<999);
    for (int i=2; i<blocks+2; ++i) put(i, 999, 'a'+i%26);
    assert(!errors && cl.gameState.dataCount == blocks*1000+1);
    put(MAX_CONFIGSTRINGS-1, 1000, 'z');
    put(CS_SYSTEMINFO, info, 's');
    assert(!errors && systemChanges == 1 && ambientChanges == 1);
    assert(cl.gameState.dataCount == MAX_GAMESTATE_CHARS);
    assert(!cl.gameState.stringOffsets[0] && !cl.gameState.stringData[0]);
    assert(cl.gameState.stringOffsets[MAX_CONFIGSTRINGS-1] == MAX_GAMESTATE_CHARS-1001);
    for (int i=2; i<blocks+2; ++i) {
        const char *p=cl.gameState.stringData+cl.gameState.stringOffsets[i];
        assert(strlen(p)==999 && p[998]=='a'+i%26);
    }
    saved=cl.gameState;
    put(CS_SYSTEMINFO, info, 's');
    assert(!errors && systemChanges == 1);
    put(CS_SYSTEMINFO, info+1, 'x');
    put(-1, 4, 'x');
    put(MAX_CONFIGSTRINGS, 4, 'x');
    assert(errors == 3 && systemChanges == 1 && ambientChanges == 1);
    assert(!memcmp(&cl.gameState, &saved, sizeof(saved)));
    put(20, 0, 'x');
    put(CS_SYSTEMINFO, info+1, 'x');
    assert(errors == 3 && systemChanges == 2 && ambientChanges == 2);
    assert(!cl.gameState.stringOffsets[20] && cl.gameState.dataCount == MAX_GAMESTATE_CHARS-999);
    assert(cl.gameState.stringData[cl.gameState.stringOffsets[MAX_CONFIGSTRINGS-1]] == 'z');
    printf("PASS %d KiB configstrings, exact fit, overflow rollback, system callbacks and deletion\n",
           MAX_GAMESTATE_CHARS/1024);
    return 0;
}
"""


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--asan", action="store_true")
    flags = ["/Od", "/fsanitize=address", "/Zi"] if parser.parse_args().asan else ["/O2"]
    client = (ROOT / "src/client/cl_cgame.c").read_text(encoding="utf-8")
    start = client.index("void CL_ConfigstringModified( void ) {")
    pack = client[start:client.index("\n}", start)+2]
    with tempfile.TemporaryDirectory() as work:
        for folder in ("src/game", "tools/source-revisions/campaign/src/game"):
            source = (ROOT / folder / "q_shared.h").read_text(encoding="utf-8")
            limits = "\n".join(re.findall(
                r"^#define\s+MAX_(?:CONFIGSTRINGS|GAMESTATE_CHARS)\s+\d+", source, re.M))
            end = source.index("} gameState_t;")
            layout = source[source.rindex("typedef struct {", 0, end):end+len("} gameState_t;")]
            (Path(work) / "pack.c").write_text(
                "\n".join([limits, layout, HOST, pack, TEST]), encoding="utf-8")
            subprocess.run(["cl", "/nologo", "/std:c11", "/W3", *flags, "/MT",
                            "pack.c", "/link", "/incremental:no"], cwd=work, check=True)
            subprocess.run([Path(work) / "pack.exe"], cwd=work, check=True)


if __name__ == "__main__":
    main()
