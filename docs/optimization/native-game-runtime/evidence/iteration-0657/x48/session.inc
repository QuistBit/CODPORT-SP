X47View X48Session(const GscSession*s,uint64_t id,uint64_t early,uint64_t program,
 uint64_t runtime,uint64_t catalog,int now,int(*rootCurrent)(uint64_t),
 const GscEntityExecutionCertificate*cert){
 X47View z={0};
 if(!s||!id||id!=s->view.session_id||s->busy||s->abort_requested||s->view.error[0]||
    s->view.state!=GSC_SESSION_RUNNING||s->view.logical_ms||s->view.origin_host_ms!=now||
    s->view.last_host_ms!=now||!s->runtime||s->r237_suspended_phase||
    s->actor_map_busy||s->actor_bootstrap_running||!cert||!cert->current||!cert->serial){
  z.kind=-2;return z;
 }
 if(!s->root_map_enabled||!s->root_map.receipt||s->root_map.receipt!=cert->owner.epoch||
    !rootCurrent||s->root_map.current!=rootCurrent||!s->actor_bootstrap_enabled||
    !s->actor_bootstrap.map_certificate.current||!early||
    s->actor_bootstrap.map_certificate.receipt!=early){z.kind=-3;return z;}
 if(!program||s->actor_cache_program!=program||s->script_roots_program!=program||
    !MapSessionResources(s,early,s->root_map,s->root_map,&s->actor_presence)){
  z.kind=-4;return z;
 }
 return X48Runtime(s->runtime,id,runtime,catalog,cert,&s->actor_bootstrap.map_certificate);
}
