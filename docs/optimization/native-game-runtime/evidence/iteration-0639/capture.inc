/* X01 test-only. Read the committed row and private proposal together before
 * the journal is applied. Retain scalars only. Emit after successful Drain. */
typedef struct {
    unsigned node,source,leaf,payload,old,from,to,token;
    uint64_t row,registration;
    int before,after;
} X01Note;
static struct {
    uint64_t frame,identity,lease,epoch,birth;
    int now,armed,ready,pending;
    unsigned slot,pass,queued,watch,requested,used,count,resume;
    X01Note notes[C1ANC14_MAX_NOTES];
} x01;
static unsigned X01Bits(float f){
    unsigned v;
    memcpy(&v,&f,4);
    return v;
}
static void X01Arm(int now,uint64_t frame,unsigned slot,uint64_t epoch,uint64_t birth,
                   uint64_t lease,uint64_t identity,unsigned queued){
    int again=x01.pending&&x01.frame==frame&&x01.now==now&&x01.slot==slot&&
        x01.epoch==epoch&&x01.birth==birth&&x01.lease==lease&&x01.identity==identity;
    x01.pass=again?x01.pass+1:0;
    x01.watch=queued?queued:again?x01.watch:0;
    x01.now=now;x01.frame=frame;x01.slot=slot;x01.epoch=epoch;x01.birth=birth;
    x01.lease=lease;x01.identity=identity;x01.queued=queued;
    x01.armed=1;x01.ready=x01.pending=0;
}
static void X01Capture(const c1XAnimTxn_t*tx,float dt,const c1agc14Step_t*s){
    unsigned k;
    if(!x01.armed)return;
    x01.armed=0;
    if(s->count>C1ANC14_MAX_NOTES)return;
    x01.count=s->count;x01.resume=s->resume;
    x01.requested=X01Bits(dt);x01.used=X01Bits(s->usedDt);
    if(!s->count&&!s->resume&&!x01.watch&&!x01.pass)return;
    for(k=0;k<(s->count?s->count:1);++k){
        X01Note*n=x01.notes+k;
        unsigned p;
        const c1XAnimRow_t *a,*b;
        memset(n,0,sizeof(*n));
        n->node=s->count?s->event[k].node:x01.watch;
        if(s->count){n->leaf=s->event[k].leaf;n->payload=s->event[k].payload;}
        else if(!x01.watch)continue;
        a=C1XAnimGet(tx->tree,n->node);b=C1XAnimRead(tx,n->node);
        if(!a||!b)continue;
        n->row=a->generation;n->registration=a->registrationGeneration;n->token=a->flag.token;
        n->before=a->flag.cursor;n->after=b->flag.cursor;
        /* A sync root supplies the Notify interval to all descendants. */
        n->source=n->node;
        for(p=n->node;p;){
            p=tx->tree->defs[p].parent;
            if(tx->tree->defs[p].flags&3)n->source=p;
        }
        a=C1XAnimGet(tx->tree,n->source);b=C1XAnimRead(tx,n->source);
        if(!a||!b)continue;
        n->old=X01Bits(a->server.oldPhase);n->from=X01Bits(a->server.phase);
        n->to=X01Bits(b->server.phase);
    }
    if(s->count)x01.watch=s->event[0].node;
    x01.ready=1;
}
static void X01Publish(void){
    unsigned k;
    if(!x01.ready)return;
    x01.ready=0;x01.pending=!!x01.resume;
    for(k=0;k<(x01.count?x01.count:1);++k){
        const X01Note*n=x01.notes+k;
        G_Printf("[X01] t=%d frame=%llu slot=%u epoch=%llu birth=%llu lease=%llu tree=%llu pass=%u "
                 "queued=%u dt=%08x used=%08x resume=%u count=%u index=%u node=%u source=%u "
                 "row=%llu reg=%llu token=%u old=%08x from=%08x to=%08x cur=%d next=%d leaf=%u payload=%u\n",
                 x01.now,x01.frame,x01.slot,x01.epoch,x01.birth,x01.lease,x01.identity,x01.pass,
                 x01.queued,x01.requested,x01.used,x01.resume,x01.count,k,n->node,n->source,
                 n->row,n->registration,n->token,n->old,n->from,n->to,n->before,n->after,n->leaf,n->payload);
    }
}
