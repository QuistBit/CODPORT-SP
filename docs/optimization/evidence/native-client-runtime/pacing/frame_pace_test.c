#include <assert.h>
#include <stddef.h>
#include <stdio.h>

#define _WIN32 1
#ifndef _M_IX86
#define _M_IX86 1
#endif
typedef unsigned long DWORD;
#define QS_ALLINPUT 127
#define MWMO_INPUTAVAILABLE 4
#define WAIT_FAILED ((DWORD)-1)
#define FRAME_PHASE_CAP_BLOCK 17

typedef struct { unsigned capture; int row; } frameTraceToken_t;
static unsigned waits, sleeps, lastTimeout, enterCount, leaveCount;
static DWORD waitResult;
static frameTraceToken_t CL_FrameTraceEnter(unsigned phase) {
    frameTraceToken_t token = {1, 0};
    assert(phase == FRAME_PHASE_CAP_BLOCK);
    ++enterCount;
    return token;
}
static void CL_FrameTraceLeave(frameTraceToken_t token, unsigned phase) {
    assert(token.capture == 1 && phase == FRAME_PHASE_CAP_BLOCK);
    ++leaveCount;
}
static DWORD MsgWaitForMultipleObjectsEx(unsigned count, void *handles, DWORD timeout, unsigned flags, unsigned mode) {
    assert(count == 0 && handles == NULL && timeout >= 1 && timeout <= 4);
    assert(flags == QS_ALLINPUT && mode == MWMO_INPUTAVAILABLE);
    ++waits;
    lastTimeout = timeout;
    return waitResult;
}
static void Sleep(DWORD timeout) {
    assert(timeout == lastTimeout);
    ++sleeps;
}

#include "frame_pace_extract.inc"

int main(void) {
    for (int rate = 60; rate <= 120; rate += 30) {
        int rem = 0, duration = 0;
        for (int frame = 0; frame < rate; ++frame) {
            int step = Com_LocalFramePeriod(rate, &rem);
            assert(step == 1000 / rate || step == 1000 / rate + 1);
            duration += step;
        }
        assert(duration == 1000 && rem == 0);
    }

    Com_WaitLocalFrameEvents(16);
    assert(waits == 1 && lastTimeout == 4 && !sleeps);
    waitResult = 258;
    Com_WaitLocalFrameEvents(1);
    assert(waits == 2 && lastTimeout == 1 && !sleeps);
    waitResult = WAIT_FAILED;
    Com_WaitLocalFrameEvents(3);
    assert(waits == 3 && lastTimeout == 3 && sleeps == 1);
    assert(enterCount == 3 && leaveCount == 3);
    puts("60/90/120 fractional periods and event/timer/failure wakes verified.");
    return 0;
}
