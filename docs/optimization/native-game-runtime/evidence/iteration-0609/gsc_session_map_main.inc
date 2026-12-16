extern GscActorCatalogView R243MapMainBindings(GscRuntime*,const GscAnimationCatalog*,
 GscMapExecutionCertificate,GscMapExecutionCertificate,const GscActorScriptedPrefixRequest*,
 int(*)(void*),void*,const GscActorPresenceHost*,uint64_t,uint64_t,uint64_t);
/* The direct call has already been consumed. Only a separate, live controller
 * call with the same physical time and owner can borrow queued bindings. */
GscActorCatalogView MapSessionControllerStart(GscSession*s,uint64_t id,uint64_t early,GscMapExecutionCertificate map,
 GscEntityClock key,const GscActorPresenceHost*presence,const GscActorScriptedStartHost*provider,
 const GscActorScriptedPrefixRequest*q,int(*current)(void*),void*token,int claim,
 uint64_t serial,uint64_t selection,uint64_t generation){
 const SessionMapControllerCall*c=sessionMapControllerCall;
 SessionMapScripted*l=session_active_start;
 GscActorCatalogView none={0},v;
 if(!l||!c||sessionMapSelector||!s||!q||!serial||!generation||!selection||!presence||
    (claim!=0&&claim!=1)||l->recordTaken==claim||!l->base.taken||
    s!=c->s||s!=l->base.s||s->runtime!=c->r||l->base.r!=s->runtime||id!=c->id||id!=l->base.id||
    early!=c->bootstrap.receipt||generation!=c->generation||serial!=c->serial||
    q->now_ms!=c->hostNow||s->view.origin_host_ms!=c->origin||q->argc!=6||
    memcmp(&q->entity,&c->owner,sizeof(c->owner))||memcmp(&key,&c->key,sizeof(key))||
    memcmp(&s->actor_animations,&c->actor,sizeof(c->actor))||
    session_map_start_serial(provider,q,current,token,0)!=serial||
    !MapSessionResources(s,early,map,l->base.map,presence)||
    !MapSessionResources(s,early,c->root,s->root_map,&c->presence))return none;
 v=R243MapMainBindings(c->r,s->animation_namespace_catalogs[0],map,c->bootstrap,l->input,
      l->base.current,l->base.context,presence,serial,selection,generation);
 if(!v.source||v.instance!=key.runtime||v.space!=key.catalog||v.program!=key.program||
    v.program!=s->actor_cache_program||v.program!=s->script_roots_program||
    v.program!=gsc_program_identity(s->program)||v.nodes!=key.nodes||v.definition!=key.definition||
    !v.command[0].index||!v.command[1].index)return none;
 if(claim)l->recordTaken=1;
 return v;
}
