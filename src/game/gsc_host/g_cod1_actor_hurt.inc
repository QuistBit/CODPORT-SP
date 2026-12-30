/* The actor controller and path pass both use the real 11E10 sweep.
 * 43b90 reads the native +129 cell, not the donor's dormant takedamage. */
extern int G_Cod1GscHurtEvent(const C1MCRequest *,const C1MCPrepared *,
    const GscEntityRef *,int,int32_t);
extern int G_Cod1GscHurtDrain(const C1MCRequest *,const C1MCPrepared *);
int G_Cod1ActorHurtTarget(const cod1ActorLease_t *lease){
    const cod1ActorRecord_t *a;
    if(!lease||lease->kind!=COD1_ACTOR_LEASE_ACTOR||lease->actorIndex>=COD1_ACTOR_CAPACITY||
       !ActorLeaseValid(lease))return -1;
    a=cod1Actors+lease->actorIndex;
    if(!a->nativeDataInitialized||a->nativeData.entity.nativeKind!=11||
       a->serial!=lease->serial||!ActorRefEqual(&a->owner,&lease->entity))return -1;
    return a->nativeData.entity.takedamage!=0;
}
/* 18800: MOD_TRIGGER_HURT (23), hit location none (0), no point or
 * direction. This is a physical non-Sentient attacker, not script damage
 * and not WORLD. Keep the actual active stack through damage and death. */
int G_Cod1ActorHurtApply(const C1MCRequest *q,const C1MCPrepared *row,
        const GscEntityRef *source,int amount,int flags){
    cod1ActorRecord_t *a;
    const cod1ActorLease_t *l;
    gentity_t *e;
    C1ScriptDamage input={0},plan;
    cod1ActorCriticalState_t states,projected;
    const float none[3]={0};
    float coefficient;
    uint64_t runtime;
    int killed,filter;
    if(!q||!row||row->body||!source||!amount||(unsigned)flags>63u||(flags&2)||
       !(runtime=q->binding.key.runtime)||!G_Cod1GscHurtEvent(q,row,source,DD_CHECK,0))return 0;
    l=&row->lease;
    if(G_Cod1ActorHurtTarget(l)<0||!(a=ActorDamageRecord(l->entity,l->serial)))return 0;
    filter=ActorDamageFilter(a,runtime);
    if(filter==C1_DAMAGE_IGNORED)return 1;
    if(filter!=C1_DAMAGE_APPLIED||!G_Cod1DamageTableCurrent(l->entity.epoch))return 0;
    coefficient=cod1DamageTable.values[0];
    e=g_entities+l->entity.slot;
    if(e->health!=a->nativeData.entity.health)return 0;
    input.amount=amount;states=ActorStateQueueKernel(a);
    if(!isfinite(coefficient)||coefficient<0||!SDQueueValid(&states)||
       !SDTake(SD_ACTOR,e->health,a->allowDeathCC,coefficient,&states,input,&plan))return 0;
    if(plan.take&&((double)(float)plan.take!=(double)plan.take||
       ActorDamageProjection(a,runtime,plan.after<=0,NULL,source,1,&projected,NULL)==SD_INVALID))return 0;
    SDDeferImpact(&plan,&a->deathPendingD0,&a->deferredDirectionValid,a->deferredDirection);
    if(!plan.take)return 1;
    e->health=a->nativeData.entity.health=plan.after;
    if(!G_Cod1GscHurtEvent(q,row,source,DD_DAMAGE,plan.take)||!ActorLeaseValid(l))return 0;
    killed=G_Cod1ActorDamageAfterNotify(l->entity,l->serial);
    if(killed<0)return 0;
    if(killed){
        if(!G_Cod1GscHurtEvent(q,row,source,DD_DEATH,0)||!ActorLeaseValid(l))return 0;
    }
    return ActorDamageFinish(l->entity,l->serial,runtime,none,&plan,killed,NULL,source,0,1,NULL);
}
