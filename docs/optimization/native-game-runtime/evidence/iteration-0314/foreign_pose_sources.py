"""Propose a read of a different Actor's committed current ASB row."""
from pathlib import Path
import runpy
import sys
import types

ROOT=Path.cwd()
DOCS=ROOT/"docs/optimization/native-game-runtime/evidence"
PREVIOUS=DOCS/"iteration-0311"
sys.path.insert(0,str(PREVIOUS))
import completion_sources as previous

POSE=previous.initial.POSE
LOOK=previous.LOOK
change=previous.initial.change


def all_sources():
    files=previous.all_sources()
    text=files[POSE]
    start=text.index("static int ActorPoseReadClosedRowAllowed(")
    end=text.index("static int ActorPoseReadPublicationCurrent(",start)
    files[POSE]=text[:start]+"""/* The issued controller authorizes this synchronous window. It does not own
 * the target tree when a waiting Task queries a different Actor. */
static int ActorPoseReadClosedTargetAllowed(const C1GARecord*r,int now,const C1ActorPoseRead*read){
 const cod1SpatialControllerRead_t*controller=&read->controller;
 const C1FaceFrame*frame;
 cod1ActorLease_t lease;
 if(!ActorGoalLease(&read->header.lease.entity,&lease)||
    memcmp(&lease,&read->header.lease,sizeof(lease))||r!=cod1GenericActors+lease.actorIndex||
    cod1Actors[lease.actorIndex].turretMount.mounted||r->tick!=now||r->runtime!=controller->runtime||
    !ActorGenericReadOwnerCurrent(r,&read->header,read->identity)||!ActorPoseReadResourcesCurrent(read))return 0;
 frame=cod1FaceFrames+lease.actorIndex;
 if(!frame->selected||!frame->scripted||!read->scripted||frame->poisoned||
    frame->count||frame->nextNote||frame->tick!=now||
    frame->frame!=read->frame||frame->frame!=controller->generation||
    frame->gameFrame!=read->gameFrame||frame->gameFrame!=controller->gameFrame||
    frame->identity!=read->identity||frame->runtime!=r->runtime||frame->catalog!=r->catalog||
    memcmp(&frame->lease,&lease,sizeof(lease)))return 0;
 if(ActorRefEqual(&lease.entity,&controller->controller.owner))
  return frame->open&&!frame->done&&r->catalog==controller->controller.catalog_identity;
 /* Only a committed row of this physical frame is qualified here. A prior
  * row or a second in-progress row needs its own phase contract. */
 return !frame->open&&frame->done;
}
static int ActorPoseReadClosedRowAllowed(const C1GARecord*r,int now,const C1ActorPoseRead*read){
 return read->readIteration&&now==level.time&&now==read->controller.now&&
  ActorControllerAnimationPoseWindow(&read->controller)==read->readIteration&&
  ActorPoseReadClosedTargetAllowed(r,now,read);
}
"""+text[end:]
    files[POSE]=change(files[POSE],
        """ if(!spatial||!current||!controller||!out||!ActorRefEqual(entity,&spatial->receiver)||
    !ActorRefEqual(entity,&controller->controller.owner)||!ActorGoalLease(entity,&lease))return 0;""",
        """ if(!spatial||!current||!controller||!out||!ActorRefEqual(entity,&spatial->receiver)||
    !ActorGoalLease(entity,&lease))return 0;""")
    files[LOOK]=change(files[LOOK],
        """ if(spatial&&G_Cod1GscSpatialControllerRead(spatial,c->current,c->ctx,&controller)&&
    ActorRefEqual(&c->entity,&controller.controller.owner)){""",
        """ if(spatial&&ActorScriptedClockSelected(c->lease.actorIndex)&&
    G_Cod1GscSpatialControllerRead(spatial,c->current,c->ctx,&controller)){""")
    return files


if __name__=="__main__":
    if len(sys.argv)>1 and sys.argv[1]=="build-game":
        del sys.argv[1]
        selected=all_sources()
        sys.modules["proposal_sources"]=types.SimpleNamespace(ROOT=ROOT,all_sources=lambda:selected)
        runpy.run_path(str(DOCS/"iteration-0308/build_candidate.py"),run_name="__main__")
    else:
        previous.initial.prior.prior.prior.write_patch(Path(sys.argv[1]),all_sources())
