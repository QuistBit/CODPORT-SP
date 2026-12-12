#include "../g_cod1_actor_scripted_queue_core.h"
typedef struct {
 int busy,cancelled,checking;cod1ActorLease_t lease;
 const GscActorScriptedPrefixRequest*input;int(*current)(void*);void*context;
 cod1ActorScriptedAux_t aux;cod1ActorCriticalState_t queue;
 C1NormalRecord *record,before;
} C1ActorStop;
static C1ActorStop actorStop;
static int ActorExplicitStop(void*,const GscActorScriptedPrefixRequest*,char*,size_t,int(*)(void*),void*);
static const GscActorScriptedStartHost actorStopHost={NULL,ActorExplicitStop};
static int ActorStopPrivate(const void*p,size_t n){
 return ActorOverlap(p,n,&actorStop,sizeof(actorStop))||ActorOverlap(p,n,&actorStopHost,sizeof(actorStopHost));
}
