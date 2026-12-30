/* The initial calendar step owns the MAIN that was just transferred.
 * The executing-task witness from the start command must already be gone. */
static int r243_map_transferred_main(const GscRuntime*r,const GscActorControllerRequest*q,uint64_t selection){
 const R243MainCapture*c;
 const R243ControllerMainOwner*owner;
 const Task*t;
 unsigned i;
 c=r->r243_controller_capture;
 if(!c||!c->lease||!c->armed||!c->claimed||c->initial_stop||c->ordinary_source!=q->locomotion_source||c->pending||c->running||
    c->runningSerial||c->runningFunction||!c->selection.source_changed||
    c->selection.selection_serial!=selection||!(owner=c->owner))return 0;
 for(i=0;i<32&&owner!=r->r243_controller_main+i;++i){}
 if(i==32||memcmp(owner,&c->owner_seal,sizeof(*owner))||!owner->used||owner->initial_stop||
    owner->ordinary_source!=q->locomotion_source||owner->runtime!=q->runtime_identity||owner->actor_serial!=q->actor_serial||
    owner->selection!=selection||!owner->receipt||owner->receipt!=c->claimed_receipt||
    !state_ref_equal(&owner->entity,&q->entity)||owner->task_serial!=c->claimed_serial||
    !(t=owner->task)||t!=c->claimed_task||!r243_main_task_owned(r,t,c->claimed_serial))return 0;
 return t->retained_owner_refs==1&&!t->host_entry_pins&&!t->context_retired&&
    (t->status!=TASK_DEAD||r243_map_returned_main(r,t,owner->ordinary_source)||
     r243_map_overlay_finished(r,t,owner->ordinary_source))&&
    t->initial_self.kind==V_ENTITY&&state_ref_equal(&t->initial_self.entity,&q->entity)&&
    !memcmp(&t->certificate,&owner->certificate,sizeof(t->certificate))&&
    !memcmp(&owner->certificate,&c->selection.certificate,sizeof(owner->certificate))&&
    !memcmp(&t->map_certificate,&owner->map,sizeof(t->map_certificate))&&
    !memcmp(&owner->map,&c->lease->map,sizeof(owner->map));
}
static int r243_map_retained_main(const GscRuntime*r,const GscActorControllerRequest*q,uint64_t selection){
 const R243MainCapture*c=r->r243_controller_capture;
 return c&&c->lease==r->r243_source_step_lease&&r->r243_source_step_lease_bytes==sizeof(*c->lease)&&
    r243_map_transferred_main(r,q,selection);
}
int R243MapStepOwner(const GscRuntime*r,const GscActorControllerRequest*q,
 const GscActorControllerAnimationServices*api,int(*current)(void*),void*ctx,uint64_t selection){
 if(!selection||!api||!r||!q||!r->map_actor_animations_enabled||
    !r->r243_select_with_cleanup||!r->r243_actor_script_scope||r->entity_entry_depth||
    !r->r243_source_step_active||r->r243_source_failed||!r->advancing||r->executing_task||
    current!=r243_controller_step_current||ctx!=r->r243_source_step_owner||
    api!=r->r243_source_step_api||r->r243_source_step_api_bytes!=sizeof(*api)||
    api->context!=ctx||api->current!=current||api->run_current!=r243_controller_step_run||
    api->notify!=r243_controller_step_notify||r->execution_budget!=&r->r237_frame_budget||
    r237_bucket(r)!=r->r243_previous_host_ms||
    !gsc_runtime_r243_controller_request_input(r,q,sizeof(*q),current,ctx))return 0;
 return r243_map_retained_main(r,q,selection);
}
#include "gsc_vm_map_attachment.inc"
