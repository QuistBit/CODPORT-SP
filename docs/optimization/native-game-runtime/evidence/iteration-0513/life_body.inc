    LifeEmpty(s,1);installCalls=0;
    GscMapExecutionCertificate foreign=selection.map_certificate;foreign.receipt++;
    uint64_t compiledProgram=compiled.program;
    CHECK(!gsc_session_prepared_actor_leaves(s,id,compiledProgram,foreign,2077).program);
    CHECK(!gsc_session_prepared_actor_leaves(s,id+1,compiledProgram,selection.map_certificate,2077).program);
    CHECK(!gsc_session_prepared_actor_leaves(s,id,compiledProgram+1,selection.map_certificate,2077).program);
    CHECK(!gsc_session_prepared_actor_leaves(s,id,compiledProgram,selection.map_certificate,2078).program);
    LifeEmpty(s,1);
    if(fault>=10){
        LifeStart(fault-9);
        CHECK(!gsc_session_prepared_actor_leaves(s,id,compiledProgram,selection.map_certificate,2077).program);
        LifeBound(0);LifeEmpty(s,1);
    }
    LifeStart(0);
    GscActorLeafSelection bound=gsc_session_prepared_actor_leaves(s,id,compiledProgram,selection.map_certificate,2077);
    LifeBound(2);validate_mask(bound);LifeCheck(s,bound);
    CHECK(bound.program==compiled.program&&bound.source==compiled.source);
    GscActorLeafSelection again=gsc_session_prepared_actor_leaves(s,id,compiledProgram,selection.map_certificate,2077);
    CHECK(bound.definition==again.definition&&bound.source==again.source&&bound.program==again.program&&bound.nodes==again.nodes);
    validate_mask(again);CHECK(!memcmp(bound.leaves,again.leaves,sizeof(bound.leaves)));
    LifeCheck(s,bound);
    if(fault==8||fault==9)publish(s,id,compiled);
    if(fault==4||fault>=8){
        CHECK(gsc_session_unload(s,id,error,sizeof(error)));LifeEmpty(s,0);
        CHECK(!gsc_session_prepared_actor_leaves(s,id,compiledProgram,selection.map_certificate,2077).program);
    }else if(fault!=6){
        GscMapExecutionCertificate cm={37,admission};
#include "admit.inc"
        h.construct=construct;h.placed_init_initial=1;
        CHECK(gsc_session_admit_actor_bootstrap(s,id,&h,error,sizeof(error)));
        watched=s;
        int prepared=gsc_session_prepare_runtime(s,id,error,sizeof(error));watched=NULL;
        CHECK(prepared==(fault!=5)&&installCalls==1);
        if(prepared){
            LifeLive(s,bound.definition);
            GscActorCatalogView now=gsc_session_map_actor_catalog_view(s,id,37,selection.map_certificate,1);
            CHECK(now.source==bound.source&&now.program==bound.program&&now.definition==bound.definition&&now.nodes==bound.nodes);
            CHECK(!gsc_session_prepared_actor_leaves(s,id,compiledProgram,selection.map_certificate,2077).program);
            if(fault==7){CHECK(gsc_session_unload(s,id,error,sizeof(error)));LifeEmpty(s,0);}
        }else LifeEmpty(s,0);
    }
    CHECK(gsc_session_destroy(s,error,sizeof(error)));
    LifeRetired();
    printf("case %d retained %u nodes %u install %d retired 3 outstanding 0\n",fault,bound.count,bound.nodes,installCalls);
}
int main(void){
    _set_error_mode(_OUT_TO_STDERR);setbuf(stdout,NULL);scenario=3;backend=0;wide=0;
    for(fault=0;fault<13;fault++)run();
    return 0;
}
