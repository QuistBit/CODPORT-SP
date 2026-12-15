 c.session=s;c.mapped=s->map_actor_animations_enabled;
 if(c.mapped){
   c.map.r=s->runtime;c.map.id=s->view.session_id;c.map.instance=gsc_runtime_instance_identity(s->runtime);
   c.map.program=s->actor_cache_program;c.map.logical=s->view.logical_ms;
   if(s->view.last_host_ms<0||s->view.last_host_ms>INT32_MAX)return 0;
   c.map.hostNow=(int)s->view.last_host_ms;c.map.root=s->root_map;c.map.bootstrap=s->actor_bootstrap.map_certificate;
 }else session_turret_animation_lease(s,&c.lease,q->current,q->context);
