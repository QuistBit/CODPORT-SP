/* Script call with WORLD as the sole source. The outer command
 * fence already proves the current VM and the synchronous GAME call.
 * No scheduler entry, notification, resource acquisition or clock advance. */
static int ActorDamageExitNineReady(const cod1ActorLease_t *lease,uint64_t runtime){
    unsigned i=lease->actorIndex;
    const C1NormalRecord *record=cod1NormalRecords[i];
    const cod1ActorScriptedAux_t *aux=&cod1Actors[i].scriptedAux;
    const C1GARecord *g=cod1GenericActors+i;
    if(aux->actorSerial!=lease->serial||!aux->revision||aux->revision==UINT64_MAX||
       aux->link!=FRESH_LINK_UNATTACHED)return 0;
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
static int ActorDamageProjection(cod1ActorRecord_t *a,uint64_t runtime,int killed,
    cod1ActorCriticalState_t *after){
    cod1ActorLease_t lease;
    const cod1ActorTurretMount_t *m=&a->turretMount;
    const cod1SentientRecord_t *s=cod1Sentients+a->sentientIndex;
    int i,seenNine=0,active=m->currentStack[m->currentTop];
    cod1ActorCriticalState_t before;
    if(!runtime||!DamageSourceWorldCurrent(a->owner.epoch)||
       cod1ControllerOperation.busy||cod1GenericOperation.busy||cod1NormalOperation.busy||
       cod1NormalUpdate.busy||actorStop.busy||cod1FaceFrameOperation||
       !ActorCriticalCapture(&a->owner,&lease)||cod1Actors+lease.actorIndex!=a)return SD_INVALID;
    if(killed&&active==6)return SD_NO_CHANGE;
    if(!ActorPoseLease(&a->owner,&lease)||cod1Actors+lease.actorIndex!=a)return SD_INVALID;
    if(killed){
        for(i=m->currentTop;i>0;--i){
            switch(m->currentStack[i]){
            case 6:case 8:case 10:case 11:break; /* 5C6F0 */
            case 9:
                if(seenNine++||!ActorDamageExitNineReady(&lease,runtime))return SD_INVALID;
                break;
            default:return SD_INVALID;
            }
        }
    }else{
        /* 591F0 needs the real node deadline when the actor has a claim.
         * 6D1C0 returns immediately for a source without a Sentient.
         * The other nine callbacks are 5C750 (return with no writes). */
        if(active==1&&s->defaults.team==COD1_ACTOR_TEAM_AXIS&&s->rawGoal.node0040)return SD_INVALID;
        if(cod1SentientByEntity[ENTITYNUM_WORLD])return SD_INVALID;
    }
    before=ActorStateQueueKernel(a);
    /* Project the base queue only after every intervening exit was
     * admitted. The commit below consumes the real stack before publishing. */
    return SDQueuePlan(&before,killed,active,killed?0:m->currentTop,after);
}
static int ActorDamageAdmitted(cod1ActorRecord_t *a,uint64_t runtime,const C1ScriptDamage *p){
    cod1ActorCriticalState_t projected;
    return (p->hasDirection==0||p->hasDirection==1)&&ActorDamageProjection(a,runtime,p->after<=0,&projected)!=SD_INVALID;
}
int G_Cod1ActorDamageComplete(GscEntityRef ref,uint64_t serial,uint64_t runtime,
    const float *point,const C1ScriptDamage *p,int killed){
    cod1ActorRecord_t *a;
    cod1ActorCriticalState_t after;
    cod1ActorTurretMount_t *m;
    int result;
    if(!serial||!point||!p||(p->hasDirection!=0&&p->hasDirection!=1)||p->take<=0||(killed!=0&&killed!=1)||
       !G_Cod1DamageTableCurrent(ref.epoch)||!(a=ActorDamageRecord(ref,serial))||
       (g_entities[ref.slot].health<=0)!=killed)return 0;
    /* A notification can change both stacks. Never use the pre-hit plan
     * for the commit. The following phase has no external callbacks. */
    result=ActorDamageProjection(a,runtime,killed,&after);
    if(result==SD_INVALID)return 0;
    m=&a->turretMount;
    if(killed){
        a->damageWorldEpoch=ref.epoch; /* 18BEF precedes the state 6 test. */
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
    if(!ActorDamageRecordFields(&ref,p->hasDirection?p->direction:NULL,p->take,killed,1))return 0;
    a->damageLocation230=C1_DAMAGE_SCRIPT_LOCATION+1;
    if(!killed){
        /* All admitted callbacks above have no effect for this source. */
        a->damageWorldEpoch=ref.epoch;
        if(result==SD_PENDING)ActorStateQueueCommit(a,&after);
        return 1;
    }
    while(m->currentTop>0){
        if(m->currentStack[m->currentTop]==9&&cod1NormalRecords[a-cod1Actors])
            ActorNormalReleaseOwned((unsigned)(a-cod1Actors),&a->scriptedAux);
        --m->currentTop;
    }
    ActorStateQueueCommit(a,&after);
    /* 4E9E0 does not retire the Actor, tear down its animation tree or
     * enter 6 immediately. Keep the actual base until the normal drain. */
    a->defaults.lifeWords[(0x2a4-0x26c)/4]=0;
    a->alive=0;
    a->damageWorldEpoch=ref.epoch;
    g_entities[ref.slot].targetname=NULL;
    ActorNativeStaticInvalidateSource(&ref);
    return 1;
}
