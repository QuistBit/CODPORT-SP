/* Compile the production dispatcher against a deterministic GAME transport.
 * Game phases, the timestamp of every callback, and publication are recorded
 * independently. No elapsed rendering time is charged to a server segment. */
#include <assert.h>
#include <stdarg.h>
#include <stdio.h>
#include <string.h>
#include <stdint.h>

typedef int qboolean;
enum { qfalse, qtrue, GAME_OPEN_FRAME, GAME_RUN_FRAME, GAME_RUN_FRAME_SLICE, ERR_DROP,
       SS_GAME, GT_SINGLE_PLAYER, CS_ACTIVE, NA_LOOPBACK, CVAR_SERVERINFO, CVAR_SYSTEMINFO=8,
       CS_SERVERINFO, CS_SYSTEMINFO, GAME_CLIENT_THINK };
enum { COD1_FRAME_MORE, COD1_FRAME_DONE, COD1_FRAME_TAIL };
static int gvm, nestBarrier, publications, dispatches, logicalOpen;
static int returns[16], returnIndex, targets[40], commands[40];
static unsigned now;
static int svXAnimNeedsPublish, svC1DrawAllowed, cvar_modifiedFlags, time_game, paused;
typedef struct {int state; struct {struct {int type;} remoteAddress;} netchan;} TestClient;
static TestClient client={CS_ACTIVE,{{NA_LOOPBACK}}};
static struct {int time,nextSnapshotEntities,numSnapshotEntities;TestClient *clients;} svs;
static struct {int state,restarting,restartTime,timeResidual;} sv;
typedef struct {int integer;} cvar_t;
static cvar_t yes={1}, no={0}, single={GT_SINGLE_PLAYER}, fps={20};
static cvar_t *sv_fps=&fps, *sv_killserver=&no, *com_sv_running=&yes, *com_dedicated=&no,
              *sv_gametype=&single, *com_speeds=&no;
static void Com_Error(int error, const char *message, ...) {(void)error;(void)message;assert(0);}
static int Sys_Milliseconds(void) {return (int)now;}
static uint64_t SV_TickEntry(void) {return now;}
static struct {uint64_t start;int partialCalls, step, due;} svTickProbe;
static void SV_TickOpenPartial(uint64_t stamp,int step) {(void)stamp;assert(step>0);}
static void SV_TickOpen(uint64_t stamp,int step) {(void)stamp;assert(step>0);}
static void SV_TickNext(int stamp) {assert(stamp==svs.time);}
static void SV_TickYield(void) {}
static void SV_Shutdown(const char *msg) {(void)msg;assert(0);}
static int Com_CanSmoothLocalFrame(void) {return !paused;}
static int enableAbsoluteClock, lastPresentationTime;
static int SV_LocalClockLive(void) { return enableAbsoluteClock; }
static void SV_LocalClockFrame(int step) {
    if (enableAbsoluteClock) lastPresentationTime=svs.time+sv.timeResidual-step;
}
static void SV_LocalClockCompleted(void) {}
static int SV_CheckPaused(void) {return paused;}
static void SV_BotFrame(int stamp) {(void)stamp;}
static void NET_Sleep(int msec) {(void)msec;}
static void Cbuf_AddText(const char *s) {(void)s;assert(0);}
static void Cvar_Set(const char *s,const char *v) {(void)s;(void)v;assert(0);}
static const char *Cvar_InfoString(int f) {(void)f;return "";}
#define Cvar_InfoString_Big Cvar_InfoString
static void SV_SetConfigstring(int x, const char *s) {(void)x;(void)s;}
static void SV_CalcPings(void){}
static void CL_R241TraceServerBudget(int b,int r,int s) {(void)b;(void)r;(void)s;}
static void SV_PublishFrame(int advanced) {
    assert(!logicalOpen);
    publications+=advanced;
}
void SV_FinishFrameSlice(void);
static int VM_Call(int vm,int cmd,int time,...) {
    va_list args;int result=1;
    (void)vm;
    assert(dispatches<40);
    commands[dispatches]=cmd;targets[dispatches++]=time;
    if(cmd==GAME_OPEN_FRAME) {
        assert(!logicalOpen && time>svs.time);
        logicalOpen=time;
    } else if(cmd==GAME_RUN_FRAME_SLICE) {
        va_start(args,time); assert(va_arg(args,int)>0); va_end(args);
        assert(logicalOpen==time && time==svs.time+50);
        result=returns[returnIndex++];
    } else {
        assert(cmd==GAME_RUN_FRAME && (!logicalOpen || time==logicalOpen));
        logicalOpen=0;
    }
    now++;
    if(nestBarrier)SV_FinishFrameSlice();
    return result;
}
#include "../../src/server/sv_cod1_frame_work.inc"

/* Extracted by the runner from the production source, including the outer
 * deadline, publication and eligibility policies. */
#include "server_frame_body.inc"

static void draw(void) {
    SV_RunClientFrameSlice();
    SV_RunClientFrameSlice();
}
int main(void) {
    svs.clients=&client;svs.time=1950;sv.state=SS_GAME;
    SV_SetFrameSliceSupport(qtrue);
    returns[0]=COD1_FRAME_MORE;returns[1]=COD1_FRAME_MORE;returns[2]=COD1_FRAME_TAIL;
    nestBarrier=1;
    SV_FrameWithBudget(10,8,qtrue); draw();
    SV_FrameWithBudget(10,8,qtrue); draw();
    SV_FrameWithBudget(29,8,qtrue); draw();
    assert(svs.time==1950 && sv.timeResidual==49 && dispatches==4 && !publications);
    assert(commands[0]==GAME_OPEN_FRAME && logicalOpen==2000 && svFrameSlice.visits==3);
    assert(svFrameSlice.repeated==1 && svFrameSlice.started==1);
    SV_FrameWithBudget(1,8,qtrue);
    assert(dispatches==5 && publications==1 && !logicalOpen && commands[4]==GAME_RUN_FRAME);
    assert(svs.time==2000 && !sv.timeResidual && !svFrameSlice.barriers);
    /* The first client draw after a publication may open the next tick. */
    returns[3]=COD1_FRAME_MORE; draw();
    assert(svs.time==2000 && targets[5]==2050 && targets[6]==2050);
    SV_FinishFrameSlice();SV_FinishFrameSlice();draw();
    assert(dispatches==8 && svs.time==2000 && publications==1 && !logicalOpen);
    paused=1; SV_FrameWithBudget(50,8,qtrue); paused=0;
    assert(dispatches==8 && svs.time==2000 && sv.timeResidual==0);
    SV_FrameWithBudget(150,0,qfalse);
    assert(dispatches==10 && publications==2 && targets[8]==2100 && targets[9]==2150);
    assert(svFrameSlice.finished==2 && svFrameSlice.barriers==1);
    /* A changed cvar cannot retime the open tick. The following
     * catch-up in this same service uses the NEW quantum. */
    SV_FrameWithBudget(1,8,qtrue);assert(logicalOpen==2200);
    fps.integer=25; SV_FrameWithBudget(89,0,qfalse);
    assert(svs.time==2240 && !logicalOpen && sv.timeResidual==0 && publications==3);
    /* Retain a rate-limited last complete GAME source. */
    svXAnimNeedsPublish=1; SV_FrameWithBudget(10,8,qtrue);draw();assert(!logicalOpen);
    /* An expired offer can still open GAME time, without running work. */
    svXAnimNeedsPublish=0; SV_OfferFrameSlice(40,1);now+=5;draw();
    assert(logicalOpen==2280 && !svFrameSlice.visits);
    SV_FrameWithBudget(30,0,qfalse);assert(svs.time==2280 && !logicalOpen);
    /* Opening and allowing partial execution are different decisions. */
    SV_FrameWithBudget(1,0,qtrue);draw();assert(logicalOpen==2320 && !svFrameSlice.visits);
    SV_FrameWithBudget(39,8,qtrue);paused=1;draw();assert(!logicalOpen);
    paused=0;
    fps.integer=20; svs.time=2000; sv.timeResidual=38;
    enableAbsoluteClock=1;
    SV_OpenUpcomingFrame(50);
    paused=1;
    SV_FrameWithBudget(8,0,qfalse);
    assert(lastPresentationTime==1996 && sv.timeResidual==46 && svs.time==2000 && logicalOpen==2050);
    SV_FrameWithBudget(6,0,qfalse);
    assert(lastPresentationTime==2002 && sv.timeResidual==2 && svs.time==2050 && !logicalOpen);
    SV_FrameWithBudget(17,0,qfalse);
    assert(lastPresentationTime==2002 && sv.timeResidual==2 && svs.time==2050);
    puts("paused open 8+6, full and paused closed 17 matched retail 1996/2002/2002");
    puts("outer deadline (10/20/49/50), repeated visits, one clock, full publication, pause, catch-up, rate limit and barriers passed");
    return 0;
}
