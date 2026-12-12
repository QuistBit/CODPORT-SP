static GscPlaybackCursor active;
static uint64_t generation;
static int budget(void){
    return (active.stage==1&&active.next==145)||(active.stage==2&&active.next==144);
}
void duringRead(void){abort();}
static int step(int now,int (*expired)(void)){
    int tick=(now-17000)/50,result,advanced=1;
    ScriptModelThreadOwner *r=scriptModelThreads+144;
    CHECK(G_Cod1ScriptFrameEntered());
    ++visits;
    if(visits==1){
        uint32_t clip;
        gscVehicleBankEpoch=gscTestMapEpoch;
        CHECK(gsc_session_start(session,id,now,error,sizeof(error)));
        CHECK(calls==1+(scenario==4||scenario==6)&&G_Cod1EntityCapture(g_entities+144,&ref));
        memcpy(&clip,&r->playback.record[72],4);
        CHECK(clip==r->playback.clip&&clip==((backend+1)<<16)+2);
        CHECK(r->playback.cursor&&r->tree.topology);
        return 0;
    }
    if(visits==2)return 1;
    if(tick==99&&scenario<4){
        if(!active.stage){
            CHECK(gsc_session_r237_frame_begin(session,id,now,&generation,error,sizeof(error)));
            CHECK(gsc_session_r237_run_current_bucket(session,id,generation,error,sizeof(error)));
        }else CHECK(!GscPlaybackFrame(&active,generation+1,NULL,error,sizeof(error)));
        result=GscPlaybackFrame(&active,generation,budget,error,sizeof(error));
        CHECK(result);
        if(result==2){
            ++pauses;
            CHECK((pauses==1&&active.stage==1&&active.next==145)||
                  (pauses==2&&active.stage==2&&active.next==144));
            printf("slice stage=%u next=%u\n",active.stage+1,active.next);
            return 0;
        }
        CHECK(pauses==2&&active.stage==3);
        CHECK(!GscPlaybackFrame(&active,generation,NULL,error,sizeof(error)));
        CHECK(gsc_session_r237_advance_exclusive(session,id,generation,error,sizeof(error)));
        return 1;
    }
    CHECK(GscVehicleSessionAdvance(now,&advanced,error,sizeof(error))&&advanced);
    CHECK(GscVehicleSessionAdvance(now,&advanced,error,sizeof(error))&&!advanced);
    return 1;
}
