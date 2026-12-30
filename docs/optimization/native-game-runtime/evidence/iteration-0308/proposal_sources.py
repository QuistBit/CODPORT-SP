"""Generate the private E0309 extension for open-native pose reads."""
from pathlib import Path
import difflib
import importlib.util
import sys

ROOT = Path.cwd()
prior_path = ROOT / "docs/optimization/native-game-runtime/evidence/iteration-0307/proposal_sources.py"
spec = importlib.util.spec_from_file_location("e0309_proposal", prior_path)
prior = importlib.util.module_from_spec(spec)
spec.loader.exec_module(prior)
change = prior.change


def extend_vm(files):
    header = "src/game/cod1_gsc/gsc_spatial_borrow.h"
    text = change(files[header], " GscSpatialNativeRequest request;",
                  " uint64_t frame_generation,frame_time_root;\n int frame_open;\n GscSpatialNativeRequest request;")
    files[header] = change(text, "#endif", """/* The callback consumes its private payload on publication or discard.
 * It must perform no external callbacks. NULL result means discard. */
typedef int (*GscSpatialComplete)(void*,const GscSpatialNativeResult*);
int gsc_runtime_spatial_stage_completion(GscRuntime*,const GscSpatialNativeReceipt*,
 const GscSpatialNativeRequest*,int(*)(void*),void*,GscSpatialComplete,void*,size_t);
int gsc_session_spatial_stage_completion(const struct GscSession*,const GscSessionSpatialReceipt*,
 const GscSpatialNativeRequest*,int(*)(void*),void*,GscSpatialComplete,void*,size_t);
#endif""")
    name = "src/game/cod1_gsc/gsc_vm_spatial_natives.inc"
    text = change(files[name], " GscMapExecutionCertificate map;GscSpatialNativeHost host;int checking;",
                  """ GscMapExecutionCertificate map;GscSpatialNativeHost host;int checking;
 GscSpatialComplete complete;void*completion;size_t completion_bytes;""")
    text = change(text, "  Cod1ModelStringOverlap(p,n,d->input,sizeof(*d->input)));",
                  """  Cod1ModelStringOverlap(p,n,d->input,sizeof(*d->input))||
  (d->completion&&Cod1ModelStringOverlap(p,n,d->completion,d->completion_bytes)));""")
    text = change(text, "  r->execution_budget==d->budget&&r->now_ms==d->receipt.request.now_ms&&",
                  """  r->execution_budget==d->budget&&r->now_ms==d->receipt.request.now_ms&&
  r->r237_frame_generation==d->receipt.frame_generation&&
  r->r237_frame_time_root==d->receipt.frame_time_root&&r->r237_frame_open==d->receipt.frame_open&&""")
    text = change(text, "static int node_ref_live(GscRuntime *,const GscNodeRef *,int,int *);", """int gsc_runtime_spatial_stage_completion(GscRuntime*r,const GscSpatialNativeReceipt*receipt,
 const GscSpatialNativeRequest*q,int(*f)(void*),void*x,GscSpatialComplete complete,void*payload,size_t bytes){
 GscSpatialDispatch*d;
 if(!gsc_runtime_spatial_request_current(r,receipt,q,f,x)||q->kind!=GSC_SPATIAL_GET_EYE||
    !complete||!payload||!bytes||!gsc_runtime_storage_separate(r,payload,bytes))return 0;
 d=r->spatial_dispatch;
 if(d->complete)return 0;
 d->complete=complete;d->completion=payload;d->completion_bytes=bytes;
 return 1;
}
static int node_ref_live(GscRuntime *,const GscNodeRef *,int,int *);""")
    text = change(text, "int kind,finished,ok,j;", "int kind,finished,ok,j,status=0;")
    text = change(text, "    dispatch.receipt.request=request;r->spatial_dispatch=&dispatch;",
                  """    dispatch.receipt.frame_generation=r->r237_frame_generation;
    dispatch.receipt.frame_time_root=r->r237_frame_time_root;
    dispatch.receipt.frame_open=r->r237_frame_open;
    dispatch.receipt.request=request;r->spatial_dispatch=&dispatch;""")
    start = text.index("    r->spatial_dispatch=NULL;error[sizeof(error)-1]=0;")
    text = text[:start] + """    if(dispatch.complete)dispatch.checking=1;else r->spatial_dispatch=NULL;
    error[sizeof(error)-1]=0;
    if(r->error[0])goto done;
    if(!entity_task_current(r)){status=!r->error[0];goto done;}
    if(ok!=1){rfail(r,line,"spatial native refused: %s",error[0]?error:"host callback failed");goto done;}
    if(memcmp(&request,&expected,sizeof(request))){rfail(r,line,"spatial native mutated its borrowed request");goto done;}
    finished=entity_method_finish(r,&expected.receiver,line);
    if(finished>=0&&argc)finished=entity_method_finish(r,&expected.other,line);
    if(finished<0){status=finished==-2;goto done;}
    if(!dispatch.complete)r->entity_method_busy=0;
    if(kind==GSC_SPATIAL_IS_TOUCHING){
        if(result.kind!=GSC_SPATIAL_RESULT_INT||(result.value!=0&&result.value!=1)){
            rfail(r,line,"spatial native returned an invalid boolean");goto done;
        }
        scalar_integer(&staged,result.value);
    }else if(kind==GSC_SPATIAL_STANDING_NODE){
        if(result.kind!=GSC_SPATIAL_RESULT_NODE){rfail(r,line,"expected standing node result");goto done;}
        r->entity_method_busy=0;
        if(result.value){
            int alive;
            staged.kind=V_NODE;
            staged.node.epoch=((uint64_t)result.node.epochHi<<32)|result.node.epochLo;
            staged.node.index=result.node.index;staged.node.generation=(uint32_t)result.value;
            if(!node_ref_live(r,&staged.node,line,&alive)||!alive){rfail(r,line,"standing node retired");goto done;}
        }
    }else{
        if(result.kind!=GSC_SPATIAL_RESULT_VECTOR){rfail(r,line,"spatial native returned the wrong vector kind");goto done;}
        staged.kind=V_VECTOR;
        for(j=0;j<3;++j){
            if(!isfinite(result.vector[j])){rfail(r,line,"spatial native returned a nonfinite vector");goto done;}
            staged.vector[j]=result.vector[j];
        }
    }
    if(dispatch.complete){
        dispatch.checking=0;
        ok=spatial_dispatch_scope(&dispatch);
        dispatch.checking=1;
        if(!ok){rfail(r,line,"spatial completion lost its VM owner");goto done;}
        ok=dispatch.complete(dispatch.completion,&result);
        dispatch.complete=NULL;dispatch.completion=NULL;dispatch.completion_bytes=0;
        if(ok!=1){rfail(r,line,"spatial completion lost its GAME owner");goto done;}
    }
    if(out)*out=staged;
    status=1;
done:
    if(dispatch.complete)dispatch.complete(dispatch.completion,NULL);
    r->spatial_dispatch=NULL;r->entity_method_busy=0;
    return status;
}
"""
    files[name] = text
    name = "src/game/cod1_gsc/gsc_session.c"
    files[name] = change(files[name], "static int session_spatial_native(void *user,",
                          """int gsc_session_spatial_stage_completion(const GscSession*s,const GscSessionSpatialReceipt*receipt,
 const GscSpatialNativeRequest*q,int(*f)(void*),void*x,GscSpatialComplete complete,void*payload,size_t bytes){
 const SessionSpatialLease*l;
 if(!gsc_session_spatial_request_current(s,receipt,q,f,x)||session_animation_namespace_private(s,payload,bytes))return 0;
 l=s->spatial_dispatch;
 return gsc_runtime_spatial_stage_completion(l->runtime,&receipt->vm,l->input,
  l->base.current,l->base.context,complete,payload,bytes);
}
static int session_spatial_native(void *user,""")


def extend_game_bridge(files):
    name = "src/game/g_cod1_spatial_borrow.h"
    files[name] = change(files[name], "#endif", """#include "g_cod1_actor_read_phase.h"
#include "cod1_gsc/gsc_spatial_borrow.h"
int G_Cod1GscSpatialActorReadPhase(const GscSpatialNativeRequest*,int(*)(void*),void*,
 uint64_t,cod1ActorReadPhase_t*);
int G_Cod1GscSpatialStageCompletion(const GscSpatialNativeRequest*,int(*)(void*),void*,
 GscSpatialComplete,void*,size_t);
#endif""")
    name = "src/game/gsc_host/g_cod1_training_turret_host.inc"
    text = change(files[name], " int checking;\n} GscTestSpatialLease;",
                  " int checking,gameFrame,previousTime;\n} GscTestSpatialLease;")
    text = change(text, "static int GscTestTurretSpatialInvoke(void*u,",
                  """/* Spatial provenance still needs the actual open native frame, matching
 * VM generation and physical frame identity. Closed phase6 is separate. */
int G_Cod1GscSpatialActorReadPhase(const GscSpatialNativeRequest*q,int(*f)(void*),void*x,
 uint64_t runtime,cod1ActorReadPhase_t*out){
 const GscTestSpatialLease*l=gscTestSpatialActive;
 cod1ActorReadPhase_t phase;
 if(!out||!G_Cod1GscSpatialRequestCurrent(q,f,x)||q->kind!=GSC_SPATIAL_GET_EYE||
    !runtime||l->receipt.vm.runtime_identity!=runtime||!l->receipt.vm.frame_open||
    CAR_Overlap(out,sizeof(*out),l,sizeof(*l))||
    !GscTestTurretBuffers(q,sizeof(*q),out,sizeof(*out),NULL,0)||
    !G_Cod1GscActorReadPhase(&phase)||phase.instance!=l->session||phase.session!=l->clock.id||
    phase.epoch!=l->clock.epoch||phase.now!=q->now_ms||phase.logical!=l->clock.logical||
    phase.gameFrame!=l->gameFrame||phase.previousTime!=l->previousTime||
    phase.generation!=l->receipt.vm.frame_generation)return 0;
 *out=phase;
 return 1;
}
int G_Cod1GscSpatialStageCompletion(const GscSpatialNativeRequest*q,int(*f)(void*),void*x,
 GscSpatialComplete complete,void*payload,size_t bytes){
 const GscTestSpatialLease*l=gscTestSpatialActive;
 cod1ActorReadPhase_t phase;
 if(!l||!G_Cod1GscSpatialActorReadPhase(q,f,x,l->receipt.vm.runtime_identity,&phase)||!payload||!bytes||
    CAR_Overlap(payload,bytes,l,sizeof(*l))||
    !GscTestTurretBuffers(q,sizeof(*q),payload,bytes,NULL,0))return 0;
 return gsc_session_spatial_stage_completion(l->session,&l->receipt,l->clock.input,
  l->clock.current,l->clock.context,complete,payload,bytes);
}
static int GscTestTurretSpatialInvoke(void*u,""")
    files[name] = change(text, " q.now_ms=lease.clock.actual;lease.physical=&q;lease.expected=q;",
                          """ q.now_ms=lease.clock.actual;lease.physical=&q;lease.expected=q;
 lease.gameFrame=level.framenum;lease.previousTime=level.previousTime;""")


def extend_pose_reader(files):
    path = "src/game/gsc_host/"
    name = path + "g_cod1_actor_pose_read.h"
    text = (ROOT / name).read_text(encoding="utf-8")
    text = change(text, " int gameFrame,scripted;",
                  """ int gameFrame,scripted;
 const GscSpatialNativeRequest*spatial;
 int(*spatialCurrent)(void*);
 void*spatialContext;
 uint64_t faceRevision,scriptedRevision;""")
    files[name] = change(text, "static int ActorPoseReadBegin(const GscEntityRef*,int,C1ActorPoseRead*);",
                          """static int ActorPoseReadBegin(const GscEntityRef*,int,const GscSpatialNativeRequest*,
 int(*)(void*),void*,C1ActorPoseRead*);""")
    name = path + "g_cod1_actor_pose_read.inc"
    text = (ROOT / name).read_text(encoding="utf-8")
    start = text.index("static int ActorPoseReadAllowed(")
    end = text.index("    !ActorGenericReadOwnerCurrent", start)
    text = '#include "../g_cod1_spatial_borrow.h"\n' + text[:start] + """static int ActorPoseReadRowAllowed(const C1GARecord*r,int now,const C1ActorPoseRead*read,
 const cod1ActorReadPhase_t*phase,int spatial){
 const C1FaceFrame*f;cod1ActorLease_t lease;
 if(memcmp(phase,&read->phase,sizeof(*phase))||
    phase->now!=now||phase->epoch!=cod1EntityEpoch||!ActorGoalLease(&r->lease.entity,&lease)||
    memcmp(&lease,&read->header.lease,sizeof(lease))||
""" + text[end:]
    text = text.replace("phase.", "phase->")
    text = change(text, " if(f->scripted)return",
                  " if(spatial&&(!f->scripted||!f->done||!f->frame||f->nextNote))return 0;\n if(f->scripted)return")
    start = text.index("static int ActorPoseReadBegin(")
    files[name] = text[:start] + """static int ActorPoseReadResourcesCurrent(const C1ActorPoseRead*read){
 return read->faceRevision==cod1FaceResources.revision&&read->scriptedRevision==cod1ScriptedResources.revision&&
  ActorFaceReady(read->phase.epoch)&&ActorScriptedReady(read->phase.epoch);
}
static int ActorPoseReadAllowed(const C1GARecord*r,int now,const C1ActorPoseRead*read){
 cod1ActorReadPhase_t phase;
 if(!r||now!=level.time)return 0;
 if(!read)return r->tick==now;
 if(read->spatial){
  if(!ActorPoseReadResourcesCurrent(read)||
     !G_Cod1GscSpatialActorReadPhase(read->spatial,read->spatialCurrent,read->spatialContext,
      read->header.runtime,&phase))return 0;
 }else if(!G_Cod1GscActorReadPhase(&phase))return 0;
 return ActorPoseReadRowAllowed(r,now,read,&phase,read->spatial!=NULL);
}
static int ActorPoseReadBegin(const GscEntityRef*entity,int now,const GscSpatialNativeRequest*spatial,
 int(*current)(void*),void*context,C1ActorPoseRead*out){
 C1ActorPoseRead read;cod1ActorLease_t lease;const C1GARecord*r;const C1FaceFrame*f;
 if(!entity||!out||!ActorGoalLease(entity,&lease)||cod1Actors[lease.actorIndex].turretMount.mounted)return 0;
 r=cod1GenericActors+lease.actorIndex;f=cod1FaceFrames+lease.actorIndex;
 if(!r->used||!r->nodes||!r->notify||!r->names)return 0;
 memset(&read,0,sizeof(read));
 if(spatial){
  if(!f->scripted||!ActorRefEqual(entity,&spatial->receiver)||
     !G_Cod1GscSpatialActorReadPhase(spatial,current,context,r->runtime,&read.phase))return 0;
  read.spatial=spatial;read.spatialCurrent=current;read.spatialContext=context;
  read.faceRevision=cod1FaceResources.revision;read.scriptedRevision=cod1ScriptedResources.revision;
  if(!ActorPoseReadResourcesCurrent(&read))return 0;
 }else if(!G_Cod1GscActorReadPhase(&read.phase))return 0;
 read.header=*r;read.identity=r->notify->ownerIdentity;read.frame=f->frame;
 read.gameFrame=f->gameFrame;read.scripted=f->scripted;
 if(!ActorPoseReadRowAllowed(r,now,&read,&read.phase,spatial!=NULL))return 0;
 *out=read;
 return 1;
}
"""
    name = path + "g_cod1_actor_face_frame.inc"
    text = (ROOT / name).read_text(encoding="utf-8")
    text = change(text, "static C1FaceFrameCall *ActorFaceFrameRead(const GscEntityRef *input,int now,int(*current)(void*),void *ctx){",
                  "static C1FaceFrameCall *ActorFaceFrameBorrow(const GscEntityRef *input,int now,int(*current)(void*),void *ctx){")
    text = change(text, " if(!ActorControllerProviderEnter(C1CP_FRAME_ENTER,input,now,current,ctx))return NULL;\n", "")
    files[name] = change(text, "/* Fallible edits kept private until commit.", """static C1FaceFrameCall *ActorFaceFrameRead(const GscEntityRef *input,int now,int(*current)(void*),void *ctx){
 if(!ActorControllerProviderEnter(C1CP_FRAME_ENTER,input,now,current,ctx))return NULL;
 return ActorFaceFrameBorrow(input,now,current,ctx);
}
/* Only a typed synchronous ASB read enters here. The workspace and fences
 * are shared with the clock path. This entry cannot consume a frame permit. */
static C1FaceFrameCall *ActorFaceFrameReadPose(const GscEntityRef*input,int now,
 int(*current)(void*),void*ctx,const C1ActorPoseRead*read){
 const C1GARecord*r;C1FaceFrameCall*c;cod1ActorLease_t lease;
 if(!input||!read||!read->spatial||!ActorGoalLease(input,&lease)||
    memcmp(&lease,&read->header.lease,sizeof(lease)))return NULL;
 r=cod1GenericActors+lease.actorIndex;
 if(!ActorPoseReadAllowed(r,now,read))return NULL;
 c=ActorFaceFrameBorrow(input,now,current,ctx);
 if(!c||ActorPoseReadAllowed(r,now,read))return c;
 ActorFaceFrameLeave(c);
 return NULL;
}
/* Fallible edits kept private until commit.""")
    name = path + "g_cod1_actor_scripted_frame.inc"
    text = (ROOT / name).read_text(encoding="utf-8")
    files[name] = change(text, """ c=ActorFaceFrameRead(input,now,current,ctx);if(!c)return 0;
 if(!c->frame.scripted||""", """ c=read&&read->spatial?ActorFaceFrameReadPose(input,now,current,ctx,read):
  ActorFaceFrameRead(input,now,current,ctx);
 if(!c)return 0;
 if(!c->frame.scripted||""")


def extend_eye(files):
    name = "src/game/gsc_host/g_cod1_actor_look_host.inc"
    text = (ROOT / name).read_text(encoding="utf-8")
    text = change(text, "static int ActorLookPrepareQuery(C1ALCall*c,C1ActorPoseRead*read){",
                  """static int ActorLookPrepareQuery(C1ALCall*c,C1ActorPoseRead*read,
 const GscSpatialNativeRequest*spatial){""")
    text = change(text, "  if(!ActorPoseReadBegin(&c->entity,c->now,read))return 0;c->poseRead=read;return 1;",
                  """  if(spatial&&(!ActorScriptedClockSelected(c->lease.actorIndex)||
     !G_Cod1GscSpatialRequestCurrent(spatial,c->current,c->ctx)))spatial=NULL;
  if(!ActorPoseReadBegin(&c->entity,c->now,spatial,c->current,c->ctx,read))return 0;
  c->poseRead=read;
  return 1;""")
    assert text.count("ActorLookPrepareQuery(&c,&read)") == 3
    text = text.replace("ActorLookPrepareQuery(&c,&read)", "ActorLookPrepareQuery(&c,&read,NULL)", 2)
    text = change(text, "ActorLookPrepareQuery(&c,&read)", "ActorLookPrepareQuery(&c,&read,input)")
    text = change(text, "typedef struct {cod1ActorRecord_t actor;gentity_t body;} C1ALEyeSnapshot;",
                  """typedef struct {
 cod1ActorRecord_t actor;gentity_t body;
 C1ActorPoseRead read;C1ActorEyeCache cache;uint64_t lookSerial;
} C1ALEyeSnapshot;
static int ActorEyeComplete(void*context,const GscSpatialNativeResult*reply){
 C1ALEyeSnapshot*s=context;
 const C1ActorPoseRead*read=&s->read;
 const cod1ActorLease_t*lease=&s->cache.lease;
 cod1ActorReadPhase_t phase;
 int ok=0;
 /* Final VM validation may run callbacks after the GAME wrapper returns.
  * The stack borrow has ended. Compare its sealed GAME state without
  * invoking external code or following the old request/context pointers. */
 if(reply&&reply->kind==GSC_SPATIAL_RESULT_VECTOR&&!memcmp(reply->vector,s->cache.origin,12)&&
    s->lookSerial==cod1ActorLookOperation.serial&&!cod1ActorLookOperation.busy&&
    !cod1ActorLookOperation.cancelled&&ActorLeaseValid(lease)&&
    s->cache.tick==level.time&&G_Cod1GscActorReadPhase(&phase)&&ActorPoseReadResourcesCurrent(read)&&
    ActorPoseReadRowAllowed(cod1GenericActors+lease->actorIndex,s->cache.tick,read,&phase,1)&&
    R242ExactATRBytesEqual(cod1Actors+lease->actorIndex,&s->actor,sizeof(s->actor))&&
    R242ExactATRBytesEqual(g_entities+lease->entity.slot,&s->body,sizeof(s->body))){
  cod1ActorEyes[lease->actorIndex]=s->cache;
  ok=1;
 }
 free(s);
 return ok;
}""")
    text = change(text, " if(!hit){memset(&next,0,sizeof(next));next.lease=c.lease;next.valid=1;next.tick=c.now;memcpy(next.origin,reply.vector,12);*cache=next;}",
                  """ if(!hit){
  memset(&next,0,sizeof(next));next.lease=c.lease;next.valid=1;next.tick=c.now;
  memcpy(next.origin,reply.vector,12);
  if(c.poseRead&&c.poseRead->spatial){
   s->read=*c.poseRead;s->cache=next;s->lookSerial=c.serial;
   s->read.spatial=NULL;s->read.spatialCurrent=NULL;s->read.spatialContext=NULL;
   if(!G_Cod1GscSpatialStageCompletion(input,current,ctx,ActorEyeComplete,s,sizeof(*s)))goto done;
   s=NULL;
  }else *cache=next;
 }""")
    files[name] = text


def all_sources():
    files = {"src/game/cod1_gsc/" + name: text for name, text in prior.sources().items()}
    files.update(prior.game_sources())
    extend_vm(files)
    extend_game_bridge(files)
    extend_pose_reader(files)
    extend_eye(files)
    return files


def write_patch(path, files):
    chunks = []
    for name, text in files.items():
        current = ROOT / name
        old = current.read_text(encoding="utf-8") if current.exists() else ""
        chunks.extend(difflib.unified_diff(old.splitlines(True), text.splitlines(True),
                     fromfile="a/" + name if current.exists() else "/dev/null", tofile="b/" + name))
    path.write_text("".join(chunks), encoding="utf-8", newline="\n")


if __name__ == "__main__":
    write_patch(Path(sys.argv[1]), all_sources())
