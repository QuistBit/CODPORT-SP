static unsigned visits;
static GscEntityRef replacement;
void onUnlink(void){
    if(swap){
        float xyz[3]={5,6,7};
        swap=0;
        G_FreeEntity(g_entities+ref.slot);
        CHECK(!G_Cod1EntitySameAllocation(&ref));
        CHECK(EntitySpawn(NULL,"script_model",xyz,&replacement,error,sizeof(error)));
        CHECK(replacement.slot==ref.slot && replacement.generation==ref.generation+1);
    }
}
static int step(int now,int (*expired)(void)){
    int ok;
    gentity_t *e=g_entities+ref.slot;
    CHECK(G_Cod1ScriptFrameEntered());
    ++visits;
    if(visits==1){
        CHECK(gsc_session_start(session,id,now,error,sizeof(error)));
        CHECK(G_Cod1EntityCapture(e,&ref)&&ref.slot==144&&ref.generation==1);
        CHECK(ScriptModelThreadCurrent(&ref,ref.generation)&&e->s.modelindex==1);
        CHECK(e->s.density==COD1_SCRIPT_MODEL_NET_MARKER&&e->r.linked&&e->r.currentOrigin[2]==3);
        CHECK(calls==1&&scriptModelThreads[ref.slot].tree.topology);
        return 0;
    }
    if(visits==2)return 1;
    if(visits==3){
        uint64_t lease=scriptModelThreads[ref.slot].tree.key.lease;
        refuse=scenario==1;swap=scenario==2;
        ok=gsc_session_advance(session,id,now,error,sizeof(error));
        if(scenario==1){
            CHECK(!ok&&failures==1&&!refuse&&G_Cod1EntitySameAllocation(&ref)&&!e->r.linked);
            printf("late backend=%d live=1 linked=0 retained=%d\n",backend,
                   scriptModelThreads[ref.slot].tree.key.lease==lease);
        }else if(scenario==2){
            CHECK(!ok&&!swap&&!G_Cod1EntitySameAllocation(&ref));
            CHECK(ScriptModelThreadCurrent(&replacement,replacement.generation)&&e->r.linked&&e->r.currentOrigin[2]==7);
            CHECK(!scriptModelThreads[ref.slot].tree.key.lease);
        }else{
            CHECK(ok&&calls==2&&!G_Cod1EntitySameAllocation(&ref));
            CHECK(G_Cod1EntityCapture(e,&replacement)&&replacement.generation==2&&replacement.slot==ref.slot);
            CHECK(ScriptModelThreadCurrent(&replacement,2)&&e->s.modelindex==2);
            CHECK(scriptModelThreads[ref.slot].tree.key.lease!=lease);
        }
        return 1;
    }
    CHECK(visits==4&&!scenario);
    CHECK(gsc_session_advance(session,id,now,error,sizeof(error)));
    CHECK(!e->inuse&&!G_Cod1EntitySameAllocation(&replacement));
    return 1;
}
