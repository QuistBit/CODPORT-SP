"""MSVC x86. Keep all three existing client saves readable when adding weapons."""
import argparse
from pathlib import Path
import subprocess
import tempfile

ROOT = Path(__file__).resolve().parents[2]
PROFILE = ROOT / "tools/source-revisions/campaign/src"
SRC = ROOT / "src"

HEAD = r"""
#include <assert.h>
#include <stddef.h>
#include <stdio.h>
#include <string.h>
#include "g_local.h"
static int ver, cursor, total;
static byte stream[2 * sizeof(gclient_t) + 4];
void trap_FS_Read(void *buffer, int count, fileHandle_t f) {
    assert(f == 12 && count > 0 && count <= total - cursor);
    memcpy(buffer, stream + cursor, count);
    cursor += count;
}
"""

TEST = r"""
static void check(int psBytes, int clientBytes, int version) {
    gclient_t live, result;
    byte prior[sizeof(live)];
    int len, i;
    assert(sizeof(void*) == 4 && sizeof(live.ps) == 1568 && sizeof(live) == 2272);
    assert(sizeof(live) - sizeof(live.ps) == clientBytes - psBytes);
    for (i = 0; i < (int)sizeof(live); ++i)
        ((byte*)&live)[i] = (byte)(i * 197 + 1);
    live.ps.weapon = WP_KAR98K_PAVLOV;
    live.ps.cod1Rechamber = 127;
    live.ps.ammo[WP_KAR98K] = 43;
    live.ps.ammoclip[WP_KAR98K] = 2;
    live.ps.weapons[WP_BROWNING30CAL / 32] |= 1u << (WP_BROWNING30CAL % 32);
    memset((byte*)&live + psBytes, 0, sizeof(live.ps) - psBytes);
    memcpy(prior, &live, psBytes);
    memcpy(prior + psBytes, &live.pers, clientBytes - psBytes);
    cursor = 0;
    ver = version;
    if (ver == 10) {
        memcpy(stream, prior, clientBytes);
        total = clientBytes;
    } else {
        len = G_Save_Encode(prior, stream + 4, clientBytes, sizeof(stream) - 4);
        assert(len > 0 && len <= sizeof(stream) - 4);
        memcpy(stream, &len, 4);
        total = len + 4;
    }
    memset(&result, 0x5a, sizeof(result));
    assert(C1ClientReadBody(12, &result, clientBytes) && cursor == total);
    /* Old saves predate the body limits. Reading must revoke pitch validity. */
    if (psBytes < sizeof(live.ps)) live.ps.cod1PronePitchValid = 0;
    assert(!memcmp(&live, &result, sizeof(live)));
}
int main(void) {
    int i, verNo;
    for (verNo = 10; verNo <= 11; ++verNo) {
        check(1544, 2248, verNo);
        check(1560, 2264, verNo);
        check(1568, 2272, verNo);
    }
    for (i = -1; i < 2300; ++i)
        assert(!!C1ClientSize(i) == (i == 2248 || i == 2264 || i == 2272));
    puts("PASS all 6 raw and encoded client layouts including 2272-byte SP saves");
    return 0;
}
"""


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--asan", action="store_true")
    args = parser.parse_args()
    save = (PROFILE / "game/g_save.c").read_text(encoding="utf-8")
    code = save[save.index("#define SAVE_ENCODE_COUNT_BYTES"):save.index("void G_Save_Decode(")]
    tail = save.index("byte clientBuf[")
    code += save[tail:save.index("\n}", save.index("static int C1ClientReadBody(", tail)) + 2]
    with tempfile.TemporaryDirectory() as temp:
        where = Path(temp)
        (where / "check.c").write_text(HEAD + code + TEST, encoding="utf-8")
        flags = ["/Od", "/fsanitize=address", "/Zi"] if args.asan else ["/O2"]
        includes = [base / d for base in (PROFILE, SRC)
                    for d in ("game", "cgame", "server", "qcommon", "renderer", "")]
        subprocess.run(["cl", "/nologo", "/W3", "/MT", "/std:c11", *flags, "/Gy", "/DWIN32",
                        "/D_WINDOWS", "/D_CRT_SECURE_NO_WARNINGS", *["/I"+str(d) for d in includes],
                        "check.c", "/link", "/incremental:no", "/opt:ref"], cwd=where, check=True)
        subprocess.run([where / "check.exe"], cwd=where, check=True)


if __name__ == "__main__":
    main()
