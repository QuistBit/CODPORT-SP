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

/* Optional diagnostic for one synchronous follow draw. Runtime opt-in
 * on a private --hot build. Never add, skip or resubmit a primitive. */
typedef struct {
    unsigned ordinal, state, stateSeen, eyeSeen, role, drained;
    int shader, tex, view, vertices, indexes, actor;
    unsigned lo, hi, generation, part;
    int handle, sample, lod;
    U64 pre, elapsed, post, cycles, start;
    void (*finish)(void);
} SplitEvent;
static struct {
    FILE *file;
    unsigned drain, armed, n, dropped, stateSeen, eyeSeen, fired, targets, drains;
    SplitEvent pending[64];
} splitDraw;

static void splitOpen(const char *home,U64 hz){
    char mode[16],path[1024];
    int fd;
    DWORD size=GetEnvironmentVariableA("C1_DRAW_FOLLOW",mode,sizeof(mode));
    if(!size||size>=sizeof(mode)||(strcmp(mode,"observe")&&strcmp(mode,"drain")))return;
    if(!home||strlen(home)>sizeof(path)-32)return;
    sprintf_s(path,sizeof(path),"%s/main/actor_split.jsonl",home);
    if(_sopen_s(&fd,path,_O_CREAT|_O_EXCL|_O_WRONLY|_O_BINARY,_SH_DENYWR,_S_IWRITE|_S_IREAD))return;
    splitDraw.file=_fdopen(fd,"wb");
    if(!splitDraw.file){_close(fd);return;}
    splitDraw.drain=!strcmp(mode,"drain");
    fprintf(splitDraw.file,"{\"kind\":\"begin\",\"mode\":\"%s\",\"hz\":%llu,\"version\":1}\n",mode,hz);
}

static int splitEyeBatch(const DrawEvent *batch,int shader){
    const DrawInput *x=batch->input,*y=x+1;
    const DrawPart *a=&x->part,*b=&y->part;
    if(batch->count!=2||batch->omitted||
       a->shader!=shader||b->shader!=shader||a->part!=1||b->part!=1||a->lod||b->lod||
       a->ownerNum!=b->ownerNum||a->lo!=b->lo||a->hi!=b->hi||a->generation!=b->generation||
       a->handle!=b->handle||a->sample!=b->sample||strcmp(a->model,b->model))return 0;
    return (a->local==0&&x->indexes==336&&b->local==1&&y->indexes==48)||
           (b->local==0&&y->indexes==336&&a->local==1&&x->indexes==48);
}

static int splitTransition(const DrawPart *a){
    const DrawPrevious *p=&draw.seen[a->ownerNum][a->part];
    return p->frame&&p->frame+1==frameEpoch&&p->lo==a->lo&&p->hi==a->hi&&
           p->generation==a->generation&&p->handle==a->handle&&p->lod==1;
}
static int splitMatchedHead(const DrawPart *a,int view){
    unsigned i;
    for(i=0;i<splitDraw.n;i++){
        const SplitEvent *s=splitDraw.pending+i;
        if(s->role==2&&s->view==view&&s->actor==a->ownerNum&&s->lo==a->lo&&s->hi==a->hi&&
           s->generation==a->generation&&s->handle==a->handle&&s->sample==a->sample&&
           s->part==a->part&&s->lod==a->lod)return 1;
    }
    return 0;
}

void C1Draw_SplitBegin(unsigned state,int shader,const char *material,int tex,int view,
                       int vertices,int indexes,void (*finish)(void)){
    const DrawEvent *batch=&draw.current;
    const DrawPart *a=&batch->input[0].part;
    SplitEvent *out;
    unsigned role=0;
    int window,eye;
    U64 t;
    if(!active()||!splitDraw.file||!finish)return;
    window=lastTime>=124250&&lastTime<=125000;
    eye=!strcmp(material,"skins/flesh_masked@eyesteeth");
    if(state==0x10000165u)++splitDraw.stateSeen;
    if(eye)++splitDraw.eyeSeen;
    if(eye&&state==0x10000165u&&vertices==127&&indexes==384&&splitEyeBatch(batch,shader)){
        role=window&&splitMatchedHead(a,view)?1:5; /* same eye geometry with/without LOD change */
    }else if(state==0x100u&&vertices==412&&indexes==2220&&
             !strcmp(material,"skins/flesh@testhead05")&&batch->count==1&&!batch->omitted&&
             a->part==1&&!a->lod&&a->local==2&&a->shader==shader&&batch->input[0].indexes==2220){
        role=splitTransition(a)?2:6; /* opaque head, first 1 to 0 or steady */
    }else if(eye)role=3; /* another batch on the material */
    else if(state==0x10000165u)role=4; /* same effective state */
    if(!role||(!window&&!(eye&&splitDraw.eyeSeen==1)&&!(state==0x10000165u&&splitDraw.stateSeen==1)))return;
    if(splitDraw.armed||splitDraw.n>=64){++splitDraw.dropped;return;}
    out=splitDraw.pending+splitDraw.n;
    memset(out,0,sizeof(*out));
    out->ordinal=draw.ordinal+1;
    out->role=role;out->state=state;out->shader=shader;out->tex=tex;out->view=view;
    out->vertices=vertices;out->indexes=indexes;
    out->stateSeen=splitDraw.stateSeen;out->eyeSeen=splitDraw.eyeSeen;
    out->actor=-1;
    if(role==1||role==2||role==5||role==6){
        out->actor=a->ownerNum;out->lo=a->lo;out->hi=a->hi;out->generation=a->generation;
        out->handle=a->handle;out->sample=a->sample;out->part=a->part;out->lod=a->lod;
    }
    if(role==1&&window){
        if(!splitDraw.fired&&splitDraw.drain){
            out->drained=splitDraw.fired=1;
            out->finish=finish;
            t=qpc();finish();out->pre=qpc()-t;
        }
    }
    splitDraw.armed=1;
    if(!QueryThreadCycleTime(GetCurrentThread(),&out->start))out->start=0;
}

/* Called after endSpan and before lookup, texture attribution or I/O. */
static void splitEnd(U64 elapsed){
    SplitEvent *out=splitDraw.pending+splitDraw.n;
    U64 after,t;
    if(!splitDraw.armed)return;
    if(out->start&&QueryThreadCycleTime(GetCurrentThread(),&after)&&after>=out->start)
        out->cycles=after-out->start;
    if(out->finish){t=qpc();out->finish();out->post=qpc()-t;}
    out->elapsed=elapsed;
    ++splitDraw.n;splitDraw.armed=0;
}

static void splitCommit(void){
    unsigned i;
    if(!splitDraw.file)return;
    for(i=0;i<splitDraw.n;i++){
        const SplitEvent *s=splitDraw.pending+i;
        splitDraw.targets+=s->role==1;splitDraw.drains+=s->drained;
        fprintf(splitDraw.file,"{\"kind\":\"probe\",\"frame\":%u,\"time_ms\":%d,\"view_ms\":%d,"
            "\"ordinal\":%u,\"role\":%u,\"state\":%u,\"shader\":%d,\"tex\":%d,\"verts\":%d,"
            "\"indexes\":%d,\"entity\":%d,\"epoch\":[%u,%u],\"generation\":%u,"
            "\"handle\":%d,\"sample\":%d,\"part\":%u,\"lod\":%d,"
            "\"state_seen\":%u,\"eye_seen\":%u,\"drained\":%u,\"pre\":%llu,"
            "\"ticks\":%llu,\"post\":%llu,\"cycles\":%llu}\n",
            seq,lastTime,s->view,s->ordinal,s->role,s->state,s->shader,s->tex,s->vertices,
            s->indexes,s->actor,s->lo,s->hi,s->generation,s->handle,s->sample,s->part,s->lod,
            s->stateSeen,s->eyeSeen,s->drained,s->pre,s->elapsed,s->post,s->cycles);
    }
    splitDraw.n=0;
}
static void splitClose(void){
    if(!splitDraw.file)return;
    if(!ferror(splitDraw.file))
        fprintf(splitDraw.file,"{\"kind\":\"end\",\"dropped\":%u,\"drains\":%u,\"targets\":%u}\n",
                splitDraw.dropped,splitDraw.drains,splitDraw.targets);
    fclose(splitDraw.file);splitDraw.file=NULL;
}

static void drawOpen(const char *home, U64 hz) {
    char path[1024];
    int fd;
    if (!home || !*home || !hz || strlen(home) > sizeof(path)-32) return;
    sprintf_s(path, sizeof(path), "%s/main/actor_draw.jsonl", home);
    if (_sopen_s(&fd, path, _O_CREAT|_O_EXCL|_O_WRONLY|_O_BINARY, _SH_DENYWR, _S_IWRITE|_S_IREAD)) return;
    draw.file = _fdopen(fd, "wb");
    if (!draw.file) { _close(fd); return; }
    splitOpen(home,hz);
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
    if(splitDraw.armed)splitEnd(duration);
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
    splitCommit();
    draw.n = draw.ordinal = draw.changes = 0;
    draw.current.count = draw.current.omitted = 0;
}
static void drawClose(void) {
    if (!draw.file) return;
    if (!ferror(draw.file))
        fprintf(draw.file, "{\"kind\":\"end\",\"dropped\":%u,\"unmapped\":%u,\"omitted\":%u}\n",
                draw.dropped, draw.mapMisses, draw.omitted);
    splitClose();
    fclose(draw.file);
    draw.file = NULL;
}
