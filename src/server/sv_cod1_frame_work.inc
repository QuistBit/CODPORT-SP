void SV_Cod1GameClientThink(int clientNum) {
    VM_Call(gvm,GAME_CLIENT_THINK,clientNum);
}

/* GAME owns the stage and entity cursor. ENGINE owns the publication time.
 * A renderer opportunity is single-use, including stereo and nested redraws. */
static struct {
    qboolean supported, running, readyForTail, sealed;
    int step, target, offeredStep, offeredBudget;
    unsigned offeredAt, started, partialCalls, repeated, finished, barriers, visits;
} svFrameSlice;
static int svFrameSliceDrainMsec;

int SV_FrameSliceDrainMsec(void) {
    return svFrameSliceDrainMsec;
}

qboolean SV_FrameSlicePending(void) {
    return svFrameSlice.step != 0;
}

void SV_SetFrameSliceSupport(qboolean supported) {
    svFrameSlice.supported = supported;
}

/* Original GAME 10 latches the next time once. A subsequent usercmd can
 * enter GAME 6 before the first positive render budget or the full tail. */
static void SV_OpenUpcomingFrame(int step) {
    if (svFrameSlice.step || svFrameSlice.running) return;
    svFrameSlice.step = step;
    svFrameSlice.target = svs.time + step;
    svFrameSlice.visits = 0;
    ++svFrameSlice.started;
    svFrameSlice.running = qtrue;
    if (VM_Call(gvm, GAME_OPEN_FRAME, svFrameSlice.target) != 1)
        Com_Error(ERR_DROP, "GAME refused to open logical frame %d", svFrameSlice.target);
    svFrameSlice.running = qfalse;
}

static void SV_OfferFrameSlice(int step, int budget) {
    if (!svFrameSlice.readyForTail && !svFrameSlice.sealed) {
        svFrameSlice.offeredStep = step;
        svFrameSlice.offeredBudget = budget;
        svFrameSlice.offeredAt = (unsigned)Sys_Milliseconds();
    }
}

static void SV_ClearFrameOffer(void) {
    svFrameSlice.offeredStep = svFrameSlice.offeredBudget = 0;
}

static qboolean SV_CanOpenLocalFrame(void) {
    return svFrameSlice.supported && sv.state==SS_GAME && !sv.restarting &&
        !sv.restartTime && sv_gametype->integer==GT_SINGLE_PLAYER && svs.clients &&
        svs.clients[0].state==CS_ACTIVE && svs.clients[0].netchan.remoteAddress.type==NA_LOOPBACK;
}

void SV_RunClientFrameSlice(void) {
    int step = svFrameSlice.offeredStep;
    int budget = svFrameSlice.offeredBudget;
    int result, alreadyOpen;
    unsigned start, elapsed;
    SV_ClearFrameOffer();
    if (!step || svFrameSlice.running) return;
    /* Events or menu commands may have changed the local client between
     * the server offer and this physical draw. */
    if (!SV_CanOpenLocalFrame() || !Com_CanSmoothLocalFrame()) return;
    start = (unsigned)Sys_Milliseconds();
    alreadyOpen = SV_FrameSlicePending();
    if (alreadyOpen && start - svFrameSlice.offeredAt >= (unsigned)budget) return;
    SV_TickOpenPartial(SV_TickEntry(), step);
    SV_OpenUpcomingFrame(step);
    elapsed = (alreadyOpen ? start : (unsigned)Sys_Milliseconds()) - svFrameSlice.offeredAt;
    budget = elapsed < (unsigned)budget ? budget - (int)elapsed : 0;
    if (!budget) {
        svFrameSliceDrainMsec += (int)((unsigned)Sys_Milliseconds() - start);
        SV_TickYield();
        return;
    }
    svFrameSlice.running = qtrue;
    result = VM_Call(gvm, GAME_RUN_FRAME_SLICE, svFrameSlice.target, budget);
    svFrameSlice.running = qfalse;
    svFrameSliceDrainMsec += (int)((unsigned)Sys_Milliseconds() - start);
    if (svTickProbe.start) ++svTickProbe.partialCalls;
    ++svFrameSlice.partialCalls;
    if (++svFrameSlice.visits == 2) ++svFrameSlice.repeated;
    switch (result) {
    case COD1_FRAME_MORE: break;
    case COD1_FRAME_TAIL: svFrameSlice.readyForTail = qtrue; break;
    case COD1_FRAME_DONE: svFrameSlice.sealed = qtrue; break;
    default: Com_Error(ERR_DROP, "GAME_RUN_FRAME_SLICE returned %d", result);
    }
    SV_TickYield();
}

/* Synchronous VM/lifecycle services must see a complete GAME state. An
 * early barrier cannot charge a future step or dispatch its snapshot. */
void SV_FinishFrameSlice(void) {
    unsigned start;
    int ownsSegment;
    SV_ClearFrameOffer();
    if (!svFrameSlice.step || svFrameSlice.running || svFrameSlice.sealed) return;
    ownsSegment = !svTickProbe.start;
    if (ownsSegment) SV_TickOpenPartial(SV_TickEntry(), svFrameSlice.step);
    start = (unsigned)Sys_Milliseconds();
    svFrameSlice.running = qtrue;
    VM_Call(gvm, GAME_RUN_FRAME, svFrameSlice.target);
    svFrameSlice.running = qfalse;
    svFrameSlice.sealed = qtrue;
    ++svFrameSlice.barriers;
    svFrameSliceDrainMsec += (int)((unsigned)Sys_Milliseconds() - start);
    if (ownsSegment) SV_TickYield();
}

/* Called exactly once per matured logical step, after debiting its residual.
 * The ordinary due path and unbudgeted catch-up enter the very same tail. */
static void SV_RunDueFrame(void) {
    if (svFrameSlice.step && svs.time != svFrameSlice.target)
        Com_Error(ERR_DROP, "GAME frame time changed before publication");
    if (!svFrameSlice.sealed) {
        svFrameSlice.running = qtrue;
        VM_Call(gvm, GAME_RUN_FRAME, svs.time);
        svFrameSlice.running = qfalse;
    }
    if (svFrameSlice.step) ++svFrameSlice.finished;
    svFrameSlice.step = svFrameSlice.target = 0;
    svFrameSlice.readyForTail = svFrameSlice.sealed = qfalse;
}
