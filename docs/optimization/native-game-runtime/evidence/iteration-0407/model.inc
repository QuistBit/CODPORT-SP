/* Only a bound owner enters here. Registration failures are before the
 * native field prefix. A failed refresh after it cannot restore old fields. */
static int ScriptTreeSetModel(const GscEntityRef *input,const char *model) {
    GscEntityRef ref=*input;
    ScriptModelThreadOwner *r=scriptModelThreads+ref.slot;
    gentity_t *ent=g_entities+ref.slot;
    const char *path=NULL;
    int index=0,now=level.time,frame=level.framenum;
    uint64_t lease=r->tree.key.lease,revision=r->tree.revision;
    if (!model || !G_Cod1ScriptFrameEntered() || !G_Cod1ScriptTreeCurrent(&ref,&r->tree)) return 0;
    if (*model) {
        r->loading=1;
        index=G_Cod1ScriptModelResolve(model,&path);
        if (!r->loading || lease!=r->tree.key.lease) return 0;
        r->loading=0;
        if (index<=0 || index>=MAX_MODELS || !path || !G_Cod1ScriptFrameEntered() ||
            level.time!=now || level.framenum!=frame || r->tree.revision!=revision ||
            !G_Cod1ScriptTreeCurrent(&ref,&r->tree)) return 0;
    }
    ActorNativeStaticInvalidateSource(&ref);
    ent->model=(char*)path;
    ent->s.modelindex=index;
    if (!ScriptTreeRefresh(&ref,r)) return 0;
    revision=r->tree.revision;
    trap_LinkEntity(ent);
    return lease==r->tree.key.lease && revision==r->tree.revision &&
        level.time==now && level.framenum==frame && G_Cod1ScriptFrameEntered() &&
        G_Cod1ScriptTreeCurrent(&ref,&r->tree) && ent->r.linked &&
        ent->s.modelindex==index && ent->model==path;
}
