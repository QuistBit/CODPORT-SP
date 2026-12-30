static int rejected(void){return scenario==4||scenario==5||scenario==8;}
void changedFrame(void){++level.framenum;}
void retireOwner(void){
    gentity_t *e=g_entities+144;
    GscEntityRef tmp;
    CHECK(e->s.modelindex==(scenario==10?2:1)&&G_Cod1EntityCapture(e,&tmp));
    CHECK(scriptModelThreads[144].loading);
    G_FreeEntity(e);
    CHECK(!G_Cod1EntitySameAllocation(&tmp));
}
static int step(int now,int (*expired)(void)){
    int ok;
    gentity_t *e=g_entities+ref.slot;
    ScriptModelThreadOwner *r=scriptModelThreads+ref.slot;
    CHECK(G_Cod1ScriptFrameEntered());
    ++visits;
    if(visits==1){
        ok=gsc_session_start(session,id,now,error,sizeof(error));
        if(rejected()){
            printf("refusal %d %d %s\n",backend,scenario,error);
            CHECK(!ok&&!calls&&!r->loading&&!r->tree.key.lease);
            if(scenario==4)CHECK(!e->inuse);
            else CHECK(e->inuse&&!e->s.modelindex&&r->born&&!r->broken);
            return 0;
        }
        CHECK(ok&&G_Cod1EntityCapture(e,&ref)&&ref.slot==144&&ref.generation==1);
        CHECK(G_Cod1ScriptTreeCurrent(&ref,&r->tree)&&r->tree.topology&&e->s.modelindex==1);
        CHECK(e->s.density==COD1_SCRIPT_MODEL_NET_MARKER&&e->r.linked&&e->r.currentOrigin[2]==3);
        CHECK(calls==(scenario==7||scenario==9));
        return 0;
    }
    if(visits==2)return 1;
    if(scenario==10){
        CHECK(visits==3&&!gsc_session_advance(session,id,now,error,sizeof(error)));
        CHECK(!G_Cod1EntitySameAllocation(&ref)&&!r->loading&&!r->tree.key.lease);
        printf("late-refusal %d %d %s\n",backend,scenario,error);
        return 1;
    }
    CHECK(gsc_session_advance(session,id,now,error,sizeof(error)));
    if(visits==3){
        if(scenario==3){
            CHECK(!G_Cod1EntitySameAllocation(&ref));
            CHECK(!EntitySetModel(NULL,&ref,"xmodel/c47",NULL,0));
            CHECK(G_Cod1EntityCapture(e,&replacement)&&replacement.generation==ref.generation+1);
            CHECK(G_Cod1ScriptTreeCurrent(&replacement,&r->tree));
        }else CHECK(G_Cod1ScriptTreeCurrent(&ref,&r->tree));
        CHECK(calls==(scenario==9?2:(scenario==0||scenario==7)));
        CHECK(!!r->tree.topology==(scenario!=2));
        return 1;
    }
    CHECK(visits==4&&!e->inuse&&!G_Cod1EntitySameAllocation(&ref));
    return 1;
}
