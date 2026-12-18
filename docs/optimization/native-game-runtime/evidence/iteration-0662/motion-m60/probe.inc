/* Snapshot before and after the existing sight projection, never during X52. */
static int M60Roster(const C1FirstSightOwner*h,M60Result*r){
    unsigned char saved[108],discard[108];
    unsigned short cw=0x027f;uint32_t mx,nearest=0x1f80;
    int rc;
    if(!h->entry||m60Birth.failed||m60Birth.epoch!=cod1EntityEpoch||
       !G_Cod1ActorReserveSettled()||!ActorFirstSightSame(h))return 17;
    __asm fnsave saved
    __asm stmxcsr mx
    __asm fldcw cw
    __asm ldmxcsr nearest
    rc=M60Collect(h,r);
    __asm fnsave discard
    __asm ldmxcsr mx
    __asm frstor saved
    if(rc)return rc;
    if(m60Birth.failed||m60Birth.epoch!=cod1EntityEpoch||r->occupied!=m60Birth.count||
       r->serialLimit!=cod1ActorSerial||r->completion!=h->completion||
       !G_Cod1ActorReserveSettled()||!ActorFirstSightSame(h))return 18;
    return 0;
}
/* Only a projected, fresh, missed, single player observation. A real binding
 * would have to be installed after the row and before a committed rank. */
static int M60Miss(const C1FirstSightOwner*h,const C1FirstSightResult*y,const M60Result*r){
    const cod1ActorLease_t*t=&h->target;
    const cod1ActorRecord_t*a=cod1Actors+h->prepared.lease.actorIndex;
    const unsigned j=t->sentientIndex;
    unsigned i,opponents=0;
    uint32_t threshold;
    c1per14Row_t expected={0};
    if(j>=36||h->plan.team!=1||h->plan.mask!=4||h->plan.count!=1||h->plan.cursor!=1||
       memcmp(&r->row[j].lease,t,sizeof(*t))||r->row[j].team!=2||
       y->issued||y->hit||y->queries!=h->plan.queries||y->m60Order!=1234||
       y->best.target.serial||y->best.score!=INT32_MIN+1||y->best.delayed!=1||
       a->observationTargets[j].serial||!ActorVisibilityBinding(a,t))return 0;
    for(i=0;i<36;i++){
        if(!r->row[i].lease.serial)continue;
        if((unsigned)r->row[i].team>4)return 0;
        if(r->row[i].team==2)++opponents;
    }
    memcpy(&threshold,&a->defaults.allocation.visibilitythreshold,4);
    if(opponents!=1||threshold<0x00800000u||threshold>=0x7f800000u||
       memcmp(&expected,a->observations.row+j,sizeof(expected)))return 0;
    expected.word[2]=(uint32_t)h->entry->now;
    return !memcmp(&expected,&y->row,sizeof(expected))&&
      y->m60Binding.serial==t->serial&&ActorRefEqual(&y->m60Binding.owner,&t->entity);
}
