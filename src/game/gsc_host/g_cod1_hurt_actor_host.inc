/* 43B90 may run inside UPDATE, where the controller still owns a staged
 * Actor and the certified contact world must not acquire a sound entity.
 * Keep actual hits, in area order, only until this same controller closes.
 * A brush owns one timestamp. At most one hit per slot can be pending. */
extern int G_Cod1ActorHurtTarget(const cod1ActorLease_t *);
extern int G_Cod1ActorHurtApply(const C1MCRequest *,const C1MCPrepared *,
    const GscEntityRef *,int,int);
typedef struct {
    GscEntityRef victim,brush;
    uint64_t serial,generation,session;
    int now,stamp,damage,flags,noise;
} GscHurtEntry;
static GscHurtEntry gscHurtEntries[MAX_GENTITIES];
static const GscHurtEntry *GscHurtDelivery(void){
    unsigned n=gscFrameCursor.hurtDelivery;
    return n&&n<=gscFrameCursor.hurtCount&&n<=MAX_GENTITIES?gscHurtEntries+n-1:NULL;
}
static int GscHurtActorActivate(const GscEntityRef *victim,uint64_t serial,
        const GscEntityRef *brush,int (*world)(void *),void *contact){
    C1MCCursor *clock=&gscFrameCursor.mapClock;
    const C1MCPrepared *row;
    gentity_t before=g_entities[brush->slot];
    GscHurtEntry entry={0};
    unsigned index=gscFrameCursor.hurtCount;
    int target,hit;
    if(GscHurtDelivery()||index>=MAX_GENTITIES||gscFrameCursor.stage!=GSC_FRAME_ACTORS||
       clock->controller>=clock->count||clock->count>C1MC_CAPACITY||
       !clock->q.generation||clock->q.now!=level.time||
       clock->q.gameFrame!=level.framenum||clock->q.binding.bank.id!=gscTestId)return 0;
    row=clock->owners+clock->controller;
    if(row->body||!GscVehicleRef(victim,&row->lease.entity)||serial!=row->lease.serial||
       (target=G_Cod1ActorHurtTarget(&row->lease))<0)return 0;
    entry.victim=*victim;entry.brush=*brush;entry.serial=serial;
    entry.generation=clock->q.generation;entry.now=clock->q.now;entry.session=gscTestId;
    entry.damage=before.damage;entry.flags=before.spawnflags;entry.noise=before.noise_index;
    if(!GscHurtBegin(brush,victim,&before,world,contact,C1_MULTI_SCRIPT,1,target,&hit))return 0;
    if(!hit)return 1;
    entry.stamp=g_entities[brush->slot].timestamp;
    if(!GscHurtEnd(brush,entry.stamp)||world(contact)!=1||gscFrameCursor.hurtCount!=index||
       clock->controller>=clock->count||row!=clock->owners+clock->controller||
       entry.generation!=clock->q.generation||entry.session!=gscTestId||
       !GscVehicleRef(&entry.victim,&row->lease.entity)||serial!=row->lease.serial||
       G_Cod1ActorHurtTarget(&row->lease)!=target)return 0;
    gscHurtEntries[index]=entry;
    gscFrameCursor.hurtCount=index+1;
    return 1;
}
static int GscHurtDeliveryCurrent(const C1MCRequest *q,const C1MCPrepared *row){
    const GscHurtEntry *h=GscHurtDelivery();
    const gentity_t *e;
    if(!h||!G_Cod1GscMapPoseCurrent(q,row)||row->body||
       !GscVehicleRef(&h->victim,&row->lease.entity)||h->serial!=row->lease.serial||
       h->generation!=q->generation||h->now!=q->now||h->session!=gscTestId||
       !G_Cod1EntitySameAllocation(&h->victim)||G_Cod1PathTriggerRole(&h->brush)!=16||
       gscTestStopRequested)return 0;
    e=g_entities+h->brush.slot;
    return e->timestamp==h->stamp&&e->damage==h->damage&&e->spawnflags==h->flags&&
        e->noise_index==h->noise&&!!e->touch==!(h->flags&32);
}
int G_Cod1GscHurtEvent(const C1MCRequest *q,const C1MCPrepared *row,
        const GscEntityRef *source,int action,int32_t take){
    GscCombatEventTicket ticket;
    GscEventValue values[2]={{0}};
    char error[GSC_SESSION_ERROR_CAP]={0};
    int awakened=-1,damage=action==DD_DAMAGE;
    if(!GscHurtDeliveryCurrent(q,row)||!source||!GscVehicleRef(source,&GscHurtDelivery()->brush)||
       (action!=DD_CHECK&&action!=DD_DAMAGE&&action!=DD_DEATH)||
       (damage?(take<=0||(double)(float)take!=(double)take):take!=0))return 0;
    G_Cod1GscTestCombatCapture(g_entities+row->lease.entity.slot,g_entities+source->slot,&ticket);
    if(!ticket.tracked||ticket.sourceTracked!=1||ticket.attacker.kind!=GSC_EVENT_ENTITY||
       !GscVehicleRef(&ticket.owner,&row->lease.entity)||!GscVehicleRef(&ticket.attacker.entity,source)||
       !GscTestCombatSourceCurrent(&ticket)||!G_Cod1GscTestCombatCurrent(&ticket)||
       !GscHurtDeliveryCurrent(q,row))return 0;
    if(action==DD_CHECK)return 1;
    if(damage){values[0].kind=GSC_EVENT_NUMBER;values[0].number=(float)take;}
    values[damage]=ticket.attacker;
    if(!gsc_session_notify_entity_with_payload(gscTestSession,gscTestId,&ticket.owner,
            damage?"damage":"death",values,1+damage,&awakened,error,sizeof(error))||awakened<0){
        G_Printf("[hurt] actor %u trigger %u event refused %s\n",row->lease.entity.slot,source->slot,error);
        return 0;
    }
    return G_Cod1GscTestCombatCurrent(&ticket)&&GscTestCombatSourceCurrent(&ticket)&&
        GscHurtDeliveryCurrent(q,row);
}
int G_Cod1GscHurtDrain(const C1MCRequest *q,const C1MCPrepared *row){
    unsigned count=gscFrameCursor.hurtCount;
    if(!count)return 1;
    if(GscHurtDelivery()||count>MAX_GENTITIES)return 0;
    for(unsigned i=0;i<count;i++){
        const GscHurtEntry *h=gscHurtEntries+i;
        gscFrameCursor.hurtDelivery=i+1;
        if(!GscHurtDeliveryCurrent(q,row))goto failed;
        if(!(h->flags&4))G_Sound(g_entities+h->victim.slot,h->noise);
        if(!GscHurtDeliveryCurrent(q,row)||
           !G_Cod1ActorHurtApply(q,row,&h->brush,h->damage,h->flags)||
           !GscHurtDeliveryCurrent(q,row)||count!=gscFrameCursor.hurtCount)goto failed;
    }
    gscFrameCursor.hurtDelivery=0;gscFrameCursor.hurtCount=0;return 1;
failed:
    gscFrameCursor.hurtDelivery=0;return 0;
}
