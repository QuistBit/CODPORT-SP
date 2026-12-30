/* Phase-six token is distinct from SELECT. The original, exact VM step
 * pointer is visible only to the Session during its own provider call. */
extern int R243MapStepOwner(const GscRuntime*,const GscActorControllerRequest*,
 const GscActorControllerAnimationServices*,int(*)(void*),void*,uint64_t);
static SessionControllerLease*sessionMapStep;
static uintptr_t sessionMapStepToken;
static int session_map_step_current(void*token){
 SessionControllerLease*l=sessionMapStep;
 return l&&l->mapped&&(uintptr_t)token==sessionMapStepToken&&
        l->base.session->r243_source_controller==l&&session_controller_current(l);
}
int MapSessionControllerStep(GscSession*s,uint64_t id,uint64_t early,GscMapExecutionCertificate map,
 GscEntityClock key,const GscActorPresenceHost*presence,const GscActorScriptedControllerHost*host,
 const GscActorControllerRequest*q,const GscActorControllerAnimationServices*api,int(*current)(void*),
 void*token,int claim,uint64_t selection){
 SessionControllerLease*l=sessionMapStep;
 const SessionMapControllerCall*c=sessionMapControllerCall;
 if(!l||l->checking||!l->mapped||!c||l->map!=c||s!=c->s||!s||id!=c->id||
    s->r243_source_controller!=l||sessionMapSelector||session_active_start||!selection||
    early!=c->bootstrap.receipt||current!=session_map_step_current||(uintptr_t)token!=sessionMapStepToken||
    !q||q!=l->forwardedQ||!api||api!=l->forwardedApi||!l->originalApi||
    (claim!=0&&claim!=1)||claim==l->taken||!host||
    host->user!=l->host.user||host->select_main!=l->host.select_main||
    host->init_return!=l->host.init_return||host->animation_step!=l->host.animation_step||
    host->normal_update!=l->host.normal_update||memcmp(&key,&c->key,sizeof(key))||
    !session_controller_scope(l)||!MapSessionResources(s,early,map,c->root,presence)||
    !R243MapStepOwner(c->r,l->originalQ,l->originalApi,l->base.current,l->base.context,selection))return 0;
 if(claim)l->taken=1;
 return 1;
}
