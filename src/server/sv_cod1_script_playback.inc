/* Internal ENGINE storage for script trees. The two bindings contain
 * per-DObj regions. The tree alone owns the mutable nodes and their names.
 * No owner or string here borrows VM or GAME memory. */
#include "../qcommon/cod1_actor_tree_clock14.h"
#include "../qcommon/cod1_actor_flagged_leaf14.h"

typedef struct {
    uint64_t runtime, program, catalog;
    unsigned index;
} cdScriptSpace_t;

typedef struct {
    c1atl14Node_t nodes[32];
    c1afl14State_t flags[32];
} cdScriptNodes_t;

struct cdPlayback_s {
    uint64_t cursor;
    unsigned activeClip,stepped,pending,prepared;
    int prepareTime,startTime;
    int time;
    cdScriptSpace_t space;
    cdScriptNodes_t state;
    /* Local tokens, 1..nodes. Same spelling shares one allocation.
     * Each occupied entry is retained by at least one node of this tree. */
    char *names[32];
};

static void CDP_Destroy(cdPlayback_t *p) {
    unsigned i;
    if (!p) return;
    for (i=0;i<32;++i) if (p->names[i]) Z_Free(p->names[i]);
    Z_Free(p);
}

static int CDP_SameSpace(const cdScriptSpace_t *a,const cdScriptSpace_t *b) {
    return a->runtime==b->runtime && a->program==b->program &&
        a->catalog==b->catalog && a->index==b->index;
}

/* Private synchronous access. The caller must additionally prove live VM
 * identity and command or clock authority. No callback across a borrow. */
static cdTree_t *CDP_Current(const cod1SpatialActorKey_t *key,uint64_t serial,
        uint64_t revision,uint64_t definition,unsigned nodes,int time,
        const cdScriptSpace_t *space) {
    const cdTreeSlot_t *s;
    const cod1DObjInstance_t *m;
    svCod1DObjFrameWork_t work=SV_Cod1DObjFrameWorkCurrent();
    if (!work.generation || work.gameTime!=time || cod1DObjBuildBusy ||
        !space || !space->runtime || !space->program || !space->catalog ||
        !space->index || space->index>65535 || !key || !CS_KeyValid(key) ||
        key->slot<MAX_CLIENTS || !definition || !revision || !serial || !nodes || nodes>32)
        return NULL;
    s=cdTrees+key->slot;
    m=s->server.model;
    /* The caller checks the model role and its resources before use. A
     * vehicle owns its DObj directly and has no script_model registration. */
    if (!s->owner || s->server.tree!=s->owner || !m ||
        cod1DObjInstances[key->slot]!=m || !CD_Associated(m) ||
        (s->script && (s->script!=m->entity || s->scriptIndex!=s->script->s.modelindex ||
                       !CS_KeyEqual(key,&s->scriptKey))) ||
        !CS_KeyEqual(key,&s->owner->key) ||
        !CS_KeyEqual(key,&m->key) || m->serial!=serial || s->revision!=revision ||
        s->owner->definition!=definition || s->owner->nodes!=nodes ||
        (s->owner->playback && !CDP_SameSpace(space,&s->owner->playback->space)))
        return NULL;
    return s->owner;
}

static void CDP_Read(const cdTree_t *tree,cdScriptNodes_t *state) {
    unsigned i;
    if (tree->playback) {
        *state=tree->playback->state;
        return;
    }
    memset(state,0,sizeof(*state));
    for (i=0;i<tree->nodes;++i) state->flags[i].cursor=-1;
}

static unsigned CDP_Token(const cdTree_t *tree,const char *name) {
    const cdPlayback_t *p=tree->playback;
    unsigned i,empty=0;
    if (!name || !name[0] || !memchr(name,0,128)) return 0;
    if (!p) return 1;
    for (i=0;i<tree->nodes;++i) {
        if (!p->names[i]) {
            if (!empty) empty=i+1;
        } else if (!strcmp(p->names[i],name)) return i+1;
    }
    return empty;
}

/* Commit a validated private clock/command result. Only a command can
 * introduce one new name. No update on reservation/allocation failure. */
static int CDP_Commit(cdTree_t *tree,const cdScriptSpace_t *space,
        const cdScriptNodes_t *state,unsigned token,const char *name) {
    cdPlayback_t *p=tree->playback;
    unsigned i,used=0;
    char *fresh=NULL;
    if ((p && !CDP_SameSpace(space,&p->space)) ||
        (token ? token!=CDP_Token(tree,name) : name!=NULL)) return 0;
    for (i=0;i<tree->nodes;++i) {
        unsigned id=state->flags[i].token;
        if (!id) continue;
        if (id>tree->nodes || (id!=token && (!p || !p->names[id-1]))) return 0;
        used|=1u<<(id-1);
    }
    if (token) {
        if (!(used&(1u<<(token-1)))) return 0;
        if (!p || !p->names[token-1]) {
            size_t bytes=strlen(name)+1;
            fresh=Z_Malloc((int)bytes);
            if (!fresh) return 0;
            memcpy(fresh,name,bytes);
        }
    }
    if (!p) {
        p=Z_Malloc(sizeof(*p));
        if (!p) {
            if (fresh) Z_Free(fresh);
            return 0;
        }
        memset(p,0,sizeof(*p));
        p->space=*space;
        tree->playback=p;
    }
    if (fresh) p->names[token-1]=fresh;
    p->state=*state;
    for (i=0;i<tree->nodes;++i) if (p->names[i] && !(used&(1u<<i))) {
        Z_Free(p->names[i]);
        p->names[i]=NULL;
    }
    return 1;
}
