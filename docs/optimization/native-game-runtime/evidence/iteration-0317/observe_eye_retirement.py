"""Add an opt-in final receiver callback to the E0318 native observer."""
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
LOOK=parent.LOOK
ENTITY=parent.HOST+"g_cod1_entity_host.c"
SPATIAL="src/game/cod1_gsc/gsc_vm_spatial_natives.inc"


def all_sources():
    files=parent.all_sources(True)

    def change(name,before,after):
        old=files.get(name)
        if old is None:
            old=(ROOT/name).read_text(encoding="utf-8")
        files[name]=parent.earlier.previous.change(old,before,after)

    change(LOOK,"static int ActorEyeComplete(",
        """/* One diagnostic retirement after real Session/GAME result staging.
 * The current receiver still goes through the installed entity validator. */
static struct {
 cod1ActorLease_t target;
 C1ActorEyeCache before;
 uint64_t serial,nativeRevision,generation;
 int now,mode,active,fired;
} cod1EyeLate;
static void ActorEyeLateArm(const C1ALEyeSnapshot*s){
 const C1ActorPoseRead*read=&s->read;
 const cod1ActorLease_t*lease=&s->cache.lease;
 const int mode=trap_Cvar_VariableIntegerValue("g_cod1DiagPartialEye");
 if((mode!=3&&mode!=4)||cod1EyeLate.mode||!read->readIteration||!read->sourceRevision||
    s->observeOnly||ActorRefEqual(&lease->entity,&read->controller.controller.owner)||
    (mode==3&&(!read->sourceNative||!read->nativeRevision)))return;
 cod1EyeLate.mode=mode;cod1EyeLate.target=*lease;
 cod1EyeLate.before=cod1ActorEyes[lease->actorIndex];
 cod1EyeLate.now=s->cache.tick;cod1EyeLate.serial=s->lookSerial;
 cod1EyeLate.nativeRevision=read->nativeRevision;cod1EyeLate.generation=read->controller.generation;
 G_Printf("[E0319 STAGED] mode=%d receiver=%u owner=%u frame=%llu tick=%d cache_valid=%d native_revision=%llu\\n",
  mode,lease->entity.slot,read->controller.controller.owner.slot,(unsigned long long)cod1EyeLate.generation,
  cod1EyeLate.now,cod1EyeLate.before.valid,(unsigned long long)cod1EyeLate.nativeRevision);
}
int G_Cod1DiagEyeFinishBegin(const GscEntityRef*ref){
 if(!ref||!cod1EyeLate.mode||cod1EyeLate.fired||cod1EyeLate.active||
    cod1EyeLate.now!=level.time||cod1EyeLate.serial!=cod1ActorLookOperation.serial||
    !ActorRefEqual(&cod1EyeLate.target.entity,ref)||!ActorLeaseValid(&cod1EyeLate.target)||
    !cod1ControllerAnimation.readIteration||!cod1ControllerAnimation.vm_running||
    cod1ControllerAnimation.q.frame_generation!=cod1EyeLate.generation)return 0;
 cod1EyeLate.active=1;return 1;
}
void G_Cod1DiagEyeFinishEnd(void){cod1EyeLate.active=0;}
static void ActorEyeLateValidate(const GscEntityRef*ref){
 const cod1ActorLease_t*lease=&cod1EyeLate.target;
 uint64_t before,after;
 int mode=cod1EyeLate.mode;
 if(!cod1EyeLate.active||cod1EyeLate.fired||!ref||!ActorRefEqual(ref,&lease->entity)||
    !ActorLeaseValid(lease)||!G_Cod1EntitySameAllocation(ref))return;
 before=ActorXAnimReadRevision(cod1GenericActors+lease->actorIndex);
 if(mode==3&&before!=cod1EyeLate.nativeRevision)return;
 if(mode==4&&(g_entities[ref->slot].neverFree||g_entities[ref->slot].client))return;
 cod1EyeLate.fired=1;
 if(mode==3)ActorXAnimRetire(lease->actorIndex);
 else G_FreeEntity(g_entities+ref->slot);
 after=ActorXAnimReadRevision(cod1GenericActors+lease->actorIndex);
 G_Printf("[E0319 VALIDATOR] mode=%d receiver=%u lease_current=%d ref_current=%d native_before=%llu native_after=%llu\\n",
  mode,ref->slot,ActorLeaseValid(lease),G_Cod1EntitySameAllocation(ref),
  (unsigned long long)before,(unsigned long long)after);
}
static int ActorEyeComplete(""")
    change(LOOK," if(s->observeOnly)G_Printf(\"[E0317 INSPECT_FINAL]",
        """ if(cod1EyeLate.fired&&s->lookSerial==cod1EyeLate.serial&&ActorRefEqual(&lease->entity,&cod1EyeLate.target.entity)){
  const C1ActorEyeCache*cache=cod1ActorEyes+lease->actorIndex;
  G_Printf("[E0319 COMPLETION] mode=%d receiver=%u reply=%d accepted=%d cache_preserved=%d current_cache=%d window=%d\\n",
   cod1EyeLate.mode,lease->entity.slot,reply!=NULL,ok,
   !memcmp(cache,&cod1EyeLate.before,sizeof(*cache)),
   cache->valid&&cache->tick==s->cache.tick&&ActorRefEqual(&cache->lease.entity,&lease->entity),
   ActorControllerAnimationPoseWindow(&read->controller));
 }
 if(s->observeOnly)G_Printf("[E0317 INSPECT_FINAL]""")
    change(LOOK,"   if(!G_Cod1GscSpatialStageCompletion(input,current,ctx,ActorEyeComplete,s,sizeof(*s)))goto done;\n   s=NULL;",
        """   if(!G_Cod1GscSpatialStageCompletion(input,current,ctx,ActorEyeComplete,s,sizeof(*s)))goto done;
   ActorEyeLateArm(s);
   s=NULL;""")
    change(ENTITY,"static int EntityValidate( void *user, const GscEntityRef *ref ) {\n    (void)user;",
        """static void ActorEyeLateValidate(const GscEntityRef*);
static int EntityValidate( void *user, const GscEntityRef *ref ) {
    (void)user;
    ActorEyeLateValidate(ref);""")
    change(SPATIAL,"static int spatial_native_invoke(GscRuntime *r,const Value *receiver,int descriptor,",
        """int G_Cod1DiagEyeFinishBegin(const GscEntityRef*);
void G_Cod1DiagEyeFinishEnd(void);
static int spatial_native_invoke(GscRuntime *r,const Value *receiver,int descriptor,""")
    change(SPATIAL,"int kind,finished,ok,j,status=0;",
        "int kind,finished,ok,j,status=0,diagnostic=0,published=0;")
    change(SPATIAL,"    finished=entity_method_finish(r,&expected.receiver,line);\n    if(finished>=0&&argc)finished=entity_method_finish(r,&expected.other,line);\n    if(finished<0){status=finished==-2;goto done;}",
        """    if(dispatch.complete)diagnostic=G_Cod1DiagEyeFinishBegin(&expected.receiver);
    finished=entity_method_finish(r,&expected.receiver,line);
    if(diagnostic)G_Cod1DiagEyeFinishEnd();
    if(finished>=0&&argc)finished=entity_method_finish(r,&expected.other,line);
    if(finished<0){status=finished==-2;goto done;}""")
    change(SPATIAL,"    if(out)*out=staged;\n    status=1;\ndone:\n    if(dispatch.complete)dispatch.complete(dispatch.completion,NULL);",
        """    if(out){*out=staged;published=1;}
    status=1;
done:
    if(dispatch.complete)dispatch.complete(dispatch.completion,NULL);
    if(diagnostic){
        fprintf(stderr,"[E0319 VM] receiver=%u validator_finished=%d callback_returned=%d published=%d status=%d\\n",
                expected.receiver.slot,finished,ok,published,status);
        fflush(stderr);
    }""")
    return files


if __name__=="__main__":
    selected=all_sources()
    if len(sys.argv)>1 and sys.argv[1]=="build":
        del sys.argv[1]
        sys.modules["proposal_sources"]=types.SimpleNamespace(ROOT=ROOT,all_sources=lambda:selected)
        runpy.run_path(str(DOCS/"iteration-0308/build_candidate.py"),run_name="__main__")
    else:
        parent.earlier.previous.previous.initial.prior.prior.prior.write_patch(Path(sys.argv[1]),selected)
