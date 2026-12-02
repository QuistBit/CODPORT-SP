/* Current ENGINE clock provider and CL consumers. The mocks are GAME22's return,
 * network admission and the external inputs of an ordinary 20 Hz frame. */
#include <assert.h>
#include <stdio.h>
#include <stdint.h>
#include <stdlib.h>
#include <string.h>
#include "../../src/server/sv_cod1_local_clock_api.h"

enum { PACKET_BACKUP=32, PACKET_MASK=31, CMD_BACKUP=64, CMD_MASK=63, NA_BOT=3,
       NA_LOOPBACK=2, CS_CONNECTED=1, CS_ACTIVE=3, SS_GAME=2, GT_SINGLE_PLAYER=2,
       GAME_COD1_LOCAL_CLOCK=80, COD1_LOCAL_CLOCK_API=0x4c430101, CVAR_TEMP=1,
       SNAPFLAG_NOT_ACTIVE=2, SNAPFLAG_SERVERCOUNT=4, CA_CHALLENGING=2,
       ERR_DROP=1, qfalse=0, qtrue=1 };
typedef int qboolean;
typedef struct {int integer;} cvar_t;
typedef struct {int serverTime,buttons;} usercmd_t;
typedef struct {int type;} address_t;
typedef struct {int outgoingSequence;address_t remoteAddress;} chan_t;
typedef struct {int state;chan_t netchan;} client_t;
static cvar_t off, on={1}, fps={20}, maxclients={2}, gametype={GT_SINGLE_PLAYER};
static cvar_t *com_dedicated=&off,*sv_fps=&fps,*sv_maxclients=&maxclients;
static cvar_t *sv_gametype=&gametype,*com_cl_running=&on;
static cvar_t option;
static client_t clients[2];
static struct {int time, snapFlagServerBit;client_t *clients;} svs;
static struct {int state,restarting,timeResidual;} sv;
static struct {int state,realtime;} cls;
static struct {int demoplaying;address_t serverAddress;chan_t netchan;} clc;
static struct {int serverTime, oldServerTime, oldFrameServerTime, serverTimeDelta,
    extrapolatedSnapshot,newSnapshots,cmdNumber;
    struct {int messageNum,serverTime,snapFlags;struct {int commandTime;} ps;} snap;
    struct {int p_cmdNumber;} outPackets[PACKET_BACKUP];
    usercmd_t cmds[CMD_BACKUP];} cl;
static int gameTime, hasGetter=1, gvm, nativeMap=1;
static int CM_HasV59(void) {return nativeMap;}
static int VM_Call(int vm,int op,int key) {
    assert(vm==gvm && op==GAME_COD1_LOCAL_CLOCK);
    return !hasGetter ? -1 : key==0 ? COD1_LOCAL_CLOCK_API : gameTime;
}
static cvar_t *Cvar_Get(const char *name,const char *value,int flags) {
    assert(!strcmp(name,"sv_cod1LocalClock") && !strcmp(value,"0") && flags==CVAR_TEMP);
    return &option;
}
static void Com_Error(int err,const char *s,int a,int b){(void)err;(void)s;(void)a;(void)b;abort();}
#include "../../src/server/sv_cod1_local_clock.inc"
#include "local_clock_client.inc"

static void fresh(int t) {
    SV_LocalClockReset(); CL_LocalClockClear();
    clients[0].state=CS_ACTIVE; clients[0].netchan.remoteAddress.type=NA_LOOPBACK;
    clients[1].state=0; svs.clients=clients; svs.time=gameTime=t;
    sv.state=SS_GAME;sv.restarting=0; sv.timeResidual=7;
    clc.demoplaying=0;clc.serverAddress.type=NA_LOOPBACK;
    cls.state=CA_CHALLENGING; cls.realtime=90000;
    clc.netchan.outgoingSequence=41;cl.cmdNumber=72;
    option.integer=1;fps.integer=20;hasGetter=1; nativeMap=1;
}
static void packet(int msg,int ps) {
    SV_LocalClockSigned(msg,ps);
    cl.snap.messageNum=msg;cl.snap.serverTime=svs.time;
    cl.snap.snapFlags=svs.snapFlagServerBit;cl.snap.ps.commandTime=ps;
    CL_LocalClockParsed();
}
static int step(int elapsed) {
    sv.timeResidual+=elapsed;
    SV_LocalClockFrame(50);
    while(sv.timeResidual>=50) {
        sv.timeResidual-=50; svs.time+=50; gameTime=svs.time;
        SV_LocalClockCompleted();
    }
    return svLocalClock.presentation;
}
static void lifecycle(void) {
    int i,time;uint64_t epoch;cod1ClockSnap_t previous;
    usercmd_t cmd={123,5};
    fresh(500);SV_LocalClockInit();SV_LocalClockSettle();
    assert(svs.time==500 && sv.timeResidual==49 && svLocalClock.active);
    assert(SV_LocalClockEnterTime()==500 && !SV_LocalClockAcceptInput(40));
    /* A declined first active packet cannot strand the producer. Until a
     * signed subsequent parse binds input, ClientBegin remains the bootstrap. */
    packet(8,487);cl.snap.ps.commandTime=486;CL_LocalClockParsed();
    assert(!CL_UseLocalClock() && !SV_LocalClockAcceptInput(40) && svLocalClock.active);
    packet(9,488); assert(CL_UseLocalClock() && cl.serverTime==500 && cl.oldServerTime==500);
    assert(!SV_LocalClockAcceptInput(40) && SV_LocalClockAcceptInput(41));
    for(i=0;i<PACKET_BACKUP;i++) assert(cl.outPackets[i].p_cmdNumber==72);
    assert(!CL_GetUserCmd(72,&cmd) && cmd.buttons==5);
    cl.cmdNumber=73;cl.cmds[73&CMD_MASK]=cmd;assert(CL_GetUserCmd(73,&cmd));
    assert(step(0)==499 && CL_UseLocalClock() && cl.serverTime==499);
    assert(step(1)==500 && svs.time==550 && !sv.timeResidual);
    assert(step(35)==535 && step(125)==660 && svs.time==700 && sv.timeResidual==10);
    assert(CL_UseLocalClock() && cl.serverTime==660);
    assert(SV_LocalClockRead(&clLocalClockProof,&time) && time==660);
    previous=clLocalClockProof;epoch=previous.epoch;
    /* Actual save/restart to the same numerical packet/PS/time tuple. A
     * held parsed packet cannot be re-signed between ordinary client draws. */
    SV_LocalClockReset();svs.time=gameTime=500;SV_LocalClockSettle();SV_LocalClockSigned(9,488);
    assert(!CL_UseLocalClock() && !SV_LocalClockRead(&previous,&time));
    CL_LocalClockParsed();assert(clLocalClockProof.epoch!=epoch && CL_UseLocalClock());
    assert(cl.serverTime==500);
    for(i=10;i<=41;i++)SV_LocalClockSigned(i,488);
    assert(!SV_LocalClockStamp(&previous));
    previous=clLocalClockProof;SV_LocalClockConnect(1,0);
    assert(!SV_LocalClockRead(&previous,&time) && !SV_LocalClockAcceptInput(41));
    packet(10,487);cl.snap.ps.commandTime=488;CL_LocalClockParsed();assert(!CL_UseLocalClock());
    cl.snap.ps.commandTime=487;cl.snap.snapFlags=SNAPFLAG_NOT_ACTIVE;CL_LocalClockParsed();assert(!CL_UseLocalClock());
    cl.snap.snapFlags=SNAPFLAG_SERVERCOUNT;CL_LocalClockParsed();assert(!CL_UseLocalClock());
    packet(11,487);clc.demoplaying=1;assert(!CL_UseLocalClock());clc.demoplaying=0;
    clc.serverAddress.type=9;assert(!CL_UseLocalClock());clc.serverAddress.type=NA_LOOPBACK;
    SV_LocalClockConnect(0,1);assert(CL_UseLocalClock());
    SV_LocalClockConnect(0,0);assert(!CL_UseLocalClock() && SV_LocalClockAcceptInput(1));
    CL_LocalClockClear();assert(!clLocalClockProof.epoch && !clLocalClockCommandFloor);
    /* In each rejection the original installation adds 100 and retains its residual. */
    for(i=0;i<7;i++) {
        fresh(1000);
        if(i==0)hasGetter=0;
        if(i==1)gameTime=999;
        if(i==2)nativeMap=0;
        if(i==3)option.integer=0;
        if(i==4)fps.integer=25;
        if(i==5)clients[1].state=CS_ACTIVE,clients[1].netchan.remoteAddress.type=9;
        if(i==6)clc.demoplaying=1;
        SV_LocalClockSettle();
        assert(svs.time==1100 && sv.timeResidual==7 && !svLocalClock.active);
    }
    fresh(2000);SV_LocalClockSettle();
    packet(3,1987);step(37); /* The first draw is delayed past a genuine full. */
    assert(cl.snap.serverTime==2000 && CL_UseLocalClock() && cl.serverTime==2036);
    fresh(2000);SV_LocalClockSettle();step(20);
    gameTime=-1;svs.time+=50;SV_LocalClockCompleted();assert(!svLocalClock.active);
    fresh(2000);SV_LocalClockSettle();fps.integer=25;SV_LocalClockFrame(50);assert(!svLocalClock.active);
}
static void replay(const char *path) {
    FILE *f=fopen(path,"r");int count=0,equal=0,past=0;
    int epoch,previous=-1,before,after,input,priorResidual,a,b;
    assert(f);
    while(fscanf(f,"%d%d%d%d%d%d%d",&epoch,&before,&after,&input,&priorResidual,&a,&b)==7) {
        int calculated;
        if(epoch!=previous) {
            fresh(before);SV_LocalClockSettle();sv.timeResidual=priorResidual;previous=epoch;
        }
        assert(svLocalClock.settled==before && sv.timeResidual==priorResidual);
        calculated=step(input);
        assert(svLocalClock.active && svs.time==after && calculated==after+sv.timeResidual-50);
        if(a<b && calculated>=b) {if(calculated==b)equal++;else past++;}
        count++;
    }
    assert(feof(f));fclose(f);assert(count==2329 && equal==47 && past==30);
    printf("%d recorded server frames, %d exact and %d past B retained-pair crossings\n",count,equal,past);
}
int main(int argc,char **argv) {
    assert(argc==2); lifecycle();replay(argv[1]);
    puts("Signed loopback clock, bind, previous UserCmd, delayed delivery, reconnect and save generations passed.");
    return 0;
}
