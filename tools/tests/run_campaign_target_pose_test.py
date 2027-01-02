"""Check samples before INIT and before the first MAIN clip with real bone code."""
from pathlib import Path
import argparse
import subprocess
import tempfile

ROOT = Path(__file__).resolve().parents[2]
HOST = ROOT / "src/game/gsc_host"
LIVE = ROOT / "tools/source-revisions/campaign/src/game/gsc_host"
FIXTURE = r"""
#include <assert.h>
#include <stdio.h>
#include <stdint.h>
#include <string.h>
#include "src/qcommon/cod1_exact_bytes_r242.h"
#include "src/qcommon/cod1_actor_prone_pose_apply14.h"
#include "src/qcommon/cod1_actor_sparse_tree14.h"
#include "src/qcommon/cod1_xanim_instance.h"
#include "src/game/bg_cod1_actor_look14.h"
enum {C1GA_COUNT=12};
static c1agt14Definition_t cod1GenericDefinitions[C1GA_COUNT];
#include "src/game/gsc_host/g_cod1_actor_tag_matrix584.h"
#include "src/game/cod1_gsc/gsc_map_ordinary_source.h"

enum {MAX_GENTITIES=2,COD1_ACTOR_CAPACITY=1,COD1_ACTOR_LEASE_ACTOR=1};
typedef struct {unsigned slot,generation;uint64_t epoch;} GscEntityRef;
typedef struct {unsigned actorIndex,sentientIndex,kind;uint64_t serial;GscEntityRef entity;} cod1ActorLease_t;
typedef struct {uint64_t serial;unsigned nameCount;} Notify;
typedef struct {int used,revision,tick,runtime,catalog;Notify*notify;c1atl14Node_t*nodes;uint32_t lookCells[16];} C1GARecord;
typedef struct {int selected,open,poisoned,count,nextNote,tick;uint64_t frame;unsigned notes[65];} C1FaceFrame;
@SIGHT_CLOCK@
typedef struct {
    int initialized,entered,invalid,initTask,revision,currentSource,selectionSerial,entered_ms,runtime,catalog;
    int nativeClass268,lastCategory258;
    uint64_t actorSerial,lastSelectionFrame;
} cod1ActorScriptedController_t;
typedef struct {
    int alive,initialized,dataInitialized,nativeDataInitialized,modelBusy,modelMethodBusy;
    struct {int busy,present;} spatial,dobj;
    uint64_t serial;
    unsigned sentientIndex;
    struct {uint64_t directInit,directTree,frame,goal;int source,kind,category;} mapPath;
    struct {uint64_t operation,program,serial,runtime,catalog;} spawnCompletion;
    struct {uint64_t receipt;int active;} combat;
    struct {uint64_t assignment;} goal;
    struct {struct {int cell0120,cell025c;}allocation;unsigned char pathWords[0x384];} defaults;
    int positionPostinit,targetAttempted,dynamicTargetApplied,placedTargetApplied,pathPlanning;
    uint64_t goalGraphReceipt,pathGraphReceipt;
    GscEntityRef owner;
    cod1ActorScriptedController_t scriptedController;
} cod1ActorRecord_t;
typedef c1XAnimTree_t Tree;
typedef struct {
    int importChecked,importedRevision,commandBaseValid,closureBaseValid;
    uint64_t identity;
    Tree tree;
} C1ActorXAnim;
typedef struct {
    const void*initial;
    cod1ActorLease_t observer;
    C1GARecord graph;
    C1SightClock clock;
    C1SightNotes notes;
    uint64_t identity;
    Tree tree;
} C1ActorSight;
static cod1ActorRecord_t cod1Actors[1];
static int cod1ActorByEntity[2]={0,1};
static int ActorLeaseValid(const cod1ActorLease_t*l){
    return l->serial==16&&l->entity.slot==1&&
        !memcmp(&l->entity,&cod1Actors[0].owner,sizeof(l->entity));
}
static int G_Cod1EntitySameAllocation(const GscEntityRef*ref){return ref->slot==1;}
static int ActorDeathLifetime(const cod1ActorRecord_t*a){return 0;}
@CLOCK@
static C1GARecord cod1GenericActors[1];
static C1FaceFrame cod1FaceFrames[1];
static C1ActorXAnim cod1ActorXAnim[1];
static struct {struct {int record,tree;}projection[1];}cod1MapTrees;
static const void*cod1TargetScan;
static const Tree*ActorMapTreeForLease(const cod1ActorLease_t*l){
    return l->serial==42?&cod1ActorXAnim[0].tree:NULL;
}
static int ActorGenericReadOwnerCurrent(const C1GARecord*r,const C1GARecord*h,uint64_t id){
    return !memcmp(r,h,sizeof(*r))&&!id&&!r->nodes;
}
@OWNER@
typedef struct {
    C1GARecord genericBefore;
    int scripted,poseRead,treeOwnerIdentity,sourcePose;
    cod1ActorRecord_t actorBefore;
    cod1ActorLease_t lease;
    int now,jumper;
    int (*current)(void*);
} C1FActorTagCall;
static int owner=1,fence=1;
static int ActorSightTagOwned(const C1FActorTagCall*c,uint64_t*rev){return owner;}
static int ActorFaceTagFence(C1FActorTagCall*c){return fence;}
static float control[6];
static int ActorPronePosePacket(const cod1ActorRecord_t*a,int time,float*v){memcpy(v,control,sizeof(control));return time==50;}
@TAG@

static struct {uint64_t program,epoch;} cod1GenericMapOwner={7,31};
static int ActorRefEqual(const GscEntityRef*a,const GscEntityRef*b){
    return a->slot==b->slot&&a->epoch==b->epoch&&a->generation==b->generation;
}
static int FreshBootstrapTarget(const cod1ActorLease_t*l){return 0;}
static int ActorMapCoverQueued(const cod1ActorRecord_t*a){return 0;}
static int ActorMapCoverOverlay(const cod1ActorRecord_t*a,int overlay){return 0;}
static int ActorLookFence(void*p){assert(0);return 0;}
static unsigned C1PFWord(const unsigned char*p,unsigned off){
    unsigned v;memcpy(&v,p+off,sizeof(v));return v;
}
static short C1PFShort(const unsigned char*p,unsigned off){
    short v;memcpy(&v,p+off,sizeof(v));return v;
}
@INIT_OWNER@
@COMBAT@
static int beforeFirstDeath,directDeath,dropOwned;
static int ActorMapDeathSource(const cod1ActorRecord_t*a){return directDeath;}
static int ActorMapDropTagOwned(const C1FActorTagCall*c,uint64_t*bind){return dropOwned&&!bind;}
static int ActorMapInitDeath(const cod1ActorLease_t*l,const cod1ActorRecord_t*a){
 return beforeFirstDeath&&!a->alive&&l->serial==a->scriptedController.actorSerial&&
        !a->scriptedController.currentSource&&!a->scriptedController.selectionSerial;
}
@BRANCHES@
static c1aw14Skeleton_t body,head;
static c1at14Resource_t model;
static c1ad14Resource_t assembly;
typedef struct {c1ad14Resource_t *full;} C1FActorTagResource;
static int readNew(C1FActorTagCall*c,const Tree*tree,c1ab14Accumulator_t*out,unsigned*bones){
    C1FActorTagResource resources={&assembly},*r=&resources;
    struct {unsigned bones;}bank={model.topology.boneCount};
    float controller[6];
@BRANCH@
    return 0;
}
static void prepare(int weapon){
    c1dtModelInput_t in[2];
    int i,j;
    memset(&model,0,sizeof(model));memset(&assembly,0,sizeof(assembly));
    memset(&body,0,sizeof(body));memset(&head,0,sizeof(head));
    for(i=0;i<2;++i){
        c1mrResource_t*r=model.part+i;
        c1aw14Skeleton_t*s=i?&head:&body;
        s->magic=C1AW14_MAGIC;
        strcpy(r->modelName,i?(weapon?"rifle":"face"):"frame");strcpy(r->partsName,"parts");
        r->skeleton.rootCount=1;r->skeleton.boneCount=i?2:3;
        for(j=0;j<(int)r->skeleton.boneCount;++j){
            s->bindQ[j][3]=1;r->skeleton.parent[j]=j-1;
        }
        in[i].resource=r;in[i].tagName=model.tag[i];
    }
    strcpy(model.part[0].skeleton.boneName[0],"tag_origin");
    strcpy(model.part[0].skeleton.boneName[1],"neck");
    strcpy(model.part[0].skeleton.boneName[2],weapon?"tag_weapon":"bip01 head");
    strcpy(model.part[1].skeleton.boneName[0],weapon?"tag_weapon":"bip01 head");
    strcpy(model.part[1].skeleton.boneName[1],weapon?"tag_flash":"marker");
    model.part[0].skeleton.local[1].p[2]=51;
    model.part[0].skeleton.local[2].p[0]=4;
    model.part[0].skeleton.local[2].p[2]=7;
    model.part[1].skeleton.local[1].p[0]=weapon?31.0f:0.0f;
    model.part[1].skeleton.local[1].p[1]=weapon?0.0f:3.0f;
    body.source=model.part[0].skeleton;head.source=model.part[1].skeleton;
    assert(C1DT_Build(in,2,&model.topology)==C1DT_OK);
    model.count=2;model.body=&body;
    assembly.raw[0]=&body;assembly.raw[1]=&head;assembly.assembly=&model;
    assert(model.topology.boneCount==5&&model.topology.bones[3].duplicateBone==2);
}
static void sight_clocks(void){
    C1FaceFrame f={0};
    C1SightClock c;
    C1SightNotes stored;
    unsigned rejected=0;
    unsigned char area[352];
    for(unsigned offset=0;offset<32;offset++){
        for(unsigned n=0;n<=300;n++){
            memset(area,1,sizeof(area));memset(area+offset,0,n);
            assert(ActorSightZeroBytes(area+offset,n));
            if(n){
                area[offset+n-1]=0x80;
                assert(!ActorSightZeroBytes(area+offset,n));++rejected;
            }
        }
    }
    for(unsigned phase=0;phase<6;phase++){
        f.tick=17+phase;
        f.notes[0]=phase==1;
        f.notes[64]=phase==3;
        f.notes[5]=phase==5;
        ActorSightClockStore(&c,&stored,&f);
        assert(c.full==(phase&1)&&ActorSightClockTick(&c)==f.tick);
        assert(ActorSightClockSame(&f,&c,&stored));
        for(unsigned i=0;i<sizeof(f);i++){
            unsigned char*p=(unsigned char*)&f+i;
            *p^=0x40;assert(!ActorSightClockSame(&f,&c,&stored));*p^=0x40;++rejected;
        }
        for(unsigned i=0;i<sizeof(c);i++){
            unsigned char*p=(unsigned char*)&c+i;
            *p^=1;assert(!ActorSightClockSame(&f,&c,&stored));*p^=1;++rejected;
        }
        if(c.full)for(unsigned i=0;i<sizeof(stored.bytes);i++){
            stored.bytes[i]^=1;assert(!ActorSightClockSame(&f,&c,&stored));stored.bytes[i]^=1;++rejected;
        }
        assert(ActorSightClockSame(&f,&c,&stored));
    }
    printf("PASS %u live and captured sight clock mutations, empty and retained notes\n",rejected);
}
static void leases(void){
    sight_clocks();
    C1ActorSight o={0};
    o.initial=cod1TargetScan=&model;
    o.observer.serial=42;cod1Actors[0].scriptedController.actorSerial=42;
    cod1Actors[0].scriptedController.initialized=1;
    o.tree.revision=cod1ActorXAnim[0].tree.revision=1;
    assert(ActorTargetPoseCurrent(&o));
#define CHANGE(x) do{(x)++;assert(!ActorTargetPoseCurrent(&o));(x)--;}while(0)
    CHANGE(cod1Actors[0].scriptedController.entered);
    CHANGE(cod1Actors[0].scriptedController.initTask);
    CHANGE(cod1Actors[0].scriptedController.actorSerial);
    CHANGE(cod1Actors[0].scriptedController.invalid);
    CHANGE(cod1FaceFrames[0].selected);
    CHANGE(cod1FaceFrames[0].nextNote);
    CHANGE(cod1GenericActors[0].used);
    CHANGE(cod1GenericActors[0].revision);
    CHANGE(cod1MapTrees.projection[0].record);
    CHANGE(cod1MapTrees.projection[0].tree);
    CHANGE(cod1ActorXAnim[0].tree.revision);
    CHANGE(cod1ActorXAnim[0].tree.high);
    CHANGE(cod1ActorXAnim[0].tree.live);
    CHANGE(cod1ActorXAnim[0].identity);
    CHANGE(o.identity);CHANGE(o.observer.serial);
    o.initial=NULL;assert(!ActorTargetPoseCurrent(&o));
}
static void firstBranches(void){
    C1FActorTagCall c={0};
    cod1ActorScriptedController_t*m=&c.actorBefore.scriptedController;
    Tree tree={0};tree.revision=1;tree.high=tree.live=2;tree.capacity=8;
    Notify notify={0};
    c1ast14Node_t nodes[3]={{0,-1,-1,1,0},{9,0,-1,1,0},{2,0,-1,.3f,0}};
    c1ast14Bank_t bank={5};
    c1ab14Accumulator_t out[5],empty[5]={0};
    c1aw14Pose_t pose;
    GscEntityRef ref={1,9,31};
    cod1ActorRecord_t*owner=cod1Actors;
    memset(owner,0,sizeof(*owner));owner->serial=16;owner->owner=ref;
    owner->alive=owner->nativeDataInitialized=owner->dataInitialized=1;
    owner->initialized=1;assert(!ActorClockLease(&ref,&c.lease));
    owner->initialized=0;assert(ActorClockLease(&ref,&c.lease));
    c.scripted=c.treeOwnerIdentity=1;c.actorBefore=*owner;
    c.now=c.genericBefore.tick=50;
    c.genericBefore.notify=&notify;c.genericBefore.used=1;
    m->actorSerial=c.lease.serial;
    m->initialized=m->entered=m->revision=1;m->initTask=2717;
    m->runtime=c.genericBefore.runtime=2;m->catalog=c.genericBefore.catalog=3;
#define SAMPLE ActorMapInitialBranches(&c,&tree,&bank,nodes,2,out)
    memset(out,0x55,sizeof(out));assert(SAMPLE&&!memcmp(out,empty,sizeof(out)));
    assert(C1APP14_Apply(&assembly,control,out,5)&&C1AD14_Build(&assembly,out,5,&pose));
    assert(pose.matrix[2][12]==4&&pose.matrix[2][14]==58&&!memcmp(pose.matrix[2],pose.matrix[3],64));
    tree.live=3;memset(out,0x55,sizeof(out));
    assert(ActorMapInitialBranches(&c,&tree,&bank,nodes,3,out)&&!memcmp(out,empty,sizeof(out)));
    tree.live=2;
#define BAD(x) do{(x)++;assert(!SAMPLE);(x)--;}while(0)
    BAD(c.jumper);BAD(c.lease.serial);BAD(m->invalid);BAD(m->selectionSerial);BAD(m->currentSource);
    BAD(m->runtime);BAD(m->catalog);BAD(c.genericBefore.tick);BAD(notify.serial);BAD(notify.nameCount);
    BAD(tree.live);BAD(bank.count);BAD(nodes[1].leaf);BAD(nodes[0].leaf);
    /* Both configured side leaves have local weight one. Neither
     * contributes while its branch is closed. */
    {
        c1XAnimRow_t rows[9]={0};uint16_t slots[C1GA_COUNT]={0};
        c1atl14Node_t projection[C1GA_COUNT]={0};
        c1al14State_t look={0};
        look.ready=1;look.nodes[0]=9;look.nodes[1]=3;look.nodes[2]=6;look.stamp=50;
        memcpy(c.genericBefore.lookCells,&look,sizeof(look));
        tree.count=C1GA_COUNT;tree.defs=cod1GenericDefinitions;
        tree.rows=rows;tree.slots=slots;tree.live=tree.high=6;
        c.genericBefore.nodes=projection;
        for(unsigned j=0;j<6;++j){
            unsigned ord=((unsigned[]){0,9,3,4,6,7})[j];
            slots[ord]=rows[j+1].slot=j+1;rows[j+1].generation=1;rows[j+1].ordinal=ord;
            if(ord==3||ord==6)cod1GenericDefinitions[ord].children=1;
            else projection[ord].currentWeight=rows[j+1].server.currentWeight=1;
            if(ord==4||ord==7)cod1GenericDefinitions[ord].parent=ord-1;
        }
        assert(SAMPLE&&!memcmp(out,empty,sizeof(out)));
        --tree.high;assert(!SAMPLE);++tree.high;
        BAD(tree.live);BAD(rows[4].registrationGeneration);BAD(rows[4].slot);
        BAD(rows[4].ordinal);BAD(rows[5].server.currentWeight);BAD(c.genericBefore.lookCells[13]);
        BAD(cod1GenericDefinitions[4].parent);BAD(cod1GenericDefinitions[7].children);
        rows[3].server.currentWeight=projection[3].currentWeight=1;assert(!SAMPLE);
        tree.rows=NULL;tree.slots=NULL;tree.live=tree.high=2;c.genericBefore.nodes=NULL;
        memset(c.genericBefore.lookCells,0,sizeof(c.genericBefore.lookCells));
    }
    m->entered_ms=51;assert(!SAMPLE);m->entered_ms=0;
    c.genericBefore.notify=NULL;assert(!SAMPLE);c.genericBefore.notify=&notify;
#define LOST(x) do{(x)=0;assert(!SAMPLE);(x)=1;}while(0)
    LOST(c.scripted);LOST(c.treeOwnerIdentity);LOST(c.actorBefore.alive);BAD(c.actorBefore.initialized);
    c.actorBefore.alive=0;beforeFirstDeath=1;
    assert(SAMPLE);BAD(m->selectionSerial);BAD(m->currentSource);BAD(c.lease.serial);BAD(notify.serial);
    beforeFirstDeath=0;assert(!SAMPLE);c.actorBefore.alive=1;
    LOST(c.actorBefore.nativeDataInitialized);LOST(c.actorBefore.dataInitialized);
    LOST(m->initialized);LOST(m->entered);LOST(m->revision);LOST(m->initTask);LOST(c.genericBefore.used);
    /* The first ordinary MAIN has selected branches but not its clip.
     * Sample the real component skeleton and duplicate head attachment. */
    m->initTask=c.actorBefore.mapPath.directInit=2717;c.actorBefore.mapPath.directTree=c.treeOwnerIdentity;
    m->lastSelectionFrame=c.actorBefore.mapPath.frame=cod1FaceFrames[0].frame=49;
    c.sourcePose=3;m->selectionSerial=1;
    c.actorBefore.owner=ref;
    c.actorBefore.positionPostinit=c.actorBefore.targetAttempted=c.actorBefore.dynamicTargetApplied=1;
    c.actorBefore.spawnCompletion.operation=1;
    c.actorBefore.spawnCompletion.program=cod1GenericMapOwner.program;
    c.actorBefore.spawnCompletion.serial=c.lease.serial;
    c.actorBefore.spawnCompletion.runtime=m->runtime;c.actorBefore.spawnCompletion.catalog=m->catalog;
    for(int source=1;source<=3;++source){
        m->currentSource=c.actorBefore.mapPath.source=source;
        memset(out,0x55,sizeof(out));assert(SAMPLE&&!memcmp(out,empty,sizeof(out)));
        assert(C1APP14_Apply(&assembly,control,out,5)&&C1AD14_Build(&assembly,out,5,&pose));
        assert(pose.matrix[2][12]==4&&pose.matrix[2][14]==58&&!memcmp(pose.matrix[2],pose.matrix[3],64));
        BAD(c.sourcePose);BAD(m->selectionSerial);BAD(m->currentSource);BAD(c.actorBefore.mapPath.directInit);
        BAD(c.actorBefore.mapPath.directTree);BAD(c.actorBefore.mapPath.frame);BAD(cod1FaceFrames[0].frame);
        BAD(m->lastSelectionFrame);BAD(c.actorBefore.serial);BAD(cod1GenericMapOwner.program);BAD(c.now);
        BAD(nodes[1].leaf);BAD(bank.count);BAD(tree.live);BAD(notify.serial);BAD(notify.nameCount);
    }
    m->currentSource=c.actorBefore.mapPath.source=GSC_MAP_DEATH;
    c.actorBefore.alive=0;directDeath=dropOwned=1;assert(SAMPLE);
    BAD(c.actorBefore.alive);BAD(c.actorBefore.mapPath.directTree);BAD(m->selectionSerial);
    directDeath=0;assert(!SAMPLE);directDeath=1;dropOwned=0;assert(!SAMPLE);
    directDeath=0;c.actorBefore.alive=1;
    m->currentSource=c.actorBefore.mapPath.source=4;assert(!SAMPLE);
    puts("PASS head and attachment before direct stop/run/walk clips, 49 stale projections rejected");
    /* The first muzzle query belongs to the same committed tree. A
     * synthetic second component is melded at tag_weapon. Resolve its
     * actual tag and compare the tag transform with full placement. */
    {
        float origin[3]={-640,-400,.125f},angles[3]={0},matrix[16];
        c1aw14Pose_t placed;
        cod1ActorRecord_t*a=&c.actorBefore;
        int tag,refused=0;
        prepare(1);
        tree.live=3;
        c.current=ActorLookFence;
        m->currentSource=a->mapPath.source=GSC_MAP_COMBAT;
        m->lastCategory258=a->mapPath.category=a->defaults.allocation.cell025c=4;
        a->defaults.allocation.cell0120=3;
        a->mapPath.goal=a->goal.assignment=1;
        a->combat.receipt=a->goalGraphReceipt=9;
        a->combat.active=a->dobj.present=1;
#define FLASH ActorMapInitialBranches(&c,&tree,&bank,nodes,3,out)
        memset(out,0x55,sizeof(out));assert(FLASH&&!memcmp(out,empty,sizeof(out)));
        assert(C1APP14_Apply(&assembly,control,out,5)&&C1AD14_Build(&assembly,out,5,&pose));
        tag=C1AT14_Find(&model,"tag_flash");assert(tag==4);
        assert(C1AT14_Find(&model,"tag_missing")==-1);
        assert(pose.matrix[tag][12]==35&&pose.matrix[tag][14]==58);
        for(int j=0;j<4;j++){
            angles[1]=(float)(j*67);
            assert(C1AW14_Place(&pose,origin,angles,&placed));
            assert(C1AW584_TagMatrix(&pose,origin,angles,(unsigned)tag,matrix));
            assert(!memcmp(matrix,placed.matrix[tag],64));
        }
#define STALE(x) do{(x)++;assert(!FLASH);(x)--;++refused;}while(0)
        STALE(m->selectionSerial);STALE(m->currentSource);STALE(m->lastSelectionFrame);
        STALE(a->mapPath.source);STALE(a->mapPath.directInit);STALE(a->mapPath.directTree);
        STALE(a->mapPath.frame);STALE(cod1FaceFrames[0].frame);STALE(c.treeOwnerIdentity);
        STALE(m->initTask);STALE(c.lease.serial);STALE(c.lease.entity.generation);
        STALE(a->owner.epoch);STALE(a->owner.slot);STALE(a->serial);STALE(a->dobj.busy);
        STALE(cod1Actors[0].owner.generation);STALE(cod1Actors[0].owner.epoch);
        STALE(a->spawnCompletion.program);STALE(a->spawnCompletion.serial);STALE(cod1GenericMapOwner.program);
        STALE(a->spawnCompletion.runtime);STALE(a->spawnCompletion.catalog);
        STALE(a->mapPath.goal);STALE(a->combat.receipt);STALE(a->pathGraphReceipt);
        STALE(a->pathPlanning);STALE(a->mapPath.kind);STALE(m->nativeClass268);
        STALE(a->mapPath.category);STALE(m->lastCategory258);STALE(a->defaults.allocation.cell025c);
        STALE(a->defaults.allocation.cell0120);STALE(a->defaults.pathWords[0x380]);
        STALE(c.now);STALE(c.sourcePose);STALE(c.genericBefore.tick);
        STALE(notify.serial);STALE(notify.nameCount);STALE(bank.count);
        STALE(tree.live);STALE(nodes[2].leaf);STALE(nodes[0].leaf);
        a->dynamicTargetApplied=0;assert(!FLASH);a->dynamicTargetApplied=1;
        a->spawnCompletion.operation=0;assert(!FLASH);a->spawnCompletion.operation=1;
        c.current=NULL;assert(!FLASH);c.current=ActorLookFence;
        a->dobj.present=0;assert(!FLASH);a->dobj.present=1;
        a->combat.active=0;assert(!FLASH);a->combat.active=1;
        a->mapPath.kind=m->nativeClass268=1;assert(!FLASH);
        a->mapPath.kind=m->nativeClass268=0;
        a->mapPath.category=m->lastCategory258=a->defaults.allocation.cell025c=3;assert(!FLASH);
        a->mapPath.category=m->lastCategory258=a->defaults.allocation.cell025c=4;
        for(int i=4;i<=GSC_MAP_PAIN;++i)if(i!=GSC_MAP_COMBAT){
            a->mapPath.source=m->currentSource=i;assert(!FLASH);
        }
        m->currentSource=a->mapPath.source=GSC_MAP_COMBAT;
        assert(FLASH);
        printf("PASS first combat tag_flash, four transforms, %d changed fields and unmatched roots\n",refused);
        prepare(0);
#undef FLASH
#undef STALE
    }
#undef SAMPLE
#undef BAD
#undef LOST
}
int main(void){
    C1FActorTagCall c={0};
    Tree tree={0};tree.revision=1;
    c1ab14Accumulator_t channels[128];
    c1aw14Pose_t pose,full;
    float xyz[3],angles[3],matrix[16];
    int i,j;
    unsigned bones=0;
    prepare(0);leases();firstBranches();
    c.now=50;c.sourcePose=2;
    assert(C1AT14_Find(&model,"BIP01 HEAD")==2);
    for(j=0;j<2;++j){
        if(j){control[0]=control[4]=1;control[5]=12;}
        memset(channels,0x55,sizeof(channels));
        assert(readNew(&c,&tree,channels,&bones)&&bones==5);
        assert(C1AD14_Build(&assembly,channels,bones,&pose));
        assert(pose.matrix[2][12]==4&&pose.matrix[2][14]==58+12*j);
        assert(!memcmp(pose.matrix[2],pose.matrix[3],64));
        assert(pose.matrix[4][13]==3&&pose.matrix[4][14]==58+12*j);
        for(i=0;i<2048;++i){
            xyz[0]=(float)(i*2-3000);xyz[1]=(float)(i*3+100);xyz[2]=i*.0625f;
            angles[0]=(float)(i%37-18);angles[1]=(float)(i%360);angles[2]=(float)(i%17-8);
            assert(C1AW14_Place(&pose,xyz,angles,&full));
            assert(C1AW584_TagMatrix(&pose,xyz,angles,2,matrix));
            assert(!memcmp(matrix,full.matrix[2],64));
        }
    }
#define REJECT(x) do{(x)++;assert(!readNew(&c,&tree,channels,&bones));(x)--;}while(0)
    REJECT(c.genericBefore.used);REJECT(c.poseRead);REJECT(c.treeOwnerIdentity);
    REJECT(c.scripted);REJECT(c.sourcePose);REJECT(c.now);REJECT(tree.high);
    REJECT(tree.capacity);REJECT(tree.live);
    tree.rows=(c1XAnimRow_t*)&tree;assert(!readNew(&c,&tree,channels,&bones));tree.rows=NULL;
    owner=0;assert(!readNew(&c,&tree,channels,&bones));owner=1;
    fence=0;assert(!readNew(&c,&tree,channels,&bones));
    puts("PASS 4096 world head matrices, root control, duplicate attachment, native clock, first branches and retired-owner checks");
}
"""


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--asan", action="store_true")
    args = parser.parse_args()
    flags = ["/Od", "/Zi", "/fsanitize=address"] if args.asan else ["/O2"]
    sight = (HOST / "g_cod1_actor_spawn_sight.inc").read_text(encoding="utf-8")
    tag = (LIVE / "g_cod1_actor_face_tags.inc").read_text(encoding="utf-8")
    pose = (HOST / "g_cod1_actor_map_sight_pose.inc").read_text(encoding="utf-8")
    start = sight.index("static int ActorTargetPoseCurrent(")
    start_clock = sight.index("typedef struct C1SightClock {")
    end_clock = sight.index("typedef struct {\n C1GARecord graph;", start_clock)
    code = FIXTURE.replace("@SIGHT_CLOCK@", sight[start_clock:end_clock])
    code = code.replace("@OWNER@", sight[start:sight.index("\n}", start) + 2])
    code = code.replace("@TAG@", tag[tag.index("static int ActorFaceInitialSight("):
                                     tag.index("static int ActorFaceTagCurrent(")])
    goal = (LIVE / "g_cod1_actor_goal.inc").read_text(encoding="utf-8")
    code = code.replace("@CLOCK@", goal[goal.index("static int ActorClockLease("):
                                       goal.index("static int ActorGoalLease(")])
    selector = (LIVE / "g_cod1_actor_locomotion_select.inc").read_text(encoding="utf-8")
    for marker, name in (("@INIT_OWNER@", "ActorMapDirectInitOwner"),
                         ("@COMBAT@", "ActorMapCombatStationary")):
        start = selector.index("static int " + name + "(")
        code = code.replace(marker, selector[start:selector.index("\n}", start) + 2])
    code = code.replace("@BRANCHES@", pose[pose.index("static int ActorMapDormantLook("):
                                           pose.index("static int ActorMapSightPose(")])
    code = code.replace("@BRANCH@", pose[pose.index(" if(!c->genericBefore.used){"):
                                         pose.index(" /* The immutable definitions")])
    with tempfile.TemporaryDirectory() as output:
        path = Path(output)
        (path / "initial.c").write_text(code, encoding="utf-8")
        subprocess.run(["cl", "/nologo", "/std:c11", "/MT", "/W2", "/fp:precise", *flags, "/I", ROOT,
                        "initial.c", "/link", "/incremental:no"], check=True, cwd=path)
        subprocess.run([path / "initial.exe"], check=True, cwd=path)


if __name__ == "__main__":
    main()
