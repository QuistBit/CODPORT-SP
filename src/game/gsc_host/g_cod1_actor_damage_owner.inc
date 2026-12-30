#include "g_cod1_actor_damage_owner.h"
/* The allocation serial joins the same Actor, Sentient and entity. Current
 * state is independently owned. Only the prospective queue gates 4E7F0. */
static cod1ActorRecord_t *ActorDamageCapture(GscEntityRef ref,uint64_t serial,cod1ActorLease_t *out){
    cod1ActorLease_t lease;
    cod1ActorRecord_t *a;
    const cod1ActorTurretMount_t *m;
    if(cod1ActorCriticalBusy||!ActorCriticalCapture(&ref,&lease)||
       (serial&&serial!=lease.serial)||g_entities[ref.slot].client)return NULL;
    a=cod1Actors+lease.actorIndex;
    m=&a->turretMount;
    if(!a->nativeDataInitialized||a->nativeData.entity.nativeKind!=11||
       !m->initialized||m->serial!=lease.serial||
       m->currentTop<0||m->currentTop>=COD1_CRITICAL_STACK_CAPACITY||
       m->currentStack[m->currentTop]<1||m->currentStack[m->currentTop]>11)return NULL;
    if(out)*out=lease;
    return a;
}
static cod1ActorRecord_t *ActorDamageRecord(GscEntityRef ref,uint64_t serial){
    return ActorDamageCapture(ref,serial,NULL);
}
uint64_t G_Cod1ActorDamageIdentity(GscEntityRef ref){
    const cod1ActorRecord_t *a=ActorDamageRecord(ref,0);
    return a?a->serial:0;
}
/* Synchronous GAME commit after the final command fence. No callbacks
 * between reading the state queue and the two ordered writes. */
static int ActorDamageAdmitted(cod1ActorRecord_t *,uint64_t,const C1ScriptDamage *);
static int ActorDamageFilter(const cod1ActorRecord_t *a,uint64_t runtime){
    if(!runtime)return C1_DAMAGE_REFUSED;
    if(!a->nativeData.entity.takedamage||g_reloading.integer||
       (a->nativeData.entity.nativeEntityFlags&UINT32_C(1)))return C1_DAMAGE_IGNORED;
    if(a->nativeData.entity.cell01bc!=1||a->nativeData.entity.cell01c0!=1)return C1_DAMAGE_REFUSED;
    return C1_DAMAGE_APPLIED;
}
int G_Cod1ActorDamageApply(GscEntityRef ref,uint64_t serial,uint64_t runtime,float amount,
    const float *point,C1ScriptDamage *out){
    cod1ActorRecord_t *a;
    gentity_t *entity;
    cod1ActorCriticalState_t q;
    C1ScriptDamage p;
    if(!serial||!point||!out||!G_Cod1DamageTableCurrent(ref.epoch)||!(a=ActorDamageRecord(ref,serial)))return 0;
    entity=g_entities+ref.slot;
    /* 4C29C and 4C2E4 initialize the native +129/+134 cells.
     * The retained RTCW body can still be marked non-damageable.
     * 18816 reads the registered VM cvar mirror, never a new trap.
     * This is the nonclient Actor branch only. In particular a client
     * can receive velocity before the +134 bit 0 check. */
    {
        int result=ActorDamageFilter(a,runtime);
        if(result!=C1_DAMAGE_APPLIED)return result;
    }
    q=ActorStateQueueKernel(a);
    if(entity->health!=a->nativeData.entity.health)return 0;
    if(!SDPlan(SD_ACTOR,amount,entity->r.currentOrigin,point,entity->health,
               a->allowDeathCC,cod1DamageTable.values[C1_DAMAGE_SCRIPT_LOCATION],&q,&p))return 0;
    if(p.take&&!ActorDamageAdmitted(a,runtime,&p))return 0;
    SDDeferImpact(&p,&a->deathPendingD0,&a->deferredDirectionValid,a->deferredDirection);
    if(p.take)entity->health=a->nativeData.entity.health=p.after;
    *out=p;
    return C1_DAMAGE_APPLIED;
}
/* 18800 observes the current receiver again after damage, before death.
 * Keep the two views of the Actor's health cell coherent at both notices.
 * A script may have changed health or released the original allocation. */
int G_Cod1ActorDamageAfterNotify(GscEntityRef ref,uint64_t serial){
    cod1ActorRecord_t *a;
    gentity_t *entity;
    int32_t after;
    int killed;
    if(!serial||!(a=ActorDamageRecord(ref,serial)))return -1;
    entity=g_entities+ref.slot;
    if(entity->health!=a->nativeData.entity.health)return -1;
    killed=SDDeath(entity->health,&after);
    if(killed>0&&after!=entity->health)entity->health=a->nativeData.entity.health=after;
    return killed;
}
/* 4E6E8..4E743 samples fresh health and prospective states later in Think.
 * Zero means no request. This read never clears D0 or calls the scheduler.
 * The positive output is a raw integer for the common GAME damage path. */
int G_Cod1ActorDamageDeferredRead(GscEntityRef ref,uint64_t serial,int32_t *amount){
    const cod1ActorRecord_t *a;
    cod1ActorCriticalState_t q;
    int i,health;
    if(!serial||!amount||!(a=ActorDamageRecord(ref,serial)))return 0;
    if(!a->deathPendingD0){*amount=0;return 1;}
    q=ActorStateQueueKernel(a);
    if(!SDQueueValid(&q))return 0;
    for(i=0;i<=q.top;++i)if(q.stack[i]==9||q.stack[i]==11){*amount=0;return 1;}
    health=g_entities[ref.slot].health;
    if(health!=a->nativeData.entity.health||health<1||health==INT32_MAX)return 0;
    *amount=health+1;return 1;
}
