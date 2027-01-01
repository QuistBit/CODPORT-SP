/* Allocation authority for models and origins born through the real GSC spawn host.
 * This receipt certifies lifetime only, never a model resource, pose, collision
 * or method result. Motion and model changes retain identity; free/reuse and
 * an observed role change cannot revive a former thread. */
typedef struct {GscEntityRef owner;int born,broken,kind;unsigned nativeContents;int loading,releasing,editing;float angleLerpRate;cod1ScriptParts_t parts;GscTreeModel tree;GscScriptPlayback playback;} ScriptModelThreadOwner;
static ScriptModelThreadOwner scriptModelThreads[MAX_GENTITIES];
static int recordVisiting;
/* One bit per allocated tree with a clock. Membership outlives STOP.
 * Read the next word afresh after a callback, including on the same slot. */
static uint32_t scriptPlaying[(MAX_GENTITIES+31)/32];
static void ScriptPlayingSet(unsigned slot,int enabled){
    uint32_t mask=1u<<(slot&31);
    if(enabled)scriptPlaying[slot>>5]|=mask;
    else scriptPlaying[slot>>5]&=~mask;
}
int G_Cod1ScriptPlayingSet(const GscEntityRef *ref,GscTreeModel *model) {
    if(!G_Cod1ScriptTreeCurrent(ref,model))return 0;
    ScriptPlayingSet(ref->slot,scriptModelThreads[ref->slot].playback.cursor!=0);
    return 1;
}
/* Returns one slot, zero at the end or -1 on a stale membership. */
int G_Cod1ScriptPlayingNext(unsigned first,GscEntityRef *out){
    unsigned i;
    if(!out || level.num_entities<0 || level.num_entities>MAX_GENTITIES)return -1;
    for(i=first;i<(unsigned)level.num_entities;){
        unsigned bit=i&31;
        uint32_t word=scriptPlaying[i>>5]>>bit;
        ScriptModelThreadOwner *r;
        if(!word){i+=32-bit;continue;}
        while(!(word&1)){++i;word>>=1;}
        if(i>=(unsigned)level.num_entities)break;
        r=scriptModelThreads+i;
        if(!r->playback.cursor || r->owner.slot!=i || !G_Cod1ScriptTreeCurrent(&r->owner,&r->tree))return -1;
        if(r->tree.topology){*out=r->owner;return 1;}
        ++i;
    }
    return 0;
}
GscTreeModel *G_Cod1ScriptTreePlaying(const GscEntityRef *ref){
    ScriptModelThreadOwner *r;
    if(!ref || ref->slot>=MAX_GENTITIES)return NULL;
    r=scriptModelThreads+ref->slot;
    return r->playback.cursor && r->tree.topology && G_Cod1ScriptTreeCurrent(ref,&r->tree)?&r->tree:NULL;
}
static int ScriptModelThreadKind(const gentity_t *e){
    if(!e->classname||e->client||e->aiCharacter||e->r.bmodel||!C1SM_ScriptHull(e)||e->neverFree||
       e->s.eType!=ET_GENERAL||e->touch||e->use)return 0;
    if(!strcmp(e->classname,"script_model")&&e->s.density==COD1_SCRIPT_MODEL_NET_MARKER)return 1;
    if(!strcmp(e->classname,"script_origin")&&!e->r.contents&&!e->s.density&&!e->s.modelindex&&(!e->model||!e->model[0]))return 2;
    return 0;
}
static int ScriptModelThreadBody(const GscEntityRef *ref){
    if(!ref||!ActorOwnerAllowed(ref,0))return 0;
    return ScriptModelThreadKind(g_entities+ref->slot);
}
/* A placed model may own an explicitly selected tree without acquiring
 * a dynamic spawn receipt or the corresponding thread and hull rights. */
enum { SCRIPT_TREE_PLACED = 4 };
/* Use the same receiver roles for BSP and spawned objects (1 model,
 * 2 origin). Only the BSP constructor records a placed role. This does
 * not register a dynamic tree or make a model out of an origin. */
int G_Cod1PlacedModelThreadRole(const GscEntityRef *ref){
    const ScriptModelThreadOwner *dynamic;
    if(!G_Cod1EntitySameAllocation(ref) || ref->slot<MAX_CLIENTS ||
       ref->slot>=ENTITYNUM_MAX_NORMAL)return 0;
    dynamic=scriptModelThreads+ref->slot;
    if((dynamic->born || (dynamic->tree.key.lease && dynamic->kind!=SCRIPT_TREE_PLACED)) &&
       !memcmp(&dynamic->owner,ref,sizeof(*ref)))return 0;
    if(level.spawning)return ScriptModelThreadKind(g_entities+ref->slot);
    return ScriptModelThreadBody(ref);
}
/* Spawned sound_blend objects also own entity threads. A same-name
 * vehicle child has no script birth and must never acquire this role. */
static int ScriptBlendBody(const GscEntityRef *ref){
    const gentity_t *e;
    if(!ref||ref->slot<MAX_CLIENTS||ref->slot>=ENTITYNUM_MAX_NORMAL||!ActorOwnerAllowed(ref,0))return 0;
    e=g_entities+ref->slot;
    return e->classname&&!strcmp(e->classname,"sound_blend")&&!e->client&&!e->aiCharacter&&!e->item&&
        !e->r.bmodel&&!e->r.contents&&(e->r.svFlags&SVF_NOCLIENT)&&!e->neverFree&&
        !e->model&&!e->s.modelindex&&!e->s.density&&!e->s.solid&&!e->touch&&!e->use&&
        e->s.eType==ET_GENERAL&&e->s.pos.trType==TR_STATIONARY&&e->s.apos.trType==TR_STATIONARY;
}
static void ScriptModelThreadBorn(const GscEntityRef *ref){
    ScriptModelThreadOwner *row;int kind;
    if(!ref||ref->slot>=MAX_GENTITIES)return;
    kind=ScriptModelThreadBody(ref);
    if(kind==1&&g_entities[ref->slot].r.contents)return; /* fake AI requires a prior birth */
    if(!kind){
        if(!ScriptBlendBody(ref))return;
        kind=3;
    }
    row=scriptModelThreads+ref->slot;
    /* A second birth cannot replace/revive an existing receipt for this allocation. */
    if((row->born||row->kind==SCRIPT_TREE_PLACED)&&!memcmp(&row->owner,ref,sizeof(*ref)))return;
    memset(row,0,sizeof(*row));row->owner=*ref;row->born=1;row->kind=kind;row->nativeContents=kind==1?C1SM_MODEL_CONTENTS:0;
    row->angleLerpRate=540.f;
}
static int ScriptModelThreadCurrent(const GscEntityRef *ref,uint64_t serial){
    ScriptModelThreadOwner *row;
    if(!ref||!serial||serial!=ref->generation||ref->slot>=MAX_GENTITIES)return 0;
    row=scriptModelThreads+ref->slot;
    if(!row->born||row->broken||memcmp(&row->owner,ref,sizeof(*ref)))return 0;
    if((row->kind==3?!ScriptBlendBody(ref):ScriptModelThreadBody(ref)!=row->kind)||
       (row->kind==1&&((row->nativeContents==C1SM_DRONE_CONTENTS)!=
           (g_entities[ref->slot].r.contents==C1SM_DRONE_CONTENTS)))){
        row->broken=1;return 0;
    }
    return 1;
}

int G_Cod1SoundBlendCurrent(const GscEntityRef *ref){
    return ref&&ref->slot<MAX_GENTITIES&&scriptModelThreads[ref->slot].kind==3&&
        ScriptModelThreadCurrent(ref,ref->generation);
}
/* Only the native map binding receives the allocation lifetime check. */
void G_Cod1BindReadOnlyScriptModel(GscReadOnlyContext *context){
    if(context)context->script_model_current=ScriptModelThreadCurrent;
}

/* Each registration has one stable owner until explicit free or map reset.
 * A valid lease can outlive a removed model and may precede the first model. */
static uint64_t scriptModelSerial,scriptModelScene;
static int ScriptTreeRelease(const GscEntityRef *ref) {
    ScriptModelThreadOwner *r;
    cod1DObjFree_t q={0};
    uint64_t lease;
    if (!ref || ref->slot>=MAX_GENTITIES) return 0;
    r=scriptModelThreads+ref->slot;
    if (!r->tree.key.lease || memcmp(ref,&r->owner,sizeof(*ref))) return 1;
    q.version=COD1_DOBJ_VERSION;q.bytes=sizeof(q);q.key=r->tree.key;
    lease=q.key.lease;
    if (r->releasing) return 0;
    r->releasing=1;
    if (trap_Cod1DObjFree(&q)!=COD1_DOBJ_OK) {
        if (r->tree.key.lease==lease) r->releasing=0;
        return 0;
    }
    if (r->tree.key.lease!=lease || memcmp(ref,&r->owner,sizeof(*ref))) return 0;
    memset(&r->tree,0,sizeof(r->tree));
    ScriptPlayingSet(ref->slot,0);
    memset(&r->playback,0,sizeof(r->playback));
    memset(&r->parts,0,sizeof(r->parts));
    r->releasing=r->loading=0;
    return 1;
}

static int ScriptTreeOwnerCurrent(const GscEntityRef *ref) {
    const ScriptModelThreadOwner *r;
    if(!ref||ref->slot>=MAX_GENTITIES)return 0;
    r=scriptModelThreads+ref->slot;
    if(r->kind!=SCRIPT_TREE_PLACED)
        return ScriptModelThreadCurrent(ref,ref->generation)&&r->kind==1;
    return !r->born&&!r->broken&&!memcmp(ref,&r->owner,sizeof(*ref))&&
        r->tree.key.lease&&r->tree.key.epoch==ref->epoch&&
        r->tree.key.slot==ref->slot&&r->tree.key.generation==ref->generation&&
        G_Cod1PlacedModelThreadCurrent(ref,ref->generation)&&
        ScriptModelThreadKind(g_entities+ref->slot)==1;
}

static int ScriptTreeRefresh(const GscEntityRef *ref,ScriptModelThreadOwner *r) {
    cod1ScriptComposition_t request={0};
    cod1ScriptModelRequest_t *q=&request.base;
    cod1ScriptModelResult_t out={0};
    GscTreeModel previous=r->tree;
    gentity_t *ent;
    int status,frame=level.framenum;
    if (r->loading || r->releasing || !r->tree.key.lease || !G_Cod1ScriptFrameEntered() ||
        !ScriptTreeOwnerCurrent(ref)) return 0;
    ent=g_entities+ref->slot;
    q->version=COD1_TREE_API;q->bytes=sizeof(*q);q->key=r->tree.key;
    q->gameTime=level.time;q->topology=r->tree.topology;q->expected=r->tree.revision;
    q->modelIndex=ent->s.modelindex;
    if (q->modelIndex) {
        if (!ent->model || strlen(ent->model)>=sizeof(q->path)) return 0;
        strcpy(q->path,ent->model);
    } else if (ent->model && ent->model[0]) return 0;
    if (r->parts.count) {
        if (r->parts.count>=COD1_DOBJ_MODELS_MAX) return 0;
        q->version=COD1_SCRIPT_COMPOSITION_API;q->bytes=sizeof(request);
        request.parts=r->parts;
    }
    r->loading=1;
    scriptModelScene=ref->epoch;
    status=trap_Cod1DObjScriptModel(q,&out);
    if (!r->loading || r->tree.key.lease!=q->key.lease ||
        memcmp(&r->owner,ref,sizeof(*ref))) return 0;
    r->loading=0;
    if (status!=COD1_DOBJ_OK || !G_Cod1ScriptFrameEntered() ||
        level.time!=q->gameTime || level.framenum!=frame ||
        !ScriptTreeOwnerCurrent(ref) ||
        memcmp(&r->parts,&request.parts,sizeof(r->parts)) ||
        (unsigned)ent->s.modelindex!=q->modelIndex ||
        strcmp(ent->model ? ent->model : "",q->path) ||
        out.version!=COD1_TREE_API || out.bytes!=sizeof(out) ||
        !out.frame || out.revision<=q->expected || (!!q->modelIndex != !!out.topology)) {
        if (status!=COD1_DOBJ_OK && !q->expected) memset(&r->tree,0,sizeof(r->tree));
        r->broken=1;
        return 0;
    }
    r->tree.topology=out.topology;r->tree.revision=out.revision;
    return G_Cod1ScriptRelink(ref,&previous) && level.time==q->gameTime &&
        level.framenum==frame && G_Cod1ScriptFrameEntered() &&
        G_Cod1ScriptTreeCurrent(ref,&r->tree) && r->tree.key.lease==q->key.lease &&
        r->tree.revision==out.revision && !memcmp(&r->parts,&request.parts,sizeof(r->parts));
}

int G_Cod1ScriptTreeCurrent(const GscEntityRef *ref,const GscTreeModel *model) {
    ScriptModelThreadOwner *r;
    if (!model || !ScriptTreeOwnerCurrent(ref)) return 0;
    r=scriptModelThreads+ref->slot;
    return &r->tree==model && !r->loading && !r->releasing &&
        model->key.lease && model->revision && model->script &&
        (!!model->topology == !!g_entities[ref->slot].s.modelindex);
}
/* Both SetModel and the tree selector may be first. Reserve only the
 * identity here. The first refresh publishes the actual fields once. */
static int ScriptTreeBeginLease(const GscEntityRef *ref,ScriptModelThreadOwner *r) {
    if (r->tree.key.lease || scriptModelSerial==UINT64_MAX) return 0;
    r->tree.key.epoch=ref->epoch;r->tree.key.generation=ref->generation;
    r->tree.key.slot=ref->slot;r->tree.key.lease=++scriptModelSerial;r->tree.script=1;
    return 1;
}
GscScriptPlayback *G_Cod1ScriptPlayback(const GscEntityRef *ref,const GscTreeModel *model) {
    if (!G_Cod1ScriptTreeCurrent(ref,model)) return NULL;
    return &scriptModelThreads[ref->slot].playback;
}
/* An animation goal is not permission to construct a DObj, select a
 * tree or displace its normal record. Borrow only a previous selection. */
GscTreeModel *G_Cod1ScriptTreeBound(const GscEntityRef *ref) {
    ScriptModelThreadOwner *r;
    if (!ref || ref->slot>=MAX_GENTITIES || !G_Cod1ScriptFrameEntered()) return NULL;
    r=scriptModelThreads+ref->slot;
    if (!r->tree.topology || r->editing || !G_Cod1ScriptTreeCurrent(ref,&r->tree)) return NULL;
    return &r->tree;
}
GscTreeModel *G_Cod1ScriptTreeSelected(const GscEntityRef *ref) {
    GscTreeModel *model=G_Cod1ScriptTreeBound(ref);
    return model && scriptModelThreads[ref->slot].playback.space.definition ? model : NULL;
}
GscTreeModel *G_Cod1ScriptTreeAcquire(const GscEntityRef *input) {
    GscEntityRef ref;
    ScriptModelThreadOwner *r;
    if (!input || !G_Cod1ScriptFrameEntered()) return NULL;
    ref=*input;
    if (!ScriptModelThreadCurrent(&ref,ref.generation)) return NULL;
    r=scriptModelThreads+ref.slot;
    if (r->kind!=1 || r->loading || r->releasing) return NULL;
    if (!r->tree.key.lease) {
        if (!ScriptTreeBeginLease(&ref,r)) return NULL;
        if (!ScriptTreeRefresh(&ref,r)) {
            if (!r->tree.revision && !memcmp(&r->owner,&ref,sizeof(ref)) && !r->broken)
                memset(&r->tree,0,sizeof(r->tree));
            return NULL;
        }
    }
    return G_Cod1ScriptTreeCurrent(&ref,&r->tree) ? &r->tree : NULL;
}

/* A selector, part edit or first tag query may start a placed model lease.
 * A clear or a playback command can only reuse the existing lease. */
GscTreeModel *G_Cod1ScriptTreeSelectAcquire(const GscEntityRef *input,int select) {
    GscEntityRef ref;
    ScriptModelThreadOwner *r;
    const gentity_t *body;
    if(!input||input->slot>=MAX_GENTITIES)return NULL;
    ref=*input;r=scriptModelThreads+ref.slot;
    if(r->born&&!memcmp(&r->owner,&ref,sizeof(ref)))return G_Cod1ScriptTreeAcquire(input);
    if(!G_Cod1ScriptFrameEntered()||r->loading||r->releasing||r->editing)return NULL;
    if(r->tree.key.lease)
        return r->kind==SCRIPT_TREE_PLACED&&G_Cod1ScriptTreeCurrent(&ref,&r->tree)?&r->tree:NULL;
    if(!select||(!memcmp(&r->owner,&ref,sizeof(ref))&&r->broken)||
       !G_Cod1PlacedModelThreadCurrent(&ref,ref.generation))return NULL;
    body=g_entities+ref.slot;
    if(ScriptModelThreadKind(body)!=1||body->s.modelindex<=0||body->s.modelindex>=MAX_MODELS||
       !body->model||!*body->model||strlen(body->model)>=sizeof(((cod1ScriptModelRequest_t*)0)->path))return NULL;
    memset(r,0,sizeof(*r));r->owner=ref;r->kind=SCRIPT_TREE_PLACED;
    if(!ScriptTreeBeginLease(&ref,r))return NULL;
    if(!ScriptTreeRefresh(&ref,r)){
        if(!r->tree.revision&&!memcmp(&r->owner,&ref,sizeof(ref))&&!r->broken)
            memset(&r->tree,0,sizeof(r->tree));
        return NULL;
    }
    return G_Cod1ScriptTreeCurrent(&ref,&r->tree)?&r->tree:NULL;
}

/* Caller owns the script action or entity update. This read does not
 * acquire a slot, load files or grant any script mutation authority. */
static int ScriptTagQuery(const GscEntityRef *ref,const GscTreeModel *model,
        const char *name,int expected,cod1ScriptTagResult_t *result,
        const GscEntityRef *child,uint64_t turn,int *missing) {
    int status;
    cod1ScriptTagRequest_t in={0};
    cod1ScriptTagResult_t out;
    GscTreeModel seal;
    GscEntityRef owner;
    GscScriptPlayback *play;
    const gentity_t *entity;
    int frame=level.framenum;
    if (!ref || !model || !result || !name || !*name || expected< -1 || expected>=128 ||
        strlen(name)>=sizeof(in.name) || (turn ? (expected<0 || G_Cod1LinkReadStamp(child)!=turn) : !G_Cod1ScriptFrameEntered()) ||
        !(play=G_Cod1ScriptPlayback(ref,model)) || !model->topology ||
        ref->slot>=MAX_GENTITIES) return 0;
    seal=*model;owner=*ref;
    entity=g_entities+owner.slot;
    if (!entity->model || !entity->s.modelindex || strlen(entity->model)>=sizeof(in.model.path)) return 0;
    in.version=COD1_SCRIPT_TAG_API;in.bytes=sizeof(in);
    in.model.version=COD1_TREE_API;in.model.bytes=sizeof(in.model);
    in.model.gameTime=level.time;in.model.key=seal.key;
    in.model.topology=seal.topology;in.model.expected=seal.revision;
    in.model.modelIndex=entity->s.modelindex;
    strcpy(in.model.path,entity->model);
    in.cursor=play->cursor;in.space=play->space;in.expectedIndex=expected;
    strcpy(in.name,name);
    status=trap_Cod1DObjScriptTag(&in,&out);
    if ((status!=COD1_DOBJ_OK && !(missing && expected==-1 && status==COD1_DOBJ_TAG_ABSENT)) ||
        (turn ? (expected<0 || G_Cod1LinkReadStamp(child)!=turn) : !G_Cod1ScriptFrameEntered()) || level.time!=in.model.gameTime || level.framenum!=frame ||
        memcmp(&owner,ref,sizeof(owner)) || play!=G_Cod1ScriptPlayback(&owner,model) ||
        memcmp(model,&seal,sizeof(seal)) || play->cursor!=in.cursor ||
        memcmp(&play->space,&in.space,sizeof(in.space)) ||
        (unsigned)entity->s.modelindex!=in.model.modelIndex || !entity->model ||
        strcmp(entity->model,in.model.path) ||
        out.version!=in.version || out.bytes!=sizeof(out) || !out.frame ||
        out.topology!=seal.topology || out.revision!=seal.revision ||
        out.hasMatrix!=(unsigned)(expected>=0) ||
        (expected>=0 && expected!=out.index)) return 0;
    if (status==COD1_DOBJ_TAG_ABSENT) {
        if (out.index==-1)*missing=1;
        return 0;
    }
    if (out.index<0 || out.index>=128)return 0;
    *result=out;
    return 1;
}

static int ScriptTagRead(const GscEntityRef *ref,const GscTreeModel *model,
        const char *name,int expected,cod1ScriptTagResult_t *result,
        const GscEntityRef *child,uint64_t turn) {
    return ScriptTagQuery(ref,model,name,expected,result,child,turn,NULL);
}

int G_Cod1ScriptTag(const GscEntityRef *ref,const GscTreeModel *model,
        const char *name,int expected,cod1ScriptTagResult_t *result) {
    return ScriptTagRead(ref,model,name,expected,result,NULL,0);
}

int G_Cod1ScriptFxTag(const GscEntityRef *ref,const GscTreeModel *snapshot,
        const char *name,int expected,cod1ScriptTagResult_t *result) {
    GscTreeModel *model=G_Cod1ScriptTreeBound(ref);
    int missing=0;
    if(!model || !snapshot || memcmp(model,snapshot,sizeof(*model)))return 0;
    if(ScriptTagQuery(ref,model,name,expected,result,NULL,0,&missing))return 1;
    return missing?-1:0;
}

/* A model starts at C4=2080 and only makeFakeAI adds 8000.
 * A script_origin or sound_blend retains zero. No geometry grant. */
int G_Cod1RuntimeScriptContents(const GscEntityRef*ref){
 const ScriptModelThreadOwner*r;
 if(!ref||!ScriptModelThreadCurrent(ref,ref->generation))return -1;
 r=scriptModelThreads+ref->slot;
 if((r->kind!=1&&r->kind!=2&&r->kind!=3)||r->nativeContents!=(r->kind==1?
    (g_entities[ref->slot].r.contents==C1SM_DRONE_CONTENTS?C1SM_DRONE_CONTENTS:C1SM_MODEL_CONTENTS):0))return -1;
 return (int)r->nativeContents;
}
/* Callers providing writable storage must prove it before the live body
 * check. Movement reads the same result by value, including valid zero. */
int G_Cod1RuntimeScriptMask(const GscEntityRef*ref,unsigned*out){
 int contents;
 if(!ref||!out||G_Cod1EntityStorageProtected(out,sizeof(*out))||
    ActorOverlap(out,sizeof(*out),scriptModelThreads,sizeof(scriptModelThreads)))return 0;
 contents=G_Cod1RuntimeScriptContents(ref);
 if(contents<0)return 0;
 *out=(unsigned)contents;
 return 1;
}
