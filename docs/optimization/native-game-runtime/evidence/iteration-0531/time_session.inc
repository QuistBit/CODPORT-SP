static int session_actor_map_current(GscSession*);
static int Cod1SessionTimeExact(R243AnimTimeSessionFrame*f,const Cod1TimeRead*r){
 return f&&r&&r->request==&f->id.q&&r->reply==&f->reply&&r->current==f->seal.current&&
  r->context==f->seal.context&&r->error==f->error&&r->cap==sizeof(f->error)&&
  r->host>=0&&f->seal.mapped&&r243_animtime_session_scope(f)&&
  f->seal.s->view.last_host_ms==r->host&&gsc_session_running_at(f->seal.s,f->seal.id,f->seal.q.now,r->host);
}
int Cod1SessionTimeTake(const Cod1TimeRead*r){
 R243AnimTimeSessionFrame*f=r243AnimTimeSessionActive;
 if(!Cod1SessionTimeExact(f,r)||f->phase||r->serial||f->reply.bits!=0x7fc00000u)return 0;
 f->read=(uintptr_t)r;f->phase=-2;return 1;
}
Cod1TimeView Cod1SessionTimeView(GscSession*s,uint64_t id,uint64_t early,GscMapExecutionCertificate map,
 const GscActorPresenceHost*p,const Cod1TimeRead*r,int finish,uint32_t bits){
 R243AnimTimeSessionFrame*f=r243AnimTimeSessionActive;
 Cod1TimeView none={0},v;
 if(!Cod1SessionTimeExact(f,r)||s!=f->seal.s||id!=f->seal.id||
    (finish?f->phase!=2||f->serial!=r->serial||(uintptr_t)r!=f->read:f->phase!=-2||!r->serial||(uintptr_t)r!=f->read)||
    !s->map_actor_program_enabled||!s->actor_admission_attempted||!s->actor_bootstrap_enabled||
    !s->root_map_enabled||s->root_map.receipt!=map.receipt||s->root_map.current!=map.current||
    s->animation_namespace_map_busy||s->actor_program_busy||!s->actor_cache_ready||
    !s->script_roots_ready||!s->animation_namespace_enabled||!s->map_animation_names.count||
    !early||early!=s->actor_program.receipt||early!=s->actor_bootstrap.map_certificate.receipt||
    s->actor_program.epoch!=map.receipt||f->seal.map.receipt!=map.receipt||f->seal.map.current!=map.current||
    !p||!s->actor_presence_enabled||!s->map_actor_presence_enabled||p->user!=s->actor_presence.user||
    p->current!=s->actor_presence.current||p->read!=s->actor_presence.read||
    f->seal.q.program!=s->actor_cache_program||f->seal.q.program!=s->script_roots_program||
    f->seal.q.program!=gsc_program_identity(s->program))return none;
 v=Cod1VMTimeView(f->seal.r,s->animation_namespace_catalogs[0],map,f->seal.source,r->current,r->context,finish,bits);
 if(!v.source)return none;
 if(!finish){f->serial=r->serial;f->phase=1;}
 else{f->answer=bits;f->phase=3;f->read=0;}
 return v;
}
/* Do the last external validations while GAME still guards its snapshot.
 * Neither Session nor VM invokes a callback after the second pure view. */
int Cod1SessionTimeValidate(const Cod1TimeRead*r){
 R243AnimTimeSessionFrame*f=r243AnimTimeSessionActive;
 if(!Cod1SessionTimeExact(f,r)||f->read!=(uintptr_t)r||f->serial!=r->serial||f->phase!=1)return 0;
 f->phase=-1;
 if(!session_actor_program_current(f->seal.s)||!Cod1SessionTimeExact(f,r)||
    !session_actor_map_current(f->seal.s)||!Cod1SessionTimeExact(f,r)||
    !r243_animtime_session_current(f)||!Cod1SessionTimeExact(f,r)||f->phase!=-1||f->serial!=r->serial)return 0;
 f->phase=2;return 1;
}
