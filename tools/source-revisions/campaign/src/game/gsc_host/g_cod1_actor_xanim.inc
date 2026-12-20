/* The GAME instance outlives a call or a private command workspace. Ordinals
 * are resource IDs. A change of actor generation never inherits clock rows. */
#include "../../qcommon/cod1_xanim_instance.h"

typedef struct {
    c1XAnimTree_t tree;
    uint64_t identity, importedRevision;
    int importChecked, closureBaseValid, commandBaseValid;
    cod1ActorLease_t lease;
} C1ActorXAnim;

static C1ActorXAnim cod1ActorXAnim[COD1_ACTOR_CAPACITY];
static int cod1NativeAnimEnabled;
static int cod1NativeDObjEnabled;

static void ActorReserveRetire(unsigned index);
static void ActorXAnimRetire(unsigned index) {
    C1ActorXAnim *owner = cod1ActorXAnim + index;
    ActorReserveRetire(index);
    C1XAnimDestroy(&owner->tree);
    owner->identity = owner->importedRevision = 0;
    owner->importChecked = owner->closureBaseValid = owner->commandBaseValid = 0;
    memset(&owner->lease, 0, sizeof(owner->lease));
}

static int ActorXAnimStoragePrivate(unsigned index, const void *p, size_t n) {
    const c1XAnimTree_t *t = &cod1ActorXAnim[index].tree;
    return t->slots && (ActorOverlap(p,n,t->slots,t->count*sizeof(*t->slots)) ||
            (t->rows && ActorOverlap(p,n,t->rows,(t->capacity+1)*sizeof(*t->rows))));
}

/* A private dense command copy has no certified row index. A newly imported
 * or reordered native proposal may only select its own tree/revision. */
typedef struct {
    const c1XAnimTree_t *tree;
    const c1XAnimTxn_t *tx;
} C1ActorXAnimView;

static int ActorXAnimClosureView(const C1GARecord *r,const c1XAnimTxn_t *tx,C1ActorXAnimView *v) {
    const C1ActorXAnim *owner;
    if (!cod1NativeAnimEnabled || !r || !r->used || !r->nodes || !r->notify ||
        r->lease.actorIndex>=COD1_ACTOR_CAPACITY || r!=cod1GenericActors+r->lease.actorIndex) return 0;
    owner=cod1ActorXAnim+r->lease.actorIndex;
    if (!owner->closureBaseValid || owner->importedRevision!=r->revision ||
        owner->identity!=r->notify->ownerIdentity || memcmp(&owner->lease,&r->lease,sizeof(r->lease)) ||
        (tx && (tx->failed || tx->tree!=&owner->tree || tx->revision!=owner->tree.revision))) return 0;
    v->tree=&owner->tree;v->tx=tx;
    return 1;
}

static const c1XAnimRow_t *ActorXAnimViewRow(const C1ActorXAnimView *v,unsigned n) {
    return v->tx ? C1XAnimRead(v->tx,n) : C1XAnimGet(v->tree,n);
}

static unsigned ActorXAnimClosureFirst(const C1ActorXAnimView *v) {
    return !v || ActorXAnimViewRow(v,0) ? 0 : C1XANIM_NONE;
}

/* Preorder of present rows, following only materialized parent/child edges.
 * The dense compatibility path keeps its old source-ordinal traversal. */
static unsigned ActorXAnimClosureNext(const C1ActorXAnimView *v,unsigned n) {
    const c1XAnimRow_t *r;
    if (!v) return n+1;
    r=ActorXAnimViewRow(v,n);
    if (r->firstChild!=C1XANIM_NONE) return r->firstChild;
    while (n) {
        if (r->nextSibling!=C1XANIM_NONE) return r->nextSibling;
        n=v->tree->defs[n].parent;r=ActorXAnimViewRow(v,n);
    }
    return C1XANIM_NONE;
}

static uint64_t ActorXAnimReadRevision(const C1GARecord *r) {
    C1ActorXAnimView view;
    return ActorXAnimClosureView(r,NULL,&view) ? view.tree->revision : 0;
}

/* Read-only coverage of weighted leaves can visit native children in any
 * order. The callers compute membership, never sequence a note or FP sum. */
static unsigned ActorXAnimNextWeightedLeaf(const C1GARecord *r,const C1ActorXAnimView *v,unsigned previous) {
    unsigned n=previous==C1XANIM_NONE ? ActorXAnimClosureFirst(v) : ActorXAnimClosureNext(v,previous);
    for(;n<C1GA_COUNT;n=ActorXAnimClosureNext(v,n)) {
        const c1atl14Node_t *clock;
        if(!n || cod1GenericDefinitions[n].children) continue;
        clock=v ? &ActorXAnimViewRow(v,n)->server : r->nodes+n;
        if(clock->currentWeight || clock->goalWeight) return n;
    }
    return C1XANIM_NONE;
}

/* Older script command providers publish a complete numeric edit. Reconcile
 * that boundary once; Begin, Step, metadata and sampling reuse the instance.
 * A dormant client row remains addressable until the native pruning step. */
static C1ActorXAnim *ActorXAnimAcquire(const C1GARecord *record) {
    C1ActorXAnim *owner;
    c1XAnimTxn_t tx;
    unsigned i,name=0;
    int closureBaseValid,commandBaseValid;
    if (cod1GenericMapOwner.program || !cod1NativeAnimEnabled || !record || !record->used || !record->notify ||
        !record->nodes || record->lease.actorIndex >= COD1_ACTOR_CAPACITY ||
        cod1GenericTopology.count != C1GA_COUNT) return NULL;
    /* Readers can hold a shallow header across a callback. A private edit
     * may carry the same lease and revision, but owns different storage. */
    {
        const C1GARecord *published=cod1GenericActors+record->lease.actorIndex;
        if (record!=published && memcmp(record,published,sizeof(*record))) return NULL;
        record=published;
    }
    owner = cod1ActorXAnim + record->lease.actorIndex;
    if (owner->identity != record->notify->ownerIdentity ||
        memcmp(&owner->lease,&record->lease,sizeof(owner->lease))) {
        ActorXAnimRetire(record->lease.actorIndex);
        if (!C1XAnimInit(&owner->tree,cod1GenericDefinitions,&cod1GenericTopology)) return NULL;
        owner->identity = record->notify->ownerIdentity;
        owner->lease = record->lease;
    }
    if (owner->importChecked && owner->importedRevision == record->revision) return owner;
    /* ActorGenericLoad validated the immutable topology before publishing
     * this catalog. Reconcile the replaceable cells, including absent
     * ordinals and their pending receipts, in the single import pass. */
    closureBaseValid=1;
    commandBaseValid=record->names && record->notify->nameCount<=C1GA_COUNT;
    if (!C1XAnimStart(&tx,&owner->tree)) return NULL;
    for (i=0;i<C1GA_COUNT;i++) {
        const c1atl14Node_t *node = record->nodes+i;
        const c1afl14State_t *flag = record->notify->flags+i;
        const c1XAnimRow_t *old = C1XAnimRead(&tx,i);
        c1XAnimRow_t *row;
        if (closureBaseValid && (record->notify->pending[i] || !C1XAnimValidClock(node))) closureBaseValid=0;
        if(commandBaseValid) {
            int has=name<record->notify->nameCount && record->names[name].ordinal==i;
            if(has && (!record->names[name].text[0] ||
                       !memchr(record->names[name].text,0,sizeof(record->names[name].text)))) commandBaseValid=0;
            if(has!=!!flag->token || has!=!!record->notify->generation[i] ||
               (!has && record->notify->pendingTick[i])) commandBaseValid=0;
            if(has) ++name;
        }
        if (!old && !node->currentWeight && !node->goalWeight && !flag->token) continue;
        if (old && !memcmp(&old->server,node,sizeof(*node)) &&
            !memcmp(&old->flag,flag,sizeof(*flag)) &&
            old->registrationGeneration==record->notify->generation[i]) continue;
        row = C1XAnimEnsure(&tx,i,C1XANIM_SERVER,C1XANIM_ZERO_ANCESTORS);
        if (!row) goto failed;
        row->server = *node;
        row->flag = *flag;
        row->registrationGeneration = record->notify->generation[i];
    }
    /* Installing a child materializes ancestors and rewires siblings. Take
     * their exact input clocks too, including numerically dormant ancestors. */
    for (i=0;i<tx.count;i++) {
        c1XAnimChange_t *edit=tx.changes+i;
        unsigned n=edit->ordinal;
        edit->row.server=record->nodes[n];
        edit->row.flag=record->notify->flags[n];
        edit->row.registrationGeneration=record->notify->generation[n];
    }
    if (!C1XAnimCommit(&tx)) goto failed;
    owner->importedRevision = record->revision;
    owner->importChecked=1;
    owner->closureBaseValid=closureBaseValid;
    owner->commandBaseValid=commandBaseValid && name==record->notify->nameCount;
    return owner;
failed:
    C1XAnimDiscard(&tx);
    return NULL;
}

/* A pure metadata publication or an already committed sparse transaction
 * advances the record revision without invalidating the clock projection. */
static void ActorXAnimAcceptMetadata(const C1GARecord *r,uint64_t previous) {
 C1ActorXAnim *owner=cod1ActorXAnim+r->lease.actorIndex;
 if(cod1NativeAnimEnabled && owner->identity==r->notify->ownerIdentity &&
    owner->importedRevision==previous) owner->importedRevision=r->revision;
}

/* ENGINE 44DA24 after sending snapshots. Copy only present clocks into
 * the other context. Publication neither emits notes nor advances time. */
void G_Cod1ActorPublishAnimClocks(void) {
    unsigned i;
    if (!cod1NativeAnimEnabled) return;
    for (i=0;i<COD1_ACTOR_CAPACITY;i++) {
        C1GARecord *r=cod1GenericActors+i;
        C1ActorXAnim *owner;
        if (!r->used) continue;
        owner=ActorXAnimAcquire(r);
        if (!owner || !C1XAnimPublish(&owner->tree)) {
            G_Error("Could not publish XAnim context");
            return;
        }
    }
}

#include "../../qcommon/cod1_xanim_commands.h"

/* A GSC command borrows the current real GAME owner. Resource validation,
 * string receipts and the external current() callback still run against the
 * private generic workspace. Only the journal survives to the final fence. */
typedef struct C1ActorXAnimCommand {
    const C1GARecord *source;
    C1GARecord *stage;
    C1ActorXAnim *owner;
    c1XAnimTxn_t tx;
    uint64_t identity, revision;
    uint64_t resources, reserveFrame;
    unsigned target;
    int direct, named, specialized, faceProvider, locomotionProvider;
    char name[64];
} C1ActorXAnimCommand;

/* The command object owns the inline journal. Larger journals live in two
 * separate allocations. Retain this guard across the external current()
 * callback, including after a map retirement cancels the outer operation. */
static int ActorXAnimCommandPrivate(const C1ActorXAnimCommand *edit,const void *p,size_t bytes){
    if(!edit)return 0;
    return ActorOverlap(p,bytes,edit,sizeof(*edit)) ||
           ActorOverlap(p,bytes,edit->tx.changes,edit->tx.capacity*sizeof(*edit->tx.changes)) ||
           ActorOverlap(p,bytes,edit->tx.table,2*edit->tx.capacity*sizeof(*edit->tx.table));
}

/* This only prepares the private journal. The caller owns resource
 * admission, owner selection, discard and the separate commit fence. */
static int ActorXAnimStageJournal(c1XAnimTxn_t*tx,c1XAnimTree_t*tree,
 const c1XAnimCommand_t*cmd,const c1anm14Metadata_t*const*metadata){
    return C1XAnimStart(tx,tree)&&C1XAnimCommandStage(tx,cmd,metadata);
}
static int ActorXAnimStageCommand(C1ActorXAnimCommand *edit, const c1XAnimCommand_t *cmd,
                                  const c1anm14Metadata_t *const *metadata) {
    unsigned i;
    C1GARecord *stage=edit->stage;
    edit->owner=ActorXAnimAcquire(edit->source);
    if (!edit->owner) return 0;
    edit->identity=edit->owner->identity;
    edit->revision=edit->source->revision;
    if (!ActorXAnimStageJournal(&edit->tx,&edit->owner->tree,cmd,metadata)) return 0;
    if(edit->direct)return 1;
    for (i=0;i<edit->tx.count;i++) {
        const c1XAnimChange_t *change=edit->tx.changes+i;
        unsigned n=change->ordinal;
        stage->nodes[n]=change->row.server;
        stage->notify->flags[n]=change->row.flag;
    }
    return 1;
}

/* A positive sub-threshold goal on an absent target can still change
 * siblings and ancestors. Only a materialized target can own its name.
 * Existing rows retain the command's supplied token even at zero goal. */
static int ActorXAnimCommandHasRegistration(const C1ActorXAnimCommand *edit,unsigned target,int requested){
    return requested && C1XAnimRead(&edit->tx,target)!=NULL;
}

/* The shared engine token value is relative to the host. Generations
 * distinguish repeated registrations of the same token while an event is
 * pending. Even a clock-identical named command creates a new generation. */
static int ActorXAnimCommandGenerations(C1ActorXAnimCommand *edit, unsigned target, int named) {
    unsigned i;
    if(edit->direct){
        named=ActorXAnimCommandHasRegistration(edit,target,named);
        edit->named=named;
    }
    if (named) {
        c1XAnimRow_t *r=C1XAnimEdit(&edit->tx,target);
        if (!r || !r->flag.token || (edit->direct && edit->source->notify->serial==UINT64_MAX))return 0;
    }
    for(i=0;i<edit->tx.count;i++) {
        c1XAnimChange_t *change=edit->tx.changes+i;
        if(edit->direct) {
            if(!change->row.flag.token)change->row.registrationGeneration=0;
            else if(named && target==change->ordinal)
                change->row.registrationGeneration=edit->source->notify->serial+1;
        }else change->row.registrationGeneration=edit->stage->notify->generation[change->ordinal];
    }
    return 1;
}

static int ActorReserveCommitCommand(C1ActorXAnimCommand *edit);
static int ActorXAnimCommitCommand(C1ActorXAnimCommand *edit) {
    if (!edit->owner) return 1;
    if (!edit->source->used || edit->source->revision!=edit->revision ||
        edit->source->notify->ownerIdentity!=edit->identity || edit->owner->identity!=edit->identity ||
        edit->owner->importedRevision!=edit->revision ||
        memcmp(&edit->source->lease,&edit->owner->lease,sizeof(edit->owner->lease)) ||
        !ActorReserveCommitCommand(edit)) return 0;
    edit->owner->importedRevision=edit->revision+1;
    return 1;
}

/* A frame may retire a once-named row before the next GSC call. A name
 * surviving such a retirement goes through the legacy cleanup/import path.
 * Ordinary commands examine only the live name prefix. */
static int ActorXAnimCommandNamesCurrent(const C1GARecord *r) {
    unsigned i;
    if(!r->names || r->notify->nameCount>C1GA_COUNT)return 0;
    for(i=0;i<r->notify->nameCount;i++) {
        unsigned n=r->names[i].ordinal;
        if(n>=C1GA_COUNT || !r->notify->flags[n].token || !r->notify->generation[n])return 0;
    }
    return 1;
}

#include "g_cod1_actor_reserve.inc"

/* Apply retains the ordinal journal until the caller's discard. A published
 * slot may have moved. Fetch it from the owner using that ordinal. The
 * validated name prefix has full catalog capacity. */
static int ActorXAnimPublishRows(C1ActorXAnimCommand *edit){
    C1GARecord *live=edit->stage;
    unsigned i;

    for(i=0;i<edit->tx.count;i++){
        unsigned n=edit->tx.changes[i].ordinal;
        const c1XAnimRow_t *r=C1XAnimGet(&edit->owner->tree,n);
        live->nodes[n]=r->server;
        live->notify->flags[n]=r->flag;
        live->notify->generation[n]=r->registrationGeneration;
        if(!r->flag.token){
            (void)ActorGenericNameSet(live,n,NULL,0);
            live->notify->pending[n]=0;live->notify->pendingTick[n]=0;
        }
    }
    if(edit->named){
        (void)ActorGenericNameSet(live,edit->target,edit->name,strlen(edit->name));
        ++live->notify->serial;
        live->notify->pending[edit->target]=0;live->notify->pendingTick[edit->target]=0;
    }
    ++live->revision;
    return 1;
}

/* Specialized compatibility predicates use GAME's existing numeric read
 * view. After the last external callback, overlay just the journal entries
 * while the sparse owner retains its committed version. Save the actual
 * dense images even for previously absent rows (a legacy provider may
 * have left a valid dormant phase). */
typedef struct {
    c1atl14Node_t clock;
    c1afl14State_t flag;
    uint64_t generation, pending;
    int32_t pendingTick;
} C1ActorXAnimSavedCell;
typedef struct {
    C1ActorXAnimSavedCell *cells,local[8];
    C1GANameEntry *names,localNames[4];
    unsigned nameCount,savedNames;
    uint64_t serial;
} C1ActorXAnimProjection;

static void ActorXAnimReleaseProjection(C1ActorXAnimProjection *p){
    if(p->cells!=p->local)free(p->cells);
    if(p->names!=p->localNames)free(p->names);
}

static int ActorXAnimProjectCommand(C1ActorXAnimCommand *edit,C1ActorXAnimProjection *p){
    C1GARecord *r=edit->stage;
    unsigned i,count=edit->tx.count;
    int namesChanged=edit->named;
    p->nameCount=r->notify->nameCount;p->serial=r->notify->serial;
    p->cells=count<=8?p->local:malloc(count*sizeof(*p->cells));
    if(!p->cells)return 0;
    for(i=0;i<count&&!namesChanged;i++){
        const c1XAnimChange_t *e=edit->tx.changes+i;
        namesChanged=r->notify->flags[e->ordinal].token && !e->row.flag.token;
    }
    if(namesChanged){
        p->savedNames=p->nameCount+(edit->named&&p->nameCount<C1GA_COUNT);
        p->names=p->savedNames<=4?p->localNames:malloc(p->savedNames*sizeof(*p->names));
        if(!p->names)return 0;
        memcpy(p->names,r->names,p->savedNames*sizeof(*p->names));
    }
    for(i=0;i<count;i++){
        const c1XAnimChange_t *e=edit->tx.changes+i;
        unsigned n=e->ordinal;C1ActorXAnimSavedCell *saved=p->cells+i;
        saved->clock=r->nodes[n];saved->flag=r->notify->flags[n];
        saved->generation=r->notify->generation[n];saved->pending=r->notify->pending[n];
        saved->pendingTick=r->notify->pendingTick[n];
        r->nodes[n]=e->row.server;r->notify->flags[n]=e->row.flag;
        r->notify->generation[n]=e->row.registrationGeneration;
        if(!e->row.flag.token){
            if(saved->flag.token)(void)ActorGenericNameSet(r,n,NULL,0);
            r->notify->pending[n]=0;r->notify->pendingTick[n]=0;
        }
    }
    if(edit->named){
        (void)ActorGenericNameSet(r,edit->target,edit->name,strlen(edit->name));
        r->notify->serial++;r->notify->pending[edit->target]=0;r->notify->pendingTick[edit->target]=0;
    }
    return 1;
}

static void ActorXAnimRestoreCommand(C1ActorXAnimCommand *edit,const C1ActorXAnimProjection *p){
    C1GARecord *r=edit->stage;
    unsigned i;
    for(i=0;i<edit->tx.count;i++){
        unsigned n=edit->tx.changes[i].ordinal;
        const C1ActorXAnimSavedCell *saved=p->cells+i;
        r->nodes[n]=saved->clock;r->notify->flags[n]=saved->flag;
        r->notify->generation[n]=saved->generation;r->notify->pending[n]=saved->pending;
        r->notify->pendingTick[n]=saved->pendingTick;
    }
    if(p->savedNames)memcpy(r->names,p->names,p->savedNames*sizeof(*p->names));
    r->notify->nameCount=p->nameCount;r->notify->serial=p->serial;
}

static int ActorXAnimPublishCommand(C1ActorXAnimCommand *e){return ActorXAnimCommitCommand(e)&&ActorXAnimPublishRows(e);}
