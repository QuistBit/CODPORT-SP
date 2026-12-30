/* Script record sampling at the GAME service boundary. The owner and
 * visit code come from candidate GAME. The playback response is controlled. */
static int trSite,trReason,trStatus,trMessages,trSamples,trStops;
static void observeRecord(const char *s){
    const char*p=strstr(s,"[E0582 record]");
    if(!p)return;
    ++trMessages;
    unsigned slot,gen;
    assert(sscanf(p,"[E0582 record] site=%d reason=%d status=%d slot=%u.%u",
        &trSite,&trReason,&trStatus,&slot,&gen)==5);
    assert(slot==145&&gen==3);
}
static int provideSample(const cod1PlayRequest_t*q,cod1PlayResult_t*out){
    cod1PlaySample_t sample={0};
    assert(recordEnabled&&q->topology==40&&q->revision==8&&q->cursor==90&&q->gameTime==17050);
    assert(!memcmp(&q->key,&target->tree.key,sizeof(q->key)));
    memset(out,0,sizeof(*out));
    out->version=COD1_PLAYBACK_VERSION;out->bytes=sizeof(*out);out->cursor=q->cursor;out->frame=47;
    if(q->operation==COD1_PLAY_STOP){
        assert(recordEnabled==19||recordEnabled==20);trStops++;
        if(recordEnabled==19)return COD1_DOBJ_STALE;
        out->cursor++;return COD1_DOBJ_OK;
    }
    assert(q->operation==COD1_PLAY_SAMPLE);
    trSamples++;sample.present=1;sample.clip=q->clip;sample.q[1]=1.f;
    sample.phase=recordEnabled>=19?1.f:0.25f;sample.translation[0]=1.f;
    switch(recordEnabled){
        case 6:return COD1_DOBJ_STALE;
        case 7:out->frame=0;break;
        case 8:out->cursor++;break;
        case 9:stamp++;break;
        case 10:level.framenum++;break;
        case 11:target->tree.revision++;break;
        case 12:target->playback.pending=1;break;
        case 13:target->playback.cursor++;break;
        case 14:sample.clip++;break;
        case 15:sample.present=0;break;
        case 16:sample.q[1]=0;break;
        case 17:sample.phase=-0.5f;break;
    }
    memcpy(out->record,&sample,sizeof(sample));
    return COD1_DOBJ_OK;
}
static void recordControls(void){
    static const int sites[]={0,32,34,36,36,38,48,48,48,48,48,48,48,48,53,53,53,56,92,64,0,0};
    static const int reasons[]={0,0,8,0,0,0,0,0,0,3,2,5,8,6,0,0,0,0,0,0,0,0};
    unsigned failures=0,passed=0;
    for(int k=1;k<=21;k++){
        setProp(1,1);
        c1asr14Record_t record={0};
        record.matrix[0]=record.matrix[4]=record.matrix[8]=1;
        record.clip=(3u<<16)|21;record.firstUpdate=(k==17||k==19||k==20);
        record.origin[0]=12;record.origin[1]=20;record.origin[2]=30;
        GscScriptPlayback*p=&target->playback;
        assert(!p->recordLive&&!G_Cod1ScriptRecordVisit(world));
        p->space.definition=11;p->space.index=3;p->cursor=90;p->clip=record.clip;p->recordLive=1;
        frameOk=0;stamp=301;
        if(k==1)stamp=0;
        if(k==2)p->pending=1;
        if(k==3)record.clip++;
        if(k==4)record.mode=1;
        if(k==5){target->tree.topology=0;world->s.modelindex=0;world->model=NULL;}
        memcpy(p->record,&record,sizeof(record));
        trMessages=trSite=trStatus=trReason=0;
        recordEnabled=k;int rc=G_Cod1ScriptRecordVisit(world);
        if(trSite!=sites[k]||trReason!=reasons[k]||rc!=(k<20?-1:1))
            printf("record case=%d observed=%d/%d/%d rc=%d\n",k,trSite,trReason,trStatus,rc);
        assert(!recordVisiting&&trSite==sites[k]&&trReason==reasons[k]);
        if(k<20){
            assert(rc==-1&&trMessages==1&&links==(k==18));failures++;
            if(k==6||k==19)assert(trStatus==COD1_DOBJ_STALE);
            if(k<=5)assert(trStatus==-1);
        }else{
            assert(rc==1&&!trMessages&&links==1&&world->s.pos.trType==TR_INTERPOLATE);
            assert(world->r.currentOrigin[0]==13&&world->r.currentOrigin[1]==20&&world->r.currentOrigin[2]==30);
            assert(p->cursor==90+(k==20)&&p->recordLive);
            if(k==20){
                assert(!p->clip&&G_Cod1ScriptRecordVisit(world)==1&&!p->recordLive&&links==2);
                assert(!G_Cod1ScriptRecordVisit(world));
            }else assert(p->clip==record.clip);
            passed++;
        }
        recordEnabled=0;
    }
    assert(trSamples==16&&trStops==2&&passed==2&&failures==19);
    printf("record samples=%d stops=%d success=%u denied=%u terminal=1\n",trSamples,trStops,passed,failures);
    stamp=0;
}
