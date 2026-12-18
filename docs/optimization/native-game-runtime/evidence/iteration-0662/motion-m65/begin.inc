/* Map-private evidence, no pointer retained across a callback. */
static struct {
    unsigned stop,err,pending,births,actors,players,retired,rollback;
    unsigned phase,order,start,pm,returned,impact,unique,trigger,early,callbacks;
    unsigned first,firstSlot,firstKind,firstGen,firstAt,firstFlags;
    uint64_t firstSerial,playerSerial,completed;
    GscEntityRef ref;
    uint32_t ai;
    struct {unsigned start,end;cod1ActorLease_t lease;} born[36];
} m65;
static void M65Fail(unsigned n){if(!m65.err)m65.err=n;}
static unsigned M65Tick(void){
    if(m65.order==UINT32_MAX){M65Fail(1);return 0;}
    return ++m65.order;
}
static void M65Start(const GscEntityRef*r,uint32_t ai){
    if(m65.stop)return;
    if(m65.pending||!r->epoch||r->epoch!=m60Birth.epoch||r->epoch!=cod1EntityEpoch||
       m60Birth.failed||!r->generation||r->slot>=MAX_GENTITIES||
       (ai==COD1_ACTOR_NO_INDEX?r->slot!=0:(!r->slot||ai>=32))){M65Fail(2);return;}
    m65.start=M65Tick();m65.pending=1;m65.ref=*r;m65.ai=ai;
}
static void M65Retire(void){
    if(m65.stop||!m60Birth.epoch)return;
    M65Tick();++m65.retired;
    if(m65.pending)++m65.rollback;
    M65Fail(m65.pending?3:4);
}
static void M65Publish(const cod1ActorLease_t*k);
