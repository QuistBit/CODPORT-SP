"""Use a stationary ASB recipient without retiring an active normal record."""
from pathlib import Path
import runpy
import sys
import types

import observe_asb_overlap as base


def all_sources():
    files=base.all_sources()
    change=base.parent.parent.earlier.previous.change
    session=files[base.SESSION]
    start=session.index('            "prepare(){ self clearanim(%training_guy_practicejump, 0); "')
    end=session.index("\n        if(G_Cod1DiagPartialEyeEnabled()",start)
    files[base.SESSION]=session[:start]+'''            "prepare(){ self clearanim(%training_foley_breathing_loop, 0); }";'''+session[end:]
    look=files[base.LOOK]
    start=look.index("int G_Cod1DiagAsbPreparationCheck(")
    end=look.index("void G_Cod1DiagAsbOpen(",start)
    files[base.LOOK]=look[:start]+"""int G_Cod1DiagAsbPreparationCheck(const GscEntityRef*ref,uint64_t generation,int stage){
 cod1ActorLease_t lease;
 const C1GARecord*r;const C1FaceFrame*frame;const C1ActorEyeCache*cache;
 int route,hit;
 unsigned n,faces=0;
 if(!G_Cod1DiagPartialEyeEnabled()||!ref||!ActorGoalLease(ref,&lease)||
    !ActorScriptedClockSelected(lease.actorIndex))return 0;
 r=cod1GenericActors+lease.actorIndex;frame=cod1FaceFrames+lease.actorIndex;
 cache=cod1ActorEyes+lease.actorIndex;
 if(!r->used||!r->nodes||!r->notify||!MoodyStopped(r)||
    !frame->selected||!frame->scripted||!frame->done||frame->open||frame->poisoned||frame->count||frame->nextNote||
    frame->tick!=level.time||r->tick!=level.time||frame->frame!=generation||
    frame->gameFrame!=level.framenum||frame->runtime!=r->runtime||frame->catalog!=r->catalog||
    frame->identity!=r->notify->ownerIdentity||memcmp(&lease,&frame->lease,sizeof(lease)))return 0;
 route=ActorSourcePoseSelectionRead(r,1);
 hit=cache->valid&&cache->tick==level.time&&!memcmp(&cache->lease,&lease,sizeof(lease));
 for(n=1610;n<=1617;n++)if(ActorFaceLeafIndex(n)>=0&&r->nodes[n].currentWeight>0)++faces;
 G_Printf("[E0321 %s] receiver=%u generation=%u frame=%llu tick=%d path=%d hit=%d idle=%d idle_goal=%d face_leaves=%u\\n",
  stage==0?"PREPARE":stage==1?"COMMANDED":"READY",ref->slot,ref->generation,(unsigned long long)generation,level.time,
  route,hit,r->nodes[889].currentWeight>0,r->nodes[889].goalWeight>0,faces);
 if(stage==1)return !r->nodes[889].goalWeight;
 if(stage==2)return !hit&&route==0&&!r->nodes[889].currentWeight;
 return route==1&&r->nodes[889].currentWeight>0;
}
"""+look[end:]
    native=base.parent.NATIVE
    files[native]=change(files[native],
        ' if(!TrainingJumperRead(&target))return GscTestNativeFrameError(error,cap,"diagnostic needs the live jumper");',
        """ target=gscTestCarbine.moodyRef;
 if(!target.epoch||!G_Cod1EntitySameAllocation(&target))
  return GscTestNativeFrameError(error,cap,"diagnostic needs a live stationary actor");""")
    files[native]=change(files[native],
        "diagnostic needs the current jumper with its real body clock",
        "diagnostic needs the current stationary actor with its real idle clock")
    return files


if __name__=="__main__":
    selected=all_sources()
    if len(sys.argv)>1 and sys.argv[1]=="build":
        del sys.argv[1]
        sys.modules["proposal_sources"]=types.SimpleNamespace(ROOT=base.ROOT,all_sources=lambda:selected)
        runpy.run_path(str(base.DOCS/"iteration-0308/build_candidate.py"),run_name="__main__")
    else:
        base.parent.parent.earlier.previous.previous.initial.prior.prior.prior.write_patch(Path(sys.argv[1]),selected)
