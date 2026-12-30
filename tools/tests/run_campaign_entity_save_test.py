"""MSVC x86 campaign. Exercise the v25 on-disk entity boundary in g_save.c."""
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

enum { PRIOR = 3128, SLOT = 1128 };
static int ver, cursor, total;
static byte stream[2 * (PRIOR + 1) + 32];

int trap_FS_ReadCount(void *p, int n, fileHandle_t f) {
    int available;
    assert(f == 12 && n > 0 && cursor <= total);
    available = total - cursor;
    if (n > available) n = available;
    memcpy(p, stream + cursor, n);
    cursor += n;
    return n;
}
"""

TEST = r"""
static void pack(byte *raw, int bytes) {
    int n = G_Save_Encode(raw, stream + 4, bytes, sizeof(stream) - 4);
    assert(n > 0 && n <= 2 * bytes);
    memcpy(stream, &n, 4);
    total = n + 4;
    cursor = 0;
}

/* Assert that the loader never imports a partial or mis-sized body. */
static void reject(int bytes) {
    gentity_t value;
    byte before[sizeof(value)];
    memset(&value, 0x37, sizeof(value));
    memcpy(before, &value, sizeof(value));
    cursor = 0;
    assert(!C1EntityReadBody(12, &value, bytes));
    assert(!memcmp(before, &value, sizeof(value)));
}

static void roundtrip(int pattern) {
    byte prior[PRIOR], decoded[PRIOR], zero[SLOT] = {0};
    gentity_t live;
    struct { unsigned left; gentity_t ent; unsigned right; } dst;
    int i, n, end, value;
    for (i = 0; i < PRIOR; i++)
        prior[i] = (byte)(pattern == 0 ? 0 : pattern == 1 ? i * 197 + 41 :
                          pattern == 2 ? (i & 1) : 0x81);
    /* Model a legacy save with a non-authoritative, nonzero r.s block. */
    memset(prior + SLOT, 0xb7, SLOT);
    value = 913; memcpy(prior, &value, 4);              /* s.number */
    value = 1; memcpy(prior + 2256, &value, 4);        /* r.linked */
    value = 0x405c0008; memcpy(prior + 2300, &value, 4); /* r.contents */
    value = 91; memcpy(prior + 2664, &value, 4);       /* health */
    value = 97; memcpy(prior + 3124, &value, 4);       /* last field */

    memset(&live, 0, sizeof(live));
    memcpy(&live, prior, SLOT);
    memcpy((byte *)&live + SLOT, prior + 2 * SLOT, PRIOR - 2 * SLOT);
    assert(live.s.number == 913 && live.r.linked == 1 && live.r.contents == 0x405c0008);
    assert(live.health == 91 && live.emitTime == 97);

    for (i = 0; i < 2; ++i) {
        ver = i ? SAVE_VERSION : 10; /* direct helper test, not public version admission */
        if (i) pack(prior, PRIOR);
        else { memcpy(stream, prior, PRIOR); total = PRIOR; cursor = 0; }
        end = total;
        memset(stream + end, 0xda, 12); total += 12; /* following variable fields */
        memset(&dst, 0x5a, sizeof(dst));
        assert(C1EntityReadBody(12, &dst.ent, PRIOR) && cursor == end);
        assert(dst.left == 0x5a5a5a5au && dst.right == 0x5a5a5a5au);
        assert(!memcmp(&live, &dst.ent, sizeof(live)));
        total = end - 1;
        reject(PRIOR);
    }
    n = C1EntityEncodeBody(&live);
    assert(n > 0 && n <= sizeof(entityBuf));
    assert(C1SaveDecodeBytes(entityBuf, n, decoded, PRIOR) == PRIOR);
    assert(!memcmp(decoded, prior, SLOT));
    assert(!memcmp(decoded + SLOT, zero, SLOT));
    assert(!memcmp(decoded + 2 * SLOT, prior + 2 * SLOT, PRIOR - 2 * SLOT));
    memset(prior + SLOT, 0, SLOT);
    pack(prior, PRIOR);
    assert(total == n + 4 && !memcmp(stream + 4, entityBuf, n));
}

int main(void) {
    byte prior[PRIOR + 1] = {0};
    int i;
    assert(sizeof(gentity_t) == 2000 && sizeof(entityShared_t) == 104 &&
           sizeof(sharedEntity_t) == 1232 && sizeof(entityState_t) == SLOT);
    for (i = 0; i < 4; i++) roundtrip(i);
    ver = SAVE_VERSION;
    pack(prior, PRIOR);
    reject(2000); reject(PRIOR - 1); reject(PRIOR + 1); reject(-1);
    total = 3; reject(PRIOR);
    pack(prior, PRIOR - 1); reject(PRIOR);
    pack(prior, PRIOR + 1); reject(PRIOR);
    for (i = -1; i <= 0; i++) {
        memcpy(stream, &i, 4); total = 4; reject(PRIOR);
    }
    i = 2 * PRIOR + 1; memcpy(stream, &i, 4); total = 4; reject(PRIOR);
    i = 1; memcpy(stream, &i, 4); total = 5;
    stream[4] = 0; reject(PRIOR);
    stream[4] = 0x80; reject(PRIOR);
    stream[4] = 0x7f; reject(PRIOR);
    puts("PASS v25 entity image, live layout and bounds");
    return 0;
}
"""


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--asan", action="store_true")
    args = parser.parse_args()
    save = (PROFILE / "game/g_save.c").read_text(encoding="utf-8")
    code = save[save.index("#define SAVE_ENCODE_COUNT_BYTES"):save.index("void G_Save_Decode(")]
    tail = save.index("enum {\n    C1_ENTITY_STATE_BYTES")
    code += save[tail:save.index("\n}", save.index("static int C1EntityReadBody(", tail)) + 2]
    write = save[save.index("void WriteEntity("):save.index("void ReadEntity(")]
    read = save[save.index("void ReadEntity("):save.index("void WriteCastState(")]
    assert write.index("WriteField1( gentityFields_18") < write.index("C1EntityEncodeBody(") < write.index("WriteField2(")
    assert read.index("C1EntityReadBody(") < read.index("ReadField(") < read.index("memcpy( ent, &temp, sizeof( *ent ) )")
    assert "i = C1_ENTITY_DISK_BYTES;" in save and "size != C1_ENTITY_DISK_BYTES" in save
    assert "memcpy( ent, &temp, size )" not in read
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
