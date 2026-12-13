/* Map-local visit state. The outer cursor and the owner of the synchronous
 * callback can differ. Only the direct parent is considered for each cursor. */
typedef struct {
    int frame;
    uint32_t generation;
    int vacant;
} EntityVisit;
static EntityVisit entityVisits[MAX_GENTITIES];

static void EntityVisitBorn(const GscEntityRef *previous) {
    EntityVisit *v=&entityVisits[previous->slot];
    if (v->vacant && v->frame==level.framenum && v->generation==previous->generation &&
        previous->epoch==cod1EntityEpoch) {
        /* A parent removed the cursor allocation and its empty turn already
         * elapsed. Bind this one mark to the first actual birth on that turn. */
        v->generation=cod1EntityGeneration[previous->slot];
    }
    v->vacant=0;
}

static void EntityVisitOne(int slot,void (*visit)(int,gentity_t *)) {
    EntityVisit *v=&entityVisits[slot];
    uint32_t generation=cod1EntityGeneration[slot];
    gentity_t *ent=&g_entities[slot];
    if (ent->inuse && generation && v->frame==level.framenum && v->generation==generation && !v->vacant)
        return;
    v->frame=level.framenum;
    v->generation=generation;
    v->vacant=!ent->inuse;
    if (!v->vacant) visit(slot,ent);
}

int G_Cod1EntityFrameSlot(int slot,void (*visit)(int,gentity_t *)) {
    const C1EntityLink *edge;
    uint64_t epoch;
    int frame,now;
    if (!visit || (unsigned)slot>=MAX_GENTITIES || slot>=level.num_entities ||
        !g_entities[slot].inuse) return 0;
    if (!cod1EntityReady) {
        visit(slot,&g_entities[slot]);
        return 1;
    }
    epoch=cod1EntityEpoch;
    frame=level.framenum;
    now=level.time;
    edge=&cod1EntityLinks[slot];
    if (edge->parent.epoch) {
        if (edge->owner.slot!=(uint32_t)slot || edge->parent.slot==(uint32_t)slot ||
            !G_Cod1EntitySameAllocation(&edge->owner) ||
            !G_Cod1EntitySameAllocation(&edge->parent)) return 0;
        EntityVisitOne((int)edge->parent.slot,visit);
        /* No borrowed link or old child identity crosses this callback. */
        if (!cod1EntityReady || cod1EntityEpoch!=epoch || level.framenum!=frame ||
            level.time!=now || slot>=level.num_entities || level.restarted) return 0;
        if (g_entities[slot].inuse) {
            GscEntityRef current;
            if (!G_Cod1EntityCapture(&g_entities[slot],&current)) return 0;
        }
    }
    EntityVisitOne(slot,visit);
    return cod1EntityReady && cod1EntityEpoch==epoch && level.framenum==frame && level.time==now;
}
