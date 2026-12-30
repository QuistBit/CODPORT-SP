static GscEntityRef receiver;
static GscTreeModel accessKey;
static cod1PlaySpace_t space;
static cod1PlayBatch_t batch;
static unsigned stops;
void duringRead(void){
    if(scenario==8){
        G_FreeEntity(g_entities+144);
        CHECK(!g_entities[144].inuse);
    }else if(scenario==9)++level.framenum;
}
static int present(const GscTreeModel *key,int now){
    ScriptModelThreadOwner *r=scriptModelThreads+receiver.slot;
    return level.time==now&&G_Cod1ScriptTreeCurrent(&receiver,&r->tree)&&
        !memcmp(&r->tree,key,sizeof(*key))&&r->playback.cursor&&
        !memcmp(&r->playback.space,&space,sizeof(space));
}
static unsigned signals,wakes,postSteps;
static int step(int now,int (*expired)(void)){
    int match=scenario%4,tick=(now-17000)/50;
    int phased=scenario>=4,attempt,ok;
    uint64_t frame=0;
    gentity_t *e=g_entities+ref.slot;
    CHECK(G_Cod1ScriptFrameEntered());
    ++visits;
    if(visits==1){
        ScriptModelThreadOwner *r=scriptModelThreads+144;
        uint32_t clip;
        ok=gsc_session_start(session,id,now,error,sizeof(error));
        if(scenario>=8){
            CHECK(!ok&&!r->playback.cursor&&!r->playback.clip);
            printf("late refusal mode=%d %s\n",scenario,error);
            return 0;
        }
        CHECK(ok&&calls==1&&G_Cod1EntityCapture(e,&ref));
        receiver=ref;accessKey=r->tree;space=r->playback.space;
        memcpy(&clip,&r->playback.record[72],4);
        CHECK(clip==r->playback.clip&&clip==((backend+1)<<16)+2);
        CHECK(!memcmp(&receiver,&ref,sizeof(ref))&&present(&accessKey,now));
        return 0;
    }
    if(visits==2)return 1;
    if(phased)CHECK(gsc_session_r237_frame_begin(session,id,now,&frame,error,sizeof(error)));
    if(tick<=(match%2?134:99)){
        for(attempt=0;attempt<2;attempt++){
            cod1PlayResult_t result;
            cod1PlayEvent_t *event=batch.events;
            GscEventValue ev={0};
            int woke=-1;
            CHECK(G_Cod1EntitySameAllocation(&receiver)&&present(&accessKey,now));
            CHECK(GscPlaybackStep(&receiver,&space,attempt,&result,&batch)&&result.count<=1);
            if(result.count){
                ++signals;
                CHECK(!strcmp(event->name,"scriptedanimdone"));
                CHECK((tick==99&&!strcmp(event->payload,"detach player"))||
                      (tick==134&&!strcmp(event->payload,"end")));
                ev.kind=GSC_EVENT_STRING;strcpy(ev.string,event->payload);
                CHECK(gsc_session_notify_entity_with_payload(session,id,&receiver,event->name,&ev,1,&woke,error,sizeof(error)));
                printf("notify tick=%d pass=%d name=%s payload=%s woken=%d partial=%u\n",tick,attempt,event->name,event->payload,woke,result.resume);
                CHECK(woke==(match==1?(tick==134&&!attempt):match==3?!attempt:tick==99));
                wakes+=woke;
                if(woke){
                    if(phased)ok=gsc_session_r237_run_current_bucket(session,id,frame,error,sizeof(error));
                    else ok=gsc_session_advance(session,id,now,error,sizeof(error));
                    CHECK(ok);
                    if(match==0){
                        CHECK(!scriptModelThreads[144].playback.cursor&&!scriptModelThreads[144].playback.clip);
                        CHECK(!G_Cod1EntitySameAllocation(&receiver)&&!present(&accessKey,now));
                        CHECK(G_Cod1EntityCapture(e+1,&replacement)&&replacement.slot==145);
                        CHECK(!gsc_session_notify_entity_with_payload(session,id,&receiver,event->name,&ev,1,&woke,error,sizeof(error))&&!woke);
                        break;
                    }
                    if(match==3&&tick==99){
                        GscTreeModel *r=G_Cod1ScriptTreeAcquire(&receiver);
                        CHECK(r&&r->topology!=accessKey.topology&&r->revision!=accessKey.revision);
                        CHECK(!memcmp(&accessKey.key,&r->key,sizeof(r->key))&&!present(&accessKey,now));
                        accessKey.topology=r->topology;accessKey.revision=r->revision;
                    }
                    CHECK(G_Cod1EntitySameAllocation(&receiver)&&present(&accessKey,now));
                    if(match==2){
                        CHECK(!scriptModelThreads[144].playback.clip);
                        ++stops;
                    }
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
