int gsc_session_select_float32_randomfloat(GscSession *s,const GscModuleFloatArithmeticProfile *input,char *error,size_t cap) {
 GscModuleFloatArithmeticProfile copy;
 if(!s||!input||(cap&&!error)||session_animation_namespace_private(s,input,sizeof(*input))||
    session_animation_namespace_private(s,error,cap)||session_animation_namespace_overlap(input,sizeof(*input),error,cap))return 0;
 copy=*input;
 if(!session_enter(s,error,cap))return 0;
 if(s->view.state!=GSC_SESSION_EMPTY||s->program||s->runtime||!s->dynamic_randomfloat_enabled||!s->randomfloat_enabled||!s->randomfloat.draw||
    s->float32_randomfloat_enabled||s->random_range_enabled||s->r232_source_float_enabled||s->map_source_float_enabled||
    !gsc_float32_randomfloat_profile_valid(&copy))
  return session_leave_rejected(s,"typed float32 randomfloat requires idle Session, explicit profile and shared draw host",error,cap);
 s->float32_randomfloat_profile=copy;s->float32_randomfloat_enabled=1;s->busy=0;return 1;
}
