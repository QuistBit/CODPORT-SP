"""Build E0328 plus read-only evidence on the live E0331 Training route."""
from pathlib import Path
import runpy
import sys
import types

ROOT=Path.cwd()
DOCS=ROOT/"docs/optimization/native-game-runtime/evidence"
earlier=DOCS/"iteration-0329/build_voice_game.py"
code=earlier.read_text(encoding="utf-8").split('\nsys.modules["proposal_sources"]',1)[0]
voice={}
exec(compile(code,str(earlier),"exec"),voice)
selected=runpy.run_path(str(DOCS/"iteration-0326/pose_fence_sources.py"))["all_sources"]()
base_observer=voice["updates"]
vm_file="src/game/cod1_gsc/gsc_vm_spatial_natives.inc"
assert set(selected)&set(base_observer)=={vm_file}
selected.update({path:text for path,text in base_observer.items() if path!=vm_file})


def rewrite(path, old, new):
    data=selected.get(path)
    if data is None:
        data=(ROOT/path).read_text(encoding="utf-8")
    assert data.count(old)==1,(path,old[:120],data.count(old))
    selected[path]=data.replace(old,new)


rewrite(vm_file,
    '''    if(out)*out=staged;
    status=1;
done:
    if(dispatch.complete)''',
    '''    if(out)*out=staged;
    status=1;
done:
    if(kind==GSC_SPATIAL_GET_EYE && dispatch.task && dispatch.task->depth>0){
        const Func *fn=r->program->funcs + dispatch.task->frames[dispatch.task->depth-1].fn;
        if(!strcmp(r->program->modules[fn->module],"animscripts/look")){
            unsigned xyz[3]={0};
            if(status && result.kind==GSC_SPATIAL_RESULT_VECTOR)memcpy(xyz,result.vector,sizeof(xyz));
            fprintf(stderr,"[E0332 VM_EYE] dispatch=%llu receiver=%u/%u task=%llu owner=%u/%u line=%d frame=%llu tick=%d open=%d controller=%llu ok=%d xyz=%08x,%08x,%08x\\n",
                (unsigned long long)dispatch.receipt.dispatch,expected.receiver.slot,expected.receiver.generation,
                (unsigned long long)dispatch.receipt.task_serial,
                dispatch.actor.owner.slot,dispatch.actor.owner.generation,line,
                (unsigned long long)dispatch.receipt.frame_generation,expected.now_ms,dispatch.receipt.frame_open,
                (unsigned long long)dispatch.receipt.controller.actor_serial,status,xyz[0],xyz[1],xyz[2]);
            fflush(stderr);
        }
    }
    if(dispatch.complete)''')

header="src/game/g_cod1_spatial_borrow.h"
end="#endif\n"
rewrite(header,end,'''/* Only the private E0332 build exposes this bounded trace. The request
 * pointer is set after the regular Game lease check and cleared before log I/O. */
typedef struct {
 const GscSpatialNativeRequest*request;
 int actor,eyeHit,pose,typed,closed,stage,source,tag,asb,frameRead,shared,stageCompletion,eyeResult;
 int treeTick,stageId,poseOnly,queued,noticeNext;
 uint64_t treeFrame,receiverLease;
} E0332SpatialTrace;
extern E0332SpatialTrace cod1E0332Spatial;
'''+end)

host="src/game/gsc_host/"
spatial=host+"g_cod1_game_spatial.inc"
rewrite(spatial,"static GscGameSpatialLease *gscGameSpatialActive;",
    "static GscGameSpatialLease *gscGameSpatialActive;\nE0332SpatialTrace cod1E0332Spatial;")
rewrite(spatial,''' if(GscGameSpatialCurrent(&lease)){
  ok=binding->backend.invoke(binding->backend.user,&physical,out,error,cap,GscGameSpatialCurrent,&lease)==1&&
     GscGameSpatialCurrent(&lease);
 }
 gscGameSpatialActive=NULL;
 return ok;''',
    ''' if(GscGameSpatialCurrent(&lease)){
  const int observing=physical.kind==GSC_SPATIAL_GET_EYE;
  if(observing){
   memset(&cod1E0332Spatial,0,sizeof(cod1E0332Spatial));
   cod1E0332Spatial.request=&physical;
   cod1E0332Spatial.stageId=-1;
  }
  ok=binding->backend.invoke(binding->backend.user,&physical,out,error,cap,GscGameSpatialCurrent,&lease)==1&&
     GscGameSpatialCurrent(&lease);
  if(observing){
   const E0332SpatialTrace trace=cod1E0332Spatial;unsigned xyz[3]={0};
   memset(&cod1E0332Spatial,0,sizeof(cod1E0332Spatial));
   if(ok&&out->kind==GSC_SPATIAL_RESULT_VECTOR)memcpy(xyz,out->vector,sizeof(xyz));
   if(trace.actor){
    G_Printf("[E0332 GAME_EYE] dispatch=%llu receiver=%u/%u lease=%llu host=%d logical=%d frame=%llu gameframe=%d open=%d controller=%llu hit=%d pose=%d typed=%d closed=%d tree_tick=%d tree_frame=%llu native_stage=%d read=%d pose_only=%d queued=%d next=%d asb=%d shared=%d source=%d tag=%d completion=%d eye=%d ok=%d xyz=%08x,%08x,%08x\\n",
     (unsigned long long)lease.receipt.vm.dispatch,physical.receiver.slot,physical.receiver.generation,
     (unsigned long long)trace.receiverLease,physical.now_ms,lease.receipt.vm.request.now_ms,
     (unsigned long long)lease.receipt.vm.frame_generation,lease.gameFrame,
     lease.receipt.vm.frame_open,(unsigned long long)lease.receipt.vm.controller.actor_serial,
     trace.eyeHit,trace.pose,trace.typed,trace.closed,trace.treeTick,(unsigned long long)trace.treeFrame,
     trace.stageId,trace.frameRead,trace.poseOnly,trace.queued,trace.noticeNext,trace.asb,trace.shared,trace.source,
     trace.tag,trace.stageCompletion,trace.eyeResult,ok,xyz[0],xyz[1],xyz[2]);
   }
  }
 }
 gscGameSpatialActive=NULL;
 return ok;''')

look=host+"g_cod1_actor_look_host.inc"
rewrite(look," if(q.other.epoch||q.other.slot||q.other.generation||q.now_ms!=level.time)return 0;",
    ''' if(cod1E0332Spatial.request==input){
  cod1E0332Spatial.actor=1;cod1E0332Spatial.receiverLease=lease.serial;
 }
 if(q.other.epoch||q.other.slot||q.other.generation||q.now_ms!=level.time)return 0;''')
rewrite(look," hit=ActorEyeCacheCurrent(cache,&c.lease,c.now);",
    " hit=ActorEyeCacheCurrent(cache,&c.lease,c.now);\n if(cod1E0332Spatial.request==input)cod1E0332Spatial.eyeHit=hit;")
rewrite(look,"  if(!ActorLookPrepareQuery(&c,&read,input))goto done;",
    '''  if(!ActorLookPrepareQuery(&c,&read,input))goto done;
  if(cod1E0332Spatial.request==input&&c.poseRead){
   cod1E0332Spatial.pose=1;cod1E0332Spatial.typed=c.poseRead->spatial==input;
   cod1E0332Spatial.closed=c.poseRead->readIteration;
   cod1E0332Spatial.treeTick=c.poseRead->header.tick;cod1E0332Spatial.treeFrame=c.poseRead->frame;
   cod1E0332Spatial.stageId=c.poseRead->readIteration?-1:c.poseRead->phase.nativeStage;
  }''')
rewrite(look,"   if(!G_Cod1GscSpatialStageCompletion(input,current,ctx,ActorEyeComplete,s,sizeof(*s)))goto done;",
    '''   if(!G_Cod1GscSpatialStageCompletion(input,current,ctx,ActorEyeComplete,s,sizeof(*s)))goto done;
   if(cod1E0332Spatial.request==input)cod1E0332Spatial.stageCompletion=1;''')
rewrite(look," *out=reply;ok=1;\ndone:cod1ActorLookOperation.readStage",
    " *out=reply;ok=1;\n if(cod1E0332Spatial.request==input)cod1E0332Spatial.eyeResult=1;\ndone:cod1ActorLookOperation.readStage")

frame=host+"g_cod1_actor_face_frame.inc"
rewrite(frame,''' c=ActorFaceFrameBorrow(input,now,current,ctx,1);
 if(!c||ActorPoseReadAllowed(r,now,read))return c;''',
    ''' c=ActorFaceFrameBorrow(input,now,current,ctx,1);
 if(!c)return NULL;
 if(ActorPoseReadAllowed(r,now,read)){
  if(cod1E0332Spatial.request==read->spatial){
   cod1E0332Spatial.frameRead=1;cod1E0332Spatial.poseOnly=c->poseOnly;
   cod1E0332Spatial.queued=c->frame.count;cod1E0332Spatial.noticeNext=c->frame.nextNote;
  }
  return c;
 }''')
tags=host+"g_cod1_actor_face_tags.inc"
rewrite(tags," shared=ActorFaceTagLookOwnsPose(c);",
    ''' shared=ActorFaceTagLookOwnsPose(c);
 if(shared&&c->poseRead&&cod1E0332Spatial.request==c->poseRead->spatial)
  ++cod1E0332Spatial.shared;''')
rewrite(tags," memcpy(out,matrix,64);ok=1;\n if(c->sourcePose&&c->jumper",
    ''' memcpy(out,matrix,64);ok=1;
 if(cod1E0332Spatial.request&&!strcmp(name,"BIP01 HEAD")&&ActorRefEqual(actor,&cod1E0332Spatial.request->receiver)){
  cod1E0332Spatial.tag=1;cod1E0332Spatial.source=c->sourcePose;
 }
 if(c->sourcePose&&c->jumper''')
scripted=host+"g_cod1_actor_scripted_frame.inc"
rewrite(scripted,
    ''' memcpy(output,weights,sizeof(weights));memcpy(phases,times,sizeof(times));if(facial)memcpy(facial,face,sizeof(face));ok=1;
 done:ActorFaceFrameLeave(c);return ok;''',
    ''' memcpy(output,weights,sizeof(weights));memcpy(phases,times,sizeof(times));if(facial)memcpy(facial,face,sizeof(face));ok=1;
 if(cod1E0332Spatial.request&&ActorRefEqual(input,&cod1E0332Spatial.request->receiver))
  cod1E0332Spatial.asb=1;
 done:ActorFaceFrameLeave(c);return ok;''')
controller=host+"g_cod1_actor_controller_animation.inc"
rewrite(controller,
    "  if(cod1FaceFrames[o->lease.actorIndex].count&&",
    '''  if(resume || cod1FaceFrames[o->lease.actorIndex].count)
   G_Printf("[E0332 STEP] owner=%u/%u lease=%llu frame=%llu host=%d iteration=%d resume=%d notes=%u\\n",
    owner.slot,owner.generation,(unsigned long long)o->lease.serial,(unsigned long long)o->q.frame_generation,
    o->now,iterations,resume,cod1FaceFrames[o->lease.actorIndex].count);
  if(cod1FaceFrames[o->lease.actorIndex].count&&''')
rewrite(controller,
    "   if(!ok||!ActorControllerAnimationCurrent(o))goto done;\n   if(cod1Actors",
    '''   if(!ok||!ActorControllerAnimationCurrent(o))goto done;
   G_Printf("[E0332 RESUME] owner=%u/%u lease=%llu frame=%llu host=%d iteration=%d notes=%u\\n",
    owner.slot,owner.generation,(unsigned long long)o->lease.serial,(unsigned long long)o->q.frame_generation,
    o->now,iterations,cod1FaceFrames[o->lease.actorIndex].count);
   if(cod1Actors''')
sys.modules["proposal_sources"]=types.SimpleNamespace(ROOT=ROOT,all_sources=lambda:selected)
runpy.run_path(str(DOCS/"iteration-0308/build_candidate.py"),run_name="__main__")
