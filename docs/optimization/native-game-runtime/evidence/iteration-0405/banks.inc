/* Private to sv_world. A model instance is immutable topology. Snapshot
 * history may retain it but must never pin the two mutable regions. */
typedef struct cdTree_s {
    struct cdTree_s *next;
    cod1SpatialActorKey_t key;
    uint64_t definition;
    unsigned nodes;
    unsigned char regions[];
} cdTree_t;

typedef struct {
    cdTree_t *tree;
    cod1DObjInstance_t *model; /* borrowed on server, retained on client */
    unsigned bank;
} cdTreeView_t;

typedef struct {
    cdTreeView_t server, client;
    uint64_t revision;
    int queued;
} cdTreeSlot_t;

static cdTreeSlot_t cdTrees[MAX_GENTITIES];
static unsigned short cdChanged[MAX_GENTITIES];
static unsigned cdChangedCount;
static uint64_t cdChangedEpoch;

static int CDT_Active(unsigned slot) { return cdTrees[slot].server.tree != NULL; }
static cdTree_t *cdRetired, *cdLastRetired;

static unsigned char *CDT_Region(const cdTreeView_t *v) {
    return v->tree ? v->tree->regions + v->bank * (3 * v->tree->nodes + 1) : NULL;
}

/* Called only at a committed change. No callback or allocation here. The
 * server's old area returns immediately unless the client still uses it. */
static void CDT_Set(unsigned slot, cdTree_t *tree, cod1DObjInstance_t *model) {
    cdTreeSlot_t *s = &cdTrees[slot];
    cdTree_t *old = s->server.tree;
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
    s->server.tree = tree;
    s->server.model = model;
    s->server.bank = tree && tree == s->client.tree ? 1u - s->client.bank : 0;
    s->revision = cod1DObjMutation;
    if (tree) memset(CDT_Region(&s->server), 0, 3 * tree->nodes + 1);
}

/* Selection changes only the dynamic association of an already constructed
 * Entity. No area relink, visibility exception to Build or Actor takeover.
 * Caller must own the live Entity allocation and definition catalog. */
static int CD_QueryResourcesValid(const cod1DObjInstance_t *object);

static int CDT_Select(const cod1SpatialActorKey_t *key, uint64_t topology,
                      uint64_t expected, uint64_t definition, unsigned nodes) {
    cod1DObjInstance_t *m;
    cdTreeSlot_t *s;
    cdTree_t *tree = NULL;
    if (!key || !CS_KeyValid(key) || key->slot < MAX_CLIENTS || !topology ||
        (!!definition != !!nodes) || nodes > 32) return COD1_DOBJ_INVALID;
    if (cod1DObjBuildBusy) return COD1_DOBJ_UNAVAILABLE;
    m = cod1DObjInstances[key->slot];
    s = &cdTrees[key->slot];
    if (!m || m->serial != topology || !CS_KeyEqual(key,&m->key) ||
        key->epoch != cod1DObjEpoch || !CD_Associated(m) ||
        s->revision != expected || (s->server.tree && s->server.model != m))
        return COD1_DOBJ_STALE;
    if (cod1SpatialActors[key->slot].active || m->entity->r.bmodel ||
        (m->entity->r.svFlags & (SVF_BOT | SVF_CASTAI))) return COD1_DOBJ_INVALID;
    if (!CD_QueryResourcesValid(m)) return COD1_DOBJ_STALE;
    if (!definition && !s->server.tree) return COD1_DOBJ_OK;
    if (s->server.tree && s->server.tree->definition == definition)
        return s->server.tree->nodes == nodes ? COD1_DOBJ_OK : COD1_DOBJ_STALE;
    if (cod1DObjMutation == UINT64_MAX) return COD1_DOBJ_OVERFLOW;
    if (definition) {
        tree = Z_Malloc((int)(sizeof(*tree) + 2 * (3 * nodes + 1)));
        if (!tree) return COD1_DOBJ_UNAVAILABLE;
        tree->next = NULL;
        tree->key = *key;
        tree->definition = definition;
        tree->nodes = nodes;
    }
    CD_Mutated();
    CDT_Set(key->slot, tree, tree ? m : NULL);
    return COD1_DOBJ_OK;
}

/* An index transfer precedes tree disposal, independent of packet history
 * and the later clock publication. Validate before mutating any client. */
static void CDT_CommitTransfer(void) {
    unsigned i;
    for (i=0; i<cdChangedCount; ++i) {
        cdTreeSlot_t *s = &cdTrees[cdChanged[i]];
        cod1DObjInstance_t *old = s->client.model;
        s->client = s->server;
        if (s->client.model) ++s->client.model->references;
        s->queued = 0;
        CD_DisposeInstance(old);
    }
    cdChangedCount = 0;
    cdChangedEpoch = 0;
    while (cdRetired) {
        cdTree_t *next = cdRetired->next;
        Z_Free(cdRetired);
        cdRetired = next;
    }
    cdLastRetired = NULL;
}

static int CDT_Transfer(void) {
    unsigned i;
    if (cod1DObjBuildBusy) return 0;
    for (i=0; i<cdChangedCount; ++i) {
        unsigned slot = cdChanged[i];
        const cdTreeView_t *v = &cdTrees[slot].server;
        if (v->model && (cod1DObjInstances[slot] != v->model ||
            !CD_Associated(v->model) || !CD_QueryResourcesValid(v->model) ||
            !CS_KeyEqual(&v->tree->key,&v->model->key) ||
            v->model->references == UINT_MAX)) return 0;
    }
    CDT_CommitTransfer();
    return 1;
}

static void CDT_ReplaceModel(unsigned slot, cod1DObjInstance_t *model) {
    cdTreeSlot_t *s = &cdTrees[slot];
    if (s->server.tree) CDT_Set(slot, model ? s->server.tree : NULL, model);
    if (!model || !s->server.tree) s->revision = 0;
}
