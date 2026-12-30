static int session_r237_frame_resources_current(GscSession*);
extern int GscCriticalVMOwner(const GscRuntime*,uint64_t,uint64_t,int,const GscEntityRef*,const GscActorCriticalCall*);
static int session_map_critical_live(const R243CriticalSessionCall*c){
 GscSession*s=c->session;
 const CriticalMapOwner*m=&c->map;
 return s&&s->busy&&!s->abort_requested&&m->r&&s->runtime==m->r&&m->id&&m->instance&&m->program&&
   gsc_session_running_at(s,m->id,m->logical,m->hostNow)&&s->view.last_host_ms==m->hostNow&&
   s->map_actor_animations_enabled&&s->actor_animations_enabled&&s->map_actor_presence_enabled&&
   s->root_map_enabled&&s->actor_program_enabled&&s->map_actor_program_enabled&&s->actor_bootstrap_enabled&&
   !s->turret_animations_enabled&&s->actor_cache_ready&&m->program==s->actor_cache_program&&
   m->program==gsc_runtime_program_identity(m->r)&&m->instance==gsc_runtime_instance_identity(m->r)&&
   m->root.receipt==c->owner.epoch&&m->root.receipt==s->actor_program.epoch&&
   !memcmp(&m->root,&s->root_map,sizeof(m->root))&&
   !memcmp(&m->bootstrap,&s->actor_bootstrap.map_certificate,sizeof(m->bootstrap))&&
   m->bootstrap.receipt==s->actor_program.receipt&&
   GscCriticalVMOwner(m->r,m->program,m->instance,m->logical,c->upEntity,c->upCall);
}
static int r243_critical_session_scope(R243CriticalSessionCall*c){
 return c&&c==r243CriticalSessionActive&&!c->cancelled&&c->session&&c->session->critical_selected&&
 (c->mapped?session_map_critical_live(c):session_turret_animation_scope(&c->lease))&&
 !memcmp(&c->host,&c->session->critical_provider,sizeof(c->host))&&!memcmp(&c->entity,&c->owner,sizeof(c->owner))&&
 !memcmp(&c->forwarded,&c->expected,sizeof(c->expected))&&!memcmp(c->upEntity,&c->owner,sizeof(c->owner))&&!memcmp(c->upCall,&c->original,sizeof(c->original));
}
