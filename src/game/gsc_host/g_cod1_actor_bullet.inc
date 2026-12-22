/* 48BD0 dispatches a typed location hit to 18800. The target is a native
 * Actor allocation. The retained server body is only a spatial handle. */
#include "../g_cod1_gsc_combat.h"
#include "g_cod1_actor_bullet.h"

int G_Cod1ActorShotActive(void){
    return cod1LocoResources.epoch&&cod1LocoResources.epoch==cod1EntityEpoch&&
        cod1EntityReady&&!level.spawning&&!level.restarted&&ActorMapAvailable();
}
static cod1ActorRecord_t *ActorShotOwner(const cod1ActorLease_t*source,
    const cod1ActorLease_t*victim,const cod1LocationPart_t*hit,uint64_t runtime,int now){
    cod1SpatialActorKey_t key;
    cod1ActorRecord_t*a;
    C1GARecord*g;
    if(now!=level.time||!runtime||!G_Cod1ActorShotActive()||
       !ActorLeaseValid(source)||source->kind!=COD1_ACTOR_LEASE_PLAYER||
       !G_Cod1PlayerLifetimeOwnsSentient(&source->entity,source->serial)||
       !ActorLeaseValid(victim)||victim->kind!=COD1_ACTOR_LEASE_ACTOR||
       !(a=ActorDamageRecord(victim->entity,victim->serial))||a!=cod1Actors+victim->actorIndex||
       !a->spatial.linked||a->spatial.busy||!a->dobj.present||a->dobj.busy||
       a->dobj.summary.topologySerial!=hit->topology||hit->model>=a->dobj.summary.modelCount||
       hit->bone>=a->dobj.summary.boneCount||a->modelBusy||a->modelMethodBusy||
       !G_Cod1DamageTableCurrent(victim->entity.epoch))return NULL;
    /* A second round can still intersect a falling Actor before 596A7
     * switches its contents to corpse. 18800 still notifies damage and
     * death, but the active state 6 does not queue another transition. */
    if(!a->alive){
        cod1ActorLease_t falling;
        /* Two fire events may be drained before the next Actor update.
         * The outgoing combat pose is valid only for the exact pending
         * SET 6. Once consumed, require the selected death pose. */
        if(a->nativeData.entity.health>0||a->nativeData.entity.health!=g_entities[victim->entity.slot].health||
           !(a->turretMount.currentStack[a->turretMount.currentTop]==6?
             ActorMapDeathPoseLease(&victim->entity,&falling):
             ActorMapPendingTagLease(&victim->entity,&falling))||
           memcmp(&falling,victim,sizeof(falling)))return NULL;
    }
    key=ActorSpatialKey(victim);
    g=cod1GenericActors+victim->actorIndex;
    if(memcmp(&key,&hit->actor,sizeof(key))||!g->used||g->runtime!=runtime||
       memcmp(&g->lease,victim,sizeof(*victim)))return NULL;
    return a;
}
int G_Cod1ActorShotDamage(const GscEntityRef*player,const cod1LocationTraceResult_t*hit,
                         const float*direction,int damage){
    cod1ActorLease_t source,victim;
    GscEntityRef ref;
    GscCombatEventTicket ticket;
    C1ScriptDamage plan;
    cod1ActorCriticalState_t state,projected;
    cod1ActorRecord_t*a;
    gentity_t*ent;
    uint64_t runtime;
    int now=level.time,stage=1,killed,hp;
    unsigned location;
    if(!player||player->slot||!hit||!direction||damage<=0||
       hit->version!=COD1_LOCATION_TRACE_VERSION||hit->bytes!=sizeof(*hit)||
       hit->trace.entityNum<MAX_CLIENTS||hit->trace.entityNum>=level.num_entities||
       (hit->part.kind!=COD1_LOCATION_BOX&&hit->part.kind!=COD1_LOCATION_SURFACE)||
       hit->part.actor.slot!=(unsigned)hit->trace.entityNum||
       !SentientLeaseForEntity(player,&source))return 0;
    ent=g_entities+hit->trace.entityNum;
    if(!G_Cod1EntityCapture(ent,&ref)||!ActorDamageCapture(ref,0,&victim))goto fail;
    runtime=cod1GenericActors[victim.actorIndex].runtime;
    stage=2;
    a=ActorShotOwner(&source,&victim,&hit->part,runtime,now);
    if(!a)goto fail;
    if(!a->nativeData.entity.takedamage||g_reloading.integer||
       (a->nativeData.entity.nativeEntityFlags&UINT32_C(1)))return 1;
    stage=3;
    if(a->nativeData.entity.cell01bc!=1||a->nativeData.entity.cell01c0!=1)goto fail;
    G_Cod1GscTestCombatCapture(ent,g_entities,&ticket);
    if(!ticket.tracked||!ActorRefEqual(&ticket.owner,&ref)||
       ticket.attacker.kind!=GSC_EVENT_ENTITY||!ActorRefEqual(&ticket.attacker.entity,player)||
       !ActorShotOwner(&source,&victim,&hit->part,runtime,now))goto fail;
    state=ActorStateQueueKernel(a);hp=ent->health;
    stage=4;
    if(!SDBulletPlan(damage,direction,a->nativeData.entity.cell0010,hit->part.hitGroup,
        cod1DamageTable.values,C1_DAMAGE_LOCATION_COUNT,hp,a->allowDeathCC,&state,&plan,&location))goto fail;
    stage=5;
    if(plan.take&&ActorDamageProjection(a,runtime,plan.after<=0,&source,&projected)==SD_INVALID)goto fail;
    if(plan.prevented)a->deathPendingD0=1;
    if(!plan.take)return 1;
    /* Damage precedes death. A notification can change health, the target
     * stack or allocation. Do not retain an unvalidated pointer across it. */
    ent->health=a->nativeData.entity.health=plan.after;
    stage=6;
    if(!G_Cod1GscPlayerImpactEvent(&ticket,plan.take,1)||
       !(a=ActorShotOwner(&source,&victim,&hit->part,runtime,now)))goto fail;
    killed=SDDeath(ent->health,&hp);
    if(killed){
        ent->health=a->nativeData.entity.health=hp;
        stage=7;
        if(!G_Cod1GscPlayerImpactEvent(&ticket,0,0)||
           !ActorShotOwner(&source,&victim,&hit->part,runtime,now))goto fail;
    }
    stage=8;
    if(!ActorDamageFinish(ref,victim.serial,runtime,hit->trace.endpos,&plan,killed,&source,location))goto fail;
    if(g_debugMove.integer>1)
        G_Printf("[map damage] tick=%d slot=%u source=%u group=%s amount=%d take=%d hp=%d killed=%d\n",
            now,ref.slot,player->slot,cod1DamageNames[location],damage,plan.take,ent->health,killed);
    return 1;
fail:
    G_Printf("[map damage] refused tick=%d slot=%d stage=%d group=%u amount=%d\n",
        now,hit->trace.entityNum,stage,hit->part.hitGroup,damage);
    return 0;
}
