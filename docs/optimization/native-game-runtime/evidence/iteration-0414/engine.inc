static unsigned requests;
extern void changedFrame(void);
static int counted(int *args){
    if(args[0]==G_GET_CONFIGSTRING&&modeNow==8)changedFrame();
    if(args[0]==G_COD1_DOBJ_SCRIPT_MODEL)++requests;
    if(args[0]==G_COD1_DOBJ_FREE){
        assert(!SV_GentityNum(slot)->r.linked);
        ++drops;
    }
    if(args[0]==G_COD1_DOBJ_SCENE_RESET)++resets;
    if(args[0]==G_UNLINKENTITY)++unlinks;
    return pairedDispatch(args);
}
static uint64_t firstTopology,firstLease;
static int beforeReads;
static void checkSecond(int mode){
    cdTreeSlot_t *s=cdTrees+slot;
    if(mode==10){
        assert(!interruptLoad&&drops==1&&requests==2&&s->queued&&!s->script&&!s->server.model&&!s->owner);
        assert(!cod1DObjInstances[slot]&&s->client.model&&s->client.model->references==1);
        assert(s->client.model->serial==firstTopology);
        return;
    }
    assert(s->script&&s->queued&&cdChangedCount==1&&s->client.model);
    assert(s->client.model->serial==firstTopology&&s->client.model->key.lease==firstLease);
    assert(!!s->client.tree==(mode==7||mode==9));
    assert(s->server.model==cod1DObjInstances[slot]);
    if(mode==0){
        assert(!s->client.tree&&s->server.tree&&s->owner->nodes==3&&s->server.tree==s->owner);
        assert(s->server.model==s->client.model&&s->server.model->references==2);
        assert(reads==beforeReads&&requests==1);
    }else if(mode==9){
        assert(s->client.tree==cdRetired&&!s->owner&&!s->server.tree);
        assert(s->server.model==s->client.model&&s->server.model->references==2);
        assert(reads==beforeReads&&requests==2);
    }else if(mode==2){
        assert(!s->server.model&&!s->server.tree&&!s->owner&&!s->scriptIndex);
        assert(s->client.model->references==1&&requests==2);
    }else{
        assert(s->server.model&&s->server.model!=s->client.model&&s->scriptIndex==2);
        assert(s->server.model->serial!=firstTopology&&s->client.model->references==1);
        assert((s->server.model->key.lease!=firstLease)==(mode==3));
        assert(s->client.model->key.generation==1&&s->server.model->key.generation==1+(mode==3));
        assert(!!s->owner==(mode==7)&&s->server.tree==s->owner);
        if(mode==7)assert(s->client.tree==s->owner&&s->server.bank!=s->client.bank);
    }
    printf("17050 before-transfer mode=%d client=%llu server=%llu trees=%d/%d requests=%u\n",
        mode,firstTopology,s->server.model?s->server.model->serial:0,!!s->client.tree,!!s->server.tree,requests);
}
void lifecycle(int mode){
    cdTreeSlot_t *s=cdTrees+slot;
    cod1DObjInstance_t *m;
    drops=unlinks=requests=0;assert(currentVM==&otherVM);
    modeNow=mode;interruptLoad=mode==4;
    before=svDObjWorkGeneration;
    assert(VM_Call(gvm,GAME_OPEN_FRAME,17000)==1);
    assert(execute(GAME_RUN_FRAME_SLICE,17000,1)==COD1_FRAME_MORE);
    assert(!s->client.model&&!s->client.tree);
    if(mode==4||mode==5||mode==8){
        assert(!s->script&&!s->owner&&!s->server.model&&!cod1DObjInstances[slot]&&!cdChangedCount);
        assert(!interruptLoad&&made==gone&&links==1&&requests==(mode==4)&&drops==(mode==4));
    }else{
        m=s->server.model;
        assert(s->script&&m&&s->queued&&m==cod1DObjInstances[slot]&&m->references==1);
        assert(!!s->owner==(mode==7||mode==9)&&s->server.tree==s->owner);
        assert(links==2&&s->scriptIndex==1&&requests==1+(mode==7||mode==9));
        if(mode==0){
            ++s->scriptKey.lease;
            assert(!CDT_Transfer()&&!s->client.model&&s->queued);
            --s->scriptKey.lease;
        }
    }
    assert(execute(GAME_RUN_FRAME_SLICE,17000,1)==COD1_FRAME_TAIL);
    assert(!s->client.model);
    assert(execute(GAME_RUN_FRAME,17000,0)==COD1_FRAME_DONE);
    if(mode==4||mode==5||mode==8)return;
    assert(!s->queued&&s->client.model==m&&m->references==2&&s->client.tree==s->owner);
    firstLease=m->key.lease;firstTopology=m->serial;beforeReads=reads;
    printf("17000 mode=%d model=%llu tree=%d links=%u requests=%u\n",mode,m->serial,!!s->owner,links,requests);
    if(mode==6)return;
    interruptLoad=mode==10;
    assert(execute(GAME_RUN_FRAME,17050,0)==COD1_FRAME_DONE);
    assert(!s->queued&&s->client.model==s->server.model&&s->client.tree==s->server.tree);
    assert(!s->client.model||s->client.model->references==2);
    if(mode==10){assert(!s->client.model&&made==gone&&links==2);return;}
    assert(!cdRetired&&links==((mode==0||mode==9)?2:mode==3?4:3));
    assert(execute(GAME_RUN_FRAME,17100,0)==COD1_FRAME_DONE);
    assert(drops==1+(mode==3)&&unlinks==drops&&!s->owner&&!s->script&&!cdRetired&&made==gone);
    assert(!s->client.model&&!s->server.model);
}
