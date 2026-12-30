static void CDT_Set(unsigned slot, cdTree_t *tree, cod1DObjInstance_t *model) {
    cdTreeSlot_t *s = &cdTrees[slot];
    cdTree_t *old = s->owner;
    /* A released DObj returns its own area. A topology retained solely by
     * snapshot history does not count as a current client association. */
    if (s->server.tree && (s->server.tree != s->client.tree ||
        s->server.bank != s->client.bank)) old->available = s->server.bank;
    if (old && old != tree) {
        if (cdLastRetired) cdLastRetired->next = old;
        else cdRetired = old;
        cdLastRetired = old;
    }
    cdChangedEpoch = tree ? tree->key.epoch : old->key.epoch;
    if (!s->queued) {
        s->queued = 1;
        cdChanged[cdChangedCount++] = (unsigned short)slot;
    }
    s->owner = tree;
    s->server.tree = model ? tree : NULL;
    s->server.model = model;
    s->server.bank = 0;
    s->revision = cod1DObjMutation;
    if (s->server.tree) {
        s->server.bank = tree->available;
        tree->available ^= 1u;
        memset(CDT_Region(&s->server), 0, 3 * tree->nodes + 1);
    }
}
