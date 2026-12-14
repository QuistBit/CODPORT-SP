#include "gsc_host/g_cod1_gsc_test.c"
#include <assert.h>
int MapCurrent(uint64_t);
void bind_stage(GscSession*,char*,size_t);
void setup_methods(GscSession*s,char*e,size_t c){
    GscMapExecutionCertificate map={77,MapCurrent};
    GscActorMethodHost host={s,GscActorMethodGameInvoke};
    if(!gsc_session_select_actor_method(s,&host,&map,e,c)){
        fprintf(stderr,"method: %s\n",e);abort();
    }
    bind_stage(s,e,c);
}
void publish(GscSession*s,uint64_t id,GscActorCatalogView v){
    assert(!gscTestSession && !gscChainCall && !gscTestStopRequested && !gscTestCompleted);
    assert(v.source&&v.program&&!v.instance);
    gscTestSession=s;gscTestId=id;gscTestMapEpoch=77;
}
void release_context(void){
    assert(!gscChainCall);
    gscTestSession=NULL;gscTestId=gscTestMapEpoch=0;
}
void invalid_call(void){
    GscActorMethodRequest q={0};
    q.entity=(GscEntityRef){77,0,1};q.method=GSC_SENTIENT_SET_FRIENDLY_CHAIN;
    q.now_ms=level.time;q.runtime_identity=9;
    q.operand.node=(GscNodeRef){91,979,1};
    assert(!G_Cod1GameChainTake(gscTestSession,gscTestId,&q,&q));
    assert(!G_Cod1GameChainCurrent(gscTestSession,gscTestId,&q,&q,1));
    assert(G_Cod1SentientSetFriendlyChain(gscTestSession,gscTestId,&q,&q));
}
