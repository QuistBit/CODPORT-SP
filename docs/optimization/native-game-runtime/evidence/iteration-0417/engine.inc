static int modeNow;
static unsigned loads,starts,stops,controls,late;
static int playback(int *args){
    cod1PlayRequest_t *in=(cod1PlayRequest_t *)args[1],bad=*in;
    const cod1PlayLayout_t *layout=(const cod1PlayLayout_t *)args[2];
    cod1PlayResult_t *out=(cod1PlayResult_t *)args[3],tmp={0};
    cod1PlayBatch_t *batch=(cod1PlayBatch_t *)args[4];
    int op=in->operation;
    unsigned k=in->key.slot;
    cdTreeSlot_t *s=cdTrees+k;
    int n=reads,status;
    assert(k==144||k==145);
    if(op==COD1_PLAY_LOAD){
        ++loads;
        --bad.version;
        assert(SV_Cod1DObjPlayback(&bad,layout,&tmp,NULL)==COD1_DOBJ_INVALID);
        ++controls;
    }
    status=pairedDispatch(args);
    assert(status==COD1_DOBJ_OK);
    if(op==COD1_PLAY_LOAD){
        assert(s->owner->assets);
        if(k==145){
            assert(cdAssetList->refs==2&&s[-1].owner->assets==s->owner->assets&&reads==n);
        }else if(loads>1)assert(reads==n&&cdAssetList->refs==1);
        return status;
    }
    assert(s->owner->playback&&s->owner->playback->cursor==out->cursor&&out->cursor>in->cursor);
    assert(SV_Cod1DObjPlayback(in,NULL,&tmp,batch)==COD1_DOBJ_STALE);
    ++controls;
    if(op==COD1_PLAY_START)++starts;
    if(op==COD1_PLAY_STOP)++stops;
    if(op==COD1_PLAY_PREPARE){
        ++prepares;
        bad.cursor=out->cursor;
        assert(SV_Cod1DObjPlayback(&bad,NULL,&tmp,NULL)==COD1_DOBJ_INVALID);
        ++controls;
    }
    if(batch){
        cdPlayback_t *p=s->owner->playback;
        ++advances;
        if(!p->prepared){
            assert(modeNow==5&&k==145&&op==COD1_PLAY_STEP&&in->gameTime==21950);
            ++late;
        }else assert(p->prepareTime==in->gameTime);
        if(modeNow==4||modeNow==6){
            int tick=(in->gameTime-17000)/50;
            assert(prepares==(unsigned)tick*2);
        }
        bad.cursor=out->cursor;
        bad.operation=COD1_PLAY_STEP;
        assert(SV_Cod1DObjPlayback(&bad,NULL,&tmp,batch)==COD1_DOBJ_INVALID);
        bad.operation=COD1_PLAY_RESUME;
        ++bad.space.runtime;
        assert(SV_Cod1DObjPlayback(&bad,NULL,&tmp,batch)==COD1_DOBJ_STALE);
        controls+=2;
        if(recording)capture(&p->state,in->gameTime,op==COD1_PLAY_STEP,*out,batch);
    }
    return status;
}
void lifecycle(int mode){
    cdTreeSlot_t *s=cdTrees+slot;
    unsigned i;
    const unsigned prep[]={99,134,99,134,198,99,198,99};
    const unsigned step[]={99,136,100,136,199,100,198,100};
    modeNow=mode;loads=starts=stops=controls=late=0;
    assert(!cdAssetList);
    if(mode==1||mode==3){
        char file[64];sprintf(file,"trajectory%u.bin",take++);
        recording=fopen(file,"wb");assert(recording);
    }
    drops=unlinks=prepares=advances=0;
    before=svDObjWorkGeneration;
    assert(VM_Call(gvm,GAME_OPEN_FRAME,17000)==1);
    assert(execute(GAME_RUN_FRAME_SLICE,17000,1)==COD1_FRAME_MORE);
    assert(s->owner&&s->owner->playback&&!s->client.tree);
    assert(execute(GAME_RUN_FRAME_SLICE,17000,1)==COD1_FRAME_TAIL);
    assert(execute(GAME_RUN_FRAME,17000,0)==COD1_FRAME_DONE);
    assert(s->client.tree==s->owner&&s->owner->playback->names[0]);
    for(i=1;i<=(mode==1||mode==3?134:99);++i){
        int now=17000+i*50;
        if(i==99){
            assert(VM_Call(gvm,GAME_OPEN_FRAME,now)==1);
            if(mode<4){
                assert(execute(GAME_RUN_FRAME_SLICE,now,1)==COD1_FRAME_MORE);
                assert(prepares==99&&advances==98);
                assert(execute(GAME_RUN_FRAME_SLICE,now,1)==COD1_FRAME_MORE);
                assert(prepares==99&&advances==99);
            }
            assert(execute(GAME_RUN_FRAME_SLICE,now,1)==COD1_FRAME_TAIL);
            if(mode==0||mode==4||mode==5){
                assert(!s->owner&&s->client.tree==cdRetired&&cdRetired);
                assert(!strcmp(cdRetired->playback->names[0],"scriptedanimdone"));
            }else if(mode==2)assert(s->owner&&!s->owner->playback->names[0]);
            if(mode==3){
                assert(s->owner&&s->owner==s->client.tree&&s->owner==s->server.tree);
                assert(s->server.bank!=s->client.bank&&s->server.model!=s->client.model);
                assert(!strcmp(s->owner->playback->names[0],"scriptedanimdone"));
            }
            if(mode>=4&&mode<=6)assert(cdAssetList&&cdAssetList->refs==2);
        }
        assert(execute(GAME_RUN_FRAME,now,0)==COD1_FRAME_DONE);
    }
    if(recording){assert(!fclose(recording));recording=NULL;}
    printf("calls load=%u start=%u stop=%u controls=%u late=%u\n",loads,starts,stops,controls,late);
    printf("clock prepare=%u step=%u\n",prepares,advances);
    assert(loads==1+(mode>=4)&&starts==loads&&stops==(mode==2)&&late==(mode==5));
    assert(prepares==prep[mode]&&advances==step[mode]);
    if(mode==0){
        assert(!s->owner&&!s->client.tree&&!cdRetired&&drops==1);
        assert(!s->script&&!s->client.model&&s[1].script&&s[1].client.model);
    }
    if(mode>=4&&mode<=6){
        assert(cdAssetList&&cdAssetList->refs==1&&!cdRetired);
        assert((mode==6? s:s+1)->owner->assets==cdAssetList);
    }
    assert(execute(GAME_RUN_FRAME,17000+i*50,0)==COD1_FRAME_DONE);
    assert(!s->script&&!cdRetired&&!s->owner&&!s->client.model&&made==gone&&!cdAssetList);
}
