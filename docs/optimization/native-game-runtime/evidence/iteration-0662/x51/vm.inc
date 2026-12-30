/* Private inspection only. No callback or mutation, even on refusal. */
X51Witness X51Inspect(const GscRuntime*r,const GscProgram*g,X51Input q,GscThreadEntityAuthorityHost authority){
 X51Witness w={0},none={0};
 int freeRow=0;
 if(!r||!g||r->program!=g||!q.program||gsc_program_identity(g)!=q.program||
    !q.runtime||q.runtime!=r->array_token||!q.catalog||q.catalog!=r->animation_namespace.identity||
    !r->started||!r->bootstrap_started||!r->bootstrap_returned||r->placed_cohort||
    !r->configured_main_attempted||!r->resources_entry_serial||!r->r243_controller_enabled||
    !r->r243_thread_entities_enabled||r->r243_thread_entities.user!=authority.user||
    r->r243_thread_entities.resolve!=authority.resolve||
    !gsc_runtime_r237_frame_buckets_selected(r)||r237_busy(r)||r->r237_start_draining||
    r->r243_controller_busy||r->r243_controller_capture||r->entity_entry_depth||r->execution_budget||
    r->r237_frame_time_root||r->r237_frame_open||r->r237_frame_generation||r->now_ms||
    r237_bucket(r)!=0)return none;
 w.stamp=r237_owner_stamp(r);w.insertion=r237_insertion_next(r);w.receipt=r->r243_next_main_receipt;
 if(!w.stamp||!r237_owner_current(r,w.stamp)||!w.insertion||w.insertion==UINT64_MAX||
    !w.receipt||w.receipt==UINT64_MAX)return none;
 for(unsigned i=0;i<32;i++){
  const R243ControllerMainOwner*o=r->r243_controller_main+i;
  if(!o->used){freeRow=1;continue;}
  if(o->entity.slot==q.ref.slot||o->actor_serial==q.actor||!o->receipt||
     o->receipt>=w.receipt||o->runtime!=q.runtime)return none;
  w.used[i]=o->receipt;
 }
 return freeRow?w:none;
}
