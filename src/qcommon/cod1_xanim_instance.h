#ifndef COD1_XANIM_INSTANCE_H
#define COD1_XANIM_INSTANCE_H

#include "cod1_actor_generic_frequency14.h"
#include "cod1_actor_flagged_leaf14.h"

/* ENGINE 47D33E: each source ordinal maps to a possibly absent physical
 * row. The immutable, Build-validated native order belongs to the asset.
 * The two clocks share registration and lifetime (47B230..47B29F).
 * flag.token is an owner-relative integer in this port, not an owned
 * pointer to a string. Removing a row destroys that registration. A queued
 * notetrack owns its resolved name, payload, and logical generations. */
#define C1XANIM_NONE UINT16_MAX
typedef enum { C1XANIM_SERVER, C1XANIM_CLIENT } c1XAnimHalf_t;
typedef enum { C1XANIM_ZERO_ANCESTORS, C1XANIM_UNIT_ANCESTORS } c1XAnimAncestors_t;

typedef struct {
    c1atl14Node_t server, client;
    c1afl14State_t flag;
    uint64_t generation, registrationGeneration;
    uint16_t ordinal, slot, firstChild, lastChild, prevSibling, nextSibling;
} c1XAnimRow_t;

typedef struct {
    const c1agt14Definition_t *defs;
    const c1agf14Topology_t *topology;
    unsigned count, live, capacity, high, freeHead;
    uint16_t *slots;
    c1XAnimRow_t *rows;
    uint64_t revision, serial, serverPoseRevision;
} c1XAnimTree_t;

typedef struct {
    const c1XAnimTree_t *tree;
    uint64_t generation;
    uint16_t slot;
} c1XAnimHandle_t;

typedef struct {
    c1XAnimRow_t row;
    uint16_t ordinal;
    unsigned char present, created;
} c1XAnimChange_t;

typedef struct {
    c1XAnimTree_t *tree;
    uint64_t revision;
    int failed;
    unsigned count, capacity;
    c1XAnimChange_t *changes;
    uint16_t *table;
    c1XAnimChange_t local[8];
    uint16_t localTable[16];
} c1XAnimTxn_t;

/* Initialize a zero-initialized or destroyed tree. defs and topology are
 * shared immutable resources; topology must have been built for these defs. */
static int C1XAnimInit(c1XAnimTree_t *t,const c1agt14Definition_t *defs,const c1agf14Topology_t *topology) {
    if (!t || t->slots || !defs || !topology || !topology->count || topology->count>C1AGF14_MAX ||
        t->revision==UINT64_MAX || t->serverPoseRevision==UINT64_MAX) return 0;
    t->slots=calloc(topology->count,sizeof(*t->slots));
    if (!t->slots) return 0;
#ifdef C1_ACTOR_STORAGE_ISSUED
    C1_ACTOR_STORAGE_ISSUED(t->slots,topology->count*sizeof(*t->slots));
#endif
    t->defs=defs; t->topology=topology; t->count=topology->count;
    ++t->revision;
    ++t->serverPoseRevision;
    return 1;
}

static void C1XAnimDestroy(c1XAnimTree_t *t) {
    uint64_t revision,serial,poseRevision;
    if (!t || !t->slots) return;
    revision=t->revision; serial=t->serial; poseRevision=t->serverPoseRevision;
    free(t->rows); free(t->slots); memset(t,0,sizeof(*t));
    t->revision=revision==UINT64_MAX?UINT64_MAX:revision+1;
    t->serial=serial; t->serverPoseRevision=poseRevision;
}

static const c1XAnimRow_t *C1XAnimGet(const c1XAnimTree_t *t,unsigned ordinal) {
    return t && ordinal<t->count && t->slots[ordinal] ? t->rows+t->slots[ordinal] : NULL;
}

static c1XAnimHandle_t C1XAnimHandle(const c1XAnimTree_t *t,unsigned ordinal) {
    c1XAnimHandle_t h={0};
    const c1XAnimRow_t *r=C1XAnimGet(t,ordinal);
    if (r) { h.tree=t; h.slot=r->slot; h.generation=r->generation; }
    return h;
}

static const c1XAnimRow_t *C1XAnimResolve(const c1XAnimTree_t *t,c1XAnimHandle_t h) {
    if (!t || h.tree!=t || !h.slot || h.slot>t->high || !h.generation) return NULL;
    return t->rows[h.slot].generation==h.generation ? t->rows+h.slot : NULL;
}

/* Fresh transaction, never copy it. Reads are borrowed until the next edit
 * or tree publication. The game may run a callback before commit: a changed
 * generation of the tree invalidates the whole unpublished transaction. */
static int C1XAnimStart(c1XAnimTxn_t *tx,c1XAnimTree_t *t) {
    if (!tx) return 0;
    tx->tree=NULL; tx->table=NULL; tx->changes=NULL; tx->count=tx->capacity=0; tx->failed=1;
    if (!t || !t->slots) return 0;
    memset(tx->localTable,0,sizeof(tx->localTable));
    tx->failed=0;
    tx->tree=t; tx->revision=t->revision; tx->capacity=8;
    tx->changes=tx->local; tx->table=tx->localTable;
    return 1;
}

static int C1XAnimFail(c1XAnimTxn_t *tx) { if (tx) tx->failed=1; return 0; }

static void C1XAnimDiscard(c1XAnimTxn_t *tx) {
    if (!tx) return;
    if (tx->changes!=tx->local) free(tx->changes);
    if (tx->table!=tx->localTable) free(tx->table);
    tx->tree=NULL; tx->changes=NULL; tx->table=NULL; tx->count=tx->capacity=0; tx->failed=1;
}

static unsigned C1XAnimBucket(const c1XAnimTxn_t *tx,unsigned n) {
    unsigned mask=2*tx->capacity-1, hash=n*2654435761u, k=(hash^(hash>>16))&mask;
    while (tx->table[k] && tx->changes[tx->table[k]-1].ordinal!=n) k=(k+1)&mask;
    return k;
}

static const c1XAnimRow_t *C1XAnimRead(const c1XAnimTxn_t *tx,unsigned n) {
    unsigned index;
    if (!tx || !tx->tree || tx->failed || tx->revision!=tx->tree->revision || n>=tx->tree->count) return NULL;
    index=tx->table[C1XAnimBucket(tx,n)];
    if (index) return tx->changes[index-1].present ? &tx->changes[index-1].row : NULL;
    return C1XAnimGet(tx->tree,n);
}

/* Each ordinal appears once. Removal and reinstallation of the same ordinal
 * are represented by present=1 and a new physical generation at commit. */
static int C1XAnimTouched(const c1XAnimTxn_t *tx,unsigned index,unsigned *ordinal,int *present) {
    const c1XAnimChange_t *e;
    if (!tx || !tx->tree || tx->failed || tx->revision!=tx->tree->revision || index>=tx->count ||
        !ordinal || !present) return 0;
    e=tx->changes+index;
    *ordinal=e->ordinal; *present=e->present;
    return 1;
}

static int C1XAnimGrowChanges(c1XAnimTxn_t *tx) {
    unsigned capacity=2*tx->capacity, i;
    c1XAnimChange_t *changes=malloc(capacity*sizeof(*changes));
    uint16_t *table=calloc(2*capacity,sizeof(*table));
    if (!changes || !table) { free(changes); free(table); return C1XAnimFail(tx); }
    memcpy(changes,tx->changes,tx->count*sizeof(*changes));
    if (tx->changes!=tx->local) free(tx->changes);
    if (tx->table!=tx->localTable) free(tx->table);
    tx->changes=changes; tx->table=table; tx->capacity=capacity;
    for (i=0;i<tx->count;++i) table[C1XAnimBucket(tx,changes[i].ordinal)]=(uint16_t)(i+1);
    return 1;
}

static c1XAnimChange_t *C1XAnimChange(c1XAnimTxn_t *tx,unsigned n) {
    unsigned k;
    c1XAnimChange_t *e;
    const c1XAnimRow_t *old;
    if (!tx || !tx->tree || tx->failed || tx->revision!=tx->tree->revision || n>=tx->tree->count) {
        C1XAnimFail(tx); return NULL;
    }
    k=C1XAnimBucket(tx,n);
    if (tx->table[k]) return tx->changes+tx->table[k]-1;
    if (tx->count==tx->capacity) {
        if (!C1XAnimGrowChanges(tx)) return NULL;
        k=C1XAnimBucket(tx,n);
    }
    e=tx->changes+tx->count;
    old=C1XAnimGet(tx->tree,n);
    if (old) e->row=*old;
    else { memset(&e->row,0,sizeof(e->row)); e->row.ordinal=(uint16_t)n; }
    e->ordinal=(uint16_t)n; e->present=old!=NULL; e->created=0;
    tx->table[k]=(uint16_t)++tx->count;
    return e;
}

/* Callers edit clock banks, flag and registrationGeneration. Identity and
 * adjacency fields are managed only by the instance. */
static c1XAnimRow_t *C1XAnimEdit(c1XAnimTxn_t *tx,unsigned ordinal) {
    c1XAnimChange_t *e;
    if (!C1XAnimRead(tx,ordinal)) { C1XAnimFail(tx); return NULL; }
    e=C1XAnimChange(tx,ordinal);
    return e ? &e->row : NULL;
}

static c1atl14Node_t *C1XAnimBank(c1XAnimRow_t *r,c1XAnimHalf_t side) {
    return side==C1XANIM_CLIENT ? &r->client : &r->server;
}

static int C1XAnimInstall(c1XAnimTxn_t *tx,unsigned n) {
    c1XAnimChange_t *entry=C1XAnimChange(tx,n);
    uint16_t before=C1XANIM_NONE,after=C1XANIM_NONE;
    unsigned parent;
    c1XAnimRow_t *r;
    if (!entry) return 0;
    memset(&entry->row,0,sizeof(entry->row));
    entry->row.ordinal=(uint16_t)n; entry->row.flag.cursor=-1;
    entry->row.firstChild=entry->row.lastChild=entry->row.prevSibling=entry->row.nextSibling=C1XANIM_NONE;
    entry->present=entry->created=1;
    if (!n) return 1;
    parent=tx->tree->defs[n].parent;
    r=C1XAnimEdit(tx,parent);
    if (!r) return 0;
    if (r->lastChild!=C1XANIM_NONE && tx->tree->topology->order[r->lastChild]<tx->tree->topology->order[n]) {
        before=r->lastChild;
    } else {
        after=r->firstChild;
        while (after!=C1XANIM_NONE && tx->tree->topology->order[after]<tx->tree->topology->order[n]) {
            before=after; after=C1XAnimRead(tx,after)->nextSibling;
        }
    }
    if (before==C1XANIM_NONE) r->firstChild=(uint16_t)n;
    if (after==C1XANIM_NONE) r->lastChild=(uint16_t)n;
    if (before!=C1XANIM_NONE) { r=C1XAnimEdit(tx,before); if (!r) return 0; r->nextSibling=(uint16_t)n; }
    if (after!=C1XANIM_NONE) { r=C1XAnimEdit(tx,after); if (!r) return 0; r->prevSibling=(uint16_t)n; }
    r=C1XAnimEdit(tx,n);
    if (!r) return 0;
    r->prevSibling=before; r->nextSibling=after;
    return 1;
}

/* Install missing source ancestors in native sibling order. A normal zero
 * weight request for an absent target is filtered by the command before
 * calling Ensure (47DDA6..47DDBF). Ensure explicitly requests storage.
 * Unit ancestors use the supplied blend time; zero ancestors stop at the
 * first existing row, even when only its opposite bank is active. */
static c1XAnimRow_t *C1XAnimEnsureTimed(c1XAnimTxn_t *tx,unsigned n,c1XAnimHalf_t half,c1XAnimAncestors_t mode,float blend) {
    unsigned chain[66],depth=0,p;
    c1XAnimRow_t *r;
    if (!tx || !tx->tree || n>=tx->tree->count || (half!=C1XANIM_SERVER && half!=C1XANIM_CLIENT) ||
        (mode!=C1XANIM_ZERO_ANCESTORS && mode!=C1XANIM_UNIT_ANCESTORS) ||
        !C1ATL14_Finite(blend) || blend<0) { C1XAnimFail(tx); return NULL; }
    p=n;
    while (p) {
        p=tx->tree->defs[p].parent;
        if (mode==C1XANIM_ZERO_ANCESTORS && C1XAnimRead(tx,p)) break;
        if (depth==65 || p>=tx->tree->count) { C1XAnimFail(tx); return NULL; }
        chain[depth++]=p;
    }
    while (depth) {
        float goal=mode==C1XANIM_UNIT_ANCESTORS ? 1.f : 0.f;
        const c1XAnimRow_t *old;
        p=chain[--depth];
        old=C1XAnimRead(tx,p);
        if (old && (half==C1XANIM_SERVER ? old->server.goalWeight : old->client.goalWeight)!=0) continue;
        if (!old && !C1XAnimInstall(tx,p)) return NULL;
        r=C1XAnimEdit(tx,p);
        if (!r || !C1ATL14_SetGoal(C1XAnimBank(r,half),goal,blend,1.f,p==0)) { C1XAnimFail(tx); return NULL; }
        /* 47DEAE..47DF1A: an ancestor setter passes zero notify args.
         * Server clears its registration; client only sets clientType. */
        if (half==C1XANIM_SERVER) {
            r->flag.token=0; r->flag.cursor=-1; r->flag.descendant=0; r->registrationGeneration=0;
        } else r->flag.clientType=0;
    }
    if (!C1XAnimRead(tx,n)) {
        if (!C1XAnimInstall(tx,n)) return NULL;
        if (!n) {
            r=C1XAnimEdit(tx,0);
            if (!r || !C1ATL14_SetGoal(C1XAnimBank(r,half),1,0,1,1)) { C1XAnimFail(tx); return NULL; }
        }
    }
    return C1XAnimEdit(tx,n);
}

static c1XAnimRow_t *C1XAnimEnsure(c1XAnimTxn_t *tx,unsigned n,c1XAnimHalf_t side,c1XAnimAncestors_t mode) {
    return C1XAnimEnsureTimed(tx,n,side,mode,0);
}

static int C1XAnimRemoveLeaf(c1XAnimTxn_t *tx,unsigned n) {
    const c1XAnimRow_t *old=C1XAnimRead(tx,n);
    c1XAnimRow_t *r;
    c1XAnimChange_t *entry;
    unsigned before,after;
    if (!old || old->firstChild!=C1XANIM_NONE) return C1XAnimFail(tx);
    before=old->prevSibling; after=old->nextSibling;
    if (n) {
        r=C1XAnimEdit(tx,tx->tree->defs[n].parent);
        if (!r) return 0;
        if (before==C1XANIM_NONE) r->firstChild=(uint16_t)after;
        if (after==C1XANIM_NONE) r->lastChild=(uint16_t)before;
        if (before!=C1XANIM_NONE) { r=C1XAnimEdit(tx,before); if (!r) return 0; r->nextSibling=(uint16_t)after; }
        if (after!=C1XANIM_NONE) { r=C1XAnimEdit(tx,after); if (!r) return 0; r->prevSibling=(uint16_t)before; }
    }
    entry=C1XAnimChange(tx,n);
    if (!entry) return 0;
    entry->present=0;
    return 1;
}

static int C1XAnimWeightNode(c1XAnimTxn_t *tx,unsigned n,float dt,int snap) {
    const c1XAnimRow_t *view=C1XAnimRead(tx,n);
    c1atl14Node_t value=view->server;
    unsigned child=view->firstChild;
    if (snap) { value.remaining=0; value.currentWeight=value.goalWeight; }
    else {
        value.oldPhase=value.phase; value.oldCycle=value.cycle;
        if (!C1ATL14_AdvanceWeightInner(&value,dt,&value)) return C1XAnimFail(tx);
    }
    if (memcmp(&value,&view->server,sizeof(value))) {
        c1XAnimRow_t *r=C1XAnimEdit(tx,n);
        if (!r) return 0;
        r->server=value;
    }
    snap=snap || (value.currentWeight==0 && value.goalWeight==0);
    while (child!=C1XANIM_NONE) {
        unsigned next=C1XAnimRead(tx,child)->nextSibling;
        if (!C1XAnimWeightNode(tx,child,dt,snap)) return 0;
        child=next;
    }
    view=C1XAnimRead(tx,n);
    if (view->firstChild==C1XANIM_NONE && !value.currentWeight && !value.goalWeight &&
        !view->client.currentWeight && !view->client.goalWeight) return C1XAnimRemoveLeaf(tx,n);
    return 1;
}

static int C1XAnimBegin(c1XAnimTxn_t *tx,float dt) {
    int ok;
    if (!tx || !tx->tree || tx->failed || tx->revision!=tx->tree->revision ||
        !C1ATL14_Finite(dt) || dt<0 || dt>60) return C1XAnimFail(tx);
    if (!C1XAnimRead(tx,0)) return 1;
#if defined(_MSC_VER) && defined(_M_IX86)
    { unsigned char saved[108],discard[108]; uint32_t mx,nearest=0x1f80; const unsigned short cw=0x027f;
      __asm fnsave saved
      __asm stmxcsr mx
      __asm fldcw cw
      __asm ldmxcsr nearest
      ok=C1XAnimWeightNode(tx,0,dt,0);
      __asm fnsave discard
      __asm ldmxcsr mx
      __asm frstor saved
    }
#else
    ok=C1XAnimWeightNode(tx,0,dt,0);
#endif
    return ok;
}

/* Post-snapshot 47B010..47B054: six stores. The previous server time
 * becomes the current client time. Client oldPhase/oldCycle and the common
 * registration are untouched. This boundary executes no notetracks. */
static int C1XAnimPublishNode(c1XAnimTree_t *tree,unsigned ordinal) {
    c1XAnimRow_t *row=tree->rows+tree->slots[ordinal];
    c1atl14Node_t next=row->client;
    unsigned child=row->firstChild;
    int changed;
    next.phase=row->server.oldPhase;
    next.cycle=row->server.oldCycle;
    next.goalWeight=row->server.goalWeight;
    next.rate=row->server.rate;
    next.remaining=row->server.remaining;
    next.currentWeight=row->server.currentWeight;
    changed=memcmp(&row->client,&next,sizeof(next))!=0;
    if (changed) row->client=next;
    while (child!=C1XANIM_NONE) {
        changed|=C1XAnimPublishNode(tree,child);
        child=tree->rows[tree->slots[child]].nextSibling;
    }
    return changed;
}

/* A snapshot was accepted. GAME owns the main thread, topology and both
 * validated clock banks for this whole traversal. No allocation, script or
 * tree mutation can interrupt the transfer. Invalidate external proposals
 * once if any client clock changed. */
static int C1XAnimPublish(c1XAnimTree_t *tree) {
    if (!tree || !tree->slots || tree->revision==UINT64_MAX) return 0;
    if (tree->slots[0] && C1XAnimPublishNode(tree,0)) ++tree->revision;
    return 1;
}

static int C1XAnimValidClock(const c1atl14Node_t *n) {
    return C1ATL14_Finite(n->phase) && n->phase>=0 && n->phase<=1 &&
        C1ATL14_Finite(n->oldPhase) && n->oldPhase>=0 && n->oldPhase<=1 &&
        C1ATL14_Finite(n->currentWeight) && n->currentWeight>=0 && n->currentWeight<=1 &&
        C1ATL14_Finite(n->goalWeight) && n->goalWeight>=0 && n->goalWeight<=1 &&
        C1ATL14_Finite(n->remaining) && n->remaining>=0 &&
        C1ATL14_Finite(n->rate) && n->rate>=0 && n->rate<=100 && n->cycle<=65535 && n->oldCycle<=65535;
}

/* Includes the instance, allocated ordinal index, and allocated physical
 * slots (including the sentinel and spare capacity). Excludes the shared
 * immutable definition and implementation-dependent allocator bookkeeping. */
static size_t C1XAnimOwnedBytes(const c1XAnimTree_t *t) {
    return t ? sizeof(*t)+t->count*sizeof(*t->slots)+(t->rows?(t->capacity+1)*sizeof(*t->rows):0) : 0;
}

static size_t C1XAnimTxnBytes(const c1XAnimTxn_t *tx) {
    return tx ? sizeof(*tx)+(tx->capacity>8?tx->capacity*(sizeof(*tx->changes)+2*sizeof(*tx->table)):0) : 0;
}

/* Reserve all installation storage before touching authoritative state.
 * Empty physical slots use nextSibling as a free link; generation=0.
 * A freed/recreated ordinal obtains a fresh generation even in one txn. */
static int C1XAnimApply(c1XAnimTxn_t *tx) {
    c1XAnimTree_t *t;
    unsigned i,need,adds=0;
    int changedPose=0;
    if (!tx || !(t=tx->tree) || tx->failed || tx->revision!=t->revision || t->revision==UINT64_MAX) return C1XAnimFail(tx);
    need=t->live;
    for (i=0;i<tx->count;++i) {
        const c1XAnimChange_t *e=tx->changes+i;
        unsigned slot=t->slots[e->ordinal];
        const c1XAnimRow_t *r=&e->row;
        const c1XAnimRow_t *prior=slot && !e->created ? t->rows+slot : NULL;
        int old=slot!=0;
        if (e->present && (r->ordinal!=e->ordinal ||
            (e->created ? (r->slot || r->generation) : (!old || r->slot!=slot || r->generation!=t->rows[slot].generation)) ||
            ((!prior || memcmp(&r->server,&prior->server,sizeof(r->server))) && !C1XAnimValidClock(&r->server)) ||
            ((!prior || memcmp(&r->client,&prior->client,sizeof(r->client))) && !C1XAnimValidClock(&r->client)) ||
            r->flag.cursor< -1 || r->flag.cursor>255 || r->flag.descendant>=t->count)) return C1XAnimFail(tx);
        /* The model-space sampler observes current weight and the phase of
         * contributing leaves. Registrations, client publication and future
         * goals alone do not invalidate a calculated bone. */
        if (!changedPose) {
            const c1atl14Node_t *before=old?&t->rows[slot].server:NULL;
            uint32_t weight=0,next=0;
            if(before)memcpy(&weight,&before->currentWeight,sizeof(weight));
            if(e->present)memcpy(&next,&r->server.currentWeight,sizeof(next));
            changedPose=weight!=next || ((next&UINT32_C(0x7fffffff)) &&
                         !t->defs[e->ordinal].children && before &&
                         memcmp(&before->phase,&r->server.phase,sizeof(before->phase)));
        }
        if (e->present && (!old || e->created)) { ++adds; ++need; }
        if (old && (!e->present || e->created)) --need;
    }
    if ((changedPose && t->serverPoseRevision==UINT64_MAX) || need>t->count || (uint64_t)adds>UINT64_MAX-t->serial) return C1XAnimFail(tx);
    if (need>t->capacity) {
        unsigned size=t->capacity ? 2*t->capacity : 8;
        c1XAnimRow_t *grown;
        if (size<need) size=need;
        if (size>t->count) size=t->count;
        grown=realloc(t->rows,(size+1)*sizeof(*grown));
        if (!grown) return C1XAnimFail(tx);
#ifdef C1_ACTOR_STORAGE_ISSUED
        C1_ACTOR_STORAGE_ISSUED(grown,(size+1)*sizeof(*grown));
#endif
        t->rows=grown; t->capacity=size;
    }
    for (i=0;i<tx->count;++i) {
        const c1XAnimChange_t *e=tx->changes+i;
        unsigned n=e->ordinal, slot=t->slots[n];
        if (slot && (!e->present || e->created)) {
            t->rows[slot].generation=0;
            t->rows[slot].nextSibling=(uint16_t)t->freeHead;
            t->freeHead=slot; t->slots[n]=0;
        }
    }
    for (i=0;i<tx->count;++i) {
        c1XAnimChange_t *e=tx->changes+i;
        unsigned n=e->ordinal, slot=t->slots[n];
        if (!e->present) continue;
        if (!slot) {
            if (t->freeHead) { slot=t->freeHead; t->freeHead=t->rows[slot].nextSibling; }
            else slot=++t->high;
            t->slots[n]=(uint16_t)slot;
            e->row.slot=(uint16_t)slot; e->row.generation=++t->serial;
        }
        t->rows[slot]=e->row;
    }
    t->live=need;
    if (changedPose) ++t->serverPoseRevision;
    if (tx->count) ++t->revision;
    /* Retain the touched ordinals until the owner publishes its sidecars. */
    tx->failed=1;
    return 1;
}

static int C1XAnimCommit(c1XAnimTxn_t *tx) {
    if (!C1XAnimApply(tx)) return 0;
    C1XAnimDiscard(tx);
    return 1;
}

#endif
