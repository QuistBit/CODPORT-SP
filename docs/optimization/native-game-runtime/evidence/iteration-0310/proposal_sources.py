"""Propose read-only GetEye admission for a live native partial-step window."""
import importlib.util
from pathlib import Path
import runpy
import sys
import types

ROOT = Path.cwd()
DOCS = ROOT / "docs/optimization/native-game-runtime/evidence"
previous = DOCS / "iteration-0309/proposal_sources.py"
spec = importlib.util.spec_from_file_location("e0311_proposal", previous)
prior = importlib.util.module_from_spec(spec)
spec.loader.exec_module(prior)
change = prior.change
HOST = "src/game/gsc_host/"


def extend_controller(files):
    name = HOST + "g_cod1_actor_controller_animation.inc"
    text = (ROOT / name).read_text(encoding="utf-8")
    text = change(text, " int busy,cancelled,checking,vm_running,now,framePermit;",
                  " int busy,cancelled,checking,vm_running,now,framePermit,readIteration;")
    text = change(text, "static int ActorControllerAnimationCurrent(void*context){",
                  """/* Only the real partial Step/Drain invokes this read window. This check is
 * pure because api.current is unavailable while the issued VM Task runs. */
static int ActorControllerAnimationPoseWindow(const cod1SpatialControllerRead_t*read){
 const C1ControllerAnimationOperation*o=&cod1ControllerAnimation;
 const C1FaceFrame*frame;
 if(!read||!o->readIteration||!o->vm_running||o->checking||o->framePermit||
    read->now!=o->now||read->previousTime!=level.previousTime||read->gameFrame!=level.framenum||
    read->runtime!=o->q.runtime_identity||read->generation!=o->q.frame_generation||
    read->controller.actor_serial!=o->lease.serial||read->controller.catalog_identity!=o->q.catalog_identity||
    !ActorRefEqual(&read->controller.owner,&o->lease.entity)||!ActorControllerAnimationScope(o))return 0;
 frame=cod1FaceFrames+o->lease.actorIndex;
 return frame->selected&&frame->open&&!frame->done&&!frame->count&&!frame->nextNote&&
  frame->gameFrame==read->gameFrame?o->readIteration:0;
}
static int ActorControllerAnimationCurrent(void*context){""")
    files[name] = change(text, "   o->vm_running=1;ok=o->api.run_current(o->api.context)==1;o->vm_running=0;",
                         """   o->readIteration=iterations;
   o->vm_running=1;ok=o->api.run_current(o->api.context)==1;o->vm_running=0;
   o->readIteration=0;""")


def extend_pose(files):
    name = HOST + "g_cod1_actor_pose_read.h"
    text = change(files[name], '#include "../g_cod1_actor_read_phase.h"',
                  '#include "../g_cod1_spatial_borrow.h"')
    text = change(text, " uint64_t faceRevision,scriptedRevision;",
                  """ uint64_t faceRevision,scriptedRevision;
 cod1SpatialControllerRead_t controller;
 int readIteration;""")
    files[name] = change(text, "static int ActorPoseReadAllowed(",
                         """static int ActorControllerAnimationPoseWindow(const cod1SpatialControllerRead_t*);
static int ActorPoseReadAllowed(""")
    name = HOST + "g_cod1_actor_pose_read.inc"
    text = change(files[name], """static int ActorPoseReadResourcesCurrent(const C1ActorPoseRead*read){
 return read->faceRevision==cod1FaceResources.revision&&read->scriptedRevision==cod1ScriptedResources.revision&&
  ActorFaceReady(read->phase.epoch)&&ActorScriptedReady(read->phase.epoch);
}""", """static int ActorPoseReadResourcesCurrent(const C1ActorPoseRead*read){
 uint64_t epoch=read->readIteration?read->header.lease.entity.epoch:read->phase.epoch;
 return read->faceRevision==cod1FaceResources.revision&&read->scriptedRevision==cod1ScriptedResources.revision&&
  ActorFaceReady(epoch)&&ActorScriptedReady(epoch);
}
static int ActorPoseReadClosedRowAllowed(const C1GARecord*r,int now,const C1ActorPoseRead*read){
 const cod1SpatialControllerRead_t*controller=&read->controller;
 const C1FaceFrame*frame;
 cod1ActorLease_t lease;
 if(!read->readIteration||now!=level.time||now!=controller->now||
    ActorControllerAnimationPoseWindow(controller)!=read->readIteration||
    !ActorRefEqual(&controller->controller.owner,&read->header.lease.entity)||
    !ActorGoalLease(&read->header.lease.entity,&lease)||memcmp(&lease,&read->header.lease,sizeof(lease))||
    r!=cod1GenericActors+lease.actorIndex||r->tick!=now||r->runtime!=controller->runtime||
    r->catalog!=controller->controller.catalog_identity||!ActorGenericReadOwnerCurrent(r,&read->header,read->identity)||
    !ActorPoseReadResourcesCurrent(read))return 0;
 frame=cod1FaceFrames+lease.actorIndex;
 return frame->scripted&&frame->frame==read->frame&&frame->gameFrame==read->gameFrame&&
  frame->identity==read->identity&&frame->runtime==r->runtime&&frame->catalog==r->catalog;
}
static int ActorPoseReadPublicationCurrent(const C1GARecord*r,int now,const C1ActorPoseRead*read){
 cod1ActorReadPhase_t phase;
 if(read->readIteration)return ActorPoseReadClosedRowAllowed(r,now,read);
 return G_Cod1GscActorReadPhase(&phase)&&ActorPoseReadResourcesCurrent(read)&&
  ActorPoseReadRowAllowed(r,now,read,&phase,1);
}""")
    text = change(text, " if(!read)return r->tick==now;\n if(read->spatial){",
                  """ if(!read)return r->tick==now;
 if(read->readIteration){
  cod1SpatialControllerRead_t controller;
  return G_Cod1GscSpatialControllerRead(read->spatial,read->spatialCurrent,read->spatialContext,&controller)&&
   !memcmp(&controller,&read->controller,sizeof(controller))&&ActorPoseReadClosedRowAllowed(r,now,read);
 }
 if(read->spatial){""")
    files[name] = text + """static int ActorPoseReadBeginClosed(const GscEntityRef*entity,int now,
 const GscSpatialNativeRequest*spatial,int(*current)(void*),void*context,
 const cod1SpatialControllerRead_t*controller,C1ActorPoseRead*out){
 C1ActorPoseRead read;
 const C1GARecord*r;const C1FaceFrame*frame;
 cod1ActorLease_t lease;
 if(!spatial||!current||!controller||!out||!ActorRefEqual(entity,&spatial->receiver)||
    !ActorRefEqual(entity,&controller->controller.owner)||!ActorGoalLease(entity,&lease))return 0;
 memset(&read,0,sizeof(read));read.readIteration=ActorControllerAnimationPoseWindow(controller);
 if(!read.readIteration)return 0;
 r=cod1GenericActors+lease.actorIndex;frame=cod1FaceFrames+lease.actorIndex;
 if(!r->used||!r->nodes||!r->notify||!r->names)return 0;
 read.controller=*controller;read.header=*r;read.identity=r->notify->ownerIdentity;
 read.frame=frame->frame;read.gameFrame=frame->gameFrame;read.scripted=frame->scripted;
 read.faceRevision=cod1FaceResources.revision;read.scriptedRevision=cod1ScriptedResources.revision;
 read.spatial=spatial;read.spatialCurrent=current;read.spatialContext=context;
 if(!ActorPoseReadClosedRowAllowed(r,now,&read))return 0;
 *out=read;
 return 1;
}
"""


def extend_eye(files):
    name = HOST + "g_cod1_actor_look_host.inc"
    text = change(files[name], """ const GscSpatialNativeRequest*spatial){
 if(!c||!read||!ActorLookScope(c))return 0;""", """ const GscSpatialNativeRequest*spatial){
 cod1SpatialControllerRead_t controller;
 if(!c||!read||!ActorLookScope(c))return 0;
 if(spatial&&G_Cod1GscSpatialControllerRead(spatial,c->current,c->ctx,&controller)&&
    ActorRefEqual(&c->entity,&controller.controller.owner)){
  cod1ActorLookOperation.readStage=read;cod1ActorLookOperation.readBytes=sizeof(*read);
  if(!ActorPoseReadBeginClosed(&c->entity,c->now,spatial,c->current,c->ctx,&controller,read))return 0;
  c->poseRead=read;
  return 1;
 }""")
    text = change(text, " cod1ActorReadPhase_t phase;\n int ok=0;", " int ok=0;")
    files[name] = change(text, """    s->cache.tick==level.time&&G_Cod1GscActorReadPhase(&phase)&&ActorPoseReadResourcesCurrent(read)&&
    ActorPoseReadRowAllowed(cod1GenericActors+lease->actorIndex,s->cache.tick,read,&phase,1)&&""",
                         """    s->cache.tick==level.time&&
    ActorPoseReadPublicationCurrent(cod1GenericActors+lease->actorIndex,s->cache.tick,read)&&""")
    name = HOST + "g_cod1_actor_face_tags.inc"
    text = (ROOT / name).read_text(encoding="utf-8")
    files[name] = change(text, " if(c->sourcePose<0)goto done;",
                         " if(c->sourcePose<0||(read&&read->readIteration&&c->sourcePose))goto done;")
    name = HOST + "g_cod1_training_turret_host.inc"
    files[name] = change(files[name], """ cod1ActorReadPhase_t phase;
 if(!l||!G_Cod1GscSpatialActorReadPhase(q,f,x,l->receipt.vm.runtime_identity,&phase)||!payload||!bytes||""",
                         """ cod1ActorReadPhase_t phase;
 cod1SpatialControllerRead_t controller;
 if(!l||(!G_Cod1GscSpatialActorReadPhase(q,f,x,l->receipt.vm.runtime_identity,&phase)&&
          !G_Cod1GscSpatialControllerRead(q,f,x,&controller))||!payload||!bytes||""")


def all_sources():
    files = prior.all_sources()
    extend_controller(files)
    extend_pose(files)
    extend_eye(files)
    return files


if __name__ == "__main__":
    if len(sys.argv)>1 and sys.argv[1]=="build-game":
        del sys.argv[1]
        sys.modules["proposal_sources"]=types.SimpleNamespace(ROOT=ROOT,all_sources=all_sources)
        runpy.run_path(str(DOCS / "iteration-0308/build_candidate.py"), run_name="__main__")
    else:
        prior.prior.write_patch(Path(sys.argv[1]), all_sources())
