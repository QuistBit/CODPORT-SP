/* Pair the real GAME prepare/commit, delivery and CGAME frame with pcm.c.
 * Map allocation, Session currentness, VFS and command services are controlled. */
#include <stdio.h>
#include <assert.h>
#include <stdint.h>
#include <string.h>
#include <stdlib.h>
#include "cod1_gsc/gsc_fixture.h"
#include "g_cod1_script_sound_core.h"
#include "bg_cod1_sound_notify_packet.h"
#include "bg_cod1_loop_receipt.h"
#define MAX_GENTITIES 1024
#define FS_READ 1
#define CS_COD1_SCRIPT_EFFECTS 1
typedef struct GscSession GscSession;
typedef int fileHandle_t;
static struct {int time;}level,cg;
static struct {struct {float currentOrigin[3];}r;}g_entities[MAX_GENTITIES];
static uint64_t cgCod1ScriptQuakeEpoch=63,cgCod1ScriptQuakeIncarnation=11;
static unsigned generation=4,calls,drift,wrong,filesRead;
static char error[256];
static FILE *file;
static char cmd[1024],*av[36],wire[8][1024],back[8][1024];
static int ac,server,client,drops,acks,resync;
static int trap_Argc(void){return ac;}
static void trap_Argv(int i,char*out,int n){assert(i<ac&&strlen(av[i])<(unsigned)n);strcpy(out,av[i]);}
static void args(const char*q){
 char *p,*ctx=NULL;strcpy(cmd,q);ac=0;
 for(p=strtok_s(cmd," ",&ctx);p;p=strtok_s(NULL," ",&ctx)){assert(ac<36);av[ac++]=p;}
}
static void trap_GetConfigstring(int n,char*out,int cap){assert(n==1);assert(CQ_EncodeMetadata(out,cap,63));}
static void trap_SendServerCommand(int slot,const char*s){assert(slot==0&&server<8);strcpy(wire[server++],s);}
static void trap_SendClientCommand(const char*s){assert(client<8);strcpy(back[client++],s);}
static void GscTestError(char*out,size_t n,const char*s){assert(strlen(s)<n);strcpy(out,s);}
static void trap_Cvar_VariableStringBuffer(const char*name,char*out,int n){assert(!strcmp(name,"mapname")&&n>11);strcpy(out,"pathfinder");}
static int trap_FS_GetFileList(const char*base,const char*ext,char*out,int cap){
 const char*names[]={
#include "tables.inc"
 };
 int i,at=0;
 for(i=0;i<6;i++){assert(at+strlen(names[i])+1<(unsigned)cap);strcpy(out+at,names[i]);at+=(int)strlen(names[i])+1;}
 return 6;
}
static int trap_FS_FOpenFile(const char*path,int*out,int mode){
 char local[256];long size;const char*tail=strrchr(path,'/');
 assert(tail&&mode==1&&!file);sprintf(local,"files%s",tail);file=fopen(local,"rb");
 if(!file)return -1;
 fseek(file,0,SEEK_END);size=ftell(file);rewind(file);*out=7;return size;
}
static int trap_FS_ReadCount(char*out,int n,int f){assert(f==7&&file);filesRead++;return (int)fread(out,1,n,file);}
static void trap_FS_FCloseFile(int f){assert(f==7&&file);fclose(file);file=NULL;}
#include "sound_includes.inc"
static uint64_t G_Cod1EntityMapEpoch(void){return 9;}
static int G_Cod1EntityCapture(void*who,GscEntityRef*r){r->epoch=9;r->slot=0;r->generation=1;return who==g_entities;}
static int G_Cod1EntitySameAllocation(const GscEntityRef*r){return r&&r->epoch==9&&r->generation==generation&&(r->slot==17||r->slot==18);}
static int GscTestQuakePlayerCurrent(const GscEntityRef*r){return r&&r->epoch==9&&!r->slot&&r->generation==1;}
static int GscTestQuakeIdentity(const GscTestQuakeScene*s){return !memcmp(s,&gscTestQuake,sizeof(*s));}
static int GscTestQuakeCurrent(const GscTestQuakeScene*s){return GscTestQuakeIdentity(s)&&s->owned&&s->epoch==63&&s->map_epoch==9;}
static int current(void*u){assert(u==&calls);calls++;if(calls==drift)generation++;return !wrong;}
void pcm_init(void);int pcm_active(int a,int b);void pcm_tick(int n);int pcm_draws(void);
int pcm_cursor(int n);int pcm_file(int n);void pcm_check(C1LPacket a,C1LPacket v);
int pcm_command(const cod1LoopStreamRequest*r);
int old_status(const char*,size_t,const char*,unsigned);
#define trap_Cod1LoopStream pcm_command
#include <g_cod1_loop_sound_host.inc>
#include <g_cod1_loop_delivery_host.inc>
#include <cg_cod1_loop_sound.inc>
static const char*aliases[]={"german_radio_pathfinder","radio_bruckner"};
static GscLoopSoundRequest make(int slot,int stop){
 GscLoopSoundRequest q={0};static uint64_t revision;
 q.owner.epoch=9;q.owner.slot=slot;q.owner.generation=4;q.runtime=80;q.operation=++revision;q.stop=stop;
 if(!stop)strcpy(q.alias,aliases[slot-17]);return q;
}
static int prepare(GscLoopSoundRequest*q){
 return GscLoopSoundHostAPI()->invoke(NULL,q,error,sizeof(error),current,&calls);
}
static int finish(GscLoopSoundRequest*q,int publish){
 return GscLoopSoundHostAPI()->finish(NULL,q,publish,error,sizeof(error),current,&calls);
}
static void drive(void){
 int i;G_Cod1GscLoopSoundFrame();
 for(i=0;i<server;i++){
  args(wire[i]);CG_Cod1LoopSoundCommand();CG_Cod1LoopSoundCommand();
 }
 server=0;CG_Cod1LoopSoundFrame();
 for(i=0;i<client;i++){
  args(back[i]);if(!strcmp(av[0],"c1q")){resync++;G_Cod1GscLoopSoundResync(0);}
  else {C1PReceipt t;assert(C1P_Decode(ac,(const char*const*)av,&t));
   assert(t.status==C1P_ACCEPTED||t.status==C1P_DEFERRED);
   G_Cod1GscLoopSoundReply(0);acks++;
  }
 }
 client=0;level.time+=50;cg.time+=50;
}
static void reject_wire(const char*const*q,int n){
 C1LPacket p;memset(&p,0xab,sizeof(p));assert(!C1L_Decode(n,q,&p)&&p.sound.epoch==0xababababababababULL);drops++;
}
static void packet(C1LPacket p,int i){
 char s[768];C1LPacket v;const char*const *a=(const char*const*)av;
 assert(p.live&&p.native_parameters&&p.sound.channel==(i?3:0));
 assert(C1L_Encode(s,sizeof(s),&p));args(s);
 assert(ac==(i?24:23)&&!strcmp(av[1],i?"4":"3"));
 assert(C1L_Decode(ac,a,&v)&&!memcmp(&v,&p,sizeof(p)));
 assert(!C1L_Encode(s,5,&p));
 reject_wire(a,ac-1);
 av[1]=i?"3":"4";reject_wire(a,ac);args(s);
 if(i){
  av[23]="00000000";reject_wire(a,ac);av[23]="00000002";reject_wire(a,ac);
  av[23]="00000003";av[22]="00000000";reject_wire(a,ac);
 }
 v=p;v.sound.channel=i?0:3;assert(!GscLoopDeliveryResolved(&v));
 v=p;v.generation++;assert(!GscLoopDeliveryResolved(&v));
 v=p;v.range.volume_min*=.5f;assert(!GscLoopDeliveryResolved(&v));
 v=p;v.sound.channel=2;assert(!C1L_Valid(&v));
}
void sample_pre(void);
void sample_owned(C1LPacket p,int stage);
void sample_mixer(void);
void sample_edges(C1LPacket p,C1LPacket old);
static C1LPacket loaded_test(void){
 unsigned k,start=acks,prev=drops;
 int i,read;char wire5[768];
 C1LPacket p,q;
 GscLoopSoundRequest r=make(17,0);GscLoopSoundRow saved=gscLoopSounds[17];
 Cod1SSVariant v;
 strcpy(r.alias,"Pissing_Guy");
 calls=drift=0;assert(prepare(&r));k=calls;
 assert(finish(&r,1)&&finish(&r,0));
 assert(!memcmp(&saved,gscLoopSounds+17,sizeof(saved)));
 for(drift=1;drift<=k;drift++){
   calls=0;r.operation++;assert(!prepare(&r));generation=4;
   assert(finish(&r,0)&&!file&&!gscSoundRead56.busy);
   assert(!memcmp(&saved,gscLoopSounds+17,sizeof(saved)));
 }
 calls=drift=0;r.operation++;assert(prepare(&r)&&finish(&r,1));
 assert(!gscSoundOwners[17].pending.pending&&gscLoopSounds[17].plan->count==1);
 v=gscLoopSounds[17].plan->variants[0];
 assert(!v.streamed&&GscLoopSoundProfile(&v)==C1L_SAMPLE);
 strcpy(v.channel,"voice");assert(!GscLoopSoundProfile(&v));strcpy(v.channel,"auto");
 v.mix_mode=2;assert(!GscLoopSoundProfile(&v));v.mix_mode=0;
 strcpy(v.subtitle,"x");assert(!GscLoopSoundProfile(&v));v.subtitle[0]=0;
 memset(v.path,'x',64);v.path[64]=0;assert(!GscLoopSoundProfile(&v));
 read=filesRead;
 sample_pre();
 g_entities[17].r.currentOrigin[0]=2000.125f;
 assert(GscLoopDeliveryNative(17,&p)&&GscLoopDeliveryResolved(&p));
 assert(p.native_parameters==C1L_SAMPLE&&!p.sound.channel&&p.sound.dist_max==2000);
 assert(C1L_Encode(wire5,sizeof(wire5),&p));args(wire5);
 assert(ac==23&&!strcmp(av[1],"5")&&C1L_Decode(ac,(const char*const*)av,&q)&&!memcmp(&q,&p,sizeof(p)));
 av[1]="3";reject_wire((const char*const*)av,ac);args(wire5);
 av[1]="4";reject_wire((const char*const*)av,ac);args(wire5);
 av[22]="00000001";reject_wire((const char*const*)av,ac);args(wire5);
 av[22]="00000003";reject_wire((const char*const*)av,ac);
 q=p;q.native_parameters=1;assert(C1L_Valid(&q)&&!GscLoopDeliveryResolved(&q));
 q=p;q.sound.channel=3;assert(!C1L_Valid(&q));
 q=p;q.generation++;assert(!GscLoopDeliveryResolved(&q));
 drive();assert(gscLoopDeliveries[17].delivery.deferred);
 sample_owned(p,0);
 g_entities[17].r.currentOrigin[0]=2000;
 drive();assert(gscLoopDeliveries[17].delivery.accepted);
 p=gscLoopDeliveries[17].delivery.sent;
 sample_owned(p,1);sample_mixer();
 for(i=0;i<5;i++){
   g_entities[17].r.currentOrigin[0]=1700.f-i;
   drive();assert(gscLoopDeliveries[17].delivery.accepted);
   p=gscLoopDeliveries[17].delivery.sent;
   sample_owned(p,2);
 }
 drive();sample_owned(p,2);
 g_entities[17].r.currentOrigin[0]=2001;
 drive();assert(gscLoopDeliveries[17].delivery.deferred);sample_owned(p,3);
 g_entities[17].r.currentOrigin[0]=1999;
 drive();assert(gscLoopDeliveries[17].delivery.accepted);p=gscLoopDeliveries[17].delivery.sent;
 sample_owned(p,4);
 r=make(17,1);assert(prepare(&r)&&finish(&r,1));drive();sample_owned(p,5);
 assert(!gscLoopDeliveries[17].delivery.sent.live&&gscLoopDeliveries[17].delivery.accepted);
 assert(filesRead==read&&!gscSoundOwners[17].pending.pending);
 printf("loaded drift=%u negative_wire=%d receipts=%d movements=5 refresh=1 stop=1 no_notify=1\n",k,drops-prev,acks-start);
 return p;
}

int main(void){
 C1LPacket resident;
 int i,slot,handle,position;GscLoopSoundRequest q,r;C1LPacket p[2];char*csv;size_t len;
 _set_abort_behavior(0,_WRITE_ABORT_MSG|_CALL_REPORTFAULT);_set_error_mode(_OUT_TO_STDERR);setbuf(stdout,NULL);
 pcm_init();gscTestQuake.owned=gscTestQuake.marker_ready=1;gscTestQuake.epoch=63;
 gscTestQuake.session=(GscSession*)&generation;gscTestQuake.id=44;
 gscTestQuake.map_epoch=9;gscTestQuake.incarnation=11;
 assert(GscSoundRead(NULL,"soundaliases/iw_sound.csv",&csv,&len));
 for(i=0;i<2;i++)assert(old_status(csv,len,aliases[i],i?2055:2044));
 GscSoundRelease(NULL,csv);
 for(i=0;i<2;i++){
  unsigned k;slot=17+i;q=make(slot,0);
  assert(prepare(&q));k=calls;assert(k>20&&finish(&q,1));assert(finish(&q,0));
  assert(!gscLoopSounds[slot].present&&!gscSoundEpoch);
  calls=0;
  for(drift=1;drift<=k;drift++){
   calls=0;q=make(slot,0);assert(!prepare(&q));generation=4;
   assert(finish(&q,0)&&!gscLoopSounds[slot].present&&!gscSoundEpoch&&!file&&!gscSoundRead56.busy);
  }
  printf("alias=%d old_held=1 callback_drift=%u\n",i,k);calls=drift=0;
 }
 for(i=0;i<2;i++){
  slot=17+i;q=make(slot,0);assert(prepare(&q));wrong=1;assert(!finish(&q,1));wrong=0;assert(finish(&q,0));
  assert(!gscLoopSounds[slot].present);
  q=make(slot,0);assert(prepare(&q)&&finish(&q,1));assert(!gscSoundOwners[slot].pending.pending);
  assert(GscLoopDeliveryNative(slot,p+i)&&GscLoopDeliveryResolved(p+i));packet(p[i],i);
 }
 drive();assert(pcm_active(1,1)&&pcm_draws()==4&&resync==1);
 assert(gscLoopDeliveries[17].delivery.accepted&&gscLoopDeliveries[18].delivery.accepted);
 pcm_tick(5);handle=pcm_file(18);position=pcm_cursor(18);
 drive();assert(pcm_active(1,1)&&pcm_draws()==4&&handle==pcm_file(18)&&position==pcm_cursor(18));
 assert(gscLoopDeliveries[17].delivery.accepted&&gscLoopDeliveries[18].delivery.accepted);
 pcm_tick(655);
 g_entities[18].r.currentOrigin[0]=951;drive();assert(pcm_active(1,0)&&gscLoopDeliveries[18].delivery.deferred);
 g_entities[18].r.currentOrigin[0]=950;drive();assert(pcm_active(1,1)&&gscLoopDeliveries[18].delivery.accepted&&pcm_draws()==6);
 q=make(17,1);assert(prepare(&q)&&finish(&q,1));drive();assert(pcm_active(0,1));
 r=make(18,1);r.owner.generation++;assert(!G_Cod1LoopSoundBeforeFree(&r.owner));r.owner.generation--;
 assert(G_Cod1LoopSoundBeforeFree(&r.owner));drive();assert(pcm_active(0,0));
 assert(!gscLoopDeliveries[17].delivery.sent.live&&!gscLoopDeliveries[18].delivery.sent.live);
 assert(gscLoopDeliveries[17].delivery.accepted&&gscLoopDeliveries[18].delivery.accepted);
 resident=loaded_test();
 assert(G_Cod1LoopSoundMapCleanup());Cod1SS_ReadReset56(&gscSoundRead56);
 printf("pair tables=6 wire_invalid=%d receipts=%d resync=%d stop=1 retire=1 reads=%u\n",drops,acks,resync,filesRead);
 pcm_check(p[0],p[1]);sample_edges(resident,p[0]);puts("PASS");return 0;
}
