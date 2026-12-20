/* A normal record belongs to the allocation. If a valid leaf at its
 * low index survives definition replacement, the old tree's slots do
 * not survive with it. Capture the layout before consuming the lease. */
static int GscPlaybackLayout(const GscSession *,const GscEntityTreeRequest *,
    GscEntityTreeCurrent,void *,int,unsigned,cod1PlayLayout_t *);

static int GscReplaceRecordTree(GscTreeModel *m,const GscSession *s,
    const GscEntityTreeRequest *q,GscEntityTreeCurrent current,void *ctx,
    int time,int frame,const GscTreeModel *seal,GscScriptPlayback *p) {
    cod1PlayLayout_t layout={0};
    uint64_t work=0;
    cod1PlayRequest_t load={0};
    cod1PlayResult_t result={0};
    GscTreeModel after;
    uint32_t clip=p->clip;
    uint64_t cursor=p->cursor;
    if (!seal->topology || !p->recordLive ||
        !GscPlaybackLayout(s,q,current,ctx,time,clip&65535,&layout) ||
        !GscTreeModelCurrent(m,seal,NULL,s,q,current,ctx,time,frame,0) ||
        p!=G_Cod1ScriptPlayback(&q->entity,m) || p->clip!=clip || p->cursor!=cursor)return 0;
    if (!GscTreeModelSelect(m,NULL,s,q,current,ctx,&work) || !work ||
        m->revision<=seal->revision || memcmp(&m->key,&seal->key,sizeof(m->key)))return 0;
    after=*m;
    if (!GscTreeModelCurrent(m,&after,NULL,s,q,current,ctx,time,frame,0) ||
        p!=G_Cod1ScriptPlayback(&q->entity,m) || p->cursor || p->clip!=clip ||
        !p->recordLive || p->pending)return 0;
    load.version=COD1_PLAYBACK_VERSION;load.bytes=sizeof(load);load.operation=COD1_PLAY_LOAD;
    load.key=after.key;load.revision=after.revision;load.topology=after.topology;
    load.gameTime=time;load.space=p->space;load.clip=clip;
    return trap_Cod1DObjPlayback(&load,&layout,&result,NULL)==COD1_DOBJ_OK &&
        result.version==load.version && result.bytes==sizeof(result) &&
        result.frame==work && !result.cursor &&
        GscTreeModelCurrent(m,&after,NULL,s,q,current,ctx,time,frame,0) &&
        p==G_Cod1ScriptPlayback(&q->entity,m) && p->clip==clip && p->recordLive &&
        !p->cursor && !p->pending && !memcmp(&load.space,&p->space,sizeof(load.space));
}

static int GscTreeModelApply(GscTreeModel *m,GscVehicleRow *row,const GscSession *s,
    const GscEntityTreeRequest *q,GscEntityTreeCurrent current,void *ctx) {
    if (!row && m && s && q && current && ctx && q->definition_identity) {
        GscScriptPlayback *play=G_Cod1ScriptPlayback(&q->entity,m);
        if (!play)return 0;
        if (play->clip && play->space.definition!=q->definition_identity) {
            GscTreeModel seal=*m;
            return GscReplaceRecordTree(m,s,q,current,ctx,level.time,level.framenum,&seal,play);
        }
    }
    return GscTreeModelSelect(m,row,s,q,current,ctx,NULL);
}
