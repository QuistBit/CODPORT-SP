/* 73810 copies five words from this observer's row for the target slot.
 * 73A80 then chooses direct position, existing position, or a real follow
 * search. This helper is pure and must be used after the last callback.
 * Both callers already excluded claims, active paths and repeated owners. */
static int ActorEntityGoalData(const cod1ActorRecord_t *actor,const cod1SentientRecord_t *sentient,
 const GscEntityRef *ref,const uint32_t **observation,const float **position,char *error,size_t capacity){
    static const unsigned oppositeTeam[5]={0,2,1,0,0};
    const gentity_t *target;
    cod1ActorLease_t observed;
    unsigned index;
    if(!G_Cod1EntitySameAllocation(ref)||!G_Cod1EntitySameAllocation(&sentient->owner))return 0;
    target=g_entities+ref->slot;index=cod1SentientByEntity[ref->slot];*observation=NULL;
    *position=target->client?target->client->ps.origin:g_entities[sentient->owner.slot].r.currentOrigin;
    if(actor&&index){
        const Cod1ObservationTarget *binding;
        unsigned team=sentient->defaults.team;
        if(index>COD1_SENTIENT_CAPACITY||team>=5||
           !ActorPerceptionMemberLease(cod1Sentients+index-1,&observed)||
           !ActorRefEqual(&observed.entity,ref))return 0;
        binding=actor->observationTargets+index-1;
        if(binding->serial&&(binding->serial!=observed.serial||
           !ActorRefEqual(&binding->owner,&observed.entity)))return 0;
        *observation=actor->observations.row[index-1].word;
        if(oppositeTeam[team]!=cod1Sentients[index-1].defaults.team&&
           actor->defaults.allocation.followmin<=actor->defaults.allocation.followmax){
            if(team!=4){
                EntityError(error,capacity,"entity target requires native follow-node selection");return 0;
            }
            /* 73AE1 skips search for team 4. With no node4c, 73AF4
             * returns without replacing the existing goal by client pose. */
            *position=sentient->rawGoal.position;
        }
    }
    return isfinite((*position)[0])&&isfinite((*position)[1])&&isfinite((*position)[2]);
}
/* Public Sentient method 0x20074520. The empty-path direct-position branch
 * uses the observer's five native words for the chosen Sentient. A repeated
 * target skips 0x20073810, including path release and position refresh. */
static int ActorSetEntityGoal(const GscActorGoalRequest *input,
                             const GscActorGoalRequest *request,
                             int now,char *error,size_t capacity,
                             int (*current)(void *),void *context) {
    cod1ActorLease_t owner;
    cod1ActorRecord_t *actor=NULL;
    cod1SentientRecord_t *sentient;
    const uint32_t *observation=NULL;
    const float *position;
    unsigned index;
    int accepted=0;

    cod1ActorGoalBusy=1;
    cod1ActorGoalCancelled=0;
    if(current(context)!=1 || cod1ActorGoalCancelled || now!=level.time ||
       level.spawning || level.restarted || memcmp(input,request,sizeof(*input)) ||
       !G_Cod1EntitySameAllocation(&request->entity) ||
       !G_Cod1EntitySameAllocation(&request->target))goto done;
    index=cod1SentientByEntity[request->entity.slot];
    if(!index || index>COD1_SENTIENT_CAPACITY ||
       !ActorPerceptionMemberLease(cod1Sentients+index-1,&owner) ||
       !ActorRefEqual(&request->entity,&owner.entity)){
        EntityError(error,capacity,"setgoalentity requires a Sentient receiver");
        goto done;
    }
    sentient=cod1Sentients+owner.sentientIndex;
    if(ActorRefEqual(&sentient->rawGoal.entityGoal,&request->target)){
        sentient->defaults.cell0020=-1.0f;
        accepted=1;goto done;
    }
    if(sentient->rawGoal.node0040 || sentient->rawGoal.node004c){
        EntityError(error,capacity,"setgoalentity requires native node claim release");
        goto done;
    }
    if(owner.kind==COD1_ACTOR_LEASE_ACTOR){
        if(!ActorGoalLease(&request->entity,&owner))goto done;
        actor=cod1Actors+owner.actorIndex;
        if((int16_t)actor->defaults.pathWords[(0x6f4-0x374)/4] ||
           (int16_t)(actor->defaults.pathWords[(0x6f8-0x374)/4]>>16) ||
           actor->motion.busy || actor->goal.assigned){
            EntityError(error,capacity,"setgoalentity requires active route release");
            goto done;
        }
    }
    if(!ActorEntityGoalData(actor,sentient,&request->target,&observation,&position,error,capacity))goto done;
    if(actor){
        actor->defaults.pathWords[(0x6f4-0x374)/4]=0;
        actor->defaults.cell0774=0;
        actor->rawGoalCell07e4=0;
        if(observation){
            actor->rawGoalCell07e4=observation[0];
            memcpy(actor->goalObservationTail,observation+1,sizeof(actor->goalObservationTail));
        }
        actor->stationaryGoal=0;
    }
    sentient->rawGoal.entityGoal=request->target;
    if(position!=sentient->rawGoal.position)memcpy(sentient->rawGoal.position,position,12);
    sentient->defaults.cell0020=-1.0f;
    accepted=1;
done:
    cod1ActorGoalBusy=0;
    return accepted;
}
