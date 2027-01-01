/* One map-local undo journal. Only the matching live actor may commit
 * speculative rows. This layer is synchronous, never calls script and does
 * not authorize a GAME method or advance a clock. */
typedef struct {
    c1XAnimRow_t row;
    int32_t pendingTick;
    int present;
} C1ActorReserveCell;

/* Seven native transfer spans. The two bytes before lifeWords are
 * padding. No native pointers, overlay casts or float conversions.
 * Port-only projections are retained separately from the native bytes. */
typedef struct {
    unsigned char image[0x180];
    vec3_t origin,angles;
    int unavailable,alive;
    C1ContactPair contacts;
    int present,known144,knownAngle,tick;
    uint32_t cache138,cache13c,cache140;
} C1ActorReserveFields;

static int ActorReserveProjection(const C1GARecord *r) {
    const C1AIRecord *p=cod1ActorImmediate+r->lease.actorIndex;
    if(!p->runtime)return !p->catalog && !p->known144 && !p->knownAngle;
    return p->runtime==r->runtime && p->catalog==r->catalog &&
        !memcmp(&p->lease,&r->lease,sizeof(r->lease));
}

/* Both directions have the same compile-time checked field list. */
static void ActorReserveTransfer(C1ActorReserveFields *f,const C1GARecord *r,int restore) {
    cod1ActorRecord_t *a=cod1Actors+r->lease.actorIndex;
    cod1ActorOrientationDefaults_t *o=&a->nativeData.orientation;
    cod1ActorScriptedController_t *m=&a->scriptedController;
    C1AIRecord *p=cod1ActorImmediate+r->lease.actorIndex;
    gentity_t *ent=g_entities+r->lease.entity.slot;
#define C1_RESERVE_CELL(offset,bytes,cell) do { \
    (void)sizeof(char[sizeof(cell)==(bytes) && (offset)+(bytes)<=sizeof(f->image)?1:-1]); \
    if(restore)memcpy(&(cell),f->image+(offset),(bytes)); \
    else memcpy(f->image+(offset),&(cell),(bytes)); \
} while(0)
    C1_RESERVE_CELL(0,4,a->defaults.allocation.cell025c);
    C1_RESERVE_CELL(4,4,m->requestedCategory260);
    C1_RESERVE_CELL(8,4,a->nativeMode264);
    C1_RESERVE_CELL(12,1,m->nativeClass268);
    C1_RESERVE_CELL(13,1,m->requestedClass269);
    C1_RESERVE_CELL(0x10,264,a->defaults.lifeWords);
    C1_RESERVE_CELL(0x118,4,a->defaults.allocation.cell0134);
    C1_RESERVE_CELL(0x11c,12,a->orientAngles138);
    C1_RESERVE_CELL(0x128,4,p->cell0144);
    C1_RESERVE_CELL(0x12c,4,a->defaults.allocation.cell0120);
    C1_RESERVE_CELL(0x130,4,o->pitch);
    C1_RESERVE_CELL(0x134,4,o->yaw);
    C1_RESERVE_CELL(0x138,4,o->yawCopy);
    C1_RESERVE_CELL(0x13c,4,a->orientWord130);
    C1_RESERVE_CELL(0x140,4,a->desiredAngle148);
    C1_RESERVE_CELL(0x144,12,ent->r.currentOrigin);
    C1_RESERVE_CELL(0x150,12,ent->r.currentAngles);
    C1_RESERVE_CELL(0x15c,12,o->lookforward);
    C1_RESERVE_CELL(0x168,12,o->lookright);
    C1_RESERVE_CELL(0x174,12,o->lookup);
#undef C1_RESERVE_CELL
    if(restore) {
        memcpy(a->nativeData.entity.origin,f->origin,sizeof(f->origin));
        memcpy(a->nativeData.entity.angles,f->angles,sizeof(f->angles));
        a->desiredAngleUnavailable=f->unavailable;
        a->alive=f->alive;
        a->contacts=f->contacts;
        p->known144=f->known144;
        p->knownAngle=f->knownAngle;
        p->tick=f->tick;
        p->cell0138=f->cache138;
        p->cell013c=f->cache13c;
        p->cell0140=f->cache140;
        if(!f->present) {
            memset(&p->lease,0,sizeof(p->lease));
            p->runtime=p->catalog=0;
        }
    } else {
        memcpy(f->origin,a->nativeData.entity.origin,sizeof(f->origin));
        memcpy(f->angles,a->nativeData.entity.angles,sizeof(f->angles));
        f->unavailable=a->desiredAngleUnavailable;
        f->alive=a->alive;
        f->contacts=a->contacts;
        f->present=p->runtime!=0;
        f->known144=p->known144;
        f->knownAngle=p->knownAngle;
        f->tick=p->tick;
        f->cache138=p->cell0138;
        f->cache13c=p->cell013c;
        f->cache140=p->cell0140;
    }
}

typedef struct {
    C1ActorReserveFields fields;
    cod1ActorReadPhase_t phase;
    cod1ActorBankOwner_t bank;
    uint64_t topology;
    int revoked;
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

/* Training imports the legacy projection. A mission owns a live sparse
 * tree from placement to release and must never import it back from GAME. */
static int ActorMapReserveBound(const C1GARecord*,const C1ActorXAnim*);
static int ActorMapRowsCurrent(C1ActorXAnim*,const C1GARecord*);
static void ActorMapFaceProject(unsigned);
/* The training import and a placed map bank are mutually exclusive.
 * A map has a program receipt and leaves both import stamps zero. */
static uint64_t ActorReserveReceipt(uint64_t epoch) {
    const cod1ActorBankOwner_t *b=&cod1GenericMapOwner;
    if(!epoch)return 0;
    if(cod1NativeAnimEnabled)
        return !b->program && cod1GenericEpoch==epoch ? cod1GenericReceipt : 0;
    return !cod1GenericEpoch && !cod1GenericReceipt && b->id && b->early &&
           b->epoch==epoch ? b->program : 0;
}
static int ActorReserveReady(const C1GARecord *r,const C1ActorXAnim *o) {
    return r && r->used && r->nodes && r->notify && r->names &&
        r->lease.actorIndex<COD1_ACTOR_CAPACITY && r==cod1GenericActors+r->lease.actorIndex &&
        o==cod1ActorXAnim+r->lease.actorIndex && r->lease.serial && r->lease.entity.generation &&
        ActorReserveReceipt(r->lease.entity.epoch) &&
        r->runtime && r->catalog && r->revision && r->revision!=UINT64_MAX &&
        o->identity && r->notify->ownerIdentity==o->identity &&
        !memcmp(&r->lease,&o->lease,sizeof(o->lease)) &&
        (cod1NativeAnimEnabled ? o->importChecked && o->closureBaseValid &&
            o->commandBaseValid && o->importedRevision==r->revision : ActorMapReserveBound(r,o)) &&
        r->notify->nameCount<=C1GA_COUNT && o->tree.slots && o->tree.count==C1GA_COUNT &&
        o->tree.defs==cod1GenericDefinitions && o->tree.topology==&cod1GenericTopology &&
        cod1GenericTopology.count==C1GA_COUNT && o->tree.revision!=UINT64_MAX;
}

static C1ActorXAnim *ActorPredictionTree(const C1GARecord*r){
    C1ActorXAnim*o;
    if(cod1NativeAnimEnabled)return ActorXAnimAcquire(r);
    if(!r||r->lease.actorIndex>=COD1_ACTOR_CAPACITY)return NULL;
    o=cod1ActorXAnim+r->lease.actorIndex;
    return ActorReserveReady(r,o)?o:NULL;
}
static int ActorPredictionView(const C1GARecord*r,C1ActorXAnimView*v){
    C1ActorXAnim*o;
    if(cod1NativeAnimEnabled)return ActorXAnimClosureView(r,NULL,v);
    o=ActorPredictionTree(r);
    if(!o||!ActorMapRowsCurrent(o,r))return 0;
    v->tree=&o->tree;v->tx=NULL;
    return 1;
}
static void ActorPredictionAdvance(C1GARecord*r,C1ActorXAnim*o){
    ++r->revision;
    if(cod1NativeAnimEnabled)o->importedRevision=r->revision;
    else ActorMapFaceProject(r->lease.actorIndex);
}

int G_Cod1ActorReserveSettled(void) {
    return !cod1ActorReserve.record && !cod1ActorReserve.revoked;
}

/* Revalidate the actual pool pair before reading the model. A missing DObj
 * has no topology and does not create one. Clip stepping owns that check. */
static int ActorReservePhysical(const C1GARecord *r,uint64_t generation,
                                cod1ActorReadPhase_t *phase,uint64_t *topology) {
    const cod1ActorRecord_t *actor;
    if(!cod1EntityReady || !ActorLeaseValid(&r->lease) ||
       r->lease.kind!=COD1_ACTOR_LEASE_ACTOR ||
       !G_Cod1GscReservePhase(r->runtime,generation,phase) ||
       phase->epoch!=r->lease.entity.epoch)return 0;
    if(!cod1NativeAnimEnabled && (phase->session!=cod1GenericMapOwner.id ||
       !phase->selection || !phase->selectedFrame ||
       phase->actorSerial!=r->lease.serial || !r->notify ||
       phase->treeIdentity!=r->notify->ownerIdentity || !ActorPredictionTree(r)))return 0;
    actor=cod1Actors+r->lease.actorIndex;
    if(!ActorReserveProjection(r) || !actor->nativeDataInitialized || actor->modelBusy || actor->modelMethodBusy ||
       actor->spatial.busy || actor->dobj.busy ||
       (actor->dobj.present && !actor->dobj.summary.topologySerial))return 0;
    *topology=actor->dobj.present?actor->dobj.summary.topologySerial:0;
    return 1;
}

static int ActorReserveOwnerCurrent(const C1GARecord *r,uint64_t frame) {
    const C1ActorReserve *s=&cod1ActorReserve;
    return !s->revoked && s->record && s->record==r && s->frame==frame &&
        s->receipt==ActorReserveReceipt(r->lease.entity.epoch) &&
        !memcmp(&s->bank,&cod1GenericMapOwner,sizeof(s->bank)) &&
        ActorReserveReady(r,s->owner) && s->identity==s->owner->identity &&
        !memcmp(&r->lease,&s->lease,sizeof(s->lease)) && r->tick==s->tick &&
        r->runtime==s->runtime && r->catalog==s->catalog && r->revision==s->revision &&
        s->treeRevision==s->owner->tree.revision;
}

static int ActorReservePhaseMatches(const C1GARecord *r,const cod1ActorReadPhase_t *phase,uint64_t topology) {
    const C1ActorReserve *s=&cod1ActorReserve;
    return topology==s->topology &&
        (!s->fields.present || cod1ActorImmediate[r->lease.actorIndex].runtime) &&
        !memcmp(phase,&s->phase,sizeof(*phase));
}

/* Reuse only a physical read made on this side of the callback. */
static int ActorReserveMatches(const C1GARecord *r,uint64_t frame,const cod1ActorReadPhase_t *phase,uint64_t topology) {
    return ActorReserveOwnerCurrent(r,frame) && ActorReservePhaseMatches(r,phase,topology);
}

static int ActorReserveCurrent(const C1GARecord *r,uint64_t frame) {
    cod1ActorReadPhase_t phase;
    uint64_t topology;
    return ActorReserveOwnerCurrent(r,frame) && ActorReservePhysical(r,frame,&phase,&topology) &&
        ActorReservePhaseMatches(r,&phase,topology);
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

static int ActorReserveBegin(C1GARecord *r,C1ActorXAnim *o,const cod1ActorReadPhase_t *phase,uint64_t topology) {
    C1ActorReserve *s=&cod1ActorReserve;
    C1GANameEntry *names;
    C1ActorXAnimView view;
    unsigned n,count;
    if(!G_Cod1ActorReserveSettled() || !phase->generation || !ActorReserveReady(r,o) ||
       !ActorPredictionView(r,&view) ||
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
    s->phase=*phase;
    s->topology=topology;
    s->frame=phase->generation;
    s->receipt=ActorReserveReceipt(r->lease.entity.epoch);
    s->bank=cod1GenericMapOwner;
    s->runtime=r->runtime;
    s->catalog=r->catalog;
    s->tick=r->tick;
    s->identity=o->identity;
    s->lease=r->lease;
    s->revision=r->revision;
    s->treeRevision=o->tree.revision;
    ActorReserveTransfer(&s->fields,r,0);
    s->record=r;
    return 1;
}

/* Called only inside final commit, after any external current() check.
 * Both the owner and the record must have room for the eventual restore.
 * Keep monotone generations even for transient registrations. */
static int ActorReserveExchange(C1GARecord *r,uint64_t frame,c1XAnimTxn_t *tx,int clockOnly) {
    C1ActorReserve *s=&cod1ActorReserve;
    unsigned i;
    if(!ActorReserveOwnerCurrent(r,frame) || !tx || tx->failed || tx->tree!=&s->owner->tree ||
       tx->revision!=s->treeRevision || s->revision>=UINT64_MAX-1 ||
       s->treeRevision>=UINT64_MAX-1 || tx->tree->serverPoseRevision>=UINT64_MAX-1 ||
       tx->tree->serial>UINT64_MAX-2*C1GA_COUNT)return 0;
    for(i=0;i<tx->count;i++) {
        const c1XAnimChange_t *e=tx->changes+i;
        unsigned n=e->ordinal;
        if(n>=C1GA_COUNT || r->notify->pending[n] ||
           (clockOnly && e->present && (e->row.flag.token!=r->notify->flags[n].token ||
            e->row.registrationGeneration!=r->notify->generation[n])) ||
           !ActorReserveRemember(r,n,C1XAnimGet(tx->tree,n)))return 0;
    }
    if(!C1XAnimApply(tx))return 0;
    s->treeRevision=tx->tree->revision;
    ++s->revision;
    return 1;
}

static int ActorReserveApply(C1GARecord *r,uint64_t frame,c1XAnimTxn_t *tx,int clockOnly) {
    return ActorReserveCurrent(r,frame) && ActorReserveExchange(r,frame,tx,clockOnly);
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
    ActorReserveTransfer(&s->fields,r,1);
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
    ActorPredictionAdvance(r,s->owner);
    C1XAnimDiscard(&tx);
    s->record=NULL;
    s->owner=NULL;
    s->count=s->namesUsed=0;
    return 1;
fail:
    C1XAnimDiscard(&tx);
    return 0;
}

/* The controlled frame may reopen or consume an already delivered
 * packet between predictive calls. No script is executing in the
 * publication below. The caller has checked the transferred owner. */
static int ActorReserveFrameMetadata(const C1GARecord*r,uint64_t frame){
    C1ActorReserve*s=&cod1ActorReserve;
    if(G_Cod1ActorReserveSettled())return 1;
    if(cod1NativeAnimEnabled||frame!=s->phase.selectedFrame||
       !ActorReserveOwnerCurrent(r,frame)||s->revision>=UINT64_MAX-1)return 0;
    ++s->revision;
    return 1;
}

/* LerpPosition owns the real entity transform, not the physics origin.
 * Pin just the affected fields across the VM callback. Rollback uses
 * the same physical spans as Begin/End, including both port mirrors. */
typedef struct {
    vec3_t origin,angles,mirrorOrigin,mirrorAngles;
    float pitch,yaw,yawCopy;
    uint32_t velocity[3],ground,delta[3];
} C1ActorLerpFields;

static void ActorLerpRead(const cod1ActorRecord_t *a,const gentity_t *ent,C1ActorLerpFields *f) {
    memcpy(f->origin,ent->r.currentOrigin,12);
    memcpy(f->angles,ent->r.currentAngles,12);
    memcpy(f->mirrorOrigin,a->nativeData.entity.origin,12);
    memcpy(f->mirrorAngles,a->nativeData.entity.angles,12);
    f->pitch=a->nativeData.orientation.pitch;
    f->yaw=a->nativeData.orientation.yaw;
    f->yawCopy=a->nativeData.orientation.yawCopy;
    memcpy(f->velocity,a->defaults.lifeWords+3,12);
    f->ground=a->defaults.lifeWords[6];
    memcpy(f->delta,a->defaults.lifeWords+11,12);
}

static int ActorMapDeathPlayback(const cod1ActorRecord_t*);
/* Between visits, a settled manual death step can precede another actor's
 * shot. Refresh the linked DObj with the same lease and hull. Mode 8
 * still owns the later trajectory and contact pass at 531B2. */
static int ActorLerpLink(const C1GARecord *r,const C1ActorLerpFields *old,
                         const float *origin,const float *angles) {
    const cod1ActorLease_t lease=r->lease;
    const cod1ActorRecord_t *a=cod1Actors+lease.actorIndex;
    gentity_t *ent=g_entities+lease.entity.slot,expected;
    int i,links=ent->r.linkcount;
    if(!a->dobj.present || a->motion.model || !ent->r.linked || ent->r.bmodel ||
       ent->client || ent->r.contents || ent->s.solid || links<=0 || links==INT_MAX ||
       memcmp(old->origin,old->mirrorOrigin,12) || memcmp(old->angles,old->mirrorAngles,12) ||
       memcmp(ent->r.mins,a->nativeData.entity.mins,12) || memcmp(ent->r.maxs,a->nativeData.entity.maxs,12))return 0;
    memcpy(&expected,ent,sizeof(expected));
    memcpy(expected.r.currentOrigin,origin,12);
    memcpy(expected.r.currentAngles,angles,12);
    ++expected.r.linkcount;
    for(i=0;i<3;i++) {
        float low=origin[i]+ent->r.mins[i], high=origin[i]+ent->r.maxs[i];
        low-=1;high+=1;
        if(!isfinite(low)||!isfinite(high)||low>high)return 0;
        expected.r.absmin[i]=low;expected.r.absmax[i]=high;
    }
    memcpy(ent->r.currentOrigin,origin,12);
    memcpy(ent->r.currentAngles,angles,12);
    if(!MotionLink(&lease)) {
        if(ActorLeaseValid(&lease) && ent->r.linkcount==links &&
           !memcmp(ent->r.currentOrigin,origin,12) && !memcmp(ent->r.currentAngles,angles,12)) {
            memcpy(ent->r.currentOrigin,old->origin,12);
            memcpy(ent->r.currentAngles,old->angles,12);
        }
        return 0;
    }
    return ActorLeaseValid(&lease) && !memcmp(&r->lease,&lease,sizeof(lease)) &&
        !memcmp(ent,&expected,sizeof(expected));
}

static const char *ActorLerpPosition(C1GARecord *r,const GscActorMethodRequest *q,
                                     uint64_t frame,void *context,
                                     const cod1ActorReadPhase_t *phase,uint64_t topology) {
    C1GARecord before;
    C1ActorLerpFields old={0},check={0};
    cod1ActorReadPhase_t now;
    cod1ActorRecord_t *a=cod1Actors+r->lease.actorIndex;
    gentity_t *ent=g_entities+r->lease.entity.slot;
    const float *origin=q->operand.lerp.origin,*angles=q->operand.lerp.angles;
    const cod1ActorBankOwner_t bank=cod1GenericMapOwner;
    uint64_t receipt=ActorReserveReceipt(q->entity.epoch),identity=r->notify->ownerIdentity,serial=r->notify->serial,model;
    int i,settled=G_Cod1ActorReserveSettled();
    float velocity[3],pitch,yaw;
    if(a->nativeMode264!=8)return "LerpPosition requires nophysics";
    if(!settled && !ActorReserveMatches(r,frame,phase,topology))return "LerpPosition foreign reserve";
    if(q->invalid_operands || !ActorQuantizeAngle(angles[0],&pitch) ||
       !ActorQuantizeAngle(angles[1],&yaw) || !isfinite(angles[2]))return "LerpPosition angles unavailable";
    ActorLerpRead(a,ent,&old);
    for(i=0;i<3;i++) {
        volatile float delta=origin[i]-old.origin[i];
        velocity[i]=delta*20.0f;
        if(!isfinite(velocity[i]))return "LerpPosition invalid displacement";
    }
    memcpy(&before,r,sizeof(before));
    if(!receipt || !identity || !G_Cod1GamePredictionCurrent(q,frame,context) ||
       cod1GenericOperation.busy || receipt!=ActorReserveReceipt(q->entity.epoch) ||
       memcmp(&bank,&cod1GenericMapOwner,sizeof(bank)) || memcmp(r,&before,sizeof(before)) ||
       r->notify->ownerIdentity!=identity || r->notify->serial!=serial ||
       !ActorReservePhysical(r,frame,&now,&model) || model!=topology || memcmp(&now,phase,sizeof(now)) ||
       a->nativeMode264!=8 || settled!=G_Cod1ActorReserveSettled() ||
       (!settled && !ActorReserveMatches(r,frame,&now,model)))return "LerpPosition owner changed";
    ActorLerpRead(a,ent,&check);
    if(memcmp(&old,&check,sizeof(old)))return "LerpPosition state changed";
    /* BeginPrediction can restore these fields. A speculative pose must
     * never move the server link, even when the playback bit is set. */
    if(settled && !cod1NativeAnimEnabled && cod1GenericMapOwner.program && phase->selectedFrame<frame &&
       a->spatial.linked && ActorMapDeathPlayback(a) &&
       a->nativeData.entity.nativeContents==COD1_SPATIAL_ACTOR_CONTENTS &&
       (memcmp(old.origin,origin,12)||memcmp(old.angles,angles,12))) {
        if(!ActorLerpLink(r,&old,origin,angles) || cod1GenericOperation.busy ||
           receipt!=ActorReserveReceipt(q->entity.epoch) || memcmp(&bank,&cod1GenericMapOwner,sizeof(bank)) ||
           memcmp(r,&before,sizeof(before)) ||
           r->notify->ownerIdentity!=identity || r->notify->serial!=serial ||
           !G_Cod1ActorReserveSettled() || !ActorMapDeathPlayback(a) ||
           !ActorReservePhysical(r,frame,&now,&model) || model!=topology || memcmp(&now,phase,sizeof(now)))
            return "LerpPosition spatial publication refused";
    } else {
        memcpy(ent->r.currentOrigin,origin,12);
        memcpy(ent->r.currentAngles,angles,12);
    }
    memcpy(a->nativeData.entity.angles,angles,12);
    a->nativeData.orientation.pitch=pitch;
    a->nativeData.orientation.yaw=a->nativeData.orientation.yawCopy=yaw;
    memcpy(a->defaults.lifeWords+3,velocity,12);
    memset(a->defaults.lifeWords+11,0,12);
    memcpy(a->nativeData.entity.origin,origin,12);
    memset(&a->contacts.ground,0,sizeof(a->contacts.ground));
    a->defaults.lifeWords[6]=(old.ground&UINT32_C(0xffff0000))|2047u;
    return NULL;
}

static uint64_t ActorPredictionResources(void);
static int ActorPredictionPublish(C1GARecord *,const GscActorMethodRequest *,uint64_t,void *);
static int ActorPredictionStep(C1GARecord *,const GscActorMethodRequest *,uint64_t,void *,int *);

/* C4 contents are not flags at +134. Keep a contact's allocation across
 * script callbacks, but read its current flags only when the script asks. */
static int ActorContactBind(unsigned slot,C1ContactOwner *out) {
    unsigned index;
    memset(out,0,sizeof(*out));
    if(slot==2047 || slot==2046)return 1;
    if(slot>=ENTITYNUM_WORLD)return 0;
    out->ref=(GscEntityRef){cod1EntityEpoch,slot,cod1EntityGeneration[slot]};
    if(!G_Cod1EntitySameAllocation(&out->ref))return 0;
    index=cod1ActorByEntity[slot];
    if(index){
        cod1ActorPathView_t actor;
        if(!G_Cod1ActorPathRead(&out->ref,&actor))return 0;
        out->actorSerial=actor.lease.serial;
    }
    return 1;
}
static int ActorContactCurrent(unsigned slot,const C1ContactOwner *owner) {
    C1ContactOwner now;
    return ActorContactBind(slot,&now) && now.actorSerial==owner->actorSerial &&
           !memcmp(&now.ref,&owner->ref,sizeof(now.ref));
}
static int ActorContactType(unsigned slot,const C1ContactOwner *owner,GscActorMethodReply *reply) {
    uint32_t flags=0;
    if(slot!=2047 && slot!=2046 && (!ActorContactCurrent(slot,owner) ||
        !G_Cod1ContactFlags(&owner->ref,&flags)))return 0;
    reply->kind=GSC_ACTOR_METHOD_RESULT_CONTACT;
    reply->integer=slot==2047?GSC_CONTACT_NONE:(flags&0x4000u)?GSC_CONTACT_OBSTACLE:GSC_CONTACT_WORLD;
    return 1;
}
/* GAME 698B0 -> E6F0. Store to binary32 before testing sign. A small
 * negative value may round to exactly 360 after addition. */
static float ActorContactYaw(float x,float y) {
    float a;
    if(x==0 && y==0)return 0;
    a=(float)(atan2(-(double)y,-(double)x)*180.0/3.1415927410125732421875);
    return a<0?a+360.f:a;
}
static const char *ActorContactRead(const GscActorMethodRequest *q,uint64_t frame,
                                    void *context,GscActorMethodReply *reply) {
    cod1ActorReadPhase_t first,after;
    cod1ActorPathView_t before,now;
    const cod1ActorRecord_t *a;
    const unsigned char *p;
    const char *unavailable="Actor contact owner unavailable";
    unsigned hit;
    float x,y;
    if(!q || !frame || !context || !reply || !cod1EntityReady ||
       q->now_ms!=level.time || !q->runtime_identity || cod1GenericOperation.busy ||
       !G_Cod1ActorPathRead(&q->entity,&before) ||
       !G_Cod1GscReservePhase(q->runtime_identity,frame,&first) ||
       !G_Cod1GamePredictionCurrent(q,frame,context) ||
       !cod1EntityReady || cod1GenericOperation.busy ||
       !G_Cod1GscReservePhase(q->runtime_identity,frame,&after) || memcmp(&first,&after,sizeof(first)) ||
       !G_Cod1ActorPathRead(&q->entity,&now) || before.lease.serial!=now.lease.serial ||
       now.lease.actorIndex!=before.lease.actorIndex || now.lease.sentientIndex!=before.lease.sentientIndex)
        return unavailable;
    if(!G_Cod1ActorReserveSettled()){
        C1GARecord *r=cod1ActorReserve.record;
        if(!r || r->runtime!=q->runtime_identity || r->lease.serial!=now.lease.serial ||
           !ActorRefEqual(&q->entity,&r->lease.entity) || !ActorReserveCurrent(r,frame))return unavailable;
    }
    a=cod1Actors+now.lease.actorIndex;
    if(!a->dataInitialized)return unavailable;
    p=(const unsigned char*)a->defaults.lifeWords;
    hit=a->defaults.lifeWords[0xf0/4];
    switch(q->method){
    case GSC_ACTOR_GET_GROUND_TYPE:
        if(!ActorContactType(a->defaults.lifeWords[6]&65535u,&a->contacts.ground,reply))return unavailable;
        break;
    case GSC_ACTOR_GET_HIT_TYPE:
        if(!ActorContactType(hit,&a->contacts.hit,reply))return unavailable;
        break;
    case GSC_ACTOR_GET_HIT_YAW:
        if(hit==2047)return "getHitYaw without a hit";
        /* The normal is stored on the receiver. No target dereference. */
        memcpy(&x,p+0xfc,4);memcpy(&y,p+0x100,4);
        if(hit>2046 || !isfinite(x) || !isfinite(y))return unavailable;
        reply->kind=GSC_ACTOR_METHOD_RESULT_YAW;
        reply->yaw=ActorContactYaw(x,y);
        break;
    case GSC_ACTOR_IS_DEFLECTED:
        reply->kind=GSC_ACTOR_METHOD_RESULT_INTEGER;
        reply->integer=p[0x105];
        break;
    default:return unavailable;
    }
    return NULL;
}

/* The receiver can be in a death script. Liveness here means the exact
 * allocation is still bound, not that the Actor has positive health. */
const char *G_Cod1ActorPredictionInvoke(const GscActorMethodRequest *q,uint64_t frame,void *context,GscActorMethodReply *reply) {
    int *resume=reply?&reply->integer:NULL;
    C1GARecord *r,before;
    C1ActorXAnim *o;
    cod1ActorReadPhase_t first,after;
    uint64_t topology,topologyAfter,serial,receipt,identity;
    cod1ActorBankOwner_t bank;
    unsigned slot,index;
    int begin,step;
    uint64_t resources;
    if(q && q->method>=GSC_ACTOR_GET_GROUND_TYPE && q->method<=GSC_ACTOR_IS_DEFLECTED)
        return ActorContactRead(q,frame,context,reply);
    if(!resume || !q || !frame || !context || (!cod1NativeAnimEnabled && !cod1GenericMapOwner.program) || cod1GenericOperation.busy ||
       (q->method!=GSC_ACTOR_BEGIN_PREDICTION && q->method!=GSC_ACTOR_END_PREDICTION && q->method!=GSC_ACTOR_PREDICT_ANIM &&
        q->method!=GSC_ACTOR_LERP_POSITION && q->method!=GSC_ACTOR_PREDICT_ORIGIN_ANGLES) ||
       q->now_ms!=level.time || !q->runtime_identity || !(receipt=ActorReserveReceipt(q->entity.epoch)) ||
       (slot=q->entity.slot)>=MAX_GENTITIES || !(index=cod1ActorByEntity[slot]) ||
       index>COD1_ACTOR_CAPACITY)return "Actor prediction receiver unavailable";
    r=cod1GenericActors+(index-1);
    if(!r->used || !r->nodes || !r->names || !r->notify || !r->catalog || !r->revision ||
       r->runtime!=q->runtime_identity || r->lease.actorIndex!=index-1 ||
       !ActorRefEqual(&q->entity,&r->lease.entity) ||
       !ActorReservePhysical(r,frame,&first,&topology))return "Actor prediction owner unavailable";
    if(q->method==GSC_ACTOR_LERP_POSITION)return ActorLerpPosition(r,q,frame,context,&first,topology);
    if(q->method==GSC_ACTOR_PREDICT_ORIGIN_ANGLES) {
        if(!ActorReserveMatches(r,frame,&first,topology))return "PredictOriginAndAngles reserve unavailable";
        return ActorPredictionPublish(r,q,frame,context)?NULL:"PredictOriginAndAngles publication refused";
    }
    begin=q->method==GSC_ACTOR_BEGIN_PREDICTION;
    if(begin && !G_Cod1ActorReserveSettled())return "nested BeginPrediction";
    step=q->method==GSC_ACTOR_PREDICT_ANIM;
    resources=step?ActorPredictionResources():0;
    if(step && !G_Cod1ActorReserveSettled() && cod1ActorReserve.record!=r)return "PredictAnim foreign reserve";
    if(!step && !begin && cod1ActorReserve.record!=r)return "EndPrediction without matching BeginPrediction";
    memcpy(&before,r,sizeof(before));
    bank=cod1GenericMapOwner;
    identity=r->notify->ownerIdentity;
    serial=r->notify->serial;
    /* Last external call before committing. Re-resolve the physical state
     * even if all VM task and Session checks were successful. */
    if(!receipt || !identity || !G_Cod1GamePredictionCurrent(q,frame,context) ||
       cod1GenericOperation.busy || receipt!=ActorReserveReceipt(q->entity.epoch) ||
       memcmp(&bank,&cod1GenericMapOwner,sizeof(bank)) ||
       memcmp(r,&before,sizeof(before)) || r->notify->ownerIdentity!=identity ||
       r->notify->serial!=serial)return "Actor prediction owner changed";
    if(step) {
        if(resources!=ActorPredictionResources())return "PredictAnim clip resources changed";
        if(!topology || G_Cod1ActorReserveSettled()) {
            if(!ActorReservePhysical(r,frame,&after,&topologyAfter) ||
               topology!=topologyAfter || memcmp(&first,&after,sizeof(first)))return "PredictAnim phase changed";
            if(!topology) {
                *resume=0;
                return NULL;
            }
        } else if(cod1ActorReserve.record!=r || cod1ActorReserve.topology!=topology ||
                  memcmp(&first,&cod1ActorReserve.phase,sizeof(first)))return "PredictAnim reserve changed";
        /* The reserved path rechecks the physical owner in ActorReserveClock. */
        return ActorPredictionStep(r,q,frame,context,resume)?NULL:"PredictAnim step refused";
    }
    if(!begin) {
        /* End rechecks the physical owner against this saved phase. */
        if(cod1ActorReserve.topology!=topology ||
           memcmp(&cod1ActorReserve.phase,&first,sizeof(first)))return "EndPrediction phase changed";
        return ActorReserveEnd(r,frame)?NULL:"EndPrediction restore refused";
    }
    if(!G_Cod1ActorReserveSettled() || !ActorReservePhysical(r,frame,&after,&topologyAfter) ||
       topology!=topologyAfter || memcmp(&first,&after,sizeof(first)) ||
       !(o=ActorPredictionTree(r)) || !ActorReserveBegin(r,o,&after,topologyAfter))return "BeginPrediction snapshot refused";
    return NULL;
}

static void ActorReserveRetire(unsigned index) {
    if(cod1ActorReserve.owner==cod1ActorXAnim+index) {
        ActorReserveClear();
        /* Deletion is not a matching End. Only the map reset clears this. */
        cod1ActorReserve.revoked=1;
    }
}

static int ActorReserveCommitCommand(C1ActorXAnimCommand *edit) {
    if(cod1ActorReserve.owner!=edit->owner)
        return !edit->reserveFrame && C1XAnimApply(&edit->tx);
    return edit->direct && !edit->specialized && edit->stage==edit->source &&
        ActorReserveApply(edit->stage,edit->reserveFrame,&edit->tx,0);
}
