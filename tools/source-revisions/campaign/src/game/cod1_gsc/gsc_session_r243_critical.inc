
extern int R243CriticalVMExact(const GscEntityRef*,uint32_t,const GscActorCriticalCall*);
typedef struct {
 GscRuntime*r;uint64_t id,instance,program;int logical,hostNow;
 GscMapExecutionCertificate root,bootstrap;
} CriticalMapOwner;
typedef struct {
 union {SessionTurretAnimationLease lease;CriticalMapOwner map;};
 GscSession*session;int mapped;GscActorCriticalHost host;GscEntityRef owner,entity;uint32_t method;
 GscActorCriticalCall original,forwarded,expected;const GscEntityRef*upEntity;const GscActorCriticalCall*upCall;
 uintptr_t nonce;int checking,cancelled,taken;
} R243CriticalSessionCall;
static R243CriticalSessionCall*r243CriticalSessionActive;static uintptr_t r243CriticalSessionNonce;
static int r243_critical_session_private(const void*p,size_t n){return session_animation_namespace_overlap(p,n,&r243CriticalSessionActive,sizeof(r243CriticalSessionActive))||session_animation_namespace_overlap(p,n,&r243CriticalSessionNonce,sizeof(r243CriticalSessionNonce))||(r243CriticalSessionActive&&session_animation_namespace_overlap(p,n,r243CriticalSessionActive,sizeof(*r243CriticalSessionActive)));}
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
static int r243_critical_session_current(void*token){
 R243CriticalSessionCall*c=r243CriticalSessionActive;int ok;
 if(!c||(uintptr_t)token!=c->nonce)return 0;
 if(!r243_critical_session_scope(c)){c->cancelled=1;return 0;}
 if(c->checking){c->cancelled=1;return 0;}c->checking=1;
 ok=R243CriticalVMExact(c->upEntity,c->method,c->upCall)&&r243_critical_session_scope(c);
 if(ok&&c->mapped)ok=session_actor_program_current(c->session)&&r243_critical_session_scope(c)&&
    session_r237_frame_resources_current(c->session)&&r243_critical_session_scope(c);
 c->checking=0;if(!ok)c->cancelled=1;return ok;
}
static int r243_critical_session_label(void*token,char*out,size_t cap,char*error,size_t size){
 R243CriticalSessionCall*c=r243CriticalSessionActive;int ok;
 if(!c||!r243_critical_session_current(token)||!c->original.has_argument||session_animation_namespace_private(c->session,out,cap)||session_animation_namespace_private(c->session,error,size)||session_animation_namespace_overlap(out,cap,error,size))return 0;
 ok=c->original.read_label(c->original.context,out,cap,error,size);
 return ok==1&&r243_critical_session_current(token);
}
int R243CriticalSessionTake(const GscEntityRef*e,uint32_t method,const GscActorCriticalCall*q,uint64_t epoch,int now){
 R243CriticalSessionCall*c=r243CriticalSessionActive;
 if(!c||!e||!q||c->taken||method!=c->method||
    (c->mapped&&(e!=&c->entity||q!=&c->forwarded||now!=c->map.hostNow||epoch!=c->map.root.receipt))||
    memcmp(e,&c->owner,sizeof(*e))||memcmp(q,&c->expected,sizeof(*q))||!r243_critical_session_current(q->context))return 0;
 c->taken=1;return 1;
}
static int r243_critical_session_invoke(void*user,const GscEntityRef*e,uint32_t method,const GscActorCriticalCall*q,int32_t*out,char*error,size_t cap){
 GscSession*s=user;R243CriticalSessionCall c;int ok;int32_t result=-1;
 if(!s||!e||!q||!out||!s->critical_selected||r243CriticalSessionActive||r243CriticalSessionNonce==UINTPTR_MAX||!R243CriticalVMExact(e,method,q)||
 session_animation_namespace_private(s,out,sizeof(*out))||session_animation_namespace_private(s,error,cap)||session_animation_namespace_overlap(out,sizeof(*out),error,cap))return 0;
 memset(&c,0,sizeof(c));
c.session=s;c.mapped=s->map_actor_animations_enabled;
 if(c.mapped){
   c.map.r=s->runtime;c.map.id=s->view.session_id;c.map.instance=gsc_runtime_instance_identity(s->runtime);
   c.map.program=s->actor_cache_program;c.map.logical=s->view.logical_ms;
   if(s->view.last_host_ms<0||s->view.last_host_ms>INT32_MAX)return 0;
   c.map.hostNow=(int)s->view.last_host_ms;c.map.root=s->root_map;c.map.bootstrap=s->actor_bootstrap.map_certificate;
 }else session_turret_animation_lease(s,&c.lease,q->current,q->context);
 c.host=s->critical_provider;c.owner=c.entity=*e;c.method=method;c.original=*q;c.upCall=q;c.upEntity=e;c.nonce=++r243CriticalSessionNonce;
 c.forwarded=*q;c.forwarded.context=(void*)c.nonce;c.forwarded.current=r243_critical_session_current;c.forwarded.read_label=r243_critical_session_label;c.expected=c.forwarded;
 r243CriticalSessionActive=&c;
 ok=r243_critical_session_current((void*)c.nonce)&&c.host.invoke(c.host.user,&c.entity,method,&c.forwarded,&result,error,cap)==1;
 ok=ok&&c.taken&&r243_critical_session_current((void*)c.nonce);r243CriticalSessionActive=NULL;
 if(ok)*out=result;return ok;
}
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
int gsc_session_select_r243_critical(GscSession*s,const GscActorCriticalHost*input,char*error,size_t cap){
 GscActorCriticalHost h;
 if(!s||!input||(cap&&!error)||session_animation_namespace_private(s,input,sizeof(*input))||session_animation_namespace_private(s,error,cap)||session_animation_namespace_overlap(input,sizeof(*input),error,cap))return 0;
 if(s->map_actor_animations_enabled)return session_map_critical_select(s,input,error,cap);
 h=*input;if(!session_enter(s,error,cap))return 0;
 if(s->view.state!=GSC_SESSION_EMPTY||s->program||s->runtime||!s->actor_animations_enabled||!s->native_animation_roots_enabled||s->critical_selected||!h.invoke)return session_leave_rejected(s,"critical selection requires idle configured Actor Session",error,cap);
 if(!session_animation_resources_current(s)||memcmp(input,&h,sizeof(h)))return session_leave_rejected(s,"critical selection retired",error,cap);
 s->critical_provider=h;s->critical_selected=1;s->busy=0;return 1;
}
