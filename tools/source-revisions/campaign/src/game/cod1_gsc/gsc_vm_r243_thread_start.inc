/* Original opcode42/44 recursively calls463850 before returning to the parent.
 * This explicit lane runs only the newborn statement thread to its first real
 * suspension/return; it never drains another ready task or changes VM time.
 * Native self ownership and portable host execution certificates are separate:
 * Same-entity self inherits its prepared certificate. Level, owned struct
 * and validated vehicle node are map-owned. Other entities need a separate
 * target authority.
 * Depth32 is a bounded port policy, not an original VM limit. */
static int run_task(GscRuntime *,Task *,int *);
static int run_task_results(GscRuntime *,Task *,int *);
static int stack_wait_queue_suspend_child(GscRuntime*,Task*,uint64_t,Task*,uint64_t,uint64_t);
static int stack_event_queue_suspend_child(GscRuntime*,Task*,uint64_t,Task*,uint64_t,uint64_t);
int gsc_program_select_r243_thread_start(GscProgram*g){
 if(!g||g->invalid||g->linked||g->r243_thread_start_selected||!g->r237_frame_buckets_selected||!g->lifetime_syntax)return 0;
 g->r243_thread_start_selected=1;return 1;
}
int gsc_runtime_select_r243_thread_start(GscRuntime*r){
 if(!r||!r->program||!r->program->r243_thread_start_selected||r->r243_thread_start_enabled||
    r->started||r->advancing||r->executing_task||r->task_count||r->error[0]||
    !r->r237_frame_buckets_enabled||!r->lifetime_enabled||!r->results_enabled||!r->state_enabled||
    r->entity_prepare_busy||r->entity_certificate_busy||r->entity_inheritance_busy||
    r->entity_field_busy||r->entity_method_busy||r->entity_entry_depth)return 0;
 r->r243_thread_start_enabled=1;return 1;
}
int gsc_runtime_r243_thread_start_selected(const GscRuntime*r){
 return r&&r->program&&r->program->r243_thread_start_selected&&r->r243_thread_start_enabled&&!r->error[0];
}
int gsc_runtime_select_r243_thread_entities(GscRuntime*r,const GscThreadEntityAuthorityHost*input){
 GscThreadEntityAuthorityHost copy;
 if(!r||!input||!r->r243_thread_start_enabled||r->r243_thread_entities_enabled||
    r->started||r->advancing||r->executing_task||r->task_count||r->error[0]||
    r->entity_prepare_busy||r->entity_certificate_busy||r->entity_field_busy||r->entity_method_busy||
    runtime_private_overlap(r,input,sizeof(*input)))return 0;
 copy=*input;if(!copy.resolve)return 0;r->r243_thread_entities=copy;r->r243_thread_entities_enabled=1;return 1;
}
static int r243_thread_target(GscRuntime*r,Task*parent,const GscEntityRef*target,
 GscEntityExecutionCertificate*out,int line){
 GscThreadEntityAuthorityHost host;GscEntityRef ref,borrowed;
 GscEntityExecutionCertificate result,parent_entity;GscMapExecutionCertificate parent_map,anim_map;
 const GscProgram*program;uint64_t serial,time_root;char why[256];int*budget;
 int physical,bucket,budget_value,ok;
 if(!r->r243_thread_entities_enabled)return rfail(r,line,"R243 thread target has no prepared entity authority");
 host=r->r243_thread_entities;ref=*target;borrowed=ref;program=r->program;
 time_root=r237_owner_stamp(r);serial=parent->serial;physical=r->now_ms;bucket=r237_bucket(r);
 parent_entity=parent->certificate;parent_map=parent->map_certificate;anim_map=r->anim_data;
 budget=r->execution_budget;budget_value=budget?*budget:0;
 if(!host.resolve||r->entity_prepare_busy||r->entity_certificate_busy)return rfail(r,line,"R243 thread entity authority callback reentered");
 memset(&result,0,sizeof(result));memset(why,0,sizeof(why));
 r->entity_prepare_busy=1;ok=host.resolve(host.user,&borrowed,&result,why,sizeof(why));r->entity_prepare_busy=0;
 why[sizeof(why)-1]=0;
 if(r->error[0])return 0;
 if(!r237_owner_current(r,time_root)||r->program!=program||r->executing_task!=parent||parent->serial!=serial||
    r->now_ms!=physical||r237_bucket(r)!=bucket||!r->r243_thread_entities_enabled||
    memcmp(&r->r243_thread_entities,&host,sizeof(host))||!state_ref_equal(&borrowed,&ref)||
    memcmp(&parent->certificate,&parent_entity,sizeof(parent_entity))||
    memcmp(&parent->map_certificate,&parent_map,sizeof(parent_map))||memcmp(&r->anim_data,&anim_map,sizeof(anim_map))||
    r->execution_budget!=budget||(budget&&*budget!=budget_value))
  return rfail(r,line,"R243 thread entity authority changed its guarded context");
 if(!refresh_state_context(r,parent)||parent->status==TASK_DEAD)return 0;
 if(ok!=1){
    if(parent->depth>0 && parent->depth<=MAX_FRAMES){
        int idx=parent->frames[parent->depth-1].fn;
        if(idx>=0 && idx<program->func_count){
            const Func*caller=&program->funcs[idx];
            if(caller->module>=0 && caller->module<program->module_count)
                return rfail(r,line,"R243 thread target authority refused: %s; caller=%s::%s slot=%u generation=%u",why[0]?why:"no owned allocation",program->modules[caller->module],caller->name,ref.slot,ref.generation);
        }
    }
    return rfail(r,line,"R243 thread target authority refused: %s",why[0]?why:"no owned allocation");
}
 if(!result.serial||!result.current||!state_ref_equal(&result.owner,&ref))
  return rfail(r,line,"R243 thread target returned invalid allocation authority");
 *out=result;return 1;
}
/* Borrowed prepared-entry descriptor, minted only by its actual native phase.
 * It describes C request/certificate storage, never child execution storage. */
struct PreparedEntryScriptScope {
 GscRuntime *runtime;const GscProgram *program;
 const GscEntityScriptEntry *entry;const GscEntityExecutionCertificate *certificate;
 GscEntityScriptEntry entry_seal;GscEntityExecutionCertificate certificate_seal;
 uint64_t instance,time_root;int fn;
};
static int prepared_entry_script_scope_private(const GscRuntime*r,const void*p,size_t n){
 const struct PreparedEntryScriptScope*s=r->prepared_entry_script_scope;
 return s&&(Cod1ModelStringOverlap(p,n,s,sizeof(*s))||
  Cod1ModelStringOverlap(p,n,s->entry,sizeof(*s->entry))||
  Cod1ModelStringOverlap(p,n,s->certificate,sizeof(*s->certificate)));
}
/* Only the actual first-level prepared root, after its child's temporary pin
 * and thread depth unwind. Other sequence/placed/cohort contexts stay held. */
static int prepared_entry_script_scope_current(const GscRuntime*r,const Task*parent){
 const struct PreparedEntryScriptScope*s=r->prepared_entry_script_scope;
 return s&&s->runtime==r&&s->program==r->program&&s->instance==r->array_token&&
  r->entity_sequence_busy&&r->entity_entry_depth==1&&!r->r243_thread_start_depth&&
  r237_owner_current(r,s->time_root)&&s->fn>=0&&s->fn<r->program->func_count&&
  !memcmp(s->entry,&s->entry_seal,sizeof(s->entry_seal))&&
  !memcmp(s->certificate,&s->certificate_seal,sizeof(s->certificate_seal))&&
  parent&&parent==r->executing_task&&parent->status==TASK_READY&&parent->host_entry_pins==1&&
  !parent->initial_thread_result&&parent->depth>0&&parent->frames[0].fn==s->fn&&
  parent->initial_self.kind==V_ENTITY&&state_ref_equal(&parent->initial_self.entity,&s->entry_seal.entity)&&
  !memcmp(&parent->certificate,&s->certificate_seal,sizeof(parent->certificate));
}
/* Only a genuine thread spawn on the same actor may inherit the
 * movement owner's serial. A serial stays a value when the task sleeps.
 * It cannot keep the owner alive or designate a recycled slot. */
static uint64_t r243_map_path_child(const Task*parent,const Task*child){
 if(!parent->map_path_main||!parent->serial||!child->serial||
    parent->serial>=child->serial||parent->map_path_main>parent->serial||
    parent->initial_self.kind!=V_ENTITY||child->initial_self.kind!=V_ENTITY||
    !state_ref_equal(&parent->initial_self.entity,&child->initial_self.entity)||
    !parent->certificate.serial||!parent->certificate.current||
    !state_ref_equal(&child->initial_self.entity,&parent->certificate.owner)||
    !parent->map_certificate.receipt||!parent->map_certificate.current||
    memcmp(&parent->map_certificate,&child->map_certificate,sizeof(child->map_certificate))||
    memcmp(&parent->certificate,&child->certificate,sizeof(child->certificate)))return 0;
 return parent->map_path_main;
}
/* Class 3 nodes belong to the map's path catalog. A thread holds the full
 * identity by value. Like a local crossing wait, field access still checks
 * the catalog. A matching GAME slot never grants an entity certificate. */
static int r243_thread_node(GscRuntime*r,Task*parent,const Value*self,int line){
 const GscProgram*program=r->program;
 GscEntityExecutionCertificate entity=parent->certificate;
 GscMapExecutionCertificate map=parent->map_certificate,anim=r->anim_data;
 uint64_t serial=parent->serial;
 int bucket=r237_bucket(r),*budget=r->execution_budget,remaining,live;
 if(!budget)return rfail(r,line,"R243 node thread lost its execution budget");
 remaining=*budget;
 if(self->kind==V_NODE){
  if(!node_value_live(r,self,line,&live))return 0;
 }else if(!vehicle_node_value_live(r,self,line,&live))return 0;
 if(r->executing_task!=parent||parent->serial!=serial||parent->status!=TASK_READY||parent->context_retired||
    r->program!=program||r237_bucket(r)!=bucket||r->execution_budget!=budget||*budget!=remaining||
    memcmp(&parent->certificate,&entity,sizeof(entity))||memcmp(&parent->map_certificate,&map,sizeof(map))||
    memcmp(&r->anim_data,&anim,sizeof(anim)))
  return rfail(r,line,"R243 node thread changed its guarded context");
 return live?1:rfail(r,line,"R243 node thread receiver is stale");
}
static int r243_spawn_initial(GscRuntime*r,int fn,const Value*args,int argc,const Value*self,int line,Value *initial_result){
 Task*parent=r->executing_task,*child=NULL;Value owned_args[MAX_PARAMS],owned_self;
 GscMapExecutionCertificate map;GscEntityExecutionCertificate entity;
 unsigned joined=0;int ok=0,ran=0;uint64_t parent_serial,child_serial=0,time_root=r237_owner_stamp(r);
 if(!parent||parent->status!=TASK_READY||!r->advancing||!r->execution_budget||
    argc<0||argc>MAX_PARAMS||(!args&&argc)||!self)return rfail(r,line,"R243 thread start requires active owned arguments");
 if(r->r243_thread_start_depth>=R243_THREAD_DEPTH||parent->host_entry_pins==UINT_MAX)
  return rfail(r,line,"R243 thread start depth/pin limit");
 if(!r237_owner_current(r,time_root))return rfail(r,line,"R243 child entry has no current time-root");
 parent_serial=parent->serial;
 owned_self=*self;if(argc)memcpy(owned_args,args,(size_t)argc*sizeof(*args));
 map=parent->map_certificate;memset(&entity,0,sizeof(entity));
 ++parent->host_entry_pins;++r->r243_thread_start_depth;
 if(!refresh_state_context(r,parent)||parent->status==TASK_DEAD)goto done;
 if(!map.receipt){
  if(!r->anim_data_enabled||!r->anim_data.receipt||!r->anim_data.current){rfail(r,line,"R243 thread start requires genuine map authority");goto done;}
  if(!anim_data_current(r,parent)||parent->status==TASK_DEAD)goto done;
  map=r->anim_data;
 }
 if(!map.current){rfail(r,line,"R243 thread start invalid map authority");goto done;}
 if(owned_self.kind==V_ENTITY){
  if(parent->certificate.serial&&parent->certificate.current&&
     state_ref_equal(&parent->certificate.owner,&owned_self.entity))entity=parent->certificate;
  else if(!r243_thread_target(r,parent,&owned_self.entity,&entity,line))goto done;
 }else if(owned_self.kind==V_VEHICLE_NODE||owned_self.kind==V_NODE){
  if(!r243_thread_node(r,parent,&owned_self,line))goto done;
 }else if(owned_self.kind!=V_LEVEL&&owned_self.kind!=V_UNDEFINED&&
          !(owned_self.kind==V_STRUCT&&!world_handle(r,owned_self.object)&&struct_value_valid(r,&owned_self))){
  rfail(r,line,"R243 thread self is not an owned script receiver");goto done;
 }
 if(!r237_owner_current(r,time_root)){rfail(r,line,"R243 time-root changed before child acquisition");goto done;}
 child=task_acquire(r,line);if(!child)goto done;
 ++child->host_entry_pins;child->status=TASK_READY;child->serial=r->next_serial++;child_serial=child->serial;
 child->certificate=entity;child->map_certificate=map;child->initial_self=owned_self;
 child->map_path_main=r243_map_path_child(parent,child);
 /* Formal binding may validate opaque anim data: the newborn is already the
  * executing target, while both stable task/continuation allocations are pinned. */
 r->executing_task=child;
 if(!entity_certificate_current(r,child))goto child_done;
 if(!push_frame(r,child,fn,owned_args,argc,&owned_self,line))goto child_done;
 if(!r237_owner_current(r,time_root)){rfail(r,line,"R243 time-root changed during child formal binding");goto child_done;}
 joined=configured_precache_child_begin(r,parent,child);
 child->initial_thread_result=initial_result;
 /* A statement thread owns its arguments once the child frame is bound.
  * At a fresh child statement both continuations are enumerable. Keep
  * the scheduler root pinned and exclude calls with an external result. */
 if(!initial_result&&parent==r->array_dispatch_root&&r->r243_thread_start_depth==1&&
    !r->array_dispatch_child&&!parent->initial_thread_result&&parent->host_entry_pins==1&&
    child->host_entry_pins==1)r->array_dispatch_child=child;
 ran=1;ok=run_selected_task(r,child,r->execution_budget);
 if(child==r->array_dispatch_child)r->array_dispatch_child=NULL;
 child->initial_thread_result=NULL;
 if(!r237_owner_current(r,time_root))rfail(r,line,"R243 time-root changed during child source");
child_done:
 if(child->context_retired&&r->configured_precache_phase==CONFIGURED_PRECACHE_ACTIVE)configured_precache_close(r);
 configured_precache_child_end(r,child,joined);
 if(r->error[0])ok=0;
 else if(child->context_retired&&child->status==TASK_DEAD)ok=1;
 else if(ok&&child->status!=TASK_DEAD&&child->status!=TASK_SLEEP&&child->status!=TASK_EVENT)
  ok=rfail(r,line,"R243 child did not reach a continuation boundary");
 if(!ok&&!child->context_retired){child->status=TASK_DEAD;task_retire_frames(child);}
 if(child->status==TASK_DEAD&&ok&&ran&&child->host_entry_pins==1)task_results_finish(r,child);
 else if(child->status==TASK_DEAD||!ran)task_results_clear(child);
 --child->host_entry_pins;
done:
 r->executing_task=parent;--parent->host_entry_pins;--r->r243_thread_start_depth;
 configured_precache_unwind(r);
 /* A dead parent may still own the outer ResultsPending stack pointer. Its
  * normal interpreter/scheduler unwind, not this nested helper, releases it. */
 if(!r237_owner_current(r,time_root))return rfail(r,line,"R243 time-root changed during child entry");
 /* Child result/host/bytecode borrows are released; the real parent and its
  * ResultsPending/stack operands remain borrowed until normal caller unwind. */
 if(ok&&child&&(!stack_wait_queue_suspend_child(r,child,child_serial,parent,parent_serial,time_root)||
               !stack_event_queue_suspend_child(r,child,child_serial,parent,parent_serial,time_root)))ok=0;
 if(ok&&ran&&child)task_results_suspend(r,child,child_serial);
 return ok||(!r->error[0]&&parent->status==TASK_DEAD);
}
