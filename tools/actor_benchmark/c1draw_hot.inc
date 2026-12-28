/* Included by the EXE profile shim in --hot builds only. This sidecar
 * never changes the profile schema. Only sealed frames reach the stream. */
enum { DRAW_MAP = 8192, DRAW_PARTS = 8, DRAW_INPUTS = 16,
       DRAW_KEEP = 128, DRAW_CHANGES = 64 };
typedef struct {
    int ownerNum, sample, handle, lod, shader;
    unsigned lo, hi, generation, part, local;
    char model[64];
} DrawPart;
typedef struct { unsigned frame; const void *surface; DrawPart part; } DrawSlot;
typedef struct { unsigned frame, lo, hi, generation; int handle, lod; } DrawPrevious;
typedef struct { DrawPart part; int indexes, priorHandle, priorLod; } DrawInput;
typedef struct {
    C1DrawInfo info;
    U64 ticks;
    unsigned ordinal, change, count, omitted;
    DrawInput input[DRAW_INPUTS];
} DrawEvent;
static struct {
    FILE *file;
    U64 threshold;
    unsigned ordinal, n, changes, dropped, mapMisses, omitted;
    DrawSlot lookup[DRAW_MAP];
    DrawPrevious seen[ACTORS][DRAW_PARTS];
    DrawEvent current, pending[DRAW_KEEP];
} draw;

static void drawOpen(const char *home, U64 hz) {
    char path[1024];
    int fd;
    if (!home || !*home || !hz || strlen(home) > sizeof(path)-32) return;
    sprintf_s(path, sizeof(path), "%s/main/actor_draw.jsonl", home);
    if (_sopen_s(&fd, path, _O_CREAT|_O_EXCL|_O_WRONLY|_O_BINARY, _SH_DENYWR, _S_IWRITE|_S_IREAD)) return;
    draw.file = _fdopen(fd, "wb");
    if (!draw.file) { _close(fd); return; }
    draw.threshold = (hz + 499) / 500; /* at least 2 ms */
    fprintf(draw.file, "{\"kind\":\"begin\",\"version\":1,\"hz\":%llu,\"threshold\":%llu}\n",
            hz, draw.threshold);
}

static DrawSlot *drawSlot(const void *surface, int create) {
    unsigned i = (unsigned)(((uintptr_t)surface >> 2) * 2654435761u);
    unsigned n;
    for (n = 0; n < DRAW_MAP; ++n) {
        DrawSlot *s = &draw.lookup[(i+n) & (DRAW_MAP-1)];
        if (s->frame != frameEpoch) return create ? s : NULL;
        if (s->surface == surface) return s;
    }
    return NULL;
}
void C1Draw_Source(const void *surface, int ownerNum, unsigned lo, unsigned hi,
                   unsigned generation, int sample, int handle, unsigned part,
                   int lod, unsigned local, int shader, const char *model) {
    DrawSlot *s;
    DrawPart *p;
    if (!draw.file || !active()) return;
    s = drawSlot(surface, 1);
    if (!s || (unsigned)ownerNum >= ACTORS || part >= DRAW_PARTS) { draw.mapMisses++; return; }
    s->frame = frameEpoch;
    s->surface = surface;
    p = &s->part;
    p->ownerNum = ownerNum;
    p->lo = lo;
    p->hi = hi;
    p->generation = generation;
    p->sample = sample;
    p->handle = handle;
    p->part = part;
    p->lod = lod;
    p->local = local;
    p->shader = shader;
    strncpy_s(p->model, sizeof(p->model), model, _TRUNCATE);
}
void C1Draw_Clear(void) {
    if (!draw.file || !active()) return;
    draw.current.count = draw.current.omitted = draw.current.change = 0;
}
void C1Draw_Append(const void *surface, int indexes) {
    DrawSlot *s;
    DrawInput *item;
    if (!draw.file || !active() || !(s = drawSlot(surface, 0))) return;
    if (draw.current.count >= DRAW_INPUTS) {
        draw.current.omitted++;
        return;
    }
    item = &draw.current.input[draw.current.count++];
    item->part = s->part;
    item->indexes = indexes;
}
C1DrawInfo *C1Draw_End(void) {
    U64 duration = endSpan();
    DrawEvent *cur = &draw.current, *event;
    unsigned i, changed = 0;
    if (!draw.file || !active()) return NULL;
    ++draw.ordinal;
    for (i = 0; i < cur->count; ++i) {
        DrawInput *item = &cur->input[i];
        const DrawPart *p = &item->part;
        DrawPrevious *old = &draw.seen[p->ownerNum][p->part];
        item->priorLod = item->priorHandle = -1;
        if (old->frame == frameEpoch) continue; /* first rendered variant only */
        if (old->frame && old->frame + 1 == frameEpoch && old->lo == p->lo &&
            old->hi == p->hi && old->generation == p->generation) {
            item->priorLod = old->lod;
            item->priorHandle = old->handle;
            if (old->lod != p->lod || old->handle != p->handle) changed = 1;
        }
        old->frame = frameEpoch;
        old->lo = p->lo;
        old->hi = p->hi;
        old->generation = p->generation;
        old->lod = p->lod;
        old->handle = p->handle;
    }
    if (duration < draw.threshold) {
        if (!changed) return NULL;
        if (draw.changes >= DRAW_CHANGES) { draw.dropped++; return NULL; }
        ++draw.changes;
    }
    if (draw.n >= DRAW_KEEP) { draw.dropped++; return NULL; }
    event = &draw.pending[draw.n++];
    event->ticks = duration;
    event->ordinal = draw.ordinal;
    event->change = changed;
    event->count = cur->count;
    event->omitted = cur->omitted;
    draw.omitted += cur->omitted;
    memcpy(event->input, cur->input, cur->count * sizeof(cur->input[0]));
    memset(&event->info, 0, sizeof(event->info));
    return &event->info;
}

static void drawString(const char *text) {
    const unsigned char *p = (const unsigned char *)text;
    fputc('"', draw.file);
    for (; *p; ++p) {
        if (*p < 32 || *p >= 127) fprintf(draw.file, "\\u%04x", (unsigned)*p);
        else {
            if (*p == '"' || *p == '\\') fputc('\\', draw.file);
            fputc(*p, draw.file);
        }
    }
    fputc('"', draw.file);
}
static void drawCommit(void) {
    unsigned i, j;
    FILE *f = draw.file;
    if (!f) return;
    for (i = 0; i < draw.n; ++i) {
        const DrawEvent *e = &draw.pending[i];
        const C1DrawInfo *d = &e->info;
        fprintf(f, "{\"kind\":\"draw\",\"frame\":%u,\"time_ms\":%d,\"view_ms\":%d,"
                   "\"ordinal\":%u,\"ticks\":%llu,\"peak\":%d,\"change\":%u,"
                   "\"scene\":%d,\"hud\":%d,\"portal\":%d,\"stage\":%d,\"pass\":",
                seq, lastTime, d->viewTime, e->ordinal, e->ticks, e->ticks >= draw.threshold,
                e->change, d->scene, d->hud, d->portal, d->stage);
        drawString(d->pass);
        fprintf(f, ",\"shader\":%d,\"material\":", d->shader);
        drawString(d->material);
        fprintf(f, ",\"passes\":%d,\"state\":%u,\"fog\":%d,\"primitives\":%d,"
                   "\"verts\":%d,\"indexes\":%d,\"batch_indexes\":%d,\"subset\":%d,"
                   "\"context_handle\":%d,\"context_model\":",
                d->passes, d->state, d->fog, d->primitives, d->vertices,
                d->indexes, d->batchIndexes, d->subset, d->hModel);
        drawString(d->model);
        fprintf(f, ",\"tex_cache\":[%d,%d],\"images\":[", d->tex[0], d->tex[1]);
        drawString(d->image[0]); fputc(',', f); drawString(d->image[1]);
        fprintf(f, "],\"omitted\":%u,\"batch_actors\":[", e->omitted);
        for (j = 0; j < e->count; ++j) {
            const DrawInput *in = &e->input[j];
            const DrawPart *p = &in->part;
            fprintf(f, "%s{\"entity\":%d,\"epoch\":[%u,%u],\"generation\":%u,"
                       "\"sample\":%d,\"handle\":%d,\"part\":%u,\"lod\":%d,"
                       "\"prior_handle\":%d,\"prior_lod\":%d,\"surface\":%u,"
                       "\"shader\":%d,\"indexes\":%d,\"model\":",
                    j ? "," : "", p->ownerNum, p->lo, p->hi, p->generation, p->sample,
                    p->handle, p->part, p->lod, in->priorHandle, in->priorLod, p->local,
                    p->shader, in->indexes);
            drawString(p->model);
            fputc('}', f);
        }
        fputs("]}\n", f);
    }
    draw.n = draw.ordinal = draw.changes = 0;
    draw.current.count = draw.current.omitted = 0;
}
static void drawClose(void) {
    if (!draw.file) return;
    if (!ferror(draw.file))
        fprintf(draw.file, "{\"kind\":\"end\",\"dropped\":%u,\"unmapped\":%u,\"omitted\":%u}\n",
                draw.dropped, draw.mapMisses, draw.omitted);
    fclose(draw.file);
    draw.file = NULL;
}
