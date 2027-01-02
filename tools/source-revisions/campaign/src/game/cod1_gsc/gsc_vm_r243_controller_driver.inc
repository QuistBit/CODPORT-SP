#include "../state9_result.h"
#include "gsc_map_ordinary_source.h"
/* Additive selected-frontdoor buffer guard; old public storage ABI stays
 * untouched. All owned separately allocated VM/IR banks are covered. */
int gsc_runtime_r243_controller_storage_separate(const GscRuntime*r,const void*p,size_t n){
 const GscProgram*g;int i;
 if(!r||r243_source_private(r,p,n)||!gsc_runtime_storage_separate(r,p,n))return 0;g=r->program;
 if(!g||Cod1ModelStringOverlap(p,n,g,sizeof(*g)))return 0;
 if(r->stack_program.words){
  const StackProgram *code=&r->stack_program;
  if(Cod1ModelStringOverlap(p,n,code->words,(size_t)code->capacity*sizeof(*code->words))||
     Cod1ModelStringOverlap(p,n,code->entry,((size_t)g->func_count+1)*sizeof(*code->entry))||
     Cod1ModelStringOverlap(p,n,code->locals,(size_t)code->function_count*sizeof(*code->locals)))return 0;
 }
#define C1CTRL_BANK(field,capacity) if(Cod1ModelStringOverlap(p,n,g->field,(size_t)g->capacity*sizeof(*g->field)))return 0
 C1CTRL_BANK(expr,expr_capacity);C1CTRL_BANK(code,code_capacity);C1CTRL_BANK(loops,loop_capacity);
 C1CTRL_BANK(whiles,while_capacity);C1CTRL_BANK(do_whiles,do_while_capacity);C1CTRL_BANK(switches,switch_capacity);C1CTRL_BANK(cases,case_capacity);
 C1CTRL_BANK(funcs,func_capacity);C1CTRL_BANK(modules,module_capacity);C1CTRL_BANK(dev_blocks,dev_capacity);C1CTRL_BANK(strings,string_capacity);
#undef C1CTRL_BANK
 /* An address outside both allocation ranges cannot intersect any
  * parameter or local-name bank. Keep the exact walk for holes, a changed
  * or incomplete directory and every ambiguous range. */
 i=0;
 if(controller_owners_may_overlap(&g->parameter_owners,g->func_count,p,n)||
    (r->stack_program.function_count&&
     (r->stack_program.function_count!=g->func_count||
      r->stack_owner_layouts!=r->stack_program.locals||
      controller_owners_may_overlap(&r->stack_name_owners,r->stack_program.function_count,p,n))))
 for(i=0;i<g->func_count;i++){
  if(Cod1ModelStringOverlap(p,n,g->funcs[i].params,(size_t)g->funcs[i].params_capacity*sizeof(*g->funcs[i].params)))return 0;
  if(i<r->stack_program.function_count){
   const StackLocalLayout *layout=r->stack_program.locals+i;
   if(Cod1ModelStringOverlap(p,n,layout->names,(size_t)layout->capacity*sizeof(*layout->names)))return 0;
  }
 }
 if(results_pool_overlap(r,p,n))return 0;
 if(classic_frames_private(r,p,n))return 0;
 i=0;
 if(!r->lifetime_enabled||controller_owners_may_overlap(&r->task_owners,r->task_count,p,n))
 for(i=0;i<r->task_count;i++){const Task*t=task_at(r,i);
  if(Cod1ModelStringOverlap(p,n,t,sizeof(*t))||Cod1ModelStringOverlap(p,n,t->results,t->results?sizeof(*t->results):0))return 0;}
 return gsc_native_registry_storage_separate(r->native_registry,p,n);
}

/* Fixed selected controller prefix. Per-actor retained references block Task
 * REUSE only: they do not suppress real safe-point GC or root dead Values. */
int gsc_runtime_select_r243_scripted_controller(GscRuntime*r,const GscActorScriptedControllerHost*h){
 return gsc_runtime_select_r243_controller_with_cleanup(r,h,NULL);
}
int gsc_runtime_select_r243_controller_with_cleanup(GscRuntime*r,const GscActorScriptedControllerHost*input,GscControllerSelectWithCleanup select){
 GscActorScriptedControllerHost h;
 if(!r||!input||r->started||r->advancing||r->executing_task||r->task_count||r->error[0]||
    r->r243_controller_enabled||r->r243s_profile.enabled||
    (r->program&&r->program->r243s_requested)||!r->r243_scripted_start_enabled||!r->r243_thread_entities_enabled||
    !gsc_runtime_r237_frame_buckets_selected(r)||!gsc_runtime_r243_controller_storage_separate(r,input,sizeof(*input)))return 0;
 h=*input;if(!h.init_return||!h.select_main||!h.animation_step||!h.normal_update)return 0;
 r->r243_controller=h;r->r243_select_with_cleanup=select;r->r243_controller_enabled=1;r->r243_next_main_receipt=1;return 1;
}
typedef struct {
 GscRuntime*r;GscActorScriptedControllerHost host;GscControllerSelectWithCleanup select;GscActorControllerRequest q;
 GscMapExecutionCertificate map,animationMap;const GscActorControllerRequest*input;
 uint64_t instance,catalog,time_root;int now,bucket,checking,cancelled;
} R243ControllerLease;

/* Ownership of ONE entry-returned reference during this frontdoor. This is
 * private VM state, not an actor-ready flag or a general host capability. */
typedef struct {
 R243ControllerLease*lease;R243ControllerMainOwner*owner;
 GscActorControllerSelection selection;R243ControllerMainOwner owner_seal;
 Task*pending;Task*claimed_task;uint64_t claimed_serial,claimed_receipt;
 int armed,claimed,initial_stop,ordinary_source;
 Task*running;uint64_t runningSerial;int runningFunction;uint32_t linkedMain;
 R243ControllerMainOwner*updating;R243ControllerMainOwner updateSeal;
 int contact;
 /* GAME exposes 10-bit entity slots. A controller UPDATE may touch
  * several different brushes but can consume each allocation only once. */
 uint32_t contactSlots[GSC_MAP_ENTITY_SLOTS/32];
} R243MainCapture;

/* First member is the capture identity. Protect the complete enclosing call
 * through every configured callback, including before/after source offers. */
typedef struct {
 R243MainCapture capture;R243ControllerLease lease;GscActorControllerRequest copied;
} R243ControllerCall;

static int r243_controller_scope(const R243ControllerLease*l){
 GscRuntime*r=l?l->r:NULL;
 return r&&r237_owner_current(r,l->time_root)&&r->r243_controller_enabled&&r->r243_controller_busy&&!l->cancelled&&!r->error[0]&&
  r->array_token==l->instance&&r->animation_namespace.identity==l->catalog&&r->now_ms==l->now&&
  r->r237_frame_generation==l->q.frame_generation&&!r->r237_frame_open&&
  l->select==r->r243_select_with_cleanup&&!memcmp(&r->r243_controller,&l->host,sizeof(l->host))&&!memcmp(l->input,&l->q,sizeof(l->q))&&
  !memcmp(&r->anim_data,&l->animationMap,sizeof(l->animationMap));
}
static int r243_controller_current(void*context){
 R243ControllerLease*l=context;GscRuntime*r=l->r;int ok;R243MainCapture*cap,saved;
 if(!r243_controller_scope(l))return 0;
 if(l->checking){l->cancelled=1;return rfail(r,0,"controller current reentered");}
 cap=r->r243_controller_capture;
 if(!cap||r->r243_controller_capture_bytes!=sizeof(R243ControllerCall)||cap->lease!=l)
  return rfail(r,0,"controller capture scope unavailable");
 saved=*cap;l->checking=1;
 ok=anim_data_current(r,NULL)&&r243_controller_scope(l)&&animation_namespace_scope(r)&&
    r243_controller_scope(l)&&state_entity_live(r,&l->q.entity)==1&&r243_controller_scope(l);
 if(ok){r->entity_certificate_busy=1;ok=l->map.current(l->map.receipt)==1;r->entity_certificate_busy=0;}
 l->checking=0;
 if(r->r243_controller_capture!=cap||r->r243_controller_capture_bytes!=sizeof(R243ControllerCall)||memcmp(cap,&saved,sizeof(saved))){
  l->cancelled=1;return rfail(r,0,"controller retained-reference scope changed during callback");
 }
 return ok&&r243_controller_scope(l);
}
typedef struct {
 Task*task;uint64_t serial;
 GscEntityMethodHost host;
 const GscEntityRef*receiver;GscEntityRef entity;
 uint32_t method;int count;
 const GscStringCastValue*input;
 GscStringCastValue values[MAX_PARAMS];
} R243MapMethod;
typedef struct {
 R243ControllerLease*lease;int(*run_current)(void*);void*run_context;
 R243MapMethod method;
} R243ControllerStep;
/* A synchronous notice may wake an ordinary script inside animation STEP.
 * Keep the dispatch and controller proofs common to all such reads. */
static const R243ControllerLease*r243_controller_wake_current(const GscRuntime*r){
 const R243ControllerStep*s=r->r243_source_step_owner;
 const R243ControllerLease*l=r->r243_source_step_lease;
 return r->r243_source_step_active&&s&&r->r243_source_step_owner_bytes==sizeof(*s)&&
    l&&r->r243_source_step_lease_bytes==sizeof(*l)&&s->lease==l&&l->r==r&&
    !l->checking&&!r->r243_source_failed&&!r->r243_source_dispatch&&!r->r402_source_dispatch&&
    r->r243_actor_script_scope&&r->advancing&&r->executing_task&&r->execution_budget&&
    r243_controller_scope(l)?l:NULL;
}
static int r243_controller_side_current(const GscRuntime*r,const GscEntityRef*owner,int kind){
 const R243ControllerLease*l=r243_controller_wake_current(r);
 return l&&(kind==GSC_MAP_WAKE_GAZE||kind==GSC_MAP_WAKE_FACE||kind==GSC_MAP_WAKE_EYE_POSE)&&
    GscMapWakeSource(l->q.locomotion_source,kind)&&state_ref_equal(owner,&l->q.entity);
}
static int r243_controller_look_current(const GscRuntime*r,const GscEntityRef*owner){
 return r243_controller_side_current(r,owner,GSC_MAP_WAKE_GAZE);
}
/* A vehicle hit by a shot can run its own script before the shooter's
 * STEP returns. It may read its own model, never act as the controller.
 * GAME independently checks the vehicle row in both host callbacks. */
static int r243_controller_vehicle_tag_current(const GscRuntime*r,const GscEntityRef*owner,const void*lease){
 const R243ControllerLease*l=r243_controller_wake_current(r);
 const Task*t=r->executing_task;
 return l&&l==lease&&l->q.entity.epoch==owner->epoch&&l->q.entity.slot!=owner->slot&&
    t->serial&&t->status==TASK_READY&&!t->context_retired&&!t->map_path_main&&
    t->depth>0&&t->depth<=MAX_FRAMES&&t->initial_self.kind==V_ENTITY&&
    state_ref_equal(&t->initial_self.entity,owner)&&t->frames[t->depth-1].self.kind==V_ENTITY&&
    state_ref_equal(&t->frames[t->depth-1].self.entity,owner);
}
static int r243_controller_step_current(void*context){
 R243ControllerStep*s=context;
 return s&&r243_controller_current(s->lease)&&s->lease->r->r243_actor_script_scope&&
  s->lease->r->advancing&&!s->lease->r->executing_task&&s->lease->r->execution_budget&&!s->lease->r->r243_source_failed;
}

/* Readonly VM->Session bridge only. This does not permit writes, reentry,
 * GAME mutation, source dispatch or any other private input address. */
int gsc_runtime_r243_controller_request_input(const GscRuntime*r,const void*p,size_t n,
 int(*current)(void*),void*context){
 const R243MainCapture*c;const R243ControllerLease*l;
 if(!r||!p||n!=sizeof(GscActorControllerRequest)||
    !(c=r->r243_controller_capture)||r->r243_controller_capture_bytes!=sizeof(R243ControllerCall)||
    !(l=c->lease)||l!=(const R243ControllerLease*)((const unsigned char*)c+offsetof(R243ControllerCall,lease))||
    p!=&l->q||l->r!=r||l->checking||!r243_controller_scope(l))return 0;
 if(current==r243_controller_current&&context==l)return 1;
 if(current==r243_controller_step_current&&context==r->r243_source_step_owner&&
    r->r243_source_step_active&&r->r243_source_step_owner_bytes==sizeof(R243ControllerStep)){
  const R243ControllerStep*s=context;
  return s&&s->lease==l&&r->r243_actor_script_scope&&r->advancing&&!r->executing_task&&r->execution_budget&&!r->r243_source_failed;
 }
 return 0;
}

/* The mapped SELECT/UPDATE command has already proved that q is
 * the live VM request. Only the exact controller reader is eligible.
 * A script, animation step or foreign validator may enter arbitrary
 * code and must keep the original GAME fences. No callbacks here. */
#if defined(COD1_GSC_TEST_WIP) && COD1_GSC_TEST_WIP && defined(COD1_GSC_EVAL_SCOPE) && COD1_GSC_EVAL_SCOPE
int gsc_runtime_controller_local(const GscRuntime *r,const void *session,
    const GscActorControllerRequest *q,int (*current)(void *),void *context){
    extern GscActivationReader gsc_session_actor_program_activation(const GscRuntime *,
        const GscReadOnlyContext *,void *,int (*)(void *,const GscEntityRef *),const GscEntityRef *);
    const R243ControllerLease *l=context;
    if(!r||!q||!l||current!=r243_controller_current||!session||
       r->executing_task||!r->advancing||r->native_readonly_scan!=1||
       r->entities.user!=session||r->entity_certificate_busy||r->entity_prepare_busy||
       r->animation_namespace_busy||r->placed_cohort||r->r55_breakdown_scope||
       r->stack_program.words||!r->anim_data_enabled||!r->animation_namespace_enabled||
       r->animation_refs_enabled||!gsc_runtime_r243_controller_request_input(r,q,sizeof(*q),current,context)||
       l->map.current!=r->readonly_context.map.current||l->map.receipt!=r->readonly_context.map.receipt)
        return 0;
    return gsc_session_actor_program_activation(r,&r->readonly_context,r->entities.user,
        r->entities.validate,&q->entity)!=NULL;
}
#endif
#include "gsc_vm_map_controller.inc"
#include "gsc_vm_map_main.inc"
static int r243_controller_step_run(void*context){
 R243ControllerStep*s=context;
 return r243_controller_step_current(s)&&s->run_current(s->run_context)==1&&r243_controller_step_current(s);
}
static int r243_controller_step_notify(void*context,const GscEntityRef*owner,const char*event,const char*payload){
 R243ControllerStep*s=context;Value v;char name[128];size_t n;int count;GscRuntime*r=s->lease->r;
 if(!owner||!event||!payload||!r243_controller_step_current(s)||!state_ref_equal(owner,&s->lease->q.entity))return 0;
 for(n=0;n<sizeof(name)&&event[n];n++){}if(!n||n==sizeof(name))return 0;memcpy(name,event,n+1);
 memset(&v,0,sizeof(v));v.kind=V_STRING;
 for(n=0;n<sizeof(v.str)&&payload[n];n++){}if(n==sizeof(v.str))return 0;memcpy(v.str,payload,n+1);
 if(event_owner_live(r,owner)!=1||!r243_controller_step_current(s))return 0;
 /* This is the same actual payload scheduler primitive used by native notify,
  * within the owned phase6 scope; it queues, and does not execute, waiters. */
 count=payload_deliver_selected(r,owner,name,&v,1,0,NULL);
 return count>=0&&r243_controller_step_current(s);
}
static int r243_step_source_take(void*context,const GscActorAnimationRequest*q,int(*f)(void*),void*x,GscActorSourceAnimationReceipt*out){
 R243ControllerStep*s=context;GscRuntime*r=s->lease->r;
 if(!r243_controller_scope(s->lease))return r243_source_fail(r);return r243_source_take(r,s,q,f,x,out);
}
static int r243_step_source_claim(void*context,const GscActorAnimationRequest*q,int(*f)(void*),void*x,GscActorSourceAnimationReceipt*out){
 R243ControllerStep*s=context;GscRuntime*r=s->lease->r;R243SourceAnimationDispatch*d=r->r243_source_dispatch;
 if(!r243_controller_scope(s->lease)||!d||!out||!gsc_runtime_r243_controller_storage_separate(r,out,sizeof(*out))||
    !r243_source_receipt_current(r,s,&d->receipt,q,f,x,1))return r243_source_fail(r);
 *out=d->receipt;return 1;
}
static int r243_step_source_current(void*context,const GscActorSourceAnimationReceipt*receipt,const GscActorAnimationRequest*q,int(*f)(void*),void*x){
 R243ControllerStep*s=context;GscRuntime*r=s->lease->r;
 return r243_controller_scope(s->lease)&&r243_source_receipt_current(r,s,receipt,q,f,x,0);
}
static int r402_step_source_take(void*context,const GscActorLookRequest*q,int(*f)(void*),void*x,GscActorSourceLookReceipt*out){
 R243ControllerStep*s=context;GscRuntime*r=s->lease->r;
 if(!r243_controller_scope(s->lease))return r402_source_fail(r);return r402_source_take(r,s,q,f,x,out);
}
static int r402_step_source_claim(void*context,const GscActorLookRequest*q,int(*f)(void*),void*x,GscActorSourceLookReceipt*out){
 R243ControllerStep*s=context;GscRuntime*r=s->lease->r;R402SourceLookDispatch*d=r->r402_source_dispatch;
 if(!r243_controller_scope(s->lease)||!d||!out||!gsc_runtime_r243_controller_storage_separate(r,out,sizeof(*out))||
    !r402_source_receipt_current(r,s,&d->receipt,q,f,x,1))return r402_source_fail(r);
 *out=d->receipt;return 1;
}
static int r402_step_source_current(void*context,const GscActorSourceLookReceipt*receipt,const GscActorLookRequest*q,int(*f)(void*),void*x){
 R243ControllerStep*s=context;GscRuntime*r=s->lease->r;
 return r243_controller_scope(s->lease)&&r402_source_receipt_current(r,s,receipt,q,f,x,0);
}
static int r243_controller_phase6_step(void*context,int(*run_current)(void*),void*run_context){
 R243ControllerLease*l=context;R243ControllerStep step={0};GscActorControllerAnimationServices api;char error[384];int ok;
 step.lease=l;step.run_current=run_current;step.run_context=run_context;
 memset(&api,0,sizeof(api));api.source.context=&step;api.source.take=r243_step_source_take;api.source.claim=r243_step_source_claim;api.source.current=r243_step_source_current;
 api.sourceLook.context=&step;api.sourceLook.take=r402_step_source_take;api.sourceLook.claim=r402_step_source_claim;api.sourceLook.current=r402_step_source_current;
 api.context=&step;api.current=r243_controller_step_current;api.run_current=r243_controller_step_run;api.notify=r243_controller_step_notify;
 if(!r243_controller_step_current(&step))return 0;error[0]=0;
 l->r->r243_source_step_lease=l;l->r->r243_source_step_lease_bytes=sizeof(*l);
 l->r->r243_source_step_api=&api;l->r->r243_source_step_api_bytes=sizeof(api);
 l->r->r243_source_failed=0;l->r->r243_source_step_active=1;l->r->r243_source_step_owner=&step;l->r->r243_source_step_owner_bytes=sizeof(step);
 ok=l->host.animation_step(l->host.user,&l->q,&api,error,sizeof(error),r243_controller_step_current,&step);
 l->r->r243_source_step_active=0;l->r->r243_source_step_owner=NULL;l->r->r243_source_step_owner_bytes=0;
 l->r->r243_source_step_lease=l->r->r243_source_step_api=NULL;
 l->r->r243_source_step_lease_bytes=l->r->r243_source_step_api_bytes=0;
 if(!r243_controller_step_current(&step))return 0;
 if(ok!=1)return rfail(l->r,0,"actual phase6 animation service refused: %s",error);
 return 1;
}
static int r243_main_owner_current(R243ControllerLease*l,const R243ControllerMainOwner*o){
 GscRuntime*r=l->r;Task*t=o->task;int ok;
 if(!o->used||o->runtime!=r->array_token||o->actor_serial!=l->q.actor_serial||
    !state_ref_equal(&o->entity,&l->q.entity)||!t||!t->retained_owner_refs||t->serial!=o->task_serial||
    memcmp(&o->map,&l->map,sizeof(o->map))||!r243_controller_current(l))return 0;
 r->entity_certificate_busy=1;ok=o->certificate.current(&o->certificate.owner,o->certificate.serial)==1;r->entity_certificate_busy=0;
 return ok&&r243_controller_current(l);
}

static int r243_main_task_owned(const GscRuntime*r,const Task*t,uint64_t serial){
 if(!r||!t||!serial)return 0;
 /* Physical membership BEFORE dereferencing any supplied Task pointer. */
 return task_member(r,t)&&t->serial==serial&&t->retained_owner_refs!=0;
}
#include "gsc_vm_map_step.inc"
static int r243_scripted_sequence_ended(const R243ControllerLease*,const R243ControllerMainOwner*,int);
#include "gsc_vm_map_update.inc"
#include "gsc_vm_map_touch.inc"
/* No certificate/resource/current or allocator callback in this transfer. */
static int r243_controller_entry_retained(void*context,Task*t,const GscEntityScriptRun*run){
 R243MainCapture*c=context;R243ControllerLease*l=c?c->lease:NULL;GscRuntime*r=l?l->r:NULL;
 R243ControllerMainOwner*o;unsigned i;int found=0;
 if(!r||r->r243_controller_capture!=c||r->r243_controller_capture_bytes!=sizeof(R243ControllerCall)||
    !r243_controller_scope(l)||!c->armed||c->claimed||!c->owner||!run||c->pending!=t||
    !run->task_serial||!state_ref_equal(&run->entity,&l->q.entity))return 0;
 for(i=0;i<32;i++)if(c->owner==r->r243_controller_main+i){found=1;break;}
 if(!found||c->owner->used||!r243_main_task_owned(r,t,run->task_serial)||
    t->retained_owner_refs!=1||t->host_entry_pins||
    memcmp(&t->certificate,&c->selection.certificate,sizeof(t->certificate))||
    memcmp(&t->map_certificate,&l->map,sizeof(t->map_certificate))||
    t->initial_self.kind!=V_ENTITY||!state_ref_equal(&t->initial_self.entity,&l->q.entity)||
    ((!c->selection.selection_serial)!=!!c->initial_stop)||r->r243_next_main_receipt==UINT64_MAX)return 0;
 o=c->owner;memset(o,0,sizeof(*o));o->used=1;o->initial_stop=c->initial_stop;o->ordinary_source=c->ordinary_source;o->entity=l->q.entity;o->actor_serial=l->q.actor_serial;
 if(c->ordinary_source==GSC_MAP_CUSTOM)o->custom=l->q.custom;
 o->runtime=l->instance;o->selection=c->selection.selection_serial;o->receipt=r->r243_next_main_receipt++;
 o->task=t;o->task_serial=run->task_serial;o->certificate=c->selection.certificate;o->map=l->map;
 c->owner_seal=*o;c->claimed_task=t;c->claimed_serial=t->serial;c->claimed_receipt=o->receipt;
 c->claimed=1;c->pending=NULL;return 1;
}
/* Storage teardown of only THIS new transfer. A failed unchanged call owns
 * no new reference and cannot revoke a historical MAIN. No gameplay current
 * callback is required after an Actor/map retirement. A release is not cancel. */
static void r243_main_capture_abort(R243MainCapture*c){
 GscRuntime*r;Task*t;uint64_t serial;int i,owner_found=0;
 if(!c||!c->lease||(r=c->lease->r)==NULL)return;
 t=c->claimed?c->claimed_task:c->pending;
 serial=c->claimed?c->claimed_serial:0;
 if(t){
  /* Pending capture has no saved serial: authenticate physical membership
   * once, then use its current birth identity without another directory scan. */
  if(!c->claimed ? (task_member(r,t)&&t->serial&&t->retained_owner_refs) : r243_main_task_owned(r,t,serial))
   --t->retained_owner_refs;
  else if(!r->error[0])rfail(r,0,"retained MAIN storage release identity changed");
 }
 if(c->claimed){
  for(i=0;i<32;i++)if(c->owner==r->r243_controller_main+i){owner_found=1;break;}
  if(owner_found&&c->owner->used&&c->owner->receipt==c->claimed_receipt&&
     c->owner->task==c->claimed_task&&c->owner->task_serial==c->claimed_serial)
   memset(c->owner,0,sizeof(*c->owner));
  else if(!r->error[0])rfail(r,0,"new MAIN receipt changed before storage release");
 }
 c->pending=NULL;c->claimed_task=NULL;c->claimed=0;c->armed=0;
}

/* One select call owns the old reference and fixes its map, entity and H.
 * Only the accepted GAME selection can ask this VM service to discharge it. */
typedef struct {
 R243ControllerLease *lease;
 R243ControllerMainOwner *owner,seal;
 int next,busy,failed;
} R243MainReplacement;

/* A returned MAIN has no continuation. Its live descendants can still
 * own killanimscript endons. Remember each actual recipient before the
 * notify and verify the corresponding retirement without waking the root. */
typedef struct {
 Task*task;
 uint64_t serial,insertion,stamp;
 int queued,wake;
} R243MapEndon;
static int r243_map_collect_endons(GscRuntime*r,const Task*root,const GscEntityRef*owner,
 R243MapEndon*saved,int capacity){
 int i,count=0;
 for(i=0;i<r->task_count;i++){
  Task*t=task_at(r,i);
  if(!t||t==root||t->status==TASK_DEAD||t->map_path_main!=root->serial||
     !endon_matches_owner(r,t,owner,"killanimscript",0))continue;
  if(!r243_map_family_member(root,t)||t->host_entry_pins||!t->serial)return 0;
  if(saved){
   R243MapEndon*entry;
   if(count>=capacity)return 0;
   entry=saved+count;entry->task=t;entry->serial=t->serial;
   entry->insertion=t->r237_insertion;entry->stamp=t->r243_time_root_incarnation;
   entry->queued=t->r237_enqueued;entry->wake=t->wake_ms;
  }
  ++count;
 }
 return count;
}
static int r243_map_endons_retired(const GscRuntime*r,const R243MapEndon*saved,int count){
 int i;
 if(!saved||count<=0)return 0;
 for(i=0;i<count;i++){
  const R243MapEndon*entry=saved+i;
  const Task*t=entry->task;
  if(!task_member(r,t)||t->serial!=entry->serial||t->status!=TASK_DEAD||
     !t->context_retired||t->depth||t->endon_count||t->retained_owner_refs||t->host_entry_pins||
     t->r237_enqueued!=entry->queued||t->wake_ms!=entry->wake||
     t->r237_insertion!=entry->insertion||t->r243_time_root_incarnation!=entry->stamp)return 0;
 }
 return 1;
}
/* SET 6 can follow a normal return or this MAIN's own death endon,
 * after its last killanimscript subscriber has gone away. 57080 still
 * notifies the entity and releases the handle. Only this replacement can
 * use an empty recipient set. It never grants a task resume or transfer. */
static int r243_map_death_replaces_returned(const R243ControllerLease*l,const R243ControllerMainOwner*o){
 const GscRuntime*r=l->r;
 const Task*root=o->task;
 int i;
 if(!r->map_actor_animations_enabled||!r->endon_enabled||l->q.locomotion_source!=GSC_MAP_DEATH||
    !GscMapControllerSource(o->ordinary_source)||o->ordinary_source==GSC_MAP_DEATH||
    o->ordinary_source==GSC_MAP_PAIN||o->initial_stop||o->resumed_generation||
    !o->used||!o->selection||!o->receipt||!o->last_frame||l->q.frame_generation<2||
    o->last_frame!=l->q.frame_generation-1||!o->runtime||o->runtime!=l->q.runtime_identity||
    !o->actor_serial||o->actor_serial!=l->q.actor_serial||!state_ref_equal(&l->q.entity,&o->entity)||
    !r243_main_task_owned(r,root,o->task_serial)||root->map_path_main!=root->serial||
    root->status!=TASK_DEAD||root->depth||root->host_entry_pins||
    (root->context_retired?(root->context_retired!=1||o->death_endon_receipt!=o->receipt||root->endon_count):
                           o->death_endon_receipt!=0)||
    root->retained_owner_refs!=1||root->initial_self.kind!=V_ENTITY||
    !state_ref_equal(&root->initial_self.entity,&o->entity)||
    !o->certificate.current||o->certificate.serial!=o->actor_serial||
    !state_ref_equal(&o->certificate.owner,&o->entity)||!o->map.current||!o->map.receipt||
    memcmp(&root->certificate,&o->certificate,sizeof(o->certificate))||
    memcmp(&root->map_certificate,&o->map,sizeof(o->map))||memcmp(&l->map,&o->map,sizeof(o->map)))return 0;
 for(i=0;i<r->task_count;i++){
  const Task*t=task_at(r,i);
  if(!t)return 0;
  if(t==root||t->status==TASK_DEAD||t->map_path_main!=root->serial)continue;
  if(t->host_entry_pins||!r243_map_family_member(root,t)||
     endon_matches_owner(r,t,&o->entity,"killanimscript",0))return 0;
 }
 return 1;
}
/* A real end_sequence retires the task and clears its subscriptions.
 * The retained selection is the only remaining witness. Before POP it
 * belongs to the preceding frame, after POP to that frame's successor. */
static int r243_sequence_retired(const GscRuntime*r,const R243ControllerMainOwner*o,uint64_t frame,int resumed){
 const Task*t=o->task;
 return r->map_actor_animations_enabled&&r->endon_enabled&&r->r243_controller_enabled&&
    o->used&&!o->initial_stop&&o->selection&&o->receipt&&o->actor_serial&&
    o->sequence_end_receipt==o->receipt&&!o->death_endon_receipt&&frame>1&&
    (resumed?(o->resumed_generation==frame&&o->last_frame==frame):
             (!o->resumed_generation&&o->last_frame==frame-1))&&
    o->runtime&&o->runtime==r->array_token&&r243_main_task_owned(r,t,o->task_serial)&&
    t->status==TASK_DEAD&&t->context_retired==1&&!t->depth&&!t->host_entry_pins&&
    t->retained_owner_refs==1&&!t->endon_count&&t->initial_self.kind==V_ENTITY&&
    state_ref_equal(&t->initial_self.entity,&o->entity)&&
    o->certificate.current&&o->certificate.serial==o->actor_serial&&
    state_ref_equal(&o->certificate.owner,&o->entity)&&o->map.current&&o->map.receipt&&
    !memcmp(&o->certificate,&t->certificate,sizeof(o->certificate))&&
    !memcmp(&o->map,&t->map_certificate,sizeof(o->map));
}
static int r243_scripted_retired(const R243ControllerLease*l,const R243ControllerMainOwner*o,int resumed){
 return !o->ordinary_source&&r243_sequence_retired(l->r,o,l->q.frame_generation,resumed)&&
    !o->task->map_path_main&&o->actor_serial==l->q.actor_serial&&state_ref_equal(&o->entity,&l->q.entity)&&
    o->runtime==l->q.runtime_identity&&!memcmp(&l->map,&o->map,sizeof(o->map));
}
static int r243_scripted_sequence_ended(const R243ControllerLease*l,const R243ControllerMainOwner*o,int resumed){
 return r243_scripted_retired(l,o,resumed)&&
    (resumed?(GscMapOrdinarySource(l->q.locomotion_source)&&l->q.locomotion_source!=GSC_MAP_DEATH&&
              l->q.locomotion_source!=GSC_MAP_PAIN):!l->q.locomotion_source);
}
/* An end_sequence can leave live descendants with a separate
 * killanimscript subscription. Count only verified members of this root.
 * The replacement must retire each actual recipient before release. */
static int r243_custom_sequence_ended(const GscRuntime*r,const R243ControllerMainOwner*o,
 uint64_t frame,int resumed,int*pending){
 const Task*root=o->task;
 int i,count=0;
 if(o->ordinary_source!=GSC_MAP_CUSTOM||frame!=r->r237_frame_generation||
    !r243_sequence_retired(r,o,frame,resumed)||!function_identity_valid(r,&o->custom)||
    root->map_path_main!=root->serial||root->event[0]||root->event_scope!=EVENT_LEVEL)return 0;
 for(i=0;i<r->task_count;i++){
  const Task*t=task_at(r,i);
  if(!t)return 0;
  if(t==root||t->status==TASK_DEAD||t->map_path_main!=root->serial)continue;
  if(t->host_entry_pins||!r243_map_family_member(root,t))return 0;
  if(endon_matches_owner(r,t,&o->entity,"killanimscript",0))++count;
 }
 if(pending)*pending=count;
 return 1;
}
static int r243_sequence_release(const R243ControllerLease*l,const R243ControllerMainOwner*o,int*pending){
 /* A SET 10 may follow end_sequence in the same script wave. EXIT9
  * then replaces the cancelled waiter directly, without a POP or a
  * resumed base. Require the exact retired task and current callable
  * on both sides of killanimscript delivery. */
 if(!o->ordinary_source&&!o->resumed_generation&&l->q.locomotion_source==GSC_MAP_CUSTOM)
  return l->q.frame_generation==l->r->r237_frame_generation&&
    function_identity_valid(l->r,&l->q.custom)&&r243_scripted_retired(l,o,0);
 if(!o->ordinary_source)return r243_scripted_sequence_ended(l,o,1);
 if(o->actor_serial!=l->q.actor_serial||!state_ref_equal(&o->entity,&l->q.entity)||
    o->runtime!=l->q.runtime_identity||memcmp(&l->map,&o->map,sizeof(o->map)))return 0;
 /* The reverse handoff also occurs. A scripted MAIN can take over
  * directly after end_sequence cancelled a custom MAIN. Its request
  * has no ordinary source or callable. Validate the outgoing callable
  * on the retained owner and retire its actual children in both phases. */
 if(!l->q.locomotion_source){
  static const GscActorCallable empty={0};
  return !memcmp(&l->q.custom,&empty,sizeof(empty))&&
     r243_custom_sequence_ended(l->r,o,l->q.frame_generation,0,pending);
 }
 return GscMapOrdinarySource(l->q.locomotion_source)&&l->q.locomotion_source!=GSC_MAP_DEATH&&
    l->q.locomotion_source!=GSC_MAP_PAIN&&!memcmp(&l->q.custom,&o->custom,sizeof(o->custom))&&
    r243_custom_sequence_ended(l->r,o,l->q.frame_generation,1,pending);
}
static int r243_replace_main(void *context,int phase,uint64_t selection,int (*fence)(void*),void *game){
 R243MainReplacement *x=context;
 R243ControllerLease *l;
 R243ControllerMainOwner *o;
 GscRuntime *r;
 Task *t;
 int matched,ok=0,kill_endon=0,j,queued,wake;uint64_t insertion,stamp;
 int children=0,finishedOverlay=0,finishedAtDeath=0,sequenceEnded=0;
 const char*stage="old handle";
 R243MapEndon*saved=NULL;
 if(!x)return 0;
 if(x->busy||x->failed||phase!=x->next||phase<0||phase>1||!fence){x->failed=1;return 0;}
 x->busy=1;l=x->lease;r=l->r;o=x->owner;
 if(!o||!o->used||selection!=o->selection||!o->receipt||memcmp(o,&x->seal,sizeof(*o))||
    !r->event_payloads_enabled||!r->endon_enabled||!r->r237_frame_buckets_enabled||
    r->executing_task||r->r237_frame_open||r237_bucket(r)!=l->now||
    !r243_main_task_owned(r,o->task,o->task_serial)||!r243_main_owner_current(l,o)||!fence(game)||
    x->failed||memcmp(o,&x->seal,sizeof(*o))||!r243_main_task_owned(r,o->task,o->task_serial))goto done;
 t=o->task;stage="outgoing task or endon";
 /* Initial stop owns an endon, whereas scripted MAIN owns an ordinary
  * waiter. Both are real native57080 recipients; the runtime gate is not a
  * task-status test. Keep unsupported receiver domains closed. */
 if(o->ordinary_source==GSC_MAP_CUSTOM&&o->resumed_generation&&
    (o->resumed_generation!=l->q.frame_generation||o->last_frame!=l->q.frame_generation||
     !GscMapOrdinarySource(l->q.locomotion_source)||l->q.locomotion_source==GSC_MAP_DEATH||
     l->q.locomotion_source==GSC_MAP_PAIN||
      (!o->sequence_end_receipt&&!r243_map_overlay_finished(r,t,GSC_MAP_CUSTOM))))goto done;
 if(o->sequence_end_receipt){
   if(!r243_sequence_release(l,o,&children))goto done;
   sequenceEnded=1;
 }else if(o->ordinary_source&&!o->initial_stop&&t->status==TASK_DEAD){
  if(r243_map_overlay_finished(r,t,o->ordinary_source))finishedOverlay=1;
  else if(!r243_map_returned_main(r,t,o->ordinary_source)||
          !(children=r243_map_collect_endons(r,t,&l->q.entity,NULL,0))){
   if(!r243_map_death_replaces_returned(l,o))goto done;
   finishedAtDeath=1;
  }
 }else if(o->initial_stop||o->ordinary_source){
  if((o->initial_stop&&o->selection)||t->status==TASK_DEAD||t->context_retired)goto done;
  for(j=0;j<t->endon_count;j++)if(t->endon[j].scope==EVENT_ENTITY&&
     state_ref_equal(&t->endon[j].owner,&l->q.entity)&&!strcmp(t->endon[j].event,"killanimscript"))kill_endon++;
  if(kill_endon!=1)goto done;
 }else if(t->status!=TASK_EVENT||t->event_scope!=EVENT_ENTITY||strcmp(t->event,"killanimscript")||
    !state_ref_equal(&t->event_owner,&l->q.entity))goto done;
 if(t->retained_owner_refs!=1||t->host_entry_pins||r237_bucket(r)!=l->now||!r237_owner_current(r,l->time_root))goto done;
 if(phase==1){
  if(children){
   saved=calloc((size_t)children,sizeof(*saved));
   if(!saved||r243_map_collect_endons(r,t,&l->q.entity,saved,children)!=children)goto done;
  }
  stage="killanimscript delivery";
  /* Native 57080: deliver zero arguments on this entity at H, before unref. */
  queued=t->r237_enqueued;wake=t->wake_ms;insertion=t->r237_insertion;stamp=t->r243_time_root_incarnation;
  matched=entity_notify_internal(r,&l->q.entity,"killanimscript");
  if(matched<0||r->error[0]||x->failed||!r243_controller_scope(l)||!fence(game)||
     x->failed||memcmp(o,&x->seal,sizeof(*o))||!r243_main_task_owned(r,t,x->seal.task_serial)||
     t->retained_owner_refs!=1||r237_bucket(r)!=l->now)goto done;
  stage="recipient retirement";
  if(finishedOverlay||finishedAtDeath||sequenceEnded){
   int live=0;
   if(!(sequenceEnded?r243_sequence_release(l,o,&live):
        finishedOverlay?r243_map_overlay_finished(r,t,o->ordinary_source):r243_map_death_replaces_returned(l,o))||
      live||(children&&!r243_map_endons_retired(r,saved,children))||
      t->r237_enqueued!=queued||t->wake_ms!=wake||t->r237_insertion!=insertion||
      t->r243_time_root_incarnation!=stamp)goto done;
  }else if(children){
   if(t->status!=TASK_DEAD||t->context_retired||t->depth||t->host_entry_pins||
      t->r237_enqueued!=queued||t->wake_ms!=wake||t->r237_insertion!=insertion||
      t->r243_time_root_incarnation!=stamp||!r243_map_endons_retired(r,saved,children))goto done;
  }else if(kill_endon){
   /* Actual endon retirement leaves inert queue metadata on DEAD tasks.
    * The scheduler visits READY/SLEEP only. Preserve that metadata exactly;
    * do not dequeue or force a continuation while releasing the reference. */
   if(t->status!=TASK_DEAD||!t->context_retired||t->depth||t->endon_count||
      t->r237_enqueued!=queued||t->wake_ms!=wake||t->r237_insertion!=insertion||t->r243_time_root_incarnation!=stamp)goto done;
  }else if(matched<1||t->status!=TASK_READY||!t->r237_enqueued||t->wake_ms!=l->now||
           t->r243_time_root_incarnation!=l->time_root)goto done;
  --t->retained_owner_refs;
  if(children||finishedAtDeath)G_Printf("[map MAIN cleanup] tick=%d owner=%u root=%llu ended=%d woken=%d\n",
     l->now,l->q.entity.slot,(unsigned long long)t->serial,children,matched);
  if(kill_endon)G_Printf("[395 MAIN cleanup] tick=%d owner=%u task=%llu endonDead=1 refs=1->0 ordinaryWoken=%d\n",
      l->now,l->q.entity.slot,(unsigned long long)t->serial,matched);
  memset(o,0,sizeof(*o));x->seal.task=NULL;

 }
 ++x->next;ok=1;
done:
 if(!ok&&r->map_actor_animations_enabled)
  G_Printf("[map MAIN] refused phase=%d stage=%s owner=%u/%u old=%d next=%d task=%llu matchedEndons=%d\n",
           phase,stage,l->q.entity.slot,l->q.entity.generation,x->seal.ordinary_source,
           l->q.locomotion_source,(unsigned long long)x->seal.task_serial,children);
 free(saved);x->busy=0;if(!ok)x->failed=1;return ok;
}

int gsc_runtime_r243_controller_prefix(GscRuntime*r,const GscEntityRef*input,uint64_t actor_serial,uint64_t generation,
 const GscMapExecutionCertificate*map,GscActorControllerPrefixRun*out){
 R243ControllerCall call;R243ControllerLease*l=&call.lease;GscActorControllerSelection selection;GscEntityScriptEntry entry;
 GscEntityScriptRun run;R243ControllerMainOwner*owner=NULL;R243MainCapture*capture=&call.capture;
 GscActorControllerPrefixRun result;char error[384];int i,ok=0,present=-1,frontier;
 GscActorControllerRequest*copied=&call.copied;
 R243MainReplacement replacement={0};GscMainReplacementService service={0};
 if(!r||!input||!map||!out||!r->r243_controller_enabled||r->r243_controller_busy||r237_busy(r)||
    !r->started||r->error[0]||r->r243_controller_capture||!r237_owner_current(r,r->r237_frame_time_root)||r->r237_frame_open||r237_bucket(r)!=r->now_ms||
    !gsc_runtime_r243_controller_storage_separate(r,input,sizeof(*input))||!gsc_runtime_r243_controller_storage_separate(r,out,sizeof(*out))||
    Cod1ModelStringOverlap(input,sizeof(*input),out,sizeof(*out))||Cod1ModelStringOverlap(map,sizeof(*map),out,sizeof(*out)))return 0;
 memset(&call,0,sizeof(call));copied->entity=*input;copied->actor_serial=actor_serial;copied->frame_generation=generation;
 copied->runtime_identity=r->array_token;copied->catalog_identity=r->animation_namespace.identity;copied->now_ms=r->now_ms;
 memset(l,0,sizeof(*l));l->r=r;l->host=r->r243_controller;l->select=r->r243_select_with_cleanup;l->q=*copied;l->input=copied;
 l->map=*map;l->animationMap=r->anim_data;l->instance=r->array_token;l->catalog=r->animation_namespace.identity;
 l->time_root=r->r237_frame_time_root;l->now=r->now_ms;l->bucket=r237_bucket(r);
 if(!l->map.receipt||!l->map.current||!l->q.actor_serial||!l->q.frame_generation||l->q.frame_generation!=r->r237_frame_generation||
    l->q.runtime_identity!=l->instance||l->q.catalog_identity!=l->catalog||l->q.now_ms!=l->now)return 0;
 memset(capture,0,sizeof(*capture));capture->lease=l;
 r->r243_controller_capture=capture;r->r243_controller_capture_bytes=sizeof(call);
 r->r243_controller_busy=1;r->advancing=1;
 if(!r243_controller_current(l))goto done;
 for(i=0;i<32;i++)if(r->r243_controller_main[i].used&&state_ref_equal(&r->r243_controller_main[i].entity,&l->q.entity)){
  owner=r->r243_controller_main+i;break;}
 if(owner&&(owner->last_frame>=l->q.frame_generation||!r243_main_owner_current(l,owner)))goto done;
 if(!owner){for(i=0;i<32;i++)if(!r->r243_controller_main[i].used){owner=r->r243_controller_main+i;break;}}
 if(!owner||r->r243_next_main_receipt==UINT64_MAX)goto done;
 memset(&selection,0,sizeof(selection));error[0]=0;
 if(l->select&&owner->used){
  replacement.lease=l;replacement.owner=owner;replacement.seal=*owner;
  service.context=&replacement;service.run=r243_replace_main;
 }
 if((l->select?l->select(l->host.user,&l->q,&selection,error,sizeof(error),r243_controller_current,l,service.run?&service:NULL):
    l->host.select_main(l->host.user,&l->q,&selection,error,sizeof(error),r243_controller_current,l))!=1){
  rfail(r,0,"controller select prefix refused: %s",error);goto done;}
 if(!r243_controller_current(l)||!selection.selection_serial||selection.certificate.serial!=l->q.actor_serial||
    !selection.certificate.current||!state_ref_equal(&selection.certificate.owner,&l->q.entity))goto done;
 if(replacement.failed||replacement.busy||
    (service.run&&(selection.source_changed?replacement.next!=2:replacement.next!=0)))goto done;
 if(selection.source_changed){
  if(owner->used){rfail(r,0,"replacement MAIN cleanup remains outside selected fresh prefix");goto done;}
  memset(&entry,0,sizeof(entry));entry.entity=l->q.entity;strcpy(entry.module,"animscripts/scripted");strcpy(entry.function,"main");
  /* Store actual returned MAIN reference at571E1, before animation/advance.
   * Publication of a completed public transition remains at the final gate. */
  capture->owner=owner;capture->selection=selection;capture->armed=1;
  r->advancing=0;
  i=r243_actor_script_phase6_owned_hook(r,l->q.frame_generation,&entry,&selection.certificate,&l->map,
      r243_controller_phase6_step,l,&run,&capture->pending,r243_controller_entry_retained,capture);
  r->advancing=1;if(!i)goto done;
  if(!capture->claimed||capture->pending||owner->task_serial!=run.task_serial||
     !r243_controller_current(l))goto done;
 }else if(!owner->used||owner->selection!=selection.selection_serial){rfail(r,0,"unchanged native source has no owned MAIN task");goto done;}
 if(!r243_main_owner_current(l,owner))goto done;
 if(owner->task->status==TASK_DEAD||owner->sequence_end_receipt){
  if(selection.source_changed||!r243_scripted_sequence_ended(l,owner,0)){
   rfail(r,0,"terminal MAIN lacks a retained scripted endon");goto done;}
  copied->ended_selection=l->q.ended_selection=owner->selection;
 }
 error[0]=0;frontier=-1;
 if(r->map_actor_animations_enabled){
  capture->updating=owner;memcpy(&capture->updateSeal,owner,sizeof(*owner));
 }
 i=l->host.normal_update(l->host.user,&l->q,&frontier,error,sizeof(error),r243_controller_current,l);
 if(r->map_actor_animations_enabled){
  if(capture->updating!=owner||capture->contact==1||memcmp(owner,&capture->updateSeal,sizeof(*owner)))i=0;
  capture->updating=NULL;
 }
 if(i!=1||
    (frontier!=GSC_ACTOR_CONTROLLER_STATE9_TAIL_HELD&&frontier!=GSC_ACTOR_CONTROLLER_RESUMED4_THINK_HELD&&frontier!=C1_STATE9_EMPTY_CONTACT_RETURNED&&frontier!=C1_STATE9_TOWER_CONTACT_RETURNED&&frontier!=C1_STATE9_MAP_TOUCH_RETURNED)||
    ((frontier==C1_STATE9_MAP_TOUCH_RETURNED)!=(capture->contact==2))||
     !r243_main_owner_current(l,owner)||
     (l->q.ended_selection&&(frontier!=GSC_ACTOR_CONTROLLER_RESUMED4_THINK_HELD||
       owner->selection!=l->q.ended_selection||!r243_scripted_sequence_ended(l,owner,0)))){
  if(!r->error[0])rfail(r,0,"normal controller prefix refused: %s",error);goto done;}
 present=frontier==GSC_ACTOR_CONTROLLER_STATE9_TAIL_HELD||frontier==C1_STATE9_EMPTY_CONTACT_RETURNED||frontier==C1_STATE9_TOWER_CONTACT_RETURNED||frontier==C1_STATE9_MAP_TOUCH_RETURNED;
 /* Only the just-completed normal UPDATE can grant a second dispatch.
  * The grant is part of the retained owner and dies with it. */
 owner->resumed_generation=r->map_actor_animations_enabled&&
   frontier==GSC_ACTOR_CONTROLLER_RESUMED4_THINK_HELD?l->q.frame_generation:0;
 owner->last_frame=l->q.frame_generation;memset(&result,0,sizeof(result));result.entity=l->q.entity;
 result.actor_serial=l->q.actor_serial;result.selection_serial=owner->selection;result.main_receipt=owner->receipt;
 result.task_serial=owner->task_serial;result.source_changed=selection.source_changed;
 result.main_status=l->q.ended_selection?GSC_ACTOR_MAIN_SEQUENCE_ENDED:GSC_ACTOR_MAIN_ACTIVE;
 result.frontier=frontier;result.record_present=present;ok=1;
done:
 if(!ok)r243_main_capture_abort(capture);
 r->r243_controller_capture=NULL;r->r243_controller_capture_bytes=0;
 r->advancing=0;r->r243_controller_busy=0;
 if(ok)*out=result;else if(!r->error[0])rfail(r,0,"controller prefix ownership retired; committed native effects retained");
 return ok;
}

/* Same reference owner as selected scripted MAIN. The fixed stop entry is
 * admitted by the existing stationary GAME caller; its actual Task is handed
 * off by the interpreter, never discovered by scanning tasks. Selection zero
 * explicitly means pre-selection ownership, not a fabricated native category.
 * No source request, queue, notification or frame time is changed here. */
int gsc_runtime_initial_stop_main(GscRuntime*r,const GscEntityExecutionCertificate*input,
 const GscMapExecutionCertificate*map,GscEntityScriptRun*out){
 R243ControllerCall call;R243ControllerLease*l=&call.lease;R243MainCapture*c=&call.capture;
 GscEntityExecutionCertificate cert;GscEntityScriptEntry entry={0};GscEntityScriptRun run={0};
 R243ControllerMainOwner*owner=NULL;int i,ok=0;
 if(!r||!input||!map||!out||!r->r243_controller_enabled||!r->r243_select_with_cleanup||
    r->r243_controller_busy||r->r243_controller_capture||r237_busy(r)||!r->started||r->error[0]||
    r->advancing||r->executing_task||r->entity_entry_depth||r->entity_sequence_busy||
    !r237_owner_current(r,r->r237_frame_time_root)||r->r237_frame_open||r237_bucket(r)!=r->now_ms||
    !gsc_runtime_r243_controller_storage_separate(r,input,sizeof(*input))||
    !gsc_runtime_r243_controller_storage_separate(r,map,sizeof(*map))||
    !gsc_runtime_r243_controller_storage_separate(r,out,sizeof(*out))||
    Cod1ModelStringOverlap(input,sizeof(*input),out,sizeof(*out))||
    Cod1ModelStringOverlap(map,sizeof(*map),out,sizeof(*out)))return 0;
 cert=*input;if(!cert.serial||!cert.current||!cert.owner.epoch||!cert.owner.generation||
    !map->receipt||!map->current||!r->r237_frame_generation||r->r243_next_main_receipt==UINT64_MAX)return 0;
 memset(&call,0,sizeof(call));call.copied.entity=cert.owner;call.copied.actor_serial=cert.serial;
 call.copied.runtime_identity=r->array_token;call.copied.catalog_identity=r->animation_namespace.identity;
 call.copied.frame_generation=r->r237_frame_generation;call.copied.now_ms=r->now_ms;
 l->r=r;l->host=r->r243_controller;l->select=r->r243_select_with_cleanup;l->q=call.copied;l->input=&call.copied;
 l->map=*map;l->animationMap=r->anim_data;l->instance=r->array_token;l->catalog=r->animation_namespace.identity;
 l->time_root=r->r237_frame_time_root;l->now=r->now_ms;l->bucket=r237_bucket(r);c->lease=l;
 r->r243_controller_capture=c;r->r243_controller_capture_bytes=sizeof(call);r->r243_controller_busy=1;
 if(!r243_controller_current(l))goto done;
 for(i=0;i<32;i++){
  if(r->r243_controller_main[i].used&&state_ref_equal(&r->r243_controller_main[i].entity,&cert.owner))goto done;
  if(!r->r243_controller_main[i].used&&!owner)owner=r->r243_controller_main+i;
 }
 if(!owner)goto done;
 c->owner=owner;c->selection.certificate=cert;c->initial_stop=1;c->armed=1;
 entry.entity=cert.owner;strcpy(entry.module,"animscripts/stop");strcpy(entry.function,"main");
 if(!execute_entity_values_owned_map_r243(r,&entry,&cert,&l->map,NULL,0,&run,&c->pending,NULL)||
    !r243_controller_entry_retained(c,c->pending,&run)||!r243_controller_current(l)||
    memcmp(input,&cert,sizeof(cert))||memcmp(map,&l->map,sizeof(*map))||
    !r243_main_owner_current(l,owner)||
    (run.status!=GSC_ENTITY_ENTRY_WAITING&&run.status!=GSC_ENTITY_ENTRY_SLEEPING))goto done;
 /* The real entry and callback-free retained transfer have returned. Its
  * Task comes from that owner; this caller is genuinely quiet, with no
  * interpreter/result/host borrow and no invented advancing/budget scope. */
 if(!stack_wait_queue_suspend_quiet(r,owner->task,l->time_root))goto done;
 owner->last_frame=l->q.frame_generation;
 G_Printf("[395 initial MAIN] tick=%d owner=%u task=%llu receipt=%llu retained=1 status=%d\n",
  l->now,cert.owner.slot,(unsigned long long)run.task_serial,(unsigned long long)owner->receipt,run.status);
 *out=run;ok=1;
done:
 if(!ok)r243_main_capture_abort(c);
 r->r243_controller_capture=NULL;r->r243_controller_capture_bytes=0;r->r243_controller_busy=0;
 return ok;
}
