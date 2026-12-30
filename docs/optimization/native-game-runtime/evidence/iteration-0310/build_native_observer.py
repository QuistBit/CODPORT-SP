"""Build a private GAME overlay with observational native controller markers."""
import importlib.util
from pathlib import Path
import runpy
import sys
import types

ROOT = Path.cwd()
DOCS = ROOT / "docs/optimization/native-game-runtime/evidence"
path = DOCS / "iteration-0309/proposal_sources.py"
spec = importlib.util.spec_from_file_location("e0311_proposal", path)
prior = importlib.util.module_from_spec(spec)
spec.loader.exec_module(prior)
change = prior.change


def all_sources():
    files = prior.all_sources()
    host = "src/game/gsc_host/"
    name = host + "g_cod1_actor_placed_init.inc"
    text = (ROOT / name).read_text(encoding="utf-8")
    files[name] = change(text, " f->popActive=0;f->borrowed=NULL;", """ if(ok&&!f->cancelled){
  const cod1ActorScriptedController_t*m=&cod1Actors[f->lease.actorIndex].scriptedController;
  const C1FaceFrame*clock=cod1FaceFrames+f->lease.actorIndex;
  G_Printf("[E0312 INIT] slot=%u generation=%u lease=%llu task=%llu tick=%d entered=%d selected=%d scripted=%d clock_tick=%d\\n",
   f->lease.entity.slot,f->lease.entity.generation,(unsigned long long)f->lease.serial,
   (unsigned long long)m->initTask,f->now,m->entered,clock->selected,clock->scripted,clock->tick);
 }
 f->popActive=0;f->borrowed=NULL;""")
    name = host + "g_cod1_actor_controller_animation.inc"
    text = (ROOT / name).read_text(encoding="utf-8")
    text = change(text, " if(!ActorControllerPreparedInvoke(o))goto done;", """ if(!ActorControllerPreparedInvoke(o))goto done;
 G_Printf("[E0312 PREPARED] slot=%u generation=%u lease=%llu frame=%llu tick=%d\\n",
  owner.slot,owner.generation,(unsigned long long)o->lease.serial,
  (unsigned long long)o->q.frame_generation,o->now);""")
    files[name] = change(text, "   o->vm_running=1;ok=o->api.run_current(o->api.context)==1;o->vm_running=0;", """   const C1FaceFrame*read=cod1FaceFrames+o->lease.actorIndex;
   G_Printf("[E0312 PARTIAL] slot=%u frame=%llu open=%d done=%d pending=%u next=%u permit=%d\\n",
    owner.slot,(unsigned long long)read->frame,read->open,read->done,read->count,read->nextNote,o->framePermit);
   o->vm_running=1;ok=o->api.run_current(o->api.context)==1;o->vm_running=0;""")
    return files


if __name__ == "__main__":
    if len(sys.argv)>1 and sys.argv[1]=="build-game":
        del sys.argv[1]
        sys.modules["proposal_sources"]=types.SimpleNamespace(ROOT=ROOT,all_sources=all_sources)
        runpy.run_path(str(DOCS / "iteration-0308/build_candidate.py"), run_name="__main__")
    else:
        prior.prior.write_patch(Path(sys.argv[1]), all_sources())
