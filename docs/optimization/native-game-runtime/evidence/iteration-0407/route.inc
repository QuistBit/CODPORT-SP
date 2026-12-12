static int GscScriptModelTreeApply(unsigned nodes,const GscSession *s,
    const GscEntityTreeRequest *q,GscEntityTreeCurrent current,void *ctx) {
    GscTreeModel *m;
    if (!q || nodes>32 || (!!nodes != !!q->definition_identity) ||
        !G_Cod1ScriptFrameEntered() ||
        !gsc_session_entity_tree_physical(s,q,current,ctx,level.time,0) ||
        current(ctx,q)!=1 || !gsc_session_entity_tree_physical(s,q,current,ctx,level.time,0))
        return 0;
    m=G_Cod1ScriptTreeAcquire(&q->entity);
    return m && GscTreeModelApply(m,nodes,s,q,current,ctx);
}
