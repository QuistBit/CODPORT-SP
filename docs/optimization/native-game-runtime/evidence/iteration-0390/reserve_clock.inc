/* Clock-only request after the owner has validated its step and packet.
 * No pending receipt may be retired by the exchange. No callbacks here. */
static int ActorReserveClock(C1GARecord *r,uint64_t frame,c1XAnimTxn_t *tx) {
    unsigned i;
    if(!ActorReserveCurrent(r,frame) || !tx || tx->failed ||
       tx->tree!=&cod1ActorReserve.owner->tree || tx->revision!=tx->tree->revision)return 0;
    for(i=0;i<tx->count;i++) {
        const c1XAnimChange_t *e=tx->changes+i;
        unsigned n=e->ordinal;
        if(n>=C1GA_COUNT || (e->present && (e->row.flag.token!=r->notify->flags[n].token ||
           e->row.registrationGeneration!=r->notify->generation[n])))return 0;
    }
    if(!ActorReserveApply(r,frame,tx))return 0;
    ActorXAnimFrameMirror(r,tx,0);
    for(i=0;i<tx->count;i++)if(!tx->changes[i].present) {
        unsigned n=tx->changes[i].ordinal;
        (void)ActorGenericNameSet(r,n,NULL,0);
        r->notify->generation[n]=0;
        r->notify->pendingTick[n]=0;
    }
    cod1ActorReserve.owner->importedRevision=++r->revision;
    return 1;
}
