int gsc_session_select_r232_randomfloat_range(GscSession*s,char*error,size_t cap){
    if((cap&&!error)||session_animation_namespace_private(s,error,cap))return 0;
    if(!session_enter(s,error,cap))return 0;
    if(s->view.state!=GSC_SESSION_EMPTY||s->program||s->runtime||!s->turret_animations_enabled||
       !s->dynamic_randomfloat_enabled||!s->randomfloat_enabled||!s->randomfloat.draw||s->float32_randomfloat_enabled||s->random_range_enabled)
        return session_leave_rejected(s,"randomFloatRange requires idle two-ATR Session and real shared draw host",error,cap);
    if(!session_animation_resources_current(s))return session_leave_rejected(s,"randomFloatRange map/resource scope retired",error,cap);
    s->random_range_enabled=1;s->busy=0;return 1;
}

int gsc_session_select_float32_random_range(GscSession*s,char*error,size_t cap){
 if(!s||(cap&&!error)||session_animation_namespace_private(s,error,cap))return 0;
 if(!session_enter(s,error,cap))return 0;
 if(s->view.state!=GSC_SESSION_EMPTY||s->program||s->runtime||!s->float32_randomfloat_enabled||s->random_range_enabled||
  !s->dynamic_randomfloat_enabled||!s->randomfloat_enabled||!s->randomfloat.draw||
  s->float32_randomfloat_profile.precision_bits!=53||s->float32_randomfloat_profile.rounding!=GSC_FLOAT_ROUND_NEAREST)
  return session_leave_rejected(s,"typed range requires idle PC53/nearest float32 Session and shared draw host",error,cap);
 s->float32_random_range_enabled=s->random_range_enabled=1;s->busy=0;return 1;
}
