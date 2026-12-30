"""Transfer the exact private ActorEye result to the VM completion owner."""
from pathlib import Path
import runpy
import sys
import types

import proposal_sources as initial

ROOT = initial.ROOT
DOCS = initial.DOCS
HOST = "src/game/gsc_host/"
LOOK = HOST + "g_cod1_actor_look_host.inc"
ADAPTER = HOST + "g_cod1_training_turret_host.inc"
HEADER = "src/game/g_cod1_spatial_borrow.h"


def all_sources():
    files = initial.all_sources()
    change = initial.change
    files[HEADER] = change(files[HEADER],
        "int G_Cod1GscSpatialStageCompletion(", """/* Exact synchronous transfer of the live ActorEye completion. */
int G_Cod1ActorEyeOwnsCompletion(GscSpatialComplete,const void*,size_t);
int G_Cod1GscSpatialStageCompletion(""")
    files[LOOK] = change(files[LOOK], "static int ActorEyeSnapshots(", """int G_Cod1ActorEyeOwnsCompletion(GscSpatialComplete complete,const void*payload,size_t bytes){
 const C1ALEyeSnapshot*s=payload;
 return complete==ActorEyeComplete&&s&&bytes==sizeof(*s)&&
  cod1ActorLookOperation.busy&&!cod1ActorLookOperation.cancelled&&
  cod1ActorLookOperation.stage==s&&cod1ActorLookOperation.bytes==bytes&&
  s->lookSerial==cod1ActorLookOperation.serial;
}
static int ActorEyeSnapshots(""")
    files[ADAPTER] = change(files[ADAPTER], """          !G_Cod1GscSpatialControllerRead(q,f,x,&controller))||!payload||!bytes||
    CAR_Overlap(payload,bytes,l,sizeof(*l))||
    !GscTestTurretBuffers(q,sizeof(*q),payload,bytes,NULL,0))return 0;""", """          !G_Cod1GscSpatialControllerRead(q,f,x,&controller))||
    !G_Cod1ActorEyeOwnsCompletion(complete,payload,bytes)||
    CAR_Overlap(payload,bytes,l,sizeof(*l))||CAR_Overlap(payload,bytes,q,sizeof(*q)))return 0;""")
    return files


if __name__ == "__main__":
    if len(sys.argv)>1 and sys.argv[1]=="build-game":
        del sys.argv[1]
        sys.modules["proposal_sources"]=types.SimpleNamespace(ROOT=ROOT,all_sources=all_sources)
        runpy.run_path(str(DOCS/"iteration-0308/build_candidate.py"),run_name="__main__")
    else:
        initial.prior.prior.prior.write_patch(Path(sys.argv[1]), all_sources())
