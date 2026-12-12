/* Owner storage must survive current(). A generation change invalidates
 * the lease. Only a resident model may enter this path. The provider owns
 * the final compiled node count and must exclude external Actor trees. */
typedef struct {
    cod1SpatialActorKey_t key;
    uint64_t topology, revision;
} GscTreeModel;

static int GscTreeModelCurrent(const GscTreeModel *m,const GscTreeModel *seal,
    const GscSession *s,const GscEntityTreeRequest *q,GscEntityTreeCurrent current,
    void *ctx,int time,int frame,int claim){
    return G_Cod1ScriptFrameEntered() && level.time==time && level.framenum==frame &&
        !memcmp(m,seal,sizeof(*m)) && m->key.epoch==q->entity.epoch &&
        m->key.slot==q->entity.slot && m->key.generation==q->entity.generation &&
        m->key.lease && m->topology && G_Cod1EntitySameAllocation(&q->entity) &&
        gsc_session_entity_tree_physical(s,q,current,ctx,time,claim);
}

static int GscTreeModelApply(GscTreeModel *m,unsigned nodes,const GscSession *s,
    const GscEntityTreeRequest *q,GscEntityTreeCurrent current,void *ctx){
    cod1TreeSelect_t input={0};
    cod1TreeResult_t result={0};
    GscTreeModel seal;
    int time=level.time, frame=level.framenum;
    if(!m||!q||!s||!current||!ctx||nodes>32|| (!!nodes != !!q->definition_identity))return 0;
    seal=*m;
    if(!GscTreeModelCurrent(m,&seal,s,q,current,ctx,time,frame,0)||
       current(ctx,q)!=1||!GscTreeModelCurrent(m,&seal,s,q,current,ctx,time,frame,1))return 0;
    input.version=COD1_TREE_API;input.bytes=sizeof(input);input.key=seal.key;
    input.topology=seal.topology;input.expected=seal.revision;
    input.definition=q->definition_identity;input.nodes=nodes;input.gameTime=time;
    if(trap_Cod1DObjTree(&input,&result)!=COD1_DOBJ_OK)return 0;
    /* The paired syscall never calls GAME. Recheck without dispatching
     * another callback between engine commit and the model owner's write. */
    if(!GscTreeModelCurrent(m,&seal,s,q,current,ctx,time,frame,0)||
       result.version!=COD1_TREE_API||result.bytes!=sizeof(result)||!result.frame||
       (nodes&&!result.revision)||result.revision<seal.revision)return 0;
    m->revision=result.revision;
    return 1;
}
