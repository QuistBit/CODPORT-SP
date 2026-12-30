/* Retail GAME 20036C70 decides from the actual Actor attachment. Missing
 * presence authority or a retired read is never a negative observation. */
static int mixed_scripted_program(const GscProgram *g){
    return g && g->entity_tree_selected && g->entity_scripted_selected &&
        g->map_actor_animations_selected && g->actor_animations_selected &&
        g->map_animation_names.count && !g->turret_animations_selected &&
        !g->function_admission_selected && g->actor_presence_selected &&
        g->r243_script_state_selected;
}
static int mixed_scripted_current(GscRuntime *r,const GscEntityRef *q,uint64_t serial){
    GscEntityRef borrowed=*q;
    int ok;
    if(!r->actor_presence_enabled || r->actor_presence_busy || !r->actor_presence.current)return 0;
    r->actor_presence_busy=1;
    ok=r->actor_presence.current(r->actor_presence.user,&borrowed,serial);
    r->actor_presence_busy=0;
    return ok==1 && !r->error[0] && state_ref_equal(q,&borrowed);
}
static int mixed_scripted_role(GscRuntime *r,const GscEntityRef *q,uint64_t *serial){
    GscEntityRef owner=*q,borrowed=*q;
    GscActorPresenceHost h=r->actor_presence;
    Task *t=r->executing_task;
    uint64_t stamp,observed=0;
    int ok;
    char why[128]={0};
    if(!r->r243_thread_start_enabled || !r->actor_presence_enabled || !h.read || !h.current || r->actor_presence_busy ||
       r->entity_method_busy || r->entity_tree_active || r->entity_sequence_busy ||
       !t || t->status!=TASK_READY || t->host_entry_pins==UINT_MAX || !r->advancing ||
       !animation_namespace_scope(r) || !r->r243_scripted_prefix_enabled ||
       !r->r243_scripted_start_enabled || !mixed_scripted_program(r->program))return 0;
    stamp=t->serial;
    ++t->host_entry_pins;
    r->entity_method_busy=1;
    r->actor_presence_busy=1;
    ok=entity_task_current(r) && state_entity_live(r,&owner)==1 &&
        h.read(h.user,&borrowed,&observed,why,sizeof(why))==1 &&
        !r->error[0] && state_ref_equal(&owner,&borrowed);
    r->actor_presence_busy=0;
    ok=ok && r->executing_task==t && t->serial==stamp && t->status==TASK_READY &&
        entity_task_current(r) && state_entity_live(r,&owner)==1 &&
        !memcmp(&h,&r->actor_presence,sizeof(h)) && mixed_scripted_current(r,&owner,observed) &&
        r->executing_task==t && t->serial==stamp && t->status==TASK_READY &&
        entity_task_current(r) && !r->error[0] && animation_namespace_scope(r) &&
        !memcmp(&h,&r->actor_presence,sizeof(h)) && state_ref_equal(q,&owner);
    r->entity_method_busy=0;
    --t->host_entry_pins;
    if(ok)*serial=observed;
    return ok;
}
static int r243_routed_prefix(GscRuntime*,const Value*,const Value*,int,int,uint64_t);
