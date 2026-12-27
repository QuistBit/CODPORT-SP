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
#include "src/game/gsc_host/g_cod1_actor_tag_matrix584.h"

enum {MAX_GENTITIES=2,COD1_ACTOR_CAPACITY=1,COD1_ACTOR_LEASE_ACTOR=1};
typedef struct {unsigned slot;} GscEntityRef;
typedef struct {unsigned actorIndex,sentientIndex,kind;uint64_t serial;GscEntityRef entity;} cod1ActorLease_t;
typedef struct {uint64_t serial;unsigned nameCount;} Notify;
typedef struct {int used,revision,tick,runtime,catalog;Notify*notify;void*nodes;} C1GARecord;
typedef struct {int selected,open,poisoned,count,nextNote,tick;uint64_t frame;unsigned notes[65];} C1FaceFrame;
@SIGHT_CLOCK@
typedef struct {
    int initialized,entered,invalid,initTask,revision,currentSource,selectionSerial,entered_ms,runtime,catalog;
    uint64_t actorSerial,lastSelectionFrame;
} cod1ActorScriptedController_t;
typedef struct {
    int alive,initialized,dataInitialized,nativeDataInitialized,modelBusy,modelMethodBusy;
    struct {int busy;} spatial,dobj;
    uint64_t serial;
    unsigned sentientIndex;
    struct {uint64_t directInit,directTree,frame;int source;} mapPath;
    cod1ActorScriptedController_t scriptedController;
} cod1ActorRecord_t;
typedef struct {int revision,high,live,capacity;void*rows;} Tree;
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
static int ActorLeaseValid(const cod1ActorLease_t*l){return l->serial==16&&l->entity.slot==1;}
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
} C1FActorTagCall;
static int owner=1,fence=1;
static int ActorSightTagOwned(const C1FActorTagCall*c,uint64_t*rev){return owner;}
static int ActorFaceTagFence(C1FActorTagCall*c){return fence;}
static float control[6];
static int ActorPronePosePacket(const cod1ActorRecord_t*a,int time,float*v){memcpy(v,control,sizeof(control));return time==50;}
@TAG@
typedef Tree c1XAnimTree_t;
static struct {uint64_t program;} cod1GenericMapOwner={7};
static int ActorMapDirectInitOwner(const cod1ActorRecord_t*a,const cod1ActorLease_t*l,uint64_t program){
    return program==7&&a->serial&&l->serial==a->serial;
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
static void prepare(void){
    c1dtModelInput_t in[2];
    int i,j;
    for(i=0;i<2;++i){
        c1mrResource_t*r=model.part+i;
        c1aw14Skeleton_t*s=i?&head:&body;
        s->magic=C1AW14_MAGIC;
        strcpy(r->modelName,i?"face":"frame");strcpy(r->partsName,"parts");
        r->skeleton.rootCount=1;r->skeleton.boneCount=i?2:3;
        for(j=0;j<(int)r->skeleton.boneCount;++j){
            s->bindQ[j][3]=1;r->skeleton.parent[j]=j-1;
        }
        in[i].resource=r;in[i].tagName=model.tag[i];
    }
    strcpy(model.part[0].skeleton.boneName[0],"tag_origin");
    strcpy(model.part[0].skeleton.boneName[1],"neck");
    strcpy(model.part[0].skeleton.boneName[2],"bip01 head");
    strcpy(model.part[1].skeleton.boneName[0],"bip01 head");
    strcpy(model.part[1].skeleton.boneName[1],"marker");
    model.part[0].skeleton.local[1].p[2]=51;
    model.part[0].skeleton.local[2].p[0]=4;
    model.part[0].skeleton.local[2].p[2]=7;
    model.part[1].skeleton.local[1].p[1]=3;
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
    Tree tree={1,2,2,8,&c};
    Notify notify={0};
    c1ast14Node_t nodes[3]={{0,-1,-1,1,0},{9,0,-1,1,0},{2,0,-1,.3f,0}};
    c1ast14Bank_t bank={5};
    c1ab14Accumulator_t out[5],empty[5]={0};
    c1aw14Pose_t pose;
    GscEntityRef ref={1};
    cod1ActorRecord_t*owner=cod1Actors;
    memset(owner,0,sizeof(*owner));owner->serial=16;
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
    m->entered_ms=51;assert(!SAMPLE);m->entered_ms=0;
    c.genericBefore.notify=NULL;assert(!SAMPLE);c.genericBefore.notify=&notify;
#define LOST(x) do{(x)=0;assert(!SAMPLE);(x)=1;}while(0)
    LOST(c.scripted);LOST(c.treeOwnerIdentity);LOST(c.actorBefore.alive);BAD(c.actorBefore.initialized);
    LOST(c.actorBefore.nativeDataInitialized);LOST(c.actorBefore.dataInitialized);
    LOST(m->initialized);LOST(m->entered);LOST(m->revision);LOST(m->initTask);LOST(c.genericBefore.used);
    /* The first ordinary MAIN has selected branches but not its clip.
     * Sample the real component skeleton and duplicate head attachment. */
    m->initTask=c.actorBefore.mapPath.directInit=2717;c.actorBefore.mapPath.directTree=c.treeOwnerIdentity;
    m->lastSelectionFrame=c.actorBefore.mapPath.frame=cod1FaceFrames[0].frame=49;
    c.sourcePose=3;m->selectionSerial=1;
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
    m->currentSource=c.actorBefore.mapPath.source=4;assert(!SAMPLE);
    puts("PASS head and attachment before direct stop/run/walk clips, 49 stale projections rejected");
#undef SAMPLE
#undef BAD
#undef LOST
}
int main(void){
    C1FActorTagCall c={0};
    Tree tree={1};
    c1ab14Accumulator_t channels[128];
    c1aw14Pose_t pose,full;
    float xyz[3],angles[3],matrix[16];
    int i,j;
    unsigned bones=0;
    prepare();leases();firstBranches();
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
    tree.rows=&tree;assert(!readNew(&c,&tree,channels,&bones));tree.rows=NULL;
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
    start_clock = sight.index("typedef struct {\n unsigned char head[offsetof(C1FaceFrame,notes)]")
    end_clock = sight.index("typedef struct {\n C1GARecord graph;", start_clock)
    code = FIXTURE.replace("@SIGHT_CLOCK@", sight[start_clock:end_clock])
    code = code.replace("@OWNER@", sight[start:sight.index("\n}", start) + 2])
    code = code.replace("@TAG@", tag[tag.index("static int ActorFaceInitialSight("):
                                     tag.index("static int ActorFaceTagCurrent(")])
    goal = (LIVE / "g_cod1_actor_goal.inc").read_text(encoding="utf-8")
    code = code.replace("@CLOCK@", goal[goal.index("static int ActorClockLease("):
                                       goal.index("static int ActorGoalLease(")])
    code = code.replace("@BRANCHES@", pose[pose.index("static int ActorMapInitialBranches("):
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
