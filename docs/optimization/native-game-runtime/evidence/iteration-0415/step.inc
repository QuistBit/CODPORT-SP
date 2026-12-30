static unsigned signals,wakes,postSteps;
static int step(int now,int (*expired)(void)){
    int match=scenario%4,tick=(now-17000)/50;
    int phased=scenario>=4,attempt,ok;
    uint64_t frame=0;
    gentity_t *e=g_entities+ref.slot;
    CHECK(G_Cod1ScriptFrameEntered());
    ++visits;
    if(visits==1){
        CHECK(gsc_session_start(session,id,now,error,sizeof(error)));
        CHECK(starts==1&&calls==1&&G_Cod1EntityCapture(e,&ref));
        CHECK(!memcmp(&receiver,&ref,sizeof(ref))&&present(&accessKey,now));
        return 0;
    }
    if(visits==2)return 1;
    if(phased)CHECK(gsc_session_r237_frame_begin(session,id,now,&frame,error,sizeof(error)));
    if(tick<=(match%2?134:99)){
        for(attempt=0;attempt<2;attempt++){
            Step result;
            GscEventValue ev={0};
            int woke=-1;
            CHECK(G_Cod1EntitySameAllocation(&receiver)&&present(&accessKey,now));
            CHECK(advance(&accessKey,&catalog,now,attempt==0,&result));
            if(result.name[0]){
                ++signals;
                CHECK(!strcmp(result.name,"scriptedanimdone"));
                CHECK((tick==99&&!strcmp(result.payload,"detach player"))||
                      (tick==134&&!strcmp(result.payload,"end")));
                ev.kind=GSC_EVENT_STRING;strcpy(ev.string,result.payload);
                CHECK(gsc_session_notify_entity_with_payload(session,id,&receiver,result.name,&ev,1,&woke,error,sizeof(error)));
                printf("notify tick=%d pass=%d name=%s payload=%s woken=%d partial=%u\n",tick,attempt,result.name,result.payload,woke,result.resume);
                CHECK(woke==(match==1?(tick==134&&!attempt):match==3?!attempt:tick==99));
                wakes+=woke;
                if(woke){
                    if(phased)ok=gsc_session_r237_run_current_bucket(session,id,frame,error,sizeof(error));
                    else ok=gsc_session_advance(session,id,now,error,sizeof(error));
                    CHECK(ok);
                    if(match==0){
                        CHECK(!G_Cod1EntitySameAllocation(&receiver)&&!present(&accessKey,now));
                        CHECK(G_Cod1EntityCapture(e+1,&replacement)&&replacement.slot==145);
                        CHECK(!gsc_session_notify_entity_with_payload(session,id,&receiver,result.name,&ev,1,&woke,error,sizeof(error))&&!woke);
                        break;
                    }
                    if(match==3&&tick==99){
                        GscTreeModel *r=G_Cod1ScriptTreeAcquire(&receiver);
                        CHECK(r&&r->topology!=accessKey.topology&&r->revision!=accessKey.revision);
                        CHECK(!memcmp(&accessKey.key,&r->key,sizeof(r->key))&&!present(&accessKey,now));
                        accessKey.topology=r->topology;accessKey.revision=r->revision;
                    }
                    CHECK(G_Cod1EntitySameAllocation(&receiver)&&present(&accessKey,now));
                    if(match==2)CHECK(stops==1&&!gameRecord.present);
                }
            }
            if(!result.resume)break;
            ++postSteps;
        }
        CHECK(attempt<2);
    }
    if(phased)CHECK(gsc_session_r237_advance_exclusive(session,id,frame,error,sizeof(error)));
    else CHECK(gsc_session_advance(session,id,now,error,sizeof(error)));
    return 1;
}
