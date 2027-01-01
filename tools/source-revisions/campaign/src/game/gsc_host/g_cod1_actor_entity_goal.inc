#include "../g_cod1_follow.h"

typedef struct {
    cod1FollowResult_t result;
    cod1SentientRecord_t *target;
    uint64_t graph;
    int now,heldThisTick,replacing;
    int (*current)(void*);
    void *context;
} C1FollowGoalPlan;
static int ActorProbeFollowPath(const cod1ActorRecord_t*,const cod1SentientRecord_t*,
 const cod1SentientRecord_t*,const cod1FollowRequest_t*,C1FollowGoalPlan*);

/* A refresh may still own both the formation point (+4c) and an
 * independent physical reservation (+40). Only the live combat owner
 * may refresh in that case. New assignments stage any release separately. */
static int ActorFollowClaimCurrent(const cod1ActorRecord_t *a,const cod1SentientRecord_t *s,
                                   const cod1SentientRecord_t *leader){
    return a&&(s->rawGoal.node004c||s->followPending)&&s->defaults.team==2&&leader!=s&&leader->defaults.team==2&&
        a->combat.active&&a->combat.receipt==s->chainGraph&&s->claimGraph==s->chainGraph&&
        ActorCoverBinding(a)&&cod1Sentients+a->sentientIndex==s&&
        /* A detached enemy no longer has a lease. Its cover remains
         * owned until this actor's next EXIT, after the follow refresh. */
        (s->enemy.epoch||(s->enemyKnown&&!s->enemy.slot&&!s->enemy.generation))&&
        ActorRefEqual(&s->enemy,&a->combat.enemy)&&
        !ActorRefEqual(&s->enemy,&leader->owner);
}

/* The friendly chain anchor belongs to the target, the chosen destination
 * to this observer. Consecutive followers reuse the target refresh at +48,
 * yet must each exclude the destinations published by earlier followers. */
static int ActorChooseFollowGoal(const cod1ActorRecord_t *actor,const cod1SentientRecord_t *self,
        cod1SentientRecord_t *target,C1FollowGoalPlan *plan,char *error,size_t capacity){
    cod1FollowRequest_t q={0};
    unsigned i;
    if(!target->chainGraph||!target->node0044||
       (self->chainGraph&&self->chainGraph!=target->chainGraph)||
       (self->rawGoal.node0040&&(plan->replacing?self->claimGraph!=target->chainGraph:
      !ActorFollowClaimCurrent(actor,self,target)))||
       (self->rawGoal.node004c&&!plan->replacing&&
       (!ActorRefEqual(&self->rawGoal.entityGoal,&target->owner)||self->chainGraph!=target->chainGraph))||
       target->anchorTime>level.time||self->followTime>level.time){
        EntityError(error,capacity,"setgoalentity requires a current friendly chain");return 0;
    }
    q.epoch=self->owner.epoch;q.serial=self->serial;q.graph=target->chainGraph;
    q.anchor=target->node0044;q.refresh=target->anchorTime!=level.time;
    q.now=level.time;q.previous=plan->replacing?0:self->rawGoal.node004c;q.sameTick=self->followTime==q.now;
    /* The fresh allocation owns a zero +78c. No active script writer
     * sets that word in this profile. */
    memcpy(q.origin,g_entities[self->owner.slot].r.currentOrigin,sizeof(q.origin));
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
    if(!G_Cod1FollowSelect(&q,&plan->result)){
        EntityError(error,capacity,"setgoalentity could not resolve the published friendly chain");return 0;
    }
    plan->heldThisTick=q.sameTick&&plan->result.kept;
    /* 52050 skips equal XYZ (including signed zero) and an observer
     * with no cached start. 73515 can retain the old rank without a trial. */
    if(plan->result.destination&&!plan->result.kept&&self->observation54&&
       (plan->result.position[0]!=self->rawGoal.position[0]||
        plan->result.position[1]!=self->rawGoal.position[1]||
        plan->result.position[2]!=self->rawGoal.position[2])&&
       !ActorProbeFollowPath(actor,self,target,&q,plan)){
        EntityError(error,capacity,"follow route lost its actor, graph or world");return 0;
    }
    plan->target=target;plan->graph=q.graph;plan->now=q.now;
    return 1;
}
static void ActorCommitFollowGoal(cod1SentientRecord_t *self,const C1FollowGoalPlan *plan){
    const cod1FollowResult_t *r=&plan->result;
    int changed;
    if(!plan->target)return;
    changed=self->rawGoal.node004c!=r->destination||!self->followTime;
    if(!plan->heldThisTick){
        plan->target->node0044=r->anchor;
        plan->target->anchorTime=plan->now;
    }
    self->followTime=plan->now;
    self->followSerial=plan->target->serial;
    self->chainGraph=plan->graph;
    self->rawGoal.node004c=r->destination;
    self->followPending=!r->destination;self->followDirect=0;
    if(r->destination&&r->radius!=0){
        self->defaults.goalradius=r->radius;
        self->defaults.goalradiusSquared=r->square;
    }
    if(g_debugMove.integer>1&&changed)
        G_Printf("[follow goal] owner=%u target=%u tick=%d anchor=%u destination=%u\n",
                 self->owner.slot,plan->target->owner.slot,plan->now,r->anchor,r->destination);
}

static void ActorCommitDirectGoal(cod1SentientRecord_t*s,uint64_t serial,uint64_t graph,int now){
    s->followSerial=serial;s->followTime=now;s->chainGraph=graph;
    s->followPending=s->followDirect=1;s->rawGoal.node004c=0;
}

/* Reacquire the actual Sentient, independently of any current enemy.
 * Reading an entity goal must never fabricate a scripted pathnode.
 * The caller pins the graph when it binds or validates the path owner. */
static cod1SentientRecord_t *ActorFollowTarget(const cod1SentientRecord_t *self){
    const GscEntityRef *ref=&self->rawGoal.entityGoal;
    cod1ActorLease_t lease;
    cod1SentientRecord_t *target;
    unsigned index;
    if(!self->followSerial||!self->followTime||self->followTime>level.time||
       self->followPending!=(unsigned)!self->rawGoal.node004c||!self->chainGraph||!G_Cod1EntitySameAllocation(ref))return NULL;
    index=cod1SentientByEntity[ref->slot];
    if(!index||index>COD1_SENTIENT_CAPACITY)return NULL;
    target=cod1Sentients+index-1;
    return target!=self&&target->serial==self->followSerial&&
        (self->followDirect?(!self->rawGoal.node004c&&self->followPending&&
         (!target->chainGraph||target->chainGraph==self->chainGraph)):
         (target->chainGraph==self->chainGraph&&target->node0044))&&
        ActorPerceptionMemberLease(target,&lease)&&lease.serial==self->followSerial&&
        ActorRefEqual(&lease.entity,ref)?target:NULL;
}

/* 4E540 updates the Sentient position before the next state visit. Keep
 * the same assignment identity while walking to another point on this
 * target's chain. The route owner decides whether the path needs repair. */
static int ActorRefreshFollowGoal(cod1ActorRecord_t *a,cod1SentientRecord_t *s,
                                   char *error,size_t capacity,int (*current)(void*),void*context){
    static const unsigned oppositeTeam[5]={0,2,1,0,0};
    cod1SentientRecord_t *target=ActorFollowTarget(s);
    C1FollowGoalPlan plan={0};
    const int ungroup=!s->followDirect&&a->defaults.allocation.followmin>a->defaults.allocation.followmax;
    if(!target||a->goal.assigned||!a->goal.assignment||a->goalGraphReceipt!=s->chainGraph||
       s->defaults.team>=4||(!s->followDirect&&oppositeTeam[s->defaults.team]==target->defaults.team)||
       (ungroup&&(s->defaults.team!=target->defaults.team||
         (s->rawGoal.node0040&&!ActorFollowClaimCurrent(a,s,target))))||
       !ActorRefEqual(&a->owner,&s->owner)||!G_Cod1EntitySameAllocation(&s->owner)||
       memcmp(a->goal.position,s->rawGoal.position,12)){
        EntityError(error,capacity,"follow route lost its entity, range or graph");return 0;
    }
    if(s->followDirect||ungroup){
        /* Direct orders use the live position without acquiring an
         * anchor or reserving a formation point. */
        const gentity_t *body=g_entities+target->owner.slot;
        const float *point=body->client?body->client->ps.origin:body->r.currentOrigin;
        if(!isfinite(point[0])||!isfinite(point[1])||!isfinite(point[2]))return 0;
        /* Disabling the follow range also works after setgoalentity.
         * Release just the formation point. The current path, cover
         * reservation and script radius still belong to this order. */
        if(ungroup)ActorCommitDirectGoal(s,target->serial,s->chainGraph,level.time);
        memcpy(s->rawGoal.position,point,12);memcpy(a->goal.position,point,12);
        s->followTime=level.time;
        return 1;
    }
    plan.current=current;plan.context=context;
    if(!ActorChooseFollowGoal(a,s,target,&plan,error,capacity))return 0;
    ActorCommitFollowGoal(s,&plan);
    /* 73A80 leaves position and radius alone on a miss. The next
     * formation update may select a real point on this same order. */
    if(plan.result.destination){
        memcpy(s->rawGoal.position,plan.result.position,12);
        memcpy(a->goal.position,plan.result.position,12);
    }
    return 1;
}

/* 73810 copies five words from this observer's row for the target slot.
 * 73A80 then chooses direct position, existing position, or a real follow
 * search. A tie can draw from the GAME random stream. The cached-start
 * trial can query physics, so keep the caller bound until its last read.
 * A mapped command pins the previous claim, route and leader before entry. */
static int ActorEntityGoalData(const cod1ActorRecord_t *actor,const cod1SentientRecord_t *sentient,
 const GscEntityRef *ref,const uint32_t **observation,const float **position,C1FollowGoalPlan *plan,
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
                if(!ActorChooseFollowGoal(actor,sentient,cod1Sentients+index-1,plan,error,capacity))return 0;
            }
            /* 73AE1 skips team 4. Without a selected node, including
             * an exhausted chain, preserve the observer's prior goal. */
            *position=plan->result.destination?plan->result.position:sentient->rawGoal.position;
        }
    }
    return isfinite((*position)[0])&&isfinite((*position)[1])&&isfinite((*position)[2]);
}
static int ActorSameSenseOwner(const cod1ActorLease_t*,const cod1ActorLease_t*);
/* 73810 replaces the follow point before 73A80 ranks the new chain.
 * Keep the old live reservation until every borrowed read has returned.
 * Repeated identity bypasses the route and observation writes. */
typedef struct {
    C1FollowGoalPlan plan;
    cod1ActorLease_t leader;
    cod1SentientRecord_t roster[COD1_SENTIENT_CAPACITY];
    float origin[3];
    uint32_t observation[5];
    int same,direct;
    uint64_t graph;
} C1MapLeaderOrder;
static int ActorMapLeaderBind(C1MapLeaderOrder*o,const cod1SentientRecord_t*s,
                              const GscEntityRef*ref,uint64_t graph){
    unsigned index;
    const cod1SentientRecord_t*t;
    if(!G_Cod1EntitySameAllocation(ref)||(index=cod1SentientByEntity[ref->slot])==0||
       index>COD1_SENTIENT_CAPACITY)return 0;
    t=cod1Sentients+index-1;
    if(t==s||!graph||(t->chainGraph&&t->chainGraph!=graph)||!ActorPerceptionMemberLease(t,&o->leader)||
       o->leader.sentientIndex!=index-1||!ActorRefEqual(ref,&o->leader.entity)||!o->leader.serial)return 0;
    o->graph=graph;o->same=ActorRefEqual(ref,&s->rawGoal.entityGoal);
    if(o->same&&ActorFollowTarget(s)!=t)return 0;
    const gentity_t*e=g_entities+ref->slot;
    memcpy(o->origin,e->client?e->client->ps.origin:e->r.currentOrigin,12);
    memcpy(o->roster,cod1Sentients,sizeof(o->roster));
    return 1;
}
static int ActorMapLeaderPlan(C1MapLeaderOrder*o,const cod1ActorRecord_t*a,const cod1SentientRecord_t*s,
                              int(*current)(void*),void*ctx,char*error,size_t size){
    const uint32_t*row=NULL;
    const float*point=NULL;
    if(o->same)return 1;
    o->plan.replacing=1;o->plan.current=current;o->plan.context=ctx;
    if(!ActorEntityGoalData(a,s,&o->leader.entity,&row,&point,&o->plan,error,size)||
       !row)return 0;
    if(!o->plan.target){
        const cod1SentientRecord_t*t=cod1Sentients+o->leader.sentientIndex;
        const unsigned team=s->defaults.team;
        /* ActorEntityGoalData skips formation selection for opponents
         * even when a normal follow range is configured. Chase the live
         * body without consuming the opposing team's chain or anchor. */
        const int pursuit=(team==1||team==2)&&t->defaults.team==3-team;
        if((!pursuit&&(a->defaults.allocation.followmin<=a->defaults.allocation.followmax||
                       team!=t->defaults.team))||
           !isfinite(o->origin[0])||!isfinite(o->origin[1])||!isfinite(o->origin[2]))return 0;
        o->direct=1;
    }else if(o->plan.target!=cod1Sentients+o->leader.sentientIndex)return 0;
    memcpy(o->observation,row,sizeof(o->observation));
    return 1;
}
static int ActorMapLeaderCurrent(const C1MapLeaderOrder*o){
    const GscEntityRef*ref=&o->leader.entity;
    cod1ActorLease_t lease;
    return G_Cod1EntitySameAllocation(ref)&&cod1SentientByEntity[ref->slot]==o->leader.sentientIndex+1&&
        !memcmp(o->roster,cod1Sentients,sizeof(o->roster))&&
        !memcmp(o->origin,g_entities[ref->slot].client?g_entities[ref->slot].client->ps.origin:
                 g_entities[ref->slot].r.currentOrigin,12)&&
        ActorPerceptionMemberLease(cod1Sentients+o->leader.sentientIndex,&lease)&&
        ActorSameSenseOwner(&lease,&o->leader);
}
static void ActorMapLeaderCommit(const C1MapLeaderOrder*o,cod1ActorRecord_t*a,cod1SentientRecord_t*s){
    a->defaults.pathWords[(0x6f4-0x374)/4]=0;
    a->defaults.cell0774=0;
    a->rawGoalCell07e4=o->observation[0];
    memcpy(a->goalObservationTail,o->observation+1,sizeof(a->goalObservationTail));
    s->rawGoal.entityGoal=o->leader.entity;
    if(o->direct){
        ActorCommitDirectGoal(s,o->leader.serial,o->graph,level.time);
        memcpy(s->rawGoal.position,o->origin,12);
        return;
    }
    ActorCommitFollowGoal(s,&o->plan);
    if(o->plan.result.destination)memcpy(s->rawGoal.position,o->plan.result.position,12);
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
    C1FollowGoalPlan plan={0};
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
    plan.current=current;plan.context=context;
    if(!ActorEntityGoalData(actor,sentient,&request->target,&observation,&position,&plan,error,capacity)||
       memcmp(input,request,sizeof(*input))||cod1ActorGoalCancelled)goto done;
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
    ActorCommitFollowGoal(sentient,&plan);
    sentient->rawGoal.entityGoal=request->target;
    if(position!=sentient->rawGoal.position)memcpy(sentient->rawGoal.position,position,12);
    sentient->defaults.cell0020=-1.0f;
    accepted=1;
done:
    cod1ActorGoalBusy=0;
    return accepted;
}
