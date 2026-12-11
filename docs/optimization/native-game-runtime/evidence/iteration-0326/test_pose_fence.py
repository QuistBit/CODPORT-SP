"""Exercise the exact FaceTag and Look fence bodies around a controlled callback."""
import importlib.util
import json
from pathlib import Path
import sys

import pose_fence_sources as proposal

ROOT=proposal.ROOT
DOCS=proposal.DOCS
spec=importlib.util.spec_from_file_location("e0326_eye_fixture",DOCS/"iteration-0324/test_eye_hit.py")
base=importlib.util.module_from_spec(spec)
sys.path.insert(0,str(DOCS/"iteration-0324"))
spec.loader.exec_module(base)
base.candidate=proposal
base_source=base.source
GENERICS="src/game/gsc_host/g_cod1_actor_generic_host.inc"

FIXTURE=r'''
#undef malloc
#undef free

static struct {uint64_t revision;} cod1FaceResources={10},cod1ScriptedResources={11};
static C1FActorTagCall *cod1FaceTagOperation;
static uint64_t cod1FaceTagSerial=1;
static int cod1FaceTagExhausted,scriptedReady=1;
static int ActorScriptedClockSelected(unsigned index){return index==0;}
static int ActorFaceReady(uint64_t epoch){return epoch==cod1EntityEpoch;}
static int ActorScriptedReady(uint64_t epoch){return epoch==cod1EntityEpoch&&scriptedReady;}
static int ActorFaceTagJumperCurrent(const C1FActorTagCall*c){return !c->jumper;}
static uint64_t ActorSourceTagRevision(uint64_t epoch){return ActorFaceReady(epoch)?12:0;}
'''

CALLS=r'''
static C1FActorTagCall tagCall;
static C1ALCall lookCall;
static C1ActorPoseRead read,readCopy;
static GscEntityRef receiverCopy;
static GscSpatialNativeRequest expected;
static C1GANotifyState notify;
static c1atl14Node_t nodes[C1GA_COUNT];

static int mutate;
static int current(void *ctx){
 CHECK(ctx==&request);
 ++currentCalls;
 switch(mutate){
 case 1: poseAllowed=0;break;
 case 2: ++cod1FaceResources.revision;break;
 case 3: ((unsigned char*)&g_entities[1])[0]^=1;break;
 case 4: ++request.now_ms;break;
 case 5: cod1ActorLookOperation.readStage=&readCopy;break;
 case 6: tagCall.borrowed=&receiverCopy;break;
 case 7: scriptedReady=0;break;
 case 8: return 0;
 case 9: ++fixtureLease.serial;break;
 case 10: cod1ActorLookOperation.cancelled=1;break;
 }
 return 1;
}

static void setup(void){
 memset(&cod1ActorLookOperation,0,sizeof(cod1ActorLookOperation));
 ActorLookReset();
 level.time=1050;cod1FaceTagSerial=12;cod1FaceResources.revision=10;
 poseAllowed=leaseValid=scriptedReady=1;mutate=0;currentCalls=poseChecks=0;
 memset(&fixtureLease,0,sizeof(fixtureLease));
 fixtureLease.entity.slot=1;fixtureLease.entity.epoch=cod1EntityEpoch;fixtureLease.entity.generation=3;
 fixtureLease.serial=11;
 memset(&request,0,sizeof(request));
 request.kind=GSC_SPATIAL_GET_EYE;request.now_ms=level.time;request.receiver=fixtureLease.entity;expected=request;
 CHECK(ActorLookBegin(&lookCall,&request.receiver,level.time,&request,sizeof(request),&expected,current,&request));
 memset(&read,0,sizeof(read));read.spatial=&request;read.spatialCurrent=current;read.spatialContext=&request;
 read.header.lease=fixtureLease;
 read.identity=41;readCopy=read;receiverCopy=lookCall.entity;
 lookCall.poseRead=&read;
 cod1ActorLookOperation.readStage=&read;cod1ActorLookOperation.readBytes=sizeof(read);
 memset(cod1Actors,0,sizeof(cod1Actors[0]));
 cod1Actors[0].dobj.present=1;
 memset(g_entities+1,0,sizeof(g_entities[1]));
 memset(cod1GenericActors,0,sizeof(cod1GenericActors[0]));
 cod1GenericActors[0].used=1;cod1GenericActors[0].tick=level.time;
 cod1GenericActors[0].nodes=nodes;cod1GenericActors[0].notify=&notify;notify.ownerIdentity=59;
 memset(&tagCall,0,sizeof(tagCall));
 tagCall.actor=fixtureLease.entity;tagCall.lease=fixtureLease;tagCall.borrowed=&lookCall.entity;
 tagCall.now=level.time;tagCall.name="BIP01 HEAD";strcpy(tagCall.copiedName,tagCall.name);
 tagCall.serial=cod1FaceTagSerial;tagCall.faceRevision=cod1FaceResources.revision;tagCall.scriptedRevision=cod1ScriptedResources.revision;
 tagCall.scripted=1;tagCall.actorBefore=cod1Actors[0];tagCall.entityBefore=g_entities[1];
 tagCall.genericBefore=cod1GenericActors[0];tagCall.treeOwnerIdentity=notify.ownerIdentity;
 tagCall.current=ActorLookFence;tagCall.context=&lookCall;tagCall.poseRead=&read;cod1FaceTagOperation=&tagCall;
 currentCalls=poseChecks=0;
}

int main(void){
 unsigned i;
 CHECK(!ActorFaceTagFence(NULL));
 setup();CHECK(ActorFaceTagLookOwnsPose(&tagCall));
 CHECK(ActorFaceTagFence(&tagCall)&&currentCalls==1&&poseChecks==2);
 setup();tagCall.poseRead=&readCopy;
 CHECK(!ActorFaceTagLookOwnsPose(&tagCall)&&ActorFaceTagFence(&tagCall)&&currentCalls==1&&poseChecks==4);
 setup();tagCall.borrowed=&receiverCopy;
 CHECK(!ActorFaceTagLookOwnsPose(&tagCall)&&ActorFaceTagFence(&tagCall)&&currentCalls==1&&poseChecks==4);
 setup();tagCall.current=current;tagCall.context=&request;
 CHECK(!ActorFaceTagLookOwnsPose(&tagCall)&&ActorFaceTagFence(&tagCall)&&currentCalls==1&&poseChecks==2);
 setup();tagCall.poseRead=NULL;lookCall.poseRead=NULL;
 CHECK(!ActorFaceTagLookOwnsPose(&tagCall)&&ActorFaceTagFence(&tagCall)&&currentCalls==1&&poseChecks==2);
 setup();read.spatialContext=&readCopy;
 CHECK(!ActorFaceTagLookOwnsPose(&tagCall));read.spatialContext=&request;
 CHECK(ActorFaceTagLookOwnsPose(&tagCall));
 cod1ActorLookOperation.readBytes--;
 CHECK(!ActorFaceTagLookOwnsPose(&tagCall));
 setup();++tagCall.lease.serial;
 CHECK(!ActorFaceTagLookOwnsPose(&tagCall)&&!ActorFaceTagFence(&tagCall)&&!currentCalls);
 for(i=1;i<=10;i++){
  setup();mutate=(int)i;CHECK(ActorFaceTagLookOwnsPose(&tagCall));
  CHECK(!ActorFaceTagFence(&tagCall)&&currentCalls==1);
 }
 setup();poseAllowed=0;CHECK(!ActorFaceTagFence(&tagCall)&&currentCalls==0&&poseChecks==1);
 setup();scriptedReady=0;CHECK(!ActorFaceTagFence(&tagCall)&&currentCalls==0&&poseChecks==0);
 printf("POSE_FENCE_RESULT shared_checks=2 separate_checks=4 fallback=4 binding_refusals=3 callback_refusals=10 pre_callback_refusals=2\n");
 return 0;
}
'''


def source():
    files=proposal.all_sources()
    common=base_source().split("static int ActorLookPrepareQuery(C1ALCall*",1)[0]
    old=base.function(common,"static int ActorPoseReadAllowed(const C1GARecord*r,")
    assert common.count(old)==1
    common=common.replace(old,r'''static unsigned poseChecks;
static int ActorPoseReadAllowed(const C1GARecord*r,int now,const C1ActorPoseRead*read){
 ++poseChecks;
 return poseAllowed&&r==cod1GenericActors&&now==level.time&&
  (read?(read->identity==41&&read->spatial==&request&&read->header.lease.serial==fixtureLease.serial):r->tick==now);
}
''')
    look=base.function(files[proposal.LOOK],"static int ActorLookOwnsTagPose(")
    tag=files[proposal.TAG]
    a=tag.index("typedef struct {")
    b=tag.index("static uint64_t ActorSourceTagRevision",a)
    layouts=tag[a:b]
    bodies="".join(base.function(tag,"static int "+name+"(") for name in
        ("ActorFaceTagCurrent","ActorFaceTagPoseCurrent","ActorFaceTagLookOwnsPose","ActorFaceTagFence"))
    generic=(ROOT/GENERICS).read_text(encoding="utf-8")
    owner=base.function(generic,"static int ActorGenericReadOwnerCurrent(")
    headers='#include "src/qcommon/cod1_actor_source_pose_profile14.h"\n#include "src/qcommon/cod1_actor_tags14.h"\n'
    return headers+common+look+layouts+FIXTURE+owner+bodies+CALLS


if __name__=="__main__":
    base.source=source
    base.main()
    out=Path(sys.argv[sys.argv.index("--out")+1]).resolve()
    receipt=out/"receipt.json"
    result=json.loads(receipt.read_text(encoding="utf-8"))
    result["scope"]=("Exact x86 FaceTag/Look fence bodies and actor/entity layouts. "
                     "Controlled pose, resource and current inputs.")
    files=proposal.all_sources()
    for key in (proposal.TAG,proposal.POSE):
        path=out/Path(key).name
        path.write_text(files[key],encoding="utf-8",newline="\n")
        result["compiled_inputs"][key]=base.pin(path)
    receipt.write_text(json.dumps(result,indent=2)+"\n",encoding="utf-8",newline="\n")
