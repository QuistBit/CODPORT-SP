/* No file or VM calls after resource admission. Local working state is
 * disposable until the whole operation, including event extraction, fits. */
static int CDPA_Command(cdTree_t *tree,const cod1PlayRequest_t *q,cdScriptSpace_t *space,
                        cod1PlayResult_t *result) {
    cdAssets_t *a=tree->assets;
    cdScriptNodes_t state;
    CDPEntityCatalog c={a->def,q->space.nodes,q->space.index,a->clips,a->meta};
    CDPEntityScripted op={0};
    CDPNormalStart start={0};
    int begin=q->operation==COD1_PLAY_START;
    CDP_Read(tree,&state);
    memcpy(op.nodes,state.nodes,sizeof(state.nodes));
    memcpy(op.flags,state.flags,sizeof(state.flags));
    if (begin) {
        start.clip=q->clip;start.root=q->root;
        start.token=CDP_Token(tree,q->notify);
        memcpy(start.origin,q->origin,12);memcpy(start.angles,q->angles,12);
        memcpy(start.current,q->current,12);memcpy(start.facing,q->facing,12);
        if (!CDPNormalConstruct(&c,&op,&start)) return 0;
    } else {
        if (!tree->playback || !q->clip || q->clip!=tree->playback->activeClip) return 0;
        op.present=1;op.record.clip=q->clip;
        if (!CDPNormalStop(&c,&op)) return 0;
    }
    memcpy(state.nodes,op.nodes,sizeof(state.nodes));
    memcpy(state.flags,op.flags,sizeof(state.flags));
    if (!CDP_Commit(tree,space,&state,start.token,begin?q->notify:NULL)) return 0;
    tree->playback->activeClip=begin?q->clip:0;
    if (begin) memcpy(result->record,&op.record,sizeof(op.record));
    return 1;
}

static int CDPA_Clock(cdTree_t *tree,const cod1PlayRequest_t *q,cdScriptSpace_t *space,
                      cod1PlayResult_t *result,cod1PlayBatch_t *batch) {
    cdPlayback_t *p=tree->playback;
    cdAssets_t *a=tree->assets;
    cdScriptNodes_t stage;
    c1agc14Step_t out;
    unsigned i;
    if (!p || !batch) return 0;
    CDP_Read(tree,&stage);
    if (q->operation==COD1_PLAY_STEP) {
        if (p->pending || (p->stepped && q->gameTime<=p->time)) return 0;
        for (i=0;i<tree->nodes;++i) {
            stage.nodes[i].oldPhase=stage.nodes[i].phase;
            stage.nodes[i].oldCycle=stage.nodes[i].cycle;
            if (!C1ATL14_AdvanceWeight(stage.nodes+i,.05f)) return 0;
        }
    } else if (!p->pending || q->gameTime!=p->time) return 0;
    if (!C1AGC14_AdvanceDisposable(a->def,stage.nodes,stage.flags,&a->topology,
            a->meta,a->hz,.05f,1,1,&out) || out.count>COD1_PLAYBACK_EVENTS) return 0;
    for (i=0;i<out.count;++i) {
        const c1agc14Event_t *e=&out.event[i];
        if (e->node>=tree->nodes || !e->notify || e->notify>tree->nodes ||
            !p->names[e->notify-1] || stage.flags[e->node].token!=e->notify) return 0;
        if (e->leaf && (e->leaf>=tree->nodes || !e->payload || !a->meta[e->leaf] ||
            e->payload>a->meta[e->leaf]->count)) return 0;
    }
    if (!CDP_Commit(tree,space,&stage,0,NULL)) return 0;
    p->pending=out.resume;p->time=q->gameTime;p->stepped=1;
    result->used=out.usedDt;result->count=out.count;result->resume=out.resume;
    for (i=0;i<out.count;++i) {
        const c1agc14Event_t *e=&out.event[i];
        cod1PlayEvent_t *item=batch->events+i;
        item->node=e->node;
        strcpy(item->name,p->names[e->notify-1]);
        strcpy(item->payload,e->leaf?a->meta[e->leaf]->payload[e->payload-1]:"end");
    }
    return 1;
}

int SV_Cod1DObjPlayback(const cod1PlayRequest_t *input,const cod1PlayLayout_t *layout,
                        cod1PlayResult_t *out,cod1PlayBatch_t *batch) {
    cod1PlayRequest_t q;
    cod1PlayResult_t result={0};
    cdScriptSpace_t space;
    cdTree_t *tree;
    int ok;
    if (cdPlayBusy) return COD1_DOBJ_UNAVAILABLE;
    if (!input || !out || CD_ExportOverlap(input,sizeof(*input),out,sizeof(*out)) ||
        CD_ExportOverlap(layout,sizeof(*layout),out,sizeof(*out)) ||
        CD_ExportOverlap(input,sizeof(*input),batch,sizeof(*batch)) ||
        CD_ExportOverlap(batch,sizeof(*batch),out,sizeof(*out))) return COD1_DOBJ_INVALID;
    q=*input;
    if (q.version!=COD1_PLAYBACK_VERSION || q.bytes!=sizeof(q) || q.gameTime<0 ||
        q.operation<COD1_PLAY_LOAD || q.operation>COD1_PLAY_RESUME ||
        !!layout!=(q.operation==COD1_PLAY_LOAD) || !!batch!=(q.operation>=COD1_PLAY_STEP))
        return COD1_DOBJ_INVALID;
    tree=CDPA_Find(&q,&space);
    if (!tree) return COD1_DOBJ_STALE;
    result.frame=SV_Cod1DObjFrameWorkCurrent().generation;
    result.version=q.version;result.bytes=sizeof(result);result.cursor=q.cursor;
    if (q.operation==COD1_PLAY_LOAD) {
        cdPlayBusy=1;
        ok=CDPA_Load(tree,&q,layout,result.frame);
        cdPlayBusy=0;
        if (!ok) return COD1_DOBJ_UNAVAILABLE;
    } else {
        if (!tree->assets || memcmp(&tree->assets->space,&q.space,sizeof(q.space))) return COD1_DOBJ_STALE;
        if (cdPlaySerial==UINT64_MAX) return COD1_DOBJ_OVERFLOW;
        ok=batch ? CDPA_Clock(tree,&q,&space,&result,batch) : CDPA_Command(tree,&q,&space,&result);
        if (!ok) return COD1_DOBJ_INVALID;
        result.cursor=tree->playback->cursor=++cdPlaySerial;
    }
    *out=result;
    return COD1_DOBJ_OK;
}
