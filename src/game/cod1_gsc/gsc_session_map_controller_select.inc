/* A short-lived token is consumed exactly once by the map GAME selector.
 * The retained VM lease stays private, including on replacement cleanup. */
static SessionControllerLease*sessionMapSelector;
static uintptr_t sessionMapSelectorToken;
static int session_map_selector_current(void*token){
 SessionControllerLease*l=sessionMapSelector;
 return l&&l->mapped&&(uintptr_t)token==sessionMapSelectorToken&&session_controller_current(l);
}
int MapSessionControllerSelect(GscSession*s,uint64_t id,uint64_t early,GscMapExecutionCertificate map,
 GscEntityClock key,const GscActorPresenceHost*presence,const GscActorScriptedControllerHost*host,
 GscControllerSelectWithCleanup select,const GscActorControllerRequest*q,int(*current)(void*),
 void*token,int claim){
 SessionControllerLease*l=sessionMapSelector;
 const SessionMapControllerCall*c=sessionMapControllerCall;
 if(!l||l->checking||!l->mapped||!c||l->map!=c||s!=c->s||!s||id!=c->id||
    early!=c->bootstrap.receipt||current!=session_map_selector_current||
    (uintptr_t)token!=sessionMapSelectorToken||!q||q!=l->forwardedQ||
    (claim!=0&&claim!=1)||claim==l->taken||!host||!select||select!=l->select||
    host->user!=l->host.user||host->select_main!=l->host.select_main||
    host->init_return!=l->host.init_return||host->animation_step!=l->host.animation_step||
    host->normal_update!=l->host.normal_update||memcmp(&key,&c->key,sizeof(key))||
    !session_controller_scope(l)||!MapSessionResources(s,early,map,c->root,presence))return 0;
 if(claim)l->taken=1;
 return 1;
}
#include "gsc_session_map_main.inc"
