/* The production send loop and final publication, with a controlled
 * transport. An idle draw is not a second publication of the same tick. */
#include <assert.h>
#include <stdint.h>
#include <stdio.h>
enum {qfalse,qtrue,CS_ACTIVE=4,NA_LOOPBACK=6,GAME_COD1_XANIM_PUBLISH=13};
typedef int qboolean;
typedef struct {int state,nextSnapshotTime;struct {int unsentFragments,unsentLength,unsentFragmentStart;struct {int type;} remoteAddress;} netchan;} client_t;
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
static void VM_Call(int vm,int request,int mode){assert(vm==gvm&&request==GAME_COD1_XANIM_PUBLISH&&mode==1&&sequence==2);receipts++;}
#include "snapshot_publication.inc"

int main(void){
 clients[0].state=clients[1].state=CS_ACTIVE;
 clients[0].netchan.remoteAddress.type=NA_LOOPBACK;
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
 puts("Server XAnim publication: accepted local snapshots only; idle, late, remote, fragmented, refused and reset paths passed");
 return 0;
}
