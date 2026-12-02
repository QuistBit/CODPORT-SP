#include <assert.h>
#include <stdio.h>
#include "../../../src/qcommon/cod1_client_frame_scopes.h"

int main(void) {
    frameTraceScopes_t scopes = {0};
    assert(FrameTraceEnter(&scopes, FRAME_PHASE_CAP_POLL, 100));
    assert(FrameTraceEnter(&scopes, FRAME_PHASE_SERVER, 105));
    assert(FrameTraceEnter(&scopes, FRAME_PHASE_SNAPSHOT_DECODE, 111));
    assert(!FrameTraceLeave(&scopes, FRAME_PHASE_SERVER, 115));
    assert(FrameTraceLeave(&scopes, FRAME_PHASE_SNAPSHOT_DECODE, 121));
    assert(FrameTraceLeave(&scopes, FRAME_PHASE_SERVER, 123));
    assert(FrameTraceLeave(&scopes, FRAME_PHASE_CAP_POLL, 130));
    assert(scopes.depth == 0);
    assert(scopes.self[FRAME_PHASE_SNAPSHOT_DECODE] == 10);
    assert(scopes.self[FRAME_PHASE_SERVER] == 8);
    assert(scopes.self[FRAME_PHASE_CAP_POLL] == 12);
    assert(!FrameTraceEnter(&scopes, FRAME_PHASE_COUNT, 130));
    for (unsigned i = 0; i < 12; ++i)
        assert(FrameTraceEnter(&scopes, FRAME_PHASE_CGAME, 140 + i));
    assert(!FrameTraceEnter(&scopes, FRAME_PHASE_CGAME, 153));
    for (unsigned i = 0; i < 12; ++i)
        assert(FrameTraceLeave(&scopes, FRAME_PHASE_CGAME, 154 + i));
    assert(scopes.self[FRAME_PHASE_CGAME] == 25);
    assert(!FrameTraceLeave(&scopes, FRAME_PHASE_CGAME, 166));
    puts("Nested, repeated, full and mismatched client frame scopes verified");
    return 0;
}
