"""Observe a staged cold ASB GetEye across the final receiver callback."""
import importlib.util
from pathlib import Path
import runpy
import sys
import types

ROOT=Path.cwd()
DOCS=ROOT/"docs/optimization/native-game-runtime/evidence"
spec=importlib.util.spec_from_file_location("e0321_early",DOCS/"iteration-0319/observe_asb_early.py")
early=importlib.util.module_from_spec(spec)
spec.loader.exec_module(early)
LOOK=early.parent.LOOK
ENTITY=early.parent.HOST+"g_cod1_entity_host.c"
SPATIAL=early.VM+"gsc_vm_spatial_natives.inc"


def all_sources():
    files=early.all_sources()

    def change(name,before,after):
        old=files.get(name)
        if old is None:
            old=(ROOT/name).read_text(encoding="utf-8")
        files[name]=early.parent.parent.earlier.previous.change(old,before,after)

    change(LOOK,'int G_Cod1DiagPartialEyeEnabled(void){return trap_Cvar_VariableIntegerValue("g_cod1DiagPartialEye")==7;}',
        '''int G_Cod1DiagPartialEyeEnabled(void){
 const int mode=trap_Cvar_VariableIntegerValue("g_cod1DiagPartialEye");
 return mode==8||mode==9;
}''')
    change(LOOK,"static int ActorEyeComplete(",
        r'''/* The one diagnostic change runs after genuine ASB sampling and staging,
 * during the installed validator for the same final VM GetEye. */
static struct {
 cod1ActorLease_t target;
 C1ActorEyeCache before;
 uint64_t serial,generation,scriptedRevision;
 int now,mode,active,fired;
} cod1AsbLate;

static void ActorAsbLateArm(const C1ALEyeSnapshot*s){
 const C1ActorPoseRead*read=&s->read;
 const cod1ActorLease_t*lease=&s->cache.lease;
 const int mode=trap_Cvar_VariableIntegerValue("g_cod1DiagPartialEye");
 if((mode!=8&&mode!=9)||cod1AsbLate.mode||!read->readIteration||read->sourceRevision||
    s->observeOnly||ActorRefEqual(&lease->entity,&read->controller.controller.owner))return;
 cod1AsbLate.mode=mode;cod1AsbLate.target=*lease;
 cod1AsbLate.before=cod1ActorEyes[lease->actorIndex];
 cod1AsbLate.now=s->cache.tick;cod1AsbLate.serial=s->lookSerial;
 cod1AsbLate.generation=read->controller.generation;cod1AsbLate.scriptedRevision=read->scriptedRevision;
 G_Printf("[E0322 STAGED] mode=%d receiver=%u owner=%u frame=%llu tick=%d cache_valid=%d scripted_revision=%llu\n",
  mode,lease->entity.slot,read->controller.controller.owner.slot,(unsigned long long)cod1AsbLate.generation,
  cod1AsbLate.now,cod1AsbLate.before.valid,(unsigned long long)cod1AsbLate.scriptedRevision);
}
int G_Cod1DiagAsbFinishBegin(const GscEntityRef*ref){
 if(!ref||!cod1AsbLate.mode||cod1AsbLate.fired||cod1AsbLate.active||
    cod1AsbLate.now!=level.time||cod1AsbLate.serial!=cod1ActorLookOperation.serial||
    !ActorRefEqual(&cod1AsbLate.target.entity,ref)||!ActorLeaseValid(&cod1AsbLate.target)||
    !cod1ControllerAnimation.readIteration||!cod1ControllerAnimation.vm_running||
    cod1ControllerAnimation.q.frame_generation!=cod1AsbLate.generation)return 0;
 cod1AsbLate.active=1;return 1;
}
void G_Cod1DiagAsbFinishEnd(void){cod1AsbLate.active=0;}
static void ActorAsbLateValidate(const GscEntityRef*ref){
 const cod1ActorLease_t*lease=&cod1AsbLate.target;
 const C1FaceFrame*frame=cod1FaceFrames+lease->actorIndex;
 uint64_t before;
 int mode=cod1AsbLate.mode;
 if(!cod1AsbLate.active||cod1AsbLate.fired||!ref||!ActorRefEqual(ref,&lease->entity)||
    !ActorLeaseValid(lease)||!G_Cod1EntitySameAllocation(ref))return;
 before=cod1ScriptedResources.revision;
 if(before!=cod1AsbLate.scriptedRevision||!ActorScriptedReady(ref->epoch)||
    !frame->selected||!frame->scripted||!frame->done||frame->open||
    frame->frame!=cod1AsbLate.generation||frame->tick!=cod1AsbLate.now)return;
 cod1AsbLate.fired=1;
 if(mode==8)ActorFaceFrameRetire(lease->actorIndex,ref);
 else ActorScriptedReset();
 G_Printf("[E0322 VALIDATOR] mode=%d receiver=%u lease_current=%d ref_current=%d row_current=%d face_ready=%d scripted_ready=%d bank_before=%llu bank_after=%llu\n",
  mode,ref->slot,ActorLeaseValid(lease),G_Cod1EntitySameAllocation(ref),frame->selected&&frame->done,
  ActorFaceReady(ref->epoch),ActorScriptedReady(ref->epoch),(unsigned long long)before,
  (unsigned long long)cod1ScriptedResources.revision);
}
static int ActorEyeComplete(''')
    change(LOOK,' if(s->observeOnly)G_Printf("[E0317 INSPECT_FINAL]',
        r''' if(cod1AsbLate.fired&&s->lookSerial==cod1AsbLate.serial&&ActorRefEqual(&lease->entity,&cod1AsbLate.target.entity)){
  const C1ActorEyeCache*cache=cod1ActorEyes+lease->actorIndex;
  G_Printf("[E0322 COMPLETE] mode=%d receiver=%u reply=%d accepted=%d cache_preserved=%d current_cache=%d window=%d\n",
   cod1AsbLate.mode,lease->entity.slot,reply!=NULL,ok,
   !memcmp(cache,&cod1AsbLate.before,sizeof(*cache)),
   cache->valid&&cache->tick==s->cache.tick&&ActorRefEqual(&cache->lease.entity,&lease->entity),
   ActorControllerAnimationPoseWindow(&read->controller));
 }
 if(s->observeOnly)G_Printf("[E0317 INSPECT_FINAL]''')
    change(LOOK,"   if(!G_Cod1GscSpatialStageCompletion(input,current,ctx,ActorEyeComplete,s,sizeof(*s)))goto done;\n   s=NULL;",
        """   if(!G_Cod1GscSpatialStageCompletion(input,current,ctx,ActorEyeComplete,s,sizeof(*s)))goto done;
   ActorAsbLateArm(s);
   s=NULL;""")
    change(ENTITY,"static int EntityValidate( void *user, const GscEntityRef *ref ) {\n    (void)user;",
        """static void ActorAsbLateValidate(const GscEntityRef*);
static int EntityValidate( void *user, const GscEntityRef *ref ) {
    (void)user;
    ActorAsbLateValidate(ref);""")
    change(SPATIAL,"static int spatial_native_invoke(GscRuntime *r,const Value *receiver,int descriptor,",
        """int G_Cod1DiagAsbFinishBegin(const GscEntityRef*);
void G_Cod1DiagAsbFinishEnd(void);
static int spatial_native_invoke(GscRuntime *r,const Value *receiver,int descriptor,""")
    change(SPATIAL,"int kind,finished,ok,j,status=0;",
        """int kind,finished,ok,j,status=0,diagnostic=0,staged_callback=0,published=0;
    unsigned char prior[sizeof(Value)];""")
    change(SPATIAL,"    finished=entity_method_finish(r,&expected.receiver,line);\n    if(finished>=0&&argc)finished=entity_method_finish(r,&expected.other,line);\n    if(finished<0){status=finished==-2;goto done;}",
        """    if(dispatch.complete)diagnostic=G_Cod1DiagAsbFinishBegin(&expected.receiver);
    if(diagnostic){
        staged_callback=ok;
        if(out)memcpy(prior,out,sizeof(prior));
    }
    finished=entity_method_finish(r,&expected.receiver,line);
    if(diagnostic)G_Cod1DiagAsbFinishEnd();
    if(finished>=0&&argc)finished=entity_method_finish(r,&expected.other,line);
    if(finished<0){status=finished==-2;goto done;}""")
    change(SPATIAL,"    if(out)*out=staged;\n    status=1;\ndone:\n    if(dispatch.complete)dispatch.complete(dispatch.completion,NULL);",
        r'''    if(out){*out=staged;published=1;}
    status=1;
done:
    if(dispatch.complete)dispatch.complete(dispatch.completion,NULL);
    if(diagnostic){
        fprintf(stderr,"[E0322 VM] receiver=%u validator_finished=%d callback_returned=%d published=%d output_present=%d untouched=%d status=%d\n",
                expected.receiver.slot,finished,staged_callback,published,out!=NULL,
                out&&!memcmp(out,prior,sizeof(prior)),status);
        fflush(stderr);
    }''')
    return files


if __name__=="__main__":
    selected=all_sources()
    if len(sys.argv)>1 and sys.argv[1]=="build":
        del sys.argv[1]
        sys.modules["proposal_sources"]=types.SimpleNamespace(ROOT=ROOT,all_sources=lambda:selected)
        runpy.run_path(str(DOCS/"iteration-0308/build_candidate.py"),run_name="__main__")
    else:
        early.parent.parent.earlier.previous.previous.initial.prior.prior.prior.write_patch(Path(sys.argv[1]),selected)
