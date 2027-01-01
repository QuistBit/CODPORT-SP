/* Explicit map lifetime, native host clock, copied immutable requests. */
int gsc_session_select_map_actor_look(GscSession*s,const GscActorLookHost*input,char*error,size_t cap){
 GscActorLookHost h;GscMapExecutionCertificate map;
 if(!s||!input||(cap&&!error)||session_animation_namespace_private(s,input,sizeof(*input))||
    session_animation_namespace_private(s,error,cap)||session_animation_namespace_overlap(input,sizeof(*input),error,cap))return 0;
 h=*input;map=s->root_map;
 if(s->busy||s->view.state!=GSC_SESSION_EMPTY||s->program||s->runtime||s->view.error[0]||s->abort_requested||
    !s->root_map_enabled||!s->map_actor_program_enabled||!s->actor_program_enabled||s->actor_bootstrap_enabled||
    !s->map_actor_animations_enabled||!s->animation_namespace_enabled||!s->map_animation_names.count||strcmp(s->map_animation_names.names[0],"generic_human")||
    s->turret_animations_enabled||s->actor_look_enabled||s->map_actor_look_enabled||!h.validate||!h.invoke||
    !map.receipt||!map.current||map.receipt!=s->actor_program.epoch)return session_reject(error,cap,"map commands require idle same-map Actor program and generic namespace");
 if(!session_enter(s,error,cap))return 0;
 if(!session_animation_resources_current(s)||!session_actor_program_current(s)||!session_animation_resources_current(s)||
    memcmp(input,&h,sizeof(h))||memcmp(&s->root_map,&map,sizeof(map)))return session_failed(s,"map Actor animation resources retired",error,cap);
 s->actor_look=h;s->actor_look_enabled=s->map_actor_look_enabled=1;s->busy=0;return 1;
}
typedef struct {
 GscSession*s;GscRuntime*r;uint64_t id,instance;int now,hostNow,checking,cancelled;int64_t origin;
 GscMapExecutionCertificate map;GscActorLookHost host;int(*current)(void*);void*context;
 GscEntityRef owner,forwardedOwner;const GscEntityRef*input;
 GscActorLookRequest q,original,expected;const GscActorLookRequest*borrowed;
 uintptr_t nonce;int taken,committed;
} SessionMapActorLookLease;
static int session_map_actor_look_scope(const SessionMapActorLookLease*l){
 GscSession*s=l->s;
 return !l->cancelled&&s&&s->busy&&!s->abort_requested&&!s->view.error[0]&&s->view.state==GSC_SESSION_RUNNING&&
  s->runtime==l->r&&l->r&&s->view.session_id==l->id&&l->id&&s->view.logical_ms==l->now&&
  s->view.origin_host_ms==l->origin&&l->origin>=0&&l->origin<=INT32_MAX&&l->now>=0&&l->now<=INT32_MAX-l->origin&&
  l->hostNow==l->origin+l->now&&s->view.last_host_ms==l->hostNow&&
  gsc_runtime_instance_identity(l->r)==l->instance&&l->instance&&s->map_actor_look_enabled&&s->actor_look_enabled&&
  s->map_actor_program_enabled&&s->actor_program_enabled&&s->actor_bootstrap_enabled&&s->root_map_enabled&&
  !memcmp(&s->root_map,&l->map,sizeof(l->map))&&!memcmp(&s->actor_look,&l->host,sizeof(l->host))&&
  !memcmp(l->input,&l->owner,sizeof(l->owner))&&!memcmp(&l->forwardedOwner,&l->owner,sizeof(l->owner))&&
  (!l->borrowed||(!memcmp(l->borrowed,&l->original,sizeof(l->original))&&!memcmp(&l->q,&l->expected,sizeof(l->q))));
}
static int session_map_actor_look_resources(const SessionMapActorLookLease*l){
 return session_map_actor_look_scope(l)&&session_r237_frame_resources_current(l->s)&&
  session_map_actor_look_scope(l)&&session_actor_program_current(l->s)&&
  session_map_actor_look_scope(l)&&session_r237_frame_resources_current(l->s)&&session_map_actor_look_scope(l);
}
static int session_map_actor_look_current(void*u){
 SessionMapActorLookLease*l=u;int ok;
 if(!session_map_actor_look_scope(l))return 0;
 if(l->checking){l->cancelled=1;return 0;}l->checking=1;
 ok=session_map_actor_look_resources(l)&&l->current(l->context)==1&&session_map_actor_look_resources(l);
 l->checking=0;return ok;
}
static int session_map_actor_look_begin(GscSession*s,const GscEntityRef*input,uint64_t identity,int now,
 SessionMapActorLookLease*l,char*error,size_t cap,int(*current)(void*),void*ctx){
 if(!s||!input||!current||(cap&&!error)||session_animation_namespace_private(s,input,sizeof(*input))||
    session_animation_namespace_private(s,error,cap)||session_animation_namespace_overlap(input,sizeof(*input),error,cap))return 0;
 memset(l,0,sizeof(*l));l->s=s;l->r=s->runtime;l->id=s->view.session_id;l->instance=gsc_runtime_instance_identity(l->r);l->now=s->view.logical_ms;
 l->origin=s->view.origin_host_ms;if(l->origin<0||l->origin>INT32_MAX||now<0||now>INT32_MAX-l->origin)return 0;
 l->hostNow=(int)(l->origin+now);l->map=s->root_map;l->host=s->actor_look;l->current=current;l->context=ctx;
 l->input=input;l->owner=l->forwardedOwner=*input;
 return identity==l->instance&&now==l->now&&session_map_actor_look_scope(l);
}
extern int R232MapPendingLookReceiver(const GscRuntime*,const GscEntityRef*,const GscActorLookRequest*,int(*)(void*),void*);
int MapSessionPendingLookReceiver(const GscEntityRef*input,const GscActorLookRequest*request,
 int now,int(*current)(void*),void*ctx){
 const SessionMapActorLookLease*l=ctx;
 if(current!=session_map_actor_look_current||!l||l->checking||now!=l->hostNow)return 0;
 if(request){
  if(request!=&l->q||request->now_ms!=now||
     (request->method!=GSC_ACTOR_LOOK_STOP&&request->method!=GSC_ACTOR_LOOK_MAY_MOVE&&
       request->method!=GSC_ACTOR_LOOK_MELEE)||
     !l->borrowed||l->borrowed->method!=request->method||
     l->input!=&l->borrowed->entity||input!=&request->entity||
     memcmp(input,&l->forwardedOwner,sizeof(*input)))return 0;
 }else if(l->borrowed||input!=&l->forwardedOwner)return 0;
 if(!session_map_actor_look_scope(l))return 0;
 return R232MapPendingLookReceiver(l->r,l->input,l->borrowed,l->current,l->context);
}
extern int R232MapLookCaller(int(*current)(void*));
extern GscActorCatalogView R232MapLookData(const GscRuntime*,const GscAnimationCatalog*,
 GscMapExecutionCertificate,const GscEntityRef*,int(*)(void*),void*,const GscActorPresenceHost*,uint64_t,const GscActorLookRequest*);
static SessionMapActorLookLease*sessionMapLookValidation;
static int session_map_look_private(const void*p,size_t n){
 return session_animation_namespace_overlap(p,n,&sessionMapLookValidation,sizeof(sessionMapLookValidation))||
  (sessionMapLookValidation&&session_animation_namespace_overlap(p,n,sessionMapLookValidation,sizeof(*sessionMapLookValidation)));
}
static int session_map_look_nodes_current(void*ctx){
 SessionMapActorLookLease*l=sessionMapLookValidation;
 if(!l||l->nonce!=(uintptr_t)ctx)return 0;
 if(!session_map_actor_look_current(l)){l->cancelled=1;return 0;}
 return 1;
}
int MapSessionLookCaller(int(*current)(void*)){
 return current==session_map_look_nodes_current||sessionMapLookValidation!=NULL;
}
extern int R232MapLookMethod(const GscRuntime*,const GscEntityRef*,
 int(*)(void*),void*,const GscActorLookRequest*);
int MapSessionLookReceiverMethod(const GscEntityRef*input,uint64_t instance,int now,
 int(*current)(void*),void*ctx){
 const SessionMapActorLookLease*l=sessionMapLookValidation;
 if(!l||l->checking||l->borrowed||l->taken||l->committed||
    current!=session_map_look_nodes_current||!ctx||l->nonce!=(uintptr_t)ctx||
    input!=&l->forwardedOwner||instance!=l->instance||now!=l->hostNow||
    !session_map_actor_look_scope(l))return 0;
 return R232MapLookMethod(l->r,l->input,l->current,l->context,NULL);
}
/* This read may span both calls to MapSessionTagView. The initial method
 * discriminator remains single-use. Keep the same borrowed addresses and
 * the VM's original task and instruction through each accepted stage. */
int MapSessionTagReader(const GscEntityRef*input,const GscActorLookRequest*q,
 uint64_t instance,int now,int(*current)(void*),void*ctx){
 const SessionMapActorLookLease*l=sessionMapLookValidation;
 int method;
 if(!l||l->checking||!ctx||current!=session_map_look_nodes_current||l->nonce!=(uintptr_t)ctx||
    instance!=l->instance||now!=l->hostNow||
    input!=(l->borrowed?&l->q.entity:&l->forwardedOwner)||q!=(l->borrowed?&l->q:NULL)||
    (l->taken!=(q?-1:0)&&l->taken!=1&&l->taken!=2)||
    l->committed!=(q&&l->taken==2)||!session_map_actor_look_scope(l))return 0;
 method=R232MapLookMethod(l->r,l->input,l->current,l->context,l->borrowed);
 return (method==GSC_ACTOR_LOOK_TAG_ORIGIN||method==GSC_ACTOR_LOOK_TAG_ANGLES)&&
    (!q||q->method==method);
}
static int session_map_look_offer(SessionMapActorLookLease*l){
 if(sessionMapValidation||sessionMapLookValidation||sessionMapValidationSerial==UINTPTR_MAX||
    !R232MapLookCaller(l->current)||!session_map_actor_look_scope(l))return 0;
 l->nonce=++sessionMapValidationSerial;l->taken=l->borrowed?-1:0;
 sessionMapLookValidation=l;return 1;
}
int MapSessionBeginLook(const GscActorLookRequest*q,int(*current)(void*),void*ctx){
 SessionMapActorLookLease*l=sessionMapLookValidation;
 if(!l||!l->borrowed||l->taken!=-1||l->checking||q!=&l->q||(q->method!=GSC_ACTOR_LOOK_NODES&&q->method!=GSC_ACTOR_LOOK_AIM_AT_POS)||
    current!=session_map_look_nodes_current||l->nonce!=(uintptr_t)ctx||!session_map_actor_look_scope(l))return 0;
 l->taken=0;return 1;
}
/* Only the issued AimAtPos borrow, between BeginLook and consumption.
 * Never grant permission to a tag query, a copy or an expired command. */
int MapSessionActiveAim(const GscActorLookRequest*q,int now,int(*current)(void*),void*ctx){
 const SessionMapActorLookLease*l=sessionMapLookValidation;
 return l&&l->borrowed&&!l->checking&&!l->committed&&l->taken>=0&&l->taken<=2&&
        current==session_map_look_nodes_current&&ctx&&l->nonce==(uintptr_t)ctx&&
        now==l->hostNow&&q==&l->q&&q->method==GSC_ACTOR_LOOK_AIM_AT_POS&&
        session_map_actor_look_scope(l);
}
extern int R232MapSpawnLook(const GscRuntime*,const GscEntityRef*,int(*)(void*),void*,
                            const GscActorLookRequest*);
/* Startup owns bucket zero. During a live frame only an issued spawn
 * inside its own INIT may install look nodes. Checking never consumes it. */
int MapSessionInitialLook(const GscActorLookRequest*q,int(*current)(void*),void*ctx,int take){
 SessionMapActorLookLease*l=sessionMapLookValidation;
 GscR237FrameView v;
 if(!l||l->committed||!l->borrowed||l->taken!=2||l->checking||
    q!=&l->q||q->method!=GSC_ACTOR_LOOK_NODES||current!=session_map_look_nodes_current||
    l->nonce!=(uintptr_t)ctx||(take!=0&&take!=1)||!session_map_actor_look_scope(l)||
    !l->s->actor_construct_complete||!l->s->r237_frame_buckets_enabled||
    !gsc_runtime_r237_frame_view(l->r,&v)||v.host_now_ms!=l->now)return 0;
 if(l->now){
  if(!v.frame_open||!v.frame_generation||v.vm_bucket_ms<0||v.vm_bucket_ms>l->now||
     !l->s->actor_spawn_preparing||!l->s->actor_spawn_prepare_request||
     !R232MapSpawnLook(l->r,l->input,l->current,l->context,l->borrowed))return 0;
 }else if(v.frame_open||v.frame_generation||v.vm_bucket_ms)return 0;
 if(take)l->committed=1;
 return 1;
}
static GscActorCatalogView MapSessionLookView(GscSession*s,uint64_t id,uint64_t early,
 GscMapExecutionCertificate map,const GscEntityRef*input,uint64_t instance,int now,
 int(*current)(void*),void*ctx,int finish,const GscActorPresenceHost*presence,uint64_t serial){
 SessionMapActorLookLease*l=sessionMapLookValidation;
 GscActorCatalogView none={0},v;
 if(!l||!s||l->s!=s||l->id!=id||l->checking||
    l->nonce!=(uintptr_t)ctx||current!=session_map_look_nodes_current||input!=(l->borrowed?&l->q.entity:&l->forwardedOwner)||
    (finish!=0&&finish!=1&&!(finish==2&&l->borrowed))||l->taken!=finish||instance!=l->instance||now!=l->hostNow||
    !session_map_actor_look_scope(l)||!MapSessionResources(s,early,map,l->map,presence))return none;
 v=R232MapLookData(l->r,s->animation_namespace_catalogs[0],map,l->input,l->current,l->context,presence,serial,l->borrowed);
 if(!v.program||v.instance!=l->instance||v.program!=s->actor_cache_program||
    v.program!=s->script_roots_program||v.program!=gsc_program_identity(s->program))return none;
 /* A command may recheck its completed pair while still inside the
  * exact host invocation. A validation-only lease never has a request. */
 if(finish!=2)++l->taken;
 return v;
}
extern int R232MapTagOwner(const GscRuntime*,GscMapExecutionCertificate,const GscEntityRef*,
 int(*)(void*),void*,const GscActorLookRequest*,uint64_t,uint64_t,uint64_t,uint64_t,int,int);
int MapSessionTagView(GscSession*s,uint64_t id,uint64_t early,uint64_t program,
 GscMapExecutionCertificate map,const GscActorPresenceHost*presence,const GscEntityRef*input,
 uint64_t instance,int now,int(*current)(void*),void*ctx,const GscActorLookRequest*q,
 int finish,uint64_t lease,uint64_t topology,uint64_t revision,int initialVehicle,int vehicle){
 SessionMapActorLookLease*l=sessionMapLookValidation;
 if(!l||!s||l->s!=s||l->id!=id||l->checking||l->committed||
    l->nonce!=(uintptr_t)ctx||current!=session_map_look_nodes_current||
    input!=(l->borrowed?&l->q.entity:&l->forwardedOwner)||q!=(l->borrowed?&l->q:NULL)||
    (finish!=0&&finish!=1)||l->taken!=(finish?1:q?-1:0)||instance!=l->instance||now!=l->hostNow||
    !session_map_actor_look_scope(l)||!MapSessionResources(s,early,map,l->map,presence)||
    !program||program!=s->actor_cache_program||program!=s->script_roots_program||
    program!=gsc_program_identity(s->program)||
    !R232MapTagOwner(l->r,map,l->input,l->current,l->context,l->borrowed,
        program,lease,topology,revision,initialVehicle,vehicle))return 0;
 l->taken=finish+1;
 if(q&&finish)l->committed=1;
 return 1;
}
static int session_map_actor_look_validate(void*u,const GscEntityRef*input,uint64_t identity,int32_t now,
 char*error,size_t cap,int(*current)(void*),void*ctx){
 SessionMapActorLookLease l;int ok;
 if(!session_map_actor_look_begin(u,input,identity,now,&l,error,cap,current,ctx)||!session_map_actor_look_current(&l))return 0;
 if(R232MapLookCaller(current)){
  if(!session_map_look_offer(&l))return 0;
  ok=l.host.validate(l.host.user,&l.forwardedOwner,identity,l.hostNow,error,cap,session_map_look_nodes_current,(void*)l.nonce);
  sessionMapLookValidation=NULL;
  if(l.taken!=2)return 0;
 }else ok=l.host.validate(l.host.user,&l.forwardedOwner,identity,l.hostNow,error,cap,session_map_actor_look_current,&l);
 return ok==1&&session_map_actor_look_current(&l);
}
static int session_map_actor_look_invoke(void*u,const GscActorLookRequest*input,GscActorLookReply*out,char*error,size_t cap,int(*current)(void*),void*ctx){
 SessionMapActorLookLease l;GscActorLookReply reply;int ok;GscSession*s=u;
 if(!s||!input||!out||(cap&&!error)||session_animation_namespace_private(s,out,sizeof(*out))||session_animation_namespace_overlap(input,sizeof(*input),out,sizeof(*out))||session_animation_namespace_overlap(out,sizeof(*out),error,cap)||session_animation_namespace_private(s,input,sizeof(*input))||
    session_animation_namespace_overlap(input,sizeof(*input),error,cap)||
    !session_map_actor_look_begin(s,&input->entity,input->runtime_identity,input->now_ms,&l,error,cap,current,ctx))return 0;
 l.borrowed=input;l.original=*input;l.q=l.original;l.q.now_ms=l.hostNow;l.expected=l.q;
 if(!l.q.catalog_identity||!session_map_actor_look_current(&l))return 0;
 memset(&reply,0xff,sizeof(reply));
 if(l.q.method==GSC_ACTOR_LOOK_NODES||l.q.method==GSC_ACTOR_LOOK_AIM_AT_POS||l.q.method==GSC_ACTOR_LOOK_TAG_ORIGIN||l.q.method==GSC_ACTOR_LOOK_TAG_ANGLES){
  if(!session_map_look_offer(&l))return 0;
  ok=l.host.invoke(l.host.user,&l.q,&reply,error,cap,session_map_look_nodes_current,(void*)l.nonce);
  sessionMapLookValidation=NULL;
  if(l.taken!=2||!l.committed)return 0;
 }else ok=l.host.invoke(l.host.user,&l.q,&reply,error,cap,session_map_actor_look_current,&l);
 if(ok!=1||!session_map_actor_look_current(&l))return 0;*out=reply;return 1;
}

/* Forward the borrowed logical-time request while GAME owns the matching
 * host-time copy. A damage event never re-enters the Session dispatcher. */
extern int R232MapMeleeDamage(int(*)(void*),void*,const GscActorLookRequest*,
                              const GscEntityRef*,int);
int MapSessionMeleeDamage(GscSession*s,uint64_t id,int(*current)(void*),void*ctx,
                          const GscActorLookRequest*q,const GscEntityRef*trigger,int damage){
 SessionMapActorLookLease*l=ctx;
 if(!s||!id||current!=session_map_actor_look_current||!l||l->s!=s||l->id!=id||
    l->checking||q!=&l->q||!l->borrowed||q->method!=GSC_ACTOR_LOOK_MELEE||
    q->now_ms!=l->hostNow||l->borrowed->now_ms!=l->now||
    memcmp(&q->entity,&l->owner,sizeof(l->owner))||!session_map_actor_look_current(l))return 0;
 return R232MapMeleeDamage(l->current,l->context,l->borrowed,trigger,damage)&&
        session_map_actor_look_current(l);
}

extern int R232MapShotBrush(int(*)(void*),void*,const GscActorLookRequest*,
 const GscEntityRef*,int,int);
int MapSessionShotBrush(GscSession*s,uint64_t id,int(*current)(void*),void*ctx,
 const GscActorLookRequest*q,const GscEntityRef*trigger,int action,int damage){
 SessionMapActorLookLease*l=ctx;
 if(!s||!id||current!=session_map_actor_look_current||!l||l->s!=s||l->id!=id||
    l->checking||q!=&l->q||!l->borrowed||q->method!=GSC_ACTOR_LOOK_SHOOT||
    q->now_ms!=l->hostNow||l->borrowed->now_ms!=l->now||
    memcmp(&q->entity,&l->owner,sizeof(l->owner))||!session_map_actor_look_current(l))return 0;
 return R232MapShotBrush(l->current,l->context,l->borrowed,trigger,action,damage)&&
  session_map_actor_look_current(l);
}

/* Keep the VM's logical-time request paired with this host-time
 * invocation. The physical receiver can differ from the aimed target. */
extern int R232MapActorBullet(int(*)(void*),void*,const GscActorLookRequest*,
                              const GscEntityRef*,int,int,int,const GscEntityRef*,unsigned);
int MapSessionActorBullet(int(*current)(void*),void*ctx,const GscActorLookRequest*q,
                          const GscEntityRef*victim,int amount,int lethal,int afterPlayer,const GscEntityRef*gun,
                          unsigned segment){
 SessionMapActorLookLease*l=ctx;
 if(current!=session_map_actor_look_current||!l||!l->s||!l->id||
    l->checking||q!=&l->q||!l->borrowed||q->method!=l->borrowed->method||
    (q->method!=GSC_ACTOR_LOOK_SHOOT&&(q->method!=GSC_ACTOR_LOOK_MELEE||afterPlayer))||
    q->now_ms!=l->hostNow||l->borrowed->now_ms!=l->now||
    memcmp(&q->entity,&l->owner,sizeof(l->owner))||!session_map_actor_look_current(l))return 0;
 return R232MapActorBullet(l->current,l->context,l->borrowed,victim,amount,lethal,afterPlayer,gun,segment)&&
        session_map_actor_look_current(l);
}

/* Only the current shot can associate a vehicle with its private VM
 * invocation. Keep the host-time and logical-time copies separate. */
extern int R232MapVehicleBullet(int(*)(void*),void*,const GscActorLookRequest*,
                                const GscEntityRef*,int,int);
int MapSessionVehicleBullet(GscSession*s,uint64_t id,int(*current)(void*),void*ctx,
                            const GscActorLookRequest*q,const GscEntityRef*vehicle,int amount,int lethal){
 SessionMapActorLookLease*l=ctx;
 if(!s||!id||current!=session_map_actor_look_current||!l||l->s!=s||l->id!=id||
    l->checking||q!=&l->q||!l->borrowed||q->method!=GSC_ACTOR_LOOK_SHOOT||
    q->now_ms!=l->hostNow||l->borrowed->now_ms!=l->now||
    memcmp(&q->entity,&l->owner,sizeof(l->owner))||!session_map_actor_look_current(l))return 0;
 return R232MapVehicleBullet(l->current,l->context,l->borrowed,vehicle,amount,lethal)&&
        session_map_actor_look_current(l);
}
