"""Commit and cancel real GAME loop pairs, then deliver and retire exact generations."""
import argparse
from pathlib import Path
import subprocess
import tempfile

from run_campaign_blend_packet_test import CHECK as PACKET_CHECK, headers, tokenizer
from run_campaign_entity_knob_test import ROOT, GAME
from run_campaign_sound_blend_test import source as entity_source

HOST = r"""
#include "bg_cod1_loop_sound.h"
#include "g_cod1_script_sound_core.h"
#include "bg_cod1_loop_receipt.h"
#ifndef CS_COD1_SCRIPT_EFFECTS
#define CS_COD1_SCRIPT_EFFECTS 1
#endif
static int cmd_argc;
static const char*cmd_argv[128];
static char cmd_tokenized[2048];
@TOKENIZER@
@CSV@
typedef struct {
 int owned,marker_ready;uint64_t epoch,incarnation,map_epoch,id;void *session;
} GscTestQuakeScene;
static GscTestQuakeScene gscTestQuake={1,1,72,8,51,9,&active};
static GscEntityRef player={51,0,9};
static int GscTestQuakeIdentity(const GscTestQuakeScene*s){return !memcmp(s,&gscTestQuake,sizeof(*s));}
static int GscTestQuakeCurrent(const GscTestQuakeScene*s){return GscTestQuakeIdentity(s)&&active;}
static int GscTestQuakePlayerCurrent(const GscEntityRef*r){return !memcmp(r,&player,sizeof(player));}
static int G_Cod1EntityCapture(const gentity_t*e,GscEntityRef*r){if(e!=g_entities)return 0;*r=player;return 1;}
#define GscTestError EntityError
#define GscCatalogResolve Cod1ScriptSoundResolveModeCached56
typedef struct {
 GscEntityRef owner;Cod1ScriptSoundState state;struct {int pending;}pending;int voiceActive;
} GscSoundOwner;
static GscSoundOwner gscSoundOwners[MAX_GENTITIES];
static char gscSoundIndices[256][128];
static uint64_t gscSoundEpoch;
static Cod1SSAbsentCache56 gscSoundAbsence56;
static int reads,releases,lookups,delivered;
static C1LPacket last;
static int GscSoundList(void*u,char*out,size_t n){assert(n>15);strcpy(out,"one.csv");return 1;}
static int GscSoundRead(void*u,const char*name,char**data,size_t*n){
 assert(!strcmp(name,"soundaliases/one.csv"));++reads;
 *data=(char*)csv;*n=strlen(csv);if(fault==5)++level.time;return 1;
}
static void GscSoundRelease(void*u,char*data){assert(data==csv);++releases;}
static int GscSoundExists(void*u,const char*name){++lookups;return fault!=4&&strstr(name,"sound/")==name;}
void trap_Cvar_VariableStringBuffer(const char*key,char*b,int n){assert(!strcmp(key,"mapname"));snprintf(b,n,"alpha");}
void trap_GetConfigstring(int i,char*b,int n){assert(CQ_EncodeMetadata(b,n,gscTestQuake.epoch));}
void trap_UnlinkEntity(gentity_t*e){assert(e->r.linked);e->r.linked=qfalse;}
void trap_SendServerCommand(int client,const char*text){
 assert(!client);Cmd_TokenizeString(text);assert(C1L_Decode(cmd_argc,cmd_argv,&last));delivered++;
}
int trap_Argc(void){return cmd_argc;}
void trap_Argv(int i,char*b,int n){assert(i<cmd_argc);snprintf(b,n,"%s",cmd_argv[i]);}
@GAME@
static void report(const C1LPacket*p){
 C1PReceipt r=C1P_From(p,C1P_ACCEPTED);char text[C1P_CAPACITY];
 assert(C1P_Encode(text,sizeof(text),&r));Cmd_TokenizeString(text);G_Cod1GscLoopSoundReply(0);
}
static void init(void){
 g_gametype.integer=GT_SINGLE_PLAYER;level.num_entities=SLOT+1;level.time=100;
 g_entities[0].inuse=qtrue;cod1EntityGeneration[0]=player.generation;
}
"""
TEST = r"""
static GscLoopSoundRequest make(GscEntityRef ref,const char*a,const char*b,float fraction){
 static unsigned operation;GscLoopSoundRequest q={0};
 q.owner=ref;q.runtime=9;q.operation=++operation;
 if(a)strcpy(q.alias,a);else q.stop=1;
 if(b){strcpy(q.second,b);q.set_blend=1;}q.fraction=fraction;return q;
}
static int prepare(const GscLoopSoundRequest*q){
 char err[160];return GscLoopSoundHostAPI()->invoke(NULL,q,err,sizeof(err),lease,&active);
}
static int finish(const GscLoopSoundRequest*q,int publish){
 char err[160];return GscLoopSoundHostAPI()->finish(NULL,q,publish,err,sizeof(err),lease,&active);
}
static int play(GscLoopSoundRequest q){
 if(!prepare(&q)||!finish(&q,1)){assert(finish(&q,0));return 0;}return 1;
}
static void frame(int count,int current,int channel){
 G_Cod1GscLoopSoundFrame();assert(delivered==count&&last.live==current&&last.sound.channel==(unsigned)channel);
 assert(gscLoopDeliveries[SLOT].delivery.pending);
}
int main(void){
 GscEntityRef r,other;char err[140];vec3_t xyz={0,0,-12};gentity_t*e=g_entities+SLOT;
 GscLoopSoundRow *row=gscLoopSounds+SLOT;GscLoopSoundPlan*plan;GscLoopSoundRequest q,bad;
 C1LPacket old;int i,kept;
 init();
 assert(EntitySpawnWithFlags(NULL,"script_origin",xyz,0,&other,err,sizeof(err)));
 assert(!play(make(other,"a","b",.5f))&&!reads);G_FreeEntity(e);
 assert(EntitySpawnWithFlags(NULL,"sound_blend",xyz,0,&r,err,sizeof(err)));
 assert(!play(make(r,"a","b",NAN))&&!play(make(r,"a","b",1.01f))&&!reads);
 assert(!play(make(r,"a","c",1))&&!play(make(r,"a","missing",.1f)));
 fault=4;assert(!play(make(r,"a","b",.5f)));fault=5;assert(!play(make(r,"a","b",.5f)));fault=0;
 assert(!row->present&&!e->r.linked&&!gscSoundIndices[1][0]&&reads==releases);
 q=make(r,"a","b",0);assert(prepare(&q));bad=q;bad.fraction=.1f;
 assert(!finish(&bad,1)&&finish(&q,0)&&!row->present);
 assert(prepare(&q)&&finish(&q,1)&&row->present&&e->r.linked);
 assert(finish(&q,0)&&!row->present&&!e->r.linked&&!gscSoundIndices[1][0]);
 assert(play(make(r,"a","b",0)));frame(1,1,2);report(&last);old=last;
 assert(row->state.flags==0x20&&row->state.alias_index==1&&row->secondIndex==2);
 assert(!strcmp(gscSoundIndices[1],"a")&&!strcmp(gscSoundIndices[2],"b"));
 assert(last.blend.fraction==0&&last.blend.second==1.5f&&last.sound.origin[2]==-12);
 plan=row->plan;kept=reads;
 for(i=1;i<=200;i++){
  level.time+=50;
  assert(play(make(r,"A","B",i/200.f)));frame(i+1,1,2);
  assert(row->plan==plan&&reads==kept&&last.blend.fraction==i/200.f);
  report(&old);assert(gscLoopDeliveries[SLOT].delivery.pending);report(&last);
  assert(gscLoopDeliveries[SLOT].delivery.accepted);
 }
 q=make(r,"a","b",0);assert(prepare(&q)&&finish(&q,1)&&finish(&q,0));
 assert(row->plan==plan&&row->fraction==1);
 q=make(r,"c","d",.75f);assert(prepare(&q)&&finish(&q,1)&&finish(&q,0));
 assert(row->plan==plan&&row->fraction==1&&!gscSoundIndices[3][0]);
 xyz[0]=91;assert(EntitySetOrigin(NULL,&r,xyz,err,sizeof(err)));
 frame(202,1,2);assert(last.sound.origin[0]==91);report(&last);
 assert(play(make(r,"c","d",.5f)));frame(203,1,3);
 assert(last.refresh_gain==.5f&&last.sound.dist_max==500000&&last.sound.dist_min==500000);report(&last);
 assert(EntityDeleteInvoke(NULL,&r,level.time,err,sizeof(err),lease,&active));
 frame(204,0,0);assert(!row->present&&last.generation==r.generation);
 assert(EntitySpawnWithFlags(NULL,"sound_blend",xyz,0,&other,err,sizeof(err)));
 assert(play(make(other,"a","b",.2f)));G_Cod1GscLoopSoundFrame();assert(delivered==204);
 report(&last);frame(205,1,2);assert(other.generation==last.generation);report(&last);
 q=make(r,"a","b",.5f);plan=row->plan;
 assert(!prepare(&q)&&!finish(&q,0)&&row->plan==plan&&row->owner.generation==other.generation);
 assert(play(make(other,"c",NULL,0)));frame(206,1,3);assert(last.native_parameters==1);
 report(&last);assert(play(make(other,NULL,NULL,0)));frame(207,0,0);report(&last);
 assert(G_Cod1LoopSoundMapCleanup()&&reads==releases);
 GscLoopDeliveryReset();
 G_FreeEntity(e);assert(EntitySpawnWithFlags(NULL,"sound_blend",xyz,0,&other,err,sizeof(err)));
 fault=3;q=make(other,"a","b",.1f);
 assert(prepare(&q)&&!finish(&q,1)&&finish(&q,0));
 assert(!row->present&&e->inuse&&e->r.linked&&!G_Cod1EntitySameAllocation(&other));
 printf("PASS 207 loop commands, 200 no-read refreshes, cancellation, reallocation, ACK ordering and ordinary loop\n");
 return 0;
}
"""


def source():
    entities = entity_source().split("int main(void)")[0]
    entities = entities.replace("void G_FreeEntity(gentity_t*e){", """
    int G_Cod1LoopSoundBeforeFree(const GscEntityRef*ref);
    void G_FreeEntity(gentity_t*e){
        GscEntityRef ref={cod1EntityEpoch,SLOT,cod1EntityGeneration[SLOT]};
        assert(G_Cod1LoopSoundBeforeFree(&ref));
    """)
    parts = [(GAME / "gsc_host" / ("g_cod1_loop_" + name + "_host.inc")).read_text(encoding="utf-8")
             for name in ("sound", "delivery")]
    csv = PACKET_CHECK[PACKET_CHECK.index("static const char csv[]"):PACKET_CHECK.index("static Cod1SSVariant get(")]
    host = HOST.replace("@TOKENIZER@", tokenizer()).replace("@CSV@", csv)
    return entities + host.replace("@GAME@", "\n".join(parts).replace('#include "../', '#include "'))


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--asan", action="store_true")
    flags = ["/Od", "/fsanitize=address", "/Zi"] if parser.parse_args().asan else ["/O2"]
    with tempfile.TemporaryDirectory() as work:
        path = Path(work)
        headers(path)
        (path / "test.c").write_text(source() + TEST, encoding="utf-8")
        subprocess.run(["cl", "/nologo", "/W3", "/MT", "/std:c11", "/fp:precise", *flags,
                        "/D_CRT_SECURE_NO_WARNINGS", "/I", GAME, "/I", GAME / "cod1_gsc",
                        "/I", ROOT / "src/game/cod1_gsc", "/I", ROOT / "src/game", "/I", ROOT / "src/qcommon",
                        "test.c", "/link", "/incremental:no", "/stack:8388608"], cwd=path, check=True)
        subprocess.run([path / "test.exe"], cwd=path, check=True)


if __name__ == "__main__":
    main()
