/* Selected namespace belongs to the allocation before LOAD. A failed
 * START does not undo a successful selection or create clock membership. */
static cod1PlaySpace_t GscTreeSpace(const GscEntityTreeRequest *q) {
    cod1PlaySpace_t key={0};
    if (q->definition_identity) {
        key.runtime=q->runtime_identity;key.program=q->program_identity;
        key.catalog=q->catalog_identity;key.index=q->tree_index;
        key.nodes=q->compiled_count;key.definition=q->definition_identity;
    }
    return key;
}
static int GscTreeCommit(GscTreeModel *model,const GscEntityTreeRequest *q,uint64_t revision) {
    GscScriptPlayback *play=G_Cod1ScriptPlayback(&q->entity,model);
    cod1PlaySpace_t selected=GscTreeSpace(q);
    if (!play) return 0;
    if (revision==model->revision)
        return !memcmp(&selected,&play->space,sizeof(selected));
    play->cursor=0;play->pending=0;
    if (!G_Cod1ScriptPlayingSet(&q->entity,model)) return 0;
    play->space=selected;
    model->revision=revision;
    return 1;
}
