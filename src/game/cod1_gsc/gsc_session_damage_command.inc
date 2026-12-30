/* A private Session bridge for one executing VM command. Session retains
 * busy throughout. An expired token cannot borrow a later stack address. */
int gsc_session_select_damage(GscSession *s,const GscDamageHost *h){
    if(!s||!h||session_animation_namespace_private(s,h,sizeof(*h))||!h->invoke||
       s->busy||s->program||s->runtime||s->view.state!=GSC_SESSION_EMPTY||s->view.error[0]||
       s->abort_requested||!s->root_map_enabled||!s->r237_frame_buckets_enabled||
       !s->execution_extensions||s->damage.invoke)return 0;
    s->damage=*h;return 1;
}
int gsc_session_select_magicbullet(GscSession *s,const GscShotHost *h){
    if(!s||!h||session_animation_namespace_private(s,h,sizeof(*h))||!h->invoke||
       s->busy||s->program||s->runtime||s->view.state!=GSC_SESSION_EMPTY||s->view.error[0]||
       s->abort_requested||!s->root_map_enabled||!s->r237_frame_buckets_enabled||
       !s->damage.invoke||s->magicbullet.invoke)return 0;
    s->magicbullet=*h;return 1;
}
typedef struct {
    GscSession *s;
    GscRuntime *r;
    GscMapExecutionCertificate map;
    GscDamageHost host;
    GscDamageGate gate;
    uintptr_t token;
    const GscDamageRequest *input;
    GscDamageRequest logical,physical,saved;
    GscDamageFence fence;
    void *outer;
    int checking,failed;
} DamageSession;
static DamageSession *damage_session_call;
static uintptr_t damage_session_nonce;
static int damage_session_scope(DamageSession *b){
    GscSession *s=b->s;
    return damage_session_call==b&&!b->failed&&s->busy&&!s->abort_requested&&!s->view.error[0]&&
       s->view.state==GSC_SESSION_RUNNING&&s->view.session_id==b->saved.session&&
       s->runtime==b->r&&gsc_runtime_instance_identity(b->r)==b->logical.runtime&&
       s->damage.user==b->host.user&&s->damage.invoke==b->host.invoke&&
       s->root_map_enabled&&s->root_map.receipt==b->map.receipt&&s->root_map.current==b->map.current&&
       s->view.logical_ms==b->logical.now_ms&&s->view.last_host_ms==b->saved.now_ms&&
       s->view.origin_host_ms==(int64_t)b->saved.now_ms-b->logical.now_ms&&
       !memcmp(b->input,&b->logical,sizeof(b->logical))&&!memcmp(&b->physical,&b->saved,sizeof(b->saved));
}
static int damage_session_final(void *opaque){
    DamageSession *b=opaque;
    return damage_session_scope(b)&&session_animation_namespace_certificate(b->s,&b->map)&&
           damage_session_scope(b)&&(!b->fence||b->fence(b->outer)==1)&&damage_session_scope(b);
}
static int damage_session_gate(uintptr_t token,const GscDamageRequest *q,int action,int32_t take,
                               GscDamageFence fence,void *outer){
    DamageSession *b=damage_session_call;
    int ok;
    if(!b||!token||token!=damage_session_nonce)return 0;
    if(b->checking||q!=&b->physical||!fence||!outer||!damage_session_scope(b)){
        b->failed=1;return 0;
    }
    b->checking=1;b->fence=fence;b->outer=outer;
    ok=b->gate(b->token,b->input,action,take,damage_session_final,b)==1&&damage_session_scope(b);
    b->fence=NULL;b->outer=NULL;b->checking=0;
    if(!ok)b->failed=1;
    return ok;
}
static int damage_session_dispatch(void *user,const GscDamageRequest *q,GscDamageGate gate,uintptr_t token){
    GscSession *s=user;DamageSession b={0};int ok;
    if(damage_session_call||damage_session_nonce==UINTPTR_MAX||!s||!s->runtime||!q||!gate||!token||
       !s->view.session_id||!s->damage.invoke||!s->root_map.current||!s->root_map.receipt||
       session_animation_namespace_private(s,q,sizeof(*q))||q->session||q->owner.epoch!=s->root_map.receipt||
       q->now_ms<0||s->view.origin_host_ms<0||s->view.origin_host_ms>INT32_MAX-q->now_ms)return 0;
    b.s=s;b.r=s->runtime;b.host=s->damage;b.map=s->root_map;b.gate=gate;b.token=token;
    b.input=q;b.logical=*q;b.physical=*q;
    b.physical.now_ms=(int)(s->view.origin_host_ms+q->now_ms);
    b.physical.session=s->view.session_id;b.saved=b.physical;
    ++damage_session_nonce;damage_session_call=&b;
    ok=damage_session_final(&b)&&b.host.invoke(b.host.user,&b.physical,damage_session_gate,damage_session_nonce)==1&&
       damage_session_final(&b);
    damage_session_call=NULL;
    return ok;
}

/* Logical time belongs to VM. The GAME call owns a separate physical
 * request. Only the exact call may relay back into the active statement. */
typedef struct {
    GscSession *s;
    GscRuntime *r;
    GscMapExecutionCertificate map;
    GscShotHost host;
    GscShotGate gate;
    uintptr_t token;
    const GscShotRequest *input;
    GscShotRequest logical,physical,saved;
    GscDamageFence fence;
    void *outer;
    int checking,failed;
} ShotSession;
static ShotSession *shot_session_call;
static uintptr_t shot_session_nonce;
static int shot_session_scope(ShotSession *b){
    GscSession *s=b->s;
    return shot_session_call==b&&!b->failed&&s->busy&&!s->abort_requested&&!s->view.error[0]&&
       s->view.state==GSC_SESSION_RUNNING&&s->view.session_id==b->saved.session&&
       s->runtime==b->r&&gsc_runtime_instance_identity(b->r)==b->logical.runtime&&
       s->magicbullet.user==b->host.user&&s->magicbullet.invoke==b->host.invoke&&
       s->root_map_enabled&&s->root_map.receipt==b->map.receipt&&s->root_map.current==b->map.current&&
       s->view.logical_ms==b->logical.now_ms&&s->view.last_host_ms==b->saved.now_ms&&
       s->view.origin_host_ms==(int64_t)b->saved.now_ms-b->logical.now_ms&&
       !memcmp(b->input,&b->logical,sizeof(b->logical))&&!memcmp(&b->physical,&b->saved,sizeof(b->saved));
}
static int shot_session_final(void *opaque){
    ShotSession *b=opaque;
    return shot_session_scope(b)&&session_animation_namespace_certificate(b->s,&b->map)&&
           shot_session_scope(b)&&(!b->fence||b->fence(b->outer)==1)&&shot_session_scope(b);
}
static int shot_session_gate(uintptr_t token,const GscShotRequest *q,int action,GscEntityRef target,
                             int32_t take,GscDamageFence fence,void *outer){
    ShotSession *b=shot_session_call;int ok;
    if(!b||!token||token!=shot_session_nonce)return 0;
    if(b->checking||q!=&b->physical||!fence||!outer||!shot_session_scope(b)){
        b->failed=1;return 0;
    }
    b->checking=1;b->fence=fence;b->outer=outer;
    ok=b->gate(b->token,b->input,action,target,take,shot_session_final,b)==1&&shot_session_scope(b);
    b->fence=NULL;b->outer=NULL;b->checking=0;
    if(!ok)b->failed=1;
    return ok;
}
static int magicbullet_session_dispatch(void *user,const GscShotRequest *q,GscShotGate gate,uintptr_t token,
                                        char *error,size_t cap){
    GscSession *s=user;ShotSession b={0};int ok;
    if(shot_session_call||shot_session_nonce==UINTPTR_MAX||!s||!s->runtime||!q||!gate||!token||
       !s->view.session_id||!s->magicbullet.invoke||!s->root_map.current||!s->root_map.receipt||
       session_animation_namespace_private(s,q,sizeof(*q))||q->session||q->epoch!=s->root_map.receipt||
       !error||!cap||session_animation_namespace_private(s,error,cap)||
       q->now_ms<0||s->view.origin_host_ms<0||s->view.origin_host_ms>INT32_MAX-q->now_ms)return 0;
    b.s=s;b.r=s->runtime;b.host=s->magicbullet;b.map=s->root_map;b.gate=gate;b.token=token;
    b.input=q;b.logical=*q;b.physical=*q;
    b.physical.now_ms=(int)(s->view.origin_host_ms+q->now_ms);
    b.physical.session=s->view.session_id;b.saved=b.physical;
    ++shot_session_nonce;shot_session_call=&b;
    ok=shot_session_final(&b)&&
       b.host.invoke(b.host.user,&b.physical,shot_session_gate,shot_session_nonce,error,cap)==1&&
       shot_session_final(&b);
    shot_session_call=NULL;
    return ok;
}
