/* Caller owns the script action or entity update. This read does not
 * acquire a slot, load files or grant any script mutation authority. */
int G_Cod1ScriptTag(const GscEntityRef *ref,const GscTreeModel *model,
        const char *name,int expected,cod1ScriptTagResult_t *result) {
    cod1ScriptTagRequest_t in={0};
    cod1ScriptTagResult_t out;
    GscTreeModel seal;
    GscEntityRef owner;
    GscScriptPlayback *play;
    const gentity_t *entity;
    int frame=level.framenum;
    if (!ref || !model || !result || !name || !*name || expected< -1 || expected>=128 ||
        strlen(name)>=sizeof(in.name) || !G_Cod1ScriptFrameEntered() ||
        !(play=G_Cod1ScriptPlayback(ref,model)) || !model->topology ||
        ref->slot>=MAX_GENTITIES) return 0;
    seal=*model;owner=*ref;
    entity=g_entities+owner.slot;
    if (!entity->model || !entity->s.modelindex || strlen(entity->model)>=sizeof(in.model.path)) return 0;
    in.version=COD1_SCRIPT_TAG_API;in.bytes=sizeof(in);
    in.model.version=COD1_TREE_API;in.model.bytes=sizeof(in.model);
    in.model.gameTime=level.time;in.model.key=seal.key;
    in.model.topology=seal.topology;in.model.expected=seal.revision;
    in.model.modelIndex=entity->s.modelindex;
    strcpy(in.model.path,entity->model);
    in.cursor=play->cursor;in.space=play->space;in.expectedIndex=expected;
    strcpy(in.name,name);
    if (trap_Cod1DObjScriptTag(&in,&out)!=COD1_DOBJ_OK ||
        !G_Cod1ScriptFrameEntered() || level.time!=in.model.gameTime || level.framenum!=frame ||
        memcmp(&owner,ref,sizeof(owner)) || play!=G_Cod1ScriptPlayback(&owner,model) ||
        memcmp(model,&seal,sizeof(seal)) || play->cursor!=in.cursor ||
        memcmp(&play->space,&in.space,sizeof(in.space)) ||
        (unsigned)entity->s.modelindex!=in.model.modelIndex || !entity->model ||
        strcmp(entity->model,in.model.path) ||
        out.version!=in.version || out.bytes!=sizeof(out) || !out.frame ||
        out.topology!=seal.topology || out.revision!=seal.revision ||
        out.index<0 || out.index>=128 || out.hasMatrix!=(unsigned)(expected>=0) ||
        (expected>=0 && expected!=out.index)) return 0;
    *result=out;
    return 1;
}
