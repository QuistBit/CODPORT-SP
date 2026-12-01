/* Boundary test. The generated inc uses the shipping GAME opener, settle
 * blocks, signed snapshot time, SV send admission loop and CL_FirstSnapshot. */
#ifdef NDEBUG
#undef NDEBUG
#endif
#include <assert.h>
#include <stdio.h>
#include <string.h>

typedef int qboolean;
enum { qfalse, qtrue, CS_PRIMED=3, CS_ACTIVE, NA_LOOPBACK=2, NA_IP=4, CA_PRIMED=7,
       CA_ACTIVE, SNAPFLAG_NOT_ACTIVE=2, GAME_RUN_FRAME=8 };
enum { G_FRAME_CLOSED, G_FRAME_PREPARE, G_FRAME_SCRIPT, G_FRAME_ENTITIES, G_FRAME_TAIL, G_FRAME_RESTART };
static int g_frameSliceStage,g_frameSliceTime,g_frameSliceEntity;
static struct { int restarted,framenum,previousTime,time; } level;
static int G_OpenFrame(int time);
static void G_Error(const char *message) { (void)message; assert(0); }

typedef struct { int state,nextSnapshotTime,frames[32];
    struct { int unsentFragments,unsentLength,unsentFragmentStart,outgoingSequence;
             struct { int type; } remoteAddress; } netchan;
} client_t;
#define PACKET_MASK 31
static client_t clients[2];
static struct { int time; client_t *clients; } svs={0,clients};
static struct { int integer; } maximum={2},*sv_maxclients=&maximum;
static int gvm=1,fullCalls,admit,fragments,encoded,lastMessage,lastLocalTime,acceptedLocal;
static int SV_RateMsec(client_t *client,int n){ (void)client;(void)n;return 50;}
static void SV_Netchan_TransmitNextFragment(void *n){(void)n;++fragments;}
static void write_actual_header(void);
static int SV_TrySendClientSnapshot(client_t *c) {
    write_actual_header();
    if (!admit) return 0;
    if (c==clients) {
        lastMessage=c->netchan.outgoingSequence;
        lastLocalTime=encoded;
    }
    ++c->netchan.outgoingSequence;
    return 1;
}
static void SV_BotFrame(int time) {(void)time;}
static void VM_Call(int vm,int op,int time) {
    assert(vm==gvm && op==GAME_RUN_FRAME);
    assert(G_OpenFrame(time));
    ++fullCalls;
    /* This test does not simulate entities. Return to the next opener. */
    g_frameSliceStage=G_FRAME_CLOSED;
}
static void MSG_WriteLong(void *msg,int value) {(void)msg;encoded=value;}
static struct { int state,realtime; } cls;
static struct { int serverTimeDelta,oldServerTime;
    struct {int serverTime,snapFlags,messageNum;} snap; } cl;
static struct {int timeDemoBaseTime;} clc;
static struct {char string[2];} emptyAction,*cl_activeAction=&emptyAction;
static void Cbuf_AddText(const char *s){(void)s;assert(0);}
static void Cvar_Set(const char *s,const char *v){(void)s;(void)v;assert(0);}
static void Sys_BeginProfiling(void) {}

/* Observational history distinguished by authoritative world instance and message. */
typedef struct { unsigned epoch; int message,encoded,settled; } confirmation_t;
static confirmation_t confirmations[32];
static unsigned epoch;
static void SV_C1SP_Begin(int message,int signedTime,const int *frame) {
    confirmation_t *c=&confirmations[message&PACKET_MASK];
    (void)frame;
    assert(lastMessage==message && signedTime==lastLocalTime);
    c->epoch=epoch;c->message=message;c->encoded=lastLocalTime;c->settled=level.time;
    ++acceptedLocal;
}
#include "bootstrap_actual.inc"

static void connection(int message,int time,int flags) {
    cls.state=CA_PRIMED;
    cl.snap.messageNum=message;cl.snap.serverTime=time;cl.snap.snapFlags=flags;
    CL_FirstSnapshot();
}
static int candidate_confirmed(unsigned packetEpoch) {
    const confirmation_t *c=&confirmations[cl.snap.messageNum&PACKET_MASK];
    return packetEpoch!=0 && packetEpoch==epoch && c->epoch==packetEpoch && cls.state==CA_ACTIVE &&
        !(cl.snap.snapFlags&SNAPFLAG_NOT_ACTIVE) && c->message==cl.snap.messageNum &&
        c->encoded==cl.snap.serverTime && c->settled==c->encoded;
}
static void reset(int start,int sequence) {
    memset(&level,0,sizeof(level));memset(clients,0,sizeof(clients));
    svs.time=start; level.time=start;g_frameSliceStage=G_FRAME_CLOSED;fullCalls=0;
    clients[0].state=CS_ACTIVE;clients[0].netchan.remoteAddress.type=NA_LOOPBACK;
    clients[0].netchan.outgoingSequence=sequence;
    admit=1;++epoch;
}

int main(void) {
    unsigned oldEpoch;int priorMessage,priorTime,i;
    reset(1000,10);
    map_settle();
    assert(fullCalls==4 && level.time==1300 && svs.time==1400);
    assert(SV_SendClientMessagesForPublish(1) && acceptedLocal==1);
    connection(10,1400,0);
    assert(cls.state==CA_ACTIVE && cl.oldServerTime==1400 && !candidate_confirmed(epoch));
    clients[0].nextSnapshotTime=1450;
    assert(!SV_SendClientMessagesForPublish(1));
    svs.time=1450; VM_Call(gvm,GAME_RUN_FRAME,1450);
    clients[0].netchan.unsentFragments=1;
    assert(!SV_SendClientMessagesForPublish(1) && fragments==1 && acceptedLocal==1);
    clients[0].netchan.unsentFragments=0;clients[0].nextSnapshotTime=1450;
    admit=0;assert(!SV_SendClientMessagesForPublish(1) && acceptedLocal==1);
    admit=1;assert(SV_SendClientMessagesForPublish(1) && acceptedLocal==2);
    connection(11,1450,SNAPFLAG_NOT_ACTIVE);assert(!candidate_confirmed(epoch));
    connection(11,1449,0);assert(!candidate_confirmed(epoch));
    svs.time=1500;VM_Call(gvm,GAME_RUN_FRAME,1500);
    assert(SV_SendClientMessagesForPublish(1) && acceptedLocal==3);
    connection(11,1450,0);assert(candidate_confirmed(epoch));
    connection(12,1500,0);assert(candidate_confirmed(epoch));
    for (i=0;i<32;i++) assert(SV_SendClientMessagesForPublish(1));
    connection(12,1500,0);assert(!candidate_confirmed(epoch));
    oldEpoch=epoch;priorMessage=lastMessage;priorTime=lastLocalTime;
    reset(200,priorMessage);
    restart_settle();assert(fullCalls==4 && level.time==500 && svs.time==600);
    connection(priorMessage,priorTime,0);assert(!candidate_confirmed(oldEpoch) && !candidate_confirmed(epoch));
    assert(SV_SendClientMessagesForPublish(1));
    connection(priorMessage,600,0);assert(!candidate_confirmed(epoch));
    svs.time=650;VM_Call(gvm,GAME_RUN_FRAME,650);
    assert(SV_SendClientMessagesForPublish(1));
    connection(priorMessage+1,650,0);
    assert(!candidate_confirmed(oldEpoch) && candidate_confirmed(epoch));
    level.restarted=1;svs.time=700;VM_Call(gvm,GAME_RUN_FRAME,700);
    assert(level.time==650 && SV_SendClientMessagesForPublish(1));
    connection(lastMessage,700,0);assert(!candidate_confirmed(epoch));
    reset(100,1);
    clients[0].netchan.remoteAddress.type=NA_IP;
    assert(!SV_SendClientMessagesForPublish(1));
    connection(1,100,0);assert(!candidate_confirmed(epoch));
    clients[0].netchan.remoteAddress.type=NA_LOOPBACK;
    clients[0].state=CS_PRIMED;
    assert(!SV_SendClientMessagesForPublish(1));
    connection(2,100,0);assert(!candidate_confirmed(epoch));
    puts("Map/restart settle +100, actual signed time, accepted active loopback, fragments, "
         "send refusal, inactive/remote, old/new message, ring reuse, epoch change, retained GAME time passed.");
    return 0;
}
