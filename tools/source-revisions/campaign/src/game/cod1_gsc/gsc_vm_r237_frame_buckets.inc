/* Explicit R237 scheduler. Native evidence: original 45DFA0 inserts at the
 * bucket head, 468BB0 selects/unlinks that head and re-reads it, 4695B0 drains
 * current VMpubTime, and 46ACA0 drains [old,target), leaving target untouched.
 * A monotonic insertion identity models those links without changing legacy
 * birth serials. This is not the original serialized stack interpreter. */
int gsc_program_select_r237_frame_buckets(GscProgram *g){
 if(!g||g->invalid||g->linked||g->r237_frame_buckets_selected||g->frame_cadence_selected)return 0;
 g->r237_frame_buckets_selected=1;return 1;
}
static int r237_busy(const GscRuntime *r){
 return r->r243_time_root_teardown||r->advancing||r->executing_task||r->r243_actor_script_scope||r->hud_elements_busy||r->entity_prepare_busy||
 r->entity_certificate_busy||r->entity_sequence_busy||r->entity_inheritance_busy||
 r->entity_field_busy||r->entity_method_busy;
}
int gsc_runtime_select_r237_frame_buckets(GscRuntime *r){
 if(!r||r->started||r237_busy(r)||r->task_count||r->error[0]||r->r237_frame_buckets_enabled||
 !r->program->r237_frame_buckets_selected||r->frame_cadence_enabled)return 0;
 r->r237_frame_buckets_enabled=1;r->r237_next_insertion=1;return 1;
}
int gsc_runtime_r237_frame_buckets_selected(const GscRuntime *r){
 return r&&r->program&&r->program->r237_frame_buckets_selected&&r->r237_frame_buckets_enabled&&!r->error[0];
}
/* A synchronous observer only. The caller still owns the method lease,
 * the receiver and the final post-callback test. No task enumeration. */
int gsc_runtime_actor_frame_current(const GscRuntime *r,const GscProgram *program,
                                    uint64_t runtime,uint64_t generation,int logical) {
    return runtime && generation && gsc_runtime_r237_frame_buckets_selected(r) &&
        r->program==program && r->array_token==runtime && r->now_ms==logical &&
        r->r237_frame_open && r->r237_frame_generation==generation &&
        r->executing_task && r->executing_task->status!=TASK_DEAD &&
        r237_owner_current(r,r237_owner_stamp(r));
}
int gsc_runtime_r237_frame_view(const GscRuntime *r,GscR237FrameView *out){
 GscR237FrameView v;
 if(!out||!gsc_runtime_r237_frame_buckets_selected(r)||!r237_owner_current(r,r237_owner_stamp(r))||!gsc_runtime_storage_separate(r,out,sizeof(*out)))return 0;
 memset(&v,0,sizeof(v));v.host_now_ms=r->now_ms;v.vm_bucket_ms=r237_bucket(r);
 v.frame_open=r->r237_frame_open;v.frame_generation=r->r237_frame_generation;*out=v;return 1;
}
#include "gsc_vm_r237_queue_admission.inc"
#include "gsc_r237_profile53.h"
static uint64_t r237_profile_begin53(GscR237Profile53 *p){return p&&p->clock?p->clock():0;}
static void r237_profile_end53(GscR237Profile53 *p,unsigned stage,uint64_t start){
 uint64_t end;if(!p)return;
 ++p->calls[stage];end=p->clock?p->clock():0;
 if(!start||!end||end<start){++p->clock_failures;return;}
 p->ticks[stage]+=end-start;
}
/* Original wait_value4645F3: nonnegative float seconds must be strictly
 * below FLOAT16777 at55B8C8. FMUL1000 stores FLOAT32, then PC53 adds2^-30
 * before nearest-even FISTP. Animation cadence's <=1-second domain is not a
 * script-wait limit. Keep its helper/legacy lanes unchanged; widen only this
 * explicit scheduler. Zero delay and24-bit wrap remain held by the caller. */
static int r237_wait_milliseconds(uint32_t seconds,uint32_t *out){
 cod1AnimationTimelinePolicy_t policy={53,0};cod1TimelineDyadic_t result,epsilon;
 uint32_t ms;uint64_t integer,remainder,half;int shift;
 if(!out||seconds>=UINT32_C(0x46831200))return 0;
 if(seconds<=UINT32_C(0x3f800000))return Cod1TimelineWaitMilliseconds(seconds,&policy,out);
 if(!Cod1TimelineMultiplyExtended(Cod1TimelineBits(seconds),Cod1TimelineBits(UINT32_C(0x447a0000)),&policy,&result)||
 !Cod1TimelineStore(result,0,&ms))return 0;
 epsilon.magnitude=1;epsilon.exponent=-30;epsilon.sign=0;
 if(!Cod1TimelineAddExtended(Cod1TimelineBits(ms),epsilon,&policy,&result)||result.sign)return 0;
 if(result.exponent>=0){
  if(result.exponent>=31||result.magnitude>(UINT32_MAX>>result.exponent))return 0;
  integer=result.magnitude<<result.exponent;
 }else{
  shift=-result.exponent;if(shift>=64)return 0;
  integer=result.magnitude>>shift;remainder=result.magnitude&((UINT64_C(1)<<shift)-1);
  half=UINT64_C(1)<<(shift-1);integer+=remainder>half||(remainder==half&&(integer&1));
 }
 if(integer>INT32_MAX)return 0;*out=(uint32_t)integer;return 1;
}
/* Opcode 24 uses the current VM bucket for every thread. The host
 * advances [old,target), so a wait issued before the first frame can
 * resume one host tick after its exact deadline without adjusting it. */
static int r237_timed_wait(GscRuntime *r,Task *t,const Value *value,int line){
 uint32_t bits,delay;
 if(!float_arithmetic_number_bits(r,value,line,&bits))return 0;
 if(r->r243_same_bucket_wait_enabled&&bits==UINT32_C(0x80000000))bits=0;
 if(!r237_wait_milliseconds(bits,&delay)||(!delay&&!r->r243_same_bucket_wait_enabled)||delay>(uint32_t)(INT32_C(0xffffff)-r237_bucket(r)))
  return rfail(r,line,"R237 wait requires positive PC53 nearest nonwrapping deadline; zero-delay held");
 return r237_queue_offer(r,t,r237_bucket(r)+(int)delay,line);
}
#include "gsc_vm_r237_source_profile55.inc"
#include "gsc_vm_r237_breakdown55.inc"
static int r237_dispatch_task53(GscRuntime *r,Task *chosen,int *budget,uint64_t stamp,GscR237Profile53 *p){
 int ok;uint64_t t;
#ifdef GAMEDLL
 const uint64_t insertion=chosen->r237_insertion;
#endif
  if(!stack_wait_queue_resume(r,chosen,stamp))return 0;
  r237_queue_take(r,chosen);
  t=r237_profile_begin53(p);
  ok=refresh_state_context(r,chosen)&&refresh_wait_owner(r,chosen);
  if(ok&&!r237_owner_current(r,stamp))ok=rfail(r,0,"R237 time-root changed during queued certificate callbacks");
  r237_profile_end53(p,GSC53_TASK_GUARD,t);
  if(!ok)return 0;
#ifdef GAMEDLL
  if(r->r243_disarm_frame&&r->r243_disarm_frame==r->r237_frame_generation&&
     chosen->status==TASK_SLEEP&&chosen->retained_owner_refs&&chosen->map_path_main==chosen->serial){
   int hold=r243_run_handoff(r,chosen,stamp,insertion);
   if(hold)return hold>0;
  }
#endif
  if(chosen->status!=TASK_DEAD){
   const uint64_t dispatched_serial=chosen->serial;
   array_task_ready(r,chosen);
   if(chosen->event_scope==EVENT_ENTITY)clear_wait_owner(chosen);
   r->executing_task=chosen;
   configured_precache_dispatch_begin(r,chosen);
   if(r->r238_array_value_cow_enabled)r->array_dispatch_root=chosen;
   if(p&&p->source_breakdown)ok=r55_run_source_breakdown(r,chosen,budget,p);
   else if(p&&p->source_detail)ok=r55_run_source(r,chosen,budget,p);
   else {
    t=r237_profile_begin53(p);
    ok=run_selected_task(r,chosen,budget);
    r237_profile_end53(p,GSC53_SOURCE,t);
   }
   r->array_dispatch_root=NULL;r->array_next_scan=0;r->array_next_entry_scan=0;
   configured_precache_dispatch_end(r,chosen);
   r->executing_task=NULL;
   if(!r237_owner_current(r,stamp))return rfail(r,0,"R237 time-root changed during source continuation");
   if(!ok&&!(r->state_enabled&&chosen->status==TASK_DEAD&&!r->error[0]))return 0;
   if(chosen->status==TASK_READY)return rfail(r,0,"R237 continuation returned without a suspension");
   if(!stack_wait_queue_suspend(r,chosen,stamp)||!stack_event_queue_suspend(r,chosen,stamp))return 0;
   if(ok)task_results_suspend(r,chosen,dispatched_serial);
  }
  if(r->resources_enabled&&chosen->serial==r->resources_entry_serial)r->resources_closed=1;
  if(chosen->status==TASK_DEAD) {
  if(ok&&!chosen->host_entry_pins)task_results_finish(r,chosen);
  else task_results_clear(chosen);
 }
 return 1;
}
static int r237_dispatch_task(GscRuntime *r,Task *chosen,int *budget,uint64_t stamp){return r237_dispatch_task53(r,chosen,budget,stamp,NULL);}
#include "gsc_r237_queue_sync54.h"
#include "gsc_vm_r237_queue_shadow54.inc"
#include "gsc_vm_r237_dirty_audit54.inc"
#include "gsc_vm_r237_verified_choice54.inc"
static int r237_drain_bucket_core54(GscRuntime *r,int *budget,int (*expired)(void),int *next_pending,GscR237Profile53 *p){
 Task *chosen;int n,bucket,next,ok,before,indexed,visits,prefix;uint64_t stamp=r237_owner_stamp(r),timer53;R237QueueView39 view;
 while(!r->error[0]){
  if(!r237_queue_view39(r,&view)||view.stamp!=stamp)return rfail(r,0,"R237 drain time-root retired");
  /* No callbacks during this scan: cursor and task directory are stable. */
  bucket=view.bucket;next=INT32_MAX;chosen=NULL;
  timer53=r237_profile_begin53(p);
  if(p){++p->scans;if((unsigned)r->task_count>p->max_tasks)p->max_tasks=(unsigned)r->task_count;}
  visits=0;
  indexed=!p&&r237_live_choice(r,stamp,view.next,bucket,&chosen,&next,&visits);
  /* The R53 diagnostic lane and every fallback retain the independent scan.
   * For an immediate dispatch next is private and is discarded on reentry. */
  prefix=indexed?(int)r->live_queue.changes.slots:0;
  for(n=prefix;n<r->task_count;n++){
   Task *t=task_at(r,n);
   if(t->status!=TASK_READY&&t->status!=TASK_SLEEP)continue;
   if(t->r243_time_root_incarnation!=stamp||!t->r237_enqueued||!t->r237_insertion||t->wake_ms<bucket||t->wake_ms>INT32_C(0xffffff))
    {if(p)p->examined+=(uint64_t)n+1;r237_profile_end53(p,GSC53_SCAN,timer53);return rfail(r,0,"R237 pending task has invalid queue ownership");}
   if(t->wake_ms==bucket){
    if(chosen&&t->r237_insertion==chosen->r237_insertion){if(p)p->examined+=(uint64_t)n+1;r237_profile_end53(p,GSC53_SCAN,timer53);return rfail(r,0,"R237 duplicate queue insertion identity");}
    if(!chosen||t->r237_insertion>chosen->r237_insertion)chosen=t;
   }else if(t->wake_ms<next)next=t->wake_ms;
  }
  if(p)p->examined+=(uint64_t)n;
  r237_profile_end53(p,GSC53_SCAN,timer53);
  if(p&&p->queue_shadow){
   timer53=r237_profile_begin53(p);
   r237_shadow_compare54(r,stamp,bucket,chosen,next,p);
   r237_profile_end53(p,GSC53_QUEUE_SHADOW,timer53);
  }
  if(p&&r->r54_dirty_scope){
   timer53=r237_profile_begin53(p);
   r54_dirty_audit(r,stamp,bucket,chosen,next,p);
   r237_profile_end53(p,GSC53_QUEUE_DIRTY,timer53);
  }
  if(p&&p->queue_indexed){
   if(r54_verified_choice(r,stamp,bucket,&chosen,&next))++p->indexed_choices;
   else ++p->indexed_fallbacks;
  }
  if(!chosen){if(next_pending)*next_pending=next;return 1;}
  before=p?*budget:0;timer53=r237_profile_begin53(p);
  ok=r237_dispatch_task53(r,chosen,budget,stamp,p);
  if(p){++p->dispatches;if(before>*budget)p->budget_spent+=(uint64_t)((int64_t)before-*budget);}
  r237_profile_end53(p,GSC53_DISPATCH,timer53);
  if(!ok)return 0;
  if(expired && expired())return 2;
 }
 return 0;
}
#include "gsc_vm_r237_dirty_drain54.inc"
static int r237_drain_bucket(GscRuntime *r,int *budget){
 return r237_drain_bucket_slice53(r,budget,NULL,NULL,NULL);
}
static int r237_finish_operation53(GscRuntime *r,int ok,GscR237Profile53 *p){
 uint64_t t;
 /* A genuine bootstrap operation may finish before the configured root is
  * born. UNBORN grants nothing and remains armable only by the actual root. */
 if(r->configured_precache_phase!=CONFIGURED_PRECACHE_UNBORN)configured_precache_close(r);
 r->execution_budget=NULL;r->executing_task=NULL;r->advancing=0;
 if(!ok||r->error[0])return 0;
 t=r237_profile_begin53(p);endon_collect_retired(r);r237_profile_end53(p,GSC53_ENDON,t);
 t=r237_profile_begin53(p);ok=array_collect_safe_point(r);r237_profile_end53(p,GSC53_ARRAY,t);return ok;
}
static int r237_finish_operation(GscRuntime *r,int ok){return r237_finish_operation53(r,ok,NULL);}
/* GAME 1ED87 enters the cached map function synchronously. The ordinary
 * export7 frame runner later owns the other due/retained continuations. */
static int r237_run_start_root(GscRuntime *r,uint64_t serial){
 int n,budget=MAX_STEPS,ok;uint64_t stamp=r237_owner_stamp(r);
 if(!r->r237_start_draining||r->r237_frame_open||r->now_ms||r237_bucket(r)||!r237_owner_current(r,stamp))return 0;
 for(n=0;n<r->task_count;n++){
  Task *task=task_at(r,n);
  if(task->serial!=serial)continue;
  if(task->status!=TASK_READY||!task->r237_enqueued||!task->r237_insertion||
     task->r243_time_root_incarnation!=stamp||task->wake_ms!=0||task->depth!=1||
     task->frames[0].fn!=r->program->entry_fn)return rfail(r,0,"cached map entry changed before dispatch");
  r->advancing=1;r->execution_budget=&budget;
  if(r->map_model_start_root||r->map_model_start_stamp||!task->map_certificate.receipt||
     !task->map_certificate.current||task->serial!=r->resources_entry_serial)
      return r237_finish_operation(r,rfail(r,0,"cached root lacks a distinct current model scope"));
  if(r->map_start_loop_limit||r->map_start_loop_count)
      return r237_finish_operation(r,rfail(r,0,"stale initial dispatch budget"));
  /* Only the composed map invocation after the completed bootstrap.
   * Neither ordinary starts nor placed-cohort starts borrow this allowance.
   * Inline children inherit the very same budget address and loop count. */
  if(!r->placed_cohort&&r->bootstrap_returned&&r->r243_thread_start_enabled){
   budget=MAP_START_WORK;r->map_start_loop_limit=MAX_STEPS;
  }
  r->map_model_start_stamp=stamp;r->map_model_start_root=task;
  ok=r237_dispatch_task(r,task,&budget,stamp);
  r->map_start_loop_limit=r->map_start_loop_count=0;
  r->map_model_start_root=NULL;r->map_model_start_stamp=0;
  return r237_finish_operation(r,ok);
 }
 return rfail(r,0,"cached map entry missing");
}
static int r237_bootstrap_drain(GscRuntime *r){
 int budget=MAX_STEPS,ok;
 if(!r->r237_start_draining||r->r237_frame_open||r->now_ms||r237_bucket(r))return 0;
 r->advancing=1;r->execution_budget=&budget;ok=r237_drain_bucket(r,&budget);
 return r237_finish_operation(r,ok);
}
int gsc_r237_frame_begin(GscRuntime *r,int host_now,uint64_t *out_generation){
 uint64_t stamp;
 if(r&&r237_busy(r))return rfail(r,0,"reentrant R237 frame scheduler call");
 if(!out_generation||!gsc_runtime_r237_frame_buckets_selected(r)||!r->started||
 !gsc_runtime_storage_separate(r,out_generation,sizeof(*out_generation))||r->r237_frame_open||
 host_now<=r->now_ms||host_now<r237_bucket(r)||host_now>INT32_C(0xffffff)||r->r237_frame_generation==UINT64_MAX)return 0;
 stamp=r237_owner_stamp(r);if(!r237_owner_current(r,stamp))return 0;
 r->r243_previous_host_ms=r->now_ms;r->r237_frame_time_root=stamp;
 r->now_ms=host_now;r->r237_frame_target_ms=host_now;r->r237_frame_open=1;
 /* Exactly one pair of counters per accepted host generation. A work
  * unit includes expression pushes, reductions and continuation phases.
  * Those are not opcode 3B transfers. Keep the existing composed-map
  * work bound as well as MAX_STEPS for actual loop edges. Neither
  * counter restarts in a bucket, a split frame or closing Actor work. */
 r->r237_frame_loop_limit=flow_frame_domain(r)?MAX_STEPS:0;
 r->r237_frame_loop_count=0;
 r->r237_frame_budget=r->r237_frame_loop_limit?MAP_START_WORK:MAX_STEPS;
 r->r237_frame_generation++;*out_generation=r->r237_frame_generation;return 1;
}
static int r237_frame_valid(GscRuntime *r,uint64_t generation){
 R237QueueView39 view;
 return gsc_runtime_r237_frame_buckets_selected(r)&&r237_queue_view39(r,&view)&&view.stamp==r->r237_frame_time_root&&r->started&&r->r237_frame_open&&generation&&
 generation==r->r237_frame_generation&&view.bucket>=0&&view.bucket<=r->r237_frame_target_ms&&
 r->r237_frame_target_ms==r->now_ms&&r->r237_frame_target_ms<=INT32_C(0xffffff);
}
static int r237_frame_phase_slice53(GscRuntime *r,uint64_t generation,int exclusive,int (*expired)(void),GscR237Profile53 *p){
 int ok=1,next;
 if(r&&r237_busy(r))return rfail(r,0,"reentrant R237 frame scheduler call");
 if((exclusive!=0 && exclusive!=1) || !r237_frame_valid(r,generation))return 0;
 r->advancing=1;r->execution_budget=&r->r237_frame_budget;
 while(!exclusive || r237_bucket(r)<r->r237_frame_target_ms){
  ok=r237_drain_bucket_slice53(r,&r->r237_frame_budget,expired,&next,p);
  if(ok==2){
   /* The selected Task has already suspended or retired. There is no active
    * stack, borrowed receiver, or array root to retain across the host call.
    * Close precache and collect exactly once at the original phase boundary. */
   r->execution_budget=NULL;r->advancing=0;
   return 2;
  }
  if(!ok || !exclusive)break;
  /* Empty buckets have no callbacks, dispatch or collection. Stop at the
   * next pending deadline, or at the exclusive target (never drain it). */
  if(next>r->r237_frame_target_ms)next=r->r237_frame_target_ms;
  if(!r237_bucket_set(r,next,r->r237_frame_time_root)){ok=0;break;}
 }
 if(ok && exclusive)r->r237_frame_open=0;
 return r237_finish_operation53(r,ok,p);
}
int gsc_r237_frame_phase_slice(GscRuntime *r,uint64_t generation,int exclusive,int (*expired)(void)){
 return r237_frame_phase_slice53(r,generation,exclusive,expired,NULL);
}
int gsc_r237_frame_phase_profile53(GscRuntime *r,uint64_t generation,int exclusive,int (*expired)(void),GscR237Profile53 *p){
 if(!p||!gsc_runtime_storage_separate(r,p,sizeof(*p))||!p->clock||!p->hz)return 0;
 return r237_frame_phase_slice53(r,generation,exclusive,expired,p);
}
int gsc_r237_run_current_bucket(GscRuntime *r,uint64_t generation){
 return gsc_r237_frame_phase_slice(r,generation,0,NULL);
}
int gsc_r237_advance_exclusive(GscRuntime *r,uint64_t generation){
 return gsc_r237_frame_phase_slice(r,generation,1,NULL);
}

/* GAME 4463C uses level.initializing, still set across cached map main
 * and its synchronous children (1ED84..1ED8D). */
int gsc_runtime_model_starting(const GscRuntime *r){
    const Task *root,*active;
    /* The inline R237 clock has no allocated controller incarnation.
     * The exact synchronous entry, not its clock representation, pins this
     * borrow. A registered, retiring or detached clock cannot become inline. */
    if(!r||!(root=r->map_model_start_root)||!(active=r->executing_task)||
       !r->advancing||!r->execution_budget||!r->r237_start_draining||
       r->now_ms||r->r237_frame_open||r->error[0]||
       root->serial!=r->resources_entry_serial||
       (root!=active&&(!r->r243_thread_start_depth||!root->host_entry_pins))||
       !root->map_certificate.receipt||!root->map_certificate.current||
       active->map_certificate.receipt!=root->map_certificate.receipt||
       active->map_certificate.current!=root->map_certificate.current)return 0;
    return r237_owner_current(r,r->map_model_start_stamp)&&r237_bucket(r)==0;
}
