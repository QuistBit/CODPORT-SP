/* The joint map declaration supplies an animation host and map program.
 * Keep the course-only proof exclusively on the non-map path. */
static int session_controller_map_scope(const SessionControllerLease*l){
 const SessionTurretAnimationLease*b=&l->base;
 const GscSession*s=b->session;
 const GscActorControllerRequest*q=l->originalQ;
 const SessionMapControllerCall*c=sessionMapControllerCall;
 GscActorPresenceHost bridge={b->session,session_actor_presence_read,session_actor_presence_current};
 return l->mapped&&c&&c==l->map&&q&&l->qBytes==sizeof(*q)&&s&&s==c->s&&s->runtime==c->r&&b->id==c->id&&
    c->generation==q->frame_generation&&c->serial==q->actor_serial&&
    !memcmp(&q->entity,&c->owner,sizeof(c->owner))&&l->hostNow==c->hostNow&&
    !memcmp(&c->bootstrap,&l->bootstrapMap,sizeof(c->bootstrap))&&!b->cancelled&&s->busy&&s->runtime==b->runtime&&
    b->runtime&&b->id&&b->id==s->view.session_id&&b->now==s->view.logical_ms&&
    b->instance&&b->instance==gsc_runtime_instance_identity(s->runtime)&&
    !s->abort_requested&&!s->view.error[0]&&s->view.state==GSC_SESSION_RUNNING&&
    s->view.last_host_ms==l->hostNow&&s->view.origin_host_ms==c->origin&&
    !s->turret_animations_enabled&&s->root_map_enabled&&s->map_actor_animations_enabled&&
    s->actor_animations_enabled&&s->actor_program_enabled&&s->map_actor_program_enabled&&
    s->actor_bootstrap_enabled&&s->map_script_state_enabled&&s->entity_tree.scripted&&
    s->r237_frame_buckets_enabled&&s->r243_thread_start_enabled&&s->r243_thread_entities_enabled&&
    s->r243_scripted_init_dependency_enabled&&s->r243_scripted_prefix_enabled&&
    s->r243_scripted_start_enabled&&s->map_scripted_stop.invoke&&l->select&&
    !memcmp(&s->actor_animations,&c->actor,sizeof(c->actor))&&
    MapSessionResources(s,l->bootstrapMap.receipt,c->root,s->root_map,&c->presence)&&
    s->actor_cache_program==c->key.program&&s->script_roots_program==c->key.program&&
    gsc_program_identity(s->program)==c->key.program&&
    R243MapControllerOwner(s->runtime,s->animation_namespace_catalogs[0],c->root,
        l->bootstrapMap,c->key,q,b->current,b->context,&bridge);
}
static int session_controller_owner(const SessionControllerLease*l){
 return l->mapped?session_controller_map_scope(l):session_turret_animation_scope(&l->base);
}
