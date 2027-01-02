"""Exercise live script_model record/parent ownership and the terminal visit on x86."""
import argparse
from pathlib import Path
import subprocess
import tempfile

ROOT = Path(__file__).resolve().parents[2]
GAME = ROOT / "tools/source-revisions/campaign/src/game"
SRC = ROOT / "src/game"

PRE = r"""
#include <assert.h>
#include <stdio.h>
#include <stdint.h>
#include "bg_cod1_entity_link_math.h"
#include "bg_cod1_scripted_link.h"
#include "cod1_spatial.h"
typedef struct {uint64_t epoch;unsigned slot,generation;} GscEntityRef;
#include "g_cod1_script_record_edge.h"
enum {MAX_CLIENTS=1,MAX_GENTITIES=8,TR_INTERPOLATE=1,COD1_DOBJ_OK=1};
typedef float vec3_t[3];
typedef struct {int trType,trTime,trDuration;float trBase[3];} trajectory_t;
typedef struct {float currentOrigin[3],currentAngles[3];} entityShared_t;
#define G_Cod1PathTriggerRelink(...) 0
#include <limits.h>
typedef struct {
    struct {int number,eType;float origin[3],angles[3];trajectory_t pos,apos;} s;
    entityShared_t r;
    int tagName,tagParent,teamchain,teammaster;
} gentity_t;
typedef struct { int tag; } C1LinkTag;
static gentity_t g_entities[MAX_GENTITIES];
static struct {int time,framenum,previousTime;} level={100,2,50};
static GscEntityRef child={1,2,31},parent={1,3,44};
static int cod1EntityLinkBusy,cod1EntityLinkCancelled,reads,links,stops,change,finish;
static uint64_t stamp=9;
static int replaceRead,replaceStop;
static c1asr14Record_t replacement;
static C1LinkTag cod1LinkTags[MAX_GENTITIES];
"""

HOST = r"""
typedef struct {
    GscEntityRef owner;
    int kind,loading,releasing,editing,born;
    float angleLerpRate;
    GscTreeModel tree;
    GscScriptPlayback playback;
} ScriptModelThreadOwner;
static ScriptModelThreadOwner scriptModelThreads[MAX_GENTITIES];
static int recordVisiting;
static C1EntityLink cod1EntityLinks[MAX_GENTITIES];
typedef struct {
    GscEntityRef owner;
    trajectory_t trajectory;
    vec3_t endpoint;
    trajectory_t phases[3];
    int phase,phaseCount;
} ScriptMotionAxis;
static ScriptMotionAxis scriptMotion[MAX_GENTITIES][2];
static int motionEvents,replaceMove,gone;
#include <stdlib.h>
#define EntityLinkPlacedGun(...) (abort(),0)
#define G_Cod1TurretFactoryOwns(q) 0
#define G_Cod1TurretFactoryMovable(q) 0
#define G_Cod1BspHealthPose(...) (assert(0),0)
#define G_Cod1TurretFactoryMove(q,o,a,i) 0
static int G_Cod1EntitySameAllocation(const GscEntityRef*r){
    return r&&((!gone&&EntityLinkSame(r,&child))||EntityLinkSame(r,&parent));
}
static int ScriptModelThreadCurrent(const GscEntityRef*r,unsigned gen){
    return gen==child.generation&&EntityLinkSame(r,&scriptModelThreads[child.slot].owner);
}
static int G_Cod1PlacedModelThreadCurrent(const GscEntityRef*r,unsigned gen){
    return gen==child.generation&&EntityLinkSame(r,&child);
}
static int ScriptTreeOwnerCurrent(const GscEntityRef*r){
    ScriptModelThreadOwner *m=scriptModelThreads+r->slot;
    return m->kind==4&&m->tree.key.lease&&EntityLinkSame(r,&m->owner);
}
static int G_Cod1EntityCapture(const gentity_t*e,GscEntityRef*r){
    if(e!=g_entities+child.slot)return 0;*r=child;return 1;
}
static uint64_t G_Cod1LinkReadStamp(const GscEntityRef*r){return EntityLinkSame(r,&child)?stamp:0;}
static int G_Cod1ScriptFrameEntered(void){return 1;}
static int EntityLinkMap(void){return 1;}
static uint64_t G_Cod1EntityMapEpoch(void){return 1;}
static int ActorTeleportPublish(const GscEntityRef*r){return EntityLinkSame(r,&child);}
static int EntityLinkCapable(const GscEntityRef*r){return G_Cod1EntitySameAllocation(r);}
static int EntityLinkParentFrame(const GscEntityRef*r,const GscEntityRef*p,const C1LinkTag*t,uint64_t turn,float m[12]){
    const gentity_t *source=g_entities+parent.slot;
    assert(EntityLinkSame(r,&child)&&(!turn||turn==stamp)&&!t);
    ++reads;
    if(replaceRead==reads)
        memcpy(scriptModelThreads[child.slot].playback.record,&replacement,sizeof(replacement));
    if(change==reads)++cod1EntityLinks[child.slot].parent.generation;
    return EntityLinkSame(p,&parent)&&C1EL_Frame(source->r.currentOrigin,source->r.currentAngles,m);
}
static int EntityLinkModelCurrent(const GscEntityRef*p,const C1LinkTag*t){return 0;}
static GscScriptPlayback* G_Cod1ScriptPlayback(const GscEntityRef*r,const GscTreeModel*t){
    ScriptModelThreadOwner *m=scriptModelThreads+child.slot;
    return EntityLinkSame(r,&child)&&t==&m->tree?&m->playback:NULL;
}
static int G_Cod1ScriptPlayingSet(const GscEntityRef*r,const GscTreeModel*t){assert(0);return 0;}
static void G_SetOrigin(gentity_t*e,const float*p){
    memcpy(e->r.currentOrigin,p,12);e->s.pos.trType=0;
}
static void G_SetAngle(gentity_t*e,const float*p){
    memcpy(e->r.currentAngles,p,12);e->s.apos.trType=0;
}
static int published[64];
static void trap_LinkEntity(gentity_t*e){published[links++]=e->s.pos.trType;}
static int trap_Cod1DObjPlayback(const cod1PlayRequest_t*q,void*l,cod1PlayResult_t*out,void*b){
    cod1PlaySample_t sample={0};
    assert(!l&&!b&&q->gameTime==level.time&&q->clip==4&&q->cursor==2);
    out->version=q->version;out->bytes=sizeof(*out);out->frame=9;out->cursor=q->cursor;
    if(q->operation==COD1_PLAY_STOP){
        ++stops;++out->cursor;
        if(replaceStop)memcpy(scriptModelThreads[child.slot].playback.record,&replacement,sizeof(replacement));
        return COD1_DOBJ_OK;
    }
    assert(q->operation==COD1_PLAY_SAMPLE);
    sample.present=1;sample.clip=q->clip;sample.q[1]=1;sample.phase=finish?1:.5f;
    memcpy(out->record,&sample,sizeof(sample));return COD1_DOBJ_OK;
}
"""

BIRTH = r"""
static uint64_t cod1EntityEpoch=1;
static int cod1EntityActive=1,failedBirth,refuseBirth;
static uint32_t cod1EntityGeneration[MAX_GENTITIES],cod1EntityRetired[MAX_GENTITIES],cod1ScriptReservation[MAX_GENTITIES];
static struct {GscEntityRef owner;int broken;} scriptLaunch[MAX_GENTITIES];
static void G_Error(const char *msg){(void)msg;failedBirth++;}
static int clear_owner(const GscEntityRef *q){
    return q&&q->epoch==cod1EntityEpoch&&q->slot<MAX_GENTITIES&&q->generation==cod1EntityGeneration[q->slot];
}
#define G_Cod1TurretFactoryBeforeFree clear_owner
#define G_Cod1VehicleBeforeFree clear_owner
#define ScriptTreeRelease clear_owner
#define G_Cod1PlayerLifetimeBeforeBirth(e,r) ((void)0)
#define G_Cod1PlayerLifetimeAfterBirth(e) ((void)0)
#define ActorDObjFreeOwner clear_owner
#define ActorSpatialUnlinkOwner clear_owner
#define AmmoDObjFreeOwner(r,b,a,n) clear_owner(r)
#define EntityLinksRetire(r,b) clear_owner(r)
#define BodyAllocationRetire clear_owner
#define BodyAllocationDetach(r) (!refuseBirth&&clear_owner(r))
#define ActorRetireEntity(r) ((void)0)
#define TurretPlayerRetire(r) ((void)0)
#define AmmoCandidateRetire(r) ((void)0)
#define NativeStaticDetachAndRetire(r) ((void)0)
static uint32_t nameBirth;
static void NativeStaticSpawnNames(gentity_t *e){nameBirth=cod1EntityGeneration[e->s.number];}
#define EntityVisitBorn(r) ((void)0)
#define ActorRefEqual EntityLinkSame

"""

TEST = r"""
#define ENTITYNUM_NONE 2047
enum {ET_MOVER=4, TR_STATIONARY=0, TR_LINEAR_STOP=3, YAW=1};
#define VectorCopy(src,dst) memcpy(dst,src,12)
#define G_Printf(...) ((void)0)
static struct {int integer;} g_debugMove;
static void BG_EvaluateTrajectory(const trajectory_t*t,int now,float *v){
    assert(now==t->trTime+t->trDuration);
    VectorCopy(t->trBase,v);
}
static void G_Cod1GscTestEntityEvent(gentity_t *self,const char*name){
    assert(self==g_entities+child.slot);
    if(!strcmp(name,"movedone")){
        assert(!motionEvents&&self->r.currentOrigin[0]==42);
        if(replaceMove==1)gone=1;
        if(replaceMove==2)++scriptModelThreads[child.slot].playback.cursor;
    }else{
        assert(!strcmp(name,"rotatedone")&&motionEvents==1&&self->r.currentAngles[1]==90);
    }
    ++motionEvents;
}
/* motion frame */
typedef struct {int startsolid,allsolid;float fraction,endpos[3];struct {float normal[3];}plane;} trace_t;
static int floorMode,probes;
static float probeStart[3];
static int trap_Cod1SpatialBoxTrace(const cod1SpatialTraceQuery_t *q,trace_t *hit){
    assert(q->version==COD1_SPATIAL_VERSION&&q->bytes==sizeof(*q));
    assert(q->passEntity[0]==(int)child.slot&&q->passEntity[1]==ENTITYNUM_NONE);
    assert(q->contentsMask==COD1_SPATIAL_FLOOR_MASK&&q->start[2]>q->end[2]);
    ++probes;
    memcpy(probeStart,q->start,sizeof(probeStart));
    if(floorMode==7)++cod1EntityLinks[child.slot].parent.generation;
    if(floorMode==8)g_entities[parent.slot].r.currentOrigin[0]+=1;
    if(floorMode==1)return COD1_SPATIAL_UNAVAILABLE;
    if(floorMode==2){hit->fraction=1;return COD1_SPATIAL_OK;}
    if(floorMode==3)hit->startsolid=1;
    if(floorMode==4)scriptModelThreads[child.slot].playback.deathPlant=0;
    hit->fraction=.25f;hit->endpos[2]=q->start[2]+(q->end[2]-q->start[2])*.25f;
    hit->plane.normal[0]=floorMode==5?1.f:.6f;hit->plane.normal[2]=floorMode==5?0.f:.8f;
    if(floorMode==6)hit->plane.normal[2]=0;
    return COD1_SPATIAL_OK;
}
#include "g_cod1_script_record_visit.inc"

int main(void){
    const float start[3]={10,20,7},zero[3]={0};
    gentity_t *self=g_entities+child.slot,*p=g_entities+parent.slot;
    C1EntityLink *edge=cod1EntityLinks+child.slot;
    ScriptModelThreadOwner *model=scriptModelThreads+child.slot;
    GscScriptPlayback *play=&model->playback;
    cod1ScriptRecordEdge_t ref;
    c1asr14Record_t record={0};
    self->s.number=child.slot;
    /* A launched rotating model is dispatched as an item. Its script
     * motion frame never consumes the angular trajectory before deletion. */
    GscEntityRef former=child;--former.generation;
    cod1EntityGeneration[child.slot]=former.generation;
    model->owner=former;model->born=1;model->kind=2;
    scriptModelThreads[parent.slot].owner=parent;
    scriptModelThreads[parent.slot].born=1;
    scriptMotion[child.slot][1].owner=scriptLaunch[child.slot].owner=former;
    scriptMotion[parent.slot][0].owner=parent;
    refuseBirth=1;G_Cod1EntityBorn(self);
    assert(!nameBirth&&failedBirth==1&&cod1EntityGeneration[child.slot]==former.generation);
    assert(model->born&&model->kind==2&&EntityLinkSame(&former,&model->owner));
    assert(EntityLinkSame(&former,&scriptMotion[child.slot][1].owner));
    refuseBirth=0;G_Cod1EntityBorn(self);
    assert(nameBirth==child.generation&&failedBirth==1&&cod1EntityGeneration[child.slot]==child.generation);
    assert(!model->born&&!model->kind&&!model->owner.epoch);
    assert(scriptModelThreads[parent.slot].born&&EntityLinkSame(&parent,&scriptModelThreads[parent.slot].owner));
    memset(&scriptModelThreads[parent.slot],0,sizeof(scriptModelThreads[parent.slot]));
    assert(EntityLinkSame(&parent,&scriptMotion[parent.slot][0].owner));
    assert(!scriptMotion[child.slot][1].owner.epoch&&!scriptLaunch[child.slot].owner.epoch);
    scriptMotion[child.slot][0].owner=former;
    --former.generation;
    ScriptMotionRetireAllocation(&former);
    assert(scriptMotion[child.slot][0].owner.epoch);
    ++former.generation;
    ScriptMotionRetireAllocation(&former);
    assert(!scriptMotion[child.slot][0].owner.epoch);
    model->owner=child;model->kind=1;model->tree.topology=9;
    model->angleLerpRate=540;
    play->cursor=2;play->space.definition=4;play->clip=4;play->recordLive=1;
    assert(C1ASR14_NormalBasis(&record,4,0,start,zero));
    memcpy(play->record,&record,sizeof(record));
    assert(EntityLinkDynamicModel(&child));
    ++model->owner.generation;assert(!EntityLinkDynamicModel(&child));--model->owner.generation;
    assert(G_Cod1ScriptRecordPrepare(&child,&ref)&&!ref.parent.epoch);
    edge->owner=child;edge->parent=parent;
    assert(!G_Cod1ScriptRecordCommit(&child,&ref));
    p->r.currentOrigin[0]=100;
    model->kind=4;
    assert(EntityLinkPlacedModel(&child)&&!EntityLinkDynamicModel(&child));
    assert(!G_Cod1ScriptRecordPrepare(&child,&ref)&&!reads);
    model->tree.key.lease=3;
    ++model->owner.generation;assert(!G_Cod1ScriptRecordPrepare(&child,&ref));--model->owner.generation;
    assert(G_Cod1ScriptRecordPrepare(&child,&ref)&&reads==1);
    ++edge->parent.generation;assert(!G_Cod1ScriptRecordCommit(&child,&ref));--edge->parent.generation;
    assert(G_Cod1ScriptRecordCommit(&child,&ref));
    p->r.currentOrigin[0]=105;
    assert(G_Cod1ScriptRecordVisit(self)==1&&reads==3&&links==1);
    model->kind=1;model->born=1;
    assert(self->r.currentOrigin[0]==15&&edge->local[9]==-90);
    assert(edge->reference[9]==-100&&play->clip==4&&play->recordLive);
    p->r.currentOrigin[0]=120;
    finish=1;
    assert(G_Cod1ScriptRecordVisit(self)==1&&reads==5&&links==2&&stops==1);
    assert(self->r.currentOrigin[0]==30&&play->cursor==3&&!play->clip&&play->recordLive);
    p->r.currentOrigin[0]=126;
    assert(G_Cod1ScriptRecordVisit(self)==1&&!play->recordLive&&reads==6);
    assert(links==4&&published[2]==0&&published[3]==TR_INTERPOLATE);
    assert(self->r.currentOrigin[0]==36&&G_Cod1ScriptRecordVisit(self)==0);

    play->clip=4;play->cursor=2;play->recordLive=1;
    memcpy(play->record,&record,sizeof(record));finish=0;
    change=reads+2;
    assert(G_Cod1ScriptRecordVisit(self)==-1&&links==4&&!memcmp(play->record,&record,sizeof(record)));
    assert(!cod1EntityLinkBusy&&self->r.currentOrigin[0]==36);
    assert(!EntityLinkDetachRecord(&child,edge)&&!memcmp(play->record,&record,sizeof(record)));
    edge->parent=parent;
    p->r.currentOrigin[0]=151;
    assert(EntityLinkDetachRecord(&child,edge));
    memset(&edge->parent,0,sizeof(edge->parent));
    assert(self->r.currentOrigin[0]==36&&play->clip==4&&play->recordLive);
    assert(G_Cod1ScriptRecordVisit(self)==1&&links==5&&self->r.currentOrigin[0]==61);
    /* Start another clip after motion. The first corrected sample changes
     * only the staged record until both parent samples have been checked. */
    edge->parent=parent;
    assert(G_Cod1ScriptRecordPrepare(&child,&ref)&&G_Cod1ScriptRecordCommit(&child,&ref));
    assert(C1ASR14_NormalBasis(&record,4,0,start,zero));
    record.positionCorrection[0]=45;record.angleCorrection[1]=54;
    memcpy(play->record,&record,sizeof(record));
    assert(G_Cod1ScriptRecordVisit(self)==1&&links==6);
    memcpy(&replacement,play->record,sizeof(replacement));
    assert(replacement.firstUpdate==1&&replacement.positionCorrection[0]==30);
    assert(replacement.angleCorrection[1]==27&&self->r.currentOrigin[0]==40);
    assert(fabs(self->r.currentAngles[1]-27)<0.001&&edge->reference[9]==-151);
    /* A live field write changes the remaining correction on the next tick. */
    model->angleLerpRate=150;
    p->r.currentOrigin[0]+=3;
    assert(G_Cod1ScriptRecordVisit(self)==1&&links==7);
    memcpy(&replacement,play->record,sizeof(replacement));
    assert(replacement.positionCorrection[0]==15&&replacement.angleCorrection[1]==19.5f);
    assert(fabs(self->r.currentAngles[1]-19.5)<.001);
    model->angleLerpRate=540;
    assert(self->r.currentOrigin[0]==28&&edge->local[9]==-126);
    /* Even a callback replacing the old record with the exact next
     * corrected sample is foreign to this visit. Do not publish it. */
    memcpy(play->record,&record,sizeof(record));
    replacement=record;
    replacement.positionCorrection[0]=30;replacement.angleCorrection[1]=27;
    replaceRead=reads+2;
    assert(G_Cod1ScriptRecordVisit(self)==-1&&links==7&&self->r.currentOrigin[0]==28);
    assert(!memcmp(play->record,&replacement,sizeof(replacement))&&!cod1EntityLinkBusy);
    record.firstUpdate=1;
    memcpy(play->record,&record,sizeof(record));finish=1;replaceStop=1;
    assert(G_Cod1ScriptRecordVisit(self)==-1&&stops==2&&links==7&&play->cursor==2);
    assert(!memcmp(play->record,&replacement,sizeof(replacement)));
    assert(!probes);
    replaceRead=replaceStop=finish=0;
    play->deathPlant=1;
    /* A linked model can start deathplant at its script_origin.
     * Trace the world sample. Keep its adjusted local transform
     * when the record reaches its terminal pose. */
    memset(&record,0,sizeof(record));
    assert(C1ASR14_NormalBasis(&record,4,0,start,zero));
    record.firstUpdate=1;
    p->r.currentOrigin[2]=30;
    for(floorMode=0;floorMode<9;++floorMode){
        const int before=links;
        const int ok=floorMode==0||floorMode==2||floorMode==3||floorMode==5;
        float local[12];
        memcpy(local,edge->local,sizeof(local));
        p->r.currentOrigin[0]=154;edge->parent=parent;
        memcpy(play->record,&record,sizeof(record));play->deathPlant=1;
        assert(G_Cod1ScriptRecordVisit(self)==(ok?1:-1));
        assert(links==before+ok&&probes==floorMode+1);
        assert(probeStart[0]==13&&probeStart[2]==55);
        if(ok){
            assert(fabsf(self->r.currentOrigin[2]-(floorMode?37.f:34.5f))<.001f);
            assert(fabsf(edge->local[11]-(self->r.currentOrigin[2]-30))<.001f);
        }else assert(!memcmp(local,edge->local,sizeof(local))&&!memcmp(&record,play->record,sizeof(record)));
    }
    p->r.currentOrigin[0]=154;floorMode=0;finish=1;
    assert(G_Cod1ScriptRecordVisit(self)==1&&!play->clip&&!play->deathPlant&&play->recordLive);
    assert(self->r.currentOrigin[2]==34.5f&&edge->local[11]==4.5f);
    p->r.currentOrigin[2]+=5;
    assert(G_Cod1ScriptRecordVisit(self)==1&&!play->recordLive&&probes==10);
    assert(fabsf(self->r.currentOrigin[2]-39.5f)<.001f);
    probes=finish=0;play->cursor=2;play->clip=4;play->recordLive=1;
    memset(edge,0,sizeof(*edge));
    for(floorMode=0;floorMode<7;++floorMode){
        const int before=links;
        const int ok=floorMode!=1&&floorMode!=4&&floorMode!=6;
        memcpy(play->record,&record,sizeof(record));play->deathPlant=1;
        assert(G_Cod1ScriptRecordVisit(self)==(ok?1:-1));
        assert(links==before+ok&&probes==floorMode+1);
        if(ok)assert(fabsf(self->r.currentOrigin[2]-(floorMode?7.f:4.5f))<.001f);
    }
    floorMode=0;finish=1;
    assert(G_Cod1ScriptRecordVisit(self)==1&&!play->clip&&!play->deathPlant&&play->recordLive);
    assert(G_Cod1ScriptRecordVisit(self)==1&&!play->recordLive&&probes==8);
    /* A timer can wake immediately before the final two axes are
     * visited. Observe the actual motion dispatcher and callback order. */
    for(int test=0;test<9;test++){
        ScriptMotionAxis *axes=scriptMotion[child.slot];
        int before=links;
        motionEvents=replaceMove=gone=finish=0;
        memset(axes,0,2*sizeof(*axes));
        play->cursor=2;play->recordLive=play->deathPlant=1;play->clip=4;
        assert(C1ASR14_NormalBasis(&record,4,0,start,zero));
        record.firstUpdate=test==5;
        memcpy(play->record,&record,sizeof(record));
        for(int i=0;i<2;++i){
            axes[i].owner=child;
            axes[i].phaseCount=1;
            axes[i].trajectory=(trajectory_t){TR_LINEAR_STOP,50,50};
            axes[i].endpoint[i]=i?90.f:42.f;
        }
        if(test==1)axes[1].owner.generation++;
        if(test==2)axes[1].trajectory.trDuration++;
        if(test==3)axes[0].phaseCount=2;
        self->s.pos=axes[0].trajectory;self->s.apos=axes[1].trajectory;
        if(test==4)self->s.apos.trTime--;
        if(test==6)replaceMove=1;
        if(test==7)replaceMove=2;
        if(test==8)play->pending=1;
        int visit=G_Cod1ScriptRecordVisit(self);
        if(!test){
            assert(visit==1&&motionEvents==2&&links==before+3);
            assert(!axes[0].owner.epoch&&!axes[1].owner.epoch);
            assert(play->recordLive&&play->clip==4&&play->deathPlant);
            assert(G_Cod1ScriptRecordVisit(self)==1&&motionEvents==2);
        }else if(test==6){
            assert(visit==2&&gone&&motionEvents==1&&links==before+1);
        }else if(test==7){
            assert(visit==-1&&motionEvents==2&&links==before+2&&play->cursor==3);
        }else{
            assert(visit==-1&&!motionEvents&&links==before);
            assert(axes[0].owner.epoch&&axes[1].owner.epoch);
        }
    }
    puts("PASS paired endpoints, premature, pending, stale axes, event retirement and replacement");
    puts("PASS linked and free deathplant support, missing floor, stale parent, stale playback and terminal release");
    puts("PASS reused launch slots, linked corrections, callback replacements, terminal double publication and live detach");
    return 0;
}
"""


def span(src, start, end):
    return src[src.index(start):src.index(end, src.index(start))]


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--asan", action="store_true")
    args = parser.parse_args()
    links = (GAME / "gsc_host/g_cod1_entity_links.inc").read_text(encoding="utf-8")
    dobj = (GAME / "cod1_dobj.h").read_text(encoding="utf-8")
    host = (GAME / "g_cod1_entity_host.h").read_text(encoding="utf-8")
    entity = (GAME / "gsc_host/g_cod1_entity_host.c").read_text(encoding="utf-8")
    birth = span(entity, "void G_Cod1EntityBorn(", "int G_Cod1ScriptTreeBeforeClear(")
    start = entity.index("static void ScriptMotionRetireAllocation(const GscEntityRef*previous){")
    retire = entity[start:entity.index("\n}", start) + 2]
    motion = (SRC / "gsc_host/g_cod1_yaw_motion.inc").read_text(encoding="utf-8")
    start = motion.index("int G_Cod1ScriptMotionFrame(")
    frame = motion[start:motion.index("\n}", start) + 2]
    data = "\n".join([
        PRE,
        span(dobj, "#define COD1_PLAYBACK_VERSION", "typedef struct {uint32_t node;"),
        span(host, "typedef struct {\n    cod1SpatialActorKey_t", "int G_Cod1ScriptTag("),
        span(links, "typedef struct {GscEntityRef owner,parent;", "/* Owned by"),
        span(links, "static int EntityLinkSame(", "static int EntityLinkOwner("),
        HOST,
        span(links, "static int EntityLinkOwner(", "static int EntityLinkMap("),
        span(links, "static int EntityLinkPlacedModel(", "static int EntityLinkCapable("),
        span(links, "static void EntityLinkPose(", "static int EntityLinkDetachChecked("),
        span(links, "int G_Cod1EntityLinkRunEntity(", "/* Only a bound immediate item"),
        BIRTH,
        retire,
        birth,
        TEST.replace("/* motion frame */", frame),
    ])
    with tempfile.TemporaryDirectory() as work:
        temp = Path(work)
        (temp / "model.c").write_text(data, encoding="utf-8")
        flags = ["/Od", "/Zi", "/fsanitize=address"] if args.asan else ["/O2"]
        subprocess.run(["cl", "/nologo", "/std:c11", "/MT", "/W3", "/I", GAME, "/I", SRC,
                        "/I", SRC / "gsc_host", *flags, "model.c", "/link", "/incremental:no"],
                       cwd=temp, check=True)
        subprocess.run([temp / "model.exe"], cwd=temp, check=True)


if __name__ == "__main__":
    main()
