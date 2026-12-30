#include "gsc_host/g_cod1_gsc_test.c"
#include <assert.h>
void bind_owner(void);
extern int mode;
void check_owner(int);
void checked_release(void);
int sample_named(const char*);
void current_probe(GscSession*);
void read_profile(GscSession*,int);
void setup_methods(GscSession*s,char*e,size_t c){
    GscActorDropHost denied={NULL,GscMapDropInvoke};
    assert(!gsc_session_select_map_actor_drop(s,&denied,e,c));
    if(!GscMapSelectActorDrop(s,e,c)){fprintf(stderr,"drop: %s\n",e);abort();}
    assert(!GscMapSelectActorDrop(s,e,c));
    assert(gsc_session_select_map_actor_look(s,G_Cod1ActorLookHost(),e,c));
    e[0]=0;
    bind_owner();
}
static uint64_t sid;
void publish(GscSession*s,uint64_t id,GscActorCatalogView v){
    assert(!gscTestSession&&!gscMapDrops.session&&!gscTestStopRequested&&!gscTestCompleted);
    assert(v.source&&v.program&&!v.instance);
    gscTestSession=s;gscTestId=sid=id;gscTestMapEpoch=77;
}
void map_observe(void){
    if(gscTestSession)current_probe(gscTestSession);
}
void prepared(GscSession*s,uint64_t id,GscActorCatalogView v){
    assert(s==gscTestSession&&id==gscTestId&&v.source&&v.instance);
    assert(!gscTestTurret.selected&&!gscTestTurret.dropSelected);
    read_profile(s,!mode);
    if(sample_named("changed-host"))gscTestId++;
}
void complete(int k){
    GscActorDropRequest copy={0};
    gscTestId=sid;
    assert(!gsc_session_map_drop_take(gscTestSession,sid,&copy,NULL,&copy));
    assert(!gscTestTurret.dropSelected&&k==mode);
    check_owner(k);
    if(gscMapDrops.session){
        assert(gscMapDrops.session==gscTestSession&&gscMapDrops.id==sid);
        ++gscTestId;assert(!GscMapDropStop());--gscTestId;
    }
    assert(GscMapDropStop()&&!gscMapDrops.session);
    checked_release();
    gscTestSession=NULL;gscTestId=gscTestMapEpoch=0;
}
