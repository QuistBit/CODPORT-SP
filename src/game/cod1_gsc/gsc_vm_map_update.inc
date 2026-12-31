/* This is the live retained MAIN, including later visits that have no new
 * task to transfer. Authorization ends before the result is published. */
int R243MapUpdateOwner(const GscRuntime*r,const GscActorControllerRequest*q,
 int(*current)(void*),void*ctx,uint64_t selection){
 const R243MainCapture*c;
 const R243ControllerMainOwner*owner;
 const Task*t;
 unsigned i;
 if(!selection||!r||!q||!r->map_actor_animations_enabled||!r->r243_select_with_cleanup||
    !r->advancing||r->executing_task||r->r243_actor_script_scope||r->r243_source_step_active||
    r->entity_entry_depth||r237_bucket(r)!=r->now_ms||current!=r243_controller_current||
    !gsc_runtime_r243_controller_request_input(r,q,sizeof(*q),current,ctx))return 0;
 c=r->r243_controller_capture;
 if(c->lease!=ctx||c->initial_stop||c->ordinary_source||c->pending||c->running||
    c->runningSerial||c->runningFunction||!(owner=c->updating))return 0;
 for(i=0;i<32&&owner!=r->r243_controller_main+i;++i){}
 if(i==32||memcmp(owner,&c->updateSeal,sizeof(*owner))||!owner->used||owner->initial_stop||
    owner->ordinary_source||owner->runtime!=q->runtime_identity||owner->actor_serial!=q->actor_serial||
    owner->selection!=selection||!owner->receipt||owner->last_frame>=q->frame_generation||
    !state_ref_equal(&owner->entity,&q->entity)||!(t=owner->task)||
    !r243_main_task_owned(r,t,owner->task_serial)||t->host_entry_pins||t->retained_owner_refs!=1||
    t->initial_self.kind!=V_ENTITY||!state_ref_equal(&t->initial_self.entity,&q->entity)||
    memcmp(&t->certificate,&owner->certificate,sizeof(t->certificate))||
    memcmp(&t->map_certificate,&owner->map,sizeof(t->map_certificate))||
    memcmp(&owner->map,&c->lease->map,sizeof(owner->map)))return 0;
 if(q->ended_selection||owner->sequence_end_receipt||t->status==TASK_DEAD){
    return q->ended_selection==selection&&!c->claimed&&!c->armed&&!c->owner&&!c->claimed_task&&
       r243_scripted_sequence_ended(c->lease,owner,0);
 }
 if(c->claimed)
    return c->armed&&c->owner==owner&&c->claimed_receipt==owner->receipt&&t==c->claimed_task&&
       t->serial==c->claimed_serial&&!memcmp(owner,&c->owner_seal,sizeof(*owner))&&
       c->selection.source_changed&&c->selection.selection_serial==selection;
 return !c->armed&&!c->owner&&!c->claimed_task&&owner->last_frame!=0;
}
