"""Observe naturally published ASB rows and probe only a genuinely cold one."""
import importlib.util
from pathlib import Path
import runpy
import sys
import types

ROOT=Path.cwd()
DOCS=ROOT/"docs/optimization/native-game-runtime/evidence"
spec=importlib.util.spec_from_file_location("e0318_observer",DOCS/"iteration-0316/source_pose_sources.py")
parent=importlib.util.module_from_spec(spec)
spec.loader.exec_module(parent)
HOST=parent.HOST
LOOK=parent.LOOK
ANIMATION=HOST+"g_cod1_actor_controller_animation.inc"
NATIVE=HOST+"g_cod1_native_thread_frame.inc"
ASB=HOST+"g_cod1_actor_scripted_frame.inc"


def all_sources():
    files=parent.all_sources(True)

    def change(name,before,after):
        old=files.get(name)
        if old is None:
            old=(ROOT/name).read_text(encoding="utf-8")
        files[name]=parent.earlier.previous.change(old,before,after)

    start=files[LOOK].index("int G_Cod1DiagPartialEyeEnabled(void){")
    end=files[LOOK].index("int G_Cod1DiagPartialEyeChild(void);",start)
    files[LOOK]=files[LOOK][:start]+"""int G_Cod1DiagPartialEyeEnabled(void){return trap_Cvar_VariableIntegerValue("g_cod1DiagPartialEye")==5;}
typedef struct {
 unsigned rows,ordinary,general,body,invalid,asb,cold,face1647,asbFace1647;
} C1DiagAsbRoutes;

/* Count the routes actually chosen on ready rows. Hold all storage through
 * the real synchronous call. The candidate must still pass typed GAME/ASB. */
static C1DiagAsbRoutes ActorDiagAsbRows(const C1ControllerAnimationOperation*operation,
 uint64_t generation,GscEntityRef*choice){
 C1DiagAsbRoutes counts={0};
 unsigned i;
 if(choice)memset(choice,0,sizeof(*choice));
 for(i=0;i<COD1_ACTOR_CAPACITY;i++){
  const cod1ActorRecord_t*a=cod1Actors+i;
  const C1GARecord*r=cod1GenericActors+i;
  const C1FaceFrame*frame=cod1FaceFrames+i;
  const C1ActorEyeCache*cache=cod1ActorEyes+i;
  cod1ActorLease_t lease;
  int owned=operation&&operation->lease.actorIndex==i;
  int route;
  if(!ActorGoalLease(&a->owner,&lease)||!ActorScriptedClockSelected(i)||
     !r->used||!r->notify||!r->nodes||a->turretMount.mounted||
     !frame->selected||!frame->scripted||frame->poisoned||frame->count||frame->nextNote||
     (owned?(!frame->open||frame->done):(frame->open||!frame->done))||
     frame->tick!=level.time||r->tick!=level.time||frame->frame!=generation||
     frame->gameFrame!=level.framenum||frame->runtime!=r->runtime||frame->catalog!=r->catalog||
     frame->identity!=r->notify->ownerIdentity||memcmp(&lease,&frame->lease,sizeof(lease))||
     (operation&&operation->q.runtime_identity!=r->runtime))continue;
  ++counts.rows;
  if(r->nodes[1647].currentWeight>0)++counts.face1647;
  route=TrainingJumperAllocation(&a->owner)?ActorJumperSourceTagSelectedRead(r,1):ActorSourcePoseSelectionRead(r,1);
  if(route>0){
   if(ActorOrdinaryClockOwner(r))++counts.ordinary;
   else if(ActorGeneralClockActive(r))++counts.general;
   else ++counts.body;
   continue;
  }
  if(route<0||!ActorFaceFrameClosure(r)){++counts.invalid;continue;}
  ++counts.asb;
  if(r->nodes[1647].currentWeight>0)++counts.asbFace1647;
  if(cache->valid&&cache->tick==level.time&&!memcmp(&cache->lease,&lease,sizeof(lease)))continue;
  if(choice&&(!counts.cold||(counts.asbFace1647==1&&r->nodes[1647].currentWeight>0)))*choice=a->owner;
  ++counts.cold;
 }
 return counts;
}
static void ActorDiagAsbLog(const char*phase,const GscEntityRef*owner,uint64_t generation,
 const C1DiagAsbRoutes*routes,const GscEntityRef*target){
 G_Printf("[E0320 %s] owner=%u frame=%llu tick=%d rows=%u ordinary=%u general=%u body=%u invalid=%u asb=%u cold=%u facial=%u asb_facial=%u target=%u\\n",
  phase,owner?owner->slot:0,(unsigned long long)generation,level.time,
  routes->rows,routes->ordinary,routes->general,routes->body,routes->invalid,
  routes->asb,routes->cold,routes->face1647,routes->asbFace1647,target->slot);
}
void G_Cod1DiagAsbOpen(uint64_t generation){
 static C1DiagAsbRoutes last;
 static uint64_t epoch,lastFrame;
 C1DiagAsbRoutes routes;
 GscEntityRef target;
 if(!G_Cod1DiagPartialEyeEnabled()||!generation||!cod1EntityEpoch||
    (epoch==cod1EntityEpoch&&lastFrame==generation))return;
 lastFrame=generation;
 routes=ActorDiagAsbRows(NULL,generation,&target);
 if(epoch!=cod1EntityEpoch||memcmp(&last,&routes,sizeof(last))){
  ActorDiagAsbLog("OPEN",NULL,generation,&routes,&target);
  last=routes;epoch=cod1EntityEpoch;
 }
}
static void ActorDiagAsbWindow(const GscEntityRef*owner,uint64_t generation){
 if(G_Cod1DiagPartialEyeEnabled()){
  GscEntityRef target;
  const C1DiagAsbRoutes routes=ActorDiagAsbRows(&cod1ControllerAnimation,generation,&target);
  ActorDiagAsbLog("WINDOW",owner,generation,&routes,&target);
 }
}
int G_Cod1DiagPartialEyeTarget(const GscEntityRef*owner,uint64_t generation,GscEntityRef*out){
 static uint64_t probedEpoch;
 const C1ControllerAnimationOperation*operation=&cod1ControllerAnimation;
 C1DiagAsbRoutes routes;
 GscEntityRef target;
 if(!G_Cod1DiagPartialEyeEnabled()||!owner||!out||!operation->readIteration||
    !operation->vm_running||operation->q.frame_generation!=generation||
    !ActorRefEqual(owner,&operation->q.entity)||!ActorControllerAnimationScope(operation)||
    probedEpoch==cod1EntityEpoch)return 0;
 routes=ActorDiagAsbRows(operation,generation,&target);
 if(!target.epoch||!routes.cold)return 0;
 probedEpoch=cod1EntityEpoch;*out=target;
 ActorDiagAsbLog("TARGET",owner,generation,&routes,&target);
 return 1;
}
"""+files[LOOK][end:]

    change(LOOK,"   if(read->sourceRevision)G_Printf(\"[E0318 SOURCE]",
        """   if(read->readIteration&&!read->sourceRevision&&G_Cod1DiagPartialEyeEnabled())
    G_Printf("[E0320 COMMIT] receiver=%u owner=%u frame=%llu tick=%d\\n",
     lease->entity.slot,read->controller.controller.owner.slot,
     (unsigned long long)read->controller.generation,s->cache.tick);
   if(read->sourceRevision)G_Printf("[E0318 SOURCE]""")
    change(LOOK,"static int ActorEyeComplete(",
        """int G_Cod1DiagPartialEyeEnabled(void);
static int ActorEyeComplete(""")
    change(ANIMATION,"static C1ControllerAnimationOperation cod1ControllerAnimation;",
        """static C1ControllerAnimationOperation cod1ControllerAnimation;
static void ActorDiagAsbWindow(const GscEntityRef*,uint64_t);""")
    change(ANIMATION,"   o->readIteration=iterations;\n   o->vm_running=1;",
        """   o->readIteration=iterations;
   o->vm_running=1;
   ActorDiagAsbWindow(&owner,o->q.frame_generation);""")
    change(NATIVE,"static int GscTestNativeFrameAdvance(",
        """void G_Cod1DiagAsbOpen(uint64_t);
static int GscTestNativeFrameAdvance(""")
    change(NATIVE,"   case NATIVE_CURRENT:\n   case NATIVE_EXCLUSIVE:\n    result=GscProfilePhase53(",
        """   case NATIVE_CURRENT:
   case NATIVE_EXCLUSIVE:
    if(gscFrameCursor.nativeStage==NATIVE_CURRENT)G_Cod1DiagAsbOpen(generation);
    result=GscProfilePhase53(""")
    # SAMPLE prints only after the actual ASB projector and both existing fences.
    change(ASB," memcpy(output,weights,sizeof(weights));memcpy(phases,times,sizeof(times));if(facial)memcpy(facial,face,sizeof(face));ok=1;",
        """ if(read&&read->readIteration){
  G_Printf("[E0320 SAMPLE] receiver=%u owner=%u frame=%llu tick=%d facial1647=%d\\n",
   input->slot,read->controller.controller.owner.slot,(unsigned long long)read->controller.generation,now,
   c->tree->nodes[1647].currentWeight>0);
 }
 memcpy(output,weights,sizeof(weights));memcpy(phases,times,sizeof(times));if(facial)memcpy(facial,face,sizeof(face));ok=1;""")
    return files


if __name__=="__main__":
    selected=all_sources()
    if len(sys.argv)>1 and sys.argv[1]=="build":
        del sys.argv[1]
        sys.modules["proposal_sources"]=types.SimpleNamespace(ROOT=ROOT,all_sources=lambda:selected)
        runpy.run_path(str(DOCS/"iteration-0308/build_candidate.py"),run_name="__main__")
    else:
        parent.earlier.previous.previous.initial.prior.prior.prior.write_patch(Path(sys.argv[1]),selected)
