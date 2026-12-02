/* Exercise the actual ENGINE grant owner with controllable VM and client state. */
#include <assert.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include "../../src/qcommon/cod1_snapshot_draw.h"
typedef int qboolean;
typedef struct {int integer;} cvar_t;
typedef struct {int id;} vm_t;
typedef int frameTraceToken_t;
enum {qfalse,qtrue,FRAME_PHASE_SERVER,FRAME_PHASE_DRAW_WAIT,CVAR_TEMP,CG_COD1_STATE_ABI,NA_LOOPBACK};
static vm_t cg,ambient,*cgvm=&cg,*currentVM=&cg;
static struct {int framecount; struct {int stereoEnabled;} glconfig;} cls;
static struct {int serverId;} cl;
static struct {struct {struct {int type;} remoteAddress;} netchan;} clc;
static cvar_t option;
static int current,active=1,grants,depth,changeMap;
static cvar_t *Cvar_Get(const char *name,const char *def,int flags){
    assert(!strcmp(name,"cl_cod1SnapshotPartial")&&!strcmp(def,"0")&&flags==CVAR_TEMP);return &option;
}
static int VM_Call(vm_t *vm,int op,int magic,int complement){
    assert(vm==cgvm&&op==CG_COD1_STATE_ABI&&complement==~magic);
    if (magic==CG_SNAPSHOT_PARTIAL_ABI) return current>=1 ? magic : -1;
    assert(magic==CG_SNAPSHOT_PACE_ABI);
    return current>=2 ? magic : -1;
}
static qboolean CL_CanRunLocalFrameSlice(void){return active;}
static int CL_FrameTraceEnter(int phase){assert((phase==FRAME_PHASE_SERVER || phase==FRAME_PHASE_DRAW_WAIT)&&depth==0);return ++depth;}
static void CL_FrameTraceLeave(int token,int phase){assert(token==1&&(phase==FRAME_PHASE_SERVER || phase==FRAME_PHASE_DRAW_WAIT)&&depth==1);--depth;}
static int now, serverDrain, serverCost, waits, lastDeadline;
static int Sys_Milliseconds(void) {return now;}
static int SV_FrameSliceDrainMsec(void) {return serverDrain;}
static void Com_WaitForLocalDraw(unsigned previousEnd,int delay) {
    ++waits;
    lastDeadline=(int)previousEnd+delay;
    if (now<lastDeadline) now=lastDeadline;
}
#include "snapshot_pace.inc"
static int CL_VisitSnapshotPartial(void);
static void SV_RunClientFrameSlice(void){assert(depth==1);++grants;now+=serverCost;serverDrain+=serverCost;assert(CL_VisitSnapshotPartial()==0);if(changeMap)++cl.serverId;}
#include "../../src/client/cl_cod1_snapshot_slice.inc"

enum {STEREO_CENTER, STEREO_LEFT, STEREO_RIGHT, ERR_FATAL, CT241_END_ENTER, CT241_END_EXIT};
static int scr_initialized=1, time_frontend, time_backend;
static int visitedFields[3], nestedRefresh, missingB, earlyExit, menuDuringApply, fieldDepth, checkRight;
static cvar_t speeds, *com_speeds=&speeds;
static void finishScreen(int *front,int *back) {(void)front;(void)back;}
static struct {void (*EndFrame)(int *,int *);} re={finishScreen};
static void Com_Error(int code,const char *message) {(void)code;puts(message);abort();}
static void CL_R241TraceMark(int marker) {(void)marker;}
static void SCR_UpdateScreen(void);
static void SCR_DrawScreenField(int eye,int permission) {
    unsigned saved=clSliceDraw;
    ++fieldDepth;
    ++visitedFields[eye];
    if (eye==STEREO_RIGHT) assert(!permission);
    if (checkRight && eye==STEREO_RIGHT && fieldDepth==1) assert(!comDrawPace.deferred);
    CL_EnterSnapshotDraw(permission);
    if (nestedRefresh) {
        nestedRefresh=0;
        SCR_UpdateScreen();
    }
    if (!earlyExit) {
        if(menuDuringApply) active=0;
        if (missingB || CL_VisitSnapshotPartial() >= 0) CL_VisitSnapshotPace();
    }
    clSliceDraw=saved;
    --fieldDepth;
}
#include "snapshot_screen.inc"

static void screenPasses(void) {
    int before=grants;
    SCR_UpdateScreen();
    assert(grants==before && visitedFields[STEREO_CENTER]==1);
    nestedRefresh=1;
    SCR_UpdateFrameScreen(qtrue);
    assert(grants==before+1 && visitedFields[STEREO_CENTER]==3);
    cls.glconfig.stereoEnabled=1;
    nestedRefresh=1;
    SCR_UpdateFrameScreen(qtrue);
    assert(grants==before+2 && visitedFields[STEREO_LEFT]==2 && visitedFields[STEREO_RIGHT]==2);
}

static void resetPace(void) {
    memset(&comDrawPace,0,sizeof(comDrawPace));
    now=100; serverDrain=serverCost=0; waits=0;
    comDrawPace.previousEnd=95; comDrawPace.clientStart=99; comDrawPace.delay=14;
}

static void deferredPasses(void) {
    int before=grants, mode;
    clc.netchan.remoteAddress.type=NA_LOOPBACK;
    option.integer=2;current=1;CL_InitSnapshotPartial();resetPace();
    assert(CL_SnapshotDrawMode()==C1_DRAW_PARTIAL && !comDrawPace.deferred);
    Com_PaceLocalDraw(); assert(waits==1 && lastDeadline==110);
    current=2;CL_InitSnapshotPartial();resetPace();
    assert((mode=CL_SnapshotDrawMode())==C1_DRAW_DEFERRED_PACE);
    now+=2; /* Processing reliable commands consumes part of the existing deadline. */
    assert(Com_DeferLocalDrawPace() && comDrawPace.delay==15);
    serverCost=3; nestedRefresh=1; checkRight=1;
    SCR_UpdateFrameScreen(mode);
    assert(grants==before+1 && waits==1 && !comDrawPace.deferred && lastDeadline==110 && comDrawPace.waited==5);
    resetPace(); missingB=1; SCR_UpdateFrameScreen(CL_SnapshotDrawMode()); missingB=0;
    assert(grants==before+1 && waits==1 && lastDeadline==110);
    resetPace(); menuDuringApply=1; SCR_UpdateFrameScreen(CL_SnapshotDrawMode()); menuDuringApply=0;active=1;
    assert(grants==before+1 && waits==1);
    resetPace(); earlyExit=1; SCR_UpdateFrameScreen(CL_SnapshotDrawMode()); earlyExit=0;
    assert(grants==before+1 && waits==1 && lastDeadline==110);
    resetPace(); changeMap=1; SCR_UpdateFrameScreen(CL_SnapshotDrawMode()); changeMap=0;
    assert(grants==before+2 && waits==1 && lastDeadline==110);
    resetPace(); scr_initialized=0; SCR_UpdateFrameScreen(CL_SnapshotDrawMode()); scr_initialized=1;
    assert(waits==1);
    resetPace(); active=0;
    assert(CL_SnapshotDrawMode()==C1_DRAW_PARTIAL && !comDrawPace.deferred); active=1;
}

int main(void) {
    unsigned original;
    option.integer=1;CL_InitSnapshotPartial();assert(!CL_UseSnapshotPartial());
    CL_EnterSnapshotDraw(1);CL_VisitSnapshotPartial();assert(!grants);
    current=1;CL_InitSnapshotPartial();option.integer=0;assert(!CL_UseSnapshotPartial());
    option.integer=1;assert(CL_UseSnapshotPartial());CL_EnterSnapshotDraw(1);original=clSliceDraw;assert(original);
    CL_EnterSnapshotDraw(0);assert(!clSliceDraw);CL_VisitSnapshotPartial();assert(!grants);
    clSliceDraw=original;CL_VisitSnapshotPartial();CL_VisitSnapshotPartial();assert(grants==1);
    CL_EnterSnapshotDraw(1);cl.serverId++;assert(CL_VisitSnapshotPartial()<0&&grants==1);
    CL_EnterSnapshotDraw(1);cls.framecount++;CL_VisitSnapshotPartial();assert(grants==1);
    CL_EnterSnapshotDraw(1);active=0;CL_VisitSnapshotPartial();active=1;CL_VisitSnapshotPartial();assert(grants==1);
    CL_EnterSnapshotDraw(1);currentVM=&ambient;CL_VisitSnapshotPartial();currentVM=cgvm;assert(grants==1);
    CL_EnterSnapshotDraw(1);original=clSliceDraw;CL_ResetSnapshotPartial();CL_InitSnapshotPartial();
    clSliceDraw=original;CL_VisitSnapshotPartial();assert(grants==1);
    CL_EnterSnapshotDraw(1);assert(clSliceDraw!=original);CL_VisitSnapshotPartial();assert(grants==2);
    changeMap=1;CL_EnterSnapshotDraw(1);assert(CL_VisitSnapshotPartial()<0&&grants==3);
    changeMap=0;screenPasses();deferredPasses();
    puts("ENGINE partial: old/new handshake, opt-in, nested redraw, single visit, menu, VM/map/frame replacement passed");
    puts("ENGINE screen: mono/stereo outer visit, right eye and explicit recursive refresh passed");
    puts("Deferred pace: fixed deadline, absent B, early exit, menu, stale return, stereo, nested redraw and legacy host passed");
    return 0;
}
