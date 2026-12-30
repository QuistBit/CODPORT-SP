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
        read("vehicle_parts"),TEST.replace("@SETMODEL@",
            cut((GAME/"gsc_host/g_cod1_entity_host.c").read_text(encoding="utf-8"),
                "static int EntitySetModel(", "const GscEntityAccessHost *G_Cod1EntityAccessHost("))))


DEFS = r"""
#include <limits.h>
#include "gsc_native_imports.h"
static struct {C1V14Definition definitions[32];unsigned count;} gscVehicleBank;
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
    if(mutate==21)*stable="xmodel/wrong";
    return index;
}
int trap_Cod1DObjScriptModel(const cod1ScriptModelRequest_t *q,cod1ScriptModelResult_t *out){
    const cod1VehicleRefresh_t *edit=(const cod1VehicleRefresh_t *)q;
    const cod1VehicleComposition_t *v=&edit->previous;
    cod1VehicleRefreshResult_t *receipt=(cod1VehicleRefreshResult_t *)out;
    cod1VehicleCompositionResult_t *complete=&receipt->composition;
    unsigned n=v->models.parts.count;
    int shift=!strcmp(edit->replacementIndex?edit->replacement:q->path,"xmodel/shifted");
    assert(q->version==COD1_VEHICLE_REFRESH_API&&q->bytes==sizeof(*edit)&&v->resultBytes==sizeof(*receipt));
    assert(edit->requiredRoles==((15u<<C1VT14_WHEEL)|1u));
    if(edit->replacementIndex){
        assert(!strcmp(names[edit->replacementIndex],edit->replacement));
        assert(!memcmp(gscVehicleParts,&v->models.parts,sizeof(*gscVehicleParts)));
    }
    assert(q->gameTime==750&&q->key.slot==CAR&&q->key.generation==1&&q->key.lease==37&&q->key.epoch==51);
    assert(q->topology==gscVehicles->topology.topologySerial&&q->expected==serverRevision);
    assert(q->modelIndex==gscVehicles->modelIndex&&!strcmp(q->path,gscVehicles->model)&&n<8);
    for(unsigned i=0;i<n;++i){
        const cod1ScriptPart_t *p=v->models.parts.part+i;
        assert(!strcmp(names[p->index],p->path)&&!strcmp(p->tag,"tag_body"));
    }
    ++calls;
    if(mutate==8)return COD1_DOBJ_STALE;
    out->version=q->version;out->bytes=sizeof(*receipt);out->frame=9;
    if(serverSpace.definition)++serverRevision;
    out->revision=serverRevision;out->topology=q->topology+1;
    complete->summary.version=COD1_DOBJ_VERSION;
    complete->summary.bytes=sizeof(complete->summary);
    complete->summary.topologySerial=out->topology;
    receipt->primaryBones=23-shift;
    complete->summary.modelCount=1+n;complete->summary.boneCount=receipt->primaryBones+n;
    complete->summary.firstModelBounds.maxs[2]=shift?17:0;
    memset(receipt->tags,-1,sizeof(receipt->tags));
    receipt->tags[C1VT14_PLAYER]=2-shift;
    for(int i=0;i<4;i++)receipt->tags[C1VT14_WHEEL+i]=7+i-shift;
    if(n)receipt->tags[C1VT14_FLASH]=receipt->primaryBones;
    if(mutate==17)receipt->primaryBones=0;
    if(mutate==18)receipt->tags[C1VT14_WHEEL]=-1;
    if(mutate==19)receipt->tags[C1VT14_PLAYER]=4;
    if(mutate==23)receipt->tags[C1VT14_WHEEL]++;
    if(mutate==24)receipt->tags[C1VT14_PLAYER]=-1;
    if(mutate==9)++complete->summary.topologySerial;
    if(mutate==10)++gscVehicles->serial;
    if(mutate==11)++complete->summary.firstModelBounds.maxs[2];
    if(mutate==12)++gscVehicles->treeCursor;
    if(mutate==13)++out->revision;
    return COD1_DOBJ_OK;
}
static int GscVehicleSeatProof(const GscVehicleRow *,uint64_t *,uint64_t *);
static int links;
void trap_LinkEntity(gentity_t *e){
    assert(e==g_entities+CAR&&e->s.modelindex==gscVehicles->modelIndex);
    assert(!strcmp(e->model,gscVehicles->model));
    assert(!memcmp(e->r.maxs,gscVehicles->hull.maxs,sizeof(e->r.maxs)));
    assert(GscVehicleSeatProof(gscVehicles,NULL,NULL));
    ++links;
    if(mutate!=20)++e->r.linkcount;
    if(mutate==22)++gscVehicles->serial;
}
"""
TEST=r"""
#define ScriptModelThreadCurrent(...) (abort(),0)
#define ScriptTreeOwnerCurrent(...) (abort(),0)
#define ScriptModelThreadKind(...) (abort(),0)
#define G_Cod1PlacedModelThreadCurrent(...) (abort(),0)
#define G_Cod1ScriptTreeSelectAcquire(...) (abort(),0)
#define SCRIPT_TREE_PLACED 4
#define ScriptSetModelReady(...) (abort(),0)
#define ScriptTreeBeginLease(...) (abort(),0)
#define ScriptTreeRefresh(...) (abort(),0)
#define ActorNativeStaticInvalidateSource(...) (++invalidate)
#define ActorScriptMethod(...) (abort(),0)
#define EntityValidate(user,ref) G_Cod1EntitySameAllocation(ref)
#define G_Cod1TurretFactorySetModel(...) (-1)
#define ScriptTreeSetModel(...) (abort(),0)
#define EntityDiagnosticsEnabled() 0
#define G_Printf(...) abort()
@SETMODEL@
static int replace(const char *path){
    error[0]=0;
    int ok=EntitySetModel(NULL,&car,path,error,sizeof(error));
    assert(!gscVehicleBusy&&!gscVehiclePartsEditing&&!cod1EntityLinkBusy);
    return ok;
}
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
    prepare();playerCompletion=315;gscTestStopRequested=0;
    g_entities[0].client=&driver;g_entities[0].r.ownerNum=CAR;
    g_entities[CAR].r.ownerNum=0;
    gscVehicles->mode=2;gscVehicles->driver=cod1EntityLinks[0].owner;
    gscVehicles->driverLife=315;gscVehicles->driverBinding=19;
    gscVehicleBank.count=1;gscVehicleBank.definitions[0].type=0;
    memset(gscVehicles->record.tags,-1,sizeof(gscVehicles->record.tags));
    gscVehicles->record.tags[C1VT14_PLAYER]=2;
    for(int i=0;i<4;i++)gscVehicles->record.tags[C1VT14_WHEEL+i]=7+i;
    links=0;gscVehicles->primaryBones=23;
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
    reset();
    assert(apply(add,"xmodel/first",tag)&&gscVehicles->record.tags[C1VT14_FLASH]==23);
    assert(apply(clear,NULL,NULL)&&gscVehicles->record.tags[C1VT14_FLASH]==-1&&!links);
    assert(apply(add,"xmodel/first",tag)&&apply(add,"xmodel/second",tag));
    assert(choose(41));gscVehicles->treeCursor=serverCursor=101;
    cod1ScriptParts_t before=*gscVehicleParts;
    assert(replace("xmodel/shifted")&&links==1&&calls==5);
    assert(!memcmp(&before,gscVehicleParts,sizeof(before))&&gscVehicles->treeCursor==101);
    assert(gscVehicles->topology.firstModelBounds.maxs[2]==17&&gscVehicles->hull.maxs[2]==0);
    assert(gscVehicles->record.tags[C1VT14_PLAYER]==1&&gscVehicles->record.tags[C1VT14_WHEEL]==6);
    assert(gscVehicles->record.tags[C1VT14_FLASH]==22&&gscVehicles->primaryBones==22);
    assert(cod1LinkTags[0].index==1&&cod1LinkTags[SLOT_LEFT].index==2&&cod1LinkTags[SLOT_RIGHT].index==3);
    assert(GscVehicleSeatProof(gscVehicles,NULL,NULL)&&EntityLinkScripted(actors)&&EntityLinkScripted(actors+1));
    assert(!memcmp(prior,cod1EntityLinks,sizeof(prior))&&g_entities[CAR].r.linkcount==1);
    assert(replace("xmodel/shifted")&&links==2&&calls==6);
    assert(apply(remove,"xmodel/first",tag)&&gscVehicleParts->count==1&&links==2);
    assert(replace("xmodel/range")&&links==3&&gscVehicles->treeCursor==101);check();
    reset();assert(replace("xmodel/shifted")&&links==1&&!serverRevision&&!gscVehicleParts->count);
    reset();assert(!replace("")&&!replace(NULL)&&!calls&&!links&&!registrations);
    for(int i=3;i<=8;i++){
        reset();mutate=i;assert(!replace("xmodel/shifted")&&!links&&calls==(i==8));
        assert(!gscVehicles->broken&&g_entities[CAR].s.modelindex==5);
    }
    for(int i=1;i<=8;i++){
        reset();bad=i;assert(!replace("xmodel/shifted")&&!calls&&!links&&!gscVehicles->broken);
    }
    reset();bad=9;memcpy(tags,cod1LinkTags,sizeof(tags));
    assert(!replace("xmodel/shifted")&&calls==1&&!links&&gscVehicles->broken);
    assert(!memcmp(tags,cod1LinkTags,sizeof(tags))&&!memcmp(prior,cod1EntityLinks,sizeof(prior)));
    for(int i=17;i<=24;i++){
        reset();mutate=i;
        if(i==23)assert(!apply(add,"xmodel/part",tag));
        else assert(!replace("xmodel/shifted"));
        assert(links==(i==20||i==22)&&calls==(i!=21));
        assert(gscVehicles->broken==(i!=21&&i!=22));
    }
    reset();g_entities[CAR].r.linkcount=INT_MAX;
    assert(!replace("xmodel/shifted")&&!calls&&!registrations);
    reset();gscVehicles->treePending=1;assert(!replace("xmodel/shifted")&&!registrations);
    reset();gscVehicles->driverBinding++;assert(!replace("xmodel/shifted")&&!registrations);
    reset();gscVehicles->hull.mins[2]=-1;assert(!replace("xmodel/shifted")&&!registrations);
    puts("PASS physical model and parts refresh, hull, roles, occupied seat and passenger index changes");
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
