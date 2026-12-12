/* One bit per allocated tree with a clock. Membership outlives STOP.
 * Read the next word afresh after a callback, including on the same slot. */
static uint32_t scriptPlaying[(MAX_GENTITIES+31)/32];
static void ScriptPlayingSet(unsigned slot,int enabled){
    uint32_t mask=1u<<(slot&31);
    if(enabled)scriptPlaying[slot>>5]|=mask;
    else scriptPlaying[slot>>5]&=~mask;
}
int G_Cod1ScriptPlayingSet(const GscEntityRef *ref,GscTreeModel *model) {
    if(!G_Cod1ScriptTreeCurrent(ref,model))return 0;
    ScriptPlayingSet(ref->slot,scriptModelThreads[ref->slot].playback.cursor!=0);
    return 1;
}
/* Returns one slot, zero at the end or -1 on a stale membership. */
int G_Cod1ScriptPlayingNext(unsigned first,GscEntityRef *out){
    unsigned i;
    if(!out || level.num_entities<0 || level.num_entities>MAX_GENTITIES)return -1;
    for(i=first;i<(unsigned)level.num_entities;){
        unsigned bit=i&31;
        uint32_t word=scriptPlaying[i>>5]>>bit;
        ScriptModelThreadOwner *r;
        if(!word){i+=32-bit;continue;}
        while(!(word&1)){++i;word>>=1;}
        if(i>=(unsigned)level.num_entities)break;
        r=scriptModelThreads+i;
        if(!r->playback.cursor || r->owner.slot!=i || !G_Cod1ScriptTreeCurrent(&r->owner,&r->tree))return -1;
        if(r->tree.topology){*out=r->owner;return 1;}
        ++i;
    }
    return 0;
}
GscTreeModel *G_Cod1ScriptTreePlaying(const GscEntityRef *ref){
    ScriptModelThreadOwner *r;
    if(!ref || ref->slot>=MAX_GENTITIES)return NULL;
    r=scriptModelThreads+ref->slot;
    return r->playback.cursor && r->tree.topology && G_Cod1ScriptTreeCurrent(ref,&r->tree)?&r->tree:NULL;
}
