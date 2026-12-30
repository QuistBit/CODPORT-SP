/* The production send loop and final publication, with a controlled
 * transport. An idle draw is not a second publication of the same tick. */
#include <assert.h>
#include <stdint.h>
#include <stdio.h>
enum {qfalse,qtrue,CS_ACTIVE=4,NA_LOOPBACK=6,GAME_COD1_XANIM_PUBLISH=13};
typedef int qboolean;
enum {C1SP_ABI=17, PACKET_MASK=3};
typedef struct {struct {int commandTime;}ps;} Snapshot;
typedef struct {int state,nextSnapshotTime;struct {int unsentFragments,unsentLength,unsentFragmentStart,outgoingSequence;struct {int type;} remoteAddress;} netchan;Snapshot frames[4];} client_t;
static client_t clients[2];
static struct {client_t *clients;int time;} svs={clients,50};
static struct {int integer;} maximum={2},*sv_maxclients=&maximum;
static struct {uint64_t start;int split;} svTickProbe;
static int svXAnimPublish,svXAnimNeedsPublish,gvm=1,admit=1,receipts,fragments,sequence;
static uint64_t SV_TickClock(void){return 1;}
static void SV_TickReport(uint64_t x,uint64_t y){(void)x;(void)y;}
static void SV_CheckTimeouts(void){sequence=1;}
static void SV_MasterHeartbeat(void){assert(sequence>0);}
static int SV_TrySendClientSnapshot(client_t *c){assert(sequence>0);if(c==clients&&admit)sequence=2;return admit;}
static int SV_RateMsec(const client_t *c,int n){(void)c;(void)n;return 50;}
static void SV_Netchan_TransmitNextFragment(void *p){(void)p;fragments++;}
static int slots=1,svC1Supported,svC1DrawAllowed,open,captures,idlereads,stamps,published;
static struct {int integer;} shared={0},*sv_c1SharedDObj=&shared;
static struct {int timeResidual;}sv;
typedef struct {int ready;} Clock;
static Clock svC1Clock;
static int NET_LocalServerPacketSlots(void){return slots;}
static void SV_LocalClockSigned(int m,int t){assert(m==5&&t==133);stamps++;}
static void SV_C1SP_Begin(int m,int time,Snapshot*p){
 assert(m==5&&time==svs.time&&p==clients[0].frames+1&&!open);open=1;captures++;
}
static int SV_C1SP_Open(void){return open;}
static int SV_C1SP_End(void){assert(open);open=0;return 1;}
static int SV_FrameQuantum(void){return 50;}
static void SV_C1ClockPublished(Clock*c,int residual,int step){
 assert(c==&svC1Clock&&residual==sv.timeResidual&&step==50);published++;
}
static void VM_Call(int vm,int request,int mode,int abi){
 assert(vm==gvm&&request==GAME_COD1_XANIM_PUBLISH&&sequence==2);
 assert(abi==(open?C1SP_ABI:0));
 if(mode==1)receipts++;
 else {assert(open&&mode==2);idlereads++;}
}
#include "snapshot_publication.inc"

int main(void){
 clients[0].state=clients[1].state=CS_ACTIVE;
 clients[0].netchan.remoteAddress.type=NA_LOOPBACK;
 clients[0].netchan.outgoingSequence=5;
 clients[0].frames[1].ps.commandTime=133;
 clients[1].netchan.remoteAddress.type=3;
 SV_SetXAnimPublishSupport(1);
 SV_PublishFrame(0);assert(!receipts&&!svXAnimNeedsPublish);
 clients[0].nextSnapshotTime=100;
 SV_PublishFrame(1);assert(!receipts&&svXAnimNeedsPublish);
 SV_PublishFrame(0);assert(!receipts);
 svs.time=100;admit=0;
 SV_PublishFrame(1);assert(!receipts&&svXAnimNeedsPublish);
 admit=1;clients[0].netchan.unsentFragments=1;
 SV_PublishFrame(0);assert(fragments==1&&!receipts);
 svs.time=150;clients[0].netchan.unsentFragments=0;
 SV_PublishFrame(0);assert(receipts==1&&!svXAnimNeedsPublish);
 SV_PublishFrame(0);assert(receipts==1);
 SV_PublishFrame(1);assert(receipts==2);
 clients[0].state=0;
 SV_PublishFrame(1);assert(receipts==2&&svXAnimNeedsPublish);
 SV_SetXAnimPublishSupport(0);clients[0].state=CS_ACTIVE;
 SV_PublishFrame(1);assert(receipts==2&&!svXAnimNeedsPublish);
 SV_SetXAnimPublishSupport(1);SV_PublishFrame(0);assert(receipts==2);
 assert(stamps&&!captures&&!published);
 svC1Supported=shared.integer=1;
 slots=0;SV_PublishFrame(1);assert(!captures&&!open&&svXAnimNeedsPublish&&receipts==2);
 slots=1;SV_PublishFrame(0);
 assert(captures==1&&!open&&!svXAnimNeedsPublish&&receipts==3&&published==1&&svC1DrawAllowed);
 SV_PublishFrame(0);
 assert(captures==2&&!open&&idlereads==1&&receipts==3&&published==1);
 puts("Server XAnim publication passed for idle, late, remote, fragmented, blocked and shared snapshot paths");
 return 0;
}
