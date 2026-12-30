typedef struct {
 GscSession*s;GscRuntime*r;const GscProgram*g;uint64_t id;int mapped;
 R243AnimTimeRequest q;const R243AnimTimeRequest*source;
 GscMapExecutionCertificate map;R243AnimTimeHost provider;
 int(*current)(void*);void*context;
} R243AnimTimeSessionIdentity;
typedef struct {R243AnimTimeSessionIdentity id,seal;R243AnimTimeReply reply;char error[384];int phase;uint64_t serial;uintptr_t read;uint32_t answer;} R243AnimTimeSessionFrame;
static R243AnimTimeSessionFrame*r243AnimTimeSessionActive;
static int r243_animtime_session_private(const void*p,size_t n){
 return session_animation_namespace_overlap(p,n,&r243AnimTimeSessionActive,sizeof(r243AnimTimeSessionActive))||
  (r243AnimTimeSessionActive&&session_animation_namespace_overlap(p,n,r243AnimTimeSessionActive,sizeof(*r243AnimTimeSessionActive)));
}
static int r243_animtime_session_scope(R243AnimTimeSessionFrame*f){
 const R243AnimTimeSessionIdentity*i;GscSession*s;
 if(!f||r243AnimTimeSessionActive!=f||memcmp(&f->id,&f->seal,sizeof(f->id)))return 0;i=&f->seal;s=i->s;
 return s&&s->animtime_query_enabled&&s->map_actor_animations_enabled==i->mapped&&s->busy&&!s->abort_requested&&!s->view.error[0]&&s->view.state==GSC_SESSION_RUNNING&&
  s->runtime==i->r&&s->program==i->g&&s->view.session_id==i->id&&i->id&&s->view.logical_ms==i->q.now&&
  i->q.runtime==gsc_runtime_instance_identity(i->r)&&!memcmp(&s->animation_namespace_map,&i->map,sizeof(i->map))&&
  !memcmp((&s->animtime_provider),&i->provider,sizeof(i->provider))&&!memcmp(i->source,&i->q,sizeof(i->q));
}
static int r243_animtime_session_current(R243AnimTimeSessionFrame*f){
 return r243_animtime_session_scope(f)&&R243AnimTimeExactCallCurrent(&f->seal.q,f->seal.current,f->seal.context)&&
  r243_animtime_session_scope(f)&&session_animation_resources_current(f->seal.s)&&r243_animtime_session_scope(f);
}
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
int R243AnimTimeSessionBuffersCurrent(const R243AnimTimeRequest*q,const R243AnimTimeReply*out,const char*error,size_t cap,int(*current)(void*),void*context){
 R243AnimTimeSessionFrame*f=r243AnimTimeSessionActive;
 return f&&q==&f->id.q&&out==&f->reply&&error==f->error&&cap==sizeof(f->error)&&
  f->seal.current==current&&f->seal.context==context&&r243_animtime_session_current(f);
}
static int r243_animtime_session_validate(void*user,const GscEntityRef*entity){
 GscSession*s=user;const R243AnimTimeHost*provider;if(!s)return 0;provider=&s->animtime_provider;
 return s&&s->animtime_query_enabled&&s->runtime&&s->busy&&!s->abort_requested&&s->view.state==GSC_SESSION_RUNNING&&
  !s->view.error[0]&&provider&&provider->validate&&session_animation_resources_current(s)&&provider->validate(provider->user,entity)==1&&session_animation_resources_current(s);
}
static int r243_animtime_session_query(void*user,const R243AnimTimeRequest*input,R243AnimTimeReply*out,char*error,size_t cap,int(*current)(void*),void*context){
 GscSession*s=user;R243AnimTimeSessionFrame f;int accepted=0,ok=0;
 if(!s||!input||!out||!current||r243AnimTimeSessionActive||!s->animtime_query_enabled)return 0;
 memset(&f,0,sizeof(f));f.id.s=s;f.id.r=s->runtime;f.id.g=s->program;f.id.id=s->view.session_id;f.id.q=*input;f.id.source=input;f.id.mapped=s->map_actor_animations_enabled;
 f.id.map=s->animation_namespace_map;f.id.provider=s->animtime_provider;f.id.current=current;f.id.context=context;
 f.seal=f.id;f.reply.bits=0x7fc00000u;r243AnimTimeSessionActive=&f;
 if(f.seal.mapped){
  if(!r243_animtime_session_scope(&f)||!session_animation_resources_current(s)||
     !r243_animtime_session_scope(&f))goto done;
 }else if(!r243_animtime_session_current(&f))goto done;
 /* Preserve the genuine VM Current and copied intent through the pure GAME
  * read. Session's own sealed context is checked before and after publication. */
 accepted=f.seal.provider.query(f.seal.provider.user,&f.id.q,&f.reply,f.error,sizeof(f.error),current,context);f.error[sizeof(f.error)-1]=0;
 if(f.seal.mapped){
  if(f.phase!=3||f.answer!=f.reply.bits||!r243_animtime_session_scope(&f))goto done;
 }else if(!r243_animtime_session_current(&f))goto done;
 if(accepted!=1||!Cod1ValidPhase(f.reply.bits))goto done;ok=1;
done:
 r243AnimTimeSessionActive=NULL;
 if(!ok){if(error&&cap)snprintf(error,cap,"animtime Session query refused: %s",f.error[0]?f.error:"caller/map/context retired");return 0;}
 *out=f.reply;return 1;
}
int gsc_session_select_r243_animtime(GscSession*s,const R243AnimTimeHost*input,char*error,size_t cap){
 R243AnimTimeHost copy;
 if(!s||!input||(cap&&!error)||session_animation_namespace_private(s,input,sizeof(*input))||session_animation_namespace_private(s,error,cap))return 0;
 copy=*input;if(!copy.validate||!copy.query||!session_enter(s,error,cap))return 0;
 if(s->view.state!=GSC_SESSION_EMPTY||s->program||s->runtime||!s->animation_namespace_enabled||s->animtime_query_enabled||!session_animation_resources_current(s))return session_leave_rejected(s,"R243 animtime needs idle live namespace Session",error,cap);
 s->animtime_provider=copy;s->animtime_query_enabled=1;s->busy=0;return 1;
}
static int r243_animtime_program_select(GscSession*s){return !s->animtime_query_enabled||R243ProgramSelectAnimTime(s->program);}
int R243AnimTimeSessionHostTimeCurrent(const R243AnimTimeRequest*q,int hostNow){
 R243AnimTimeSessionFrame*f=r243AnimTimeSessionActive;GscSession*s;
 if(!f||!q||memcmp(q,&f->seal.q,sizeof(*q))||!r243_animtime_session_current(f))return 0;
 s=f->seal.s;
 return hostNow>=0&&s->view.origin_host_ms>=0&&f->seal.q.now>=0&&s->view.origin_host_ms<=INT_MAX-f->seal.q.now&&hostNow==s->view.origin_host_ms+f->seal.q.now&&r243_animtime_session_current(f);
}
static int r243_animtime_runtime_bind(GscSession*s){
 R243AnimTimeHost host;if(!s->animtime_query_enabled)return 1;
 memset(&host,0,sizeof(host));host.user=s;host.validate=r243_animtime_session_validate;host.query=r243_animtime_session_query;
 if(!session_animation_resources_current(s)||!R243RuntimeSelectAnimTime(s->runtime,&host)||!session_animation_resources_current(s))return 0;
 if(s->map_actor_animations_enabled)puts("R243 ANIMTIME_SESSION_BOUND mapActorRead1 clockGrant0");
 else puts("R243 ANIMTIME_SESSION_BOUND selectedTypedActorPredicate1 nativePathOwnerNotInferred1 liveCourseProfile1");return 1;
}
