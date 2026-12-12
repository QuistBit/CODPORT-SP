static unsigned prepares,advances;
static FILE *recording;
static unsigned take;
static void capture(const cdScriptNodes_t *stage,int now,int prepare,const cod1PlayResult_t out,const cod1PlayBatch_t *batch){
    const cod1PlayEvent_t *e=batch->events;
    unsigned i;
    unsigned header[6]={(unsigned)(now-17000)/50,!prepare,out.resume,0,out.count?42:0,
        out.count?(!strcmp(e->payload,"detach player")?63:64):0};
    memcpy(header+3,&out.used,4);
    assert(fwrite(header,1,24,recording)==24);
    for(i=0;i<3;i+=2){
        const c1atl14Node_t *n=stage->nodes+i;
        uint16_t token=stage->flags[i].token?42:0;
        uint16_t cycles[2]={(uint16_t)n->cycle,(uint16_t)n->oldCycle};
        assert(fwrite(&token,1,2,recording)==2);
        assert(fwrite(&stage->flags[i].cursor,1,2,recording)==2);
        assert(fwrite(&n->phase,1,8,recording)==8);
        assert(fwrite(cycles,1,4,recording)==4);
        assert(fwrite(&n->remaining,1,16,recording)==16);
    }
}
static int modeNow;
static unsigned loads,starts,stops,controls;
static int playback(int *args){
    cod1PlayRequest_t *in=(cod1PlayRequest_t *)args[1],bad=*in;
    const cod1PlayLayout_t *layout=(const cod1PlayLayout_t *)args[2];
    cod1PlayResult_t *out=(cod1PlayResult_t *)args[3],tmp={0};
    cod1PlayBatch_t *batch=(cod1PlayBatch_t *)args[4];
    int op=in->operation;
    cdTreeSlot_t *s=cdTrees+slot;
    int status;
    if(op==COD1_PLAY_LOAD){
        cod1PlayLayout_t denied=*layout;
        int n=reads;
        ++loads;
        assert(in->space.nodes==3&&!in->cursor);
        assert(SV_Cod1DObjPlayback(in,layout,(cod1PlayResult_t*)in,NULL)==COD1_DOBJ_INVALID);
        --bad.bytes;
        assert(SV_Cod1DObjPlayback(&bad,layout,&tmp,NULL)==COD1_DOBJ_INVALID);
        strcpy(denied.row[1].name,"../bad");
        assert(SV_Cod1DObjPlayback(in,&denied,&tmp,NULL)==COD1_DOBJ_UNAVAILABLE);
        assert(n==reads&&!s->owner->assets&&!s->owner->playback);
        controls+=3;
        if(modeNow>=8)interruptLoad=1;
    }
    status=pairedDispatch(args);
    if(modeNow==8){
        assert(op==COD1_PLAY_LOAD&&status!=COD1_DOBJ_OK&&!s->owner);
        return status;
    }
    assert(status==COD1_DOBJ_OK);
    if(op==COD1_PLAY_LOAD){
        int n=reads;
        assert(s->owner->assets&&!s->owner->playback&&cdAssetList->refs==1);
        assert(SV_Cod1DObjPlayback(in,layout,&tmp,NULL)==COD1_DOBJ_OK&&n==reads);
        ++controls;
        return status;
    }
    assert(s->owner->playback&&s->owner->playback->cursor==out->cursor&&out->cursor>in->cursor);
    assert(SV_Cod1DObjPlayback(in,NULL,&tmp,batch)==COD1_DOBJ_STALE);
    ++controls;
    if(op==COD1_PLAY_START)++starts;
    if(op==COD1_PLAY_STOP)++stops;
    if(batch){
        prepares+=(op==COD1_PLAY_STEP);
        ++advances;
        bad.cursor=out->cursor;
        bad.operation=COD1_PLAY_STEP;
        assert(SV_Cod1DObjPlayback(&bad,NULL,&tmp,batch)==COD1_DOBJ_INVALID);
        bad.operation=COD1_PLAY_RESUME;
        ++bad.space.runtime;
        assert(SV_Cod1DObjPlayback(&bad,NULL,&tmp,batch)==COD1_DOBJ_STALE);
        controls+=2;
        if(recording)capture(&s->owner->playback->state,in->gameTime,op==COD1_PLAY_STEP,*out,batch);
    }
    return status;
}
