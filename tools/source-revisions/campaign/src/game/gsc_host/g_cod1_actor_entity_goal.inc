#include "../g_cod1_follow.h"

typedef struct {
    cod1FollowResult_t result;
    cod1SentientRecord_t *target;
    uint64_t graph;
    int now;
} C1NewFollowGoal;

/* The friendly chain anchor belongs to the target, the chosen destination
 * to this observer. Consecutive followers reuse the target refresh at +48,
 * yet must each exclude the destinations published by earlier followers. */
static int ActorFirstFollowGoal(const cod1ActorRecord_t *actor,const cod1SentientRecord_t *self,
        cod1SentientRecord_t *target,C1NewFollowGoal *plan,char *error,size_t capacity){
    cod1FollowRequest_t q={0};
    unsigned i;
    if(!target->chainGraph||!target->node0044||
       (self->chainGraph&&self->chainGraph!=target->chainGraph)||
       self->rawGoal.node0040||self->rawGoal.node004c||
       target->anchorTime>level.time||self->followTime>level.time){
        EntityError(error,capacity,"setgoalentity requires a current friendly chain");return 0;
    }
    q.epoch=self->owner.epoch;q.serial=self->serial;q.graph=target->chainGraph;
    q.anchor=target->node0044;q.refresh=target->anchorTime!=level.time;
    q.now=level.time;
    q.minimum=actor->defaults.allocation.followmin;
    q.maximum=actor->defaults.allocation.followmax;
    memcpy(q.target,g_entities[target->owner.slot].r.currentOrigin,sizeof(q.target));
    for(i=0;i<COD1_SENTIENT_CAPACITY;i++){
        const cod1SentientRecord_t *t=cod1Sentients+i;
        if(t==self||t->activation<0||t->defaults.team!=2||!t->rawGoal.node004c)continue;
        if(q.count>=COD1_FOLLOW_OCCUPANTS||!t->serial||!G_Cod1EntitySameAllocation(&t->owner)||
           (t->kind==COD1_ACTOR_LEASE_PLAYER?t->claimGraph:t->chainGraph)!=q.graph){
            EntityError(error,capacity,"follow destination changed graph or occupant");return 0;
        }
        q.occupied[q.count++]=t->rawGoal.node004c;
    }
    if(!G_Cod1FollowFirst(&q,&plan->result)){
        EntityError(error,capacity,"setgoalentity could not resolve the published friendly chain");return 0;
    }
    /* 52050 accepts a fresh observer without a cached nearest node.
     * With a cached navigation start a changed destination may require
     * an independent path search. Never assume that it succeeded. */
    if(plan->result.destination&&self->observation54&&
       memcmp(plan->result.position,self->rawGoal.position,12)){
        EntityError(error,capacity,"follow destination requires a cached-start route check");return 0;
    }
    plan->target=target;plan->graph=q.graph;plan->now=q.now;
    return 1;
}
static void ActorCommitFirstFollow(cod1SentientRecord_t *self,const C1NewFollowGoal *plan){
    const cod1FollowResult_t *r=&plan->result;
    if(!plan->target)return;
    plan->target->node0044=r->anchor;
    plan->target->anchorTime=plan->now;
    self->followTime=plan->now;
    if(r->destination){
        self->chainGraph=plan->graph;
        self->rawGoal.node004c=r->destination;
        if(r->radius!=0){
            self->defaults.goalradius=r->radius;
            self->defaults.goalradiusSquared=r->square;
        }
    }
    if(g_debugMove.integer>1)
        G_Printf("[follow goal] owner=%u target=%u tick=%d anchor=%u destination=%u\n",
                 self->owner.slot,plan->target->owner.slot,plan->now,r->anchor,r->destination);
}

/* 73810 copies five words from this observer's row for the target slot.
 * 73A80 then chooses direct position, existing position, or a real follow
 * search. Resolve after the last external callback. A tie can draw from
 * the GAME random stream. Publish only after the caller validates its goal.
 * Both callers already excluded claims, active paths and repeated owners. */
static int ActorEntityGoalData(const cod1ActorRecord_t *actor,const cod1SentientRecord_t *sentient,
 const GscEntityRef *ref,const uint32_t **observation,const float **position,C1NewFollowGoal *plan,
 char *error,size_t capacity){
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
                if(!ActorFirstFollowGoal(actor,sentient,cod1Sentients+index-1,plan,error,capacity))return 0;
            }
            /* 73AE1 skips team 4. Without a selected node, including
             * an exhausted chain, preserve the observer's prior goal. */
            *position=plan->result.destination?plan->result.position:sentient->rawGoal.position;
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
    C1NewFollowGoal plan={0};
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
    if(!ActorEntityGoalData(actor,sentient,&request->target,&observation,&position,&plan,error,capacity))goto done;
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
    ActorCommitFirstFollow(sentient,&plan);
    sentient->rawGoal.entityGoal=request->target;
    if(position!=sentient->rawGoal.position)memcpy(sentient->rawGoal.position,position,12);
    sentient->defaults.cell0020=-1.0f;
    accepted=1;
done:
    cod1ActorGoalBusy=0;
    return accepted;
}
