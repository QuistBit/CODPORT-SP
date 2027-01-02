"""Actor tag FX through the actual GAME query, world pose, c1t and CGAME dispatch.

The fixture supplies an owner and engine resource readers. The optional local
test decodes an installed XModel, its LOD0 skeleton and one real XAnim, then
compares GAME's tag result with the independently placed complete hierarchy.
"""
import argparse
from pathlib import Path
import struct
import subprocess
import tempfile
import zipfile

import run_campaign_tag_pose_test as vehicle
from run_render_material_common import archive_paths
from run_render_material_efx_sampling import ROOT, stage

G = 'game/gsc_host/g_cod1_'
HOST = G + 'tag_fx_host.inc'
FACE = G + 'actor_face_tags.inc'
SIGHT = G + 'actor_map_sight_pose.inc'
PIN = G + 'actor_tag_fx.h'
POSE = G + 'actor_tag_fx.inc'


def payload(paths):
    if not paths:
        return struct.pack("<I", 0)

    def read(key):
        for path in reversed(paths):
            with zipfile.ZipFile(path) as archive:
                for entry in reversed(archive.infolist()):
                    if entry.filename.lower().replace("\\", "/") == key.lower():
                        return archive.read(entry)
        raise KeyError(key)

    body = read("xmodel/character_foley")
    lod = body[30:body.index(0, 30)]
    rows = (body, lod + b"\0", read("xmodelparts/" + lod.decode("ascii")), read("xanim/airborne_jumpa"))
    return b"".join(struct.pack("<I", len(s)) + s for s in rows)


ACTOR = r"""
#include <fcntl.h>
#include <io.h>
#include <limits.h>
#include "src/game/cod1_dobj.h"
#include "src/qcommon/cod1_actor_source_channels14.h"
#include "src/game/gsc_host/g_cod1_actor_tag_matrix584.h"
#include "src/game/gsc_host/g_cod1_actor_tag_fx.h"
#include "src/game/cod1_gsc/gsc_tag_fx_payload.inc"
typedef struct {GscEntityRef entity;uint64_t serial;unsigned actorIndex;} cod1ActorLease_t;
typedef struct {cod1ActorLease_t lease;uint64_t topologySerial;} cod1ActorDObjLease_t;
typedef struct {uint64_t ownerIdentity;} Notify;
typedef struct {
    int used,nodes,names,tick;
    uint64_t runtime,catalog,revision;
    cod1ActorLease_t lease;
    Notify *notify;
} C1GARecord;
typedef struct {
    int selected,open,poisoned,count,tick,gameFrame,scripted,nextNote,done,suppressed;
    uint64_t runtime,catalog,identity,frame;
    cod1ActorLease_t lease;
} C1FaceFrame;
typedef struct {
    int initialized,entered,invalid,currentSource,entered_ms,timer28,resumed4,force250;
    uint64_t actorSerial,initTask,revision,selectionSerial,runtime,catalog,lastSelectionFrame;
} cod1ActorScriptedController_t;
#define COD1_ACTOR_CAPACITY 1u
typedef struct {
    int alive,initialized,nativeDataInitialized,dataInitialized;
    struct {int busy,active,model;} motion;
    struct {int linked;} spatial;
    struct {uint64_t frame,goal,source,releasedFrame,releasedSelection,releasedLeaf,releasedSlot,releasedSerial,releasedTree;} mapPath;
    struct {int mounted,currentStack[1];GscEntityRef occupiedGun;} turretMount;
    struct {int active;} combat;
    struct {int assignment;} goal;
    struct {int record,link,prefix;uint64_t actorSerial,revision;} scriptedAux;
    int stationaryGoal;
    struct {int busy;cod1DObjSummary_t summary;} dobj;
    struct {unsigned descriptorCount;} modelComposition;
    cod1ActorScriptedController_t scriptedController;
} cod1ActorRecord_t;
typedef struct {uint64_t id,program,early,epoch;} MapOwner;
static MapOwner cod1GenericMapOwner;
static C1GARecord cod1GenericActors[1];
static Notify notify;
static C1FaceFrame cod1FaceFrames[1];
static cod1ActorRecord_t cod1Actors[1];
static struct {struct {uint64_t revision;}tree;}cod1ActorXAnim[1];
static struct {int busy;uint64_t revision,epoch;}cod1LocoResources;
static struct {int busy;}cod1GenericOperation;
static int cod1DisplacedReview,cod1MapReview,cod1LocoStage,cod1NativeDObjEnabled,poses;
static uint64_t cod1EntityEpoch=5;
static int gscOrdinaryBspSelected,gscVehicleFramesSelected;
static int ActorMapOutsideClock(void){return mode!=50;}
static int ActorMapFaceBound(unsigned i){return !i&&!cod1Actors->dobj.busy;}
static int ActorGenericMapMatches(const MapOwner *b){return b->program&&b->epoch==5;}
static int G_Cod1GscMapPathPartial(const cod1ActorLease_t *l,uint64_t id,uint64_t frame){
    return mode==4 || (mode>=71 && mode<=77 && mode!=72 && (mode!=77 || !actors) &&
         !memcmp(l,&cod1GenericActors->lease,sizeof(*l)) && id==54 && frame==9);
}
static int G_Cod1GscMapPathStepped(const cod1ActorLease_t *l,uint64_t id,uint64_t frame){
    return mode>=78 && (mode!=79 || !actors) &&
         !memcmp(l,&cod1GenericActors->lease,sizeof(*l)) && id==54 && frame==9;
}
static int ActorGoalLease(const GscEntityRef *q,cod1ActorLease_t *lease){
    if(!G_Cod1EntitySameAllocation(q)||!cod1Actors->alive)return 0;
    *lease=cod1GenericActors->lease;return 1;
}
static int G_Cod1ActorCaptureDObj(const GscEntityRef *q,cod1ActorDObjLease_t *d,char *e,size_t n){
    if(!ActorGoalLease(q,&d->lease))return 0;
    d->topologySerial=cod1Actors->dobj.summary.topologySerial;
    return !cod1Actors->dobj.busy&&d->topologySerial!=0;
}
static c1ad14Resource_t *model;
static c1aw14Pose_t body;
static c1ab14Clip_t *clip;
static const char *tag;
static int sampleMode,matrixCalls;
static void load(void){
    static c1at14Resource_t synthetic;
    static c1ad14Resource_t fixture;
    unsigned i,n;void *p[4];unsigned sizes[4];
    _setmode(_fileno(stdin),_O_BINARY);
    assert(fread(&n,4,1,stdin)==1);
    if(!n){
        model=&fixture;fixture.assembly=&synthetic;synthetic.count=1;
        synthetic.part[0].skeleton.boneCount=2;
        strcpy(synthetic.part[0].skeleton.boneName[0],"bip01 neck");
        strcpy(synthetic.part[0].skeleton.boneName[1],"bip01 pelvis");
        synthetic.topology.boneCount=synthetic.topology.models[0].boneCount=body.bones=2;
        synthetic.topology.modelCount=1;synthetic.topology.models[0].resource=synthetic.part;
        for(i=0;i<2;i++){
            float *m=body.matrix[i];
            m[1]=1;m[4]=-1;m[10]=m[15]=1;m[12]=11+(float)i;m[13]=3;m[14]=-2;
        }
        return;
    }
    for(i=0;i<4;i++){
        if(i)assert(fread(&n,4,1,stdin)==1);
        assert(n>0&&n<16*1024*1024);
        sizes[i]=n;p[i]=malloc(n);
        assert(p[i]&&fread(p[i],n,1,stdin)==1);
    }
    {c1at14Input_t in={"xmodel/character_foley",p[1],NULL,p[0],p[2],sizes[0],sizes[2]};
     assert(C1AD14_Create(&in,1,&model)&&C1AB14_Decode(p[3],sizes[3],&clip));}
    for(i=0;i<4;i++)free(p[i]);
}
static void selectPose(float phase){
    c1ast14Bank_t bank={0};
    c1ast14Node_t nodes[2]={{0,-1,-1,1,0},{1,0,0,1,phase}};
    c1ab14Accumulator_t a[128];
    int binding;
    if(!clip)return;
    bank.count=1;bank.bones=model->assembly->topology.boneCount;
    bank.clip[0]=clip;binding=C1ASC14_Map(model,clip,bank.map[0]);
    assert(binding&&C1ASC14_Sample(&bank,nodes,2,a,128,binding==C1ASC14_PARTIAL));
    assert(C1AD14_Build(model,a,bank.bones,&body));
}
static int G_Cod1ActorQueryDObj(const cod1ActorLease_t *l,uint64_t serial,uint32_t phase,
                               const char *name,cod1DObjQueryResult_t*out,char *s,size_t n){
    int i=C1DT_FindBone(&model->assembly->topology,name);
    assert(serial==cod1Actors->dobj.summary.topologySerial);actors++;
    strcpy(out->model,"xmodel/test");out->boneIndex=phase==COD1_DOBJ_QUERY_BONE?i:-1;
    if(actors==1&&mode==55)gscVehicleFramesSelected=0;
    if(actors==2&&mode==31)cod1ActorXAnim->tree.revision++;
    if(actors==3&&mode==32)cod1Actors->dobj.summary.topologySerial++;
    if(actors==3&&mode==33)out->boneIndex=0;
    if(mode==34&&phase==COD1_DOBJ_QUERY_BONE)out->boneIndex=0;
    if(mode==62&&actors==1)cod1Actors->scriptedController.revision++;
    if(mode==63&&actors==2)cod1Actors->scriptedController.selectionSerial++;
    if(mode==64&&actors==3)cod1Actors->alive=1;
    if(mode==76&&actors==1)cod1FaceFrames->open=0;
    if(mode==83&&actors==1)cod1Actors->scriptedController.timer28=401;
    if(mode==92&&actors==2)cod1Actors->mapPath.releasedTree++;
    if(mode==93&&actors==1)cod1Actors->mapPath.releasedSelection++;
    return 1;
}
static int cod1NormalRecords[1];
static struct {struct {struct {int selection;}queued;}projection[1];}cod1MapTrees;
#define FRESH_AUX_EMPTY 1
#define FRESH_LINK_UNATTACHED 1
#define FRESH_PREFIX_UNUSED 0
#define ActorDeathLifetime(a) (!(a)->alive)
#define ActorMapBaseDeath(a) ((a)->turretMount.currentStack[0]==4)
#define ActorMapRouteGoal(l,a) 0
#define ActorMapDeathPosition(l,a,g) (*(g)=19,1)
@SCRIPTED_DEATH@
static int ActorMapPendingTagLease(const GscEntityRef*q,cod1ActorLease_t*l){
    if(!G_Cod1EntitySameAllocation(q)||cod1Actors->alive||mode<58||mode==60||(mode>=68&&mode<84))return 0;
    *l=cod1GenericActors->lease;return 1;
}
static int ActorHiddenTopology(const cod1ActorLease_t*l,int busy,int pending){
    return !busy&&pending&&!cod1Actors->alive&&!cod1Actors->dobj.busy&&
           !memcmp(l,&cod1GenericActors->lease,sizeof(*l))&&mode!=61;
}
static int ActorDObjSummaryCurrent(const cod1ActorRecord_t*a,uint64_t serial){
    return a->dobj.summary.topologySerial==serial;
}
static int ActorDObjQueryRead(const cod1ActorLease_t*l,uint64_t serial,uint32_t phase,
                             const char*name,cod1DObjQueryResult_t*out,char*s,size_t n,
                             int(*validate)(const cod1ActorLease_t*,uint64_t)){
    return validate(l,serial)&&G_Cod1ActorQueryDObj(l,serial,phase,name,out,s,n)&&validate(l,serial);
}
static int ActorArguments(const void*p,size_t n,void*o,size_t b,char*e,size_t c){
    return !C1AB14_Overlap(p,n,e,c)&&!C1AB14_Overlap(o,b,e,c);
}
#define ActorGoalBuffers(p,n,o,b,e,c) (!C1AB14_Overlap(p,n,o,b)&&ActorArguments(p,n,o,b,e,c))
#define EntityTagFxAbsent(x) 0
#define EntityError(...) ((void)0)
@QUERY@
@READ@
static cod1ActorReadPhase_t receipt;
static int G_Cod1GscActorReadPhase(cod1ActorReadPhase_t *out){
    if(mode==35)return 0;
    *out=receipt;return 1;
}
static int ActorGenericReadOwnerCurrent(const C1GARecord*r,const C1GARecord*s,uint64_t id){
    return !memcmp(r,s,sizeof(*s))&&r->notify->ownerIdentity==id;
}
#define C1_ACTOR_MAP_MUZZLE 1
#define ActorMapMountedPhysical(l) 0
static int ActorMapFallingLease(const GscEntityRef*r,cod1ActorLease_t*l,int p){return 0;}
static int ActorMapDeathSightLease(const GscEntityRef*r,cod1ActorLease_t*l){return 0;}
static int ActorMapDeathSelfLease(const GscEntityRef*r,cod1ActorLease_t*l){return 0;}
#include "src/game/cod1_gsc/gsc_map_ordinary_source.h"
static int cod1EntityReady=1;
static uint64_t cod1ActorEngineSceneBusyEpoch;
static int ActorClockLease(const GscEntityRef*r,cod1ActorLease_t*l){
    if(!G_Cod1EntitySameAllocation(r))return 0;
    *l=cod1GenericActors->lease;return 1;
}
static int ActorMapDeathSource(const cod1ActorRecord_t*a){
    return mode>=68 && !a->alive && a->scriptedController.currentSource==GSC_MAP_DEATH;
}
@BLEND@
#include "src/game/gsc_host/g_cod1_actor_pose_read.inc"
#undef C1_ACTOR_MAP_MUZZLE
typedef struct {uint64_t epoch,lease;int tick;} C1ActorLookClock;
static C1ActorLookClock cod1ActorLookClocks[COD1_ACTOR_CAPACITY];
static int ActorRefEqual(const GscEntityRef*a,const GscEntityRef*b){return !memcmp(a,b,sizeof(*a));}
static int G_Cod1GscMapTriggerPhase(const cod1ActorReadPhase_t*p){assert(0);return 0;}
@EYE@
typedef struct {
    const GscEntityRef *borrowed;
    GscEntityRef actor;
    cod1ActorLease_t lease;
    const C1ActorPoseRead *poseRead;
    int now,scripted,jumper,sourcePose;
    uint64_t treeOwnerIdentity,sourceRevision;
    C1GARecord genericBefore;
    int (*current)(void*);
    void *context;
    float origin[3],angles[3];
    char copiedName[128];
} C1FActorTagCall;
typedef struct {c1ad14Resource_t *full;} C1FActorTagResource;
static C1FActorTagCall call;
static C1FActorTagResource row;
static int cod1FaceTagBusy,cod1FaceTagOperation,cod1FaceTagExhausted;
static int ActorTagFxReadCurrent(void *);
static int ActorTagFxOwned(const C1FActorTagCall *,uint64_t *,int);
static C1FActorTagCall *ActorFaceTagAcquire(const GscEntityRef*r,const char *name,int now,
    int (*current)(void*),void*ctx,const C1ActorPoseRead*prior){
    assert(!cod1FaceTagBusy&&current==ActorTagFxReadCurrent);
    memset(&call,0,sizeof(call));call.borrowed=r;call.actor=*r;call.current=current;
    call.context=ctx;call.poseRead=prior;call.genericBefore=*cod1GenericActors;
    call.lease=cod1GenericActors->lease;call.treeOwnerIdentity=notify.ownerIdentity;
    call.now=now;call.scripted=1;strcpy(call.copiedName,name);
    cod1FaceTagBusy=1;return &call;
}
static void ActorFaceTagRelease(C1FActorTagCall*c){assert(c==&call);cod1FaceTagBusy=0;}
/* ActorTagFxReadCurrent is always a provider, even on a resource hit. */
#define ActorFaceTagStartHeld(c) 0
#define ActorFaceTagLookupFence ActorFaceTagFence
#define ActorFaceTagInputsHeld(c,a,n,f,ctx,prior) 0
static int ActorFaceTagFence(C1FActorTagCall*c){
    return c==&call&&cod1FaceTagBusy&&ActorTagFxOwned(c,NULL,-1)&&
        ActorPoseReadAllowed(cod1GenericActors,c->now,c->poseRead)&&c->current(c->context);
}
static int ActorFaceTagStart(C1FActorTagCall*c,float f[2][25]){
    int (*current)(void*)=c->current;
    @OWNER@
    return 0;
    memcpy(c->origin,g_entities[4].r.currentOrigin,12);memcpy(c->angles,g_entities[4].r.currentAngles,12);
    return ActorFaceTagFence(c);
}
static C1FActorTagResource *ActorFaceTagResource(C1FActorTagCall*c){
    if(mode==56)gscOrdinaryBspSelected=0;
    if(mode==36)cod1GenericActors->revision++;
    if(mode==37)cod1LocoResources.revision++;
    if(mode==38)cod1FaceFrames->frame++;
    if(mode==39)g_entities[4].r.currentAngles[0]++;
    if(mode==40)cod1GenericMapOwner.early++;
    if(mode==41)gscTestStopRequested=1;
    if(mode==42)receipt.generation++;
    if(mode==43)cod1Actors->alive=0;
    if(mode==65)cod1Actors->scriptedController.revision++;
    if(mode==44)cod1Actors->dobj.busy=1;
    if(mode==45)gscTestFx.epoch++;
    if(mode==46)return NULL;
    if(mode==53)cod1Actors->scriptedController.revision++;
    row.full=model;return &row;
}
static int ActorFaceModelPose(C1FActorTagCall*c,C1FActorTagResource*r,float f[2][25],c1aw14Pose_t*out){
    *out=body;poses++;
    if(mode==47)out->matrix[1][10]=123;
    return 1;
}
#define ActorGoalPrivate(p,n) 0
#define ActorGoalRanges(p,n,o,b,t,s) (!ActorGoalPrivate(p,n)&&!ActorGoalPrivate(o,b)&&!ActorGoalPrivate(t,s))
#define ActorOverlap C1AB14_Overlap
#define ActorFaceQueryBones(...) 0
#define G_Printf(...) ((void)0)
static struct {int integer;}g_debugMove;
@MATRIX@
#include "src/game/gsc_host/g_cod1_actor_tag_fx.inc"
"""

TEST = r"""
static void prepare(int which){
    C1FaceFrame *f=cod1FaceFrames;
    C1GARecord *r=cod1GenericActors;
    reset(which);poses=0;gscTestStopRequested=0;
    gscOrdinaryBspSelected=gscVehicleFramesSelected=1;
    cod1NativeDObjEnabled=which==57;
    memset(f,0,sizeof(*f));memset(r,0,sizeof(*r));memset(cod1Actors,0,sizeof(cod1Actors));
    memset(&receipt,0,sizeof(receipt));
    g_entities[4].s.density=0;g_entities[4].r.currentAngles[2]=31;
    cod1GenericMapOwner=(MapOwner){11,24,88,5};
    cod1LocoResources.epoch=5;cod1LocoResources.revision=7;
    cod1ActorXAnim->tree.revision=61;
    r->lease.entity=owner;r->lease.serial=19;r->used=r->nodes=r->names=1;
    r->runtime=431;r->catalog=882;r->revision=71;
    r->notify=&notify;notify.ownerIdentity=54;
    f->selected=f->done=f->scripted=1;f->lease=r->lease;
    f->identity=notify.ownerIdentity;f->runtime=r->runtime;f->catalog=r->catalog;
    f->tick=900;f->gameFrame=10;f->frame=9;
    if(which==1||which==35||which==42||which==59||which==69){f->tick=850;f->gameFrame=9;}
    if(which==4){f->done=0;f->open=1;}
    r->tick=f->tick;
    receipt.epoch=5;receipt.session=11;receipt.generation=10;
    receipt.gameFrame=10;receipt.now=900;receipt.previousTime=850;
    cod1Actors->alive=1;cod1Actors->modelComposition.descriptorCount=1;
    cod1Actors->dobj.summary.modelCount=1;cod1Actors->dobj.summary.boneCount=body.bones;
    cod1Actors->dobj.summary.topologySerial=21;
    if(which>=58){
        cod1ActorScriptedController_t *m=&cod1Actors->scriptedController;
        cod1Actors->alive=0;m->revision=15;m->selectionSerial=6;
        m->lastSelectionFrame=which==66?7:which==67?10:(which==59||which==68||which==69)?9:8;
        m->actorSerial=r->lease.serial;
        if(which>=84){
            /* The released animation started on frame 2. Its final pose
             * is still current at the same or previous game tick. */
            m->currentSource=4;m->initialized=m->entered=1;m->initTask=47;
            m->lastSelectionFrame=cod1Actors->mapPath.releasedFrame=2;
            cod1Actors->turretMount.currentStack[0]=4;
            cod1Actors->mapPath.releasedSelection=m->selectionSerial;
            cod1Actors->mapPath.releasedTree=f->identity;
            cod1Actors->mapPath.releasedSlot=21;cod1Actors->mapPath.releasedSerial=37;
            cod1Actors->mapPath.releasedLeaf=28;
            cod1Actors->scriptedAux.actorSerial=m->actorSerial;cod1Actors->scriptedAux.revision=13;
            cod1Actors->scriptedAux.record=FRESH_AUX_EMPTY;cod1Actors->scriptedAux.link=FRESH_LINK_UNATTACHED;
            if(which==85){r->tick=f->tick=850;f->gameFrame=9;}
            if(which==86)cod1Actors->mapPath.releasedFrame++;
            if(which==87)cod1Actors->mapPath.releasedSelection++;
            if(which==88)cod1Actors->mapPath.releasedTree++;
            if(which==89)cod1Actors->mapPath.releasedLeaf=0;
            if(which==90)m->resumed4=1;
            if(which==91){r->tick=f->tick=800;f->gameFrame=8;}
            if(which==94)cod1Actors->scriptedAux.revision=0;
            if(which==95)cod1Actors->scriptedAux.record++;
            if(which==96)cod1Actors->mapPath.releasedSerial=0;
            if(which==97)cod1Actors->mapPath.releasedSlot=0;
            if(which==98)m->currentSource=2;
        }else if(which>=68){
            cod1Actors->spatial.linked=1;
            cod1Actors->mapPath.frame=m->lastSelectionFrame;
            m->currentSource=GSC_MAP_DEATH;m->timer28=400;m->entered=1;
            if(which>=78){
                if(which==80)f->open=1;
                if(which==81)f->frame++;
                if(which==82)f->tick--;
            }else if(which>=71){
                f->open=1;f->done=0;
                if(which==73)f->frame++;
                if(which==74)f->tick--;
                if(which==75)f->gameFrame++;
            }
        }
    }
    tag=which==2?"Bip01 Neck":which==3?"bip01 pelvis":which==29?"missing":"Bip01 Pelvis";
    if(which==30)cod1Actors->dobj.summary.skippedCount=1;
    if(which==48)f->poisoned=1;
    if(which==49)f->count=1;
    if(which==51)cod1Actors->motion.busy=1;
    if(which==52)cod1GenericMapOwner.id++;
    if(which==5||which==53||which==54){
        cod1ActorScriptedController_t *m=&cod1Actors->scriptedController;
        f->frame=f->done=0;
        cod1Actors->nativeDataInitialized=cod1Actors->dataInitialized=1;
        m->initialized=m->entered=1;m->actorSerial=r->lease.serial;
        m->initTask=13;m->revision=15;m->entered_ms=900;
        m->runtime=f->runtime;m->catalog=f->catalog;
        if(which==54)m->initTask=0;
    }
}
static void checkCase(int which){
    int i,previous=plays,index;
    cod1TagFx_t event;
    cod1TagPose_t got;
    c1aw14Pose_t placed;
    prepare(which);
    assert(emit()&&sends==1&&actors==3&&poses==1);
    assert(!emit()&&sends==1&&!cod1FaceTagBusy);
    index=C1AT14_Find(model->assembly,tag);assert(index>=0);
    split(message);assert(CT_DecodePose(argc,args,&event,&got));
    assert(!strcmp(event.token+2,tag)&&event.generation==9&&event.model_identity==21);
    assert(C1AW14_Place(&body,g_entities[4].r.currentOrigin,g_entities[4].r.currentAngles,&placed));
    for(i=0;i<3;i++)assert(!memcmp(got.basis[i],placed.matrix[index]+4*i,12));
    assert(!memcmp(got.origin,placed.matrix[index]+12,12));
    /* Recycle the GAME transform after the enqueue. CGAME must use the packet. */
    g_entities[4].r.currentOrigin[0]+=90;
    CG_Cod1ScriptFxReset(1);cgCod1ScriptFx.epoch=3;cg.time=900;
    assert(CG_Cod1FxDispatch(args[0],NULL,NULL));CG_Cod1TagFxCommand();
    assert(plays==previous+1&&!memcmp(&received,&got,sizeof(got)));
}
int main(void){
    static const int reject[]={12,14,16,18,19,20,23,24,25,29,30,31,32,33,34,35,36,37,38,
                                39,40,41,42,43,44,45,46,47,48,49,50,51,52,53,54,55,56,57,
                                60,61,62,63,64,65,66,67,70,72,73,74,75,76,77,79,80,81,82,83,
                                86,87,88,89,90,91,92,93,94,95,96,97,98};
#ifndef REFERENCE
    unsigned i;
#endif
    load();selectPose(0.25f);
    assert(C1DT_FindBone(&model->assembly->topology,"Bip01 Pelvis")==-1);
    assert(C1AT14_Find(model->assembly,"Bip01 Pelvis")==1);
#if defined(REFERENCE)
    prepare(0);assert(!emit()&&!sends);
    prepare(3);assert(emit()&&sends==1&&actors==3);split(message);
    assert(argc==10&&!strcmp(args[1],"1"));
    CG_Cod1ScriptFxReset(1);cgCod1ScriptFx.epoch=3;cg.time=900;
    assert(CG_Cod1FxDispatch(args[0],NULL,NULL)&&!plays);
    puts("baseline mixed-case missing and lowercase v1 played=0");
#else
    /* The independent native non-map bank can still have a provisional
     * DObj. Preserve its v1 validation even with the native DObj cvar. */
    prepare(3);gscOrdinaryBspSelected=gscVehicleFramesSelected=0;
    cod1NativeDObjEnabled=1;
    assert(emit()&&sends==1&&actors==3&&!poses);
    split(message);assert(argc==10&&!strcmp(args[1],"1"));
    checkCase(0);checkCase(1);selectPose(0.75f);checkCase(2);checkCase(3);checkCase(4);checkCase(5);
    checkCase(58);checkCase(59);checkCase(68);checkCase(69);checkCase(71);checkCase(78);
    checkCase(84);checkCase(85);
    for(i=0;i<sizeof(reject)/sizeof(*reject);i++){
        prepare(reject[i]);
        if(emit()||sends||gscTestTagFx.sequence||gscTestTagFx.tokens[1][0]||cod1FaceTagBusy){
            printf("accepted invalid %d\n",mode);return 1;
        }
    }
    printf("world=%s cases=14 plays=%d legacy=1 rejects=%u\n",clip?"xanim":"synthetic",plays,i);
#endif
    if(clip){C1AB14_Free(clip);C1AD14_Free(model);}
    return 0;
}
"""


def source(read):
    actor = ACTOR
    query = read(G + 'tag_fx_provider.inc')
    actor = actor.replace('@QUERY@', query[query.index("int G_Cod1EntityTagFxQuery("):])
    phase = read("game/g_cod1_actor_read_phase.h")
    prior = read(G + 'actor_pose_read.h')
    actor = actor.replace('@READ@', phase[phase.index("typedef struct"):phase.index("int G_Cod1ScriptFrameEntered(")]
                          + prior[prior.index("typedef struct"):prior.index("static int ActorGenericReadOwnerCurrent(")])
    eye = read(G + 'actor_look_host.inc')
    # The unscoped reader remains read-only. FX never supplies a Look command.
    reader = eye[eye.index("/* The map owns a separate sparse graph."):
                 eye.index("typedef struct {GscEntityRef entity;cod1ActorLease_t lease;")]
    reader += eye[eye.index("static int ActorMapEyeRead("):eye.index("static int ActorLookCommandRead(")]
    actor = actor.replace('@EYE@', reader)
    ready = read(G + 'actor_map_ready.inc')
    start = ready.index("static int ActorMapScriptedDeathPose(")
    end = ready.index("static int ActorMapScriptedDeathReady(", start)
    actor = actor.replace('@SCRIPTED_DEATH@', ready[start:ready.index("\n}", end)+2])
    start = ready.index("static int ActorMapDeathBlendLease(")
    actor = actor.replace('@BLEND@', ready[start:ready.index("\n}", start)+2])
    face = read(FACE)
    actor = actor.replace('@OWNER@', face[face.index(" if(current==ActorTagFxReadCurrent){"):
                                          face.index(" if(current==ActorMapDropCurrent){")].split("#endif")[0])
    actor = actor.replace('@MATRIX@', face[face.index("static int ActorFaceTagBuffers("):
                                           face.index("int G_Cod1ActorFaceTagMatrix(")])
    s = vehicle.FIXTURE.split("int main(void)")[0]
    s = s.replace("int time,framenum;", "int time,framenum,previousTime,spawning,restarted;")
    s = s.replace("typedef struct {uint64_t topologySerial;} cod1ActorDObjLease_t;", "")
    s = s.replace("typedef struct {unsigned runtime;} cod1PlaySpace_t;", '#include "src/game/cod1_dobj.h"')
    s = s.replace("typedef struct {uint64_t frame;int index,hasMatrix;float matrix[4][3];} cod1ScriptTagResult_t;", "")
    s = s[:s.index("static int G_Cod1EntityTagFxQuery(")] + actor + s[s.index("static int G_Cod1EntityCapture("):]
    s = s.replace('strcpy(q.tag,"Tag_Muzzle");', 'strcpy(q.tag,tag);')
    s = s.replace('strcpy(e.token,"12Tag_Muzzle");', 'snprintf(e.token,sizeof(e.token),"12%s",tag);')
    s = s.replace('if(q.bone_index<0){assert(mode==1);return 0;}', 'if(q.bone_index<0)return 0;')
    return s + TEST


def probe(data, asan, changes=None, reference=False):
    def read(key):
        if changes and key in changes:
            return changes[key]
        path = ROOT / "tools/source-revisions/campaign/src" / key
        if not path.exists():
            path = ROOT / "src" / key
        return path.read_text("utf8")

    with tempfile.TemporaryDirectory(prefix="render_actor_fx_") as tmp:
        out = Path(tmp)
        (out / 'src').mkdir()
        stage(out / 'src')
        for key in (PIN, POSE, HOST, G + "actor_tag_matrix584.h", G + "vehicle_tag_fx.inc",
                    G + "actor_pose_read.inc", "game/cod1_gsc/gsc_tag_fx_payload.inc"):
            target = out / 'src' / key
            target.parent.mkdir(exist_ok=True, parents=True)
            target.write_text(read(key), encoding="utf-8")
        prefix = read('cgame/cg_cod1_script_fx.inc').split("void CG_Cod1ScriptFxConfigChanged(")[0]
        (out / 'resource_path.inc').write_text(prefix, encoding='utf8')
        (out / 'fixture.c').write_text(source(read), encoding='utf8')
        flags = ["/Od", "/Zi", "/fsanitize=address"] if asan else ["/O2"]
        if reference:
            flags.append("/DREFERENCE")
        subprocess.run(["cl", "/nologo", "/std:c11", "/MT", "/W3", "/fp:precise",
                        "/D_CRT_SECURE_NO_WARNINGS", "/I.", "/Isrc/game", "/Isrc/cgame", "/I", ROOT,
                        "/I", ROOT / "src/game/cod1_gsc", *flags, "fixture.c", "/link",
                        "/INCREMENTAL:NO"], cwd=out, check=True)
        return subprocess.run([out / "fixture.exe"], cwd=out, input=data, stdout=subprocess.PIPE)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    source_args = parser.add_mutually_exclusive_group()
    source_args.add_argument("--main", type=Path)
    source_args.add_argument("--manifest", type=Path)
    parser.add_argument("--asan", action="store_true")
    args = parser.parse_args()
    result = probe(payload(archive_paths(args)), args.asan)
    print(result.stdout.decode("ascii", "replace"), end="")
    if result.returncode or b"plays=14 " not in result.stdout:
        raise SystemExit(result.returncode or 1)
