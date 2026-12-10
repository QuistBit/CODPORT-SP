"""Add an exact closed phase6 controller bucket receipt to E0310."""
from pathlib import Path
import importlib.util
import sys

ROOT = Path.cwd()
previous = ROOT / "docs/optimization/native-game-runtime/evidence/iteration-0308/proposal_sources.py"
spec = importlib.util.spec_from_file_location("e0310_proposal", previous)
prior = importlib.util.module_from_spec(spec)
spec.loader.exec_module(prior)
change = prior.change

VM = "src/game/cod1_gsc/"
GAME = "src/game/gsc_host/"


def all_sources():
    files = prior.all_sources()
    name = VM + "gsc_spatial_borrow.h"
    text = change(files[name], "typedef struct {\n uint64_t dispatch", """/* The controller actor owns the running bucket, independently of the
 * spatial request's receiver. Times here are in the VM domain. */
typedef struct {
 GscEntityRef owner;
 uint64_t actor_serial,catalog_identity;
 int previous_ms,bucket_ms;
} GscSpatialControllerRead;
typedef struct {
 uint64_t dispatch""")
    assert "GscSpatialControllerRead;" in text
    files[name] = change(text, " GscSpatialNativeRequest request;", " GscSpatialNativeRequest request;\n GscSpatialControllerRead controller;")

    name = VM + "gsc_fixture.c"
    files[name] = change(files[name], "                    struct GscSpatialDispatch*spatial_dispatch;uint64_t spatial_next_dispatch;",
                        """                    struct GscSpatialDispatch*spatial_dispatch;uint64_t spatial_next_dispatch;
                    const struct R243ControllerStep*r243_spatial_bucket_step;""")

    name = VM + "gsc_vm_spatial_natives.inc"
    text = change(files[name], '#include "gsc_spatial_borrow.h"', """#include "gsc_spatial_borrow.h"
static int r243_spatial_controller_read(const GscRuntime*,GscSpatialControllerRead*);""")
    text = change(text, " GscRuntime*r=d?d->r:NULL;Task*t=d?d->task:NULL;", """ GscRuntime*r=d?d->r:NULL;Task*t=d?d->task:NULL;
 GscSpatialControllerRead controller;""")
    text = change(text, "  d->input&&!memcmp(d->input,&d->receipt.request,sizeof(*d->input));",
                  """  d->input&&!memcmp(d->input,&d->receipt.request,sizeof(*d->input))&&
  (!d->receipt.controller.actor_serial||
   (r243_spatial_controller_read(r,&controller)&&!memcmp(&controller,&d->receipt.controller,sizeof(controller))));""")
    files[name] = change(text, "    dispatch.receipt.request=request;r->spatial_dispatch=&dispatch;",
                         """    if(kind==GSC_SPATIAL_GET_EYE&&r->r243_spatial_bucket_step)
        (void)r243_spatial_controller_read(r,&dispatch.receipt.controller);
    dispatch.receipt.request=request;r->spatial_dispatch=&dispatch;""")

    name = VM + "gsc_vm_r243_actor_script_context.inc"
    text = (ROOT / name).read_text(encoding="utf-8")
    files[name] = change(text, """static int r243_actor_script_run_current(void *context){
    R243ActorScriptScope *s=context;GscRuntime *r=s->runtime;
    if(r->executing_task||r->entity_method_busy||r->entity_field_busy||
       r->entity_prepare_busy||r->entity_certificate_busy||r->entity_inheritance_busy)
        return rfail(r,0,"reentrant actor-script current-bucket call");
    if(!r243_actor_script_scope_current(s))return 0;
    if(!r237_drain_bucket(r,&r->r237_frame_budget))return 0;
    return r243_actor_script_scope_current(s);
}""", """/* An issued controller is visible only to Tasks actually dispatched by this
 * drain. Scope-current callbacks and the later exclusive tail see no offer. */
static int r243_actor_script_drain_current(R243ActorScriptScope*s,const struct R243ControllerStep*step){
    GscRuntime*r=s->runtime;int ok;
    if(r->r243_spatial_bucket_step||r->executing_task||r->entity_method_busy||r->entity_field_busy||
       r->entity_prepare_busy||r->entity_certificate_busy||r->entity_inheritance_busy)
        return rfail(r,0,"reentrant actor-script current-bucket call");
    if(!r243_actor_script_scope_current(s))return 0;
    r->r243_spatial_bucket_step=step;
    ok=r237_drain_bucket(r,&r->r237_frame_budget);
    r->r243_spatial_bucket_step=NULL;
    return ok&&r243_actor_script_scope_current(s);
}
static int r243_actor_script_run_current(void *context){
    return r243_actor_script_drain_current(context,NULL);
}""")

    name = VM + "gsc_vm_r243_controller_driver.inc"
    text = (ROOT / name).read_text(encoding="utf-8")
    text = change(text, """typedef struct {
 R243ControllerLease*lease;int(*run_current)(void*);void*run_context;
} R243ControllerStep;""", """typedef struct R243ControllerStep {
 R243ControllerLease*lease;int(*run_current)(void*);void*run_context;
} R243ControllerStep;""")
    files[name] = change(text, """static int r243_controller_step_run(void*context){
 R243ControllerStep*s=context;
 return r243_controller_step_current(s)&&s->run_current(s->run_context)==1&&r243_controller_step_current(s);
}""", """static int r243_controller_step_run(void*context){
 R243ControllerStep*s=context;
 if(!r243_controller_step_current(s))return 0;
 if(s->run_current!=r243_actor_script_run_current)
  return s->run_current(s->run_context)==1&&r243_controller_step_current(s);
 return r243_actor_script_drain_current(s->run_context,s)&&r243_controller_step_current(s);
}

/* Pure: prove the actual issued closed-frame drain without calling GAME,
 * replaying current, or consuming either of the source-command grants. */
static int r243_spatial_controller_read(const GscRuntime*r,GscSpatialControllerRead*out){
 const R243ControllerStep*step=r->r243_spatial_bucket_step;
 const R243ActorScriptScope*scope;const R243ControllerLease*lease;
 GscSpatialControllerRead read;int bucket;
 if(!step||r->r243_source_step_owner!=step||r->r243_source_step_owner_bytes!=sizeof(*step)||
    !r->r243_source_step_active||r->r243_source_failed||!r->executing_task||
    !r->r243_actor_script_scope||!r->advancing||r->execution_budget!=&r->r237_frame_budget||
    step->run_current!=r243_actor_script_run_current||!(scope=step->run_context)||!(lease=step->lease)||
    r->r243_source_step_lease!=lease||lease->r!=r||lease->checking||!r243_controller_scope(lease)||
    scope->runtime!=r||scope->instance!=lease->instance||scope->frame!=lease->q.frame_generation||
    scope->time_root!=lease->time_root||scope->host_ms!=lease->now||scope->previous_ms!=r->r243_previous_host_ms||
    scope->certificate.serial!=lease->q.actor_serial||!lease->q.actor_serial||
    !state_ref_equal(&scope->certificate.owner,&lease->q.entity))return 0;
 bucket=r237_bucket((GscRuntime*)r);
 if(bucket<scope->previous_ms||bucket>scope->host_ms)return 0;
 memset(&read,0,sizeof(read));read.owner=lease->q.entity;read.actor_serial=lease->q.actor_serial;
 read.catalog_identity=lease->catalog;read.previous_ms=scope->previous_ms;read.bucket_ms=bucket;
 *out=read;
 return 1;
}""")

    name = "src/game/g_cod1_spatial_borrow.h"
    files[name] = change(files[name], "#endif", """/* Physical provenance of an issued closed controller bucket. The Actor
 * receiver, resource ownership, sealed row and all clock permits are separate. */
typedef struct {
 GscSpatialControllerRead controller;
 uint64_t runtime,generation;
 int now,previousTime,gameFrame;
} cod1SpatialControllerRead_t;
int G_Cod1GscSpatialControllerRead(const GscSpatialNativeRequest*,int(*)(void*),void*,cod1SpatialControllerRead_t*);
#endif""")
    name = GAME + "g_cod1_training_turret_host.inc"
    files[name] = change(files[name], "int G_Cod1GscSpatialStageCompletion(", """int G_Cod1GscSpatialControllerRead(const GscSpatialNativeRequest*q,int(*f)(void*),void*x,
 cod1SpatialControllerRead_t*out){
 const GscTestSpatialLease*l=gscTestSpatialActive;
 cod1SpatialControllerRead_t read;
 if(!out||!G_Cod1GscSpatialRequestCurrent(q,f,x)||q->kind!=GSC_SPATIAL_GET_EYE||
    l->receipt.vm.frame_open||!l->receipt.vm.frame_generation||!l->receipt.vm.controller.actor_serial||
    level.framenum!=l->gameFrame||level.previousTime!=l->previousTime||
    (int64_t)level.time-level.previousTime!=(int64_t)l->clock.logical-l->receipt.vm.controller.previous_ms||
    CAR_Overlap(out,sizeof(*out),l,sizeof(*l))||
    !GscTestTurretBuffers(q,sizeof(*q),out,sizeof(*out),NULL,0))return 0;
 memset(&read,0,sizeof(read));read.controller=l->receipt.vm.controller;
 read.runtime=l->receipt.vm.runtime_identity;read.generation=l->receipt.vm.frame_generation;
 read.now=l->clock.actual;read.previousTime=l->previousTime;read.gameFrame=l->gameFrame;
 *out=read;
 return 1;
}
int G_Cod1GscSpatialStageCompletion(""")
    return files


if __name__ == "__main__":
    prior.write_patch(Path(sys.argv[1]), all_sources())
