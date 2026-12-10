"""Build the separate SourcePose read proposal or its controlled native observer."""
import importlib.util
from pathlib import Path
import runpy
import sys
import types

ROOT=Path.cwd()
DOCS=ROOT/"docs/optimization/native-game-runtime/evidence"
spec=importlib.util.spec_from_file_location("e0317_observer",DOCS/"iteration-0315/build_partial_child.py")
earlier=importlib.util.module_from_spec(spec)
spec.loader.exec_module(earlier)
HOST="src/game/gsc_host/"
LOOK=HOST+"g_cod1_actor_look_host.inc"
POSE=HOST+"g_cod1_actor_pose_read.inc"
LAYOUT=HOST+"g_cod1_actor_pose_read.h"
SOURCE=HOST+"g_cod1_actor_source_pose.inc"
TAGS=HOST+"g_cod1_actor_source_tags.inc"
FACE=HOST+"g_cod1_actor_face_tags.inc"
BUCKETS="src/game/cod1_gsc/gsc_vm_r237_frame_buckets.inc"
SESSION="src/game/cod1_gsc/gsc_session.c"


def all_sources(observe=False):
    files=earlier.all_sources(True) if observe else earlier.previous.all_sources()

    def change(name,before,after):
        original=files.get(name)
        if original is None:
            original=(ROOT/name).read_text(encoding="utf-8")
        files[name]=earlier.previous.change(original,before,after)

    change(LAYOUT," uint64_t faceRevision,scriptedRevision;",
        """ uint64_t faceRevision,scriptedRevision;
 /* Populated only by GetEye for a closed SourcePose borrow. */
 uint64_t sourceRevision,sourceCatalog,nativeRevision;
 int sourceNative;""")
    change(LAYOUT,"static int ActorPoseReadAllowed(",
        """static uint64_t ActorSourceTagRevision(uint64_t);
static int ActorSourcePoseSelectionRead(const C1GARecord*,int);
static int ActorPoseReadAllowed(""")
    change(POSE,"static int ActorPoseReadClosedRowAllowed(",
        """static int ActorPoseReadSourceCurrent(const C1GARecord*r,const C1ActorPoseRead*read){
 return read->sourceRevision&&read->sourceCatalog&&read->sourceCatalog==cod1GenericReceipt&&
  read->sourceRevision==ActorSourceTagRevision(read->header.lease.entity.epoch)&&
  read->sourceNative==cod1NativeAnimEnabled&&
  (!read->sourceNative||(read->nativeRevision&&read->nativeRevision==ActorXAnimReadRevision(r)));
}
static int ActorPoseReadClosedRowAllowed(""")
    change(POSE,"  ActorPoseReadClosedTargetAllowed(r,now,read);",
        """  ActorPoseReadClosedTargetAllowed(r,now,read)&&
  (!read->sourceRevision||ActorPoseReadSourceCurrent(r,read));""")
    change(LOOK,"  if(!ActorPoseReadBeginClosed(&c->entity,c->now,spatial,c->current,c->ctx,&controller,read))return 0;\n  c->poseRead=read;",
        """  if(!ActorPoseReadBeginClosed(&c->entity,c->now,spatial,c->current,c->ctx,&controller,read))return 0;
  if(spatial->kind==GSC_SPATIAL_GET_EYE&&!TrainingJumperAllocation(&c->entity)){
   const C1GARecord*r=cod1GenericActors+c->lease.actorIndex;
   const int source=ActorSourcePoseSelectionRead(r,1);
   if(source<0)return 0;
   if(source){
    read->sourceRevision=ActorSourceTagRevision(c->epoch);read->sourceCatalog=cod1GenericReceipt;
    read->sourceNative=cod1NativeAnimEnabled;read->nativeRevision=ActorXAnimReadRevision(r);
    if(!ActorPoseReadSourceCurrent(r,read))return 0;
   }
  }
  c->poseRead=read;""")
    change(SOURCE,
        "static int ActorSourcePoseCollect(const C1GARecord *record,c1asp14Packet_t *packet,c1asp14Decoded_t *decoded) {",
        """static int ActorSourcePoseCollectRead(const C1GARecord *record,c1asp14Packet_t *packet,
 c1asp14Decoded_t *decoded,int sealed) {""")
    change(SOURCE,"  checkedEpoch=cod1GenericEpoch;checkedReceipt=cod1GenericReceipt;",
        "  if(!sealed){checkedEpoch=cod1GenericEpoch;checkedReceipt=cod1GenericReceipt;}")
    change(SOURCE," owner=ActorXAnimAcquire(record);",
        """ if(sealed){
  C1ActorXAnimView view;
  return ActorXAnimClosureView(record,NULL,&view)&&C1XAnimCollectPose(view.tree,packet,decoded);
 }
 owner=ActorXAnimAcquire(record);""")
    change(SOURCE,"static int ActorSourcePoseSample(",
        """static int ActorSourcePoseCollect(const C1GARecord*record,c1asp14Packet_t*packet,c1asp14Decoded_t*decoded){
 return ActorSourcePoseCollectRead(record,packet,decoded,0);
}
static int ActorSourcePoseSample(""")
    change(SOURCE,"static int ActorSourcePoseSelection(const C1GARecord*r){",
        "static int ActorSourcePoseSelectionRead(const C1GARecord*r,int sealed){")
    change(SOURCE,"    !ActorSourcePoseCollect(r,&p,NULL))return -1;",
        "    !ActorSourcePoseCollectRead(r,&p,NULL,sealed))return -1;")
    change(SOURCE,"/* The owned original run tree",
        """static int ActorSourcePoseSelection(const C1GARecord*r){
 return ActorSourcePoseSelectionRead(r,0);
}

/* The owned original run tree""")
    change(FACE,"static int ActorJumperSourceTagSelected(const C1GARecord*r){",
        "static int ActorJumperSourceTagSelectedRead(const C1GARecord*r,int sealed){")
    change(FACE," return ActorSourcePoseSelection(r);\n}",
        """ return ActorSourcePoseSelectionRead(r,sealed);
}
static int ActorJumperSourceTagSelected(const C1GARecord*r){
 return ActorJumperSourceTagSelectedRead(r,0);
}""")
    change(FACE," slot->epoch=c->actor.epoch;slot->composition=c->actorBefore.modelComposition;slot->full=c->stageFull;c->stageFull=NULL;",
        """ slot->epoch=c->actor.epoch;slot->composition=c->actorBefore.modelComposition;slot->full=c->stageFull;
 if(c->poseRead&&c->poseRead->sourceRevision)return slot;
 c->stageFull=NULL;""")
    change(FACE," C1ActorXAnim *tree=ActorXAnimAcquire(&c->genericBefore);",
        """ const c1XAnimTree_t *tree=NULL;
 c1DObjBones_t scratch;
 const int sealed=c->poseRead&&c->poseRead->sourceRevision;
 if(sealed){
  C1ActorXAnimView view;
  if(ActorXAnimClosureView(cod1GenericActors+c->lease.actorIndex,NULL,&view))tree=view.tree;
 }else{
  C1ActorXAnim *owner=ActorXAnimAcquire(&c->genericBefore);
  if(owner)tree=&owner->tree;
 }""")
    change(FACE," if(!tree || !tree->tree.serverPoseRevision)return 0;",
        " if(!tree || !tree->serverPoseRevision)return 0;")
    change(FACE," key.pose=tree->tree.serverPoseRevision;",
        " key.pose=tree->serverPoseRevision;")
    change(FACE," cache=ActorServerBonesFor(c->lease.actorIndex,r->full,&key);",
        """ if(sealed){
  /* The borrowed row must survive a failed final callback unchanged. */
  scratch.revision=0;
  if(!C1DObjBonesReset(&scratch,r->full,1))return 0;
  cache=&scratch;
 }else cache=ActorServerBonesFor(c->lease.actorIndex,r->full,&key);""")
    change(FACE," c->sourcePose=c->scripted?(c->jumper?ActorJumperSourceTagSelected(&c->genericBefore):ActorSourcePoseSelection(&c->genericBefore)):0;\n if(c->sourcePose<0||(read&&read->readIteration&&c->sourcePose))goto done;",
        """ if(read&&read->readIteration){
  const C1GARecord*r=cod1GenericActors+c->lease.actorIndex;
  if(!ActorPoseReadAllowed(r,now,read))goto done;
  if(c->scripted)c->sourcePose=c->jumper?ActorJumperSourceTagSelectedRead(r,1):ActorSourcePoseSelectionRead(r,1);
  if(c->sourcePose>0&&(!read->sourceRevision||c->jumper))goto done;
  if(read->sourceRevision&&c->sourcePose!=1)goto done;
 }else c->sourcePose=c->scripted?(c->jumper?ActorJumperSourceTagSelected(&c->genericBefore):ActorSourcePoseSelection(&c->genericBefore)):0;
 if(c->sourcePose<0)goto done;""")
    change(TAGS," c1asp14Packet_t packet;c1asp14Decoded_t decoded;c1ast14Bank_t bank;unsigned i;",
        """ c1asp14Packet_t packet;c1asp14Decoded_t decoded;c1ast14Bank_t bank;unsigned i;
 const int sealed=c&&c->poseRead&&c->poseRead->sourceRevision;""")
    change(TAGS,"    !ActorSourcePoseCollect(&c->genericBefore,&packet,&decoded))return 0;",
        """    !ActorSourcePoseCollectRead(sealed?cod1GenericActors+c->lease.actorIndex:&c->genericBefore,
     &packet,&decoded,sealed))return 0;""")
    change(TAGS," if(r->sourceRevision!=c->sourceRevision){",
        " if(!sealed&&r->sourceRevision!=c->sourceRevision){")
    change(TAGS,"  if(!r->sourceMapped[id]){unsigned char map[128]={0};if(!C1AD14_Map(r->full,clip,map)||!ActorFaceTagFence(c))return 0;memcpy(r->sourceMap[id],map,128);r->sourceMapped[id]=1;}\n  bank.clip[i]=clip;memcpy(bank.map[i],r->sourceMap[id],128);",
        """  bank.clip[i]=clip;
  if(r->sourceRevision==c->sourceRevision&&r->sourceMapped[id])memcpy(bank.map[i],r->sourceMap[id],128);
  else{
   if(!C1AD14_Map(r->full,clip,bank.map[i])||!ActorFaceTagFence(c))return 0;
   if(!sealed){memcpy(r->sourceMap[id],bank.map[i],128);r->sourceMapped[id]=1;}
  }""")
    if observe:
        change(SESSION,"source = self geteye(); chosen = target geteye(); return chosen;",
            "source = self geteye(); chosen = target geteye(); again = target geteye(); return again;")
        change(LOOK,"  route=TrainingJumperAllocation(&a->owner)?ActorJumperSourceTagSelected(r):ActorSourcePoseSelection(r);\n  if(route!=0){if(route>0)++source;else ++invalid;continue;}\n  ++asb;",
            """  route=TrainingJumperAllocation(&a->owner)?ActorJumperSourceTagSelectedRead(r,1):ActorSourcePoseSelectionRead(r,1);
  if(route>0)++source;
  else if(route==0)++asb;
  else ++invalid;
  if(route!=1||TrainingJumperAllocation(&a->owner)||
     !ActorSourceTagRevision(a->owner.epoch)||(cod1NativeAnimEnabled&&!ActorXAnimReadRevision(r)))continue;""")
        change(LOOK,"(unsigned long long)read->controller.generation,s->cache.tick);\n   ok=1;",
            """(unsigned long long)read->controller.generation,s->cache.tick);
   if(read->sourceRevision)G_Printf("[E0318 SOURCE] receiver=%u owner=%u tick=%d resource=%llu sparse=%d\\n",
    lease->entity.slot,read->controller.controller.owner.slot,s->cache.tick,
    (unsigned long long)read->sourceRevision,read->sourceNative);
   ok=1;""")
        change(LOOK,"const int path=TrainingJumperAllocation(&c.entity)?ActorJumperSourceTagSelected(r):ActorSourcePoseSelection(r);",
            "const int path=TrainingJumperAllocation(&c.entity)?ActorJumperSourceTagSelectedRead(r,1):ActorSourcePoseSelectionRead(r,1);")
    return files


if __name__=="__main__":
    if len(sys.argv)>1 and sys.argv[1] in ("build","build-observer"):
        selected=all_sources(sys.argv.pop(1)=="build-observer")
        sys.modules["proposal_sources"]=types.SimpleNamespace(ROOT=ROOT,all_sources=lambda:selected)
        runpy.run_path(str(DOCS/"iteration-0308/build_candidate.py"),run_name="__main__")
    else:
        selected=all_sources(len(sys.argv)>2 and sys.argv[2]=="observer")
        earlier.previous.previous.initial.prior.prior.prior.write_patch(Path(sys.argv[1]),selected)
