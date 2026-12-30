/* Read one normal record's current leaf. No new clock, tree copy, note
 * cursor, token or pose bank. CDPA_Find has checked allocation and space.
 * activeClip proves this leaf was allocated by an accepted command. A new
 * definition with an old GAME record requires separate slot evidence. */
static int CDPA_Sample(const cdTree_t *tree,const cod1PlayRequest_t *q,
                       cod1PlayResult_t *out) {
    const cdAssets_t *a=tree->assets;
    const cdPlayback_t *p=tree->playback;
    unsigned leaf=q->clip&65535;
    const c1atl14Node_t *n;
    c1arc14Node_t node={0};
    c1arc14Result_t root;
    cod1PlaySample_t sample={0};
    if (!a || a->epoch!=q->key.epoch ||
        memcmp(&a->space,&q->space,sizeof(q->space)) ||
        !leaf || leaf>=a->space.nodes || a->def[leaf].children || !a->clips[leaf])return 0;
    if (!p) {
        /* No slots exist on this replacement. A retained clip is proof
         * from the displaced owner, never inferred from zero weights. */
        if (q->cursor || tree->inheritedClip!=q->clip) return 0;
        sample.clip=q->clip;
        sample.q[1]=1;
        memcpy(out->record,&sample,sizeof(sample));
        return 1;
    }
    if (!p->cursor || p->pending || p->activeClip!=q->clip ||
        q->clip>>16!=a->space.index ||
        ((!p->stepped || p->time!=q->gameTime) &&
         (p->startTime!=q->gameTime || (p->prepared && p->prepareTime==q->gameTime))))return 0;
    sample.present=1;
    n=p->state.nodes+leaf;
    if (n->cycle>65535 || n->oldCycle>65535 || !(n->goalWeight>0))return 0;
    node.ordinal=leaf;node.parent=-1;node.runtime_present=1;
    node.phase=n->phase;node.goalWeight=n->goalWeight;node.currentWeight=n->currentWeight;
    if (!C1ARC14_Current(a->clips+leaf,1,&node,1,0,&root))return 0;
    sample.clip=q->clip;
    memcpy(sample.q,root.q2,sizeof(sample.q));
    memcpy(sample.translation,root.translation,sizeof(sample.translation));
    sample.phase=n->phase;sample.oldPhase=n->oldPhase;
    sample.cycle=(uint16_t)n->cycle;sample.oldCycle=(uint16_t)n->oldCycle;
    memcpy(out->record,&sample,sizeof(sample));
    return 1;
}
