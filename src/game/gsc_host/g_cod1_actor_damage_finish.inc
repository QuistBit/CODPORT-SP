/* Damage handlers accept WORLD, a live player or a physical Actor hit.
 * No scheduler entry, notification, resource acquisition or clock advance. */
static int ActorMapDetachDyingPassenger(const cod1ActorLease_t*,uint64_t,int);
/* REPLACE 7 followed immediately by PUSH 8 enters pain and suspends
 * it before the pain MAIN is selected. EXIT 7 still owes its one
 * report when a lethal hit unwinds 8 and 7 together. Only the actual
 * installed pair can borrow the preceding combat or cover selection. */
static int ActorDamagePainExitReady(const cod1ActorRecord_t*a){
    const cod1ActorScriptedController_t*m=&a->scriptedController;
    if(!a->alive||!m->selectionSerial||a->grenadePreparation.busy||
       a->turretMount.currentStack[1]!=7)return 0;
    if(a->turretMount.currentTop==1)return m->currentSource==GSC_MAP_PAIN;
    return a->turretMount.currentTop==2&&ActorMapPainCritical(a)&&
       a->serial&&m->actorSerial==a->serial&&m->entered&&!m->invalid&&
       m->painEnteredMs>=0&&m->painEnteredMs==m->criticalEnteredMs&&m->painEnteredMs<=level.time&&
       m->lastSelectionFrame&&m->lastSelectionFrame==a->mapPath.frame;
}
static int ActorDamageExitNineReady(const cod1ActorLease_t *lease,uint64_t runtime){
    unsigned i=lease->actorIndex;
    const C1NormalRecord *record=cod1NormalRecords[i];
    const cod1ActorScriptedAux_t *aux=&cod1Actors[i].scriptedAux;
    const C1GARecord *g=cod1GenericActors+i;
    if(aux->actorSerial!=lease->serial||!aux->revision||aux->revision==UINT64_MAX||
       (aux->link!=FRESH_LINK_UNATTACHED&&
        (!record||!ActorMapDetachDyingRecord(lease,0))))return 0;
    if(!record)return aux->record==FRESH_AUX_EMPTY;
    return aux->record==FRESH_AUX_OWNED&&record->present&&record->revision&&
        !memcmp(&record->lease,lease,sizeof(*lease))&&record->runtime==runtime&&
        record->resources&&record->resources==cod1ScriptedResources.revision&&
        ActorScriptedReady(lease->entity.epoch)&&g->used&&g->runtime==runtime&&
        g->catalog&&g->catalog==record->catalog&&!memcmp(&g->lease,lease,sizeof(*lease))&&
        (!record->clockSelection||ActorRecordClockState(g)==1);
}
/* 4E0F0 exits above base before rebuilding the prospective queue. Check
 * all exits before any release. The other callbacks need their own owners. */
static int ActorPainRelay(const cod1ActorLease_t*,int);
static int ActorMapPendingCommand(const cod1ActorRecord_t*,const GscActorAnimationRequest*);
/* A physical shot may come from another Actor. Keep the actual
 * shooter's live allocation, not the selected or redirected target. */
static int ActorDamageFoe(const cod1ActorLease_t*source,const cod1ActorRecord_t*victim){
    unsigned from,to;
    if(!source||source->kind!=COD1_ACTOR_LEASE_ACTOR||
       source->entity.epoch!=victim->owner.epoch||source->entity.slot==victim->owner.slot||
       source->sentientIndex>=C1PER14_SLOTS||victim->sentientIndex>=C1PER14_SLOTS||
       !ActorLeaseValid(source)||
       !cod1Actors[source->actorIndex].nativeDataInitialized)return 0;
    if(!cod1Actors[source->actorIndex].alive){
        /* A volley note already owned by the outgoing MAIN can fire
         * after SET 6, before the death selection ends its thread.
         * Require the same borrowed pose as the muzzle reader. */
        const cod1ActorRecord_t*fromActor=cod1Actors+source->actorIndex;
        cod1ActorLease_t pending;
        if(fromActor->nativeData.entity.health>0||
           fromActor->nativeData.entity.health!=g_entities[source->entity.slot].health||
           !ActorMapPendingCommand(fromActor,NULL)||
           !ActorMapPendingTagLease(&source->entity,&pending)||
           !ActorRefEqual(&pending.entity,&source->entity)||pending.serial!=source->serial||
           pending.actorIndex!=source->actorIndex||pending.sentientIndex!=source->sentientIndex||
           pending.kind!=source->kind)return 0;
    }
    from=cod1Sentients[source->sentientIndex].defaults.team;
    to=cod1Sentients[victim->sentientIndex].defaults.team;
    /* 4913F..49145 retraces on equality. A different live team, including
     * neutral, reaches 492B2. This is not the enemy table used by 6D21C. */
    return from>=1u&&from<=3u&&to>=1u&&to<=3u&&from!=to;
}
/* 591F0 treats WORLD as an outside hit too. E0469 measured the same
 * five-second deadline for a held Axis node without a source Sentient.
 * Only real Sentients have an observation row to stamp after this. */
static int ActorDamagePenalizesCover(int active,int team,unsigned claimed,const cod1ActorLease_t *source){
    return active==1&&team==COD1_ACTOR_TEAM_AXIS&&claimed&&
        (!source||cod1Sentients[source->sentientIndex].defaults.team!=COD1_ACTOR_TEAM_AXIS);
}
/* 4E8F9 calls the current state's pain handler before the row clock
 * and PUSH 7. A second enemy hit on a still occupied weapon calls
 * 6D2B0 even when it came from a different enemy. */
typedef struct { GscEntityRef gun; int stop; } C1GunPain;
/* Training transfers the actor clock to the mounted MG tree without
 * selecting an ordinary map MAIN. TurretAnimationLive verifies the actual
 * gun, occupant and both linked transforms. Keep the same pending PUSH 7
 * window as a map gunner for another impact before the next Think. */
static int ActorTrainingGunnerCurrent(const cod1ActorLease_t*l,C1TRecord*r){
    const cod1ActorRecord_t*a=cod1Actors+l->actorIndex;
    const cod1ActorTurretMount_t*m=&a->turretMount;
    const C1GARecord*g=cod1GenericActors+l->actorIndex;
    const C1TARecord*tree=cod1TurretAnimations+(r-cod1Turrets);
    if(cod1GenericMapOwner.program||cod1GenericMapPeer||a->mapTurret.program||
       a->mapTurret.gun.epoch||a->mapTurret.source||a->scriptedController.selectionSerial||
       !ActorLocomotionReady(l->entity.epoch)||!cod1GenericReceipt||
       cod1GenericReceipt!=cod1TurretAnimationReceipt||cod1TurretAnimationOperation.busy||
       !g->used||g->runtime!=tree->runtime||g->catalog!=tree->catalog||
       memcmp(&g->lease,l,sizeof(*l))||memcmp(&tree->lease,l,sizeof(*l))||
       !TurretAnimationLive(tree,r,level.time)||m->pendingOwnerNotify||
       m->pendingStateNotify||m->pendingStand||a->critical.stack[0]!=3)return 0;
    return (!a->critical.top&&!a->critical.command_count)||
        (a->critical.top==1&&a->critical.stack[1]==7&&a->critical.command_count==1&&
         a->critical.commands[0].operation==2&&a->critical.commands[0].state==7);
}
static int ActorGunnerHitPlan(const cod1ActorLease_t*l,const cod1ActorLease_t*source,
                              C1GunPain*out){
    static const unsigned enemy[]={0,2,1,0,0};
    const cod1ActorRecord_t*a=cod1Actors+l->actorIndex;
    const cod1ActorTurretMount_t*m=&a->turretMount;
    C1TRecord*r;
    unsigned team,from;
    if(m->currentStack[m->currentTop]!=3)return 1;
    if(!m->mounted)return !m->occupiedGun.epoch;
    if(cod1TurretMountBusyEpoch||!(r=TurretFind(&m->occupiedGun))||
       (cod1GenericMapOwner.program?(!ActorMapMountedPhysical(l)||!ActorMapTurretStack(a)):
                                    !ActorTrainingGunnerCurrent(l,r))||!ActorLeaseValid(source)||
       source->sentientIndex>=C1PER14_SLOTS||l->sentientIndex>=C1PER14_SLOTS)return 0;
    team=cod1Sentients[l->sentientIndex].defaults.team;
    from=cod1Sentients[source->sentientIndex].defaults.team;
    if(team>=5||from>=5)return 0;
    /* 6D21C compares the table value directly, including zero. */
    if(from==enemy[team]){
        out->gun=r->owner;
        out->stop=!!(r->tracking.flags&0x10u);
    }
    return 1;
}
static int ActorGunnerHitCommit(const cod1ActorLease_t*l,const cod1ActorLease_t*source,
                                const C1GunPain*hit){
    C1GunPain current={0};
    C1TRecord*r;
    GscTurretReply reply={0};
    if(!ActorGunnerHitPlan(l,source,&current)||current.stop!=hit->stop||
       !ActorRefEqual(&current.gun,&hit->gun)||!(r=TurretFind(&hit->gun)))return 0;
    if(hit->stop)
        return TurretActorStop(l,level.time,&reply)&&reply.kind==GSC_TURRET_RESULT_OWNER_RELEASED&&
               ActorRefEqual(&reply.entity,&hit->gun)&&!r->actor.epoch;
    r->tracking.flags|=0x10u;
    r->attacker58.owner=source->entity;
    r->attacker58.serial=source->serial;
    return 1;
}
static int ActorDamageProjection(cod1ActorRecord_t *a,uint64_t runtime,int killed,
    const cod1ActorLease_t *source,const GscEntityRef *vehicle,int physical,cod1ActorCriticalState_t *after,C1GunPain*hit){
    cod1ActorLease_t lease;
    const cod1ActorTurretMount_t *m=&a->turretMount;
    const cod1SentientRecord_t *s=cod1Sentients+a->sentientIndex;
    int i,seenNine=0,active=m->currentStack[m->currentTop];
    cod1ActorCriticalState_t before;
    if(hit)memset(hit,0,sizeof(*hit));
    if((source&&!hit)||!runtime||(!source&&!vehicle&&!DamageSourceWorldCurrent(a->owner.epoch))||
       (vehicle&&(source||!physical||vehicle->epoch!=a->owner.epoch||!vehicle->slot||
         vehicle->slot>=ENTITYNUM_WORLD||!G_Cod1EntitySameAllocation(vehicle)||
         cod1SentientByEntity[vehicle->slot]))||
       (source&&(source->kind==COD1_ACTOR_LEASE_PLAYER?
        (source->entity.slot||source->entity.epoch!=a->owner.epoch||
         source->sentientIndex>=C1PER14_SLOTS||!ActorLeaseValid(source)):
        !ActorDamageFoe(source,a)))||
       cod1ControllerOperation.busy||cod1GenericOperation.busy||cod1NormalOperation.busy||
       cod1NormalUpdate.busy||actorStop.busy||cod1FaceFrameOperation||
       !ActorCriticalCapture(&a->owner,&lease)||cod1Actors+lease.actorIndex!=a)return SD_INVALID;
    if(killed&&active==6)return SD_NO_CHANGE;
    /* A second DoDamage can reach the same Actor before SET 6 drains,
     * just like another physical impact. Recheck the pending owner. */
    if(!ActorDamageImpactLease(&a->owner,&lease,killed)||
       cod1Actors+lease.actorIndex!=a)return SD_INVALID;
    if(killed){
        for(i=m->currentTop;i>0;--i){
            switch(m->currentStack[i]){
            case 6:case 8:case 10:case 11:break; /* 5C6F0 */
            case 7:
                if(i!=1||!ActorDamagePainExitReady(a))return SD_INVALID;
                break;
            case 9:
                if(seenNine++||!ActorDamageExitNineReady(&lease,runtime))return SD_INVALID;
                break;
            default:return SD_INVALID;
            }
        }
        /* POP can already have released the animation while keeping
         * its parent. Validate that independent edge before admission. */
        if(!seenNine&&a->scriptedAux.link==FRESH_LINK_ATTACHED&&
           !ActorMapDetachDyingPassenger(&lease,runtime,0))return SD_INVALID;
    }else{
        if(ActorDamagePenalizesCover(active,s->defaults.team,s->rawGoal.node0040,source)){
            C1AC14Node n;
            if(level.time>INT_MAX-5000||!ActorClaimRead(&lease,level.time,&n))return SD_INVALID;
        }
        if(!source&&!vehicle&&cod1SentientByEntity[ENTITYNUM_WORLD])return SD_INVALID;
        if(source){
            const Cod1ObservationTarget*target=&a->observationTargets[source->sentientIndex];
            if(!ActorGunnerHitPlan(&lease,source,hit))return SD_INVALID;
            if(target->serial&&(target->serial!=source->serial||
               !ActorRefEqual(&target->owner,&source->entity)))return SD_INVALID;
        }
    }
    before=ActorStateQueueKernel(a);
    /* Project the base queue only after every intervening exit was
     * admitted. The commit below consumes the real stack before publishing. */
    return SDQueuePlan(&before,killed,active,killed?0:m->currentTop,after);
}
static int ActorDamageAdmitted(cod1ActorRecord_t *a,uint64_t runtime,const C1ScriptDamage *p){
    cod1ActorCriticalState_t projected;
    return (p->hasDirection==0||p->hasDirection==1)&&ActorDamageProjection(a,runtime,p->after<=0,NULL,NULL,0,&projected,NULL)!=SD_INVALID;
}
/* The +200 attacker may be an entity without a Sentient. Its allocation
 * identifies the historical hit. Only a live Sentient serial may authorize
 * a perception update. Do not retain or reacquire a vehicle pointer. */
static void ActorDamageAttacker(cod1ActorRecord_t*a,const cod1ActorLease_t*source,const GscEntityRef*vehicle){
    a->damageReportedEpoch=0;
    a->damageWorldEpoch=source||vehicle?0:a->owner.epoch;
    memset(&a->damageAttacker,0,sizeof(a->damageAttacker));
    if(source){a->damageAttacker.serial=source->serial;a->damageAttacker.owner=source->entity;}
    else if(vehicle)a->damageAttacker.owner=*vehicle;
}
/* A lethal hit can unwind 8 after setgoalnode retired the route. The
 * ordinary POP will never consume the replacement. Transfer the node
 * revision while the outgoing combat selection and claim are still
 * verifiable. SET 6 keeps the pose and releases the claim on EXIT. */
static void ActorDamageExitTravel(cod1ActorRecord_t*a){
    if(a->goal.assigned==1&&a->mapPath.replacement==a->goal.assignment&&
       a->mapPath.frame==a->scriptedController.lastSelectionFrame&&
       ActorMapChangedCombatTravelGoal(a)){
        a->mapPath.goal=a->goal.assignment;
        a->mapPath.replacement=0;
    }
}
static int ActorDamageFinish(GscEntityRef ref,uint64_t serial,uint64_t runtime,
    const float *point,const C1ScriptDamage *p,int killed,
    const cod1ActorLease_t *source,const GscEntityRef *vehicle,unsigned location,int physical,C1GunPain*hit){
    cod1ActorRecord_t *a;
    cod1ActorCriticalState_t after;
    cod1ActorTurretMount_t *m;
    int result;
    if((physical!=0&&physical!=1)||(source&&!physical)||location>=C1_DAMAGE_LOCATION_COUNT||!serial||!point||!p||(p->hasDirection!=0&&p->hasDirection!=1)||p->take<=0||(killed!=0&&killed!=1)||
       (p->hasActorVector&&(p->hasActorVector!=1||p->hasDirection||physical||source||vehicle||
                           location!=C1_DAMAGE_SCRIPT_LOCATION))||
       !G_Cod1DamageTableCurrent(ref.epoch)||!(a=ActorDamageRecord(ref,serial))||
       g_entities[ref.slot].health!=a->nativeData.entity.health||
       (g_entities[ref.slot].health<=0)!=killed)return 0;
    /* A notification can change both stacks. Never use the pre-hit plan
     * for the commit. The following phase has no external callbacks. */
    result=ActorDamageProjection(a,runtime,killed,source,vehicle,physical,&after,hit);
    if(result==SD_INVALID)return 0;
    m=&a->turretMount;
    if(killed){
        ActorDamageAttacker(a,source,vehicle); /* 18BEF precedes the state 6 test. */
        if(m->currentStack[m->currentTop]==6)return 1;
    }else if(p->hasDirection){
        memcpy(a->damagePoint168,point,sizeof(a->damagePoint168));
        memcpy(a->damageDirection228,p->direction,sizeof(a->damageDirection228));
    }else{
        /* 18C7E clears both entity vectors. The separate Actor direction
         * cannot be recovered from these fields. Death skips both writes. */
        memset(a->damagePoint168,0,sizeof(a->damagePoint168));
        memset(a->damageDirection228,0,sizeof(a->damageDirection228));
    }
    if(!ActorDamageRecordFields(&ref,(p->hasDirection||p->hasActorVector)?p->direction:NULL,
                                p->take,killed,!source,physical))return 0;
    a->damageLocation230=location+1;
    if(!killed){
        const cod1SentientRecord_t*s=cod1Sentients+a->sentientIndex;
        if(ActorDamagePenalizesCover(m->currentStack[m->currentTop],s->defaults.team,s->rawGoal.node0040,source)&&
           !G_Cod1CoverUnderFire(s->claimGraph,level.time,a->serial,s->rawGoal.node0040))return 0;
        if(source){
            unsigned j=source->sentientIndex;
            if(hit->gun.epoch){
                cod1ActorLease_t victim;
                if(!ActorCriticalCapture(&ref,&victim)||cod1Actors+victim.actorIndex!=a||
                   victim.serial!=serial||!ActorGunnerHitCommit(&victim,source,hit))return 0;
            }
            /* 4E90C..4E932 stamps only the attacker's +14 row clock. */
            a->observationTargets[j].owner=source->entity;
            a->observationTargets[j].serial=source->serial;
            a->observations.row[j].word[0x14/4]=(uint32_t)level.time;
        }
        ActorDamageAttacker(a,source,vehicle);
        if(result==SD_PENDING)ActorStateQueueCommit(a,&after);
        return 1;
    }
    if(!m->currentTop&&a->scriptedAux.link==FRESH_LINK_ATTACHED){
        cod1ActorLease_t victim;
        if(!ActorCriticalCapture(&ref,&victim)||victim.serial!=serial||
           cod1Actors+victim.actorIndex!=a||!ActorMapDetachDyingPassenger(&victim,runtime,1))return 0;
    }
    while(m->currentTop>0){
        if(m->currentTop==1&&m->currentStack[1]==COD1_CRITICAL_STATE)
            ActorDamageExitTravel(a);
        if(m->currentStack[m->currentTop]==7){
            cod1ActorLease_t victim;
            /* The shared field writer invalidated the previous source.
             * EXIT7 sees this hit at +200 before 4E9EA restores it. */
            ActorDamageAttacker(a,source,vehicle);
            if(!ActorCriticalCapture(&a->owner,&victim)||cod1Actors+victim.actorIndex!=a||
               !ActorPainRelay(&victim,level.time))return 0;
        }
        if(m->currentStack[m->currentTop]==9&&cod1NormalRecords[a-cod1Actors]){
            const C1NormalRecord *record=cod1NormalRecords[a-cod1Actors];
            if(a->scriptedAux.link==FRESH_LINK_ATTACHED&&
               !ActorMapDetachDyingRecord(&record->lease,1))return 0;
            /* 4E0F0 exits this overlay before SET 6. Preserve only the
             * live leaf identity, never an animation completion or POP. */
            if(record->mapIdentity&&record->value.clip&&!record->endOrdinal&&
               record->mapSelection==a->scriptedController.selectionSerial&&
               !a->mapPath.frame&&!a->mapPath.releasedFrame){
                a->mapPath.releasedFrame=a->scriptedController.lastSelectionFrame;
                a->mapPath.releasedTree=record->mapIdentity;
                a->mapPath.releasedSlot=record->mapSlot;
                a->mapPath.releasedSerial=record->mapRegistration;
                a->mapPath.releasedSelection=record->mapSelection;
                a->mapPath.releasedLeaf=record->value.clip;
            }
            ActorNormalReleaseOwned((unsigned)(a-cod1Actors),&a->scriptedAux);
        }
        --m->currentTop;
    }
    ActorStateQueueCommit(a,&after);
    /* 4E9E0 does not retire the Actor, tear down its animation tree or
     * enter 6 immediately. Keep the actual base until the normal drain. */
    a->defaults.lifeWords[(0x2a4-0x26c)/4]=0;
    a->alive=0;
    ActorDamageAttacker(a,source,vehicle);
    g_entities[ref.slot].targetname=NULL;
    ActorNativeStaticInvalidateSource(&ref);
    return 1;
}
int G_Cod1ActorDamageComplete(GscEntityRef ref,uint64_t serial,uint64_t runtime,
    const float *point,const C1ScriptDamage *p,int killed){
    return ActorDamageFinish(ref,serial,runtime,point,p,killed,NULL,NULL,C1_DAMAGE_SCRIPT_LOCATION,0,NULL);
}
