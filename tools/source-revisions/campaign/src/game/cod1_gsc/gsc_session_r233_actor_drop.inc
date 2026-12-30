
/* Physical request belongs to exactly one executing map VM task. */
static int session_r237_frame_resources_current(GscSession*);
int gsc_session_select_map_actor_drop(GscSession*s,const GscActorDropHost*input,char*error,size_t cap){
    GscActorDropHost h;GscMapExecutionCertificate map;
    if(!s||!input||(cap&&!error)||session_animation_namespace_private(s,input,sizeof(*input))||
       session_animation_namespace_private(s,error,cap)||
       session_animation_namespace_overlap(input,sizeof(*input),error,cap))return 0;
    h=*input;map=s->root_map;
    if(s->busy||s->view.state!=GSC_SESSION_EMPTY||s->program||s->runtime||s->view.error[0]||
       s->abort_requested||!s->root_map_enabled||!s->map_actor_program_enabled||
       !s->actor_program_enabled||s->actor_bootstrap_enabled||!s->map_actor_animations_enabled||
       !s->animation_namespace_enabled||!s->map_animation_names.count||
       strcmp(s->map_animation_names.names[0],"generic_human")||s->turret_animations_enabled||
       s->actor_drop_enabled||s->map_actor_drop_call||!h.invoke||h.user!=s||
       !map.receipt||!map.current||map.receipt!=s->actor_program.epoch)
        return session_reject(error,cap,"DropWeapon requires idle map Actor resources");
    if(!session_enter(s,error,cap))return 0;
    if(!session_animation_resources_current(s)||!session_actor_program_current(s)||
       !session_animation_resources_current(s)||memcmp(input,&h,sizeof(h))||
       memcmp(&s->root_map,&map,sizeof(map)))
        return session_failed(s,"map DropWeapon resources retired",error,cap);
    s->actor_drop=h;s->actor_drop_enabled=s->map_actor_drop_enabled=1;s->busy=0;
    return 1;
}

typedef struct {
    GscSession*s;GscRuntime*r;GscActorDropHost host;GscMapExecutionCertificate map;
    const GscActorDropRequest*input;GscActorDropRequest copy,physical,expected;
    int(*current)(void*);void*ctx;uint64_t id;int logical,checking,cancelled,taken;
} SessionMapActorDrop;

static int session_map_drop_scope(const SessionMapActorDrop*l){
    const GscSession*s=l->s;
    return s&&s->map_actor_drop_call==l&&s->busy&&!s->abort_requested&&!s->view.error[0]&&
        !l->cancelled&&l->r&&s->runtime==l->r&&l->id&&l->copy.runtime_identity&&
        gsc_session_running_at(s,l->id,l->logical,l->expected.now_ms)&&
        s->view.last_host_ms==l->expected.now_ms&&s->map_actor_drop_enabled&&
        s->actor_drop_enabled&&s->map_actor_program_enabled&&s->actor_program_enabled&&
        s->actor_bootstrap_enabled&&s->map_actor_animations_enabled&&s->root_map_enabled&&
        !s->turret_animations_enabled&&!memcmp(&s->root_map,&l->map,sizeof(l->map))&&
        gsc_runtime_instance_identity(l->r)==l->copy.runtime_identity&&
        !memcmp(&s->actor_drop,&l->host,sizeof(l->host))&&
        !memcmp(l->input,&l->copy,sizeof(l->copy))&&
        !memcmp(&l->physical,&l->expected,sizeof(l->physical));
}
static int session_map_drop_resources(const SessionMapActorDrop*l){
    return session_map_drop_scope(l)&&session_r237_frame_resources_current(l->s)&&
        session_map_drop_scope(l)&&session_actor_program_current(l->s)&&
        session_map_drop_scope(l)&&session_r237_frame_resources_current(l->s)&&session_map_drop_scope(l);
}
#if defined(COD1_GSC_TEST_WIP) && COD1_GSC_TEST_WIP
static int session_actor_native_pair(GscSession *);
#if defined(COD1_GSC_EVAL_SCOPE) && COD1_GSC_EVAL_SCOPE
static int session_expression_readers(GscSession *);
#endif
static int session_map_drop_invoke(void *,const GscActorDropRequest *,char *,size_t,
                                   int (*)(void *),void *);
/* Both D3 and this Session establish provenance before any reader runs.
 * A foreign allocator, reservation, cold plan, legacy control ABI,
 * replacement reader or changed request must use the full protocol. */
static int session_map_drop_native(const SessionMapActorDrop *l,int (**frame)(void *)){
    extern int G_Cod1NativeProgramReader(int (*)(void *,uint64_t,uint64_t),void *);
    extern int G_Cod1ProgramValuesActive(void);
    extern int gsc_runtime_actor_drop_reader(const GscRuntime *,const GscActorDropHost *,
        const GscActorDropRequest *,int (*)(void *),void *,int (**)(void *));
    GscSession *s=l->s;
    const GscActorDropHost vm={s,session_map_drop_invoke};
    return s->actor_program.epoch==s->root_map.receipt&&
        s->actor_program.receipt==s->actor_bootstrap.map_certificate.receipt&&
        G_Cod1NativeProgramReader(s->actor_program.current,s->actor_program.user)&&
        G_Cod1ProgramValuesActive()==1&&
        /* The GAME side can classify the caller using the same ordered,
         * read-only map proof as interpreter admission. A placed current()
         * must still enter both Session guards and the complete VM read. */
#if defined(COD1_GSC_EVAL_SCOPE) && COD1_GSC_EVAL_SCOPE
        (!frame?session_expression_readers(s):session_actor_native_pair(s))&&
#else
        session_actor_native_pair(s)&&
#endif
        gsc_runtime_actor_drop_reader(l->r,&vm,l->input,l->current,l->ctx,frame);
}
#endif
static int session_map_drop_current(void*ctx){
    SessionMapActorDrop*l=ctx;int ok;
    if(!session_map_drop_scope(l))return 0;
    if(l->checking){l->cancelled=1;return 0;}
#if defined(COD1_GSC_TEST_WIP) && COD1_GSC_TEST_WIP && !COD1_ACTOR_FRAME_REFERENCE
    /* The current() call is itself the lifetime of the read. Execution
     * returns to the ordinary protocol before any host operation resumes.
     * Keep all request comparisons, including after writing checking. */
    int (*frame)(void *)=NULL;
    if(l->taken==1&&session_map_drop_native(l,&frame)&&frame){
        l->checking=1;
        ok=session_map_drop_scope(l)&&session_r237_frame_resources_current(l->s)&&
            session_map_drop_scope(l)&&session_actor_program_current(l->s)&&
            session_map_drop_scope(l)&&frame(l->ctx)==1&&session_map_drop_scope(l);
#if COD1_VERIFY_ACTOR_FRAME
        /* Independent reference. No gameplay or external provider is
         * re-run, only the previous private current() on a native hit. */
        if(ok&&!(session_map_drop_resources(l)&&l->current(l->ctx)==1&&session_map_drop_resources(l))){
            l->s->abort_requested=1;
            session_terminal(l->s,"Actor frame verifier rejected DropWeapon read");
            ok=0;
        }
#endif
        l->checking=0;
        return ok;
    }
#endif
    l->checking=1;
    ok=session_map_drop_resources(l)&&l->current(l->ctx)==1&&session_map_drop_resources(l);
    l->checking=0;
    return ok;
}
int gsc_session_map_drop_take(GscSession*s,uint64_t id,const GscActorDropRequest*q,
                              int(*current)(void*),void*ctx){
    SessionMapActorDrop*l;
    if(!s||!ctx||s->map_actor_drop_call!=ctx||current!=session_map_drop_current)return 0;
    l=ctx;
    if(l->s!=s||l->id!=id||l->checking||l->taken||q!=&l->physical||!session_map_drop_scope(l))return 0;
    l->taken=1;return 1;
}
static int session_map_drop_invoke(void*u,const GscActorDropRequest*input,char*error,size_t cap,
                                   int(*current)(void*),void*ctx){
    GscSession*s=u;SessionMapActorDrop l={0};int ok=0;
    if(!s||s->map_actor_drop_call||!input||!current||(cap&&!error)||
       session_animation_namespace_private(s,input,sizeof(*input))||
       session_animation_namespace_private(s,error,cap)||
       session_animation_namespace_overlap(input,sizeof(*input),error,cap))return 0;
    l.s=s;l.r=s->runtime;l.id=s->view.session_id;l.logical=s->view.logical_ms;
    l.input=input;l.copy=*input;l.host=s->actor_drop;l.map=s->root_map;
    l.current=current;l.ctx=ctx;
    if(!l.host.invoke||l.host.user!=s||l.logical<0||l.logical!=l.copy.now_ms||
       s->view.origin_host_ms<0||s->view.origin_host_ms>INT32_MAX-l.logical||
       l.copy.entity.epoch!=l.map.receipt)return 0;
    l.physical=l.copy;l.physical.now_ms=(int)(s->view.origin_host_ms+l.logical);
    l.expected=l.physical;s->map_actor_drop_call=&l;
    if(session_map_drop_current(&l)){
        ok=l.host.invoke(l.host.user,&l.physical,error,cap,session_map_drop_current,&l)==1&&
           l.taken&&session_map_drop_current(&l);
    }
    if(s->map_actor_drop_call==&l)s->map_actor_drop_call=NULL;
    else ok=0;
    return ok;
}
int gsc_session_select_r233_actor_drop(GscSession*s,const GscActorDropHost*input,char*error,size_t cap){GscActorDropHost h;
 if((cap&&!error)||session_animation_namespace_private(s,input,sizeof(*input))||session_animation_namespace_private(s,error,cap)||session_animation_namespace_overlap(input,sizeof(*input),error,cap))return 0;if(!s||!input)return session_reject(error,cap,"DropWeapon requires real Session host");h=*input;if(!session_enter(s,error,cap))return 0;
 if(s->view.state!=GSC_SESSION_EMPTY||s->program||s->runtime||!s->turret_animations_enabled||s->actor_drop_enabled||!h.invoke)return session_leave_rejected(s,"DropWeapon requires exclusive idle selected turret resources",error,cap);
 if(!session_animation_resources_current(s)||memcmp(input,&h,sizeof(h)))return session_leave_rejected(s,"DropWeapon selection expired",error,cap);s->actor_drop=h;s->actor_drop_enabled=1;s->busy=0;return 1;
}
typedef struct {SessionTurretAnimationLease base;GscActorDropHost host;GscActorDropRequest*input,copy;} SessionActorDropLease;
static int session_actor_drop_scope(const SessionActorDropLease*l){return session_turret_animation_scope(&l->base)&&l->base.session->actor_drop_enabled&&!memcmp(&l->base.session->actor_drop,&l->host,sizeof(l->host))&&!memcmp(l->input,&l->copy,sizeof(l->copy));}
static int session_actor_drop_current(void*opaque){SessionActorDropLease*l=opaque;return session_actor_drop_scope(l)&&session_animation_resources_current(l->base.session)&&session_actor_drop_scope(l)&&session_turret_animation_current(&l->base)&&session_actor_drop_scope(l);}
static int session_actor_drop_invoke(void*user,const GscActorDropRequest*input,char*error,size_t cap,int(*current)(void*),void*context){GscSession*s=user;SessionActorDropLease l;GscActorDropRequest q;int ok;
 if(!s||!input||!current||(cap&&!error)||session_animation_namespace_private(s,input,sizeof(*input))||session_animation_namespace_private(s,error,cap)||session_animation_namespace_overlap(input,sizeof(*input),error,cap))return 0;
 memset(&l,0,sizeof(l));q=*input;l.input=&q;l.copy=q;session_turret_animation_lease(s,&l.base,current,context);l.host=s->actor_drop;
 if(q.runtime_identity!=l.base.instance||q.now_ms!=l.base.now||!session_actor_drop_current(&l))return 0;ok=l.host.invoke(l.host.user,&q,error,cap,session_actor_drop_current,&l);
 return ok==1&&session_actor_drop_current(&l)&&!memcmp(input,&l.copy,sizeof(l.copy));
}
