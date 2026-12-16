/* The immutable VM request selects the receiver class before validation.
 * A slot can retain a prior class receipt through many allocations.
 * Method identity alone grants neither an Actor nor a model. */
int R232MapLookMethod(const GscRuntime*r,const GscEntityRef*input,
 int(*current)(void*),void*ctx,const GscActorLookRequest*q){
 const MapValidationInput*m=mapValidationInput;
 const R232ActorLookLease*l;
 const GscActorLookRequest*request;
 if(!m||m->lease||!r||!input||input!=m->borrowed||current!=map_look_nodes_current||
    m->current!=current||!ctx||ctx!=m->context||q!=m->look||!(request=m->lookExpected)||
    (request->method!=GSC_ACTOR_LOOK_NODES&&!actor_look_tag(request->method)))return 0;
 l=ctx;
 if(l->runtime!=r||!r->map_actor_look_enabled||!r->map_actor_animations_enabled||
    r->r243_source_step_active||l->checking||!actor_look_scope(l)||l->task->context_retired||
    m->depth<=0||m->depth>MAX_FRAMES||l->task->depth!=m->depth||
    l->task->frames[m->depth-1].fn!=m->fn||l->task->frames[m->depth-1].pc!=m->pc||
    !m->program||gsc_runtime_program_identity(r)!=m->program||
    memcmp(input,&l->entity,sizeof(*input))||memcmp(input,&request->entity,sizeof(*input))||
    request->runtime_identity!=l->instance||request->catalog_identity!=l->catalog||
    request->now_ms!=l->now||(q&&(!m->serial||input!=&q->entity||memcmp(q,request,sizeof(*q)))))return 0;
 return request->method;
}
/* A model tag is an entity read, never an Actor presence or an ordinal.
 * The two borrowed scopes share one model lease at this instruction. */
int R232MapTagOwner(const GscRuntime*r,GscMapExecutionCertificate map,
 const GscEntityRef*input,int(*current)(void*),void*ctx,const GscActorLookRequest*q,
 uint64_t program,uint64_t lease,uint64_t topology,uint64_t revision){
 MapValidationInput*m=mapValidationInput;
 R232ActorLookLease*l=ctx;
 int method=R232MapLookMethod(r,input,current,ctx,q);
 if(!method||!actor_look_tag(method)||
    !lease||!topology||!revision||!program||m->program!=program||
    r->animation_namespace_busy||r->animation_namespace.map_certificate.receipt!=map.receipt||
    r->animation_namespace.map_certificate.current!=map.current||input->epoch!=map.receipt)return 0;
 if(!m->serial){
  if(q)return 0;
  m->serial=lease;l->tagTopology=topology;l->tagRevision=revision;
 }
 return m->serial==lease&&l->tagTopology==topology&&l->tagRevision==revision;
}
GscActorCatalogView R232MapLookData(const GscRuntime*r,const GscAnimationCatalog*def,
 GscMapExecutionCertificate map,const GscEntityRef*input,int(*current)(void*),void*ctx,
 const GscActorPresenceHost*presence,uint64_t serial,const GscActorLookRequest*q){
 MapValidationInput*m=mapValidationInput;
 const R232ActorLookLease*l=ctx;
 GscActorCatalogView none={0};
 if(R232MapLookMethod(r,input,current,ctx,q)!=GSC_ACTOR_LOOK_NODES)return none;
 return R232MapBindings(m,r,def,map,presence,serial,l->instance,l->catalog,q?q->animation:NULL,3);
}
