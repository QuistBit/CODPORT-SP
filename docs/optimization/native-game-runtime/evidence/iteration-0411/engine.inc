static unsigned drops,resets,unlinks;
static int counted(int *);
void beginOwner(void){
    assert(currentVM==&otherVM);
    currentVM=gvm;resets=0;primaryVM.systemCall=counted;
}
void resumeOwner(void){assert(currentVM==&otherVM);currentVM=gvm;}
void endOwner(void){assert(currentVM==gvm);currentVM=&otherVM;}
static int counted(int *args){
    if(args[0]==G_COD1_DOBJ_FREE){
        assert(!SV_GentityNum(slot)->r.linked);
        ++drops;
    }
    if(args[0]==G_COD1_DOBJ_SCENE_RESET)++resets;
    if(args[0]==G_UNLINKENTITY)++unlinks;
    return pairedDispatch(args);
}
void lifecycle(int mode){
    cdTreeSlot_t *s=cdTrees+slot;
    cod1DObjFree_t old={0};
    cod1DObjInstance_t *m;
    drops=unlinks=0;assert(currentVM==&otherVM);
    before=svDObjWorkGeneration;
    assert(VM_Call(gvm,GAME_OPEN_FRAME,17000)==1);
    assert(execute(GAME_RUN_FRAME_SLICE,17000,1)==COD1_FRAME_MORE);
    original=s->owner;m=s->server.model;
    assert(original&&m&&s->server.tree==original&&s->script&&!s->client.tree);
    old.version=1;old.bytes=sizeof(old);old.key=m->key;
    assert(execute(GAME_RUN_FRAME_SLICE,17000,1)==COD1_FRAME_TAIL);
    assert(execute(GAME_RUN_FRAME,17000,0)==COD1_FRAME_DONE);
    assert(s->client.tree==original&&s->client.model==m&&m->references==2);
    if(mode==3)return;
    assert(VM_Call(gvm,GAME_OPEN_FRAME,17050)==1);
    assert(execute(GAME_RUN_FRAME_SLICE,17050,1)==COD1_FRAME_TAIL);
    assert(s->client.tree==original&&s->client.model==m);
    if(!mode){
        assert(s->script&&s->server.tree==s->owner&&s->owner!=original&&s->server.model!=m);
        assert(s->owner->key.generation==old.key.generation+1&&cdRetired==original&&m->references==1);
        assert(SV_Cod1DObjFree(&old)==COD1_DOBJ_STALE);
    }else if(mode==1){
        assert(!!s->owner==!!s->script);
        printf("veto drops=%u server=%d client=1\n",drops,!!s->owner);
#ifdef CHECK_COMMIT
        assert(!drops && s->owner==original && s->server.model==m && m->references==2);
#endif
    }else assert(drops==1&&!s->owner&&!s->script&&cdRetired==original);
    assert(execute(GAME_RUN_FRAME,17050,0)==COD1_FRAME_DONE&&!cdRetired);
    if(!mode){
        assert(s->client.tree==s->owner&&s->client.model==s->server.model);
        assert(execute(GAME_RUN_FRAME,17100,0)==COD1_FRAME_DONE);
        assert(drops==2&&unlinks==2);
    }
    if(mode!=1)assert(!s->client.model&&!s->client.tree&&!s->owner&&!s->script&&!cdScriptCount&&!cdRetired&&made==gone);
}
void closed(int mode){
    cdTreeSlot_t *s=cdTrees+slot;
    #ifdef CHECK_COMMIT
    assert(resets==1);
#endif
    assert(!s->script&&!s->owner&&!s->client.tree&&!s->server.tree&&!s->revision&&
        !cdChangedCount&&!cdRetired&&!cod1DObjInstances[slot]&&!cod1DObjEpoch&&!cdScriptCount&&made==gone);
    printf("physical=%llu links=%u unlinks=%u drops=%u resets=%u alloc=%d free=%d\n",
        svDObjWorkGeneration-before,links,unlinks,drops,resets,made,gone);
}
