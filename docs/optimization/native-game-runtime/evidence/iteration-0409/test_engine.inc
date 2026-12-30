static unsigned requests,builds,drops;
static int counted(int *args){
    if(args[0]==G_COD1_DOBJ_TREE)++requests;
    if(args[0]==G_COD1_DOBJ_BUILD)++builds;
    if(args[0]==G_COD1_DOBJ_FREE)++drops;
    return pairedDispatch(args);
}
void vehicleEngine(int mode){
    cdTreeSlot_t *s=cdTrees+slot;
    cod1DObjFree_t old={0};
    cod1DObjInstance_t *model;
    uint64_t serial;
    unsigned n;
    requests=builds=drops=0;
    primaryVM.systemCall=counted;
    before=svDObjWorkGeneration;
    if(mode==1){
        assert(VM_Call(gvm,GAME_OPEN_FRAME,17000)==1);
        assert(execute(GAME_RUN_FRAME_SLICE,17000,1)==COD1_FRAME_MORE);
        original=s->owner;model=cod1DObjInstances[slot];
        assert(original&&original->nodes==2&&model&&!s->script&&!s->client.tree&&requests==1);
        serial=model->serial;
        old.version=1;old.bytes=sizeof(old);old.key=model->key;
        assert(execute(GAME_RUN_FRAME_SLICE,17000,1)==COD1_FRAME_TAIL&&!s->client.tree);
        assert(execute(GAME_RUN_FRAME,17000,0)==COD1_FRAME_DONE);
        assert(s->client.tree==original&&s->client.model==model&&model->references==2);
        for(n=1;n<=4;n++){
            unsigned now=17000+n*50;
            cdTree_t *last=s->client.tree;
            uint64_t prior=s->revision;
            assert(VM_Call(gvm,GAME_OPEN_FRAME,now)==1);
            assert(execute(GAME_RUN_FRAME_SLICE,now,1)==COD1_FRAME_TAIL);
            assert(last&&s->client.tree==last&&s->client.model==model&&cdRetired==last&&!s->script);
            if(n<=2){
                assert(s->owner&&s->owner->nodes==2&&s->owner->definition!=last->definition);
                assert(s->server.model==model&&model->serial==serial&&s->revision>prior);
                assert(requests==(n==1?3:6));
            }
            if(n==3){
                assert(s->owner&&s->server.model!=model&&model->references==1);
                assert(s->server.model==cod1DObjInstances[slot]&&s->server.model->serial!=serial);
                assert(s->owner->key.generation==old.key.generation+1&&s->owner->key.lease!=old.key.lease);
                assert(SV_Cod1DObjFree(&old)==COD1_DOBJ_STALE);
            }
            if(n==4)assert(!s->owner&&!s->server.tree&&!s->server.model&&!cod1DObjInstances[slot]);
            assert(execute(GAME_RUN_FRAME,now,0)==COD1_FRAME_DONE);
            assert(!cdRetired&&s->owner==s->client.tree&&s->client.model==cod1DObjInstances[slot]);
            model=s->client.model;
        }
        assert(requests==7&&links==2&&builds==2&&drops==2);
    }else{
        assert(execute(GAME_RUN_FRAME,17000,0)==COD1_FRAME_DONE);
        assert(requests==(mode==4)&&links==1&&builds==1&&drops==1);
    }
    assert(!s->script&&!s->owner&&!s->client.tree&&!s->server.tree&&!s->revision&&!cdChangedCount&&
           !cdRetired&&!cod1DObjInstances[slot]&&!cod1DObjEpoch&&made==gone);
    printf("physical=%llu builds=%u requests=%u drops=%u alloc=%d free=%d\n",
        svDObjWorkGeneration-before,builds,requests,drops,made,gone);
}
