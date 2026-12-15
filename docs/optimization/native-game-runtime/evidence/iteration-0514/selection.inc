static int session_map_critical_select(GscSession*s,const GscActorCriticalHost*input,char*error,size_t cap){
 GscMapExecutionCertificate map=s->root_map;
 GscActorCriticalHost h=*input;
 if(s->busy||s->view.state!=GSC_SESSION_EMPTY||s->program||s->runtime||s->view.error[0]||
    s->abort_requested||!s->root_map_enabled||!s->map_actor_program_enabled||!s->actor_program_enabled||
    s->actor_bootstrap_enabled||!s->actor_animations_enabled||!s->map_actor_animations_enabled||
    !s->map_actor_presence_enabled||!s->animation_namespace_enabled||!s->map_animation_names.count||
    s->turret_animations_enabled||s->critical_selected||!h.invoke||
    !map.receipt||!map.current||map.receipt!=s->actor_program.epoch)
    return session_reject(error,cap,"critical methods require idle map Actor owners");
 if(!session_enter(s,error,cap))return 0;
 if(!session_animation_resources_current(s)||!session_actor_program_current(s)||
    !session_animation_resources_current(s)||memcmp(input,&h,sizeof(h))||
    memcmp(&map,&s->root_map,sizeof(map)))
    return session_failed(s,"critical map owner retired during selection",error,cap);
 s->critical_provider=h;s->critical_selected=1;s->busy=0;return 1;
}
