"""Verify the model-space pose visit with invalidations at every shared boundary."""
import argparse
from pathlib import Path
import subprocess
import tempfile

ROOT = Path(__file__).resolve().parents[2]
FIXTURE = r"""
#include <assert.h>
#include <stdint.h>
#include <stdio.h>
#include <string.h>
typedef struct {int epoch;} GscEntityRef;
typedef struct {union {int index,actorIndex;};GscEntityRef entity;} cod1ActorLease_t;
typedef struct {int gameTime,topology,modelCount,boneCount;} cod1DObjPoseRequest_t;
typedef struct {const cod1DObjPoseRequest_t*borrowed;cod1DObjPoseRequest_t request;} C1PhysicalDObjPose;
typedef struct {int tick,partial,bank,record,identity,frame,gameFrame,shotSelection,shotRevision;} C1MapEyeRead;
typedef struct {
 struct {int tick;} header;
 int frame,gameFrame,identity,scripted,pendingMuzzle;
} C1ActorPoseRead;
typedef struct {int topologySerial,modelCount,boneCount;} Topology;
typedef struct {Topology topology;} Assembly;
typedef struct {Assembly*assembly;} Full;
typedef struct {Full*full;} C1FActorTagResource;
typedef struct {
 int(*current)(void*);
 void*context;
 const C1ActorPoseRead *poseRead;
 int sourcePose,scripted,jumper,now,sourceRevision,treeOwnerIdentity;
 cod1ActorLease_t lease;
 struct {int revision;} genericBefore;
 struct {struct {int present;Topology summary;} dobj;} actorBefore;
} C1FActorTagCall;
typedef struct {float weight;} c1ab14Accumulator_t;
typedef struct {unsigned bones;float matrix[128][16];} c1aw14Pose_t;
static int cod1NativeDObjEnabled,cod1FaceTagBusy;
static C1FActorTagCall *cod1FaceTagOperation,storage;
static C1MapEyeRead clockPose;
static Assembly model;
static Full full={&model};
static C1FActorTagResource resource={&full};
static int stage,refuse,expire,published,acquired,released,previousStage,readFault;
static int step(void){
 ++stage;
 if(stage==expire)clockPose.bank++;
 return stage!=refuse;
}
enum {COD1_ACTOR_CAPACITY=12};
typedef struct {int selectionSerial,revision;} cod1ActorScriptedController_t;
typedef struct {struct {int mounted,currentStack[2];}turretMount;int alive;cod1ActorScriptedController_t scriptedController;} cod1ActorRecord_t;
static cod1ActorRecord_t cod1Actors[COD1_ACTOR_CAPACITY];
static struct {int suppressed;} cod1FaceFrames[COD1_ACTOR_CAPACITY];
static int hitReadFault,hitReads;
static int ActorMapCurrentHitLease(const GscEntityRef*e,cod1ActorLease_t*l){
 if(e->epoch!=9||cod1Actors[11].alive||cod1Actors[11].turretMount.currentStack[0]!=6)return 0;
 ++hitReads;l->index=11;l->entity=*e;
 if(hitReadFault==1)l->entity.epoch++;
 if(hitReads>1){
  if(hitReadFault==2)return 0;
  if(hitReadFault==3)cod1Actors[11].scriptedController.selectionSerial++;
  if(hitReadFault==4)cod1Actors[11].scriptedController.revision++;
  if(hitReadFault==5)cod1FaceFrames[11].suppressed=0;
 }
 return 1;
}
static int ActorMapEyeReadScoped(const cod1ActorLease_t*l,int now,C1MapEyeRead*out,int verify,
 int allowed,const cod1ActorScriptedController_t*shot){
 C1MapEyeRead copy;
 if(!step()||l->index!=11||allowed||!!shot!=!!cod1FaceFrames[11].suppressed)return 0;
 copy=clockPose;
 if(shot){
  if(shot!=&cod1Actors[11].scriptedController||now!=clockPose.tick||clockPose.partial)return 0;
  copy.shotSelection=shot->selectionSerial;copy.shotRevision=shot->revision;
 }
 if(verify)return !memcmp(&copy,out,sizeof(*out));
 *out=copy;
 return 1;
}
static int ActorMapEyeRead(const cod1ActorLease_t*l,int now,C1MapEyeRead*out,int verify){
 return ActorMapEyeReadScoped(l,now,out,verify,0,NULL);
}
static int ActorMapDropCurrent(void*p){return p==&storage;}
static int ActorMapDropTagOwned(const C1FActorTagCall*c,uint64_t*r){
 return c==&storage&&c->context==&storage&&c->sourcePose==3;
}
static int ActorMapEyeTagOwned(const C1FActorTagCall*c,uint64_t*r){return 0;}
static int ActorPhysicalPoseRequestCurrent(const C1PhysicalDObjPose*c){
 return step()&&!memcmp(c->borrowed,&c->request,sizeof(c->request));
}
/* ownership */
static C1FActorTagCall*ActorFaceTagAcquire(const GscEntityRef*a,const char*tag,int now,
 int(*cur)(void*),void*ctx,const C1ActorPoseRead*read){
 assert(!cod1FaceTagBusy&&!cod1FaceTagOperation&&!*tag);
 if(read)storage.poseRead=read;
 if(!step())return NULL;
 storage.context=ctx;storage.current=cur;storage.now=now;
 acquired++;
 return &storage;
}
static void ActorFaceTagRelease(C1FActorTagCall*c){
 assert(c==cod1FaceTagOperation&&cod1FaceTagBusy==9);
 cod1FaceTagOperation=NULL;cod1FaceTagBusy=0;released++;
}
static int ActorFaceTagFence(C1FActorTagCall*c){
 return ActorMapLocalPoseOwned(c)&&c->current(c->context)&&ActorMapLocalPoseOwned(c);
}
static C1FActorTagResource*ActorFaceTagResource(C1FActorTagCall*c){return step()?&resource:NULL;}
static int ActorMapSightPose(C1FActorTagCall*c,C1FActorTagResource*r,c1ab14Accumulator_t*a,unsigned*b){
 if(!step())return 0;
 *b=113;a[0].weight=3.25f;return 1;
}
static int C1AD14_Build(Full*f,c1ab14Accumulator_t*a,unsigned b,c1aw14Pose_t*p){
 if(!step())return 0;
 assert(f==&full);p->bones=b;p->matrix[b-1][12]=a[0].weight;
 return 1;
}
static int trap_Cod1DObjPhysicalPose(const cod1DObjPoseRequest_t*r,const cod1DObjPoseRequest_t*q,const float(*rows)[16]){
 assert(!memcmp(r,q,sizeof(*q))&&rows[q->boneCount-1][12]==3.25f);
 published++;return step();
}
static int cod1GenericEpoch,otherCalls;
static struct {int program;} cod1GenericMapOwner;
static int ActorFacePhysicalPose(C1MapCollisionRead*v,const GscEntityRef*actor){
 assert(!stage&&!published&&!acquired&&v->call->request.gameTime==1500);
 assert(v->lease->index==11&&actor->epoch==9);otherCalls++;
 if(cod1GenericMapOwner.program||cod1GenericEpoch!=actor->epoch)return 0;
 published++;return 1;
}
enum {C1_POSE_DEATH_HIT=4};
static int mode,selected,mountedPhysical;
static int ActorMapMountedPhysical(const cod1ActorLease_t*l){return l&&mountedPhysical&&mode==2;}
static int ActorGoalLease(const GscEntityRef*a,cod1ActorLease_t*l){l->index=11;return mode==0;}
static int ActorMapDeathHitLease(const GscEntityRef*a,cod1ActorLease_t*l){l->index=11;return mode==1;}
static int ActorMapPendingTagLease(const GscEntityRef*a,cod1ActorLease_t*l){l->index=11;return mode==2;}
static int ActorFaceClockSelected(int i){assert(i==11);return selected;}
/* live or dying */
static void checkLifetime(void){
 GscEntityRef actor={9};cod1ActorLease_t lease={0};
 int mount;
 for(mountedPhysical=0;mountedPhysical<=1;mountedPhysical++)
 for(mode=0;mode<4;mode++)for(selected=0;selected<=1;selected++)for(mount=0;mount<=1;mount++){
  cod1Actors[11].turretMount.mounted=mount;
  assert(ActorPhysicalLease(&actor,&lease)==(mode==0||(mode!=3&&selected&&(!mount||(mountedPhysical&&mode==2)))));
 }
 puts("PASS physical lease live, pending death, selected death, stale or mounted");
}
static int ActorPoseReadBeginMode(const GscEntityRef*e,int now,C1ActorPoseRead*out,int pending){
 ++previousStage;
 if(!step()||e->epoch!=9||now!=1500||pending!=(cod1Actors[11].alive?0:cod1Actors[11].turretMount.currentStack[0]==6?C1_POSE_DEATH_HIT:1)||readFault==1)return 0;
 out->header.tick=1450;out->frame=47;out->gameFrame=304;out->identity=92;
 out->scripted=1;out->pendingMuzzle=pending;
 if(readFault==2)out->frame++;
 if(readFault==3)out->gameFrame++;
 if(readFault==4)out->identity++;
 if(readFault==5)out->scripted=0;
 return 1;
}
/* provider */
static void attempt(int fault,int change,int op,int expected){
 cod1DObjPoseRequest_t req={1500,104,4,113};
 C1PhysicalDObjPose call={&req,req};
 GscEntityRef actor={9};
 cod1ActorLease_t lease={11,{9}};
 cod1NativeDObjEnabled=stage=published=acquired=released=0;
 cod1GenericMapOwner.program=1;cod1GenericEpoch=otherCalls=0;
 refuse=fault;expire=change;
 clockPose=(C1MapEyeRead){1500,0,13,91,92,47,304};
 previousStage=readFault=hitReads=0;hitReadFault=op>=32?op-32:0;
 cod1Actors[11].alive=(op!=22&&op<31)||op==38;
 cod1Actors[11].turretMount.currentStack[0]=op>=31?6:2;
 cod1Actors[11].scriptedController=(cod1ActorScriptedController_t){30,323};
 cod1FaceFrames[11].suppressed=op>=32;
 if(op==39)clockPose.tick=1450;
 model.topology=(Topology){104,4,113};
 memset(&storage,0,sizeof(storage));
 storage.scripted=1;storage.lease=lease;storage.genericBefore.revision=91;
 storage.treeOwnerIdentity=92;storage.actorBefore.dobj.present=1;
 storage.actorBefore.dobj.summary=model.topology;
 switch(op){
 case 1:clockPose.partial=1;break;
 case 2:clockPose.tick--;break;
 case 3:storage.actorBefore.dobj.present=0;break;
 case 4:storage.actorBefore.dobj.summary.topologySerial++;break;
 case 5:storage.actorBefore.dobj.summary.modelCount++;break;
 case 6:storage.actorBefore.dobj.summary.boneCount--;break;
 case 7:model.topology.modelCount++;break;
 case 8:model.topology.boneCount++;break;
 case 9:storage.lease.index++;break;
 case 10:storage.genericBefore.revision++;break;
 case 11:storage.treeOwnerIdentity++;break;
 case 12:storage.scripted=0;break;
 case 13:storage.jumper=1;break;
 case 14:storage.poseRead=(const C1ActorPoseRead*)&storage;break;
 case 15:req.gameTime++;break;
 case 16:cod1NativeDObjEnabled=1;break;
 case 17:cod1GenericEpoch=9;break;
 case 18:cod1GenericMapOwner.program=0;break;
 case 19:case 20:cod1GenericEpoch=9;cod1GenericMapOwner.program=0;cod1NativeDObjEnabled=op==20;break;
 case 21:case 22:case 31:clockPose.tick=1450;break;
 case 23:clockPose.tick=1450;clockPose.partial=1;break;
 case 24:clockPose.tick=1550;break;
 case 30:clockPose.frame=0;break; /* published INIT, first advance pending */
  case 25:case 26:case 27:case 28:case 29:clockPose.tick=1450;readFault=op-24;break;
 }
 {
  int result=ActorMapPhysicalPose(&call,&actor,&lease);
  if(result!=expected)fprintf(stderr,"pose op=%d fault=%d change=%d hits=%d step=%d got=%d\n",
                               op,fault,change,hitReads,stage,result);
  assert(result==expected);
 }
 assert(!cod1FaceTagBusy&&!cod1FaceTagOperation&&acquired==released);
 assert(otherCalls==(op>=17&&op<=20));
 if(expected)assert(previousStage==(op==21||op==22||op==31));
 assert(published<=1&&(!expected||published==1)&&(op<=1||op>=19||!published));
}
int main(void){
 checkLifetime();
 storage.current=ActorMapDropCurrent;storage.context=&storage;
 assert(!ActorMapLocalPoseOwned(&storage));
 storage.sourcePose=3;assert(ActorMapLocalPoseOwned(&storage));
 storage.context=NULL;assert(!ActorMapLocalPoseOwned(&storage));
 int count,i;
 for(int t=0;t<4;t++){
  int open=t==3?32:t==2?30:t;
  attempt(0,0,open,1);
  count=stage;
  for(i=1;i<=count;i++)attempt(i,0,open,0);
  for(i=2;i<=count;i++)attempt(0,i,open,0);
 }
 for(i=2;i<=18;i++)attempt(0,0,i,0);
 for(i=19;i<=20;i++)attempt(0,0,i,1);
 for(int index=0;index<3;index++){
  const int prior=index==2?31:21+index;
  attempt(0,0,prior,1);
  int total=stage;
  for(i=1;i<=total;i++)attempt(i,0,prior,0);
  for(i=2;i<=total;i++)attempt(0,i,prior,0);
 }
 for(i=23;i<=29;i++)attempt(0,0,i,0);
 attempt(0,0,32,1);
 assert(hitReads>1&&!previousStage);
 for(i=33;i<=39;i++)attempt(0,0,i,0);
 puts("PASS suppressed collision revalidates the physical owner and death selection at every pose fence");
 printf("PASS physical map pose INIT/open/closed, previous live and pending, %d refusals, %d invalidations and 17 mismatched owners, separate ordinary provider\n",2*count,2*(count-1));
 return 0;
}
"""


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--asan", action="store_true")
    args = parser.parse_args()
    flags = ["/Od", "/Zi", "/fsanitize=address"] if args.asan else ["/O2"]
    source = (ROOT / "src/game/gsc_host/g_cod1_actor_map_sight_pose.inc").read_text(encoding="utf-8")
    a = source.index("static int ActorMapPhysicalPose(")
    code = FIXTURE.replace("/* ownership */", source[source.index("typedef struct {"):source.index("/* This is a local server pose")])
    code = code.replace("/* provider */", source[a:source.index("\n}", a) + 2])
    physical = (ROOT / "src/game/gsc_host/g_cod1_actor_physical_dobj_pose.inc").read_text(encoding="utf-8")
    gate = physical.index("static int ActorPhysicalLease(")
    code = code.replace("/* live or dying */", physical[gate:physical.index("\n}", gate) + 2])
    with tempfile.TemporaryDirectory() as temp:
        path = Path(temp)
        (path / "work.c").write_text(code, encoding="utf-8")
        subprocess.run(["cl", "/nologo", "/std:c11", "/MT", "/W2", "/fp:precise",
                        "/I" + str(ROOT / "src/server"), *flags, "work.c",
                        "/link", "/incremental:no"], cwd=path, check=True)
        subprocess.run([path / "work.exe"], cwd=path, check=True)


if __name__ == "__main__":
    main()
