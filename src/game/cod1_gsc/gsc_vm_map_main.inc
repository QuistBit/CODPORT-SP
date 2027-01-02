#include "gsc_map_ordinary_source.h"
/* Authenticate the exact root task between push_frame and the return of
 * run_selected_task. No task is acquired or retained by this witness. */
static int r243_map_main_running(GscRuntime*r,Task*t,Task**where,int fn,int begin){
 R243MainCapture*c=r->r243_controller_capture;
 int match;
 if(!c||r->r243_controller_capture_bytes!=sizeof(R243ControllerCall)||where!=&c->pending)return 0;
 if(begin){
  if(!c->armed||c->claimed||c->pending||c->running||!t->serial||!t->host_entry_pins||t->retained_owner_refs||
     r->executing_task!=t||t->depth!=1||t->frames[0].fn!=fn)return 0;
  if(GscMapLinkedSource(c->ordinary_source)&&(!c->linkedMain||c->linkedMain!=(uint32_t)fn+1))return 0;
  if(GscMapControllerSource(c->ordinary_source)&&!c->initial_stop)
   t->map_path_main=t->serial;
  c->running=t;c->runningSerial=t->serial;c->runningFunction=fn;return 1;
 }
 match=c->running==t&&c->runningSerial==t->serial&&c->runningFunction==fn;
 c->running=NULL;c->runningSerial=0;c->runningFunction=0;
 return match;
}
GscActorCatalogView R243MapMainBindings(GscRuntime*r,const GscAnimationCatalog*def,
 GscMapExecutionCertificate map,GscMapExecutionCertificate bootstrap,const GscActorScriptedPrefixRequest*input,
 int(*current)(void*),void*ctx,const GscActorPresenceHost*presence,uint64_t serial,uint64_t selection,uint64_t generation){
 const R243MainCapture*c;
 const R243ControllerLease*l;
 const Task*t;
 GscActorCatalogView none={0};
 MapValidationInput m={0};
 GscAnimationLengthRequest args[2];
 int module,i;
 if(!r||!def||!input||!serial||!selection||!generation||!presence||
    !r->r243_actor_script_scope||!r->map_actor_animations_enabled||!r->r243_select_with_cleanup||
    !r->entity_method_busy||r->entity_entry_depth!=1||r->execution_budget!=&r->r237_frame_budget||
    r237_bucket(r)!=r->r243_previous_host_ms||!r->program||!mixed_scripted_program(r->program)||
    !animation_namespace_scope(r)||!r->entity_tree.scripted||r->entity_tree_active||
    gsc_runtime_scripted_start_owner(r,input,current,ctx)!=serial||
    !(c=r->r243_controller_capture)||r->r243_controller_capture_bytes!=sizeof(R243ControllerCall)||
    !(l=c->lease)||l->r!=r||!r243_controller_scope(l)||l->checking||!c->armed||c->claimed||
    !c->owner||c->pending||c->initial_stop||c->ordinary_source||c->claimed_task||
    !(t=c->running)||t!=r->executing_task||!task_member(r,t)||!c->runningSerial||c->runningSerial!=t->serial||
    t->host_entry_pins!=2||t->retained_owner_refs||t->depth!=1||t->frames[0].fn!=c->runningFunction||
    t->initial_self.kind!=V_ENTITY||!state_ref_equal(&t->initial_self.entity,&l->q.entity)||
    !state_ref_equal(&input->entity,&l->q.entity)||l->q.actor_serial!=serial||
    input->argc!=6||input->root_present!=1||input->now_ms!=l->now||input->runtime_identity!=l->instance||
    input->catalog_identity!=l->catalog||l->q.frame_generation!=generation||l->q.locomotion_source||
    !c->selection.source_changed||c->selection.selection_serial!=selection||
    c->selection.certificate.serial!=serial||!c->selection.certificate.current||
    !state_ref_equal(&c->selection.certificate.owner,&input->entity)||
    memcmp(&t->certificate,&c->selection.certificate,sizeof(t->certificate))||
    memcmp(&t->map_certificate,&l->map,sizeof(t->map_certificate))||
    l->map.receipt!=bootstrap.receipt||l->map.current!=bootstrap.current)return none;
 for(i=0;i<32&&c->owner!=r->r243_controller_main+i;++i){}
 if(i==32||c->owner->used||(module=find_module(r->program,"animscripts/scripted"))<0||
    c->runningFunction!=find_func(r->program,module,"main"))return none;
 m.program=gsc_runtime_program_identity(r);
 args[0]=input->animation;args[1]=input->root;
 return R232MapBindings(&m,r,def,map,presence,serial,l->instance,l->catalog,args,2);
}
/* During the synchronous part of a thread start, its parent is still
 * pinned by r243_spawn_initial. An unrelated script with the same self
 * cannot borrow a movement MAIN just by naming its receiver. */
static int r243_map_path_executing(GscRuntime*r,const Task*t){
 const Task*e=r->executing_task;
 if(!e||!t->serial||t->status!=TASK_READY||t->context_retired||
    t->map_path_main!=t->serial||t->retained_owner_refs)return 0;
 if(e==t)return !r->r243_thread_start_depth&&t->host_entry_pins==1;
 return r->r243_thread_start_depth&&t->host_entry_pins==2&&task_member(r,e)&&
    e->host_entry_pins==1&&!e->retained_owner_refs&&e->status==TASK_READY&&
    e->depth>0&&!e->context_retired&&e->map_path_main==t->serial&&
    r243_map_path_child(t,e)==t->serial;
}
static int r243_map_transferred_main(const GscRuntime*,const GscActorControllerRequest*,uint64_t);
static int r243_map_family_member(const Task*,const Task*);
/* After the transfer at 571E1 the interpreter drains queued notifications
 * up to, but excluding, H. A descendant can run here before the next
 * open server frame. It still belongs to this exact closed selection. */
static int r243_map_drain_command(const GscRuntime*r,const R243MainCapture*c){
 const Task*e=r->executing_task;
 const R243ControllerLease*l=c->lease;
 if(!r->advancing||r->entity_entry_depth||r237_bucket(r)<r->r243_previous_host_ms||
    r237_bucket(r)>=l->now||!e||!task_member(r,e)||e->status!=TASK_READY||
    e->depth<=0||e->context_retired||!e->serial||
    !r243_map_transferred_main(r,&l->q,c->selection.selection_serial)||
    c->owner->last_frame||c->claimed_task->map_path_main!=c->claimed_serial)return 0;
 return e==c->claimed_task||r243_map_family_member(c->claimed_task,e);
}
/* Only the executing ordinary root or its own nested calls may borrow
 * this dispatch. Other script tasks can address the same entity. */
static int r243_map_path_entry_owner(GscRuntime*r,const GscEntityRef*entity,int now,
 uint64_t runtime,uint64_t catalog,uint64_t serial,uint64_t selection,uint64_t frame,int source){
 const R243MainCapture*c;
 const R243ControllerLease*l;
 const Task*t;
 int module;
 if(!r||!entity||!serial||!selection||!frame||!GscMapControllerSource(source)||
    !r->r243_actor_script_scope||!r->map_actor_animations_enabled||!r->r243_select_with_cleanup||
    !r->entity_method_busy||r->r243_source_step_active||
    r->execution_budget!=&r->r237_frame_budget||
    !(c=r->r243_controller_capture)||r->r243_controller_capture_bytes!=sizeof(R243ControllerCall)||
    !(l=c->lease)||l->r!=r||!r243_controller_scope(l)||l->checking||!c->armed||
    !c->owner||c->pending||c->initial_stop||c->ordinary_source!=source||
    !state_ref_equal(entity,&l->q.entity)||l->q.actor_serial!=serial||
    now!=l->now||runtime!=l->instance||catalog!=l->catalog||
    l->q.frame_generation!=frame||l->q.locomotion_source!=source||!c->selection.source_changed||
    c->selection.selection_serial!=selection||c->selection.certificate.serial!=serial||
    !c->selection.certificate.current||!state_ref_equal(&c->selection.certificate.owner,entity))return 0;
 if(c->claimed)return r243_map_drain_command(r,c);
 if(r->entity_entry_depth!=1||r237_bucket(r)!=r->r243_previous_host_ms||c->owner->used||c->claimed_task||
    !(t=c->running)||!task_member(r,t)||!c->runningSerial||c->runningSerial!=t->serial||
    !r243_map_path_executing(r,t)||t->depth<1||t->frames[0].fn!=c->runningFunction||
    t->initial_self.kind!=V_ENTITY||!state_ref_equal(&t->initial_self.entity,&l->q.entity)||
    memcmp(&t->certificate,&c->selection.certificate,sizeof(t->certificate))||
    memcmp(&t->map_certificate,&l->map,sizeof(t->map_certificate)))return 0;
 if(GscMapLinkedSource(source))
  return c->linkedMain&&c->linkedMain==(uint32_t)c->runningFunction+1;
 module=find_module(r->program,GscMapOrdinaryModule(source));
 return module>=0&&c->runningFunction==find_func(r->program,module,"main");
}

int R243MapPathCommand(GscRuntime*r,const GscActorAnimationRequest*q,
 int(*current)(void*),void*ctx,uint64_t serial,uint64_t selection,uint64_t frame,int source){
 const MapValidationInput*m=mapValidationInput;
 if(!r||!q||!m||m->request!=q||m->current!=current||m->context!=ctx||
    !m->lease||m->lease->task!=r->executing_task)return 0;
 return r243_map_path_entry_owner(r,&q->entity,q->now_ms,q->runtime_identity,q->catalog_identity,
    serial,selection,frame,source);
}
/* The movement controller can be asleep while a thread started by it
 * wakes in the current VM bucket. Find the retained root by its serial
 * and allocation, never by module name, owner slot or task address alone. */
/* A MAIN may start another thread on self and then return. The
 * retained root is still the animation handle. It can identify a
 * running family only while certified descendants remain on that actor.
 * The old task is never woken, reparented or treated as a sleeper. */
static int r243_map_family_member(const Task*root,const Task*t){
 return root&&t&&t!=root&&t->map_path_main==root->serial&&t->depth>0&&
    !t->context_retired&&!t->retained_owner_refs&&
    (t->status==TASK_SLEEP||t->status==TASK_EVENT||t->status==TASK_READY)&&
    r243_map_path_child(root,t)==root->serial;
}
static int r243_map_returned_main(const GscRuntime*r,const Task*root,int source){
 int i;
 if(!r||!r->map_actor_animations_enabled||!GscMapControllerSource(source)||!root||
    !task_member(r,root)||!root->serial||root->map_path_main!=root->serial||
    root->status!=TASK_DEAD||root->depth||root->context_retired||
    root->host_entry_pins||root->retained_owner_refs!=1)return 0;
 for(i=0;i<r->task_count;i++){
  const Task*t=task_at(r,i);
  if(r243_map_family_member(root,t))return 1;
 }
 return 0;
}
/* A returned pain or traversal MAIN keeps its handle until Think
 * replaces it. Other threads can outlive the body animation (e.g.
 * dialogue). Only a matching killanimscript endon owes retirement.
 * Never confuse an invalid child with an independent one. */
static int r243_map_overlay_finished(const GscRuntime*r,const Task*root,int source){
 int i;
 if(!r||!r->map_actor_animations_enabled||(source!=GSC_MAP_CUSTOM&&source!=GSC_MAP_PAIN&&!GscMapTraverseSource(source))||
    !root||!task_member(r,root)||!root->serial||root->map_path_main!=root->serial||
    root->status!=TASK_DEAD||root->depth||root->context_retired||
    root->host_entry_pins||root->retained_owner_refs!=1)return 0;
 for(i=0;i<r->task_count;i++){
  const Task*t=task_at(r,i);
  if(!t)return 0;
  if(t==root||t->map_path_main!=root->serial||t->status==TASK_DEAD)continue;
  if(t->host_entry_pins||!r243_map_family_member(root,t)||
     endon_matches_owner(r,t,&root->initial_self.entity,"killanimscript",0))return 0;
 }
 return 1;
}
/* A level or entity thread can invoke UpdateAnimPose on a moving actor.
 * The outer task keeps its own execution certificate. Only the nested
 * receiver may exit prone on its selected gait. */
static int r243_map_nested_exit(const GscRuntime*r,const Task*t,const GscActorAnimationRequest*q,
 uint64_t serial,uint64_t frame,int source,uint64_t selected,GscMapExecutionCertificate map){
 const MapValidationInput*m=mapValidationInput;
 const Frame*f;
 if(!q||q->method!=GSC_ACTOR_ANIMATION_EXIT_PRONE||source<1||source>3||
    !selected||selected>=frame||frame-selected!=1||!m||m->request!=q||m->borrowed!=&q->entity||
    !m->expected||m->expected==q||memcmp(q,m->expected,sizeof(*q))||
    !m->program||m->program!=gsc_runtime_program_identity(r)||m->serial!=serial||
    !m->lease||m->context!=m->lease||m->current!=actor_animation_current||
    m->lease->task!=t||m->lease->serial!=t->serial||m->lease->faceStep||m->lease->flagged_all||
    !state_ref_equal(&q->entity,&m->lease->entity)||t->map_path_main||t->retained_owner_refs||
    t->host_entry_pins||t->r237_enqueued||memcmp(&t->map_certificate,&map,sizeof(map))||
    t->depth<=1||t->depth>MAX_FRAMES||t->depth!=m->depth)return 0;
 if(t->initial_self.kind==V_LEVEL){
  if(t->certificate.current||t->certificate.serial)return 0;
 }else{
  /* actor_animation_current rechecks the caller and the borrowed
   * receiver separately. A returning body cannot issue this command. */
  const GscEntityRef*caller=&t->initial_self.entity;
  const Frame*outer=t->frames+t->depth-2;
  if(t->initial_self.kind!=V_ENTITY||t->returned_body.serial||
     !t->certificate.current||!t->certificate.serial||
     caller->epoch!=q->entity.epoch||!caller->generation||caller->slot==q->entity.slot||
     !state_ref_equal(caller,&t->certificate.owner)||
     !outer->allocation||outer->self.kind!=V_ENTITY||!state_ref_equal(caller,&outer->self.entity))return 0;
 }
 f=t->frames+t->depth-1;
 return f->allocation&&f->fn==m->fn&&f->pc==m->pc&&f->self.kind==V_ENTITY&&
        state_ref_equal(&f->self.entity,&q->entity);
}
static int r243_map_path_resume_owner(GscRuntime*r,const GscEntityRef*entity,int now,
 uint64_t runtime,uint64_t catalog,uint64_t serial,uint64_t selection,uint64_t frame,
 int source,uint64_t selected,GscMapExecutionCertificate map,int field,const GscActorAnimationRequest*command){
 const R243ControllerMainOwner*owner=NULL;
 const Task*t=NULL,*root;
 int nestedExit;
 const char*reason;
 unsigned i;
 if(!r||!entity||!serial||!selection||!selected||selected>=frame||!GscMapControllerSource(source)||
    !r->map_actor_animations_enabled||!r->r243_select_with_cleanup||
    (field?(!r->entity_field_busy||r->entity_method_busy):!r->entity_method_busy)||
    !r->r243_controller_enabled||r->r243_controller_busy||r->r243_controller_capture||
    r->r243_actor_script_scope||r->r243_source_step_active||!r->advancing||!r->started||
    !r->r237_frame_open||r->r237_frame_generation!=frame||r->r237_frame_target_ms!=r->now_ms||
    r->execution_budget!=&r->r237_frame_budget||!r237_owner_current(r,r->r237_frame_time_root)||
    r237_bucket(r)<r->r243_previous_host_ms||r237_bucket(r)>r->now_ms)return 0;
 if(!(t=r->executing_task)||!task_member(r,t))return 0;
 reason="task";
 nestedExit=!t->map_path_main;
 if(!t->serial||t->status!=TASK_READY||t->context_retired||now!=r->now_ms||
    runtime!=r->array_token||catalog!=r->animation_namespace.identity)goto refused;
 if(nestedExit){
  if(field||!command||entity!=&command->entity||
     !r243_map_nested_exit(r,t,command,serial,frame,source,selected,map))goto refused;
 }else if(t->initial_self.kind!=V_ENTITY||!state_ref_equal(entity,&t->initial_self.entity))goto refused;
 reason="duplicate";
 for(i=0;i<32;++i){
  const R243ControllerMainOwner*p=r->r243_controller_main+i;
  if(!p->used||!state_ref_equal(entity,&p->entity))continue;
  if(owner)goto refused;
  owner=p;
 }
 reason="selection";
 if(!owner||owner->initial_stop||owner->ordinary_source!=source||owner->actor_serial!=serial||
    owner->selection!=selection||owner->runtime!=runtime||!owner->receipt||
    owner->last_frame!=selected||!owner->task_serial||
    (!nestedExit&&owner->task_serial!=t->map_path_main))goto refused;
 reason="certificate";
 if(!map.receipt||!map.current||memcmp(&map,&owner->map,sizeof(map))||
    !owner->certificate.current||owner->certificate.serial!=serial||
    !state_ref_equal(&owner->certificate.owner,entity))goto refused;
 reason="root";
 if(!(root=owner->task)||
    !task_member(r,root)||root->serial!=owner->task_serial||root->map_path_main!=root->serial||
    root->retained_owner_refs!=1||root->context_retired)goto refused;
 reason="family";
 if(memcmp(&owner->map,&root->map_certificate,sizeof(map))||
    memcmp(&owner->certificate,&root->certificate,sizeof(root->certificate)))goto refused;
 if(nestedExit){
  if(t==root||t->serial==root->serial||root->host_entry_pins||owner->resumed_generation||
     owner->sequence_end_receipt||owner->death_endon_receipt||root->initial_self.kind!=V_ENTITY||
     !state_ref_equal(entity,&root->initial_self.entity))goto refused;
  if(root->status==TASK_DEAD)return r243_map_returned_main(r,root,source);
  return root->depth>0&&root->depth<=MAX_FRAMES&&
     (root->status==TASK_READY||root->status==TASK_SLEEP||root->status==TASK_EVENT);
 }
 if(root->status==TASK_DEAD&&(root->depth||root->host_entry_pins||!r243_map_family_member(root,t)))goto refused;
 if(t==root||(!t->retained_owner_refs&&r243_map_path_child(root,t)==root->serial))return 1;
 reason="child";
refused:
 G_Printf("[map resume] actor=%u now=%d reason=%s task=%llu family=%llu source=%d root=%llu "
          "owner_source=%d selection=%llu/%llu frame=%llu/%llu\n",
    entity->slot,now,reason,(unsigned long long)t->serial,(unsigned long long)t->map_path_main,source,
    (unsigned long long)(owner?owner->task_serial:0),owner?owner->ordinary_source:0,
    (unsigned long long)selection,(unsigned long long)(owner?owner->selection:0),
    (unsigned long long)selected,(unsigned long long)(owner?owner->last_frame:0));
 return 0;
}
/* Unlike a method, this borrows an entity field write. Only the exact
 * resumed instruction in the retained MAIN family may authorize it. */
int R243MapPoseWrite(GscRuntime*r,const GscEntityRef*entity,const GscStringCastValue*value,int now,
 uint64_t runtime,uint64_t catalog,uint64_t serial,uint64_t selection,uint64_t frame,
 int source,uint64_t selected,GscMapExecutionCertificate map,int rootOnly){
 const R243PoseField*p=r243PoseField;
 const Task*t;
 const Frame*f;
 /* Map item routing copies the receiver, preserving the original value pointer. */
 if(!r||!p||r!=p->r||!entity||!state_ref_equal(entity,p->entity)||value!=p->value||r->error[0]||
    !(t=r->executing_task)||t!=p->task||!task_member(r,t)||t->serial!=p->serial||
    t->depth!=p->depth||!GscMapOrdinarySource(source))return 0;
 /* The complete death drain and interrupted gait, search, pain or
  * death notes require the retained MAIN, never a child. */
 if(rootOnly){
  if(rootOnly!=1||((source<1||source>3)&&source!=GSC_MAP_DEATH&&
                   source!=GSC_MAP_PAIN&&source!=GSC_MAP_REACQUIRE)||
     t->map_path_main!=t->serial||t->retained_owner_refs!=1||
     frame<=selected||frame-selected!=1)return 0;
 }else if(source==GSC_MAP_DEATH)return 0;
 f=t->frames+t->depth-1;
 return f->self.kind==V_ENTITY&&state_ref_equal(&f->self.entity,entity)&&
    f->allocation&&f->allocation==p->allocation&&f->fn==p->fn&&f->pc==p->pc&&
    r243_map_path_resume_owner(r,entity,now,runtime,catalog,serial,selection,
      frame,source,selected,map,1,NULL);
}
int R243MapPathResume(GscRuntime*r,const GscActorAnimationRequest*q,
 int(*current)(void*),void*ctx,uint64_t serial,uint64_t selection,uint64_t frame,
 int source,uint64_t selected,GscMapExecutionCertificate map){
 const MapValidationInput*m=mapValidationInput;
 if(!r||!q||!m||!m->lease||m->request!=q||m->current!=current||m->context!=ctx||
    m->lease->runtime!=r||!actor_animation_scope(m->lease)||m->lease->checking)return 0;
 return r243_map_path_resume_owner(r,&q->entity,q->now_ms,q->runtime_identity,q->catalog_identity,
     serial,selection,frame,source,selected,map,0,q);
}
/* Look has its own instruction lease and arguments. Only the ordinary
 * task and controller receipts are common with animation commands. */
int R243MapPathAim(GscRuntime*r,const GscActorLookRequest*q,
 int(*current)(void*),void*ctx,uint64_t serial,uint64_t selection,uint64_t frame,
 int source,uint64_t selected,GscMapExecutionCertificate map){
 const R232ActorLookLease*l=ctx;
 if(!q||!r||!l||R232MapLookMethod(r,&q->entity,current,ctx,q)!=GSC_ACTOR_LOOK_AIM_AT_POS||
    l->task!=r->executing_task||mapValidationInput->serial!=serial)return 0;
 if(selected==frame)return r243_map_path_entry_owner(r,&q->entity,q->now_ms,q->runtime_identity,
    q->catalog_identity,serial,selection,frame,source);
 return r243_map_path_resume_owner(r,&q->entity,q->now_ms,q->runtime_identity,q->catalog_identity,
     serial,selection,frame,source,selected,map,0,NULL);
}
/* Prediction and contact queries have the Actor method lease, not an
 * animation command lease. Keep the two packets distinct while sharing
 * the proof of the selected MAIN, including its resumed descendants. */
int R243MapPrediction(GscRuntime*r,const GscActorMethodRequest*q,
 int(*current)(void*),void*ctx,uint64_t catalog,uint64_t serial,uint64_t selection,
 uint64_t frame,uint64_t selected,GscMapExecutionCertificate map){
 const ActorMethodVmLease*l=r?r->actor_method_active:NULL;
 if(!q||!l||l!=ctx||l->runtime!=r||current!=actor_method_vm_current||l->request!=q||
    l->checking||!actor_method_vm_scope(l)||q->invalid_operands||q->initializing||
    q->method<GSC_ACTOR_BEGIN_PREDICTION||q->method>GSC_ACTOR_IS_DEFLECTED||
    !catalog||!selected||selected>frame)return 0;
 if(selected==frame)return r243_map_path_entry_owner(r,&q->entity,q->now_ms,
    q->runtime_identity,catalog,serial,selection,frame,GSC_MAP_DEATH);
 return r243_map_path_resume_owner(r,&q->entity,q->now_ms,q->runtime_identity,
     catalog,serial,selection,frame,GSC_MAP_DEATH,selected,map,0,NULL);
}
