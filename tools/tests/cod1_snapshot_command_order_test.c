/* Host fixtures around the actual SP/MP CG_ProcessSnapshots and reliable sequence. */
#include <assert.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include "../../src/qcommon/cod1_snapshot_draw.h"

typedef int qboolean;
enum { qfalse, qtrue };
enum { GT_SINGLE_PLAYER = 2, GT_OTHER, EF_TELEPORT_BIT = 4, PMF_FOLLOW = 8,
       SNAPFLAG_SERVERCOUNT = 16, SNAPFLAG_NOT_ACTIVE = 32 };
typedef struct { int clientNum, eFlags, pm_flags; } playerState_t;
typedef struct { int number, eFlags, marker; } entityState_t;
typedef struct {
    int serverCommandSequence, serverTime, numEntities, snapFlags;
    playerState_t ps;
    entityState_t entities[1];
} snapshot_t;
typedef struct { entityState_t currentState,nextState; int currentValid,interpolate; } centity_t;
static struct {
    snapshot_t *snap,*nextSnap;
    int time,latestSnapshotTime,latestSnapshotNum,thisFrameTeleport,nextFrameTeleport,demoPlayback;
} cg;
static struct { int gametype,serverCommandSequence,processedSnapshotNum; } cgs;
static struct { int integer; } cg_nopredict,cg_synchronousClients;
static centity_t cg_entities[4];
static snapshot_t first,second,third,*incoming;
enum { KEEP, CLEAR_BOTH, REPLACE_CURRENT, REPLACE_NEXT, CHANGE_MAP, REUSE_SLOT };
static int reentry,current_command,read_sequence[8],read_count,dispatch_count;
static unsigned cg_snapshotEpoch;
typedef int frameTraceToken_t;
enum { FRAME_PHASE_SNAPSHOT_APPLY };
static int applyScope,visits,restoreInTrap,paceVisits,visitsAtPace;
static frameTraceToken_t CG_FrameTraceEnter(int phase) { assert(phase==FRAME_PHASE_SNAPSHOT_APPLY&&!applyScope); return ++applyScope; }
static void CG_FrameTraceLeave(int token,int phase) { assert(token==1&&phase==FRAME_PHASE_SNAPSHOT_APPLY&&applyScope==1);--applyScope; }
static int trap_SnapshotPartial(void) {
    assert(!applyScope && cg.snap && cg.nextSnap && cg.snap!=cg.nextSnap && cgs.serverCommandSequence==22);
    ++visits;
    if(restoreInTrap==1){++cg_snapshotEpoch;cg.snap=&third;cg.nextSnap=NULL;}
    return restoreInTrap==2 ? -1 : 0;
}
static int trap_SnapshotPace(void) {
    assert(!applyScope);
    visitsAtPace = visits;
    ++paceVisits;
    return 0;
}
static int popup_count,paused,solids,converted,transitions,setup_at_popup;
static qboolean CG_SetNextSnap(snapshot_t *snap);

static void CG_Error(const char *msg) { fprintf(stderr,"%s\n",msg); abort(); }
static void BG_PlayerStateToEntityState(playerState_t *ps,entityState_t *es,qboolean snap) {
    (void)snap;
    es->number=ps->clientNum;
    ++converted;
}
static void CG_TransitionEntity(centity_t *cent) {
    cent->currentState=cent->nextState; cent->currentValid=qtrue; ++transitions;
}
static void CG_TransitionPlayerState(playerState_t *p,playerState_t *old) { (void)p; (void)old; }
static void CG_BuildSolidList(void) { ++solids; }
static void trap_GetCurrentSnapshotNumber(int *latest,int *server_time) {
    *latest=incoming ? incoming->serverTime : cg.latestSnapshotNum;
    *server_time=*latest;
}
static snapshot_t *CG_ReadNextSnapshot(void) {
    snapshot_t *const next=incoming;
    incoming=NULL; return next;
}
static void CG_SetInitialSnapshot(snapshot_t *s) { cg.snap=s; }
static int trap_Argc(void) { return 1; }
static const char *CG_Argv(int n) { (void)n; return ""; }
static void CG_Fade(int a,int b,int c,int d,int e,int f) {
    (void)a;(void)b;(void)c;(void)d;(void)e;(void)f;abort();
}
static void trap_UI_Popup(const char *name) {
    assert(strcmp(name,"victoryscreen")==0 && cg.snap==&first && cg.nextSnap==&second);
    ++popup_count; paused=1; setup_at_popup=solids;
    switch(reentry) {
    case CLEAR_BOTH: cg.snap=NULL; cg.nextSnap=NULL; break;
    case REPLACE_CURRENT: cg.snap=&third; break;
    case REPLACE_NEXT: assert(CG_SetNextSnap(&third)); break;
    case CHANGE_MAP: ++cg_snapshotEpoch; break;
    case REUSE_SLOT: ++cgs.processedSnapshotNum; break;
    }
}
#include "cg_cod1_mission_transition.inc"
static qboolean trap_GetServerCommand(int sequence) {
    assert(read_count < (int)(sizeof(read_sequence)/sizeof(read_sequence[0])));
    read_sequence[read_count++]=sequence;
    current_command=sequence;
    return sequence!=20; /* This reliable number was consumed by the host. */
}
static void CG_ServerCommand(void) {
    ++dispatch_count;
    if(current_command==22) assert(CG_Cod1MissionServerCommand("openvictoryscreen"));
    else assert(current_command==21 || current_command==23);
}
#include "snapshot_command_order.inc"

static void setup(int game,int callback) {
    memset(&cg,0,sizeof(cg)); memset(&cgs,0,sizeof(cgs)); memset(cg_entities,0,sizeof(cg_entities));
    first=(snapshot_t){0}; second=(snapshot_t){0}; third=(snapshot_t){0};
    first.serverTime=1000; first.serverCommandSequence=19;
    second.serverTime=1050; second.serverCommandSequence=22;
    third.serverTime=1100; third.serverCommandSequence=23;
    first.numEntities=second.numEntities=third.numEntities=1;
    first.entities[0]=(entityState_t){1,0,10}; second.entities[0]=(entityState_t){1,0,20};
    third.entities[0]=(entityState_t){1,0,30};
    cg_entities[1].currentState=first.entities[0]; cg_entities[1].currentValid=qtrue;
    cg.snap=&first; cg.time=1025; incoming=&second; cgs.gametype=game;
    cgs.serverCommandSequence=19; reentry=callback;
    read_count=dispatch_count=popup_count=paused=solids=converted=transitions=0; setup_at_popup=-1;
}
static void check_sequence(int last) {
    int i; assert(read_count==last-19 && cgs.serverCommandSequence==last);
    for(i=0;i<read_count;++i) assert(read_sequence[i]==20+i);
    assert(dispatch_count==read_count-1);
}
static void sp_pause(void) {
    setup(GT_SINGLE_PLAYER,KEEP);
    CG_ProcessSnapshots();
    assert(paused && popup_count==1 && setup_at_popup==0 && cg.time<second.serverTime);
    assert(cg.snap==&first && cg.nextSnap==&second && cg_entities[1].currentState.marker==10);
    check_sequence(22);
    CG_ProcessSnapshots(); /* Another presentation while the next GAME tick is held. */
    assert(CG_SetNextSnap(&second)); /* Reinstall the exact same accepted reliable sequence. */
    assert(paused && popup_count==1 && transitions==0); check_sequence(22);
    paused=0; cg.time=second.serverTime; CG_ProcessSnapshots();
    assert(cg.snap==&second && !cg.nextSnap && transitions==1 && cg_entities[1].currentState.marker==20);
    incoming=&third; cg.time=1075; CG_ProcessSnapshots();
    assert(cg.nextSnap==&third && cg.snap==&second && popup_count==1); check_sequence(23);
}
static void multiplayer(void) {
    setup(GT_OTHER,KEEP);
    CG_ProcessSnapshots();
    assert(!paused && !read_count && cg.snap==&first && cg.nextSnap==&second);
    cg.time=second.serverTime; CG_ProcessSnapshots();
    assert(paused && popup_count==1 && setup_at_popup==1 && cg.snap==&second);
    assert(transitions==1 && cg_entities[1].currentState.marker==20); check_sequence(22);
}
static void reentrant(int mode) {
    setup(GT_SINGLE_PLAYER,mode);
    CG_ProcessSnapshots();
    assert(popup_count==1 && transitions==0 && cg_entities[1].currentState.marker==10);
    if(mode==REPLACE_NEXT) {
        assert(cg.snap==&first && cg.nextSnap==&third && cg_entities[1].nextState.marker==30);
        assert(solids==1 && converted==1); check_sequence(23);
    } else {
        assert((mode==CLEAR_BOTH && !cg.snap && !cg.nextSnap) ||
               (mode==REPLACE_CURRENT && cg.snap==&third && cg.nextSnap==&second));
        assert(!solids && !converted && cg_entities[1].nextState.marker==0); check_sequence(22);
    }
}
int main(void) {
    sp_pause(); multiplayer(); reentrant(CLEAR_BOTH); reentrant(REPLACE_CURRENT); reentrant(REPLACE_NEXT);
    setup(GT_SINGLE_PLAYER,KEEP);
    assert(CG_ApplyFrameSnapshots(qfalse)&&!visits&&popup_count==1);
    assert(CG_ApplyFrameSnapshots(qtrue)&&visits==1);
    restoreInTrap=1;assert(!CG_ApplyFrameSnapshots(qtrue)&&visits==2);restoreInTrap=0;
    setup(GT_SINGLE_PLAYER,KEEP);incoming=NULL;
    assert(CG_ApplyFrameSnapshots(qtrue)&&visits==2);
    setup(GT_SINGLE_PLAYER,CHANGE_MAP);
    assert(!CG_ApplyFrameSnapshots(qtrue)&&visits==2);
    setup(GT_SINGLE_PLAYER,REPLACE_NEXT);
    assert(!CG_ApplyFrameSnapshots(qtrue)&&visits==2);
    setup(GT_SINGLE_PLAYER,REUSE_SLOT);
    assert(!CG_ApplyFrameSnapshots(qtrue)&&visits==2);
    setup(GT_OTHER,KEEP);assert(CG_ApplyFrameSnapshots(qtrue)&&visits==2);
    setup(GT_SINGLE_PLAYER,KEEP);restoreInTrap=2;
    assert(!CG_ApplyFrameSnapshots(qtrue)&&visits==3);
    setup(GT_SINGLE_PLAYER,KEEP);restoreInTrap=0;
    assert(CG_ApplyFrameSnapshots(C1_DRAW_DEFERRED_PACE) && visits==4 && paceVisits==1 && visitsAtPace==4);
    setup(GT_SINGLE_PLAYER,KEEP);incoming=NULL;
    assert(CG_ApplyFrameSnapshots(C1_DRAW_DEFERRED_PACE) && visits==4 && paceVisits==2);
    setup(GT_SINGLE_PLAYER,CHANGE_MAP);
    assert(!CG_ApplyFrameSnapshots(C1_DRAW_DEFERRED_PACE) && visits==4 && paceVisits==2);
    setup(GT_SINGLE_PLAYER,KEEP);restoreInTrap=2;
    assert(!CG_ApplyFrameSnapshots(C1_DRAW_DEFERRED_PACE) && visits==5 && paceVisits==2);
    puts("snapshot reliable order: SP next, pause/resume, exactly once, MP transition, 3 reentrant cases passed");
    puts("CG partial: context after reliable, missing B, outer permission, MP and epoch/pointer replacement passed");
    puts("CG deferred pace: distinct B -> partial then pace; absent B -> pace; stale -> host fallback passed");
    return 0;
}
