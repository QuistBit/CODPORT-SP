/* A draw reached from CL_Frame can spend one server offer. Loading, console
 * redraws and nested VM calls never inherit the outer draw's permission. */
static qboolean clSnapshotPartialSupported, clSnapshotPaceSupported;
static cvar_t *clSnapshotPartial;
static unsigned clSliceSequence, clSliceDraw;
static struct {
    unsigned token, paceToken;
    int frame, serverId;
    vm_t *owner;
} clSliceOffer;

static qboolean CL_UseSnapshotPartial(void) {
    return clSnapshotPartialSupported && clSnapshotPartial->integer;
}

int CL_SnapshotDrawMode(void) {
    if (!CL_UseSnapshotPartial()) return C1_DRAW_RAW;
    if (clSnapshotPartial->integer == C1_DRAW_DEFERRED_PACE && clSnapshotPaceSupported &&
        clc.netchan.remoteAddress.type == NA_LOOPBACK &&
        CL_CanRunLocalFrameSlice() && Com_DeferLocalDrawPace())
        return C1_DRAW_DEFERRED_PACE;
    return C1_DRAW_PARTIAL;
}

static void CL_ResetSnapshotPartial(void) {
    clSnapshotPartialSupported = clSnapshotPaceSupported = qfalse;
    clSliceOffer.token = clSliceOffer.paceToken = clSliceDraw = 0;
    clSliceOffer.owner = NULL;
}

static void CL_InitSnapshotPartial(void) {
    CL_ResetSnapshotPartial();
    clSnapshotPartial = Cvar_Get("cl_cod1SnapshotPartial", "0", CVAR_TEMP);
    clSnapshotPartialSupported = VM_Call(cgvm, CG_COD1_STATE_ABI,
        CG_SNAPSHOT_PARTIAL_ABI, ~CG_SNAPSHOT_PARTIAL_ABI) == CG_SNAPSHOT_PARTIAL_ABI;
    if (clSnapshotPartialSupported)
        clSnapshotPaceSupported = VM_Call(cgvm, CG_COD1_STATE_ABI,
            CG_SNAPSHOT_PACE_ABI, ~CG_SNAPSHOT_PACE_ABI) == CG_SNAPSHOT_PACE_ABI;
}

static void CL_EnterSnapshotDraw(int drawMode) {
    clSliceDraw = 0;
    if (!drawMode || !CL_UseSnapshotPartial() || !CL_CanRunLocalFrameSlice()) return;
    if (++clSliceSequence == 0) ++clSliceSequence;
    clSliceOffer.frame = cls.framecount;
    clSliceOffer.serverId = cl.serverId;
    clSliceOffer.owner = cgvm;
    clSliceDraw = clSliceOffer.token = clSliceSequence;
    clSliceOffer.paceToken = drawMode == C1_DRAW_DEFERRED_PACE ? clSliceDraw : 0;
}

static qboolean CL_SnapshotDrawCurrent(unsigned draw) {
    return clSliceDraw == draw && clSliceOffer.owner == cgvm && currentVM == cgvm &&
        clSliceOffer.frame == cls.framecount && clSliceOffer.serverId == cl.serverId;
}

static int CL_VisitSnapshotPartial(void) {
    unsigned draw = clSliceDraw;
    frameTraceToken_t trace;
    if (!draw || clSliceOffer.token != draw) return 0;
    clSliceOffer.token = 0;
    if (!CL_SnapshotDrawCurrent(draw)) return -1;
    if (!CL_UseSnapshotPartial() || !CL_CanRunLocalFrameSlice()) return 0;
    trace = CL_FrameTraceEnter(FRAME_PHASE_SERVER);
    SV_RunClientFrameSlice();
    CL_FrameTraceLeave(trace, FRAME_PHASE_SERVER);
    return CL_SnapshotDrawCurrent(draw) ? 0 : -1;
}

static int CL_VisitSnapshotPace(void) {
    unsigned draw = clSliceDraw;
    if (!draw || clSliceOffer.paceToken != draw) return 0;
    clSliceOffer.paceToken = clSliceOffer.token = 0;
    if (!CL_SnapshotDrawCurrent(draw)) return -1;
    Com_FinishDeferredDrawPace();
    return 0;
}
