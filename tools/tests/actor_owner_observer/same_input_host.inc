/* Diagnostic only. Both computations sit inside the GAME-thread commit fence. */
static struct {
    C1GARecord record;
    C1GANotifyState notify;
    c1atl14Node_t nodes[C1GA_COUNT];
    C1FaceFrame frame;
    int isBegin, resume, accepted;
} shadow;
static struct ShadowDelivery {
    cod1ActorFaceNote_t notes[C1ANC14_MAX_NOTES];
    unsigned count, cursor;
    uint64_t generation;
    int tick, resume;
} shadowDeliveries[COD1_ACTOR_CAPACITY];

static void ShadowPrepare(C1FaceFrameCall *c, const C1FaceFrame *proposed, int tick) {
    float dt;
    shadow.accepted = 0;
    shadow.isBegin = c->frame.frame != proposed->frame;
    shadow.resume = -1;
    shadow.frame = c->frame;
    shadow.record = *c->tree;  /* names and resource identities are read-only */
    memcpy(shadow.nodes, c->tree->nodes, sizeof(shadow.nodes));
    memcpy(&shadow.notify, c->tree->notify, sizeof(shadow.notify));
    shadow.record.nodes = shadow.nodes;
    shadow.record.notify = &shadow.notify;
    if (!ActorGenericDt(50, &dt)) return;
    if (!shadow.isBegin) {
        shadow.accepted = ShadowOldStep(c, &shadow.record, dt, &shadow.frame, &shadow.resume);
        return;
    }
    shadow.frame.open = 1;
    shadow.frame.done = 0;
    shadow.frame.tick = tick;
    shadow.frame.frame = proposed->frame;
    if (shadow.frame.scripted) shadow.frame.gameFrame = level.framenum;
    shadow.record.tick = tick;
    shadow.accepted = ShadowOldWeights(cod1GenericDefinitions, shadow.nodes, C1GA_COUNT, dt);
}

static void ShadowCheck(C1FaceFrameCall *c, const C1FaceFrame *next, const C1GARecord *owner) {
    const C1FaceFrame *ref = &shadow.frame;
    struct ShadowDelivery *delivery = shadowDeliveries + c->lease.actorIndex;
    unsigned i;
    int repeat = !shadow.isBegin && delivery->generation == next->frame && delivery->tick == next->tick;
    int partial = repeat && delivery->resume;
    if (!shadow.accepted || owner->tick != shadow.record.tick ||
        memcmp(shadow.nodes, owner->nodes, sizeof(shadow.nodes)) ||
        memcmp(&shadow.notify, owner->notify, sizeof(shadow.notify)) ||
        ref->count != next->count || ref->done != next->done || ref->open != next->open ||
        ref->tick != next->tick || ref->frame != next->frame || ref->gameFrame != next->gameFrame ||
        ref->nextNote != next->nextNote || ref->count > C1ANC14_MAX_NOTES ||
        memcmp(ref->notes, next->notes, ref->count * sizeof(ref->notes[0]))) {
        unsigned first = 0;
        while (first < C1GA_COUNT &&
               !memcmp(shadow.nodes+first, owner->nodes+first, sizeof(*owner->nodes)) &&
               !memcmp(shadow.notify.flags+first, owner->notify->flags+first, sizeof(*shadow.notify.flags))) first++;
        G_Error("[CLOCK_SHADOW_FAIL] owner=%u/%u tick=%d begin=%d accepted=%d node=%u oldCount=%u newCount=%u",
                c->owner.slot,c->owner.generation,next->tick,shadow.isBegin,shadow.accepted,first,ref->count,next->count);
        return;
    }
    if (!shadow.isBegin) {
        if (repeat && delivery->cursor != delivery->count) {
            G_Error("[CLOCK_SHADOW_FAIL] premature repeat owner=%u tick=%d", c->owner.slot,next->tick);
            return;
        }
        memcpy(delivery->notes, ref->notes, ref->count*sizeof(ref->notes[0]));
        delivery->count = ref->count;
        delivery->cursor = 0;
        delivery->generation = ref->frame;
        delivery->tick = ref->tick;
        delivery->resume = shadow.resume;
    }
    G_Printf("[CLOCK_SHADOW] owner=%u/%u tick=%d frame=%llu begin=%d repeat=%d partial=%d resume=%d notes=%u\n",
             c->owner.slot,c->owner.generation,next->tick,(unsigned long long)next->frame,
             shadow.isBegin,repeat,partial,shadow.resume,ref->count);
    for (i = 0; i < ref->count; ++i) {
        const cod1ActorFaceNote_t *note = ref->notes+i;
        G_Printf("[CLOCK_SHADOW_NOTE] owner=%u/%u tick=%d index=%u ordinal=%u gen=%llu event=%s payload=%s\n",
                 note->entity.slot,note->entity.generation,note->produced_ms,i,note->ordinal,
                 (unsigned long long)note->generation,note->event,note->payload);
    }
}

static void ShadowResume(C1FaceFrameCall *c, int actual) {
    if (actual != shadow.resume)
        G_Error("[CLOCK_SHADOW_FAIL] resume owner=%u tick=%d old=%d new=%d", c->owner.slot,c->now,shadow.resume,actual);
}

static void ShadowReceipt(C1FaceFrameCall *c, unsigned index, const cod1ActorFaceNote_t *packet, int accepted) {
    struct ShadowDelivery *delivery = shadowDeliveries + c->lease.actorIndex;
    if (index != delivery->cursor || index >= delivery->count ||
        memcmp(packet, delivery->notes + index, sizeof(*packet))) {
        G_Error("[CLOCK_SHADOW_FAIL] receipt owner=%u tick=%d index=%u",c->owner.slot,c->now,index);
        return;
    }
    if (accepted == 1) delivery->cursor++;
    G_Printf("[CLOCK_SHADOW_RECEIPT] owner=%u/%u tick=%d index=%u accepted=%d\n",
             c->owner.slot,c->owner.generation,c->now,index,accepted);
}
