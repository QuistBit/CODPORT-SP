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
    GscNativeTurretEvents native;int kind;
    const GscTurretRequest *request,*input;GscTurretRequest original;
} SessionR232TurretLease;
static SessionR232TurretLease *session_native_turret_active;
static int session_turret_scope(const SessionR232TurretLease *l) {
    GscSession *s=l->session;
    return !l->cancelled&&s&&s->busy&&!s->abort_requested&&!s->view.error[0]&&s->turrets_enabled&&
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
    if(l->session!=s||l->id!=id||current!=session_native_turret_current_raw||
       !session_native_turret_find(context,l->native.token)||l->checking||!out||
       !gsc_runtime_storage_separate(l->runtime,out,sizeof(*out))||
       session_native_turret_overlap(out,sizeof(*out),s,sizeof(*s))||
       session_native_turret_overlap(out,sizeof(*out),l,sizeof(*l))||
       session_native_turret_overlap(out,sizeof(*out),l->request,sizeof(*l->request))||
       session_native_turret_overlap(out,sizeof(*out),l->input,sizeof(*l->input)))return -1;
    memset(&result,0,sizeof(result));result.context=context;result.token=l->native.token;
    result.current=session_native_turret_current;result.begin=session_native_turret_begin;
    result.emit=session_native_turret_emit;result.end=session_native_turret_end;*out=result;return 1;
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
