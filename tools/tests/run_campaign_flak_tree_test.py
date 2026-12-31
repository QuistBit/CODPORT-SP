"""Exercise placed script_model tree selection with the real BSP owner and GAME dispatch."""
import argparse
from pathlib import Path
import subprocess
import tempfile

import run_campaign_bsp_model_test as bsp
from run_campaign_entity_knob_test import ROOT, GAME, routine, extract

SUPPORT = r"""
static int live=1,builds,trees,frees,relinks,callbacks,failure;
static uint64_t revision,topology,definition;
static int ActorOwnerAllowed(const GscEntityRef*r,int player){
 return !player&&r&&live&&!level.spawning&&G_Cod1EntitySameAllocation(r);
}
static int G_Cod1ScriptFrameEntered(void){return live&&!level.spawning&&!level.restarted;}
int G_Cod1ScriptTreeCurrent(const GscEntityRef *,const GscTreeModel *);
GscTreeModel *G_Cod1ScriptTreeSelectAcquire(const GscEntityRef *,int);
int G_Cod1ScriptRelink(const GscEntityRef *q,const GscTreeModel *previous){
 assert(G_Cod1EntitySameAllocation(q)&&previous->revision<revision);
 relinks++;return 1;
}
static int testFree(const cod1DObjFree_t *q){
 assert(q->key.slot==owner.slot&&q->key.lease&&q->version==COD1_DOBJ_VERSION);
 frees++;revision=topology=definition=0;return COD1_DOBJ_OK;
}
static int testModel(const cod1ScriptModelRequest_t *q,cod1ScriptModelResult_t *out){
 assert(q->key.slot==owner.slot&&q->key.generation==owner.generation&&q->key.epoch==owner.epoch);
 assert(q->key.lease&&q->version==COD1_TREE_API&&q->bytes==sizeof(*q));
 assert(q->expected==revision&&q->topology==topology&&q->modelIndex==9);
 assert(!strcmp(q->path,"xmodel/vehicle_tank_flakpanzer")&&q->gameTime==level.time);
 assert(!G_Cod1ScriptTreeSelectAcquire(&owner,1));builds++;
 if(failure==1)return COD1_DOBJ_INVALID;
 out->version=COD1_TREE_API;out->bytes=sizeof(*out);
 out->topology=topology=81;out->revision=++revision;out->frame=9;
 if(failure==2)owner.generation++;
 if(failure==3)g_entities[owner.slot].s.modelindex++;
 if(failure==4)level.time++;
 if(failure==5)out->topology=0;
 return COD1_DOBJ_OK;
}
#define trap_Cod1DObjScriptModel testModel
#define trap_Cod1DObjFree testFree
"""

SELECT = r"""
typedef struct {
 struct {uint64_t topologySerial;} topology;
 char model[128];uint64_t treeRevision,treeCursor; unsigned treePending;cod1PlaySpace_t treeSpace;
} GscVehicleRow;
static GscVehicleRow *GscVehicleFind(const GscEntityRef *q){return NULL;}
static cod1SpatialActorKey_t GscVehicleKey(GscVehicleRow *row){abort();}
static int GscVehicleTreeCurrent(GscVehicleRow *row,const GscTreeModel *m,const GscEntityTreeRequest *q){abort();}
static int testTree(const cod1TreeSelect_t *q,cod1TreeResult_t *out){
 assert(q->version==COD1_TREE_API&&q->bytes==sizeof(*q)&&q->key.slot==owner.slot);
 assert(q->key.generation==owner.generation&&q->key.epoch==owner.epoch);
 assert(q->expected==revision&&q->topology==topology&&q->gameTime==level.time);
 assert((q->definition&&q->nodes==3)||(!q->definition&&!q->nodes));
 trees++;
 if(failure==7)return COD1_DOBJ_INVALID;
 if(definition!=q->definition){definition=q->definition;revision++;}
 out->version=COD1_TREE_API;out->bytes=sizeof(*out);out->revision=revision;out->frame=9;
 return COD1_DOBJ_OK;
}
static int testPhysical(const GscSession *s,const GscEntityTreeRequest *q,GscEntityTreeCurrent f,
                        void *ctx,int time,int claim){
 return s&&f&&ctx&&time==level.time&&q->now_ms==level.time&&G_Cod1EntitySameAllocation(&q->entity);
}
#define trap_Cod1DObjTree testTree
#define gsc_session_entity_tree_physical testPhysical
#define GscReplaceRecordTree(...) (abort(),0)
"""

FX = r"""
static int tagCalls,tagFault;
static int testTag(const cod1ScriptTagRequest_t *in,cod1ScriptTagResult_t *out){
 assert(in->model.key.slot==owner.slot&&in->model.key.generation==owner.generation&&
        in->model.topology==topology&&in->model.expected==revision&&in->model.gameTime==level.time);
 memset(out,0,sizeof(*out));out->version=in->version;out->bytes=sizeof(*out);
 out->topology=topology;out->revision=revision;out->frame=9;
 ++tagCalls;
 if(!strcmp(in->name,"absent")){out->index=-1;return COD1_DOBJ_TAG_ABSENT;}
 assert(!strcmp(in->name,"tag_flash"));out->index=5;
 if(in->expectedIndex>=0){
  assert(in->expectedIndex==5);
  out->hasMatrix=1;out->matrix[0][0]=out->matrix[1][1]=out->matrix[2][2]=1;
  out->matrix[3][0]=42;
  if(tagFault==1)++out->frame;
  if(tagFault==2)++scriptModelThreads[owner.slot].playback.cursor;
 }
 return COD1_DOBJ_OK;
}
#define G_Cod1LinkReadStamp(...) (abort(),0)
#define trap_Cod1DObjScriptTag testTag
#define G_Cod1VehicleScriptTag(...) (abort(),0)
#define G_Cod1VehicleBodyTag(...) (abort(),0)
#define G_Cod1VehicleScriptTree(...) (abort(),0)
#define G_Cod1GscNativeCampaignActive() 1
#define G_Cod1EntityTagFxQuery(...) (abort(),0)
@TAGS@
#include "bg_cod1_entity_link_math.h"
#include "gsc_host/g_cod1_vehicle_tag_fx.inc"
static void fx(void){
 GscVehicleFxPin pin={0};
 GscTagFxQuery q={0};
 cod1TagPose_t pose;
 gentity_t *e=g_entities+owner.slot;
 ScriptModelThreadOwner *r=scriptModelThreads+owner.slot;
 q.phase=GSC_TAG_FX_MODEL;q.entity=owner;q.bone_index=-1;
 e->r.currentOrigin[0]=100;
 assert(GscVehicleFxQuery(&pin,&q,0)&&pin.active&&pin.script&&q.model_present&&!tagCalls);
 assert(q.model_identity==topology&&!strcmp(q.model_name,e->model));
 q.phase=GSC_TAG_FX_BONE;strcpy(q.tag,"absent");
 assert(GscVehicleFxQuery(&pin,&q,0)&&q.bone_index==-1&&tagCalls==1);
 strcpy(q.tag,"tag_flash");
 assert(GscVehicleFxQuery(&pin,&q,0)&&q.bone_index==5&&tagCalls==2);
 assert(!GscVehicleFxSampleError(&pin,&q,&pose)&&tagCalls==3&&pose.origin[0]==142);
 ++r->tree.revision;assert(GscVehicleFxSampleError(&pin,&q,&pose));--r->tree.revision;
 ++q.entity.generation;assert(GscVehicleFxSampleError(&pin,&q,&pose));--q.entity.generation;
 ++level.framenum;assert(GscVehicleFxSampleError(&pin,&q,&pose));--level.framenum;
 e->r.currentOrigin[0]=99;assert(GscVehicleFxSampleError(&pin,&q,&pose));e->r.currentOrigin[0]=100;
 ++r->playback.cursor;assert(GscVehicleFxSampleError(&pin,&q,&pose));--r->playback.cursor;
 assert(tagCalls==3);
 tagFault=1;assert(GscVehicleFxSampleError(&pin,&q,&pose)&&tagCalls==4);
 tagFault=2;assert(GscVehicleFxSampleError(&pin,&q,&pose)&&tagCalls==5);--r->playback.cursor;
 tagFault=0;e->r.currentOrigin[0]=0;
}
"""

TEST = r"""
static unsigned char sessionData[16];
static int current(void *ctx,const GscEntityTreeRequest *q){
 assert(ctx==sessionData&&G_Cod1EntitySameAllocation(&q->entity));
 callbacks++;
 if(failure==6&&callbacks==2)owner.generation++;
 return 1;
}
static int apply(int select){
 GscEntityTreeRequest q={0};
 q.entity=owner;q.now_ms=level.time;
 if(select){
  q.runtime_identity=11;q.program_identity=12;q.catalog_identity=13;q.definition_identity=14;
  q.tree_index=7;q.compiled_count=3;strcpy(q.tree,"panzerflak");
 }
 return GscEntityTreeApply((const GscSession*)sessionData,&q,current,sessionData);
}
static void prepare(void){
 gentity_t *e=g_entities+owner.slot;
 C1PathEntityRecord *r=cod1PathEntities+owner.slot;
 memset(e,0,sizeof(*e));memset(r,0,sizeof(*r));
 callbacks=0;failure=0;level.time=1350;level.framenum=27;level.num_entities=(int)owner.slot+1;
 level.spawning=1;level.restarted=0;e->s.number=(int)owner.slot;e->inuse=1;
 e->classname="script_model";e->model="xmodel/vehicle_tank_flakpanzer";
 r->entity=owner;r->kind=7;r->birth=2;
 SP_cod1_script_model(e);
 level.spawning=0;
 assert(r->modelThread==1&&r->birth==3&&G_Cod1PlacedModelThreadCurrent(&owner,owner.generation));
 assert(!ScriptModelThreadCurrent(&owner,owner.generation));
}
int main(void){
 int i;
 ScriptModelThreadOwner *r=scriptModelThreads+owner.slot;
 GscEntityRef stale;
 GscTreeModel *m;
 prepare();
 assert(!G_Cod1ScriptTreeAcquire(&owner)&&!G_Cod1ScriptTreeSelected(&owner));
 assert(!G_Cod1ScriptTreeSelectAcquire(&owner,0)&&!builds);
 assert(apply(1)&&builds==1&&trees==1&&relinks==2&&callbacks==2);
 m=G_Cod1ScriptTreeSelected(&owner);
 assert(m&&m->topology==81&&m->revision==2&&m->key.lease);
 assert(G_Cod1ScriptTreeSelectAcquire(&owner,0)==m);
 assert(G_Cod1ScriptPlayback(&owner,m)==&r->playback&&!r->born);
 fx();
 stale=owner;++stale.generation;
 assert(!G_Cod1ScriptTreeSelectAcquire(&stale,0)&&builds==1);
 assert(G_Cod1PlacedModelThreadCurrent(&owner,owner.generation));
 assert(!r->born&&!ScriptModelThreadCurrent(&owner,owner.generation));
 assert(!G_Cod1ScriptTreeAcquire(&owner)&&G_Cod1RuntimeScriptContents(&owner)==-1);
 ScriptModelThreadBorn(&owner);assert(!r->born&&G_Cod1ScriptTreeCurrent(&owner,m));
 assert(apply(1)&&builds==1&&trees==2&&relinks==2);
 assert(apply(0)&&!G_Cod1ScriptTreeSelected(&owner)&&!r->playback.space.definition);
 assert(apply(1)&&G_Cod1ScriptTreeSelected(&owner)==m&&builds==1);
 stale=owner;stale.generation++;
 assert(!G_Cod1ScriptTreeSelectAcquire(&stale,1)&&G_Cod1ScriptTreeCurrent(&owner,m));
 assert(ScriptTreeRelease(&owner)&&!r->tree.key.lease&&frees==1);
 for(i=1;i<=7;i++){
  owner.generation++;prepare();stale=owner;failure=i;
  assert(!apply(1));
  assert(!G_Cod1ScriptTreeSelected(&owner));
  assert(ScriptTreeRelease(&stale));
 }
 owner.generation++;prepare();
 cod1PathEntities[owner.slot].modelThread=0;
 assert(!apply(1));
 owner.generation++;prepare();g_entities[owner.slot].classname="script_origin";
 assert(!apply(1));g_entities[owner.slot].classname="script_model";assert(!apply(1));
 owner.generation++;prepare();
 level.spawning=1;assert(!apply(1));level.spawning=0;
 level.restarted=1;assert(!apply(1));level.restarted=0;
 assert(apply(1));stale=owner;owner.generation++;prepare();assert(!apply(1));
 assert(ScriptTreeRelease(&stale)&&apply(1));assert(ScriptTreeRelease(&owner));
 owner.generation++;prepare();memset(cod1PathEntities+owner.slot,0,sizeof(*cod1PathEntities));
 ScriptModelThreadBorn(&owner);assert(r->born&&r->kind==1);
 assert(apply(1)&&G_Cod1ScriptTreeAcquire(&owner)==&r->tree);
 assert(!G_Cod1PlacedModelThreadCurrent(&owner,owner.generation)&&ScriptTreeRelease(&owner));
 printf("PASS BSP and dynamic trees, clear, reselect, stale roles, slot reuse, %d model builds and %d tree calls\n",builds,trees);
 return 0;
}
"""


def source():
    host = GAME / "gsc_host"
    model = host / "g_cod1_script_model_thread.inc"
    registry = GAME / "g_cod1_path_entity_registry.inc"
    dispatch = host / "g_cod1_gsc_test.c"
    header = GAME / "g_cod1_entity_host.h"
    tree = extract(header, "typedef struct {\n    cod1SpatialActorKey_t key;", "int G_Cod1ScriptTag(")
    pre = bsp.CHECK.split("/* Real model path */")[0]
    pre = pre.replace("typedef struct {uint64_t epoch;uint32_t slot,generation;} GscEntityRef;",
                      '#include "gsc_fixture.h"\n#include "gsc_session.h"\n#include "cod1_dobj.h"\n'+tree)
    pre = pre.replace("owner={7,19,4}", "owner={7,MAX_CLIENTS+7,4}")
    pre = pre.replace("static int G_Cod1PlacedModelThreadRole(const GscEntityRef*r){assert(G_Cod1EntitySameAllocation(r));return 1;}",
                      "int G_Cod1PlacedModelThreadRole(const GscEntityRef*);")
    return "\n".join([
        pre, SUPPORT,
        extract(registry, "typedef struct {", "static int Cod1PathProjectionActive("),
        routine(registry, "static C1PathEntityRecord*Cod1PathEntityPending("),
        routine(registry, "static void Cod1PathEntityModelBorn("),
        routine(registry, "int G_Cod1PlacedModelThreadCurrent("),
        routine(GAME / "g_cod1_mapspawn.h", "static void SP_cod1_script_model("),
        extract(model, "typedef struct {GscEntityRef owner;", "/* Only the native map binding"),
        extract(model, "/* Each registration has one stable owner", "/* Caller owns the script action"),
        routine(model, "int G_Cod1RuntimeScriptContents("),
        SELECT,
        FX.replace("@TAGS@", extract(model, "static int ScriptTagQuery(", "/* A model starts at C4=")),
        extract(dispatch, "static int GscTreeModelCurrent(", '#include "g_cod1_record_replace.inc"'),
        routine(ROOT / "src/game/gsc_host/g_cod1_record_replace.inc", "static int GscTreeModelApply("),
        routine(dispatch, "static int GscEntityTreeApply("),
        TEST,
    ])


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--asan", action="store_true")
    flags = ["/Od", "/fsanitize=address", "/Zi"] if parser.parse_args().asan else ["/O2"]
    with tempfile.TemporaryDirectory() as work:
        path = Path(work)
        (path / "test.c").write_text(source(), encoding="utf-8")
        subprocess.run(["cl", "/nologo", "/W3", "/MT", "/std:c11", "/fp:precise", *flags,
                        "/D_CRT_SECURE_NO_WARNINGS", "/DGAMEDLL", "/I", GAME, "/I", GAME / "cod1_gsc",
                        "/I", ROOT / "src/game", "/I", ROOT / "src/game/cod1_gsc", "/I", ROOT / "src/qcommon",
                        "test.c", "/link", "/incremental:no"], cwd=path, check=True)
        subprocess.run([path / "test.exe"], cwd=path, check=True)


if __name__ == "__main__":
    main()
