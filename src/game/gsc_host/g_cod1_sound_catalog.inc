/* Synchronous GAME access to a proved catalog. The caller still owns alias
 * parsing, profile flags, overlap policy, variant order, RNG and events.
 * A nested call always sees a fresh filesystem using the legacy callbacks. */
typedef struct {
    cod1AliasCatalog_t csv;
    cod1AliasWaves_t wav;
    int busy, retire;
} GscCatalogBank;

typedef struct {
    const Cod1SSFiles *source;
    GscCatalogBank *bank;
    unsigned next;
    int active;
} GscCatalogRead;

static GscCatalogBank *gscCatalogBank;

static void GscSoundCatalogReset(void) {
    if (!gscCatalogBank) return;
    if (gscCatalogBank->busy) {
        gscCatalogBank->retire = 1;
        return;
    }
    free(gscCatalogBank);
    gscCatalogBank = NULL;
}

static int GscCatalogCurrent(void *user) {
    GscCatalogRead *r = user;
    return !r->bank->retire && r->source->current(r->source->user) == 1 && !r->bank->retire;
}

static int GscCatalogList(void *user, char *out, size_t cap) {
    GscCatalogRead *r = user;
    cod1AliasCatalog_t *csv = &r->bank->csv;
    unsigned i;
    size_t at = 0;
    if (!trap_Cod1AliasTables(csv, sizeof(*csv))) return r->source->list(r->source->user, out, cap);
    if (!csv->generation || !csv->count || csv->count > C1SA_MEMBERS || csv->used > C1SA_BUDGET)
        return -1;
    for (i = 0; i < csv->count; ++i) {
        const cod1AliasTable_t *t = &csv->csv[i];
        size_t n;
        if (strncmp(t->path, "soundaliases/", 13) || !memchr(t->path, 0, C1SA_PATH)) return -1;
        n = strlen(t->path + 13) + 1;
        if (n >= cap - at) return -1;
        memcpy(out + at, t->path + 13, n);
        at += n;
    }
    r->active = 1;
    return (int)csv->count;
}

static int GscCatalogTable(void *user, const char *path, char **data, size_t *size) {
    GscCatalogRead *r = user;
    cod1AliasCatalog_t *csv = &r->bank->csv;
    const cod1AliasTable_t *t;
    if (!r->active) return r->source->read(r->source->user, path, data, size);
    if (r->next >= csv->count) return 0;
    t = &csv->csv[r->next++];
    if (strcmp(path, t->path) || !t->size || t->offset > csv->used ||
        t->size > csv->used - t->offset) return 0;
    *data = csv->decoded + t->offset;
    *size = t->size;
    return 1;
}

static void GscCatalogRelease(void *user, char *data) {
    GscCatalogRead *r = user;
    if (!r->active) r->source->release(r->source->user, data);
}

static int GscCatalogExists(void *user, const char *path) {
    GscCatalogRead *r = user;
    return r->source->exists(r->source->user, path);
}

static int GscCatalogWaves(void *user, const Cod1SSPlan *plan) {
    GscCatalogRead *r = user;
    cod1AliasWaves_t *w = &r->bank->wav;
    unsigned i;
    if (!r->active || !plan->count || plan->count > C1SA_WAVS) return 0;
    w->count = plan->count;
    for (i = 0; i < plan->count; ++i) {
        const char *path = plan->variants[i].path;
        if (!memchr(path, 0, sizeof(plan->variants[i].path)) || strlen(path) >= C1SA_PATH) return 0;
        strcpy(w->path[i], path);
    }
    return trap_Cod1AliasWaves(w, sizeof(*w));
}

static Cod1SSResourceStatus GscCatalogResolve(const Cod1SSFiles *f, const char *alias,
    const char *map, Cod1SSPlan *out, Cod1SSDiagnostic *diag,
    int profile, int loop, Cod1SSAbsentCache56 *cache) {
    GscCatalogRead read = {0};
    Cod1SSFiles wrapped = {&read, GscCatalogCurrent, GscCatalogList, GscCatalogTable,
                           GscCatalogRelease, GscCatalogExists};
    Cod1SSResourceStatus status;
    int saved = errno;
    if (!f || !f->current || !f->list || !f->read || !f->release || !f->exists)
        return Cod1ScriptSoundResolveModeCached56(f, alias, map, out, diag, profile, loop, cache);
    if (G_Cod1AliasCatalogActive() && !gscCatalogBank)
        gscCatalogBank = calloc(1, sizeof(*gscCatalogBank));
    errno = saved;
    if (!G_Cod1AliasCatalogActive() || !gscCatalogBank || gscCatalogBank->busy)
        return Cod1ScriptSoundResolveModeCached56(f, alias, map, out, diag, profile, loop,
               gscCatalogBank && gscCatalogBank->busy ? NULL : cache);
    read.source = f;
    read.bank = gscCatalogBank;
    read.bank->busy = 1;
    status = Cod1ScriptSoundResolveModeSource56(&wrapped, alias, map, out, diag,
                                               profile, loop, cache, GscCatalogWaves);
    read.bank->busy = 0;
    if (read.bank->retire) GscSoundCatalogReset();
    return status;
}
