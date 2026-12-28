"""Exercise the range's private GSC program, native vehicle, script driver and tag edge.

Supply the game's main folder or a manifest. Local assets are read into memory
and never written into this source tree. No map, rendering or external services.
"""
import argparse
from contextlib import ExitStack
from pathlib import Path
import struct
import subprocess
import tempfile
import zipfile

import run_render_actor_link_test as link
from run_render_actor_link_test import ROOT, PROFILE, read, span
from run_render_material_common import archive_paths
from run_campaign_vehicle_event_test import stage


def inputs(args):
    with ExitStack() as stack:
        index = {}
        for path in archive_paths(args):
            archive = stack.enter_context(zipfile.ZipFile(path))
            for key in archive.namelist():
                index[key.lower().replace("\\", "/")] = (archive, key)
        assets = {}

        def add(key):
            archive, name = index[key.lower()]
            assets[key] = archive.read(name)
            return assets[key]

        for name in ("vehicle_german_truck", "character_german_wehrmacta", "basehead2_01"):
            model = add("xmodel/" + name)
            assert struct.unpack_from("<H", model)[0] == 14
            lod = model[30:model.index(0, 30)].decode("ascii")
            add("xmodelparts/" + lod)
            add("xmodelsurfs/" + lod)
        clip = add("xanim/germantruck_driver_drive_loop")
        # Independent check for this constant delta. The public test contains
        # neither the clip nor a fixed correction for a particular model.
        assert struct.unpack_from("<HH", clip, 9) == (0, 1)
        offset = struct.unpack_from("<3f", clip, 13)
        assert any(abs(v) > 1 for v in offset)
        for key in sorted(index):
            if key.startswith("vehicles/") and key.count("/") == 1 and not key.endswith("/"):
                add(key)
        packed = bytearray(struct.pack("<I", len(assets)))
        for key, blob in assets.items():
            name = key.encode("ascii")
            packed += struct.pack("<I", len(name)) + name + struct.pack("<I", len(blob)) + blob
        return packed, offset


def checked(s, a, b):
    if s.count(a) != 1:
        raise ValueError(f"source boundary changed: {a[:60]}")
    return s.replace(a,b)


def native():
    vh = read("gsc_host/g_cod1_vehicle_host.inc")
    methods = read("gsc_host/g_cod1_vehicle_methods.inc")
    frame = read("gsc_host/g_cod1_vehicle_frame.inc")
    host = read("gsc_host/g_cod1_render_vehicle_host.inc")
    result = "\n".join((
        span(vh, "typedef struct {\n int present,", "static int GscVehicleNotifyOwner("),
        '#define GscVehicleDeleteStoragePrivate(p,n) 0',
        span(vh, "static int GscVehiclePrivate(", "/* GAME 3EEB0."),
        span(vh, "static int GscVehicleSameRow(", "/* GAME 46090"),
        UNARMED,
        span(vh, "static int GscVehicleDestroy(", "/* GAME 3E940"),
        span(vh, "typedef struct {GscVehicleSpawnRequest request;", "int G_Cod1VehicleStageMap("),
        span(vh, "static const GscVehicleSpawnHost gscVehicleHost=", '#include "g_cod1_vehicle_methods'),
        '#define G_Cod1VehiclePathCurrent(...) (abort(),0)',
        span(methods, "typedef struct {", "/* Native entity fields"),
        span(methods, "int G_Cod1VehicleScriptTree(", "/* 40540/"),
        NODRIVE,
        span(frame, "static int GscVehicleTouches(", '#include "../../qcommon'),
        span(frame, "static int GscVehicleTagPoint(", '#include "g_cod1_vehicle_driver_weapon'),
        span(frame, "static int GscVehicleAimFrame(", "static int GscVehicleFrames("),
        host,
        span(read("g_cod1_render_actor.inc"), "static int GRT_Current(", "static void *GRT_Read(")
            + link.routine(read("g_cod1_render_actor.inc"), "static void *GRT_Read("),
        read("g_cod1_render_rig.inc").split("/* Static attachments")[0],
    ))
    return result.replace('#include "../', '#include "').replace('#include "qcommon/', '#include "')


def source():
    code = link.source()
    code = code[:code.index("static float rawTag[12];")]
    code = checked(code, '#define G_Cod1VehicleBodyPublished(...) 0', '#include "g_cod1_vehicle.h"\n#define G_Cod1VehicleBodyPublished(...) 0')
    code = checked(code, "#define G_Cod1VehicleScriptTree(...) (abort(),0)", "")
    code = checked(code, "#define G_Cod1VehicleScriptTag(...) (abort(),0)", "")
    code = checked(code, "#define EntityLookup NULL", "#define EntityLookup refuseLookup")
    code = checked(code, '"xmodel/crate_misc1"};', '"xmodel/character_german_wehrmacta"};')
    code = checked(code, 'void trap_GetConfigstring(', '#include "bg_cod1_render_rig.h"\n' + BOUNDARY + '\nvoid trap_GetConfigstring(')
    code = checked(code, 'snprintf(b,n,"%s",config[i-CS_MODELS]);',
                   'snprintf(b,n,"%s",C1TAW_ConfigValid(i)?actorConfig[i]:config[i-CS_MODELS]);')
    code = checked(code, 'strcpy(config[i-CS_MODELS],s);',
                   'strcpy(C1TAW_ConfigValid(i)?actorConfig[i]:config[i-CS_MODELS],s);')
    code = checked(code, '    if(!strcmp(key,"rt_link"))', '''    if(!strcmp(key,"rt_vehicle"))snprintf(b,n,"%s",selected);
    if(!strcmp(key,"rt_anim"))snprintf(b,n,"%s",animation);
    if(!strcmp(key,"rt_link"))''')
    code = checked(code, '    if(strstr(log,"stage=link ")){', '''    if(strstr(log,"stage=vehicle_matrix ")){
        const char *names[]={"kind=tag ","kind=local ","kind=world "};
        char *end=strstr(log," matrix=");
        assert(strstr(log,"zone=E phase=ready ")&&strstr(log,names[matrixKind])&&end);
        end+=8;
        for(int i=0;i<12;i++){
            char *before=end;
            float value=strtof(before,&end);
            assert(end>before&&isfinite(value));
            if(matrixKind==1)assert(fabs(value-(i>=9?startOffset[i-9]:(i==0||i==4||i==8)))<.0001);
            if(i<11)assert(*end++==',');
        }
        assert(!strncmp(end," time=",6)&&strstr(end," tick="));
        matrixRows[matrixKind]++;matrixKind=(matrixKind+1)%3;
    }
    if(strstr(log,"stage=vehicle ")){
        if(strstr(log,"phase=spawn "))vehicleStarts++;
        if(strstr(log,"phase=seat "))vehicleSeats++;
        if(strstr(log,"phase=ready "))vehicleReady++;
        if(strstr(log,"phase=retire "))vehicleRetired++;
        if(strstr(log,"phase=failed "))vehicleFails++;
        if(strstr(log,"reason=unsupported "))unknowns++;
        if(strstr(log,"reason=conflict "))conflicts++;
    }
    if(strstr(log,"stage=link ")){''')
    code = checked(code, '    int i=MAX_CLIENTS+(reverse?1-made%2:made%2);',
                   '''    int i=MAX_CLIENTS+(reverse?8:0);
    while(i>=MAX_CLIENTS&&i<MAX_CLIENTS+9&&g_entities[i].inuse)i+=reverse?-1:1;
    assert(i>=MAX_CLIENTS&&i<MAX_CLIENTS+9);''')
    code = checked(code, 'e->s.number=i;e->inuse=qtrue;', 'e->s.number=i;e->inuse=qtrue;e->r.ownerNum=ENTITYNUM_NONE;')
    code = checked(code, span(code, 'int trap_Cod1DObjScriptTag(const cod1ScriptTagRequest_t*q,cod1ScriptTagResult_t*out){\n    assert(!strcmp(q->name',
                               "static int EntitySetOrigin("), "")
    code = checked(code, span(code,"/* No vehicle command in these LinkTo-only controls. */","static void RT_Define("), native())
    code = checked(code, "static void G_RenderTestFrame(void) {",
                   read("g_cod1_render_vehicle.inc") + "\nstatic void G_RenderTestFrame(void) {")
    return code + span(link.TEST,"static void tick(int ms)", "static void check(int expected)") + SCENARIOS


UNARMED = r"""
/* No player seat, gun, player inventory or damage calls in this range. */
static int entityPass(void){return g_frameSliceStage==G_FRAME_ENTITIES;}
static void GscVehicleForgetDriver(GscVehicleRow *r,const GscEntityRef *q){assert(!r->driver.epoch);}
static int GscVehicleWeaponReady(const GscVehicleRow *r){
    return !r->weaponItem&&!r->weaponRevision&&!r->weaponEpoch&&!r->weaponIncarnation&&!r->weaponHash;
}
static int GscVehicleRegisterWeapon(GscVehicleRow*r,const GscVehicleSpawnRequest*q,char*err,size_t cap){
    const C1V14Definition *d=gscVehicleBank.definitions+r->record.definition;
    assert(gscVehicleBusy&&!gscVehicleCancelled&&GscVehiclePrepared(r));
    assert(!q->precache_operation&&(!*d->turretWeapon||!Q_stricmp(d->turretWeapon,"none")));
    return 1;
}
"""
NODRIVE = r"""
typedef struct {GscVehicleMethodLease *frame;struct {float angles[3];} sample;} GscVehicleDriveLease;
#define GscVehicleEject(...) (abort(),0)
#define GscVehicleDriveFrame(...) (abort(),0)
#define GscVehicleDriverWeapon(...) (abort(),0)
#define GscVehicleDriveCurrent(...) (abort(),0)
#define GscVehicleAimCurrent(...) (abort(),0)
#define GscVehicleBrushRole(...) (abort(),0)
#define GscVehicleBrushCurrent(...) (abort(),0)
#define GscVehicleTouchBrush(...) (abort(),0)
#define trap_EntityContact(...) (abort(),0)
#define trap_Cod1SpatialPointSight(...) (abort(),0)
"""

BOUNDARY=r"""
/* Test-only OS, filesystem, spatial and engine DObj interfaces. */
#include "g_cod1_render_vehicle.h"
#include "gsc_session.h"
#include "bg_cod1_vehicle14.h"
#include "bg_cod1_vehicle_resources14.h"
#include "g_cod1_vehicle_nodes.h"
#include "bg_cod1_vehicle_methods14.h"
#include "bg_cod1_vehicle_frame14.h"
#include "bg_cod1_vehicle_ground14.h"
#include "bg_cod1_vehicle_aim14.h"
#include "cod1_native_start_origin.h"

static int entityPass(void);
static int matrixRows[3], matrixKind, vehicleStarts, vehicleSeats, vehicleReady, vehicleRetired;
static int vehicleFails, unknowns, conflicts, traces, factoryCalls;
static char selected[128], animation[128];
static char actorConfig[MAX_CONFIGSTRINGS][1024];

static uint64_t gscSoundEpoch,gscTestId;
static char gscSoundIndices[256][128];
static GscSession *gscTestSession;
static int gscVehicleFramesSelected,gscOrdinaryBspSelected;
static void GscSoundRelease(void *u,char *p){free(p);}
static void GscTestError(char *s,size_t n,const char *why){if(n)snprintf(s,n,"%s",why);}
static int refuseLookup(void *u,const char *a,const char *b,GscEntityRef *out,int *found,char *e,size_t n){abort();}
static const GscEntityControlHost nullControls={0};
const GscEntityControlHost *G_Cod1EntityControlHost(void){return &nullControls;}
qboolean G_Cod1MapEntities(void){return qtrue;}

static struct {char path[160];unsigned size;void *p;} files[80];
static unsigned countFiles;
static int opened;
static void uploaded(void){
    _setmode(_fileno(stdin),_O_BINARY);
    assert(fread(&countFiles,4,1,stdin)==1&&countFiles>10&&countFiles<80);
    for(unsigned i=1;i<=countFiles;i++){
        unsigned n;
        assert(fread(&n,4,1,stdin)==1&&n&&n<sizeof(files[i].path));
        assert(fread(files[i].path,n,1,stdin)==1);
        assert(fread(&n,4,1,stdin)==1&&n&&n<16777216);
        files[i].size=n;
        files[i].p=malloc(n);
        assert(files[i].p&&fread(files[i].p,n,1,stdin)==1);
    }
}
int trap_FS_FOpenFile(const char *path,fileHandle_t *file,fsMode_t mode){
    assert(!opened&&mode==FS_READ);*file=0;
    for(unsigned i=1;i<=countFiles;i++)if(!Q_stricmp(path,files[i].path)){
        if(scenario==12&&!strncmp(path,"xanim/",6))return -1;
        *file=opened=i;return files[i].size;
    }
    return -1;
}
int trap_FS_ReadCount(void *p,int n,fileHandle_t file){
    assert(opened&&file==opened&&files[file].size==n);
    memcpy(p,files[file].p,n);return n;
}
void trap_FS_FCloseFile(fileHandle_t f){assert(opened&&f==opened);opened=0;}
int trap_FS_GetFileList(const char *p,const char *extension,char *dst,int cap){
    int n=0;
    assert(!strcmp(p,"vehicles") && !*extension);
    for(unsigned i=1;i<=countFiles;i++){
        const char *path=files[i].path;
        if(!strncmp(path,"vehicles/",9)){
            int bytes=(int)strlen(path+9)+1;
            if(scenario==10&&!Q_stricmp(path+9,"germanfordtruck"))continue;
            assert(bytes<=cap);memcpy(dst,path+9,bytes);dst+=bytes;cap-=bytes;++n;
        }
    }
    return n;
}
int trap_EntitiesInBox(const vec3_t mins,const vec3_t maxs,int *out,int cap){return 0;}
int trap_Cod1SpatialPointTrace(const cod1SpatialTraceQuery_t *q,trace_t *t){
    float z=q->start[2];
    assert(q->version==COD1_SPATIAL_VERSION && q->bytes==sizeof(*q));
    assert(q->contentsMask==0x211&&z>0&&q->end[2]<0&&q->passEntity[1]==ENTITYNUM_NONE);
    ++traces;
    if(scenario==11)return -1;
    t->fraction=z/(z-q->end[2]);VectorSet(t->endpos,q->start[0],q->start[1],0);
    t->surfaceFlags=0;return COD1_SPATIAL_OK;
}

static c1dtTopology_t vehicleTop;
static c1DObjBones_t vehicleBones;
static c1ab14Accumulator_t bindAccumulator[128];
static c1aw14Skeleton_t *skeleton;
static c1mrResource_t model;
static float driver[12];

static void *resource(const char *folder,const char *name,unsigned *out){
    char path[160];
    assert(snprintf(path,sizeof(path),"%s/%s",folder,name)>0);
    for(unsigned i=1;i<=countFiles;i++)if(!Q_stricmp(path,files[i].path)){
        *out=files[i].size;return files[i].p;
    }
    abort();
}
static void topology(void){
    size_t collision;
    unsigned nm,np;
    void *m=resource("xmodel","vehicle_german_truck",&nm),*p;
    static c1dtModelInput_t input={&model,""};
    static c1DObjSingle_t view;
    assert(C1MR_ReadModel(m,nm,&model.model,&collision));
    p=resource("xmodelparts",model.model.lodName[0],&np);
    assert(C1MR_CompleteResource(names[1],model.model.lodName[0],p,np,&model));
    assert(C1AW14_Decode(p,np,&skeleton) && skeleton->source.boneCount==model.skeleton.boneCount);
    assert(C1DT_Build(&input,1,&vehicleTop)==C1DT_OK);
    view.top=&vehicleTop;view.bindQ=skeleton->bindQ;view.count=vehicleTop.boneCount;
    assert(C1DObjBonesResetViews(&vehicleBones,&view,1,901));
}
int trap_Cod1DObjBuild(const cod1DObjBuild_t *q,cod1DObjSummary_t *out){
    assert(q->version==COD1_DOBJ_VERSION&&q->modelCount==1&&!strcmp(q->models[0].model,names[1]));
    assert(q->key.generation==cod1EntityGeneration[q->key.slot]);++factoryCalls;
    out->modelCount=1;out->boneCount=vehicleTop.boneCount;out->topologySerial=901;
    VectorSet(out->firstModelBounds.mins,-105,-43,0);
    VectorSet(out->firstModelBounds.maxs,105,43,108);
    if(scenario==15)return COD1_DOBJ_UNAVAILABLE;
    if(scenario==16)assert(!G_RenderTestVehicleClose());
    return COD1_DOBJ_OK;
}
int trap_Cod1DObjQuery(const cod1DObjQuery_t *q,cod1DObjQueryResult_t *out){
    assert(q->version==COD1_DOBJ_QUERY_VERSION&&q->topologySerial==901);
    out->version=q->version;out->bytes=sizeof(*out);out->topologySerial=901;
    out->modelCount=1;out->boneCount=vehicleTop.boneCount;
    out->boneIndex=C1DT_FindBone(&vehicleTop,q->tag);strcpy(out->model,names[1]);
    return COD1_DOBJ_OK;
}
int trap_Cod1DObjScriptTag(const cod1ScriptTagRequest_t*q,cod1ScriptTagResult_t*out){
    int bone=C1DT_FindBone(&vehicleTop,q->name);
    assert(!strcmp(q->model.path,names[1])&&q->model.gameTime==level.time);
    assert(!q->model.expected && q->model.topology==901);
    assert(G_Cod1ScriptFrameEntered() || entityPass());
    assert(q->model.key.generation==cod1EntityGeneration[q->model.key.slot]);
    memset(out,0,sizeof(*out));
    out->version=COD1_SCRIPT_TAG_API;out->bytes=sizeof(*out);
    out->frame=level.framenum;out->revision=0;out->topology=901;
    tagQueries++;
    if(scenario==2&&!strcmp(q->name,"tag_driver"))bone=-1;
    out->index=bone;
    if(bone<0)return COD1_DOBJ_TAG_ABSENT;
    if(scenario==3)out->revision++;
    if(scenario==6)out->frame=0;
    if(q->expectedIndex>=0){
        c1DObjBonePlan_t plan;
        assert(q->expectedIndex==bone);
        assert(C1DObjPlanBone(&vehicleBones,bone,&plan)&&C1DObjBuildBones(&vehicleBones,&plan,bindAccumulator));
        out->hasMatrix=1;
        for(int i=0;i<4;i++)memcpy(out->matrix[i],vehicleBones.pose.matrix[bone]+4*i,12);
        if(!strcmp(q->name,"tag_driver"))memcpy(driver,out->matrix,sizeof(driver));
    }
    return COD1_DOBJ_OK;
}
"""
SCENARIOS=r"""
static uint64_t previousProgram;
static void checkVehicle(int ms,int settled){
    const gentity_t *p,*e;
    const GscVehicleRow *v;
    int i;
    assert(!rtLink.bad&&rtLink.created && rt.total==2 && !rt.choice.link);
    assert(rtFactory.token && rtFactory.token==gsc_runtime_program_identity(rtFactory.vm));
    assert(!gscTestSession && !gscTestId && !gscVehicleFramesSelected && !gscOrdinaryBspSelected);
    assert(rtFactory.bank && rtFactory.epoch==cod1EntityEpoch && rtFactory.committed);
    assert(rtVehicle.settled==settled&&rtVehicle.reported==settled);
    v=RT_FactoryRow();assert(v && v->program==rtFactory.token && v->serial==rtFactory.ticket.operation);
    assert(!v->driver.epoch&&v->weaponItem==0&&v->mode==0);
    for(i=0;i<2;i++){
        RT_Object *o=rt.objects+i;
        const gentity_t *t=g_entities+o->owner.slot;
        assert(o->active&&!o->reason&&G_Cod1EntitySameAllocation(&o->owner));
        assert(t->s.modelindex==i+1&&t->r.linked&&!t->tagParent&&!t->tagName&&!t->client);
        assert(!(t->s.eFlags&EF_NODRAW)&&!strcmp(t->model,names[i+1]));
        assert(t->s.pos.trType==TR_INTERPOLATE&&t->s.apos.trType==TR_INTERPOLATE);
        assert(atoi(row[i])==t->s.number&&strstr(row[i],i?"xmodel rig":"xmodel vehicle"));
    }
    p=g_entities+rtLink.ref[0].slot;e=g_entities+rtLink.ref[1].slot;
    assert(!strcmp(p->classname,"script_vehicle")&&!strcmp(e->classname,"script_model"));
    assert(p->s.density==COD1_VEHICLE_NET_MARKER && p->r.ownerNum==ENTITYNUM_NONE);
    assert(C1RIG14_Valid(&e->s,level.time)&&e->s.time==ms&&e->s.time2==level.time);
    assert(ScriptMotionParent(rtLink.ref+1)&&cod1EntityLinks[rtLink.ref[1].slot].named);
    assert(cod1LinkTags[rtLink.ref[1].slot].vehicle&&rtLink.index==C1DT_FindBone(&vehicleTop,"tag_driver"));
    assert(cod1EntityLinkHeads[rtLink.ref[0].slot]==rtLink.ref[1].slot+1);
    /* Independent projection onto the known level floor and yaw 90. */
    assert(fabs(p->r.currentAngles[0])<.01&&fabs(p->r.currentAngles[2])<.01);
    assert(fabs(p->r.currentAngles[1]-90)<.01);
    assert(fabs(e->r.currentOrigin[0]-p->r.currentOrigin[0]+driver[10]+startOffset[1])<.02);
    assert(fabs(e->r.currentOrigin[1]-p->r.currentOrigin[1]-driver[9]-startOffset[0])<.02);
    assert(fabs(e->r.currentOrigin[2]-p->r.currentOrigin[2]-driver[11]-startOffset[2])<.02);
    assert(fabs(e->r.currentAngles[1]-90)<.01);
    {
        const vec3_t anchor={21,32,8},rot={0,180,0};
        vec3_t pos={33,33,33},angles={17,17,17};
        GscEntityRef stale=rtLink.ref[1];
        c1rig14Resource_t *clip=grtRigClips+C1RIG14_Index(e->s.cod1TurretActorConfig);
        assert(clip->fixedRoot);
        ++stale.generation;
        assert(!GRT_RigStart(&stale,anchor,rot,pos,angles));
        clip->fixedRoot=0;
        assert(!GRT_RigStart(rtLink.ref+1,anchor,rot,pos,angles));
        clip->fixedRoot=1;
        for(int k=0;k<3;k++)assert(pos[k]==33&&angles[k]==17);
        assert(GRT_RigStart(rtLink.ref+1,anchor,rot,pos,angles));
        for(int k=0;k<3;k++)assert(fabs(pos[k]-anchor[k]-(k==2?startOffset[k]:-startOffset[k]))<.001);
        assert(fabs(fabs(angles[1])-180)<.001);
    }
    if(settled)assert(traces>=4 && p->r.currentOrigin[2]<120);
    else assert(p->r.currentOrigin[2]==120);
}
static void emptyVehicle(void){
    assert(!rtFactory.vm&&!rtFactory.program&&!rtFactory.token&&!gscVehicleBankEpoch);
    assert(!rtFactory.bank&&RT_FactoryEmpty()&&!opened&&made==freed);
    assert(!gscVehicleBusy&&!gscSoundEpoch);
    for(int i=0;i<256;i++)assert(!gscSoundIndices[i][0]);
    for(int i=MAX_CLIENTS;i<level.num_entities;i++)assert(!g_entities[i].inuse&&!cod1EntityLinkHeads[i]);
    for(int i=0;i<MAX_COD1_ACTOR_CONFIGS;i++)assert(!grtRigClips[i].skeleton);
}
static void normal(void){
    int before=vehicleFails;
    GscEntityRef old,other;
    fresh();connected=0;strcpy(selected,"germanfordtruck");tick(1300);
    assert(!made&&!rtFactory.selection);
    connected=1;tick(375);checkVehicle(375,0);
    assert(previousProgram!=rtFactory.token);previousProgram=rtFactory.token;old=rtLink.ref[0];
    tick(375);checkVehicle(375,1);
    /* A batch reset with an identical frozen pose is a new allocation and
     * a new script identity. It must emit all three evidence phases. */
    for(int i=0;i<2;i++){
        int spawn=vehicleStarts,seat=vehicleSeats,ready=vehicleReady,retire=vehicleRetired;
        reset++;tick(375);checkVehicle(375,0);
        assert(vehicleStarts==spawn+1&&vehicleSeats==seat+1&&vehicleRetired==retire+1);
        assert(previousProgram!=rtFactory.token&&!G_Cod1EntitySameAllocation(&old));
        previousProgram=rtFactory.token;old=rtLink.ref[0];
        tick(375);checkVehicle(375,1);
        assert(vehicleReady==ready+1&&matrixKind==0&&matrixRows[2]==vehicleReady);
    }
    tick(8000);checkVehicle(8000,1);
    tick(0);checkVehicle(0,1);
    assert(rtFactory.token==previousProgram);
    other=old;other.generation++;
    assert(!G_RenderTestVehicleStep(&other,&before));
    reset++;tick(1800);checkVehicle(1800,0);
    assert(previousProgram!=rtFactory.token&& !G_Cod1EntitySameAllocation(&old));
    previousProgram=rtFactory.token;
    tick(1800);checkVehicle(1800,1);
    slot=0;tick(0);emptyVehicle();assert(!*rt.choice.vehicle);
    slot=-1;tick(1);checkVehicle(1,0);assert(rtFactory.token!=previousProgram);
    previousProgram=rtFactory.token;
    selected[0]=0;tick(1);emptyVehicle();
    assert(vehicleFails==before);
}
static void negatives(void){
    static const int modes[]={1,2,3,6,10,11,12,15,16};
    int before=vehicleFails, prior=factoryCalls, n;
    fresh();selected[0]=0;tick(0);emptyVehicle();
    strcpy(selected,"does_not_exist");tick(0);assert(unknowns==1);emptyVehicle();
    strcpy(selected,"other\"bad");tick(0);assert(unknowns==2);emptyVehicle();
    strcpy(selected,"germanfordtruck");control=1;tick(0);assert(conflicts==1);emptyVehicle();
    control=0;gscTestId=22;tick(0);assert(rtLink.bad&&gscTestId==22);gscTestId=0;emptyVehicle();
    assert(vehicleFails==before+4&&factoryCalls==prior);
    for(int i=0;i<sizeof(modes)/sizeof(modes[0]);i++){
        fresh();n=vehicleFails;
        scenario=modes[i];tick(1);
        if(scenario==11){checkVehicle(1,0);tick(100);}
        assert(vehicleFails==n+1&&rtLink.bad);
        emptyVehicle();
    }
    fresh();tick(375);checkVehicle(375,0);
    n=vehicleFails;
    /* The replacement occupant must not be retired under the lost handle. */
    GscEntityRef previous=rtLink.ref[1];
    gentity_t *e=g_entities+previous.slot;
    G_FreeEntity(e);assert(!e->inuse);
    assert(G_Spawn()==e);e->classname="replacement";
    tick(1);
    assert(rtLink.bad&&vehicleFails==n+1&&e->inuse&&!strcmp(e->classname,"replacement"));
    G_FreeEntity(e);emptyVehicle();
}
int main(void){
    uploaded();topology();
    for(reverse=0;reverse<2;reverse++)normal();
    reverse=0;negatives();fresh();
    assert(vehicleReady>0&&vehicleSeats>0&&vehicleStarts>=vehicleReady/4);
    for(int i=0;i<3;i++)assert(matrixRows[i]==vehicleReady);
    C1AW14_Free(skeleton);
    for(unsigned i=1;i<=countFiles;i++)free(files[i].p);
    printf("PASS render vehicle ticks=%d visits=%d tags=%d ground=%d starts=%d seats=%d ready=%d retire=%d failed=%d releases=%d\n",
           calls,visits,tagQueries,traces,vehicleStarts,vehicleSeats,vehicleReady,vehicleRetired,vehicleFails,releases);
    return 0;
}
"""
BRIDGES=r"""

#include <stdint.h>
#include <stdio.h>
#include <string.h>
#include <stdlib.h>
#include "gsc_fixture.h"
#include "gsc_session.h"
#include "cod1_program_controls.h"
#include "stance-profile.h"
#include "actor-float-profile.h"
/* The range owns a private vehicle program and has no ordinary-map actor
 * session. Fail immediately if the VM requests one of its native readers. */
int G_Cod1NativeActorReader(const GscEntityHost *e,const GscEntityRef *q,const GscReadOnlyContext *s){abort();}
int G_Cod1NativeActorClassifier(const GscEntityFieldHost *f,const GscEntityHost *e,
                               const GscEntityRef *q,const GscReadOnlyContext *s){abort();}
int G_Cod1NativeAnimationFrame(const GscReadOnlyContext *s){abort();}
int G_Cod1NativeAnimationCohort(GscMapExecutionCertificate m){abort();}
int G_Cod1NativeAnimationPair(const GscSession *s,uint64_t id,GscMapExecutionCertificate a,
                              GscMapExecutionCertificate b,GscDeveloperAfterProgram after){abort();}
int G_Cod1NativeProgramReader(int (*current)(void *,uint64_t,uint64_t),void *user){abort();}
int G_Cod1ProgramValuesActive(void){abort();}
int G_Cod1NamespaceProgramValues(const GscSession *s,uint64_t id,GscMapExecutionCertificate a,
                                 GscMapExecutionCertificate b,cod1ProgramValues_t *values){abort();}
int G_Cod1NamespaceDeveloperValues(const GscSession *s,uint64_t id,GscMapExecutionCertificate a,
                                   GscMapExecutionCertificate b,GscDeveloperAfterProgram after,
                                   const cod1ProgramValues_t *values){abort();}
const R243StanceHost *R243GameStanceHost(void){abort();}
const R243ActorFloatHost *R243GameActorFloatHost(void){abort();}
int G_Cod1ComposedOwnerStep(GscSession*s,uint64_t id,uint64_t receipt,const void*grant,
                            const GscSessionActorBootstrapHost*h,uint32_t count,int step,int keep){abort();}
int G_Cod1PostCohortReaders(GscMapExecutionCertificate a,GscMapExecutionCertificate b,
                            int(*p)(void*,uint64_t,uint64_t),int(*q)(void*,uint64_t,uint64_t)){abort();}
int G_Cod1ActorPostCohortNative(GscSession*s,uint64_t id,uint64_t receipt,const void*grant,char*e,size_t cap){abort();}
int G_Cod1ActorPostCohortNativeCheck(GscSession*s,uint64_t id,uint64_t receipt,const void*grant){abort();}
int G_Cod1ActorPostCohortNativeFinish(GscSession*s,uint64_t id,uint64_t receipt,const void*grant,int keep){abort();}
void __cdecl G_Printf(const char*fmt,...){(void)fmt;}
"""


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--asan", action="store_true")
    user = parser.add_mutually_exclusive_group(required=True)
    user.add_argument("--main", type=Path)
    user.add_argument("--manifest", type=Path)
    args = parser.parse_args()
    code = source()
    payload, offset = inputs(args)
    values = ",".join(repr(x) for x in offset)
    code = "static const double startOffset[3]={" + values + "};\n" + code
    with tempfile.TemporaryDirectory(prefix="render_vehicle_") as tmp:
        folder = Path(tmp)
        stage(folder)
        (folder / "test.c").write_text(code, encoding="utf-8")
        (folder / "bridges.c").write_text(BRIDGES, encoding="utf-8")
        (folder / "g_cod1_render_vehicle.h").write_text(read("g_cod1_render_vehicle.h"),encoding="utf-8")
        (folder / "q_math.c").write_text(read("q_math.c"), encoding="utf-8")
        flags = ["/Od", "/Zi", "/fsanitize=address"] if args.asan else ["/O2", "/Ob2"]
        gsc = "src/game/cod1_gsc/"
        subprocess.run(["cl", "/nologo", "/std:c11", "/MT", "/W1", "/Gy", "/fp:precise",
                        "/D_CRT_SECURE_NO_WARNINGS", "/DGAMEDLL", "/DCOD1_GSC_TEST_WIP=1",
                        "/DCOD1_GSC_R216_GAMEPLAY_WIP=1", "/I" + gsc,
                        "/I" + str(PROFILE / "game"), "/I" + str(ROOT / "src/game"),
                        "/I" + str(PROFILE / "qcommon"), "/I" + str(ROOT / "src/qcommon"),
                        *flags, "test.c", "bridges.c", "q_math.c", gsc + "gsc_fixture.c",
                        gsc + "gsc_session.c", gsc + "gsc_native_imports.c",
                        "/link", "/opt:ref", "/incremental:no"], cwd=folder, check=True)
        subprocess.run([folder / "test.exe"], cwd=folder, check=True, input=payload)


if __name__ == "__main__":
    main()
