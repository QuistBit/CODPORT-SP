/* A linked actor can give up a hand weapon and start a scripted action
 * during the last wait of its run MAIN. Keep that particular wait alive
 * until SELECT at H. Only the normal replacement sends killanimscript,
 * cancels the archive and drops the controller's retained reference. */
static R243ControllerMainOwner *r243_run_owner(GscRuntime*r,const GscEntityRef*entity){
 R243ControllerMainOwner*o=NULL;
 unsigned i;
 for(i=0;i<32;i++){
  R243ControllerMainOwner*m=r->r243_controller_main+i;
  if(!m->used||!state_ref_equal(&m->entity,entity))continue;
  if(o)return NULL;
  o=m;
 }
 return o;
}
static int r243_run_current(GscRuntime*r,const R243ControllerMainOwner*o,const Task*t){
 const uint64_t frame=r->r237_frame_generation;
 int i,count=0;
 if(!r->map_actor_animations_enabled||!r->state_enabled||!r->endon_enabled||
    !r->r243_controller_enabled||!r->r243_controller.disarmed_run_frame||
    !r->r243_select_with_cleanup||r->r243_controller_busy||
    r->r243_controller_capture||r->r243_actor_script_scope||r->r243_source_step_active||
    !r->advancing||!r->r237_frame_open||frame<2||r->r237_frame_target_ms!=r->now_ms||
    r->execution_budget!=&r->r237_frame_budget||!r237_owner_current(r,r->r237_frame_time_root)||
    !o||!o->used||o->initial_stop||o->ordinary_source!=2||o->last_frame!=frame-1||
    !o->receipt||!o->selection||o->resumed_generation||o->death_endon_receipt||o->sequence_end_receipt||
    !o->runtime||o->runtime!=r->array_token||!o->actor_serial||!o->certificate.current||
    o->certificate.serial!=o->actor_serial||!state_ref_equal(&o->certificate.owner,&o->entity)||
    !o->map.current||!o->map.receipt||!t||t!=o->task||!task_member(r,t)||!t->serial||
    t->serial!=o->task_serial||t->map_path_main!=t->serial||t->status!=TASK_SLEEP||
    t->context_retired||t->host_entry_pins||t->retained_owner_refs!=1||t->depth<=0||
    t->depth>MAX_FRAMES||t->initial_self.kind!=V_ENTITY||
    !state_ref_equal(&t->initial_self.entity,&o->entity)||
    memcmp(&t->certificate,&o->certificate,sizeof(o->certificate))||
    memcmp(&t->map_certificate,&o->map,sizeof(o->map))||
    t->endon_count<1||t->endon_count>GSC_ENDON_CAPACITY)return 0;
 for(i=0;i<t->endon_count;i++)if(t->endon[i].scope==EVENT_ENTITY&&
   state_ref_equal(&t->endon[i].owner,&o->entity)&&!strcmp(t->endon[i].event,"killanimscript"))count++;
 return count==1;
}
static int r243_run_sleep(GscRuntime*r,const R243ControllerMainOwner*o){
 const Task*t=o->task;
 return r243_run_current(r,o,t)&&t->r237_enqueued&&t->r237_insertion&&
   t->r243_time_root_incarnation==r->r237_frame_time_root&&
   t->wake_ms>=r237_bucket(r)&&t->wake_ms<r->now_ms;
}
/* Read only the VM's script fields. The call site has already committed
 * the model method. The former hand and weapon fields are still intact
 * until the interpreter executes the subsequent assignments. */
static int r243_run_hand(GscRuntime*r,const Value*self,const char*hand,const char*model){
 const int side=state_field_index(r,self,"anim_gunHand");
 const int gun=state_field_index(r,self,"anim_gunInHand");
 if(side<0||r->state_fields[side].value.kind!=V_STRING||
    strcmp(r->state_fields[side].value.str,hand))return 0;
 if(!model)return gun<0||r->state_fields[gun].value.kind==V_UNDEFINED;
 return gun>=0&&r->state_fields[gun].value.kind==V_STRING&&
    !strcmp(r->state_fields[gun].value.str,model);
}
static void r243_run_attachment(GscRuntime*r,const Value*self,int method,const Value*args,int argc){
 R243ControllerMainOwner*o;
 const char*side;
 if(!r->r237_frame_open||r->r243_controller_busy||!r->r243_controller_enabled||
    !r->r243_controller.disarmed_run_frame||
    !self||self->kind!=V_ENTITY||!r->executing_task)return;
 if(method!=GSC_ENTITY_METHOD_DETACH&&r->r243_disarm_frame!=r->r237_frame_generation)return;
 o=r243_run_owner(r,&self->entity);
 if(!o||o->ordinary_source!=2)return;
 memset(&o->disarm,0,sizeof(o->disarm));
 if(method!=GSC_ENTITY_METHOD_DETACH||argc!=2||!args||args[0].kind!=V_STRING||
    !args[0].str[0]||args[1].kind!=V_STRING||!r243_run_sleep(r,o))return;
 if(control_field_equal(args[1].str,"tag_weapon_right"))side="right";
 else if(control_field_equal(args[1].str,"tag_weapon_left"))side="left";
 else return;
 if(!r243_run_hand(r,self,side,args[0].str))return;
 o->disarm.frame=r->r243_disarm_frame=r->r237_frame_generation;
 o->disarm.insertion=o->task->r237_insertion;
 o->disarm.wake=o->task->wake_ms;
}
/* Admission zero runs the original INIT too. It must not park a MAIN. */
static void r243_run_scripted(GscRuntime*r,const GscEntityExecutionCertificate*target,int admitted){
 R243ControllerMainOwner*o=r243_run_owner(r,&target->owner);
 if(!o||o->disarm.frame!=r->r237_frame_generation||r->r243_controller_busy)return;
 if(admitted!=1||o->disarm.admitted||o->actor_serial!=target->serial||!target->current||
    !r243_run_sleep(r,o)||o->task->r237_insertion!=o->disarm.insertion||
    o->task->wake_ms!=o->disarm.wake||!r243_run_hand(r,&o->task->initial_self,"none",NULL)){
  memset(&o->disarm,0,sizeof(o->disarm));return;
 }
 o->disarm.admitted=1;
}
/* The ordinary queue has restored the timed archive, taken the old key
 * and refreshed the owner. Reoffer only this exact, still sleeping root
 * at the exclusive boundary. No script is entered and no key is edited
 * in place. A fresh insertion cannot qualify a second time. */
static int r243_run_handoff(GscRuntime*r,Task*t,uint64_t stamp,uint64_t insertion){
 R243ControllerMainOwner*o;
 if(t->initial_self.kind!=V_ENTITY||!insertion||!stamp||stamp!=r->r237_frame_time_root||
    r->executing_task||t->r237_enqueued||t->r237_insertion||t->r243_time_root_incarnation||
    t->wait_archive||t->wake_ms!=r237_bucket(r)||t->wake_ms>=r->now_ms)return 0;
 o=r243_run_owner(r,&t->initial_self.entity);
 if(!o||!o->disarm.admitted||o->disarm.frame!=r->r237_frame_generation||
    o->disarm.wake!=t->wake_ms||o->disarm.insertion!=insertion||!r243_run_current(r,o,t)||
    !r243_run_hand(r,&t->initial_self,"none",NULL)||
    r->r243_controller.disarmed_run_frame(&o->entity,o->actor_serial,o->runtime,r->animation_namespace.identity,
                          o->selection,o->disarm.frame,r->now_ms)!=1)return 0;
 memset(&o->disarm,0,sizeof(o->disarm));
 if(!r237_queue_offer(r,t,r->now_ms,0)||!stack_wait_queue_suspend(r,t,stamp))return -1;
 return 1;
}
