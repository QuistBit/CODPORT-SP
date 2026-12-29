#include "sv_cod1_dobj_frame_work.h"

/* GAME owns the stage and entity cursor. ENGINE owns the publication time.
 * A renderer opportunity is single-use, including stereo and nested redraws. */
static struct {
    qboolean supported, running, readyForTail, sealed;
    int step, target, offeredStep, offeredBudget;
    unsigned offeredAt, started, partialCalls, repeated, finished, barriers, visits;
} svFrameSlice;
static int svFrameSliceDrainMsec;

/* One generation per actual full or budgeted GAME execution. The original
 * changes its skeleton stamp before GAME 11 in either mode, even for
 * successive entries with the same logical time. */
static uint64_t svDObjWorkGeneration;
static struct {
    svCod1DObjFrameWork_t receipt;
    vm_t *vm;
} svDObjFrameWork;

/* ClientThink runs between GAME frames. Only a completed frame with
 * published trees can back a collision read at its exact server time. */
static struct {
    svCod1DObjFrameWork_t committed;
    vm_t *vm;
    uint64_t generation;
    int inCommand;
} svDObjInput;

static void SV_ClearDObjFrameWork(void) {
    memset(&svDObjInput,0,sizeof(svDObjInput));
    svDObjFrameWork.receipt.generation = 0;
    svDObjFrameWork.vm = NULL;
}

svCod1DObjFrameWork_t SV_Cod1DObjFrameWorkCurrent(void) {
    svCod1DObjFrameWork_t inactive = {0};
    if (!svDObjFrameWork.receipt.generation || !svFrameSlice.running ||
        svDObjFrameWork.vm != gvm || svDObjFrameWork.vm != currentVM ||
        svDObjFrameWork.receipt.serverId != sv.serverId ||
        sv.state != SS_GAME || sv.restarting)
        return inactive;
    return svDObjFrameWork.receipt;
}

static int SV_CommandPoseCurrent(void) {
    return svDObjInput.committed.generation && svDObjInput.vm == gvm && gvm &&
        gvm->dllHandle && gvm->entryPoint && !svFrameSlice.step && !svFrameSlice.running &&
        svDObjInput.committed.serverId == sv.serverId && svDObjInput.committed.gameTime == svs.time &&
        sv.state == SS_GAME && !sv.restarting && sv_gametype &&
        sv_gametype->integer == GT_SINGLE_PLAYER && CM_HasV59();
}

/* The snapshot path reads only the previously committed local frame. */
int SV_Cod1CommittedScriptTick(void) {
    return !svDObjInput.inCommand && SV_CommandPoseCurrent() ?
        svDObjInput.committed.gameTime : -1;
}

svCod1DObjFrameWork_t SV_Cod1DObjPoseWorkCurrent(void) {
    svCod1DObjFrameWork_t work = {0};
    if (!svDObjInput.inCommand)
        return SV_Cod1DObjFrameWorkCurrent();
    if (svDObjInput.generation && currentVM == gvm && SV_CommandPoseCurrent()) {
        work = svDObjInput.committed;
        work.command = GAME_CLIENT_THINK;
        work.generation = svDObjInput.generation;
    }
    return work;
}

void SV_Cod1GameClientThink(int clientNum) {
    /* Nested commands retire the outer read. No work remains on return. */
    int nested = svDObjInput.inCommand;
    svDObjInput.inCommand = 1;
    svDObjInput.generation = 0;
    if (!nested && clientNum == 0 && SV_CommandPoseCurrent() && svDObjWorkGeneration != UINT64_MAX) {
        svDObjInput.generation = ++svDObjWorkGeneration;
    }
#if defined(COD1_ACTOR_TELEMETRY) && COD1_ACTOR_TELEMETRY
    uint64_t atTHINK=nested?0:C1AT_Clock();
#endif
    VM_Call(gvm,GAME_CLIENT_THINK,clientNum);
#if defined(COD1_ACTOR_TELEMETRY) && COD1_ACTOR_TELEMETRY
    if(!nested)C1AT_Span(C1AT_THINK,atTHINK);
#endif
    svDObjInput.inCommand = nested;
    svDObjInput.generation = 0;
}

static int SV_CallDObjFrameWork(int command, int time, int budget) {
    int result;
    svDObjInput.committed.generation = svDObjInput.generation = 0;
    /* A nested execution cannot borrow or reinstate the outer receipt. */
    if (svDObjFrameWork.receipt.generation) {
        SV_ClearDObjFrameWork();
    } else if ((command == GAME_RUN_FRAME || command == GAME_RUN_FRAME_SLICE) &&
               gvm && gvm->dllHandle && gvm->entryPoint &&
               sv.state == SS_GAME && !sv.restarting &&
               sv_gametype && sv_gametype->integer == GT_SINGLE_PLAYER &&
               CM_HasV59() && svDObjWorkGeneration != UINT64_MAX) {
        svDObjFrameWork.vm = gvm;
        svDObjFrameWork.receipt.generation = ++svDObjWorkGeneration;
        svDObjFrameWork.receipt.serverId = sv.serverId;
        svDObjFrameWork.receipt.gameTime = time;
        svDObjFrameWork.receipt.command = command;
    }
    if (command == GAME_RUN_FRAME_SLICE)
        result = VM_Call(gvm, command, time, budget);
    else
        result = VM_Call(gvm, command, time);
    /* The VM has returned, so currentVM may already be restored. Only
     * the unchanged physical owner may transfer on actual completion. */
    if (result == COD1_FRAME_DONE && svFrameSlice.running &&
        svDObjFrameWork.receipt.generation && svDObjFrameWork.vm == gvm &&
        svDObjFrameWork.receipt.serverId == sv.serverId && sv.state == SS_GAME &&
        !sv.restarting && svDObjFrameWork.receipt.gameTime == time &&
        svDObjFrameWork.receipt.command == command) {
        svCod1DObjFrameWork_t published = svDObjFrameWork.receipt;
        vm_t *owner = gvm;
        SV_ClearDObjFrameWork();
        if (!SV_Cod1TransferEntityTrees())
            Com_Error(ERR_DROP, "Entity tree transfer refused at completed frame %d", time);
        else if (owner == gvm && published.serverId == sv.serverId && !sv.restarting &&
                 sv.state == SS_GAME && svDObjWorkGeneration == published.generation) {
            svDObjInput.committed = published;
            svDObjInput.vm = owner;
        }
    } else SV_ClearDObjFrameWork();
    return result;
}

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
#if defined(COD1_ACTOR_TELEMETRY) && COD1_ACTOR_TELEMETRY
    uint64_t atSLICE=C1AT_Clock();
#endif
    result = SV_CallDObjFrameWork(GAME_RUN_FRAME_SLICE, svFrameSlice.target, budget);
#if defined(COD1_ACTOR_TELEMETRY) && COD1_ACTOR_TELEMETRY
    C1AT_Span(C1AT_SLICE,atSLICE);
#endif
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
#if defined(COD1_ACTOR_TELEMETRY) && COD1_ACTOR_TELEMETRY
    uint64_t atBARRIER=C1AT_Clock();
#endif
    SV_CallDObjFrameWork(GAME_RUN_FRAME, svFrameSlice.target, 0);
#if defined(COD1_ACTOR_TELEMETRY) && COD1_ACTOR_TELEMETRY
    C1AT_Span(C1AT_BARRIER,atBARRIER);
#endif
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
        SV_CallDObjFrameWork(GAME_RUN_FRAME, svs.time, 0);
        svFrameSlice.running = qfalse;
    }
    if (svFrameSlice.step) ++svFrameSlice.finished;
    svFrameSlice.step = svFrameSlice.target = 0;
    svFrameSlice.readyForTail = svFrameSlice.sealed = qfalse;
}
