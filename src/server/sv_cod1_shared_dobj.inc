/* The loopback snapshot owns immutable references. Nothing in a manifest
 * points to storage in GAME or consults the current server slot on a read. */
#include "../qcommon/cod1_shared_dobj.h"
#include "../game/bg_cod1_face_unmounted_actor_wire.h"
#include "../game/bg_cod1_unmounted_actor_wire.h"
#include "../game/bg_cod1_turret_wire.h"
#include "../game/scripted_wire.h"
#include "../game/source_pose_wire.h"

typedef struct {
    unsigned references;
    c1spRow_t rows[1];
} c1spClocks_t;

typedef struct {
    cod1DObjInstance_t *model;
    c1spClocks_t *clocks;
    c1spObject_t state;
    int visible, peerVisible, promised;
} c1spEntity_t;

typedef struct {
    uint64_t session;
    int message, time, count, capacity;
    c1spEntity_t *entities; /* In ascending snapshot entity order. */
} c1spManifest_t;

static c1spManifest_t spHistory[PACKET_BACKUP], spPending;
static uint64_t spSession = 1;
static uint16_t spCurrentIndices[MAX_GENTITIES];
static int spLatest = -1, spLastMessage = -1, spFailed, spCvarVersion;

static void SP_Release(c1spManifest_t *m) {
    int i;
    for (i = 0; i < m->count; ++i) {
        c1spEntity_t *e = &m->entities[i];
        if (e->clocks && !--e->clocks->references) free(e->clocks);
        CD_DisposeInstance(e->model);
    }
    free(m->entities);
    memset(m, 0, sizeof(*m));
}

void SV_C1SP_Reset(void) {
    int i;
    SV_C1SP_ResetDraw();
    SP_Release(&spPending);
    for (i = 0; i < PACKET_BACKUP; ++i) SP_Release(&spHistory[i]);
    if (spSession) ++spSession; /* Zero after exhaustion permanently disables reuse. */
    spLatest = spLastMessage = -1;
    spFailed = 0;
}

static c1spEntity_t *SP_Entity(const c1spManifest_t *m, unsigned slot) {
    int first = 0, end = m->count;
    while (first < end) {
        int middle = first + (end - first)/2;
        if (m->entities[middle].state.key.slot < slot) first = middle + 1;
        else end = middle;
    }
    return first < m->count && m->entities[first].state.key.slot == slot ? &m->entities[first] : NULL;
}

static int SP_Required(int version) {
    return version == COD1_FACE_UNMOUNTED_ACTOR_WIRE_VERSION ||
        version == COD1_SCRIPTED_ACTOR_WIRE_VERSION || version == COD1_SOURCE_POSE_WIRE_VERSION;
}

static int SP_MGMode(int version,int flags) {
    return (version==COD1_TURRET_ACTOR_WIRE_GENERIC_VERSION || version==COD1_TURRET_ACTOR_WIRE_VERSION) ? C1SP_MG_MOUNTED :
        version==COD1_UNMOUNTED_ACTOR_WIRE_VERSION && flags==COD1_UNMOUNTED_MG_FLAGS ? C1SP_MG_DETACHED : 0;
}

static int SP_GunPeer(const entityState_t *s,const c1spMGSource_t *mg,int tick) {
    return s && !(s->eFlags&EF_NODRAW) && s->number==(int)mg->gunSlot && C1TW_Valid(s,tick) &&
        (unsigned)s->cod1TurretGeneration==mg->gunGeneration && s->cod1TurretTick==tick &&
        (uint32_t)s->cod1TurretEpochLo==(uint32_t)mg->epoch && (uint32_t)s->cod1TurretEpochHi==(uint32_t)(mg->epoch>>32);
}

static int SP_FrameGun(const clientSnapshot_t *frame,const c1spObject_t *o) {
    int lo=0,hi=frame->num_entities;
    while(lo<hi) {
        int mid=lo+(hi-lo)/2;
        const entityState_t *s=svs.snapshotEntities+(frame->first_entity+mid)%svs.numSnapshotEntities;
        if(s->number<(int)o->mg.gunSlot)lo=mid+1;
        else if(s->number>(int)o->mg.gunSlot)hi=mid;
        else return SP_GunPeer(s,&o->mg,o->actorTick);
    }
    return 0;
}

static int SP_Composition(const cod1DObjInstance_t *m, const entityState_t *s) {
    cod1TurretActorResourceState_t parsed;
    const char *text;
    unsigned i;
    if (s->cod1TurretActorConfig < CS_COD1_TURRET_ACTORS || s->cod1TurretActorConfig > CS_COD1_JUMPER)
        return 0;
    text = sv.configstrings[s->cod1TurretActorConfig];
    if (!text) return 0;
    if (s->cod1TurretActorConfig == CS_COD1_JUMPER) {
        char prefix[64];
        int n = snprintf(prefix, sizeof(prefix), "j:%u:%u:%u:%u|", (unsigned)s->cod1TurretEpochLo,
            (unsigned)s->cod1TurretEpochHi, (unsigned)s->number, (unsigned)s->cod1TurretActorGeneration);
        if (n <= 0 || n >= (int)sizeof(prefix) || strncmp(text, prefix, n)) return 0;
        text += n;
    }
    if (!C1TAW_Composition(text, &parsed) || (unsigned)parsed.partCount != m->topology.modelCount) return 0;
    for (i = 0; i < m->topology.modelCount; ++i) {
        const cod1DObjModel_t *part = &m->authored[m->topology.models[i].inputIndex];
        if (strncmp(part->model, "xmodel/", 7) || strcmp(part->model + 7, parsed.model[i]) ||
            strcmp(part->tag, parsed.tag[i])) return 0;
    }
    return 1;
}

static void SP_SnapshotEntity(c1spEntity_t *e, cod1DObjInstance_t *model, const entityState_t *s) {
    c1spObject_t *o = &e->state;
    e->model = model;
    ++model->references;
    o->abi = C1SP_ABI;
    o->key.epoch = model->key.epoch;
    o->key.slot = model->key.slot;
    o->key.generation = model->key.generation;
    o->key.topology = model->serial;
    o->actorTick = s->cod1TurretActorTick;
    o->version = s->cod1TurretActorVersion;
    o->config = s->cod1TurretActorConfig;
    o->frame = s->frame;
    o->flags = s->cod1TurretActorFlags;
    o->mg.kind=SP_MGMode(o->version,o->flags);
    if(o->mg.kind==C1SP_MG_MOUNTED) {
        o->mg.epoch=o->key.epoch;o->mg.gunSlot=(unsigned)s->cod1TurretActorGun;
        o->mg.gunGeneration=(unsigned)s->cod1TurretActorGunGeneration;
    }
    o->effect[0] = s->effect1Time; o->effect[1] = s->effect2Time; o->effect[2] = s->effect3Time;
    memcpy(o->origin, s->pos.trBase, sizeof(o->origin));
    memcpy(o->angles, s->apos.trBase, sizeof(o->angles));
    if (o->version == COD1_SOURCE_POSE_WIRE_VERSION) {
        /* The six controller words start at 181 of the 190-word source packet. */
        memcpy(o->controller, &s->cod1TurretActorCurrent[1][16], sizeof(o->controller));
    } else if (o->version == COD1_SCRIPTED_ACTOR_WIRE_VERSION &&
               ((o->flags & ~COD1_COURSE_EXTRA_FLAGS) == 3 ||
                (o->flags & ~COD1_COURSE_EXTRA_FLAGS) == COD1_COURSE_STOP_FLAGS)) {
        memcpy(o->overlayPhase, &s->cod1TurretActorPhases[1][10], sizeof(o->overlayPhase));
    }
}

void SV_C1SP_Begin(int message, int time, const clientSnapshot_t *frame) {
    int i;
    if (!sv_c1SharedDObj || !sv_c1SharedDObj->integer || !frame || message < 0) return;
    if (spCvarVersion != sv_c1SharedDObj->modificationCount || (spLastMessage >= 0 && message <= spLastMessage)) {
        SV_C1SP_Reset();
        spCvarVersion = sv_c1SharedDObj->modificationCount;
    }
    SP_Release(&spPending);
    spFailed = 0;
    /* All admitted messages consume connection history, including an accepted
     * snapshot whose optional sidecar subsequently fails. Retire skipped
     * ring positions too, e.g. after intervening reliable-only messages. */
    if (spLastMessage >= 0) {
        int distance = message - spLastMessage;
        int slots = distance < PACKET_BACKUP ? distance : PACKET_BACKUP;
        for (i = 0; i < slots; ++i) {
            c1spManifest_t *expired = &spHistory[(message-i) & PACKET_MASK];
            if (expired->session) {
                if (spLatest == expired->message) spLatest = -1;
                SP_Release(expired);
            }
        }
    }
    spLastMessage = message;
    if (!spSession || frame->num_entities < 0 || frame->num_entities > MAX_GENTITIES ||
        frame->num_entities > svs.numSnapshotEntities) return;
    spPending.capacity = frame->num_entities;
    if (frame->num_entities) {
        spPending.entities = calloc((size_t)frame->num_entities, sizeof(*spPending.entities));
        if (!spPending.entities) return;
    }
    spPending.message = message; spPending.time = time; spPending.session = spSession;
    for (i = 0; i < frame->num_entities; ++i) {
        const entityState_t *s = &svs.snapshotEntities[(frame->first_entity+i) % svs.numSnapshotEntities];
        cod1DObjInstance_t *m;
        uint64_t epoch;
        if (!s->cod1TurretActorVersion || (s->eFlags & EF_NODRAW)) continue;
        if (s->number < 0 || s->number >= MAX_GENTITIES) { spFailed = 1; break; }
        m = cod1DObjInstances[s->number];
        if (!m) continue;
        epoch = ((uint64_t)(uint32_t)s->cod1TurretEpochHi << 32) | (uint32_t)s->cod1TurretEpochLo;
        if (!CD_Associated(m) || m->key.epoch != epoch || m->key.generation != (unsigned)s->cod1TurretActorGeneration ||
            m->references == UINT_MAX || !SP_Composition(m,s)) {
            if (SP_Required(s->cod1TurretActorVersion)) { spFailed = 1; break; }
            continue;
        }
        if (spPending.count && spPending.entities[spPending.count-1].state.key.slot >= (unsigned)s->number) {
            spFailed = 1; break;
        }
        spPending.entities[spPending.count].visible = 1;
        SP_SnapshotEntity(&spPending.entities[spPending.count++], m, s);
        if(spPending.entities[spPending.count-1].state.mg.kind==C1SP_MG_MOUNTED)
            spPending.entities[spPending.count-1].peerVisible=SP_FrameGun(frame,&spPending.entities[spPending.count-1].state);
    }
}

int SV_C1SP_Open(void) { return spPending.session != 0; }

static int SP_SameSnapshot(const c1spObject_t *a, const c1spObject_t *b) {
    if(a->mg.kind!=b->mg.kind) return 0;
    if(a->mg.kind) {
        if(!b->mg.identity || !b->mg.revision || !b->mg.seedTransfer || !b->mg.bankReceipt ||
           b->mg.seedTransfer>b->clockTransfer || b->mg.epoch!=b->key.epoch || b->mg.gunSlot>=MAX_GENTITIES ||
           !b->mg.gunGeneration || b->mg.genericTick>b->actorTick || b->mg.sampleTick>b->actorTick) return 0;
        if(a->mg.kind==C1SP_MG_MOUNTED && (a->mg.gunSlot!=b->mg.gunSlot || a->mg.gunGeneration!=b->mg.gunGeneration ||
           b->mg.sampleTick!=b->actorTick || b->mg.gunSlot>=(unsigned)sv.num_entities ||
           !SP_GunPeer(&SV_GentityNum(b->mg.gunSlot)->s,&b->mg,b->actorTick))) return 0;
    }
    return a->key.epoch == b->key.epoch && a->key.generation == b->key.generation &&
        a->key.topology == b->key.topology && a->actorTick == b->actorTick &&
        a->version == b->version && a->config == b->config && a->frame == b->frame && a->flags == b->flags &&
        !memcmp(a->effect,b->effect,sizeof(a->effect)) && !memcmp(a->origin,b->origin,sizeof(a->origin)) &&
        !memcmp(a->angles,b->angles,sizeof(a->angles)) && (a->version != COD1_SOURCE_POSE_WIRE_VERSION ||
        !memcmp(a->controller,b->controller,sizeof(a->controller))) && (a->version != COD1_SCRIPTED_ACTOR_WIRE_VERSION ||
        !memcmp(a->overlayPhase,b->overlayPhase,sizeof(a->overlayPhase)));
}

/* A strict preorder walk proves that every row is reached once. No
 * recursion is needed even for a deep single-child chain. */
static int SP_ValidRows(const c1spRow_t *rows, unsigned count) {
    unsigned i, n = 0;
    if (rows[0].parent != C1SP_NONE || rows[0].nextSibling != C1SP_NONE || rows[0].ordinal) return 0;
    for (i = 0; i < count; ++i) {
        const c1spRow_t *r = rows+i;
        if (n != i || (i && r->parent >= i) || r->ordinal == C1SP_NONE) return 0;
        if (r->nextSibling != C1SP_NONE && (r->nextSibling <= i || r->nextSibling >= count ||
            rows[r->nextSibling].parent != r->parent)) return 0;
        if (r->firstChild != C1SP_NONE) {
            if (r->firstChild != i+1 || i+1 >= count || rows[i+1].parent != i) return 0;
            n = i+1;
        } else {
            while (n != C1SP_NONE && rows[n].nextSibling == C1SP_NONE) n = rows[n].parent;
            if (n != C1SP_NONE) n = rows[n].nextSibling;
        }
    }
    return n == C1SP_NONE;
}

/* The post-send client handle table also contains allocated actors omitted
 * from this packet. Only an actual GAME publication can contribute their
 * clock input. Such a row is never visible to a historical snapshot read. */
static c1spEntity_t *SP_AddCurrentOwner(const c1spObject_t *o) {
    cod1DObjInstance_t *m = cod1DObjInstances[o->key.slot];
    const entityState_t *s;
    c1spEntity_t *e;
    int index;
    if (!m || !CD_Associated(m) || m->key.epoch != o->key.epoch ||
        m->key.generation != o->key.generation || m->serial != o->key.topology ||
        m->references == UINT_MAX) return NULL;
    s = &m->entity->s;
    if (s->number != (int)o->key.slot || s->cod1TurretActorVersion != o->version ||
        (!SP_Required(o->version) && !SP_MGMode(o->version,o->flags) &&
         !(o->version==COD1_UNMOUNTED_ACTOR_WIRE_VERSION && o->flags==1)) || !SP_Composition(m,s)) return NULL;
    if (spPending.count == spPending.capacity) {
        int cap = spPending.capacity ? 2*spPending.capacity : 8;
        if (cap > MAX_GENTITIES) cap = MAX_GENTITIES;
        if (cap <= spPending.count) return NULL;
        e = realloc(spPending.entities, (size_t)cap*sizeof(*e));
        if (!e) { spFailed = 1; return NULL; }
        spPending.entities = e;
        spPending.capacity = cap;
    }
    index = spPending.count;
    while (index && spPending.entities[index-1].state.key.slot > o->key.slot) --index;
    e = spPending.entities+index;
    memmove(e+1,e,(spPending.count-index)*sizeof(*e));
    memset(e,0,sizeof(*e));
    SP_SnapshotEntity(e,m,s);
    ++spPending.count;
    return e;
}

int C1SP_ServerPut(const c1spObject_t *o, const c1spRow_t *rows) {
    c1spEntity_t *e, *last;
    c1spClocks_t *bank;
    if (!SV_C1SP_Open() || spFailed) return 0;
    if (!o || o->abi != C1SP_ABI || o->key.slot >= MAX_GENTITIES) goto fail;
    e = SP_Entity(&spPending, o->key.slot);
    if (!e) e = SP_AddCurrentOwner(o);
    if (!e) return !spFailed;
    if (e->clocks || !o->count || o->count > C1SP_NONE || !o->key.tree || !o->treeRevision ||
        !SP_SameSnapshot(&e->state,o) || cod1DObjInstances[o->key.slot] != e->model) goto fail;
    e->promised=1;
    if (!rows) {
        last = spLatest < 0 ? NULL : SP_Entity(&spHistory[spLatest & PACKET_MASK], o->key.slot);
        if (!last || !last->clocks || last->model != e->model || last->state.version != o->version ||
            last->state.key.tree != o->key.tree ||
            last->state.treeRevision != o->treeRevision || last->state.count != o->count ||
            memcmp(&last->state.mg,&o->mg,sizeof(o->mg)) ||
            memcmp(last->state.resources, o->resources, sizeof(o->resources))) return C1SP_NEED_ROWS;
        bank = last->clocks;
        if (bank->references == UINT_MAX) goto fail;
        ++bank->references;
    } else {
        size_t bytes = o->count*sizeof(*rows);
        if (!SP_ValidRows(rows, o->count)) goto fail;
        bank = malloc(offsetof(c1spClocks_t,rows) + bytes);
        if (!bank) goto fail;
        bank->references = 1;
        memcpy(bank->rows, rows, bytes);
    }
    e->state = *o;
    e->clocks = bank;
    return 1;
fail:
    spFailed = 1;
    return 0;
}

int SV_C1SP_End(void) {
    c1spManifest_t *dest;
    int i;
    if (!SV_C1SP_Open()) return 0;
    for (i = 0; !spFailed && i < spPending.count; ++i) {
        c1spEntity_t *e = &spPending.entities[i];
        if (cod1DObjInstances[e->state.key.slot] != e->model || (!e->clocks && (e->promised || SP_Required(e->state.version))))
            spFailed = 1;
    }
    if (spFailed) { SP_Release(&spPending); return 0; }
    dest = &spHistory[spPending.message & PACKET_MASK];
    SP_Release(dest);
    *dest = spPending;
    spLatest = spPending.message;
    for (i=0; i<dest->count; ++i) spCurrentIndices[dest->entities[i].state.key.slot] = (uint16_t)i;
    memset(&spPending,0,sizeof(spPending));
    return 1;
}

uint64_t C1SP_Stamp(int message, int time) {
    const c1spManifest_t *m;
    if (message < 0 || !sv_c1SharedDObj || !sv_c1SharedDObj->integer ||
        sv_c1SharedDObj->modificationCount != spCvarVersion) return 0;
    m = &spHistory[message & PACKET_MASK];
    return m->session && m->session == spSession && m->message == message && m->time == time ? m->session : 0;
}

int C1SP_ClientCurrent(unsigned slot, c1spRead_t *q, c1spObject_t *o) {
    const c1spManifest_t *m;
    c1spEntity_t *e;
    if (!q || !o || slot >= MAX_GENTITIES || spLatest < 0 || spLastMessage != spLatest ||
        CD_ExportOverlap(q,sizeof(*q),o,sizeof(*o))) return 0;
    m = &spHistory[spLatest & PACKET_MASK];
    if (!C1SP_Stamp(spLatest,m->time)) return 0;
    if (spCurrentIndices[slot] >= m->count) return 0;
    e = m->entities+spCurrentIndices[slot];
    if (e->state.key.slot != slot || !e->clocks) return 0;
    memset(q,0,sizeof(*q));
    q->abi = C1SP_ABI; q->current = 1;
    q->session = m->session; q->message = m->message; q->time = m->time;
    q->slot = slot; q->epoch = e->state.key.epoch;
    q->generation = e->state.key.generation; q->actorTick = e->state.actorTick;
    *o = e->state;
    return 1;
}

static c1spEntity_t *SP_ReadEntity(const c1spRead_t *q) {
    c1spEntity_t *e;
    if (!q || q->abi != C1SP_ABI || !q->session || C1SP_Stamp(q->message,q->time) != q->session) return NULL;
    e = SP_Entity(&spHistory[q->message & PACKET_MASK],q->slot);
    if (!e || (q->current ? (q->current != 1 || q->message != spLatest || spLatest != spLastMessage) : !e->visible) ||
        e->state.key.epoch != q->epoch || e->state.key.generation != q->generation ||
        e->state.actorTick != q->actorTick) return NULL;
    return e;
}

int C1SP_ClientRead(const c1spRead_t *q, c1spObject_t *o, c1spRow_t *rows, unsigned capacity) {
    c1spEntity_t *e = SP_ReadEntity(q);
    size_t bytes;
    if (!e || !e->clocks || !o || (!q->current && e->state.mg.kind==C1SP_MG_MOUNTED && !e->peerVisible) ||
        (!rows && capacity) || (rows && capacity < e->state.count)) return 0;
    bytes = rows ? e->state.count*sizeof(*rows) : 0;
    if (CD_ExportOverlap(o,sizeof(*o),rows,bytes) || CD_ExportOverlap(o,sizeof(*o),q,sizeof(*q)) ||
        CD_ExportOverlap(rows,bytes,q,sizeof(*q))) return 0;
    if (rows) memcpy(rows,e->clocks->rows,bytes);
    *o = e->state;
    return 1;
}

int C1SP_ClientModel(const c1spRead_t *q, c1spModels_t *out) {
    c1spEntity_t *e = SP_ReadEntity(q);
    c1spModels_t models;
    unsigned i;
    if (!e || !out || CD_ExportOverlap(q,sizeof(*q),out,sizeof(*out))) return 0;
    memset(&models,0,sizeof(models));
    models.topology = e->model->serial;
    models.count = e->model->topology.modelCount;
    models.bones = e->model->topology.boneCount;
    models.baseBones = e->model->topology.models[0].boneCount;
    for (i=0; i<models.count; ++i) {
        const cod1DObjModel_t *part = &e->model->authored[e->model->topology.models[i].inputIndex];
        strcpy(models.models[i].model,part->model);
        strcpy(models.models[i].tag,part->tag);
    }
    *out = models;
    return 1;
}
