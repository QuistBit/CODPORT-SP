#include "g_cod1_actor_damage_owner.h"
/* The allocation serial joins the same Actor, Sentient and entity. Current
 * state is independently owned. Only the prospective queue gates 4E7F0. */
static cod1ActorRecord_t *ActorDamageRecord(GscEntityRef ref,uint64_t serial){
    cod1ActorLease_t lease;
    cod1ActorRecord_t *a;
    const cod1ActorTurretMount_t *m;
    if(cod1ActorCriticalBusy||!ActorCriticalCapture(&ref,&lease)||
       (serial&&serial!=lease.serial)||g_entities[ref.slot].client)return NULL;
    a=cod1Actors+lease.actorIndex;
    m=&a->turretMount;
    if(!m->initialized||m->serial!=lease.serial||
       m->currentTop<0||m->currentTop>=COD1_CRITICAL_STACK_CAPACITY||
       m->currentStack[m->currentTop]<1||m->currentStack[m->currentTop]>11)return NULL;
    return a;
}
uint64_t G_Cod1ActorDamageIdentity(GscEntityRef ref){
    const cod1ActorRecord_t *a=ActorDamageRecord(ref,0);
    return a?a->serial:0;
}
/* Synchronous GAME commit after the final command fence. No callbacks
 * between reading the state queue and the two ordered writes. */
int G_Cod1ActorDamageApply(GscEntityRef ref,uint64_t serial,float amount,
    const float *point,float coefficient,C1ScriptDamage *out){
    cod1ActorRecord_t *a;
    gentity_t *entity;
    cod1ActorCriticalState_t q;
    C1ScriptDamage p;
    if(!serial||!point||!out||!(a=ActorDamageRecord(ref,serial)))return 0;
    entity=g_entities+ref.slot;
    if(!entity->takedamage)return 0;
    q=ActorStateQueueKernel(a);
    if(!SDPlan(SD_ACTOR,amount,entity->r.currentOrigin,point,entity->health,
               a->allowDeathCC,coefficient,&q,&p))return 0;
    if(p.prevented)a->deathPendingD0=1;
    if(p.take)entity->health=p.after;
    *out=p;
    return 1;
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
    if(health<1||health==INT32_MAX)return 0;
    *amount=health+1;return 1;
}
