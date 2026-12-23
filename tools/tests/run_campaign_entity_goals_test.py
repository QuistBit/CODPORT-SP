"""Trace a linked entity method through both VMs, Session, GAME goals and the server clock."""
import argparse
from pathlib import Path
import subprocess
import tempfile

from run_campaign_entity_knob_test import GAME, ROOT, SERVER, extract, routine
from run_campaign_vehicle_event_test import stage

PREFIX = r"""
#include "gsc_session.c"
#include <assert.h>
#include <stdio.h>
#include <math.h>
#include "game/cod1_entity_knob.h"
#include "qcommon/cod1_actor_generic_clock14.h"
#define Z_Malloc(n) calloc(1,n)
#define Z_Free free
enum {COD1_DOBJ_OK=1, COD1_VEHICLE_NET_MARKER=34};
typedef struct {uint64_t epoch; unsigned slot,generation; uint64_t lease;} cod1SpatialActorKey_t;
typedef struct cdPlayback_s cdPlayback_t;
typedef struct cdAssets_s cdAssets_t;
typedef struct {unsigned nodes;cdPlayback_t *playback;cdAssets_t *assets;unsigned inheritedClip;} cdTree_t;
typedef struct c1ab14Clip_s c1ab14Clip_t;
void __cdecl G_Printf(const char*fmt,...){(void)fmt;}
extern int R243ProgramSelectFlaggedAll(GscProgram*);
extern int R243RuntimeSelectFlaggedAll(GscRuntime*);
"""

ENV = r"""
static GscSession bridge;
static GscRuntime *rt;
static GscEntityRef ref={51,17,6};
static int live,steps,loads,registered,failAt,vehicle;
static unsigned driveIndex;
static int cert(uint64_t e){return e==51&&live;}
static GscMapExecutionCertificate map={51,cert};
static struct {int time,framenum;} level;
static struct {int integer;} g_debugMove;
static struct {struct {int density;} s;} g_entities[64];
static GscTreeModel model;
static GscScriptPlayback play;
typedef struct { uint64_t treeCursor;cod1PlaySpace_t treeSpace; } GscVehicleRow;
static GscVehicleRow row;
static cdTree_t tree;
static cdAssets_t assets;
static c1anm14Metadata_t meta[32];
static cdScriptSpace_t space;
static cod1PlayBatch_t batch;
static int G_Cod1EntitySameAllocation(const GscEntityRef *q){return live&&!memcmp(q,&ref,sizeof(ref));}
static GscTreeModel *G_Cod1ScriptTreeSelected(const GscEntityRef*q){
 return !vehicle&&G_Cod1EntitySameAllocation(q)&&play.space.definition?&model:NULL;
}
static GscScriptPlayback *G_Cod1ScriptPlayback(const GscEntityRef*q,const GscTreeModel*m){
 return !vehicle&&G_Cod1EntitySameAllocation(q)&&m==&model?&play:NULL;
}
static int G_Cod1ScriptPlayingSet(const GscEntityRef*q,GscTreeModel*m){
 assert(!vehicle&&m==&model&&G_Cod1EntitySameAllocation(q)&&play.cursor);
 registered++;return 1;
}
static GscVehicleRow *GscVehicleFind(const GscEntityRef*q){
 return vehicle&&G_Cod1EntitySameAllocation(q)?&row:NULL;
}
static int G_Cod1VehicleScriptTree(const GscEntityRef*q,GscTreeModel*m){
 if(!GscVehicleFind(q))return 0;
 *m=model;return 1;
}
static int G_Cod1ScriptFrameEntered(void){return 1;}
static int G_Cod1ScriptTreeCurrent(const GscEntityRef*q,const GscTreeModel*m){
 return !vehicle&&m==&model&&G_Cod1EntitySameAllocation(q);
}
static int GscVehicleTreeCurrent(GscVehicleRow*r,const GscTreeModel*m,const GscEntityTreeRequest*q){
 return vehicle&&r==&row&&!memcmp(m,&model,sizeof(model))&&G_Cod1EntitySameAllocation(&q->entity);
}
/* Only model registration and file loading are synthetic. Decode the layout
 * from Session rows, then run the production server commands and clock. */
static int trap_Cod1DObjPlayback(const cod1PlayRequest_t*q,const cod1PlayLayout_t*layout,
 cod1PlayResult_t*out,cod1PlayBatch_t*unused){
 static const unsigned expected[]={COD1_PLAY_FLAGGED_ANIM_RESTART,COD1_PLAY_FLAGGED_ANIM,
    COD1_PLAY_SET_ANIM,COD1_PLAY_SET_KNOB,COD1_PLAY_SET_KNOB_RESTART,
    COD1_PLAY_FLAGGED_KNOB,COD1_PLAY_FLAGGED_KNOB_RESTART,COD1_PLAY_FLAGGED_KNOB_ALL,
    COD1_PLAY_FLAGGED_KNOB_ALL_RESTART};
 unsigned i,order[32];
 assert(q->version==COD1_PLAYBACK_VERSION&&q->bytes==sizeof(*q)&&
        q->gameTime==level.time&&q->key.slot==17&&q->space.index==2&&
        q->topology==11&&q->revision==18);
 *out=(cod1PlayResult_t){0};
 out->version=q->version;out->bytes=sizeof(*out);out->frame=9;
 if(layout){
  assert(!loads&&!q->cursor&&!steps&&q->operation==COD1_PLAY_LOAD);
  loads++;tree.nodes=q->space.nodes;assert(tree.nodes>2&&tree.nodes<6);
  tree.assets=&assets;
  space=(cdScriptSpace_t){q->space.runtime,q->space.program,q->space.catalog,q->space.index};
  for(i=0;i<tree.nodes;i++){
   order[i]=i;
   assets.def[i].parent=layout->row[i].parent;assets.def[i].children=layout->row[i].children;
   if(assets.def[i].children)continue;
   assert(!strcmp(layout->row[i].name,"idle")||!strcmp(layout->row[i].name,"drive"));
   if(!strcmp(layout->row[i].name,"drive"))driveIndex=i;
   meta[i].magic=C1ANM14_MAGIC;meta[i].count=1;meta[i].frequency=2;
   meta[i].notes[0].token=1;meta[i].notes[0].phase=1;strcpy(meta[i].payload[0],"end");
   assets.meta[i]=meta+i;assets.hz[i]=2;
  }
  assert(driveIndex&&C1AGF14_Build(assets.def,tree.nodes,order,&assets.topology));
  if(failAt==5)live=0;
  if(failAt==6)model.revision++;
  if(failAt==7){play.space.catalog++;row.treeSpace.catalog++;}
  if(failAt==8)bridge.view.session_id++;
  return COD1_DOBJ_OK;
 }
 assert(loads==1&&steps<9&&q->operation==expected[steps]&&q->cursor==steps);
 if(failAt==9)return 0;
 if(steps==0||steps==8)assert((q->clip&65535)==driveIndex);
 if(!steps)assert(q->origin[0]==1&&q->origin[1]==0&&q->origin[2]==1&&!strcmp(q->notify,"arrive"));
 else assert(q->gameTime==1250);
 assert((q->operation<=COD1_PLAY_FLAGGED_KNOB_ALL_RESTART)?
  CDPA_FlaggedKnob(&tree,q,&space):CDPA_AnimGoal(&tree,q,&space));
 out->cursor=++steps;return COD1_DOBJ_OK;
}
"""
CHECK = r"""
static int invoke(void*u,const GscEntityTreeRequest*q,char*err,size_t n,GscEntityTreeCurrent f,void*c){
 int ok;
 assert(u==&bridge&&q->tree_index==2&&q->now_ms==level.time-750);
 if(q->method==GSC_ANIMATION_USE_TREE){
  assert(f(c,q)&&gsc_session_entity_tree_physical(&bridge,q,f,c,level.time,1));
  play.space=row.treeSpace=GscTreeSpace(q);
  if(failAt==4){play.space.definition++;row.treeSpace.definition++;}
  return 1;
 }
 ok=GscEntityGoalInvoke(&bridge,q,f,c);
 if(ok)assert(!gsc_session_entity_tree_physical(&bridge,q,f,c,level.time,1));
 return ok;
}
static int lookup(void*u,const char*a,const char*b,GscEntityRef*e,int*f,char*m,size_t n){
 *f=1;*e=ref;return 1;
}
static int writepos(void*u,const GscEntityRef*e,const float*p,char*m,size_t n){abort();return 0;}
static int valid(void*u,const GscEntityRef*e){return G_Cod1EntitySameAllocation(e);}
static int running(void*u){return 1;}
static int onfog(void*u,const GscFogEvent*g){return 0;}
static int unused_check(void*u,const GscEntityRef*q,uint64_t i,int t,char*e,size_t n,int(*f)(void*),void*c){
 abort();return 0;
}
static int unused_command(void*u,const GscActorAnimationRequest*q,char*e,size_t n,int(*f)(void*),void*c){
 abort();return 0;
}
static int query(void*u,const GscNodeQueryRequest*q,GscNodeRef*o,size_t n,size_t*t,char*e,size_t z,int(*f)(void*),void*c){abort();return 0;}
static int node(void*u,const GscNodeRef*q,int t,int*b,char*e,size_t z,int(*f)(void*),void*c){abort();return 0;}
static int readnode(void*u,const GscNodeRef*q,const char*k,int t,GscNodeFieldValue*v,char*e,size_t z,int(*f)(void*),void*c){abort();return 0;}
static void run(int stack,int veh,int bad){
 char error[1024]={0},script[1536];
 GscEntityHost entities={NULL,lookup,writepos,valid};
 GscEntityAccessHost access={0};
 GscEntityControlHost controls={0};
 GscEntityTreeHost host={&bridge,session_entity_tree_invoke};
 GscActorAnimationHost h={NULL,unused_check,unused_command};
 GscNodeQueryHost nodes={NULL,query,node,readnode};
 GscMapAnimationNames names={0};
 GscMapAnimationNamespaceSelection resources={0};
 GscProgram*g=gsc_program_create_with_dynamic_randomfloat();
 GscAnimationCatalog*def,*rig;
 const char*atr="discarded\nidle\ndrive\n";
 const char*command=bad==1?"self setflaggedanimrestart(\"arrive\",%drive,0);":
  bad==2?"self setflaggedanimrestart(\"arrive\",%drive,1,0,-1);":
  bad==3?"self setflaggedanimrestart(\"\",%drive);":
  "self setflaggedanimrestart(\"arrive\",a,1,0,1);";
 int ok;
 #define MUST(x) do{if(!(x)){fprintf(stderr,"%d stack=%d vehicle=%d bad=%d %s %s\n",__LINE__,stack,veh,bad,error,rt?gsc_runtime_error(rt):"");abort();}}while(0)
 live=1;driveIndex=0;vehicle=veh;failAt=bad;steps=registered=loads=0;
 memset(&play,0,sizeof(play));memset(&bridge,0,sizeof(bridge));
 memset(&row,0,sizeof(row));memset(&tree,0,sizeof(tree));memset(&assets,0,sizeof(assets));
 memset(&model,0,sizeof(model));
 level.time=750;level.framenum=7;
 g_entities[17].s.density=veh?COD1_VEHICLE_NET_MARKER:0;
 model.key=(cod1SpatialActorKey_t){51,17,6,3};model.revision=18;
 model.topology=11;model.script=!veh;
 if(!veh){play.recordLive=1;play.clip=0x20001;memset(play.record,0x53,sizeof(play.record));}
 strcpy(names.names[0],"generic_human");strcpy(names.names[1],"rig");names.count=2;
 def=gsc_animation_catalog_parse("generic_human",atr,strlen(atr),error,sizeof(error));
 rig=gsc_animation_catalog_parse("rig",atr,strlen(atr),error,sizeof(error));
 resources.map_certificate=map;resources.catalogs[0]=def;resources.catalogs[1]=rig;
 MUST(g&&def&&rig&&gsc_program_select_anim_data(g)&&
      gsc_program_select_map_animation_namespace(g,&names)&&
      gsc_program_select_entity_tree(g)&&gsc_program_select_map_actor_animations(g)&&
      gsc_program_select_node_queries(g)&&gsc_program_select_waittillmatch(g)&&
      R243ProgramSelectFlaggedAll(g)&&gsc_program_select_r233_flagged_all_restart(g));
 MUST(gsc_module_compile(g,"caller","#using_animtree(\"rig\");"
    "main(){e=getent(\"one\",\"targetname\");e useanimtree(#animtree);e shared\\use::apply(%drive);}",error,sizeof(error)));
 snprintf(script,sizeof(script),"#using_animtree(\"rig\"); apply(a){%s"
    "self waittillmatch(\"arrive\",\"end\"); self setflaggedanim(\"start\",%%idle);"
    "self setanim(a,0); self setanimknob(%%idle); self setanimknobrestart(a);"
    "self setflaggedanimknob(\"brake\",%%idle); self setflaggedanimknobrestart(\"turn\",a);"
    "self setflaggedanimknoball(\"first\",%%idle,%%root);"
    "self setflaggedanimknoballrestart(\"final\",a,%%root);}",command);
 MUST(gsc_module_compile(g,"shared/use",script,error,sizeof(error))&&
      gsc_program_link_with_dynamic_randomfloat(g,"caller",error,sizeof(error)));
 rt=gsc_runtime_new_with_dynamic_randomfloat(g,onfog,NULL,&entities,&access,&controls,
    NULL,NULL,NULL,NULL,NULL,NULL,NULL,NULL,NULL,
    NULL,NULL,NULL,NULL,NULL,NULL,NULL,NULL,NULL,
    NULL,NULL,NULL,NULL,NULL,NULL,NULL,NULL,NULL,error,sizeof(error));
 MUST(rt&&gsc_runtime_select_anim_data(rt,&map)&&
      gsc_runtime_select_map_animation_namespace(rt,&resources)&&gsc_runtime_select_entity_tree(rt,&host)&&
      gsc_runtime_select_node_queries(rt,&nodes)&&gsc_runtime_select_waittillmatch(rt)&&
      gsc_runtime_select_map_actor_animations(rt,&h)&&R243RuntimeSelectFlaggedAll(rt)&&
      gsc_runtime_select_r233_flagged_all_restart(rt));
 if(stack)MUST(gsc_runtime_select_stack_vm(rt,error,sizeof(error)));
 bridge.runtime=rt;bridge.program=g;bridge.busy=bridge.root_map_enabled=bridge.animation_namespace_enabled=1;
 bridge.view.state=GSC_SESSION_RUNNING;bridge.view.session_id=23;
 bridge.view.origin_host_ms=bridge.view.last_host_ms=750;
 bridge.root_map=bridge.animation_namespace_map=map;
 bridge.map_animation_names=names;bridge.animation_namespace_catalogs[0]=def;bridge.animation_namespace_catalogs[1]=rig;
 bridge.entity_tree=(GscEntityTreeHost){&bridge,invoke};
 ok=gsc_start_with_map(rt,&map,running,NULL);
 if(!bad){
  int woken=-1;
  GscEventValue ev={0};
  cod1PlayRequest_t q={0};
  MUST(ok&&loads==1&&steps==1&&registered==!veh);
  ev.kind=GSC_EVENT_STRING;strcpy(ev.string,"wrong");
  MUST(gsc_notify_entity_with_payload(rt,&ref,"arrive",&ev,1,&woken)&&woken==0);
  for(unsigned i=1;i<=10;i++){
   cod1PlayResult_t result={0};
   level.time+=50;level.framenum++;
   bridge.view.logical_ms+=50;bridge.view.last_host_ms=level.time;
   q.gameTime=level.time;q.operation=COD1_PLAY_PREPARE;
   MUST(CDPA_Clock(&tree,&q,&space,&result,NULL));
   q.operation=COD1_PLAY_STEP;
   MUST(CDPA_Clock(&tree,&q,&space,&result,&batch)&&!result.resume&&result.count==(i==10));
   if(result.count){
    strcpy(ev.string,batch.events[0].payload);
    MUST(gsc_notify_entity_with_payload(rt,&ref,batch.events[0].name,&ev,1,&woken)&&woken==1);
   }
   MUST(gsc_advance(rt,i*50)&&steps==(i==10?9:1));
  }
  MUST(!gsc_active_threads(rt)&&registered==(veh?0:9)&&(veh?row.treeCursor:play.cursor)==9);
  MUST(tree.playback&&tree.playback->state.flags[driveIndex].token&&
       !strcmp(tree.playback->names[tree.playback->state.flags[driveIndex].token-1],"final"));
 }else MUST(!ok&&!steps&&!registered&&!play.cursor&&!row.treeCursor&&!tree.playback&&loads==(bad>=5));
 MUST(!bridge.entity_tree_call);
 if(!veh){
  MUST(play.recordLive&&play.clip==0x20001);
  for(unsigned i=0;i<sizeof(play.record);i++)MUST(play.record[i]==0x53);
 }
 live=1;
 if(tree.playback)CDP_Destroy(tree.playback);
 gsc_runtime_free(rt);rt=NULL;gsc_program_free(g);
 gsc_animation_catalog_free(rig);gsc_animation_catalog_free(def);
}
int main(void){
 for(int s=0;s<2;s++){
  for(int v=0;v<=1;v++)for(int b=0;b<=9;b++)run(s,v,b);
  printf("PASS mode=%d vehicle and script model, nine goals, waittillmatch at 500ms, 18 refusals\n",s);
 }
 return 0;
}
"""


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--asan", action="store_true")
    args = parser.parse_args()
    shared = GAME / "cod1_dobj.h"
    owner = GAME / "g_cod1_entity_host.h"
    host = GAME / "gsc_host/g_cod1_gsc_test.c"
    api = SERVER / "sv_cod1_play_api.inc"
    storage = SERVER / "sv_cod1_script_playback.inc"
    play = ROOT / "src/game/gsc_host/g_cod1_entity_playback.inc"
    text = "".join([
        PREFIX,
        extract(shared, "#define COD1_PLAYBACK_VERSION", "/* Paired ABI83"),
        extract(owner, "typedef struct {\n    cod1SpatialActorKey_t key;", "int G_Cod1ScriptTag("),
        extract(storage, "typedef struct {", "/* Private synchronous access"),
        "static void CDP_Read(" + storage.read_text(encoding="utf-8").split("static void CDP_Read(", 1)[1] + "\n",
        extract(api, "struct cdAssets_s {", "static cdAssets_t *cdAssetList;"),
        routine(api, "static int CDPA_FlaggedKnob("),
        routine(api, "static int CDPA_AnimGoal("),
        routine(api, "static int CDPA_Clock("),
        ENV,
        routine(host, "static int GscTreeModelCurrent("),
        routine(host, "static cod1PlaySpace_t GscTreeSpace("),
        extract(play, "static int GscPlaybackResult(", "static int GscPlaybackInvoke("),
        CHECK,
    ])
    with tempfile.TemporaryDirectory() as temp:
        path = Path(temp)
        stage(path)
        (path / "goals.c").write_text(text, encoding="utf-8")
        flags = ["/Od", "/Zi", "/fsanitize=address"] if args.asan else ["/O2"]
        subprocess.run(["cl", "/nologo", "/W3", "/std:c11", "/MT", "/Gy", "/Gw", *flags,
                        "/D_CRT_SECURE_NO_WARNINGS", "/Isrc/game", "/Isrc/game/cod1_gsc",
                        "/I", ROOT / "src", "/I", ROOT / "src/game", "/I", ROOT / "src/qcommon",
                        "goals.c", "src/game/cod1_gsc/gsc_native_imports.c",
                        "src/game/cod1_gsc/gsc_fixture.c", "/link", "/opt:ref", "/incremental:no"],
                       cwd=path, check=True)
        subprocess.run([path / "goals.exe"], cwd=path, check=True)


if __name__ == "__main__":
    main()
