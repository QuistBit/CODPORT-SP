#ifndef COD1_CLIENT_FRAME_SCOPES_H
#define COD1_CLIENT_FRAME_SCOPES_H

#include <stdint.h>

/* Synchronous CPU wall intervals. Each elapsed count belongs to the innermost
 * active scope on this thread. GPU time requires a separate clock. */
enum {
    FRAME_PHASE_INPUT, FRAME_PHASE_USERCMD, FRAME_PHASE_SNAPSHOT_DECODE,
    FRAME_PHASE_SERVER, FRAME_PHASE_CAP_POLL, FRAME_PHASE_DRAW_WAIT,
    FRAME_PHASE_CGAME, FRAME_PHASE_RENDER_SCENE, FRAME_PHASE_BACKEND,
    FRAME_PHASE_GL_FINISH, FRAME_PHASE_SWAP,
    FRAME_PHASE_SNAPSHOT_APPLY, FRAME_PHASE_CAMERA, FRAME_PHASE_ENTITIES,
    FRAME_PHASE_ANIM_TREE, FRAME_PHASE_SKELETON, FRAME_PHASE_COUNT
};

typedef struct {
    unsigned capture;
    int row;
} frameTraceToken_t;

typedef struct {
    uint64_t self[FRAME_PHASE_COUNT], previous;
    unsigned stack[12], depth;
} frameTraceScopes_t;

static inline int FrameTraceEnter(frameTraceScopes_t *scopes, unsigned phase, uint64_t now) {
    if (phase >= FRAME_PHASE_COUNT || scopes->depth == sizeof(scopes->stack) / sizeof(scopes->stack[0]))
        return 0;
    if (scopes->depth)
        scopes->self[scopes->stack[scopes->depth - 1]] += now - scopes->previous;
    scopes->stack[scopes->depth++] = phase;
    scopes->previous = now;
    return 1;
}

static inline int FrameTraceLeave(frameTraceScopes_t *scopes, unsigned phase, uint64_t now) {
    if (!scopes->depth || scopes->stack[scopes->depth - 1] != phase)
        return 0;
    scopes->self[phase] += now - scopes->previous;
    --scopes->depth;
    scopes->previous = now;
    return 1;
}

frameTraceToken_t CL_FrameTraceEnter(unsigned phase);
void CL_FrameTraceLeave(frameTraceToken_t token, unsigned phase);
void CL_FrameTraceActor(int entityNum);
int CL_FrameTraceWaitBegin(unsigned lastPresentEnd, unsigned delay, unsigned entryMsec);
void CL_FrameTraceSleepBegin(unsigned requestedMsec);
void CL_FrameTraceSleepEnd(void);
void CL_FrameTraceWaitEnd(unsigned exitMsec, unsigned spins);
void CL_FrameTraceBeforeDraw(void);
frameTraceToken_t CG_FrameTraceEnter(unsigned phase);
void CG_FrameTraceLeave(frameTraceToken_t token, unsigned phase);

#endif
