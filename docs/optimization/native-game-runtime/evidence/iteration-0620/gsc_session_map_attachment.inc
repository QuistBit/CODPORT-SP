/* This borrowed view lives only around the actual entity method provider.
 * Never grant the ordinary closed-task step predicate to a running task. */
static int session_actor_method(void*,const GscEntityRef*,uint32_t,const GscStringCastValue*,int,char*,size_t);
extern int R243MapMethodOwner(const GscRuntime*,const GscActorControllerRequest*,
 const GscActorControllerAnimationServices*,int(*)(void*),void*,uint64_t,
 const GscEntityMethodHost*,GscEntityClock,const GscEntityRef*,uint32_t,
 const GscStringCastValue*,int);
typedef struct {
 SessionControllerLease*step;
 GscEntityMethodHost host;
 const GscEntityRef*original,*copy;
 const GscStringCastValue*input,*args;
 const GscStringCastValue*expected;
 uint32_t method;
 int count,phase;
} SessionMapMethod;
static SessionMapMethod*sessionMapMethod;
static int session_actor_method_call(GscSession*s,const GscEntityRef*ref,const GscEntityRef*copy,
 uint32_t method,const GscStringCastValue*input,const GscStringCastValue*args,
 const GscStringCastValue*expected,int argc,char*error,size_t cap){
 SessionControllerLease*l=sessionMapStep;
 SessionMapMethod m;
 int ok;
 if(!l||l->base.session!=s||!l->mapped||!l->map||!session_actor_ref_same(&l->map->owner,ref))
    return s->actor_bootstrap.methods.invoke(s->actor_bootstrap.methods.user,copy,method,args,argc,error,cap);
 if(sessionMapMethod||!l->taken||s->r243_source_controller!=l||!input)return 0;
 m.step=l;m.host=s->actor_bootstrap.methods;m.original=ref;m.copy=copy;
 m.input=input;m.args=args;m.expected=expected;m.method=method;m.count=argc;m.phase=0;
 sessionMapMethod=&m;
 ok=m.host.invoke(m.host.user,copy,method,args,argc,error,cap);
 sessionMapMethod=NULL;
 return ok==1&&m.phase==2&&sessionMapStep==l&&s->r243_source_controller==l&&
    m.host.user==s->actor_bootstrap.methods.user&&m.host.invoke==s->actor_bootstrap.methods.invoke;
}
int MapSessionMethod(GscSession*s,uint64_t id,uint64_t early,GscMapExecutionCertificate map,
 GscEntityClock key,const GscActorPresenceHost*presence,const GscActorScriptedControllerHost*host,
 const GscActorControllerRequest*q,const GscActorControllerAnimationServices*api,int(*current)(void*),
 void*token,int phase,uint64_t selection,const GscEntityRef*ref,uint32_t method,
 const GscStringCastValue*args,int argc){
 SessionControllerLease*l=sessionMapStep;
 const SessionMapControllerCall*c=sessionMapControllerCall;
 SessionMapMethod*m=sessionMapMethod;
 GscEntityMethodHost vm={s,session_actor_method};
 if(!m||!l||m->step!=l||l->checking||!l->mapped||!l->taken||!c||l->map!=c||
    !s||s!=c->s||id!=c->id||s->r243_source_controller!=l||sessionMapSelector||
    session_active_start||!selection||early!=c->bootstrap.receipt||
    current!=session_map_step_current||(uintptr_t)token!=sessionMapStepToken||!q||!api||
    q!=l->forwardedQ||api!=l->forwardedApi||!l->originalApi||!l->originalQ||
    l->qBytes!=sizeof(*q)||l->base.cancelled||l->base.session!=s||l->base.runtime!=c->r||
    l->base.id!=id||s->view.session_id!=id||s->runtime!=c->r||l->hostNow!=c->hostNow||
    l->base.now!=s->view.logical_ms||s->view.last_host_ms!=l->hostNow||
    s->view.origin_host_ms!=c->origin||q->actor_serial!=c->serial||
    q->frame_generation!=c->generation||!session_actor_ref_same(&q->entity,&c->owner)||
    !s->busy||s->abort_requested||s->view.error[0]||s->view.state!=GSC_SESSION_RUNNING||
    !s->map_actor_animations_enabled||!s->actor_bootstrap_enabled||!s->r243_controller_enabled||
    !s->root_map_enabled||!s->map_actor_program_enabled||!s->map_script_state_enabled||
    !s->r237_frame_buckets_enabled||s->turret_animations_enabled||s->entity_tree_call||
    !host||host->user!=l->host.user||host->select_main!=l->host.select_main||
    host->init_return!=l->host.init_return||host->animation_step!=l->host.animation_step||
    host->normal_update!=l->host.normal_update||l->select!=s->r243_select_with_cleanup||
    memcmp(&s->r243_controller,&l->host,sizeof(l->host))||
    memcmp(&s->actor_bootstrap.map_certificate,&l->bootstrapMap,sizeof(l->bootstrapMap))||
    memcmp(&c->bootstrap,&l->bootstrapMap,sizeof(l->bootstrapMap))||
    memcmp(l->originalQ,&l->originalCopy,sizeof(*q))||memcmp(q,&l->expectedQ,sizeof(*q))||
    memcmp(l->originalApi,&l->expectedOriginalApi,sizeof(*api))||memcmp(api,&l->expectedApi,sizeof(*api))||
    memcmp(&key,&c->key,sizeof(key))||memcmp(&s->actor_animations,&c->actor,sizeof(c->actor))||
    !MapSessionResources(s,early,map,c->root,presence)||!MapSessionResources(s,early,c->root,s->root_map,&c->presence)||
    !ref||!args||m->copy!=ref||m->args!=args||method!=m->method||argc!=m->count||
    argc<0||argc>GSC_DYNAMIC_INFO_MAX_ARGS||phase!=m->phase||(phase!=0&&phase!=1)||
    !session_actor_ref_same(ref,m->original)||!session_actor_ref_same(ref,&c->owner)||
    m->host.invoke!=s->actor_bootstrap.methods.invoke||m->host.user!=s->actor_bootstrap.methods.user||
    memcmp(args,m->expected,(size_t)argc*sizeof(*args))||memcmp(m->input,m->expected,(size_t)argc*sizeof(*args))||
    !R243MapMethodOwner(c->r,l->originalQ,l->originalApi,l->base.current,l->base.context,
                   selection,&vm,key,m->original,method,m->input,argc))return 0;
 ++m->phase;
 return 1;
}
