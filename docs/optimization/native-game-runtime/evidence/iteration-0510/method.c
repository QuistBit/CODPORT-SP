#include "gsc_host/g_cod1_gsc_test.c"
#include <assert.h>
void bind_owner(void);
extern int mode;
void check_owner(int);
void setup_methods(GscSession*s,char*e,size_t c){
    if(!gsc_session_select_map_actor_look(s,G_Cod1ActorLookHost(),e,c)){
        fprintf(stderr,"look: %s\n",e);abort();
    }
    bind_owner();
}
void publish(GscSession*s,uint64_t id,GscActorCatalogView v){
    assert(!gscTestSession && !gscSentientCall && !gscTestStopRequested && !gscTestCompleted);
    assert(v.source&&v.program&&!v.instance);
    gscTestSession=s;gscTestId=id;gscTestMapEpoch=77;
}
void map_observe(void){}
void prepared(GscSession*s,uint64_t id,GscActorCatalogView v){
    assert(s==gscTestSession && id==gscTestId && v.source && v.instance);
}
void complete(int k){
    assert(!gscSentientCall && k==mode);
    check_owner(k);
    gscTestSession=NULL;gscTestId=gscTestMapEpoch=0;
}
