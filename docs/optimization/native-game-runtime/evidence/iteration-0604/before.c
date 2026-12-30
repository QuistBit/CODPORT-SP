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

int main(void){
 GscLoopSoundRequest q=make(17,0);char*csv;size_t len;
 Cod1SSPlan plan;Cod1SSDiagnostic diag;Cod1SSVariant*v;
 _set_error_mode(_OUT_TO_STDERR);setbuf(stdout,NULL);
 gscTestQuake.owned=gscTestQuake.marker_ready=1;gscTestQuake.epoch=63;
 gscTestQuake.session=(GscSession*)&generation;gscTestQuake.id=44;
 gscTestQuake.map_epoch=9;gscTestQuake.incarnation=11;
 strcpy(q.alias,"Pissing_Guy");
 assert(GscSoundRead(NULL,"soundaliases/iw_sound.csv",&csv,&len));
 assert(Cod1LoopSoundParseTable(csv,len,q.alias,"pathfinder",&plan,&diag)==COD1_SS_RESOURCE_READY);
 assert(plan.count==1);v=plan.variants;
 assert(!v->streamed&&Cod1SS_LoopChannel(v->channel)==0&&v->volume_min==.67f&&v->volume_max==.67f);
 assert(v->pitch_min==1&&v->pitch_max==1&&v->dist_min==400&&v->dist_max==2000);
 GscSoundRelease(NULL,csv);
 assert(!prepare(&q));
 assert(gscLoopSoundStage.diag.reason==COD1_SS_REASON_UNSUPPORTED);
 assert(gscLoopSoundStage.plan&&gscLoopSoundStage.plan->count==1);
 assert(!memcmp(v,gscLoopSoundStage.plan->variants,sizeof(*v)));
 assert(strstr(error,"loop sound prepare refused"));
 assert(finish(&q,0)&&!gscLoopSounds[17].present&&!gscSoundEpoch);
 Cod1SS_ReadReset56(&gscSoundRead56);
 printf("old auto=1 loaded=1 plan=1 refused=1 unsupported=1 rollback=1 reads=%u\n",filesRead);return 0;
}
