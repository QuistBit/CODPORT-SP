"""Permit the actual returned INIT row through the typed previous-row GetEye path."""
import importlib.util
from pathlib import Path
import runpy
import sys
import types

ROOT=Path.cwd()
DOCS=ROOT/"docs/optimization/native-game-runtime/evidence"
previous=DOCS/"iteration-0310/proposal_sources.py"
spec=importlib.util.spec_from_file_location("e0312_proposal",previous)
prior=importlib.util.module_from_spec(spec)
spec.loader.exec_module(prior)
change=prior.change
POSE="src/game/gsc_host/g_cod1_actor_pose_read.inc"


def all_sources():
    files=prior.all_sources()
    text=files[POSE]
    text=change(text,"static int ActorPoseReadRowAllowed(", """/* A genuine controller INIT can publish its clock before any Step completes.
 * Its row has no frame generation yet. Keep that case distinct from a
 * nonzero, incomplete frame and require the current allocation's INIT owner. */
static int ActorPoseReadInitialClock(const C1GARecord*r,const cod1ActorLease_t*lease,
 const C1FaceFrame*frame){
 const cod1ActorScriptedController_t*m=&cod1Actors[lease->actorIndex].scriptedController;
 return !frame->frame&&!frame->done&&m->initialized&&m->entered&&!m->invalid&&m->initTask&&
  !m->selectionSerial&&!m->currentSource&&m->actorSerial==lease->serial&&
  m->entered_ms==r->tick&&m->runtime==r->runtime&&m->catalog==r->catalog;
}
static int ActorPoseReadRowAllowed(""")
    files[POSE]=change(text," if(spatial&&(!f->scripted||!f->done||!f->frame||f->nextNote))return 0;",
       """ if(spatial&&(!f->scripted||f->nextNote||
    !(f->frame?f->done:ActorPoseReadInitialClock(r,&lease,f))))return 0;""")
    return files


if __name__=="__main__":
    if len(sys.argv)>1 and sys.argv[1]=="build-game":
        del sys.argv[1]
        sys.modules["proposal_sources"]=types.SimpleNamespace(ROOT=ROOT,all_sources=all_sources)
        runpy.run_path(str(DOCS/"iteration-0308/build_candidate.py"),run_name="__main__")
    else:
        prior.prior.prior.write_patch(Path(sys.argv[1]),all_sources())
