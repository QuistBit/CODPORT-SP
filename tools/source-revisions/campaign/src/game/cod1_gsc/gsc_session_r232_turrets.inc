int gsc_session_select_r232_turrets(GscSession *s,const GscTurretHost *host,
    char *error,size_t size) {
    if(s&&error&&size&&((uintptr_t)error<=(uintptr_t)s?
       (uintptr_t)s-(uintptr_t)error<size:(uintptr_t)error-(uintptr_t)s<sizeof(*s)))return 0;
    if(host&&error&&size&&((uintptr_t)error<=(uintptr_t)host?
       (uintptr_t)host-(uintptr_t)error<size:(uintptr_t)error-(uintptr_t)host<sizeof(*host)))return 0;
    if(!s||!host||!host->invoke||s->busy||s->program||s->runtime||s->turrets_enabled||
       !s->dynamic_randomfloat_enabled||!s->state_enabled||!s->results_enabled||
       !s->entities_enabled||
       ((uintptr_t)host<=(uintptr_t)s?(uintptr_t)s-(uintptr_t)host<sizeof(*host):
        (uintptr_t)host-(uintptr_t)s<sizeof(*s)))
        return session_reject(error,size,"turrets require an idle selected entity/results Session and real host");
    s->turrets=*host;s->turrets_enabled=1;return 1;
}
typedef struct {
    GscSession *session;uint64_t id;int logical_ms;GscRuntime *runtime;
    GscTurretHost host;int (*current)(void *);void *context;int checking,cancelled;
    GscNativeTurretEvents native;int kind,map,issued;
    const GscTurretRequest *request,*input;GscTurretRequest original;
} SessionR232TurretLease;
static SessionR232TurretLease *session_native_turret_active;
static int session_map_event_owner(const SessionR232TurretLease*,const void*,size_t);
static int session_turret_scope(const SessionR232TurretLease *l) {
    GscSession *s=l->session;
    return !l->cancelled&&s&&l->map==s->map_turret_commands&&
        (!l->map||session_map_event_owner(l,NULL,0))&&s->busy&&!s->abort_requested&&!s->view.error[0]&&s->turrets_enabled&&
        s->view.state==GSC_SESSION_RUNNING&&s->view.session_id==l->id&&
        s->view.logical_ms==l->logical_ms&&s->runtime==l->runtime&&l->runtime&&
        !memcmp(&s->turrets,&l->host,sizeof(l->host))&&
        (!l->request||(!memcmp(l->request,&l->original,sizeof(l->original))&&
                       !memcmp(l->input,&l->original,sizeof(l->original))));
}
static int session_turret_current(void *p) {
    SessionR232TurretLease *l=p;int ok;
    if(!session_turret_scope(l))return 0;
    if(l->checking){l->cancelled=1;return 0;}
    l->checking=1;ok=l->current&&l->current(l->context)==1&&session_turret_scope(l);
    l->checking=0;return ok;
}
static int session_native_turret_overlap(const void*a,size_t an,const void*b,size_t bn){
    return a&&b&&an&&bn&&((uintptr_t)a<=(uintptr_t)b?(uintptr_t)b-(uintptr_t)a<an:(uintptr_t)a-(uintptr_t)b<bn);
}
int gsc_session_select_native_turret_events(GscSession*s,char*error,size_t size){
    if((size&&!error)||(s&&(session_native_turret_overlap(s,sizeof(*s),error,size)||
       (s->runtime&&!gsc_runtime_storage_separate(s->runtime,error,size)))))return 0;
    if(!s||s->view.state!=GSC_SESSION_EMPTY||s->busy||s->program||s->runtime||s->native_turret_events_enabled||!s->turrets_enabled||
       (s->map_turret_commands&&(!s->root_map_enabled||!s->map_actor_program_enabled||s->turrets.user!=s))||
       !s->event_payloads_enabled||!s->execution_extensions||!s->r237_frame_buckets_enabled)
        return session_reject(error,size,"native turret events require an idle selected turret/event Session");
    s->native_turret_events_enabled=1;return 1;
}
static SessionR232TurretLease*session_native_turret_find(void*p,uint64_t token){
    SessionR232TurretLease*l=session_native_turret_active;
    return l&&token&&l->native.token==token&&p==(void*)(uintptr_t)token&&
        l->kind==GSC_TURRET_SHOOT&&session_turret_scope(l)?l:NULL;
}
static int session_native_turret_current(void*p,uint64_t token){
    SessionR232TurretLease*l=session_native_turret_find(p,token);return l&&session_turret_current(l);
}
static int session_native_turret_current_raw(void*p){return session_native_turret_current(p,(uint64_t)(uintptr_t)p);}
static int session_native_turret_begin(void*p,uint64_t token,const GscEntityRef*v,const GscEntityRef*a){
    SessionR232TurretLease*l=session_native_turret_find(p,token);int ok;
    if(!l||l->checking){if(l)l->cancelled=1;return 0;}
    l->checking=1;ok=l->native.begin(l->native.context,l->native.token,v,a);l->checking=0;
    return ok==1&&session_turret_current(l);
}
static int session_native_turret_emit(void*p,uint64_t token,int kind,int amount){
    SessionR232TurretLease*l=session_native_turret_find(p,token);int ok;
    if(!l||l->checking){if(l)l->cancelled=1;return 0;}
    l->checking=1;ok=l->native.emit(l->native.context,l->native.token,kind,amount);l->checking=0;
    return ok==1&&session_turret_current(l);
}
static int session_native_turret_brush(void*p,uint64_t token,const GscEntityRef*source,
                                       const GscEntityRef*trigger,int action,int amount){
 SessionR232TurretLease*l=session_native_turret_find(p,token);
 int ok;
 if(!l||l->checking){if(l)l->cancelled=1;return 0;}
 if(!l->map||!l->issued||!l->native.brush)return 0;
 l->checking=1;
 ok=l->native.brush(l->native.context,l->native.token,source,trigger,action,amount);
 l->checking=0;
 return ok==1&&session_turret_current(l);
}
static int session_native_turret_ray(void*p,uint64_t token,const GscEntityRef*a,
 const GscTurretRayHit*hits,unsigned count){
    SessionR232TurretLease*l=session_native_turret_find(p,token);
    int ok;
    if(!l||l->checking){if(l)l->cancelled=1;return 0;}
    if(!l->map||!l->issued||!l->native.ray)return 0;
    l->checking=1;ok=l->native.ray(l->native.context,l->native.token,a,hits,count);l->checking=0;
    return ok==1&&session_turret_current(l);
}
static int session_native_turret_release(void*p,uint64_t token,const GscEntityRef*gun){
    SessionR232TurretLease*l=session_native_turret_find(p,token);
    int ok;
    if(!l||l->checking){if(l)l->cancelled=1;return 0;}
    if(!l->map||!l->issued||!l->native.release)return 0;
    l->checking=1;ok=l->native.release(l->native.context,l->native.token,gun);l->checking=0;
    return ok==1&&session_turret_current(l);
}
static int session_native_turret_end(void*p,uint64_t token){
    SessionR232TurretLease*l=session_native_turret_find(p,token);int ok;
    if(!l||l->checking){if(l)l->cancelled=1;return 0;}
    l->checking=1;ok=l->native.end(l->native.context,l->native.token);l->checking=0;
    return ok==1&&session_turret_current(l);
}
int gsc_session_native_turret_events(GscSession*s,uint64_t id,int(*current)(void*),void*context,GscNativeTurretEvents*out){
    SessionR232TurretLease*l=session_native_turret_active;GscNativeTurretEvents result;
    if(!s||!s->native_turret_events_enabled)return 0;
    if(!l)return 0; /* Other R232 methods keep their original boundary. */
    if(l->session!=s||l->id!=id||
       (l->map?(l->issued||current!=l->current||context!=l->context||!session_map_event_owner(l,out,sizeof(*out))):
        (current!=session_native_turret_current_raw||context!=l->native.context))||
       !session_native_turret_find(l->native.context,l->native.token)||l->checking||!out||
       !gsc_runtime_storage_separate(l->runtime,out,sizeof(*out))||
       session_native_turret_overlap(out,sizeof(*out),s,sizeof(*s))||
       session_native_turret_overlap(out,sizeof(*out),l,sizeof(*l))||
       session_native_turret_overlap(out,sizeof(*out),l->request,sizeof(*l->request))||
       session_native_turret_overlap(out,sizeof(*out),l->input,sizeof(*l->input)))return -1;
    memset(&result,0,sizeof(result));result.context=l->native.context;result.token=l->native.token;
    result.current=session_native_turret_current;result.begin=session_native_turret_begin;
    result.emit=session_native_turret_emit;result.end=session_native_turret_end;
    if(l->map&&l->native.release)result.release=session_native_turret_release;
    if(l->map&&l->native.ray)result.ray=session_native_turret_ray;
 if(l->map&&l->native.brush)result.brush=session_native_turret_brush;
    *out=result;l->issued=1;return 1;
}
static int session_r237_frame_resources_current(GscSession*);
int gsc_session_select_map_turret_commands(GscSession*s,const GscTurretHost*input,char*error,size_t cap){
    GscTurretHost h;GscMapExecutionCertificate map;
    if(!s||!input||(cap&&!error)||session_animation_namespace_private(s,input,sizeof(*input))||
       session_animation_namespace_private(s,error,cap)||
       session_animation_namespace_overlap(input,sizeof(*input),error,cap))return 0;
    h=*input;map=s->root_map;
    if(s->busy||s->view.state!=GSC_SESSION_EMPTY||s->program||s->runtime||s->view.error[0]||
       s->abort_requested||!s->root_map_enabled||!s->map_actor_program_enabled||
       !s->actor_program_enabled||s->actor_bootstrap_enabled||!s->map_actor_animations_enabled||
       !s->r237_frame_buckets_enabled||!s->animation_namespace_enabled||s->turret_animations_enabled||
       s->turrets_enabled||s->map_turret_commands||s->native_turret_events_enabled||
       !s->entities_enabled||!s->state_enabled||!s->results_enabled||!s->dynamic_randomfloat_enabled||
       !h.invoke||h.user!=s||!map.receipt||!map.current||map.receipt!=s->actor_program.epoch)
        return session_reject(error,cap,"entity commands require idle map Actor resources");
    if(!session_enter(s,error,cap))return 0;
    if(!session_animation_resources_current(s)||!session_actor_program_current(s)||
       !session_animation_resources_current(s)||memcmp(input,&h,sizeof(h))||
       memcmp(&s->root_map,&map,sizeof(map)))
        return session_failed(s,"map entity command resources retired",error,cap);
    s->turrets=h;s->turrets_enabled=s->map_turret_commands=1;s->busy=0;
    return 1;
}
/* Session owns a physical-time copy only while the VM call is live.
 * A stale stack address is not a continuation. */
typedef struct {
    GscSession*s;GscRuntime*r;const GscProgram*g;uint64_t id,instance,nonce;
    GscTurretHost h;GscMapExecutionCertificate map;int(*current)(void*);void*ctx;
    const GscTurretRequest*input;GscTurretRequest logical,physical,seal;
    GscTurretReply reply;char error[384];int checking,cancelled,taken,delivering;
} SessionMapTurretCommand;
static SessionMapTurretCommand*activeMapTurretCommand;
static uint64_t mapTurretCommandNonce;
static int session_command_scope(const SessionMapTurretCommand*l){
    GscSession*s=l->s;
    return l==activeMapTurretCommand&&!l->cancelled&&l->nonce==mapTurretCommandNonce&&s&&s->busy&&
        !s->abort_requested&&s->map_turret_commands&&s->turrets_enabled&&
        (l->logical.kind!=GSC_TURRET_SHOOT||s->native_turret_events_enabled)&&
        s->program==l->g&&s->runtime==l->r&&l->instance&&l->instance==gsc_runtime_instance_identity(l->r)&&
        s->root_map_enabled&&s->map_actor_program_enabled&&s->actor_bootstrap_enabled&&
        l->id&&gsc_session_running_at(s,l->id,l->logical.now_ms,l->seal.now_ms)&&
        s->view.last_host_ms==l->seal.now_ms&&!memcmp(&s->root_map,&l->map,sizeof(l->map))&&
        !memcmp(&s->turrets,&l->h,sizeof(l->h))&&!memcmp(l->input,&l->logical,sizeof(l->logical))&&
        !memcmp(&l->physical,&l->seal,sizeof(l->seal));
}
static int session_command_current(void*key){
    SessionMapTurretCommand*l=activeMapTurretCommand;int ok;
    if(!l||l->nonce!=(uintptr_t)key||!session_command_scope(l))return 0;
    if(l->checking){l->cancelled=1;return 0;}
    l->checking=1;
    ok=session_r237_frame_resources_current(l->s)&&session_command_scope(l)&&
       session_actor_program_current(l->s)&&session_command_scope(l)&&
       l->current(l->ctx)==1&&session_command_scope(l);
    l->checking=0;if(!ok)l->cancelled=1;
    return ok;
}
uint64_t gsc_session_map_turret_pending(GscSession*s,const GscTurretRequest*q,const GscTurretReply*out,
 const char*error,size_t cap,int(*current)(void*),void*key){
    SessionMapTurretCommand*l=activeMapTurretCommand;
    if(!l||l->s!=s||l->checking||!l->delivering||l->taken||current!=session_command_current||
       l->nonce!=(uintptr_t)key||q!=&l->physical||out!=&l->reply||error!=l->error||cap!=sizeof(l->error)||
       !session_command_scope(l))return 0;
    return gsc_program_identity(l->g);
}
int gsc_session_map_turret_take(GscSession*s,const GscTurretRequest*q,const GscTurretReply*out,
 const char*error,size_t cap,int(*current)(void*),void*key){
    if(!gsc_session_map_turret_pending(s,q,out,error,cap,current,key))return 0;
    activeMapTurretCommand->taken=1;return 1;
}
/* Map calls keep their existing physical request and nonce. The transient
 * R232 services have their own VM token. Neither can be used as the other. */
static int session_map_event_owner(const SessionR232TurretLease*n,const void*out,size_t bytes){
    SessionMapTurretCommand*l=activeMapTurretCommand;
    return l&&n&&n==session_native_turret_active&&n->map&&l->s==n->session&&l->id==n->id&&
        n->runtime==l->r&&n->current==session_command_current&&l->nonce==(uintptr_t)n->context&&
        l->input==n->input&&n->request==&l->logical&&l->logical.kind==GSC_TURRET_SHOOT&&
        l->delivering&&l->taken&&!l->checking&&session_command_scope(l)&&
        !session_native_turret_overlap(l,sizeof(*l),out,bytes);
}
static int session_map_event_dispatch(SessionMapTurretCommand*l,void*key){
    SessionR232TurretLease op={0};int ok;
    if(!l->s->native_turret_events_enabled||session_native_turret_active||
       gsc_runtime_native_turret_events(l->r,l->current,l->ctx,&op.native)!=1)return 0;
    op.map=1;op.session=l->s;op.id=l->id;op.runtime=l->r;op.logical_ms=l->logical.now_ms;
    op.host=l->h;op.current=session_command_current;op.context=key;op.kind=GSC_TURRET_SHOOT;
    op.input=l->input;op.request=&l->logical;op.original=l->logical;
    session_native_turret_active=&op;
    ok=l->h.invoke(l->s,&l->physical,&l->reply,l->error,sizeof(l->error),session_command_current,key)==1;
    ok=ok&&op.issued&&session_turret_scope(&op);
    session_native_turret_active=NULL;
    return ok;
}
static int session_map_turret_invoke(void*u,const GscTurretRequest*input,GscTurretReply*out,
 char*error,size_t cap,int(*current)(void*),void*ctx){
    GscSession*s=u;SessionMapTurretCommand l={0};int ok=0;void*key;
    if(!s||!input||!out||(cap&&!error)||!current||activeMapTurretCommand||mapTurretCommandNonce>=UINTPTR_MAX)return 0;
    l.s=s;l.r=s->runtime;l.g=s->program;l.id=s->view.session_id;l.instance=gsc_runtime_instance_identity(l.r);
    l.h=s->turrets;l.map=s->root_map;l.current=current;l.ctx=ctx;l.input=input;l.logical=*input;
    if(!l.h.invoke||l.h.user!=s||l.logical.now_ms<0||l.logical.entity.epoch!=l.map.receipt||
       s->view.origin_host_ms<0||s->view.origin_host_ms>INT32_MAX-l.logical.now_ms)return 0;
    l.physical=l.logical;l.physical.now_ms=(int)(s->view.origin_host_ms+l.logical.now_ms);
    l.seal=l.physical;l.reply.kind=-1;l.nonce=++mapTurretCommandNonce;key=(void*)(uintptr_t)l.nonce;
    activeMapTurretCommand=&l;
    if(session_command_current(key)){
        l.delivering=1;
        if(l.logical.kind==GSC_TURRET_SHOOT)ok=session_map_event_dispatch(&l,key);
        else ok=l.h.invoke(s,&l.physical,&l.reply,l.error,sizeof(l.error),session_command_current,key)==1;
        l.delivering=0;
        ok=ok&&l.taken&&session_command_current(key);
    }
    activeMapTurretCommand=NULL;
    if(!ok){l.error[sizeof(l.error)-1]=0;if(error&&cap)snprintf(error,cap,"%s",l.error[0]?l.error:"map entity command owner expired");return 0;}
    *out=l.reply;return 1;
}
static int session_turret_invoke(void *user,const GscTurretRequest *input,
    GscTurretReply *out,char *error,size_t size,int (*current)(void *),void *context) {
    GscSession *s=user;SessionR232TurretLease l;GscTurretRequest copy,original;
    GscTurretReply reply;int ok;
    if(!s||!input||!out||!current)return 0;
    memset(&l,0,sizeof(l));l.session=s;l.id=s->view.session_id;
    l.logical_ms=s->view.logical_ms;l.runtime=s->runtime;l.host=s->turrets;
    l.current=current;l.context=context;copy=original=*input;l.kind=copy.kind;
    l.request=&copy;l.input=input;l.original=original;
    if(copy.now_ms!=l.logical_ms||copy.kind<GSC_TURRET_SET_MODE||copy.kind>GSC_TURRET_STOP_USE||
       !session_turret_current(&l))return 0;
    memset(&reply,0,sizeof(reply));reply.kind=-1;
    if(s->native_turret_events_enabled&&copy.kind==GSC_TURRET_SHOOT){
        if(session_native_turret_active||gsc_runtime_native_turret_events(l.runtime,current,context,&l.native)!=1)return 0;
        session_native_turret_active=&l;
        ok=l.host.invoke(l.host.user,&copy,&reply,error,size,session_native_turret_current_raw,l.native.context);
        if(session_native_turret_active==&l)session_native_turret_active=NULL;
    }else ok=l.host.invoke(l.host.user,&copy,&reply,error,size,session_turret_current,&l);
    if(ok!=1||!session_turret_current(&l)||memcmp(&copy,&original,sizeof(copy))||
       memcmp(input,&original,sizeof(original)))return 0;
    *out=reply;return 1;
}
