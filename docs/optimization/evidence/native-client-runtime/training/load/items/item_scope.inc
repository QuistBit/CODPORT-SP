/* Included once by CGAME's main TU, after its normal headers. */
#include "item_scope.h"
#ifndef I8_TEST
#ifdef _WINDOWS_
static long long I8_Time(void) { LARGE_INTEGER q; QueryPerformanceCounter(&q); return q.QuadPart; }
static long long I8_Frequency(void) { LARGE_INTEGER f; QueryPerformanceFrequency(&f); return f.QuadPart; }
#else
__declspec(dllimport) int __stdcall QueryPerformanceCounter(long long *);
__declspec(dllimport) int __stdcall QueryPerformanceFrequency(long long *);
static long long I8_Time(void) { long long q; QueryPerformanceCounter(&q); return q; }
static long long I8_Frequency(void) { long long f; QueryPerformanceFrequency(&f); return f; }
#endif
#endif

typedef struct { long long inclusive, own, bytes; unsigned calls, failed; } i8Total_t;
static i8Total_t i8Totals[MAX_ITEMS][I8_COUNT];
static struct { int code; long long entered, children; } i8Stack[64];
static int i8Recording, i8Invalid, i8Item, i8Depth;

static void I8_Start(void) {
    if (i8Recording) { i8Invalid = 1; return; }
    memset(i8Totals, 0, sizeof(i8Totals));
    i8Invalid = i8Item = i8Depth = 0;
    i8Recording = 1;
}
static void I8_Select(int item) {
    if (!i8Recording || i8Depth || item < 0 || item >= MAX_ITEMS) { i8Invalid = 1; return; }
    i8Item = item;
}
void I8_Enter(int code) {
    if (!i8Recording || i8Invalid) return;
    if (code < 0 || code >= I8_COUNT || i8Depth == 64) { i8Invalid = 1; return; }
    i8Stack[i8Depth].code = code;
    i8Stack[i8Depth].entered = I8_Time();
    i8Stack[i8Depth].children = 0;
    ++i8Depth;
}
void I8_Leave(int code, int failed, int requestedBytes) {
    long long elapsed;
    i8Total_t *total;
    if (!i8Recording || i8Invalid) return;
    if (!i8Depth || i8Stack[i8Depth-1].code != code) { i8Invalid = 1; return; }
    --i8Depth;
    elapsed = I8_Time() - i8Stack[i8Depth].entered;
    if (elapsed < i8Stack[i8Depth].children) { i8Invalid = 1; return; }
    total = &i8Totals[i8Item][code];
    ++total->calls;
    total->failed += failed != 0;
    total->inclusive += elapsed;
    total->own += elapsed - i8Stack[i8Depth].children;
    total->bytes += requestedBytes;
    if (i8Depth) i8Stack[i8Depth-1].children += elapsed;
}
int I8_ModelCode(const char *name) {
    if (name && (!strncmp(name, "cod1view", 8) || !strncmp(name, "cod1native", 10))) return I8_MODEL_VIEW;
    if (name && !strncmp(name, "xmodel/", 7)) return I8_MODEL_WORLD;
    return I8_MODEL_OTHER;
}
static void I8_Stop(void) {
    if (!i8Recording || i8Depth) i8Invalid = 1;
    i8Recording = 0;
}
#ifndef I8_TEST
static void I8_Report(const char *bits, int buildScript) {
    static const char *labels[I8_COUNT] = {"loading_string","item","loading_ui","view_registration",
        "alias_paths","alias_variants","grenade_feedback","renderer_view","renderer_world",
        "renderer_other","renderer_shader","sound","cgame_open","cgame_read"};
    int item, code;
    CG_Printf("[ITEM8] valid=%d freq=%.0f buildScript=%d bits=%s\n",
              !i8Invalid, (double)I8_Frequency(), buildScript, bits);
    if (i8Invalid) return;
    for (item = 0; item < MAX_ITEMS; ++item) {
        for (code = 0; code < I8_COUNT; ++code) {
            const i8Total_t *t = &i8Totals[item][code];
            if (t->calls) CG_Printf("[ITEM8] row=%d class=%s op=%s calls=%u failed=%u bytes=%.0f incl=%.0f own=%.0f\n",
                item, item ? bg_itemlist[item].classname : "screen", labels[code], t->calls, t->failed,
                (double)t->bytes, (double)t->inclusive, (double)t->own);
        }
    }
}
#endif
