/* 48BD0 dispatches a typed location hit to 18800. The target is a native
 * Actor allocation. The retained server body is only a spatial handle. */
#include "../g_cod1_gsc_combat.h"
#include "g_cod1_actor_bullet.h"
#include "../g_cod1_world_shot.h"

int G_Cod1ActorShotActive(void){
    return cod1LocoResources.epoch&&cod1LocoResources.epoch==cod1EntityEpoch&&
        cod1EntityReady&&!level.spawning&&!level.restarted&&ActorMapAvailable();
}
static cod1ActorRecord_t *ActorShotOwner(const cod1ActorLease_t*source,
    const cod1ActorLease_t*victim,const cod1LocationPart_t*hit,uint64_t runtime,int now,
    const GscCombatEventTicket*blast,const GscEntityRef*vehicle){
    cod1SpatialActorKey_t key;
    cod1ActorRecord_t*a;
    C1GARecord*g;
    if(now!=level.time||!runtime||!G_Cod1ActorShotActive()||
       !victim||(source?!ActorLeaseValid(source):vehicle?
         (blast||!vehicle->slot||vehicle->slot>=ENTITYNUM_WORLD||vehicle->epoch!=victim->entity.epoch||
          !G_Cod1EntitySameAllocation(vehicle)):!DamageSourceWorldCurrent(victim->entity.epoch))||
       (source&&vehicle)||
       (blast?(source||hit||!ActorRefEqual(&blast->owner,&victim->entity)||
         !G_Cod1GscBlastActorCurrent(blast,victim->serial,runtime,now)):(!source&&!hit&&!vehicle))||
       !ActorLeaseValid(victim)||victim->kind!=COD1_ACTOR_LEASE_ACTOR||
       !(a=ActorDamageRecord(victim->entity,victim->serial))||a!=cod1Actors+victim->actorIndex||
       (source&&(source->kind==COD1_ACTOR_LEASE_PLAYER?
        !G_Cod1PlayerLifetimeOwnsSentient(&source->entity,source->serial):
        !hit||!ActorDamageFoe(source,a)))||
       !a->spatial.linked||a->spatial.busy||!a->dobj.present||a->dobj.busy||
       (hit&&(a->dobj.summary.topologySerial!=hit->topology||hit->model>=a->dobj.summary.modelCount||
              hit->bone>=a->dobj.summary.boneCount))||a->modelBusy||a->modelMethodBusy||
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
             ActorMapDeathHitLease(&victim->entity,&falling):
             ActorMapPendingTagLease(&victim->entity,&falling))||
           memcmp(&falling,victim,sizeof(falling)))return NULL;
    }
    key=ActorSpatialKey(victim);
    g=cod1GenericActors+victim->actorIndex;
    if((hit&&memcmp(&key,&hit->actor,sizeof(key)))||!g->used||g->runtime!=runtime||
       memcmp(&g->lease,victim,sizeof(*victim)))return NULL;
    return a;
}
/* Evaluate each typed physical hit in ray order. No callbacks and no
 * player ticket here. The invoking VM owns these notifications until the
 * entire shot (including any player or vehicle) has been accepted. */
static int ActorBulletStrikePredict(C1ActorBulletStrike*h,const C1ActorBulletStrike*prior){
    cod1ActorRecord_t*a;
    cod1ActorCriticalState_t state,projected;
    int result,killed;
    const cod1ActorLease_t*v=&h->victim;
    const GscEntityRef*gun=h->turret.epoch?&h->turret:NULL;
    const cod1ActorLease_t*source=gun?NULL:&h->source;
    if(h->incident<=0||(gun?(h->source.serial||!TurretUnmannedFiring(gun,h->sourceTeam)):
                         h->source.kind!=COD1_ACTOR_LEASE_ACTOR)||
       (h->part.kind!=COD1_LOCATION_BOX&&h->part.kind!=COD1_LOCATION_SURFACE)||
       !ActorLeaseValid(v)||v->kind!=COD1_ACTOR_LEASE_ACTOR)return 0;
    h->now=level.time;
    h->runtime=cod1GenericActors[v->actorIndex].runtime;
    a=ActorShotOwner(source,v,&h->part,h->runtime,h->now,NULL,gun);
    if(!a||!a->nativeDataInitialized||a->nativeData.entity.health!=g_entities[v->entity.slot].health)return 0;
    h->health=a->nativeData.entity.health;
    h->sourcePending=source&&!cod1Actors[source->actorIndex].alive;
    /* Team assignment does not replace a Sentient. A different pair could
     * still admit damage after the VM has reserved this particular hit. */
    if(source)h->sourceTeam=cod1Sentients[source->sentientIndex].defaults.team;
    h->victimTeam=cod1Sentients[a->sentientIndex].defaults.team;
    state=ActorStateQueueKernel(a);
    h->dismounted=0;
    if(prior){
        if(!prior->segment||prior->segment>13||h->segment>13||prior->segment+1>=h->segment||
           prior->now!=h->now||prior->runtime!=h->runtime||prior->incident/2<h->incident||
           memcmp(&prior->victim,v,sizeof(*v))||memcmp(&prior->source,&h->source,sizeof(h->source))||
           !ActorRefEqual(&prior->turret,&h->turret)||prior->sourcePending!=h->sourcePending||
           prior->sourceTeam!=h->sourceTeam||
           prior->victimTeam!=h->victimTeam||prior->part.topology!=h->part.topology)return 0;
        /* Preflight stays read-only. Commit will repeat this calculation
         * against the real health and queue published by the preceding hit. */
        SDDeath(prior->plan.take?prior->plan.after:prior->health,&h->health);
        state=prior->pending;
        h->dismounted=prior->dismounted||prior->gunPain.stop;
    }
    h->pending=state;
    h->location=0;
    memset(&h->plan,0,sizeof(h->plan));
    memset(&h->gunPain,0,sizeof(h->gunPain));
    if(!a->nativeData.entity.takedamage||g_reloading.integer||
       (a->nativeData.entity.nativeEntityFlags&UINT32_C(1)))return 1;
    if(a->nativeData.entity.cell01bc!=1||a->nativeData.entity.cell01c0!=1)return 0;
    if(!SDBulletPlan(h->incident,h->direction,a->nativeData.entity.cell0010,h->part.hitGroup,
        cod1DamageTable.values,C1_DAMAGE_LOCATION_COUNT,h->health,a->allowDeathCC,&state,&h->plan,&h->location))return 0;
    if(!h->plan.take)return 1;
    killed=h->plan.after<=0;
    result=ActorDamageProjection(a,h->runtime,killed,source,gun,1,&projected,&h->gunPain);
    if(result==SD_INVALID)return 0;
    if(prior){
        const int top=a->turretMount.currentTop;
        result=SDQueuePlan(&state,killed,a->turretMount.currentStack[top],killed?0:top,&projected);
        if(result==SD_INVALID)return 0;
        if(h->dismounted)memset(&h->gunPain,0,sizeof(h->gunPain));
        else if(!killed&&prior->gunPain.gun.epoch){
            if(!ActorRefEqual(&h->gunPain.gun,&prior->gunPain.gun))return 0;
            h->gunPain.stop=1;
        }
    }
    if(result==SD_PENDING)h->pending=projected;
    return 1;
}
static int ActorBulletStrikePlan(C1ActorBulletStrike*h){
    return ActorBulletStrikePredict(h,NULL);
}
static int ActorBulletStrikeMatches(const C1ActorBulletStrike*h,const C1ActorBulletStrike*prior,int staged){
    C1ActorBulletStrike current=*h;
    return ActorBulletStrikePredict(&current,prior)&&current.now==h->now&&current.runtime==h->runtime&&
        (!staged||(current.dismounted==h->dismounted&&
         !memcmp(&current.pending,&h->pending,sizeof(h->pending))))&&
        current.health==h->health&&current.location==h->location&&current.sourcePending==h->sourcePending&&
        current.sourceTeam==h->sourceTeam&&current.victimTeam==h->victimTeam&&
        current.plan.take==h->plan.take&&current.plan.after==h->plan.after&&
        current.plan.prevented==h->plan.prevented&&current.gunPain.stop==h->gunPain.stop&&
        ActorRefEqual(&current.gunPain.gun,&h->gunPain.gun);
}
static int ActorBulletStrikePending(const C1ActorBulletStrike*h,const C1ActorBulletStrike*prior){
    return ActorBulletStrikeMatches(h,prior,1);
}
static int ActorBulletStrikeCurrent(const C1ActorBulletStrike*h){
    /* Earlier hits have now published their own queue, including any
     * real exits. Re-read it instead of applying the projection twice. */
    return ActorBulletStrikeMatches(h,NULL,0);
}
static int ActorBulletStrikeCommit(const C1ActorBulletStrike*h){
    const cod1ActorLease_t*v=&h->victim;
    cod1ActorRecord_t*a;
    int hp,killed;
    C1GunPain hit;
    if(!ActorBulletStrikeCurrent(h))return 0;
    a=cod1Actors+v->actorIndex;
    SDDeferImpact(&h->plan,&a->deathPendingD0,&a->deferredDirectionValid,a->deferredDirection);
    if(!h->plan.take)return 1;
    killed=SDDeath(h->plan.after,&hp);
    g_entities[v->entity.slot].health=a->nativeData.entity.health=hp;
    if(!ActorDamageFinish(v->entity,v->serial,h->runtime,h->point,&h->plan,killed,
        h->turret.epoch?NULL:&h->source,h->turret.epoch?&h->turret:NULL,h->location,1,&hit)||
       hit.stop!=h->gunPain.stop||!ActorRefEqual(&hit.gun,&h->gunPain.gun))return 0;
    if(g_debugMove.integer>1)
        G_Printf("[map damage] tick=%d slot=%u source=%u group=%s amount=%d take=%d hp=%d killed=%d\n",
            h->now,v->entity.slot,h->source.entity.slot,cod1DamageNames[h->location],
            h->incident,h->plan.take,hp,killed);
    return 1;
}
/* Blast visibility is a world query, with no bone or helmet hit. The
 * registry serial identifies that receiver. Preserve the location proof
 * for bullets and share the ordered native damage and death commit. */
typedef struct {
    const cod1WorldShot_t *shot;
    const cod1ActorLease_t *victim;
    const cod1LocationPart_t *hit;
    uint64_t runtime;
    int now;
} C1WorldImpact;
static int ActorWorldImpactCurrent(void *opaque){
    const C1WorldImpact *b=opaque;
    return b->shot->current(b->shot->user)==1&&
        ActorShotOwner(NULL,b->victim,b->hit,b->runtime,b->now,NULL,
                        b->shot->request->vehicle.epoch?&b->shot->request->vehicle:NULL)!=NULL;
}
enum { C1_IMPACT_DIRECT, C1_IMPACT_SCRIPT_BLAST, C1_IMPACT_VEHICLE_ROUND, C1_IMPACT_PLAYER_MELEE };
static int ActorImpactNotify(const cod1WorldShot_t *world,GscCombatEventTicket*ticket,
                             const cod1ActorLease_t *victim,const cod1LocationPart_t *hit,
                             uint64_t runtime,int now,int amount,int mode){
    if(world){
        C1WorldImpact b={world,victim,hit,runtime,now};
        cod1WorldShot_t scoped=*world;
        scoped.user=&b;scoped.current=ActorWorldImpactCurrent;
        return C1WSPost(&scoped,amount?SH_DAMAGE:SH_DEATH,&victim->entity,amount);
    }
    if(mode==C1_IMPACT_VEHICLE_ROUND)return G_Cod1GscVehicleImpactEvent(ticket,amount,amount!=0);
    if(mode==C1_IMPACT_SCRIPT_BLAST)return amount?G_Cod1GscTestCombatDamageEvent(ticket,amount):
                                 G_Cod1GscTestCombatDeathEvent(ticket);
    return G_Cod1GscPlayerImpactEvent(ticket,amount,amount!=0);
}
/* 18800 uses the same location, armor and death restrictions for
 * direct impacts and area damage. Preserve the source all the way to
 * damage, death and the pending SET 6, even across a second hit. */
static int ActorPhysicalImpact(const GscEntityRef*instigator,const cod1WorldShot_t*world,GscEntityRef ref,uint64_t serial,
    const cod1LocationPart_t*hit,const float*point,const float*direction,int damage,int mode){
    const int scriptBlast=mode==C1_IMPACT_SCRIPT_BLAST;
    const GscEntityRef *vehicle=mode==C1_IMPACT_VEHICLE_ROUND?instigator:NULL;
    const GscEntityRef *player=vehicle?NULL:instigator;
    cod1ActorLease_t source,victim;
    const cod1ActorLease_t *attacker=(world||scriptBlast||vehicle)?NULL:&source;
    GscCombatEventTicket ticket={0};
    const GscCombatEventTicket *blast=scriptBlast?&ticket:NULL;
    C1ScriptDamage plan;
    C1GunPain gunPain;
    cod1ActorCriticalState_t state,projected;
    cod1ActorRecord_t*a;
    gentity_t*ent;
    uint64_t runtime;
    int now=level.time,stage=1,killed,hp;
    unsigned location,group=hit?hit->hitGroup:0; /* "none" for area damage */
    if(!direction||!point||(hit?damage<=0:!serial))return 0;
    if(mode==C1_IMPACT_VEHICLE_ROUND){
        if(!vehicle||world||hit||!serial||vehicle->epoch!=ref.epoch||!vehicle->slot||
           vehicle->slot>=ENTITYNUM_WORLD||!G_Cod1EntitySameAllocation(vehicle))return 0;
    }else if(scriptBlast){
        if(player||world||hit||!serial)return 0;
    }else if(mode==C1_IMPACT_PLAYER_MELEE){
        if(world||!hit||serial||damage>INT_MAX-4||!player||player->slot||
           !SentientLeaseForEntity(player,&source)||source.kind!=COD1_ACTOR_LEASE_PLAYER)return 0;
    }else if(mode!=C1_IMPACT_DIRECT)return 0;
    else if(world){
        if(player||!hit||serial||!C1WSPost(world,SH_CHECK,NULL,0)||
           world->request->now_ms!=now||world->request->epoch!=ref.epoch)return 0;
        if(world->request->vehicle.epoch){
            if(!world->request->program)return 0;
            vehicle=&world->request->vehicle;
        }
    }else if(!player||player->slot||!SentientLeaseForEntity(player,&source))return 0;
    if(!ActorDamageCapture(ref,serial,&victim))goto fail;
    ent=g_entities+ref.slot;
    runtime=cod1GenericActors[victim.actorIndex].runtime;
    stage=2;
    if(world&&world->request->runtime!=runtime)goto fail;
    if(scriptBlast)G_Cod1GscTestCombatCapture(ent,g_entities+ENTITYNUM_WORLD,&ticket);
    a=ActorShotOwner(attacker,&victim,hit,runtime,now,blast,vehicle);
    if(!a)goto fail;
    /* As in 48900, only a damageable body consumes the modulo-five
     * draw. 44170 has already seen the unmodified WeaponDef amount. */
    if(mode==C1_IMPACT_PLAYER_MELEE&&a->nativeData.entity.takedamage){
        uint32_t draw;
        if(!G_Cod1MapTriggerRandom(&draw)||draw>32767)goto fail;
        damage+=(int)(draw%5u);
    }
    if(!a->nativeData.entity.takedamage||g_reloading.integer||
       (a->nativeData.entity.nativeEntityFlags&UINT32_C(1)))return 1;
    stage=3;
    if(a->nativeData.entity.cell01bc!=1||a->nativeData.entity.cell01c0!=1)goto fail;
    if(player||(!world&&vehicle)){
        G_Cod1GscTestCombatCapture(ent,g_entities+instigator->slot,&ticket);
        if(!ticket.tracked||!ActorRefEqual(&ticket.owner,&ref)||
           ticket.attacker.kind!=GSC_EVENT_ENTITY||!ActorRefEqual(&ticket.attacker.entity,instigator)||
           !ActorShotOwner(attacker,&victim,hit,runtime,now,blast,vehicle))goto fail;
    }else if(a->nativeData.entity.health!=ent->health)goto fail;
    state=ActorStateQueueKernel(a);hp=ent->health;
    stage=4;
    if(!hit){
        location=0;
        if(!SDAreaPlan(damage,direction,cod1DamageTable.values[0],hp,a->allowDeathCC,&state,&plan))goto fail;
    }else if(!SDBulletPlan(damage,direction,a->nativeData.entity.cell0010,group,
        cod1DamageTable.values,C1_DAMAGE_LOCATION_COUNT,hp,a->allowDeathCC,&state,&plan,&location))goto fail;
    stage=5;
    if(plan.take&&ActorDamageProjection(a,runtime,plan.after<=0,attacker,vehicle,1,&projected,&gunPain)==SD_INVALID)goto fail;
    SDDeferImpact(&plan,&a->deathPendingD0,&a->deferredDirectionValid,a->deferredDirection);
    if(!plan.take)return 1;
    /* Damage precedes death. A notification can change health, the target
     * stack or allocation. Do not retain an unvalidated pointer across it. */
    ent->health=a->nativeData.entity.health=plan.after;
    stage=6;
    if(!ActorImpactNotify(world,&ticket,&victim,hit,runtime,now,plan.take,mode)||
       !(a=ActorShotOwner(attacker,&victim,hit,runtime,now,blast,vehicle)))goto fail;
    killed=SDDeath(ent->health,&hp);
    if(killed){
        ent->health=a->nativeData.entity.health=hp;
        stage=7;
        if(!ActorImpactNotify(world,&ticket,&victim,hit,runtime,now,0,mode)||
           !ActorShotOwner(attacker,&victim,hit,runtime,now,blast,vehicle))goto fail;
    }
    stage=8;
    if(!ActorDamageFinish(ref,victim.serial,runtime,point,&plan,killed,attacker,vehicle,location,1,&gunPain))goto fail;
    /* Damage may already have stopped or changed the gun. Only the
     * post-notification commit can authorize a second owner event. */
    if(gunPain.stop){
        stage=9;
        if(!attacker||!G_Cod1GscPlayerGunRelease(&ticket,&gunPain.gun)||
           !ActorShotOwner(attacker,&victim,hit,runtime,now,blast,vehicle))goto fail;
    }
    if(g_debugMove.integer>1)
        G_Printf("[map damage] tick=%d slot=%u source=%u group=%s amount=%d take=%d hp=%d killed=%d\n",
            now,ref.slot,player?player->slot:vehicle?vehicle->slot:ENTITYNUM_WORLD,cod1DamageNames[location],damage,plan.take,ent->health,killed);
    return 1;
fail:
    G_Printf("[map damage] refused tick=%d slot=%d stage=%d group=%u amount=%d\n",
        now,(int)ref.slot,stage,group,damage);
    return 0;
}

static int ActorLocationImpact(const GscEntityRef*player,const cod1WorldShot_t*world,const cod1LocationTraceResult_t*hit,
                               const float*direction,int damage,int mode){
    GscEntityRef ref;
    if(!hit||hit->version!=COD1_LOCATION_TRACE_VERSION||hit->bytes!=sizeof(*hit)||
       hit->trace.entityNum<MAX_CLIENTS||hit->trace.entityNum>=level.num_entities||
       (hit->part.kind!=COD1_LOCATION_BOX&&hit->part.kind!=COD1_LOCATION_SURFACE)||
       hit->part.actor.slot!=(unsigned)hit->trace.entityNum||
       !G_Cod1EntityCapture(g_entities+hit->trace.entityNum,&ref))return 0;
    return ActorPhysicalImpact(player,world,ref,0,&hit->part,hit->trace.endpos,direction,damage,mode);
}
static int ActorDirectHit(const GscEntityRef*player,const cod1WorldShot_t*world,const cod1LocationTraceResult_t*hit,
                          const float*direction,int damage){
    return ActorLocationImpact(player,world,hit,direction,damage,C1_IMPACT_DIRECT);
}
int G_Cod1ActorMeleeDamage(const GscEntityRef*player,const cod1LocationTraceResult_t*hit,
                          const float*direction,int damage){
    return ActorLocationImpact(player,NULL,hit,direction,damage,C1_IMPACT_PLAYER_MELEE);
}
int G_Cod1ActorShotDamage(const GscEntityRef*player,const cod1LocationTraceResult_t*hit,
                         const float*direction,int damage){
    return ActorDirectHit(player,NULL,hit,direction,damage);
}

int G_Cod1ActorBlastTarget(int slot,cod1ActorBlastTarget_t*out){
    cod1ActorBlastTarget_t target={0};
    const cod1ActorRecord_t *actor;
    if(!out||slot<0||slot>=level.num_entities||slot>=ENTITYNUM_WORLD)return -1;
    if(!cod1ActorByEntity[slot])return 0;
    if(!G_Cod1ActorShotActive()||!G_Cod1EntityCapture(g_entities+slot,&target.entity)||
       !(actor=ActorDamageRecord(target.entity,0))||!(target.serial=actor->serial))return -1;
    /* The area query can still return a registered corpse. After the
     * physical transition to corpse contents it has no damageable
     * Sentient head. A falling Actor retains normal impact handling. */
    target.damageable=actor->nativeData.entity.takedamage!=0&&
        (actor->alive||actor->nativeData.entity.nativeContents!=CONTENTS_CORPSE);
    *out=target;
    return 1;
}

int G_Cod1ActorBlastDamage(const GscEntityRef*player,const cod1ActorBlastTarget_t*target,
                          const float*point,const float*direction,int damage){
    if(!target||!target->serial||!G_Cod1EntitySameAllocation(&target->entity))return 0;
    return ActorPhysicalImpact(player,NULL,target->entity,target->serial,NULL,point,direction,damage,0);
}

/* 241C1 passes location zero even on a surface hit. Both projectile
 * paths use the registry serial, body health and normal death queue. */
int G_Cod1ActorVehicleImpact(const GscEntityRef*owner,const cod1ActorBlastTarget_t*target,
                             const float*point,const float*direction,int damage){
    if(!target||!target->serial||!target->damageable||!G_Cod1EntitySameAllocation(&target->entity))return 0;
    return ActorPhysicalImpact(owner,NULL,target->entity,target->serial,NULL,point,direction,damage,
                               C1_IMPACT_VEHICLE_ROUND);
}

int G_Cod1ActorScriptBlastDamage(const cod1ActorBlastTarget_t*target,
                                const float*point,const float*direction,int damage){
    if(!target||!target->serial||!G_Cod1EntitySameAllocation(&target->entity))return 0;
    return ActorPhysicalImpact(NULL,NULL,target->entity,target->serial,NULL,point,direction,damage,1);
}
