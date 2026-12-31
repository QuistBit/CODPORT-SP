"""Compare six live map aim operations to their dense GAME counterparts."""
import argparse
from pathlib import Path
import subprocess
import tempfile

ROOT = Path(__file__).resolve().parents[2]

FIXTURE = r"""
#include <assert.h>
#include <stdio.h>
#include <string.h>
#include "cod1_xanim_commands.h"
#include "cod1_actor_aim_weight14.h"
#include "cod1_actor_aim_math14.h"
/* commands */
enum { N=9 };
static c1agt14Definition_t defs[N]={
 {0,2,0},{0,3,1},{0,3,1},{1,0,0},{1,0,0},{1,0,0},{2,0,0},{2,0,0},{2,0,0}
};
static c1agf14Topology_t topology;
static c1anm14Metadata_t notes;
static const c1anm14Metadata_t*metadata[N];
static const unsigned ordinals[6]={5,3,4,8,6,7};
static void test(unsigned seed,const unsigned ordinals[6]){
 c1XAnimTree_t tree={0};
 c1XAnimTxn_t tx={0};
 c1atl14Node_t dense[N]={{0}};
 float eye[3]={100,-7,15},target[3]={260,31,0},w[3];
 unsigned i,n,bad[6];
 target[2]=15.f+((int)seed-512)*.8f;
 assert(C1AAM14_Weights(target,eye,w));
 assert(C1XAnimInit(&tree,defs,&topology)&&C1XAnimStart(&tx,&tree));
 for(i=0;i<N;i++)assert(C1XAnimEnsure(&tx,i,C1XANIM_SERVER,C1XANIM_ZERO_ANCESTORS));
 for(i=0;i<N;i++){
  c1XAnimRow_t*r=C1XAnimEdit(&tx,i);
  c1atl14Node_t*d=dense+i;
  assert(r);
  d->currentWeight=d->goalWeight=i<3?(i?0:1):((seed+i)%5)*.25f;
  d->rate=1;d->phase=d->oldPhase=((seed*i)%16)*.0625f;
  r->server=*d;r->flag.cursor=-1;
  if(i==1||i==2){
   r->flag.descendant=i==1?3:6;
   assert(ActorMapAimAvailable(r,defs,N,i));
  }
 }
 assert(C1XAnimCommit(&tx));
 for(i=0;i<6;i++){
  memcpy(bad,ordinals,sizeof(bad));bad[i]=N;
  assert(C1XAnimStart(&tx,&tree));
  assert(!ActorMapAimStage(&tx,bad,w,metadata)&&!C1XAnimCommit(&tx));
  for(n=0;n<N;n++)assert(!memcmp(&C1XAnimGet(&tree,n)->server,dense+n,sizeof(*dense)));
 }
 assert(C1XAnimStart(&tx,&tree)&&ActorMapAimStage(&tx,ordinals,w,metadata)&&C1XAnimCommit(&tx));
 for(i=0;i<3;i++)assert(C1AGT14_SetAnim(defs,dense,N,ordinals[i],w[i],.1f,1,0));
 for(i=0;i<3;i++)assert(C1AAW14_SetWeight(defs,dense,N,ordinals[i+3],w[i],.1f,1));
 for(i=0;i<N;i++)assert(!memcmp(&C1XAnimGet(&tree,i)->server,dense+i,sizeof(*dense)));
 assert(dense[1].goalWeight==1&&dense[2].goalWeight==0);
 assert(!C1XAnimGet(&tree,1)->flag.descendant&&C1XAnimGet(&tree,2)->flag.descendant==6);
 C1XAnimDestroy(&tree);
}
static void cleared_group(void){
 c1XAnimTree_t tree={0};c1XAnimTxn_t tx={0};
 c1XAnimRow_t*r,copy;
 assert(C1XAnimInit(&tree,defs,&topology)&&C1XAnimStart(&tx,&tree));
 assert(C1XAnimEnsure(&tx,3,C1XANIM_SERVER,C1XANIM_ZERO_ANCESTORS));
 r=C1XAnimEdit(&tx,1);assert(r);
 r->flag.descendant=3;r->flag.token=2;r->flag.cursor=0;
 assert(!ActorMapAimAvailable(r,defs,N,1));
 assert(C1XAC_ClearOne(&tx,1,.1f));
 copy=*C1XAnimRead(&tx,1);
 assert(copy.flag.descendant==3&&ActorMapAimAvailable(&copy,defs,N,1));
 copy.registrationGeneration=1;assert(!ActorMapAimAvailable(&copy,defs,N,1));
 copy.registrationGeneration=0;copy.flag.clientType=1;assert(!ActorMapAimAvailable(&copy,defs,N,1));
 copy.flag.clientType=0;copy.flag.cursor=0;assert(!ActorMapAimAvailable(&copy,defs,N,1));
 copy.flag.cursor=-1;copy.flag.descendant=6;assert(!ActorMapAimAvailable(&copy,defs,N,1));
 copy.flag.descendant=N;assert(!ActorMapAimAvailable(&copy,defs,N,1));
 C1XAnimDiscard(&tx);C1XAnimDestroy(&tree);
}
/* Exercise the production AimAtPos sampler and transaction on both
 * sides of the actor step. External clocks and tag lookups are counted.
 * The sparse tree and six target writes are real. */
#define C1_ACTOR_MAP_AIM 1
#define C1GA_COUNT N
#define cod1GenericDefinitions defs
#define G_Printf(...) ((void)0)
enum {GSC_ACTOR_LOOK_AIM_AT_POS=7,GSC_ACTOR_LOOK_RESULT_FLOAT=9};
typedef struct {int slot;} GscEntityRef;
typedef struct {int ordinal;} GscAnimationLengthRequest;
typedef struct {
 GscEntityRef entity,argument;
 GscAnimationLengthRequest animation[3];char tag[64];
 int method,runtime_identity,catalog_identity,now_ms;
 unsigned scalar_bits[3],vector_bits[3];
} GscActorLookRequest;
typedef struct {int kind;unsigned vector_bits[3];} GscActorLookReply;
typedef struct {int actorIndex,serial;} Lease;
typedef struct {struct {int previousTime;}phase;} C1ActorPoseRead;
typedef struct {
 const GscActorLookRequest*lookNodes;const void*q;
 int(*current)(void*);void*ctx;int now;Lease lease;const C1ActorPoseRead*triggerPose;
} C1ActorMapCommand;
typedef struct {
 Lease lease;int now,mapEye,epoch;struct {int tick;} eye;GscEntityRef entity;const void*source;
 int(*current)(void*);void*ctx;const C1ActorPoseRead*poseRead;C1ActorMapCommand*aimCommand;
} C1ALCall;
static struct {void*readStage,*stage;size_t readBytes,bytes;} cod1ActorLookOperation;
typedef struct {int alive,aimNodesSet,aimNodesRuntime,aimNodesCatalog;unsigned aimNodes154[6];struct {int mounted;}turretMount;} cod1ActorRecord_t;
typedef struct {int id;} gentity_t;
typedef struct {unsigned pending[N];} Notify;
typedef struct {Lease lease;int tick,used,nodes,names,runtime,catalog,revision;Notify*notify;} C1GARecord;
typedef struct {int ordinal;} C1MapClipRead;
typedef struct {c1XAnimTree_t tree;int identity;} Owner;
typedef struct {Owner*owner;C1GARecord*source,*stage;int direct,revision,identity;c1XAnimTxn_t tx;} C1ActorXAnimCommand;
typedef struct {int local[4],*items;unsigned capacity;c1XAnimTxn_t tx;} C1MapSetReview;
static C1GARecord cod1GenericActors[1];
static cod1ActorRecord_t cod1Actors[1];
static gentity_t g_entities[1];
static Owner cod1ActorXAnim[1];
static C1MapSetReview*cod1MapReview;
static struct {int busy;}cod1GenericOperation;
static struct {int integer;}g_debugMove;
static struct {const c1anm14Metadata_t*const*metadata;}cod1LocoResources={metadata};
static int fault,reads,prepares,tags,applied,live,taken;
static int ActorScriptedClockSelected(int i){return i==0;}
static int ActorAimLeaf(unsigned n){return n>=3&&n<N;}
/* map weapon sets */
static int ActorMapClipRead(unsigned n,uint64_t epoch,C1MapClipRead*v){v->ordinal=n;return epoch==4&&n<N;}
static const char*ActorGenericName(C1GARecord*r,unsigned p){return "";}
static int ActorMapTriggerAim(const C1ActorMapCommand*m){return !!m->lookNodes;}
static int G_Cod1ActorReserveSettled(void){return 1;}
static int ActorPoseReadBeginMode(const GscEntityRef*e,int now,C1ActorPoseRead*read,int pending){
 assert(!pending);
 assert(!e->slot&&now==500);reads++;read->phase.previousTime=450;return 1;
}
static int ActorMapTriggerPoseCurrent(const C1ActorMapCommand*m,C1GARecord*r){
 return live&&m->triggerPose->phase.previousTime==r->tick;
}
static int ActorLookScope(C1ALCall*c){return c->now==500;}
static int ActorLookFence(void*p){return ActorLookScope(p);}
static int ActorLookPreparePose(C1ALCall*c){prepares++;return !c->poseRead&&cod1GenericActors->tick==c->now;}
static int ActorLookTagWorld(C1ALCall*c,const char*tag,float eye[3],float angles[3]){
 tags++;assert(!strcmp(tag,"TAG_EYE"));
 assert((c->poseRead?c->poseRead->phase.previousTime:c->now)==cod1GenericActors->tick);
 memset(eye,0,12);eye[2]=15;return fault!=1;
}
static int ActorMapReviewOwner(C1ActorMapCommand*m,C1MapSetReview*a,int last){return !last||fault!=2;}
static int ActorMapReviewRows(C1MapSetReview*a,C1GARecord*r,int last){return !last||fault!=3;}
static int ActorMapPathCommandCurrent(C1ActorMapCommand*m,int take){
 if(taken||(take&&fault==4))return 0;taken+=take;return 1;
}
static void ActorXAnimPublishRows(C1ActorXAnimCommand*edit){assert(edit->direct&&taken==1);applied++;}
static void ActorMapFaceProject(unsigned i){assert(!i&&applied==1);}
static int confirm(void*ctx){
 assert(ctx==cod1GenericActors&&cod1MapReview&&cod1GenericOperation.busy);
 if(fault==5)cod1GenericActors->revision++;
 if(fault==6)live=0;
 return fault!=7;
}
/* production sampler */
static int ActorAimTransaction(C1AimPosition*pos,char*err,size_t cap){
 return ActorMapAimTransaction(pos,err,cap);
}
/* production aim */
static void dispatch(int prior){
 C1ALCall c={0};C1ActorMapCommand m={0};C1ActorPoseRead p={0};
 C1GARecord*r=cod1GenericActors;Notify notes={0};
 GscActorLookRequest q={0};GscActorLookReply reply={0};char error[256]={0};
 c1XAnimTree_t*tree=&cod1ActorXAnim->tree;c1XAnimTxn_t tx={0};uint64_t revision;
 float target[3]={10,0,15};unsigned i;
 assert(C1XAnimInit(tree,defs,&topology)&&C1XAnimStart(&tx,tree));
 for(i=0;i<N;i++){
  assert(C1XAnimEnsure(&tx,i,C1XANIM_SERVER,C1XANIM_ZERO_ANCESTORS));
  C1XAnimEdit(&tx,i)->flag.cursor=-1;
 }
 assert(C1XAnimCommit(&tx));revision=tree->revision;
 reads=prepares=tags=applied=taken=0;live=1;
 *r=(C1GARecord){{0,31},prior?450:500,1,1,1,2,3,7,&notes};
 memcpy(cod1Actors->aimNodes154,ordinals,sizeof(ordinals));
 cod1Actors->alive=1;cod1Actors->aimNodesSet=1;cod1Actors->aimNodesRuntime=q.runtime_identity=2;cod1Actors->aimNodesCatalog=q.catalog_identity=3;
 c.lease=m.lease=r->lease;c.epoch=4;c.eye.tick=r->tick;c.mapEye=2;
 c.aimCommand=&m;c.source=m.lookNodes=&q;q.method=GSC_ACTOR_LOOK_AIM_AT_POS;
 c.now=m.now=q.now_ms=500;c.current=m.current=confirm;c.ctx=m.ctx=r;
 memcpy(q.vector_bits,target,12);
 if(fault==8)notes.pending[ordinals[0]]=1;
 assert(ActorMapAimBindPose(&c,&p));
 assert(ActorAimAtPos(&c,&q,&reply,error,sizeof(error))==!fault);
 assert(reads==prior&&prepares==!prior&&tags==1&&applied==!fault&&taken==!fault);
 assert(!cod1MapReview&&!cod1GenericOperation.busy&&!cod1ActorLookOperation.stage);
 assert(r->tick==(prior?450:500));
 if(fault)assert(error[0]&&!reply.kind&&tree->revision==revision);
 else assert(!error[0]&&tree->revision!=revision&&reply.kind==GSC_ACTOR_LOOK_RESULT_FLOAT&&
             reply.vector_bits[0]==0x3dcccccdu&&C1XAnimGet(tree,ordinals[1])->server.goalWeight==1);
 cod1ActorLookOperation.readStage=NULL;cod1ActorLookOperation.readBytes=0;
 C1XAnimDestroy(tree);
}
int main(void){
 unsigned i,order[N];
 for(i=0;i<N;i++){order[i]=i;metadata[i]=i>=3?&notes:NULL;}
 notes.magic=C1ANM14_MAGIC;notes.count=1;notes.authoredCount=0;notes.frequency=2;
 notes.notes[0].token=1;notes.notes[0].phase=1;strcpy(notes.payload[0],"end");
 assert(C1AGM14_Valid(&notes)&&C1AGF14_Build(defs,N,order,&topology));
 cleared_group();
 for(fault=0;fault<=8;fault++){
  dispatch(1);
  if(fault!=6)dispatch(0);
 }
 puts("PASS 17 AimAtPos calls across both clocks, pending notes, failure atomicity and real target weights");
 for(i=0;i<=1024;i++){
  const unsigned pistol[]={5,3,4,5,6,4};
  test(i,ordinals);
  test(i,pistol);
 }
 puts("PASS 1025 elevations for distinct and shared leaves, 12300 discarded journals, exact dense clocks");
 return 0;
}
"""


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--asan", action="store_true")
    args = parser.parse_args()
    source = (ROOT / "src/game/gsc_host/g_cod1_actor_map_aim.inc").read_text(encoding="utf-8")
    start = source.index("static int ActorMapAimStage(")
    end = source.index("static int ActorMapAimClips(", start)
    native = (ROOT / "src/game/gsc_host/g_cod1_actor_aim_at_pos.inc").read_text(encoding="utf-8")
    fixture = FIXTURE.replace("/* commands */", source[start:end])
    resources = (ROOT / "tools/source-revisions/campaign/src/game/gsc_host/g_cod1_actor_locomotion_resources.inc").read_text(encoding="utf-8")
    fixture = fixture.replace("/* map weapon sets */", resources[resources.index("static int ActorMapAimNodes("):resources.index("static int ActorAimTarget(")])
    scope = native[native.index("typedef struct {"):native.index("static int ActorAimApply(")]
    fixture = fixture.replace("/* production sampler */", scope + source[end:])
    fixture = fixture.replace("/* production aim */", native[native.index("static int ActorAimAtPos("):])
    flags = ["/Od", "/Zi", "/fsanitize=address"] if args.asan else ["/O2"]
    with tempfile.TemporaryDirectory() as temp:
        path = Path(temp)
        (path / "aim.c").write_text(fixture, encoding="utf-8")
        subprocess.run(["cl", "/nologo", "/std:c11", "/MT", "/W3",
                        "/I" + str(ROOT / "src/qcommon"), *flags, "aim.c",
                        "/link", "/incremental:no"], cwd=path, check=True)
        subprocess.run([path / "aim.exe"], cwd=path, check=True)


if __name__ == "__main__":
    main()
