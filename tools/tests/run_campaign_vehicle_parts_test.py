"""MSVC x86. Production GAME parts, vehicle receipt and linked children.
The register and three engine calls are fixture boundaries. The companion
run_render_script_pose.py uses the real SERVER loader, tag reads and mesh.
"""
import argparse
import subprocess
import tempfile
from pathlib import Path
import run_campaign_vehicle_tree_link_test as pins

ROOT, GAME = pins.ROOT, pins.GAME


def source():
    def cut(src, first, last):
        i=src.index(first)
        return src[i:src.index(last,i+len(first))]

    def read(name):
        p=GAME/"gsc_host"/("g_cod1_"+name+".inc")
        return p.read_text(encoding="utf-8")

    original=pins.source().split("int main(void){")[0]
    assert original.count("topology==6")==2
    original=original.replace("topology==6", "topology==gscVehicles->topology.topologySerial")
    original=original.replace("GscEntityRef owner;int broken;} ScriptModelThreadOwner;",
        "GscEntityRef owner;int broken,born,kind,editing,loading;cod1ScriptParts_t parts;} ScriptModelThreadOwner;")
    header=(GAME/"g_cod1_vehicle.h").read_text(encoding="utf-8")
    return original + "\n" + "\n".join((
        cut(header, "typedef int (*cod1VehiclePartEdit_t)", "int G_Cod1VehicleChangeParts("),
        cut(read("vehicle_host"),"static int GscVehicleSameRow(","/* GAME 46090"),
        cut(read("actor_registry"),"static inline int ActorOverlap(", '#include "g_cod1_actor_scripted_lifecycle.inc"'),
        cut((GAME/"gsc_host/g_cod1_entity_host.c").read_text(encoding="utf-8"),
            "static void EntityError(", '#include "g_cod1_actor_registry.inc"'),
        DEFS,cut(read("vehicle_driver"), "static uint64_t GscVehicleSeatEdge(", "static int GscVehicleDriverSampleRead("),
        read("vehicle_parts"),TEST))


DEFS = r"""
#include "gsc_native_imports.h"
#include "gsc_string_cast.h"
typedef GscStringCastValue cod1ActorModelValue_t;
typedef GscStringCastResult cod1ActorModelString_t;
#include "gsc_host/g_cod1_model_string.inc"
static cod1ScriptParts_t gscVehicleParts[32];
static char names[32][64],error[384];
static int calls,registrations,changes,invalidate,mutate,gscVehicleCancelled;
static int gscVehicleFramesSelected=1,gscTestStopRequested;
static const GscSession *gscTestSession=(const GscSession *)token;
static uint64_t gscTestId=42;
int gsc_session_is_running(const GscSession *s,uint64_t id){
    return s==(const GscSession *)token&&id==42;
}
typedef struct {GscEntityRef entity;uint64_t completion;} cod1PlayerLifetime_t;
static uint64_t playerCompletion;
static int G_Cod1PlayerLifetimeRead(const GscEntityRef *q,cod1PlayerLifetime_t *out){
    out->entity=*q;out->completion=playerCompletion;return q->slot==0;
}
int Q_stricmp(const char *a,const char *b){return _stricmp(a,b);}
void trap_GetConfigstring(int index,char *text,int cap){
    int i=index-CS_MODELS;
    assert(i>=0&&i<32&&strlen(names[i])<(size_t)cap);
    strcpy(text,names[i]);
    if(mutate==1)++gscVehicles->serial;
    if(mutate==2)++playerCompletion;
}
int G_Cod1ScriptModelResolve(const char *model,const char **stable){
    assert(strlen(model)<64&&registrations<30);
    int index=++registrations;
    *stable=strcpy(names[index],model);
    if(mutate==3)++gscVehicles->treeRevision;
    if(mutate==4)++g_entities[CAR].r.linkcount;
    if(mutate==5)++level.framenum;
    if(mutate==6)++gscTestId;
    if(mutate==7)gscVehicleCancelled=1;
    return index;
}
int trap_Cod1DObjScriptModel(const cod1ScriptModelRequest_t *q,cod1ScriptModelResult_t *out){
    const cod1VehicleComposition_t *v=(const cod1VehicleComposition_t *)q;
    cod1VehicleCompositionResult_t *complete=(cod1VehicleCompositionResult_t *)out;
    unsigned n=v->models.parts.count;
    assert(q->version==COD1_VEHICLE_COMPOSITION_API&&q->bytes==sizeof(*v)&&v->resultBytes==sizeof(*complete));
    assert(q->gameTime==750&&q->key.slot==CAR&&q->key.generation==1&&q->key.lease==37&&q->key.epoch==51);
    assert(q->topology==gscVehicles->topology.topologySerial&&q->expected==serverRevision);
    assert(q->modelIndex==5&&!strcmp(q->path,"xmodel/range")&&n<8);
    for(unsigned i=0;i<n;++i){
        const cod1ScriptPart_t *p=v->models.parts.part+i;
        assert(!strcmp(names[p->index],p->path)&&!strcmp(p->tag,"tag_body"));
    }
    ++calls;
    if(mutate==8)return COD1_DOBJ_STALE;
    out->version=q->version;out->bytes=sizeof(*complete);out->frame=9;
    if(serverSpace.definition)++serverRevision;
    out->revision=serverRevision;out->topology=q->topology+1;
    complete->summary.version=COD1_DOBJ_VERSION;
    complete->summary.bytes=sizeof(complete->summary);
    complete->summary.topologySerial=out->topology;
    complete->summary.modelCount=1+n;complete->summary.boneCount=23+n;
    if(mutate==9)++complete->summary.topologySerial;
    if(mutate==10)++gscVehicles->serial;
    if(mutate==11)++complete->summary.firstModelBounds.maxs[2];
    if(mutate==12)++gscVehicles->treeCursor;
    if(mutate==13)++out->revision;
    return COD1_DOBJ_OK;
}
"""
TEST=r"""
#define ScriptModelThreadCurrent(...) (abort(),0)
#define ScriptSetModelReady(...) (abort(),0)
#define ScriptTreeBeginLease(...) (abort(),0)
#define ScriptTreeRefresh(...) (abort(),0)
#define ActorNativeStaticInvalidateSource(...) (++invalidate)
#define ActorScriptMethod(...) (abort(),0)
#include "gsc_host/g_cod1_script_model_parts.inc"
static int live(void *p){
    ++changes;
    assert(p==token);
    if(mutate==14 || (mutate==15 && calls))return 0;
    if(mutate==16){
        char why[64]={0};
        mutate=0;
        assert(!G_Cod1CampaignEntityMethod(&car,GSC_ENTITY_METHOD_DETACH_ALL,NULL,0,
               why,sizeof(why),live,token));
        assert(gscVehicleCancelled);
    }
    return GscCampaignProgramCurrent(51);
}
static int apply(unsigned method,const char *path,const char *tag){
    GscStringCastValue args[2]={0};
    args[0].type=args[1].type=1;
    if(path)strcpy(args[0].string,path);
    if(tag)strcpy(args[1].string,tag);
    error[0]=0;
    int ok=G_Cod1CampaignEntityMethod(&car,method,args,tag?2:path?1:0,error,sizeof(error),live,token);
    assert(!gscVehicleBusy&&!gscVehiclePartsEditing&&!cod1EntityLinkBusy);
    return ok;
}
static void reset(void){
    static gclient_t driver;
    prepare();playerCompletion=315;
    g_entities[0].client=&driver;g_entities[0].r.ownerNum=CAR;
    g_entities[CAR].r.ownerNum=0;
    gscVehicles->mode=2;gscVehicles->driver=cod1EntityLinks[0].owner;
    gscVehicles->driverLife=315;gscVehicles->driverBinding=19;
    gscVehicles->record.tags[C1VT14_PLAYER]=2;
    gscVehicles->topology.modelCount=1;
    gscTestId=42;gscVehicleCancelled=calls=registrations=changes=invalidate=mutate=0;
    memset(gscVehicleParts,0,sizeof(gscVehicleParts));memset(names,0,sizeof(names));
    memcpy(prior,cod1EntityLinks,sizeof(prior));
    check();
}
int main(void){
    const unsigned add=GSC_ENTITY_METHOD_ATTACH,remove=GSC_ENTITY_METHOD_DETACH,clear=GSC_ENTITY_METHOD_DETACH_ALL;
    const char *tag="tag_body";
    _set_error_mode(_OUT_TO_STDERR);
    _set_abort_behavior(0,_WRITE_ABORT_MSG|_CALL_REPORTFAULT);
    reset();
    assert(apply(add,"xmodel/front","TaG_BoDy")&&calls==1&&invalidate==1&&changes>=4);check();
    assert(apply(add,"xmodel/rear",tag)&&gscVehicleParts->count==2);check();
    assert(choose(41));gscVehicles->treeCursor=serverCursor=101;
    assert(apply(add,"xmodel/cracked",tag)&&gscVehicleParts->count==3);check();
    assert(apply(remove,"XMODEL/FRONT",tag)&&gscVehicleParts->count==2);check();
    assert(!strcmp(gscVehicleParts->part[0].path,"xmodel/rear"));
    assert(!strcmp(gscVehicleParts->part[1].path,"xmodel/cracked"));
    assert(!apply(remove,"xmodel/absent",tag)&&calls==4&&registrations==3);
    assert(!apply(add,"XMODEL/REAR",tag)&&calls==5&&gscVehicleParts->count==1);
    assert(strstr(error,"already attached")&&gscVehicles->treeCursor==101);check();
    assert(apply(clear,NULL,NULL)&&!gscVehicleParts->count&&calls==6&&registrations==3);check();
    assert(!memcmp(prior,cod1EntityLinks,sizeof(prior)));
    assert(apply(clear,NULL,NULL)&&calls==7);
    for(int i=0;i<7;i++){char path[32];sprintf(path,"xmodel/part%d",i);assert(apply(add,path,tag));}
    assert(!apply(add,"xmodel/overflow",tag)&&registrations==10&&calls==14);
    for(int i=1;i<=13;i++){
        reset();assert(apply(add,"xmodel/first",tag));mutate=i;
        assert(!apply(add,"xmodel/next",tag));
        assert(calls==(i<8?1:2)&&gscVehicleParts->count==1);
        assert(gscVehicles->broken==(i>=9&&i!=10));
        assert(!memcmp(prior,cod1EntityLinks,sizeof(prior)));
    }
    for(int i=1;i<=8;i++){
        reset();memcpy(tags,cod1LinkTags,sizeof(tags));bad=i;
        assert(!apply(add,"xmodel/front",tag)&&calls==1);
        assert(!memcmp(prior,cod1EntityLinks,sizeof(prior))&&!memcmp(tags,cod1LinkTags,sizeof(tags)));
    }
    reset();mutate=14;
    assert(!apply(add,"xmodel/front",tag)&&changes==1&&!calls&&!registrations);
    assert(!gscVehicles->broken&&!gscVehicleParts->count);
    reset();mutate=15;
    assert(!apply(add,"xmodel/front",tag)&&calls==1&&gscVehicles->broken);
    assert(!apply(add,"xmodel/rear",tag)&&calls==1);
    reset();mutate=16;
    assert(!apply(add,"xmodel/front",tag)&&!calls&&!registrations);
    assert(!gscVehicles->broken&&!gscVehicleParts->count);
    reset();gscVehicles->treePending=1;assert(!apply(add,"xmodel/front",tag)&&!calls);
    reset();entered=0;assert(!apply(add,"xmodel/front",tag)&&!calls);
    reset();gscTestStopRequested=1;assert(!apply(add,"xmodel/front",tag)&&!calls);
    puts("PASS physical vehicle edits, linked player, passengers, registration and stale receipts");
    return 0;
}
"""


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--asan", action="store_true")
    args = parser.parse_args()
    flags = ["/Od", "/Zi", "/fsanitize=address"] if args.asan else ["/O2"]
    with tempfile.TemporaryDirectory() as work:
        path = Path(work)
        (path/"gate.c").write_text(source(), encoding="utf-8")
        subprocess.run(["cl", "/nologo", "/W3", "/MT", "/std:c11", "/fp:precise", *flags,
                        "/D_CRT_SECURE_NO_WARNINGS", "/DGAMEDLL", "/DCOD1_GSC_TEST_WIP=1",
                        "/DCOD1_GSC_R216_GAMEPLAY_WIP=1", "/I", GAME, "/I", GAME/"cod1_gsc",
                        "/I", ROOT/"src/game", "/I", ROOT/"src/game/cod1_gsc",
                        "gate.c", "/link", "/incremental:no", "/stack:8388608"], cwd=path, check=True)
        subprocess.run([path/"gate.exe"], cwd=path, check=True)


if __name__ == "__main__":
    main()
