#ifndef SND_COD1_SOFTWARE_ROOMS_H
#define SND_COD1_SOFTWARE_ROOMS_H
/* E0191. Read the local installation's matching 26 room records as data.
 * No library load, imported function or table retained outside this device. */
#include <stdio.h>
#include "snd_cod1_software_core.h"
_Static_assert(sizeof(C1SWRoom) == 16, "unexpected room width");
static uint32_t C1SW_U32(const unsigned char *p) {
    uint32_t n;
    memcpy(&n, p, 4);
    return n;
}
static int C1SW_LoadRooms(const char *base, C1SWRoom *out) {
    char path[MAX_OSPATH];
    FILE *f;
    unsigned char *raw = NULL;
    long bytes;
    unsigned i, j, pe, sections, opt, table = 0;
    uint32_t crc = ~0u;
    int ok = 0;
    C1SWRoom rows[26];
    if (!out || !base || !*base || strlen(base) > sizeof(path) - 14)
        return 0;
    snprintf(path, sizeof(path), "%s/mss32.dll", base);
    f = fopen(path, "rb");
    if (!f)
        return 0;
    if (fseek(f, 0, SEEK_END) || (bytes = ftell(f)) != 370688 || fseek(f, 0, SEEK_SET))
        goto done;
    raw = malloc((size_t)bytes);
    if (!raw || fread(raw, 1, (size_t)bytes, f) != (size_t)bytes)
        goto done;
    for (i = 0; i < (unsigned)bytes; i++) {
        crc ^= raw[i];
        for (j = 0; j < 8; j++)
            crc = (crc >> 1) ^ (0xedb88320u & (0u - (crc & 1)));
    }
    if (~crc != 0x3e413b95u || raw[0] != 'M' || raw[1] != 'Z')
        goto done;
    pe = C1SW_U32(raw + 0x3c);
    if (pe > (unsigned)bytes - 256 || memcmp(raw + pe, "PE\0\0", 4))
        goto done;
    sections = raw[pe + 6] | raw[pe + 7] << 8;
    opt = raw[pe + 20] | raw[pe + 21] << 8;
    if (!sections || sections > 96 || pe + 24 + opt + sections * 40 > (unsigned)bytes)
        goto done;
    for (i = 0; i < sections; i++) {
        const unsigned char *s = raw + pe + 24 + opt + i * 40;
        unsigned va = C1SW_U32(s + 12), size = C1SW_U32(s + 16), at = C1SW_U32(s + 20);
        if (va <= 0x55838 && 0x55838 - va <= size && 416 <= size - (0x55838 - va) &&
            at <= (unsigned)bytes && 0x55838 - va + 416 <= (unsigned)bytes - at) {
            table = at + 0x55838 - va;
            break;
        }
    }
    if (!table)
        goto done;
    memcpy(rows, raw + table, sizeof(rows));
    for (i = 0; i < 26; i++) {
        C1SWRoom *p = rows + i;
        if (!(p->wet >= 0 && p->wet <= 4 && p->time > .0001f && p->time < 100 && p->damping >= 0 &&
              p->damping <= 4 && p->predelay >= 0 && p->predelay < .5f))
            goto done;
    }
    memcpy(out, rows, sizeof(rows));
    ok = 1;
done:
    free(raw);
    fclose(f);
    return ok;
}
static int C1SW_RoomIndex(const char *s) {
    static const char *names[] = {
        "generic",    "paddedcell",    "room",       "bathroom",  "livingroom", "stoneroom",
        "auditorium", "concerthall",   "cave",       "arena",     "hangar",     "carpetedhallway",
        "hallway",    "stonecorridor", "alley",      "forest",    "city",       "mountains",
        "quarry",     "plain",         "parkinglot", "sewerpipe", "underwater", "drugged",
        "dizzy",      "psychotic"};
    int i;
    if (!s)
        return 0;
    if (*s >= '0' && *s <= '9') {
        for (i = 0; *s >= '0' && *s <= '9'; s++) {
            i = i * 10 + (*s - '0');
            if (i >= 26)
                return 0;
        }
        return i;
    }
    for (i = 0; i < 26; i++) {
        const char *name = names[i], *p = s;
        while (*p && *name) {
            int v = (*p >= 'A' && *p <= 'Z') ? *p + ('a' - 'A') : *p;
            if (v != *name)
                break;
            name++;
            p++;
        }
        if (!*p && !*name)
            return i;
    }
    return 0;
}
#endif
