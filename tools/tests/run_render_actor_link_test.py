"""Run the GAME render range LinkTo episode on isolated allocation and DObj boundaries."""
import argparse
from contextlib import ExitStack
import struct
import zipfile
from run_render_material_common import archive_paths
from pathlib import Path
import subprocess
import tempfile

ROOT = Path(__file__).resolve().parents[2]
PROFILE = ROOT / "tools/source-revisions/campaign/src"


def inputs(args):
    if not args.main and not args.manifest:
        return struct.pack("<I", 0)
    with ExitStack() as stack:
        index = {}
        for path in archive_paths(args):
            archive = stack.enter_context(zipfile.ZipFile(path))
            for name in archive.namelist():
                index[name.lower().replace("\\", "/")] = (archive, name)

        def data(name):
            archive, entry = index[name.lower()]
            return archive.read(entry)

        result = struct.pack("<I", 2)
        for key in ("vehicle_german_truck", "crate_misc1"):
            model = data("xmodel/" + key)
            assert struct.unpack_from("<H", model)[0] == 14
            lod = model[30:model.index(0, 30)].decode("ascii")
            for blob in (model, data("xmodelparts/" + lod)):
                result += struct.pack("<I", len(blob)) + blob
        return result


def read(key):
    k = "game/" + key
    path = PROFILE / k
    return (path if path.exists() else ROOT / "src" / k).read_text(encoding="utf-8")


def span(text, begin, end):
    return text[text.index(begin):text.index(end, text.index(begin))]


def routine(text, begin):
    return span(text, begin, "\n}") + "\n}\n"


def source():
    eh = read("gsc_host/g_cod1_entity_host.c")
    sm = read("gsc_host/g_cod1_script_model_thread.inc")
    el = read("gsc_host/g_cod1_entity_links.inc")
    rt = read("g_cod1_render_test.inc")
    registry = read("g_cod1_path_entity_registry.inc")
    main = read("g_main.c")
    spawn = read("g_cod1_mapspawn.h")
    utils = read("g_utils.c")
    assert "if (done>0 && g_renderTestActive) G_RenderTestLinkScript();" in main
    assert "if (g_renderTestActive) G_RenderTestLinkVisit(slot);" in main
    return "\n".join((
        PRE,
        span(eh, "uint64_t G_Cod1EntityMapEpoch(", '#include "g_cod1_damage_source.inc"'),
        routine(eh, "static int EntityValidate( void *user,"),
        span(main, "enum { G_FRAME_CLOSED", "static int G_ReserveBoundary("),
        span(utils, "void G_SetOrigin(", "qboolean infront("),
        span(spawn, "int G_Cod1ScriptModelResolve(", "static void SP_cod1_script_origin("),
        routine(spawn, "static void SP_cod1_script_model("),
        routine(eh, "static void EntityError("),
        sm[:sm.index("/* A model starts at C4")],
        # Dynamic model receipts do not create BSP model-thread rows.
        "static int g_cod1MapEntities=1;",
        span(registry, "typedef struct {", "static int Cod1PathProjectionActive("),
        routine(registry, "int G_Cod1PlacedModelThreadCurrent("),
        routine(eh, "int G_Cod1ScriptTreeBeforeClear("),
        span(el, "typedef struct {GscEntityRef owner,parent;", "static int EntityLinkPrivate("),
        span(el, "static int EntityLinkSame(", "void G_Cod1EntityLinkBrushBorn("),
        span(el, "static int EntityLinkPlacedModel(", "/* Scripted action state"),
        span(el, "static void EntityLinkPose(", "void G_Cod1EntityLinkPlayerBorn("),
        span(el, "static int EntityLinkContext(", "/* Only a bound immediate item"),
        GAME,
        routine(eh, "static int EntitySetOrigin("),
        span(eh, "static int EntitySpawnWithFlags(", "/* Read-only pose access"),
        span(eh, "static int EntitySetAngles(", 'const GscEntityAccessHost *G_Cod1EntityAccessHost('),
        routine(eh, "const GscEntityAccessHost *G_Cod1EntityAccessHost("),
        span(rt, "#define RT_FOLEY", "/* Deliberately use"),
        routine(rt, "static void RT_FreeObject("),
        DIALOGUE,
        span(rt, "static void RT_Define(", "static int RT_Bind("),
        routine(rt, "static const char *RT_Reason("),
        routine(rt, "static void RT_Publish("),
        read("g_cod1_render_link.inc"),
        routine(rt, "static void G_RenderTestFrame("),
        routine(main, "static int G_RunScriptSlice("),
        routine(main, "static void G_RunFrameOwner("),
        TEST,
    ))


PRE = r"""
#include <assert.h>
#include <math.h>
#include <stdio.h>
#include <stdint.h>
#include <string.h>
#include <float.h>
#include <io.h>
#include <fcntl.h>
#include "cod1_model_resource.h"
#include "cod1_dobj_bone_query.h"
#include "g_local.h"
#include "g_cod1_entity_host.h"
#include "g_cod1_actor_read_phase.h"
#include "bg_cod1_render_range.h"
#include "bg_cod1_script_entity.h"
#include "bg_cod1_entity_link_math.h"
#include "bg_cod1_scripted_link.h"
#include "gsc_host/g_cod1_script_record_edge.h"
#define Q_stricmpn _strnicmp
#include "g_cod1_render_catalog.inc"
#undef assert
#define assert(x) do { if(!(x)){fprintf(stderr,"failed at %d: %s\n",__LINE__,#x);exit(1);} } while(0)

level_locals_t level;
vmCvar_t g_gametype;
gentity_t g_entities[MAX_GENTITIES];
gclient_t g_clients[MAX_CLIENTS];
static int cod1EntityActive=1,cod1EntityReady=1,g_renderTestActive=1;
static uint64_t cod1EntityEpoch=71;
static uint32_t cod1EntityGeneration[MAX_GENTITIES],cod1ScriptReservation[MAX_GENTITIES];
static unsigned char cod1EntityRetired[MAX_GENTITIES];
static int cod1ActorByEntity[MAX_GENTITIES];
static int g_cod1ScriptModelCount,g_cod1ScriptModelUnassigned,g_cod1ScriptModelRejected,g_cod1ScriptScaleRejected;
static unsigned g_cod1ScriptModelCacheEpoch=1;
static qboolean g_cod1ScriptModelCacheRetired;
static char g_cod1ScriptModelPaths[MAX_MODELS][MAX_QPATH],config[MAX_MODELS][MAX_QPATH];
static int calls,visits,tagQueries,releases,publications,failures,attached,detached,held;
static int reverse,scenario;
static unsigned generation;
static const char *names[]={"","xmodel/vehicle_german_truck","xmodel/crate_misc1"};
static struct { int active; } rtBsp;
typedef struct {int record,link;uint64_t revision;} cod1ActorScriptedAux_t;
enum { FRESH_AUX_EMPTY,FRESH_AUX_OWNED,FRESH_LINK_ATTACHED,FRESH_LINK_UNATTACHED };
static int ActorMapUnlinkRecord(const GscEntityLinkRequest*a,const GscEntityLinkRequest*b,int(*c)(void*),void*d){abort();}
static int ActorMapAvailable(void){return cod1EntityActive && level.num_entities>=MAX_CLIENTS;}
#define G_Cod1VehicleBodyPublished(...) 0
#define G_Cod1VehicleBodyTag(...) (abort(),0)
#define G_Cod1MapModelStarting(...) 0
#define trap_Cod1ModelPrecache(...) (abort(),0)
#define ActorOwnerAllowed(q,m) G_Cod1EntitySameAllocation(q)
#define G_Cod1VehicleScriptTree(...) (abort(),0)
#define G_Cod1VehicleScriptTag(...) (abort(),0)
#define EntityLinkPlacedGun(...) (abort(),0)
#define G_Cod1TurretPlacedOwner(q) 0
#define G_Cod1TurretFactoryOwns(...) 0
#define G_Cod1TurretFactoryMovable(...) 0
#define G_Cod1BspHealthStatus(...) (abort(),0)
#define G_Cod1BspHealthPose(...) (abort(),0)
#define G_Cod1TurretFactoryMove(...) (abort(),0)
#define EntityPlayerAngles(...) (abort(),0)
#define EntityBrushOrigin(...) (abort(),0)
#define EntityBrushPose(...) (abort(),0)
int trap_FS_FOpenFile(const char*path,fileHandle_t*file,fsMode_t mode){
 assert(mode==FS_READ&&file&&(!strcmp(path,names[1])||!strcmp(path,names[2])));
 *file=1;return 1;
}
void trap_FS_FCloseFile(fileHandle_t file){assert(file==1);}
#define G_Cod1VehicleSetModel(...) (abort(),0)
#define G_Cod1TurretFactorySetModel(...) (-1)
#define EntityLinkActor(...) 0
#define EntityLinkActorAux(...) NULL
#define ScriptItemBody(...) 0
#define EntityLinkBrushCurrent(...) 0
#define EntityControlInlineModel(...) 0
#define G_Cod1PathTriggerRole(...) 0
#define G_Cod1PathTriggerRelink(...) (abort(),0)
#define EntityLinkEnableTrigger(...) (abort(),0)
#define G_Cod1PlayerLinkScale(...) (abort(),0)
#define G_Cod1PlayerLinkReady(...) 0
#define G_Cod1PlayerSetOrigin(...) (abort(),0)
#define ActorTeleportPublish(q) G_Cod1EntitySameAllocation(q)
#define ActorNativeStaticInvalidateSource(...) ((void)0)
#define EntityDiagnosticsEnabled() 0
#define EntityLookup NULL
#define EntityGetOrigin NULL
#define EntityGetAngles NULL
#define ScriptItemService() 0
/* Script models and vehicles must never route through ET_ITEM health. */
#define G_Cod1ScriptHealthOwner(ref) (abort(),0)
#define G_Cod1ScriptHealthPose(ref,value,angles) (abort(),0)
#define G_Cod1ItemLifecycleOwns(...) 0
#define G_Cod1ItemLifecycleSpawn(...) (abort(),0)
#define G_Cod1ItemLifecycleSetAngles(...) (abort(),0)
#define G_Cod1ItemLifecycleSetOrigin(...) (abort(),0)
#define G_Cod1GscNativeCampaignActive() 0
#define G_Cod1GscTestCarbineSpawnAllowed(...) 0
#define Cod1PathEntityModelBorn(...) ((void)0)
#define G_SpawnString(...) (abort(),0)
#define G_EntitiesFree() 1
#define G_NewString(s) ((char*)(s))
#define Com_sprintf snprintf
#define Q_strncpyz(b,s,n) snprintf(b,n,"%s",s)
#define Q_stricmp _stricmp
static cod1CarbineSpawnCallback_t cod1CarbineSpawn;
static uint64_t cod1CarbineSpawnEpoch;
static int ActorGoalBuffers(const void *p,size_t n,void *out,size_t b,char *err,size_t cap){
    return p && n && !out && !b && err && cap && (uintptr_t)p+n>=(uintptr_t)p;
}
static void __cdecl report(const char *fmt,...);
#define G_Printf report
void trap_GetConfigstring(int i,char*b,int n){snprintf(b,n,"%s",config[i-CS_MODELS]);}
void trap_SetConfigstring(int i,const char*s){strcpy(config[i-CS_MODELS],s);}
void trap_LinkEntity(gentity_t *e){e->r.linked=qtrue;}
"""

GAME = r"""
static int connected=1,control,clockMs,reset,slot=-1;
static int made,freed;
static int modelResource(const char *path,int want,cod1ScriptTagResult_t *out);
char *QDECL va(char *fmt,...){
    static char buffer[128];va_list ap;
    va_start(ap,fmt);vsnprintf(buffer,sizeof(buffer),fmt,ap);va_end(ap);return buffer;
}
void trap_Cvar_VariableStringBuffer(const char *key,char *b,int n){
    *b=0;
    if(!strcmp(key,"rt_zone"))strcpy(b,"E");
    if(!strcmp(key,"rt_solo"))strcpy(b,"1");
    if(!strcmp(key,"rt_link"))snprintf(b,n,"%d",control);
    if(!strcmp(key,"rt_slot"))snprintf(b,n,"%d",slot);
    if(!strcmp(key,"rt_time"))snprintf(b,n,"%d",clockMs);
    if(!strcmp(key,"rt_reset"))snprintf(b,n,"%d",reset);
}
static char row[2][256];
void trap_Cvar_Set(const char*k,const char*v){
    if(!strcmp(k,"rt_serial"))publications++;
    if(!strcmp(k,"rt_row0"))strcpy(row[0],v);
    if(!strcmp(k,"rt_row1"))strcpy(row[1],v);
}
static void __cdecl report(const char*fmt,...){
    va_list ap;char log[1024];
    va_start(ap,fmt);vsnprintf(log,sizeof(log),fmt,ap);va_end(ap);
    if(strstr(log,"stage=link ")){
        if(strstr(log,"ok=0"))failures++;
        if(strstr(log,"phase=attach "))attached++;
        if(strstr(log,"phase=after "))detached++;
        if(strstr(log,"phase=hold "))held++;
    }
    if(getenv("LINK_LOG"))fputs(log,stdout);
}
gentity_t *G_Spawn(void){
    int i=MAX_CLIENTS+(reverse?1-made%2:made%2);
    gentity_t *e=g_entities+i;
    assert(!e->inuse);
    memset(e,0,sizeof(*e));e->s.number=i;e->inuse=qtrue;
    cod1EntityGeneration[i]=++generation;
    if(level.num_entities<=i)level.num_entities=i+1;
    made++;return e;
}
qboolean G_CallSpawn(gentity_t *e){
    assert(!strcmp(e->classname,"script_model"));
    SP_cod1_script_model(e);
    return qtrue;
}
void G_FreeEntity(gentity_t *e){
    GscEntityRef ref;
    assert(G_Cod1EntityCapture(e,&ref));
    if(scenario==5)return;
    assert(G_Cod1EntityLinksBeforeFree(&ref));
    assert(G_Cod1ScriptTreeBeforeClear(&ref));
    e->inuse=qfalse;freed++;
}
int trap_Cod1DObjFree(const cod1DObjFree_t*q){
    assert(q->key.epoch==cod1EntityEpoch);
    assert(q->key.generation==cod1EntityGeneration[q->key.slot]);
    releases++;return COD1_DOBJ_OK;
}
int trap_Cod1DObjScriptModel(const cod1ScriptModelRequest_t*q,cod1ScriptModelResult_t*out){
    assert(G_Cod1ScriptFrameEntered() && q->gameTime==level.time && !q->expected);
    assert(q->modelIndex==1||q->modelIndex==2);
    assert(!strcmp(q->path,names[q->modelIndex]) && !strcmp(q->path,config[q->modelIndex]));
    assert(q->key.generation==cod1EntityGeneration[q->key.slot]);
    if(scenario==1)return COD1_DOBJ_UNAVAILABLE;
    out->version=COD1_TREE_API;out->bytes=sizeof(*out);
    out->topology=900+q->modelIndex;out->revision=17;out->frame=level.framenum;
    return COD1_DOBJ_OK;
}
int trap_Cod1DObjScriptTag(const cod1ScriptTagRequest_t*q,cod1ScriptTagResult_t*out){
    assert(!strcmp(q->name,"tag_driver")&&!strcmp(q->model.path,names[1]));
    assert(q->model.gameTime==level.time && q->model.expected==17 && q->model.topology==901);
    assert(G_Cod1ScriptFrameEntered()||g_frameSliceStage==G_FRAME_ENTITIES);
    assert(q->model.key.generation==cod1EntityGeneration[q->model.key.slot]);
    memset(out,0,sizeof(*out));
    out->version=COD1_SCRIPT_TAG_API;out->bytes=sizeof(*out);
    out->frame=level.framenum;out->revision=17;out->topology=901;
    tagQueries++;
    if(scenario==2)return COD1_DOBJ_TAG_ABSENT;
    if(scenario==3)out->revision++;
    if(scenario==4)cod1EntityGeneration[q->model.key.slot]++;
    if(scenario==6)out->frame=0;
    return modelResource(q->model.path,q->expectedIndex,out);
}
"""

DIALOGUE = r"""
static int skipped;
static int G_ReserveBoundary(void){return 1;}
static int G_Cod1GameScriptSlice(int now,int(*limit)(void),char *error,size_t n){
    assert(G_Cod1ScriptFrameEntered()&&now==level.time);return !skipped;
}
static void G_RunFrameEntity(int slot,gentity_t *e){
    assert(!G_Cod1ScriptFrameEntered() && g_frameSliceEntity==slot);
    assert(G_Cod1EntityLinkRunEntity(e));visits++;
}
#define G_Error(...) abort()
#define RT_ReleaseDrops() ((void)0)
#define RT_Fog() ((void)0)
#define RT_BspFrame(x) abort()
#define RT_Update(o,log) 0
/* No vehicle command in these LinkTo-only controls. */
static void RT_VehiclePlan(int z){abort();}
static int RT_VehicleLive(void){abort();}
static int RT_VehicleRetire(void){abort();}
static void RT_VehicleFail(const char *s){abort();}
static void G_RenderTestVehicleScript(void){abort();}
static void G_RenderTestVehicleVisit(int slot){abort();}
"""

TEST = r"""
static float rawTag[12];
static int tagIndex;
static void *blob(unsigned *n){
    void *p;
    assert(fread(n,4,1,stdin)==1 && *n && *n<16U*1024*1024);
    p=malloc(*n);
    assert(p && fread(p,1,*n,stdin)==*n);
    return p;
}
static void resources(void){
    static c1mrResource_t model;
    static c1dtTopology_t top;
    static c1DObjBones_t bones;
    static c1ab14Accumulator_t compact[128];
    unsigned number;
    _setmode(_fileno(stdin),_O_BINARY);
    assert(fread(&number,4,1,stdin)==1 && (number==0||number==2));
    if(!number){
        float o[3]={25,12,51},a[3]={0,18,0};
        tagIndex=9;
        assert(C1EL_Frame(o,a,rawTag));
        return;
    }
    for(unsigned m=1;m<=number;m++){
        unsigned nm,np;
        void *modelBytes=blob(&nm),*parts=blob(&np);
        size_t collision;
        c1aw14Skeleton_t *skeleton=NULL;
        c1dtModelInput_t input={&model,""};
        c1DObjBonePlan_t plan;
        c1DObjSingle_t view;
        memset(&model,0,sizeof(model));
        assert(C1MR_ReadModel(modelBytes,nm,&model.model,&collision));
        assert(C1MR_CompleteResource(names[m],model.model.lodName[0],parts,np,&model));
        assert(C1AW14_Decode(parts,np,&skeleton) && skeleton->source.boneCount==model.skeleton.boneCount);
        assert(C1DT_Build(&input,1,&top)==C1DT_OK);
        view.top=&top;view.bindQ=skeleton->bindQ;view.count=top.boneCount;
        int target=m==1?C1DT_FindBone(&top,"tag_driver"):0;
        assert(target>=0 && C1DObjBonesResetViews(&bones,&view,1,m));
        assert(C1DObjPlanBone(&bones,target,&plan) && C1DObjBuildBones(&bones,&plan,compact));
        if(m==1){
            tagIndex=target;
            for(int i=0;i<4;i++)memcpy(rawTag+3*i,bones.pose.matrix[target]+4*i,12);
        }
        C1AW14_Free(skeleton);free(parts);free(modelBytes);
    }
    printf("bind driver=%d xyz=%.3f,%.3f,%.3f\n",tagIndex,rawTag[9],rawTag[10],rawTag[11]);
}
static int modelResource(const char *path,int want,cod1ScriptTagResult_t*out){
    assert(want==-1||want==tagIndex);
    out->index=tagIndex;
    if(want>=0){
        memcpy(out->matrix,rawTag,sizeof(rawTag));
        out->hasMatrix=1;
    }
    return COD1_DOBJ_OK;
}
static void oracle(void){
    const gentity_t *e=g_entities+rtLink.ref[1].slot;
    double f=clockMs>=3000?1.:clockMs/3000.,rad=3.141592653589793/180.;
    double turn=48*f,angle=turn*rad,x=0,y=-26,z=94,yaw=35+turn;
    if(control==1){
        double tag=atan2(rawTag[1],rawTag[0]);
        x=rawTag[9]+12*sin(tag);y=rawTag[10]-12*cos(tag);z=rawTag[11]+45;
        angle+=65*rad;yaw=65+turn+tag/rad+12;
    }
    assert(fabs(e->r.currentOrigin[0]-(x*cos(angle)-y*sin(angle)))<.02);
    assert(fabs(e->r.currentOrigin[1]-(x*sin(angle)+y*cos(angle)+(f-1)*150))<.02);
    assert(fabs(e->r.currentOrigin[2]-z)<.02);
    assert(fabs(e->r.currentAngles[1]-yaw)<.01);
}
static void tick(int ms){
    int i;
    clockMs=ms;level.framenum++;level.time+=50;g_frameSliceTime=level.time;
    g_entities->inuse=connected;
    g_clients->pers.connected=connected?CON_CONNECTED:CON_DISCONNECTED;
    g_linkReadPhysical=level.framenum;g_linkSliceRunning=1;
    g_frameSliceStage=G_FRAME_PREPARE;
    G_RenderTestFrame();
    g_frameSliceStage=G_FRAME_SCRIPT;
    skipped=1;
    assert(!G_RunScriptSlice(level.time,NULL)&&!rtLink.pending);
    skipped=0;
    assert(G_RunScriptSlice(level.time,NULL));
    g_frameSliceStage=G_FRAME_ENTITIES;
    for(i=MAX_CLIENTS;i<level.num_entities;i++)if(g_entities[i].inuse)
        assert(G_Cod1EntityFrameSlot(i,G_RunFrameOwner));
    assert(!rtLink.pending);
    g_frameSliceStage=G_FRAME_CLOSED;
    g_linkReadPhysical=0;g_linkSliceRunning=0;calls++;
}
static void fresh(void){
    assert(RT_LinkReset());
    memset(&rt,0,sizeof(rt));memset(g_entities,0,sizeof(g_entities));
    memset(&level,0,sizeof(level));memset(scriptModelThreads,0,sizeof(scriptModelThreads));
    cod1EntityEpoch++;EntityLinksReset();
    level.num_entities=MAX_CLIENTS;level.maxclients=1;level.clients=g_clients;
    g_entities->client=g_clients;g_gametype.integer=GT_SINGLE_PLAYER;
    scenario=0;connected=1;made=freed=0;reset++;slot=-1;
}
static void check(int expected){
    int i;
    assert(!rtLink.bad && rtLink.state==expected && rt.total==2);
    assert(rt.choice.link==control);
    for(i=0;i<2;i++){
        RT_Object *o=rt.objects+i;
        const gentity_t *e=g_entities+o->owner.slot;
        assert(o->active && !o->reason && G_Cod1EntitySameAllocation(&o->owner));
        assert(e->s.modelindex==i+1 && e->r.linked && !e->tagParent && !e->tagName);
        assert(!(e->s.eFlags&EF_NODRAW) && !strcmp(e->model,names[i+1]));
        assert(atoi(row[i])==e->s.number && strstr(row[i],"xmodel script_model"));
    }
    oracle();
    assert(ScriptMotionParent(rtLink.ref+1)==(expected!=RT_LINK_FREE));
    assert(cod1EntityLinks[rtLink.ref[1].slot].named==(expected!=RT_LINK_FREE));
    assert(cod1EntityLinkHeads[rtLink.ref[0].slot]==
           (expected==RT_LINK_FREE?0:rtLink.ref[1].slot+1));
}
static void get(float out[6],int index){
    const gentity_t *e=g_entities+rtLink.ref[index].slot;
    memcpy(out,e->r.currentOrigin,12);memcpy(out+3,e->r.currentAngles,12);
}
static void series(void){
    float start[6],mid[6],before[6],after[6],again[6],truck[6],end[6];
    int initial=failures;
    fresh();connected=0;tick(0);assert(!made && !failures);
    connected=1;tick(0);check(RT_LINK_MOVING);get(start,1);
    if(control==2)assert(fabs(start[1]+176)<.01 && fabs(start[2]-94)<.01 && fabs(start[4]-35)<.01);
    tick(1500);check(RT_LINK_MOVING);get(mid,1);assert(memcmp(start,mid,sizeof(start)));
    tick(3000);check(RT_LINK_BOUNDARY);get(before,1);get(truck,0);
    tick(3000);check(RT_LINK_FREE);get(after,1);assert(!memcmp(before,after,sizeof(after)));
    tick(6000);check(RT_LINK_FREE);get(again,1);get(end,0);
    assert(!memcmp(before,again,sizeof(before)) && memcmp(truck,end,sizeof(end)));
    tick(1500);check(RT_LINK_MOVING);get(again,1);assert(!memcmp(mid,again,sizeof(mid)));
    tick(0);check(RT_LINK_MOVING);get(again,1);assert(!memcmp(start,again,sizeof(start)));
    reset++;tick(6000);check(RT_LINK_BOUNDARY);
    tick(6000);check(RT_LINK_FREE);get(again,1);assert(!memcmp(before,again,sizeof(before)));
    tick(9000);check(RT_LINK_FREE);get(again,1);assert(!memcmp(before,again,sizeof(before)));
    tick(2999);check(RT_LINK_MOVING);
    tick(3020);check(RT_LINK_BOUNDARY);
    tick(0);check(RT_LINK_MOVING);get(again,1);assert(!memcmp(start,again,sizeof(start)));
    int old=control;
    control=0;tick(0);assert(!rt.choice.link && rt.total==8 && made==freed);
    control=old;slot=0;tick(0);assert(!rt.choice.link && rt.total==1);
    slot=-1;tick(0);check(RT_LINK_MOVING);assert(failures==initial);
}
int main(void){
    resources();
    for(control=1;control<=2;control++)for(reverse=0;reverse<2;reverse++)series();
    control=1;
    for(int s=1;s<=6;s++){
        int n=failures;
        fresh();
        if(s==5){
            tick(0);scenario=5;reset++;tick(0);
            assert(rtLink.bad && made==2 && !freed);
            scenario=0;tick(0);check(RT_LINK_MOVING);assert(made==4 && freed==2);
        }else{
            scenario=s;tick(0);
            assert(rtLink.bad && !rtLink.pending && (rtLink.created==0)==(s==1));
        }
        assert(failures==n+1);
    }
    for(int s=2;s<=4;s++){
        int n=failures;
        fresh();tick(100);check(RT_LINK_MOVING);
        int parent=rtLink.ref[0].slot,child=rtLink.ref[1].slot;
        scenario=s;tick(200);
        assert(rtLink.bad && failures==n+1 && !g_entities[child].inuse);
        assert(!cod1EntityLinkHeads[parent] && !cod1EntityLinks[child].parent.epoch);
        assert(!!g_entities[parent].inuse==(s==4));
    }
    fresh();
    printf("PASS render link ticks=%d visits=%d tags=%d releases=%d attaches=%d unlinks=%d holds=%d failures=%d\n",
           calls,visits,tagQueries,releases,attached,detached,held,failures);
    return 0;
}
"""


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--asan", action="store_true")
    user = parser.add_mutually_exclusive_group()
    user.add_argument("--main", type=Path)
    user.add_argument("--manifest", type=Path)
    args = parser.parse_args()
    flags = ["/Od", "/Zi", "/fsanitize=address"] if args.asan else ["/O2", "/Ob2"]
    with tempfile.TemporaryDirectory() as tmp:
        folder = Path(tmp)
        (folder / "test.c").write_text(source(), encoding="utf-8")
        subprocess.run(["cl", "/nologo", "/std:c11", "/MT", "/W2", "/fp:precise",
                        "/DGAMEDLL", "/DCOD1_GSC_TEST_WIP=1", "/DCOD1_GSC_R216_GAMEPLAY_WIP=1",
                        "/I" + str(PROFILE / "game"), "/I" + str(ROOT / "src/game"),
                        "/I" + str(PROFILE / "game/cod1_gsc"), "/I" + str(ROOT / "src/game/cod1_gsc"),
                        "/I" + str(PROFILE / "qcommon"), "/I" + str(ROOT / "src/qcommon"),
                        *flags, "test.c", "/link", "/incremental:no"], cwd=folder, check=True)
        subprocess.run([folder / "test.exe"], cwd=folder, check=True, input=inputs(args))


if __name__ == "__main__":
    main()
