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
        !s->abort_requested&&s->map_turret_commands&&s->turrets_enabled&&!s->native_turret_events_enabled&&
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
int gsc_session_map_turret_take(GscSession*s,const GscTurretRequest*q,const GscTurretReply*out,
 const char*error,size_t cap,int(*current)(void*),void*key){
    SessionMapTurretCommand*l=activeMapTurretCommand;
    if(!l||l->s!=s||l->checking||!l->delivering||l->taken||current!=session_command_current||
       l->nonce!=(uintptr_t)key||q!=&l->physical||out!=&l->reply||error!=l->error||cap!=sizeof(l->error)||
       !session_command_scope(l))return 0;
    l->taken=1;return 1;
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
        ok=l.h.invoke(s,&l.physical,&l.reply,l.error,sizeof(l.error),session_command_current,key)==1;
        l.delivering=0;
        ok=ok&&l.taken&&session_command_current(key);
    }
    activeMapTurretCommand=NULL;
    if(!ok){l.error[sizeof(l.error)-1]=0;if(error&&cap)snprintf(error,cap,"%s",l.error[0]?l.error:"map entity command owner expired");return 0;}
    *out=l.reply;return 1;
}
