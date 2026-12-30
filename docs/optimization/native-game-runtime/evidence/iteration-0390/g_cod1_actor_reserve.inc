/* One map-local undo journal. Only the matching live actor may commit
 * speculative rows. This layer is synchronous, never calls script and does
 * not authorize a GAME method or advance a clock. */
typedef struct {
    c1XAnimRow_t row;
    int32_t pendingTick;
    int present;
} C1ActorReserveCell;

typedef struct {
    C1GARecord *record;
    C1ActorXAnim *owner;
    cod1ActorLease_t lease;
    uint64_t runtime, catalog, identity, receipt, frame, revision, treeRevision;
    int tick;
    unsigned count, capacity, namesUsed, namesCapacity;
    unsigned char seen[(C1GA_COUNT+7)/8];
    C1ActorReserveCell *cells;
    C1GANameEntry *names;
} C1ActorReserve;

static C1ActorReserve cod1ActorReserve;

static void ActorReserveClear(void) {
    C1ActorReserve *s=&cod1ActorReserve;
    free(s->cells);
    free(s->names);
    memset(s,0,sizeof(*s));
}

static int ActorReservePrivate(const void *p,size_t n) {
    const C1ActorReserve *s=&cod1ActorReserve;
    return ActorOverlap(p,n,s,sizeof(*s)) ||
        ActorOverlap(p,n,s->cells,s->capacity*sizeof(*s->cells)) ||
        ActorOverlap(p,n,s->names,s->namesCapacity*sizeof(*s->names));
}

static int ActorReserveReady(const C1GARecord *r,const C1ActorXAnim *o) {
    return cod1NativeAnimEnabled && r && r->used && r->nodes && r->notify && r->names &&
        r->lease.actorIndex<COD1_ACTOR_CAPACITY && r==cod1GenericActors+r->lease.actorIndex &&
        o==cod1ActorXAnim+r->lease.actorIndex && r->lease.serial && r->lease.entity.generation &&
        r->lease.entity.epoch && r->lease.entity.epoch==cod1GenericEpoch && cod1GenericReceipt &&
        r->runtime && r->catalog && r->revision && r->revision!=UINT64_MAX &&
        o->identity && r->notify->ownerIdentity==o->identity &&
        !memcmp(&r->lease,&o->lease,sizeof(o->lease)) && o->importChecked &&
        o->closureBaseValid && o->commandBaseValid && o->importedRevision==r->revision &&
        r->notify->nameCount<=C1GA_COUNT && o->tree.slots && o->tree.count==C1GA_COUNT &&
        o->tree.defs==cod1GenericDefinitions && o->tree.topology==&cod1GenericTopology &&
        cod1GenericTopology.count==C1GA_COUNT && o->tree.revision!=UINT64_MAX;
}

static int ActorReserveCurrent(const C1GARecord *r,uint64_t frame) {
    const C1ActorReserve *s=&cod1ActorReserve;
    return s->record && s->record==r && s->frame==frame && s->receipt==cod1GenericReceipt &&
        ActorReserveReady(r,s->owner) && s->identity==s->owner->identity &&
        !memcmp(&r->lease,&s->lease,sizeof(s->lease)) && r->tick==s->tick &&
        r->runtime==s->runtime && r->catalog==s->catalog && r->revision==s->revision &&
        s->treeRevision==s->owner->tree.revision;
}

static int ActorReserveGrow(unsigned count) {
    C1ActorReserve *s=&cod1ActorReserve;
    C1ActorReserveCell *cells;
    unsigned cap;
    if(count<=s->capacity)return 1;
    if(count>C1GA_COUNT)return 0;
    cap=s->capacity?2*s->capacity:8;
    if(cap<count)cap=count;
    if(cap>C1GA_COUNT)cap=C1GA_COUNT;
    cells=realloc(s->cells,cap*sizeof(*cells));
    if(!cells)return 0;
    s->cells=cells;
    s->capacity=cap;
    return 1;
}

/* A dormant dense cell can still have a phase even without a sparse row.
 * Save it only on first touch. No snapshot of the whole compatibility bank. */
static int ActorReserveRemember(const C1GARecord *r,unsigned n,const c1XAnimRow_t *row) {
    C1ActorReserve *s=&cod1ActorReserve;
    C1ActorReserveCell *cell;
    if(n>=C1GA_COUNT)return 0;
    if(s->seen[n/8]&(1u<<(n%8)))return 1;
    if(r->notify->pending[n] || !ActorReserveGrow(s->count+1))return 0;
    cell=s->cells+s->count++;
    cell->present=row!=NULL;
    cell->pendingTick=r->notify->pendingTick[n];
    if(row)cell->row=*row;
    else {
        memset(&cell->row,0,sizeof(cell->row));
        cell->row.ordinal=(uint16_t)n;
        cell->row.server=r->nodes[n];
        cell->row.flag=r->notify->flags[n];
        cell->row.registrationGeneration=r->notify->generation[n];
    }
    s->seen[n/8]|=(unsigned char)(1u<<(n%8));
    return 1;
}

static int ActorReserveBegin(C1GARecord *r,C1ActorXAnim *o,uint64_t frame) {
    C1ActorReserve *s=&cod1ActorReserve;
    C1GANameEntry *names;
    C1ActorXAnimView view;
    unsigned n,count;
    if(s->record || !frame || !ActorReserveReady(r,o) || !ActorXAnimClosureView(r,NULL,&view) ||
       !ActorXAnimCommandNamesCurrent(r) || !ActorReserveGrow(o->tree.live))return 0;
    count=r->notify->nameCount;
    if(count>s->namesCapacity) {
        names=realloc(s->names,count*sizeof(*names));
        if(!names)return 0;
        s->names=names;
        s->namesCapacity=count;
    }
    memset(s->seen,0,sizeof(s->seen));
    s->count=0;
    for(n=ActorXAnimClosureFirst(&view);n!=C1XANIM_NONE;n=ActorXAnimClosureNext(&view,n)) {
        const c1XAnimRow_t *row=ActorXAnimViewRow(&view,n);
        if(!row || !ActorReserveRemember(r,n,row))return 0;
    }
    if(s->count!=o->tree.live)return 0;
    if(count)memcpy(s->names,r->names,count*sizeof(*s->names));
    s->namesUsed=count;
    s->owner=o;
    s->frame=frame;
    s->receipt=cod1GenericReceipt;
    s->runtime=r->runtime;
    s->catalog=r->catalog;
    s->tick=r->tick;
    s->identity=o->identity;
    s->lease=r->lease;
    s->revision=r->revision;
    s->treeRevision=o->tree.revision;
    s->record=r;
    return 1;
}

/* Called only inside final commit, after any external current() check.
 * Both the owner and the record must have room for the eventual restore.
 * Keep monotone generations even for transient registrations. */
static int ActorReserveApply(C1GARecord *r,uint64_t frame,c1XAnimTxn_t *tx) {
    C1ActorReserve *s=&cod1ActorReserve;
    unsigned i;
    if(!ActorReserveCurrent(r,frame) || !tx || tx->failed || tx->tree!=&s->owner->tree ||
       tx->revision!=s->treeRevision || s->revision>=UINT64_MAX-1 ||
       s->treeRevision>=UINT64_MAX-1 || tx->tree->serverPoseRevision>=UINT64_MAX-1 ||
       tx->tree->serial>UINT64_MAX-2*C1GA_COUNT)return 0;
    for(i=0;i<tx->count;i++) {
        unsigned n=tx->changes[i].ordinal;
        if(n>=C1GA_COUNT || r->notify->pending[n] ||
           !ActorReserveRemember(r,n,C1XAnimGet(tx->tree,n)))return 0;
    }
    if(!C1XAnimApply(tx))return 0;
    s->treeRevision=tx->tree->revision;
    ++s->revision;
    return 1;
}

/* Saved links are definition ordinals. Slot/generation pairs always belong
 * to the destination. A removed row receives a fresh handle on restoration. */
static int ActorReserveEnd(C1GARecord *r,uint64_t frame) {
    C1ActorReserve *s=&cod1ActorReserve;
    c1XAnimTxn_t tx;
    unsigned i;
    if(!ActorReserveCurrent(r,frame) || !C1XAnimStart(&tx,&s->owner->tree))return 0;
    for(i=0;i<s->count;i++) {
        const C1ActorReserveCell *cell=s->cells+i;
        unsigned n=cell->row.ordinal;
        const c1XAnimRow_t *now=C1XAnimGet(tx.tree,n);
        c1XAnimChange_t *e;
        if(r->notify->pending[n] || !(e=C1XAnimChange(&tx,n)))goto fail;
        e->present=(unsigned char)cell->present;
        if(cell->present) {
            e->row=cell->row;
            /* An ordinal may have been removed and reinstalled before
             * rollback. Never let a transient handle resolve the saved row. */
            e->created=!now || now->generation!=cell->row.generation;
            e->row.slot=e->created?0:now->slot;
            e->row.generation=e->created?0:now->generation;
        }
    }
    if(!C1XAnimApply(&tx))goto fail;
    for(i=0;i<s->count;i++) {
        const C1ActorReserveCell *cell=s->cells+i;
        unsigned n=cell->row.ordinal;
        r->nodes[n]=cell->row.server;
        r->notify->flags[n]=cell->row.flag;
        r->notify->generation[n]=cell->row.registrationGeneration;
        r->notify->pendingTick[n]=cell->pendingTick;
    }
    if(s->namesUsed)memcpy(r->names,s->names,s->namesUsed*sizeof(*s->names));
    r->notify->nameCount=s->namesUsed;
    s->owner->importedRevision=++r->revision;
    C1XAnimDiscard(&tx);
    s->record=NULL;
    s->owner=NULL;
    s->count=s->namesUsed=0;
    return 1;
fail:
    C1XAnimDiscard(&tx);
    return 0;
}

static void ActorReserveRetire(unsigned index) {
    if(cod1ActorReserve.owner==cod1ActorXAnim+index)ActorReserveClear();
}

static int ActorReserveCommitCommand(C1ActorXAnimCommand *edit) {
    if(cod1ActorReserve.owner!=edit->owner)
        return !edit->reserveFrame && C1XAnimApply(&edit->tx);
    return edit->direct && !edit->specialized && edit->stage==edit->source &&
        ActorReserveApply(edit->stage,edit->reserveFrame,&edit->tx);
}
