/* A resuming task is free to address another Actor. Inspect the MAIN of
 * the actual receiver. Keep the retained reference with the controller.
 * No VM call, task transfer or new host pin is needed for this read. */
static int r243_prefix_previous(R243ScriptedPrefixLease*l,const GscMapExecutionCertificate*bootstrap,
 uint64_t selection,uint64_t frame){
 const GscRuntime*r=l->r;
 const GscEntityRef*ref=&l->request.entity;
 const R243ControllerMainOwner*owner=NULL;
 const Task*t;
 unsigned i;
 if(!selection)return !frame&&!l->previous;
 if(!frame||!bootstrap->receipt||!bootstrap->current||!r->r243_select_with_cleanup||!r->r243_controller_enabled||
    r->r243_controller_busy||r->r243_controller_capture||r->r243_source_failed||
    !r->r237_frame_open||r->r237_frame_generation!=frame||
    r->r237_frame_time_root!=l->time_root||l->budget!=&r->r237_frame_budget)return 0;
 for(i=0;i<32;++i){
  const R243ControllerMainOwner*candidate=r->r243_controller_main+i;
  if(!candidate->used||!state_ref_equal(ref,&candidate->entity))continue;
  if(owner)return 0;
  owner=candidate;
 }
 if(!owner||owner->initial_stop||owner->ordinary_source||owner->selection!=selection||
    owner->actor_serial!=l->actor||owner->runtime!=l->instance||!owner->last_frame||
    owner->last_frame!=frame-1||!owner->receipt||!owner->task_serial||
    owner->certificate.serial!=l->actor||!owner->certificate.current||
    !state_ref_equal(ref,&owner->certificate.owner)||
    owner->map.receipt!=bootstrap->receipt||owner->map.current!=bootstrap->current||
    !(t=owner->task)||t==l->caller||!task_member(r,t)||t->serial!=owner->task_serial||
    t->retained_owner_refs!=1||t->host_entry_pins||t->context_retired||
    (t->status!=TASK_READY&&t->status!=TASK_SLEEP&&t->status!=TASK_EVENT)||
    t->initial_self.kind!=V_ENTITY||!state_ref_equal(&t->initial_self.entity,ref)||
    memcmp(&t->certificate,&owner->certificate,sizeof(t->certificate))||
    memcmp(&t->map_certificate,&owner->map,sizeof(t->map_certificate)))return 0;
 if(l->data.serial)return owner==l->previous&&t->status==l->previousStatus&&
   !memcmp(owner,&l->previousSeal,sizeof(*owner));
 if(l->previous)return 0;
 l->previous=owner;l->previousStatus=t->status;
 memcpy(&l->previousSeal,owner,sizeof(*owner));
 return 1;
}
