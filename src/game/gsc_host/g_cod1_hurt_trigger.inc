/* GAME 43b90. Only a genuine contact on a completed 43d00 brush can
 * reserve its shared timer. A disabled or cooling brush still exists.
 * 43810 precedes the timer. Damage filtering is receiver-specific. */
static int GscHurtCurrent(const GscEntityRef *q,const GscEntityRef *victim,
        const gentity_t *snapshot,int now,int (*current)(void *),void *context){
    return current(context)==1&&now==level.time&&!gscTestStopRequested&&
        G_Cod1EntitySameAllocation(victim)&&G_Cod1PathTriggerRole(q)==16&&
        !memcmp(snapshot,g_entities+q->slot,sizeof(*snapshot));
}
static int GscHurtBegin(const GscEntityRef *brush,const GscEntityRef *victim,
        const gentity_t *before,int (*current)(void *),void *context,
        int producer,int actor,int damageable,int *hit){
    GscEntityRef q=*brush,v=*victim;
    int now=level.time;
    int interval=(before->spawnflags&16)?1000:100;
    *hit=0;
    if(q.slot==v.slot||!GscHurtCurrent(&q,&v,before,now,current,context))return 0;
    if(!before->touch||!damageable||((before->spawnflags&2)&&actor)||
       before->timestamp>now)return 1;
    if(now<0||now>INT_MAX-interval||
       (producer!=C1_MULTI_INACTIVE&&!GscMapTriggerOffer(&q,&v,producer==C1_MULTI_SCRIPT))||
       !GscVehicleRef(brush,&q)||!GscVehicleRef(victim,&v)||
       !GscHurtCurrent(&q,&v,before,now,current,context))return 0;
    g_entities[q.slot].timestamp=now+interval;
    *hit=1;
    return 1;
}
static int GscHurtSound(const GscEntityRef *brush,const GscEntityRef *victim,
        int (*current)(void *),void *context){
    gentity_t active=g_entities[brush->slot];
    int now=level.time;
    if(!(active.spawnflags&4))G_Sound(g_entities+victim->slot,active.noise_index);
    return GscHurtCurrent(brush,victim,&active,now,current,context);
}
static int GscHurtEnd(const GscEntityRef *brush,int stamp){
    gentity_t *e;
    if(G_Cod1PathTriggerRole(brush)!=16)return 0;
    e=g_entities+brush->slot;
    if(e->timestamp!=stamp)return 0;
    if(e->spawnflags&32)e->touch=NULL;
    return 1;
}
