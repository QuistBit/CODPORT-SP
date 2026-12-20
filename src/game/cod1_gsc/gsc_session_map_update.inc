extern int R243MapUpdateOwner(const GscRuntime*,const GscActorControllerRequest*,int(*)(void*),void*,uint64_t);
static SessionControllerLease*sessionMapUpdate;
static uintptr_t sessionMapUpdateToken;
static int session_map_update_current(void*token){
 SessionControllerLease*l=sessionMapUpdate;
 return l&&l->mapped&&(uintptr_t)token==sessionMapUpdateToken&&session_controller_current(l);
}
int MapSessionControllerUpdate(GscSession*s,uint64_t id,uint64_t early,GscMapExecutionCertificate map,
 GscEntityClock key,const GscActorPresenceHost*presence,const GscActorScriptedControllerHost*host,
 const GscActorControllerRequest*q,int(*current)(void*),void*token,int claim,uint64_t selection,
 int(*touchOwned)(const GscEntityRef*,uint64_t,int,
    const GscEntityRef*,int(*)(void*),void*)){
 SessionControllerLease*l=sessionMapUpdate;
 const SessionMapControllerCall*c=sessionMapControllerCall;
 if(!l||l->checking||!l->mapped||!c||l->map!=c||s!=c->s||!s||id!=c->id||
    s->r243_source_controller||sessionMapStep||sessionMapSelector||session_active_start||!selection||
    early!=c->bootstrap.receipt||current!=session_map_update_current||(uintptr_t)token!=sessionMapUpdateToken||
    !q||q!=l->forwardedQ||l->forwardedApi||l->originalApi||
    (claim!=0&&claim!=1)||claim==l->taken||!host||
    host->user!=l->host.user||host->select_main!=l->host.select_main||
    host->init_return!=l->host.init_return||host->animation_step!=l->host.animation_step||
    host->normal_update!=l->host.normal_update||memcmp(&key,&c->key,sizeof(key))||
    !session_controller_scope(l)||!MapSessionResources(s,early,map,c->root,presence)||
    !R243MapUpdateOwner(c->r,l->originalQ,l->base.current,l->base.context,selection))return 0;
 if(!touchOwned)return 0;
 if(claim){l->taken=1;l->touchOwned=touchOwned;}
 else if(l->touchOwned!=touchOwned)return 0;
 return 1;
}
extern int R243MapTouch(GscRuntime*,const GscActorControllerRequest*,int(*)(void*),void*,
 uint64_t,const GscEntityRef*,int(*)(void*),void*);
int MapSessionControllerTouch(const GscActorControllerRequest*q,int(*current)(void*),void*token,
 uint64_t selection,const GscEntityRef*brush,int(*world)(void*),void*contact){
 SessionControllerLease*l=sessionMapUpdate;
 const SessionMapControllerCall*c=sessionMapControllerCall;
 if(!q||!l||l->checking||!l->mapped||!l->taken||!c||c!=l->map||!c->s||
    c->s->r243_source_controller||sessionMapStep||sessionMapSelector||session_active_start||
    !c->s->event_payloads_enabled||q!=l->forwardedQ||l->forwardedApi||l->originalApi||
    current!=session_map_update_current||(uintptr_t)token!=sessionMapUpdateToken||
    !session_controller_scope(l)||
    !l->touchOwned||!l->touchOwned(&q->entity,q->actor_serial,q->now_ms,brush,world,contact))return 0;
 return R243MapTouch(c->r,l->originalQ,l->base.current,l->base.context,selection,brush,world,contact)&&
    l==sessionMapUpdate&&c==sessionMapControllerCall&&session_controller_scope(l);
}
