#include "gsc_host/g_cod1_gsc_test.c"
#include <assert.h>
int MapCurrent(uint64_t);
void bind_owner(void);
void setup_methods(GscSession*s,char*e,size_t c){
    GscMapExecutionCertificate map={77,MapCurrent};
    GscActorMethodHost host={s,GscActorMethodGameInvoke};
    if(!gsc_session_select_actor_method(s,&host,&map,e,c)){
        fprintf(stderr,"method: %s\n",e);abort();
    }
    bind_owner();
}
void publish(GscSession*s,uint64_t id,GscActorCatalogView v){
    assert(!gscTestSession && !gscSentientCall && !gscTestStopRequested && !gscTestCompleted);
    assert(v.source&&v.program&&!v.instance);
    gscTestSession=s;gscTestId=id;gscTestMapEpoch=77;
}
void release_context(void){
    assert(!gscSentientCall);
    gscTestSession=NULL;gscTestId=gscTestMapEpoch=0;
}
extern int mode,injected;
void perturb(int);
void check_owner(GscSession*,int);
void map_observe(void){
    const GscActorMethodGameCall*c=gscSentientCall;
    if(c && c->reading && !injected){
        GscActorMethodRequest copy=*c->request;
        ++injected;
        assert(!G_Cod1GameSentientTake(c->session,c->session_id,&copy,(void*)c));
        assert(!G_Cod1GameSentientCurrent(c->session,c->session_id,c->request,(void*)c,0));
        assert(G_Cod1ActorDirective(c->session,c->session_id,&copy,(void*)c));
        perturb(mode);
    }
}
void prepared(GscSession*s,uint64_t id,GscActorCatalogView v){
    GscActorMethodRequest q={0};
    q.method=GSC_ACTOR_ANIM_CUSTOM;
    assert(s==gscTestSession && id==gscTestId && v.source && v.instance);
    injected=0;
    assert(G_Cod1ActorDirective(s,id,&q,&q));
}
void complete(int k){
    assert(!gscSentientCall && k==mode);
    assert(injected==(k!=134&&k!=135&&k!=140));
    check_owner(gscTestSession,k);
    release_context();
}
