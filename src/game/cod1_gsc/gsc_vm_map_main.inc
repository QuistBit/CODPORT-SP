/* Authenticate the exact root task between push_frame and the return of
 * run_selected_task. No task is acquired or retained by this witness. */
static int r243_map_main_running(GscRuntime*r,Task*t,Task**where,int fn,int begin){
 R243MainCapture*c=r->r243_controller_capture;
 int match;
 if(!c||r->r243_controller_capture_bytes!=sizeof(R243ControllerCall)||where!=&c->pending)return 0;
 if(begin){
  if(!c->armed||c->claimed||c->pending||c->running||!t->serial||!t->host_entry_pins||t->retained_owner_refs||
     r->executing_task!=t||t->depth!=1||t->frames[0].fn!=fn)return 0;
  if(c->ordinary_source>=1&&c->ordinary_source<=3&&!c->initial_stop)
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
/* Only the executing ordinary root or its own nested calls may borrow
 * this dispatch. Other script tasks can address the same entity. */
int R243MapPathCommand(GscRuntime*r,const GscActorAnimationRequest*q,
 int(*current)(void*),void*ctx,uint64_t serial,uint64_t selection,uint64_t frame,int source){
 const R243MainCapture*c;
 const R243ControllerLease*l;
 const MapValidationInput*m=mapValidationInput;
 const Task*t;
 int module;
 if(!r||!q||!serial||!selection||!frame||source<1||source>3||!m||m->request!=q||
    m->current!=current||m->context!=ctx||!m->lease||m->lease->task!=r->executing_task||
    !r->r243_actor_script_scope||!r->map_actor_animations_enabled||!r->r243_select_with_cleanup||
    !r->entity_method_busy||r->entity_entry_depth!=1||r->r243_source_step_active||
    r->execution_budget!=&r->r237_frame_budget||r237_bucket(r)!=r->r243_previous_host_ms||
    !(c=r->r243_controller_capture)||r->r243_controller_capture_bytes!=sizeof(R243ControllerCall)||
    !(l=c->lease)||l->r!=r||!r243_controller_scope(l)||l->checking||!c->armed||c->claimed||
    !c->owner||c->owner->used||c->pending||c->initial_stop||c->ordinary_source!=source||c->claimed_task||
    !(t=c->running)||!task_member(r,t)||!c->runningSerial||c->runningSerial!=t->serial||
    !r243_map_path_executing(r,t)||t->depth<1||t->frames[0].fn!=c->runningFunction||
    t->initial_self.kind!=V_ENTITY||!state_ref_equal(&t->initial_self.entity,&l->q.entity)||
    !state_ref_equal(&q->entity,&l->q.entity)||l->q.actor_serial!=serial||
    q->now_ms!=l->now||q->runtime_identity!=l->instance||q->catalog_identity!=l->catalog||
    l->q.frame_generation!=frame||l->q.locomotion_source!=source||!c->selection.source_changed||
    c->selection.selection_serial!=selection||c->selection.certificate.serial!=serial||
    !c->selection.certificate.current||!state_ref_equal(&c->selection.certificate.owner,&q->entity)||
    memcmp(&t->certificate,&c->selection.certificate,sizeof(t->certificate))||
    memcmp(&t->map_certificate,&l->map,sizeof(t->map_certificate)))return 0;
 module=find_module(r->program,source==1?"animscripts/stop":source==2?"animscripts/run":"animscripts/walk");
 return module>=0&&c->runningFunction==find_func(r->program,module,"main");
}
