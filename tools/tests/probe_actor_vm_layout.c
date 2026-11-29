/* Run in an x86 Native Tools prompt. The timed loop is only the argv packing
 * expression from stack_call, with both arrays hot. No GAME handler runs. */
#include "../../src/game/cod1_gsc/gsc_fixture.c"
#define WIN32_LEAN_AND_MEAN
#include <windows.h>
/* The session links its normal console symbol even though the timed probe only copies values. */
void G_Printf(const char *fmt, ...) {
    va_list args;
    va_start(args, fmt);
    vfprintf(stderr, fmt, args);
    va_end(args);
}

static Value operands[MAX_PARAMS];
static Value arguments[MAX_PARAMS];

/* Volatile qualifier on the destination keeps each full struct write observable.
 * The measured interval includes the call and loop overhead at each arity. */
static __declspec(noinline) void pack_args(volatile Value *dst, const Value *src, int count) {
    for (int n = 0; n < count; ++n) {
        dst[n] = src[count - 1 - n];
    }
}

int main(void) {
    LARGE_INTEGER hz, a, b;
    const int arities[] = {0, 1, 4, 8, MAX_PARAMS};
    const int repetitions = 100000;
    printf("pointer=%zu Value=%zu str=%zu Local=%zu Frame=%zu StackFrame=%zu "
           "StackTask=%zu locals=%d argv=%zu\n", sizeof(void *), sizeof(Value),
           sizeof(operands[0].str), sizeof(Local), sizeof(Frame), sizeof(StackFrame),
           sizeof(StackTask), MAX_LOCALS, sizeof(arguments));
    if (sizeof(void *) != 4 || !QueryPerformanceFrequency(&hz)) return 1;
    for (int i = 0; i < MAX_PARAMS; ++i) memset(&operands[i], i + 1, sizeof(Value));
    for (int round = 0; round < 7; ++round) {
        for (int i = 0; i < 5; ++i) {
            int n = arities[round % 2 == 0 ? i : 4 - i];
            QueryPerformanceCounter(&a);
            for (int k = 0; k < repetitions; ++k) pack_args(arguments, operands, n);
            QueryPerformanceCounter(&b);
            for (int k = 0; k < n; ++k)
                if (memcmp(&arguments[k], &operands[n-1-k], sizeof(Value))) return 2;
            printf("round=%d argc=%d ns=%.3f\n", round, n,
                   (double)(b.QuadPart - a.QuadPart) * 1e9 / hz.QuadPart / repetitions);
        }
    }
    return 0;
}
