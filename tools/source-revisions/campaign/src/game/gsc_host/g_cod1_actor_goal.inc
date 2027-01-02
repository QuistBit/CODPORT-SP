int TrainingJumperExitNode(const GscEntityRef *,uint64_t,const GscNodeRef *);
#include "../g_cod1_node_host.h"
static int cod1ActorGoalBusy,cod1ActorGoalCancelled;
static int ActorGoalPrivate(const void *p,size_t n) {
    /* Optional output and error spans have no bytes to own. No overlap
     * predicate accepts an empty span, including the live sight readers. */
    if(!n)return 0;
    return !p||n>UINTPTR_MAX-(uintptr_t)p||
        ActorOverlap(p,n,cod1Actors,sizeof(cod1Actors))||ActorOverlap(p,n,cod1Sentients,sizeof(cod1Sentients))||
        ActorOverlap(p,n,g_entities,sizeof(g_entities))||ActorOverlap(p,n,g_clients,sizeof(g_clients))||
        ActorOverlap(p,n,&level,sizeof(level))||ActorOverlap(p,n,&cod1ActorGoalBusy,sizeof(cod1ActorGoalBusy))||
        ActorOverlap(p,n,&cod1ActorGoalCancelled,sizeof(cod1ActorGoalCancelled))||
        ActorOverlap(p,n,G_Cod1ActorGoalHost(),sizeof(GscActorGoalHost))||G_Cod1EntityStorageProtected(p,n);
}
/* This is a synchronous storage query, never a proof carried across
 * a callback. For a single 64 KiB address block a negative answer for
 * the enclosing range excludes every member. A hit can lie in a gap.
 * Query the members separately then, and on malformed or split ranges.
 * The envelope is only used for overlap tests. No bytes are accessed. */
static int ActorGoalRanges(const void *p,size_t n,const void *q,size_t m,const void *r,size_t k) {
    if(n && (m || k) && p && (!m || q) && (!k || r)){
        uintptr_t lo=(uintptr_t)p, hi, a=(uintptr_t)q, b=(uintptr_t)r;
        if(n<=UINTPTR_MAX-lo && m<=UINTPTR_MAX-a && k<=UINTPTR_MAX-b){
            hi=lo+n;
            if(m){
                if(a<lo)lo=a;
                if(a+m>hi)hi=a+m;
            }
            if(k){
                if(b<lo)lo=b;
                if(b+k>hi)hi=b+k;
            }
            if((lo>>16)==((hi-1)>>16) && !ActorGoalPrivate((const void*)lo,hi-lo)){
                return 1;
            }
        }
    }
    return !ActorGoalPrivate(p,n)&&!ActorGoalPrivate(q,m)&&!ActorGoalPrivate(r,k);
}
static int ActorGoalBuffers(const void *p,size_t n,void *out,size_t bytes,char *error,size_t size) {
    return ActorGoalRanges(p,n,out,bytes,error,size)&&
        !ActorOverlap(p,n,out,bytes)&&ActorArguments(p,n,out,bytes,error,size);
}
static int ActorClockLease(const GscEntityRef *ref,cod1ActorLease_t *lease) {
    unsigned i;cod1ActorRecord_t *a;
    if(!ref||!G_Cod1EntitySameAllocation(ref)||ref->slot>=MAX_GENTITIES||!cod1ActorByEntity[ref->slot])return 0;
    i=cod1ActorByEntity[ref->slot]-1;if(i>=COD1_ACTOR_CAPACITY)return 0;a=&cod1Actors[i];
    memset(lease,0,sizeof(*lease));lease->entity=*ref;lease->actorIndex=i;lease->sentientIndex=a->sentientIndex;
    lease->serial=a->serial;lease->kind=COD1_ACTOR_LEASE_ACTOR;
    return ActorLeaseValid(lease)&&(a->alive||ActorDeathLifetime(a))&&a->nativeDataInitialized&&!a->initialized&&
        !a->spatial.busy&&!a->dobj.busy&&!a->modelBusy&&!a->modelMethodBusy;
}
static int ActorGoalLease(const GscEntityRef *ref,cod1ActorLease_t *lease) {
    return ActorClockLease(ref,lease)&&cod1Actors[lease->actorIndex].alive;
}
#include "../g_cod1_actor_postinit_target.h"
/* The map node and the current enemy are separate sentient fields.
 * Pin an existing enemy across the borrowed node and VM callbacks. */
static int ActorMapContactHeld(const cod1ActorLease_t*,const cod1ActorRecord_t*);
static int ActorGoalReadPosition(const cod1ActorLease_t *l,C1PostinitPosition *v,
                                 cod1ActorLease_t *enemy,int follow) {
    const cod1ActorRecord_t *a=cod1Actors+l->actorIndex;
    const cod1SentientRecord_t *s=cod1Sentients+l->sentientIndex;
    GscEntityRef empty={0};
    if(enemy)memset(enemy,0,sizeof(*enemy));
    if (!s->enemyKnown ||
        (follow?(!s->rawGoal.entityGoal.epoch||s->followPending!=(unsigned)!s->rawGoal.node004c):
         (memcmp(&s->rawGoal.entityGoal,&empty,sizeof(empty))||s->rawGoal.node004c||s->followPending)) ||
        (s->rawGoal.node0040&&(!enemy||!a->combat.active||!ActorCoverBinding(a))) ||
        memcmp(a->nativeData.entity.origin,g_entities[l->entity.slot].r.currentOrigin,12)) return 0;
    if(memcmp(&s->enemy,&empty,sizeof(empty))&&
       (!enemy||!s->enemy.epoch||!SentientLeaseForEntity(&s->enemy,enemy)||!enemy->serial||
        enemy->sentientIndex==l->sentientIndex||
        (a->turretMount.currentStack[0]!=4&&a->mapPath.contact.serial&&
         !ActorMapContactHeld(l,a))))return 0;
    memset(v,0,sizeof(*v));
    v->enemy=enemy&&enemy->serial;v->node40=s->rawGoal.node0040;
    if(v->node40){
        if((unsigned)a->critical.stack[0]-1u>=11u)return 0;
        v->plannedBase=(unsigned char)a->critical.stack[0];
    }
    v->node8=follow;v->node4c=s->rawGoal.node004c;
    memcpy(v->position,a->nativeData.entity.origin,12);memcpy(v->goal,s->rawGoal.position,12);
    v->cell20=s->defaults.cell0020;v->radius=s->defaults.goalradius;
    v->path6f4=a->defaults.pathWords[(0x6f4-0x374)/4];
    v->cursor6fa=(int16_t)(a->defaults.pathWords[(0x6f8-0x374)/4]>>16);
    v->cell774=a->defaults.cell0774;v->cell7e4=a->rawGoalCell07e4;v->cell78f=a->rawGoalCell078f;
    return 1;
}
static int ActorGoalPositionBound(const cod1ActorLease_t *l,C1PostinitPosition *v,cod1ActorLease_t *enemy) {
    return ActorGoalReadPosition(l,v,enemy,0);
}
static int ActorGoalPosition(const cod1ActorLease_t *l,C1PostinitPosition *v) {
    return ActorGoalPositionBound(l,v,NULL);
}
/* A completed waiter can select the next node and retire the actor in one
 * VM frame. The goal and its motion owner must agree before either is observable. */
static void ActorMotionAdoptGoal(cod1ActorMotion_t *motion,uint64_t assignment,unsigned nextStep) {
    int traversal=motion->route.atTraversalStart && motion->arrived &&
        motion->notified==motion->assignment && assignment==motion->assignment+1;
    int leavingLadder=motion->arrived && motion->notified==motion->assignment &&
        assignment==motion->assignment+1 && motion->route.turnCount==1 && motion->route.ladderReady;
    int shuffle=leavingLadder?motion->route.entry.shuffle:0;
    int carryBegin=nextStep==19 && motion->route.approachingLadder &&
        !motion->arrived && motion->notified==motion->assignment && assignment==motion->assignment+1;
    int carryStand=(nextStep==18 || carryBegin) && motion->route.approachingStand &&
        !motion->arrived && motion->notified==motion->assignment && assignment==motion->assignment+1;
    vec3_t begin,stand;
    if(carryStand)VectorCopy(motion->route.standPoint,stand);
    vec2_t residual;
    if(carryBegin)VectorCopy(motion->route.diveStart,begin);
    if(leavingLadder)memcpy(residual,motion->route.turnDirections[0],sizeof(residual));
    memset(&motion->route,0,sizeof(motion->route));
    motion->route.diveArmed=traversal;
    if(carryStand){
        motion->route.approachingStand=1;
        VectorCopy(stand,motion->route.standPoint);
    }
    if(carryBegin){
        motion->route.approachingLadder=1;
        VectorCopy(begin,motion->route.diveStart);
    }
    if(leavingLadder){
        motion->route.entry.shuffle=shuffle;
        memcpy(motion->route.turnDirections[0],residual,sizeof(residual));
        motion->route.turnCount=motion->route.turnNext=1;
    }
    motion->assignment=assignment;
    motion->arrived=0;
    motion->blocked=0;
    motion->notified=0;
}
/* GAME 74490..7451b: GetVector(0), 739a0, optional yaw. The
 * obstacle task uses the no-yaw form at the seven stationary recruits.
 * Preserve the separate last authored-node receipt: a vector has no node. */
static int ActorSameSenseOwner(const cod1ActorLease_t*,const cod1ActorLease_t*);
static int ActorGoalSetStationary(const GscActorGoalRequest *borrowed,const GscActorGoalRequest *q,
 const cod1ActorLease_t *lease,int now,int(*current)(void*),void *context){
 const gentity_t *e=g_entities+lease->entity.slot;
 cod1ActorRecord_t *a=cod1Actors+lease->actorIndex;
 cod1SentientRecord_t *s=cod1Sentients+lease->sentientIndex;
 cod1ActorLease_t checked;
 C1PostinitPosition old,after,staged;
 cod1ActorGoalSnapshot_t previous=a->goal;
 int ok=0;
 if(q->positional!=1 || a->positionAssignment ||
    (previous.assigned && (previous.assignment==UINT64_MAX || a->turretMount.mounted)) ||
    a->motion.active || a->motion.busy || !a->spatial.linked || !e->r.linked ||
    !ActorGoalPosition(lease,&old) || memcmp(q->position,old.position,12))return 0;
 staged=old;if(!C1PostinitTargetApply(&staged,q->position))return 0;
 cod1ActorGoalBusy=1;cod1ActorGoalCancelled=0;
 if(current(context)!=1 || cod1ActorGoalCancelled || now!=level.time || level.spawning || level.restarted ||
    memcmp(borrowed,q,sizeof(*q)) || !ActorGoalLease(&q->entity,&checked) || !ActorSameSenseOwner(lease,&checked) ||
    memcmp(&previous,&a->goal,sizeof(previous)) || a->motion.active || a->motion.busy ||
    !ActorGoalPosition(lease,&after) || memcmp(&old,&after,sizeof(old)))goto done;
 memcpy(s->rawGoal.position,staged.goal,12);s->defaults.cell0020=staged.cell20;
 a->defaults.pathWords[(0x6f4-0x374)/4]=staged.path6f4;a->defaults.cell0774=staged.cell774;
 a->rawGoalCell07e4=staged.cell7e4;a->rawGoalCell078f=staged.cell78f;
 /* The position command replaces an unstarted node command immediately.
  * Keep assignment identities monotonic for readers retaining an old node. */
 if(previous.assigned){
     memset(&a->goal,0,sizeof(a->goal));a->goalGraphReceipt=0;a->initialGoalAssignment=0;a->firstScriptedNodeSelection=0;a->positionRunSelection=0;
     a->goal.assignment=previous.assignment+1;
 }
 a->stationaryGoal=1;a->stationaryGoalTick=now;
 if(g_debugMove.integer)G_Printf("[Training stationary goal] owner=%u/%u tick=%d xyz=%.3f,%.3f,%.3f inrange=%u\n",
      q->entity.slot,q->entity.generation,now,staged.goal[0],staged.goal[1],staged.goal[2],staged.cell78f);
 ok=1;
done:cod1ActorGoalBusy=0;cod1ActorGoalCancelled=0;return ok;
}
#include "g_cod1_actor_entity_goal.inc"
#include "../g_cod1_node_path_goal.h"
/* The goal host precedes the map record owner in this translation unit.
 * Capture private identities on both sides of the borrowed callbacks. */
typedef struct {
    const void *record;
    uint64_t program,bank,early,peer,resources,revision,tree,slot,registration,aux;
    cod1ActorScriptedController_t controller;
} C1MapGoalOwner;
static int ActorMapGoalCapture(const cod1ActorLease_t *,C1MapGoalOwner *);
static int ActorMapPositionCapture(const cod1ActorLease_t *,C1MapGoalOwner *);
static int ActorMapFollowCapture(const cod1ActorLease_t *,C1MapGoalOwner *);
static int ActorMapNodeGoalCapture(const cod1ActorLease_t *,C1MapGoalOwner *);
static int ActorMapDeathNodeCapture(const cod1ActorLease_t *,C1MapGoalOwner *);
static int ActorMapCombatMoving(const cod1ActorRecord_t*);
static int ActorCustomCurrent(const cod1ActorRecord_t*);
static int ActorMapCriticalStopOwner(const cod1ActorRecord_t*);
static int ActorMapCombatStopped(const cod1ActorRecord_t*);
static int ActorMapGoalReplaced(const cod1ActorRecord_t*);
static int ActorMapYieldState(const cod1ActorRecord_t*);
static int ActorMapChangedCombatTravelGoal(const cod1ActorRecord_t*);
static int ActorMapTravelStop(const cod1ActorRecord_t*,int);
/* Diagnose a refused command from its copy. A callback can change the
 * request, retire the actor or supply a more precise node error. */
static int ActorGoalFailure(const GscActorGoalRequest*q,char*error,size_t size,const char*reason){
    if(error&&size&&!error[0]){
        if(q->positional)snprintf(error,size,"actor %u/%u: %s",q->entity.slot,q->entity.generation,reason);
        else snprintf(error,size,"actor %u/%u node %u: %s",q->entity.slot,q->entity.generation,q->node.index,reason);
    }
    return 0;
}
/* A position revision owns the same graph as a script node, but it
 * must never be exposed as an authored node index. No path, animation
 * or goal notification is created by this publication. */
static void ActorGoalPublishPosition(cod1ActorRecord_t*a,const cod1SentientRecord_t*s,
                                     int mapped,uint64_t graph,int changed){
    cod1ActorGoalSnapshot_t next={0};
    next.assignment=a->goal.assignment+1;
    next.changed=changed;
    memcpy(next.position,s->rawGoal.position,12);
    /* A second RUN after pain can queue a stance change before 739A0
     * retires its path. Keep the exact outgoing selection alongside
     * this position assignment. A subsequent write supersedes both. */
    a->positionRunSelection=changed&&mapped==2&&a->alive&&!a->combat.active&&
        !s->rawGoal.entityGoal.epoch&&a->mapPath.goal&&a->mapPath.goal==a->goal.assignment&&
        a->mapPath.frame&&a->mapPath.frame==a->scriptedController.lastSelectionFrame&&
        a->mapPath.category==1&&a->mapPath.source==2&&a->scriptedController.currentSource==2&&
        !a->mapPath.kind&&!a->scriptedController.invalid&&a->scriptedController.entered&&
        a->serial&&a->scriptedController.actorSerial==a->serial&&
        a->scriptedController.selectionSerial!=UINT64_MAX?a->scriptedController.selectionSerial:0;
    a->stationaryGoal=0;
    a->goal=next;
    a->goalGraphReceipt=graph;
    a->initialGoalAssignment=mapped==3?next.assignment:0;
    a->firstScriptedNodeSelection=0;
    a->positionAssignment=next.assignment;
    if(!a->defaults.pathWords[(0x6f4-0x374)/4])a->pathGraphReceipt=0;
}
extern uint64_t G_Cod1PositionGoalGraph(uint64_t);
static void ActorGoalReleasePoint(cod1SentientRecord_t*s){
    memset(&s->rawGoal.entityGoal,0,sizeof(s->rawGoal.entityGoal));
    s->rawGoal.node004c=0;s->followSerial=0;s->followPending=0;s->followDirect=0;
    /* +44 is an independent anchor. +50 keeps the last refresh time. */
    if(!s->node0044)s->chainGraph=0;
}
static int ActorMapSetDestination(const GscActorGoalRequest*input,const GscActorGoalRequest*q,
                               const cod1ActorLease_t*l,int mapped,const C1MapGoalOwner*owner,
                               int now,int(*current)(void*),void*ctx,char*error,size_t size){
    cod1ActorRecord_t*a=cod1Actors+l->actorIndex;
    cod1SentientRecord_t*s=cod1Sentients+l->sentientIndex;
    const int follow=s->rawGoal.entityGoal.epoch!=0;
    const cod1SentientRecord_t*leader=follow?ActorFollowTarget(s):NULL;
    const uint64_t graph=G_Cod1PositionGoalGraph(l->entity.epoch);
    const unsigned anchor=leader?leader->node0044:0;
    const int anchorTime=leader?leader->anchorTime:0;
    cod1ActorRecord_t before;
    cod1SentientRecord_t prior;
    cod1ActorLease_t lease,enemy,checked;
    C1MapGoalOwner live;
    C1PostinitPosition v,next,verify;
    C1AC14Node claim;
    C1MapLeaderOrder order={0};
    const int entity=q->positional==2;
    const int atOrigin=mapped==3&&!entity&&!follow&&!a->positionAssignment&&
        !memcmp(q->position,a->nativeData.entity.origin,12);
    const char*failure="position request changed";
    int ok=0,changed;
    if((q->positional!=1&&!entity)||mapped<1||mapped>3||q->now_ms!=now||!graph||
       (a->goalGraphReceipt&&a->goalGraphReceipt!=graph)||
       (atOrigin&&(!a->spatial.linked||!g_entities[l->entity.slot].r.linked))||
       a->motion.busy||a->motion.active||a->motion.model||a->pathPlanning||
       !a->positionPostinit||!a->targetAttempted||a->dynamicTargetApplied==a->placedTargetApplied)
        return ActorGoalFailure(q,error,size,"position controller, graph or clock");
    if((follow?(!leader||s->chainGraph!=graph):s->followSerial!=0)||
       (s->rawGoal.node0040?(s->claimGraph!=graph||!ActorClaimRead(l,now,&claim)):s->claimGraph!=0)||
       !ActorGoalReadPosition(l,&v,&enemy,follow))
        return ActorGoalFailure(q,error,size,"position Sentient, claim or leader");
    /* ActorMapGoalCapture verified the retained lower cursor for
     * a cleared scripted route. Only an ordinary MAIN may own points. */
    const int path=mapped==2||(mapped==1&&!v.path6f4);
    next=v;
    if(entity){
        if(!C1PositionPathShape(&v,path)||!ActorMapLeaderBind(&order,s,&q->target,graph))
            return ActorGoalFailure(q,error,size,"follow leader or path");
        changed=!order.same;
        if(changed&&C1GoalDropsClaim(&v))next.node40=0;
    }else{
        if(!C1MappedPositionTargetApply(&next,q->position,path,!!enemy.serial,follow,!!s->claimGraph))
            return ActorGoalFailure(q,error,size,"position vector or path");
        changed=memcmp(v.goal,next.goal,12)!=0;
    }
    if(a->goal.assignment==UINT64_MAX&&(!entity||changed))
        return ActorGoalFailure(q,error,size,"assignment exhausted");
    memcpy(&before,a,sizeof(before));memcpy(&prior,s,sizeof(prior));
    cod1ActorGoalBusy=1;cod1ActorGoalCancelled=0;
    if(entity){
        failure="follow selection";
        if(!ActorMapLeaderPlan(&order,a,s,current,ctx,error,size))goto done;
        failure="follow request changed";
    }
    if(current(ctx)!=1||cod1ActorGoalCancelled||now!=level.time||!cod1EntityReady||
       level.spawning||level.restarted||!ActorMapAvailable()||
       !ActorGoalBuffers(input,sizeof(*input),NULL,0,error,size)||memcmp(input,q,sizeof(*input))||
       !(entity?ActorClockLease(&q->entity,&lease):ActorGoalLease(&q->entity,&lease))||
       !ActorSameSenseOwner(l,&lease)||
       (atOrigin&&!g_entities[l->entity.slot].r.linked)||
       memcmp(&before,a,sizeof(before))||memcmp(&prior,s,sizeof(prior)))goto done;
    failure=entity?"follow owner changed":"position owner changed";
    if(entity&&!ActorMapLeaderCurrent(&order))goto done;
    if((entity?ActorMapFollowCapture(l,&live):ActorMapPositionCapture(l,&live))!=mapped||
       memcmp(owner,&live,sizeof(live))||
       G_Cod1PositionGoalGraph(l->entity.epoch)!=graph||
       (follow&&(ActorFollowTarget(s)!=leader||leader->node0044!=anchor||leader->anchorTime!=anchorTime))||
       !ActorGoalReadPosition(l,&verify,&checked,follow)||!ActorSameSenseOwner(&enemy,&checked)||
       memcmp(&v,&verify,sizeof(v))||cod1ActorGoalCancelled)goto done;
    /* The readback pins the projected base as well as both node identities.
     * All fallible owner checks precede the graph transaction. */
    failure="position claim changed";
    if(v.node40&&!next.node40&&!ActorClaimChange(l,now,NULL))goto done;
    if(entity){
        if(changed){
            ActorMapLeaderCommit(&order,a,s);
            ActorGoalPublishPosition(a,s,mapped,graph,1);
            /* SET 6 has already replaced the travel order. No later
             * movement selection will adopt this Sentient revision. */
            if(!a->alive)a->mapPath.goal=a->goal.assignment;
        }
        /* 74520 writes -1 even when 73810 skipped a repeated identity. */
        s->defaults.cell0020=-1.0f;
        ok=1;goto done;
    }
    if(v.node8&&!next.node8)ActorGoalReleasePoint(s);
    memcpy(s->rawGoal.position,next.goal,12);s->defaults.cell0020=next.cell20;
    a->defaults.pathWords[(0x6f4-0x374)/4]=next.path6f4;
    a->defaults.cell0774=next.cell774;a->rawGoalCell07e4=next.cell7e4;a->rawGoalCell078f=next.cell78f;
    ActorGoalPublishPosition(a,s,mapped,graph,changed);
    if(g_debugMove.integer)
        G_Printf("[map position] owner=%u tick=%d goal=%llu changed=%d path=%d follow=%d xyz=%.1f %.1f %.1f\n",
                 q->entity.slot,now,a->goal.assignment,changed,(int)(int16_t)next.path6f4,
                 !!next.node8,next.goal[0],next.goal[1],next.goal[2]);
    ok=1;
done:
    cod1ActorGoalBusy=0;cod1ActorGoalCancelled=0;
    if(!ok&&ActorGoalBuffers(input,sizeof(*input),NULL,0,error,size))ActorGoalFailure(q,error,size,failure);
    return ok;
}
/* Equal coordinates alone do not identify a repeated node order. */
static int ActorMapSameNode(const cod1ActorRecord_t*a,const cod1ActorGoalSnapshot_t*next,
                                  const C1PostinitPosition*prior,uint64_t graph){
 const cod1ActorGoalSnapshot_t*old=&a->goal;
 return !next->changed&&old->assigned==1&&next->assigned==1&&old->assignment&&
    next->assignment&&next->assignment-1==old->assignment&&
    !memcmp(&old->node,&next->node,sizeof(next->node))&&!memcmp(old->position,next->position,12)&&
    !memcmp(prior->goal,next->position,12)&&graph&&a->goalGraphReceipt==graph&&
    !prior->node8&&!prior->node4c&&!a->positionAssignment;
}
static int ActorMapSameTravelNode(const cod1ActorRecord_t*a,const cod1ActorGoalSnapshot_t*next,
                                  const C1PostinitPosition*prior,uint64_t graph){
 return !a->mapPath.kind&&ActorMapSameNode(a,next,prior,graph);
}
/* A custom MAIN can reissue the node that STOP reached before returning
 * to its base. Keep the PUSH and its original selection. Only a fully
 * identical, unclaimed destination may advance the route serial. */
static int ActorMapRepeatCustomNode(const cod1ActorRecord_t*a,const cod1ActorGoalSnapshot_t*next,
                                    const C1PostinitPosition*prior,uint64_t graph){
 return a->mapPath.kind==1&&a->mapPath.nodeStop&&a->mapPath.goal==a->goal.assignment&&
    !a->mapPath.replacement&&!a->initialGoalAssignment&&!a->pathGraphReceipt&&
    !prior->node40&&!prior->path6f4&&!a->mapPath.timeout&&!a->mapPath.singleWait&&
    !a->mapPath.contact.serial&&!ActorMapYieldState(a)&&
    ActorMapSameNode(a,next,prior,graph)&&ActorCustomCurrent(a);
}
/* The first order retired the route under a claimed cover gait. A
 * repeated order for that exact node must not lose the replacement
 * before EXIT8 or the next 53500 decision during a yield. */
static int ActorMapRepeatCoverGoal(const cod1ActorRecord_t*a,const cod1ActorGoalSnapshot_t*next,
                                   const C1PostinitPosition*prior,uint64_t graph){
 const cod1ActorScriptedController_t*m=&a->scriptedController;
 if(!prior->node40||prior->plannedBase!=1||prior->path6f4||
    a->mapPath.replacement!=a->goal.assignment||a->turretMount.currentStack[0]!=1||
    !ActorMapSameTravelNode(a,next,prior,graph))return 0;
 if(a->mapPath.category==1)return a->critical.top==1&&ActorMapChangedCombatTravelGoal(a);
 return a->mapPath.category==7&&a->mapPath.source==1&&m->currentSource==1&&
    !a->turretMount.currentTop&&!a->turretMount.mounted&&!a->critical.top&&
    a->critical.stack[0]==1&&!a->critical.command_count&&
    a->serial&&m->actorSerial==a->serial&&m->selectionSerial&&m->entered&&!m->invalid&&!m->force250&&
    m->lastSelectionFrame==a->mapPath.frame&&a->combat.receipt==graph&&
    GscMapCoverSource(a->combat.coverRoot)&&a->goal.changed==1&&
    ActorMapGoalReplaced(a)&&ActorMapCombatStopped(a)&&
    level.time>=0&&a->mapPath.timeout>level.time&&a->mapPath.timeout-level.time<=500&&
    !a->defaults.cell0774&&!a->mapPath.contact.serial&&
    /* A peer's intervening scan can clear both references and leave
     * this same deadline on the actor. Never keep a mixed wait. */
    (a->mapPath.singleWait==1?ActorMapYieldState(a)==0:
       !a->mapPath.singleWait&&ActorMapYieldState(a)==1);
}
/* 739A0 leaves a live route untouched for equal XYZ. The host still
 * assigns a fresh serial. Carry the retained route to that serial only
 * while the ordinary controller owns state 8 or a live travel delay. */
static int ActorMapRepeatTravelNode(const cod1ActorRecord_t*a,const cod1ActorGoalSnapshot_t*next,
                                    const C1PostinitPosition*prior,uint64_t graph){
 /* A spawn position has no node identity. Its first explicit node
  * can confirm that same destination after RUN queued PUSH 8. The
  * position writer kept the path. Only change its assignment serial,
  * leaving the new node, yaw and changed flag to the normal commit. */
 const cod1ActorScriptedController_t*ctrl=&a->scriptedController;
 const int firstNode=!a->goal.assigned&&a->goal.assignment==1&&
    !a->goal.node.epoch&&!a->goal.node.generation&&!a->goal.node.index&&
    !a->positionAssignment&&!a->initialGoalAssignment&&a->positionPostinit&&
    next->assigned==1&&next->changed==1&&next->assignment==a->goal.assignment+1&&
    !memcmp(a->goal.position,next->position,12)&&!memcmp(prior->goal,next->position,12)&&
    graph&&graph==a->goalGraphReceipt&&!prior->node8&&!prior->node4c&&!prior->node40&&
    a->alive&&!a->combat.active&&!a->turretMount.claimedNode40&&!a->turretMount.mounted&&
    !a->pathPlanning&&!a->mapPath.kind&&!a->mapPath.replacement&&!a->mapPath.contact.serial&&
    !a->mapPath.timeout&&!a->mapPath.singleWait&&!ActorMapYieldState(a)&&
    ctrl->selectionSerial==1&&ctrl->currentSource==2&&a->mapPath.source==2&&
    ctrl->lastSelectionFrame==a->mapPath.frame&&a->mapPath.frame&&
    a->mapPath.category==1&&!a->turretMount.currentTop;
 if((!firstNode&&!ActorMapSameTravelNode(a,next,prior,graph))||a->mapPath.goal!=a->goal.assignment||
    a->pathGraphReceipt!=graph||(int16_t)prior->path6f4<=0||
    prior->path6f4!=a->defaults.pathWords[0x380/4])return 0;
 /* A cover approach can receive the same script order while state 8
  * holds its running gait. The cover point is a separate live claim.
  * Retain the route and retry time only for the selected approach. */
 if(prior->node40){
  const cod1ActorScriptedController_t*m=&a->scriptedController;
  return prior->plannedBase==1&&a->alive&&a->turretMount.claimedNode40&&
     a->turretMount.currentStack[0]==1&&a->critical.stack[0]==1&&
     a->turretMount.currentTop==1&&a->turretMount.currentStack[1]==COD1_CRITICAL_STATE&&
     a->critical.top==1&&a->critical.stack[1]==COD1_CRITICAL_STATE&&!a->critical.command_count&&
     !a->turretMount.mounted&&!a->pathPlanning&&!a->mapPath.replacement&&!a->mapPath.contact.serial&&
     !a->mapPath.singleWait&&!a->mapPath.timeout&&!ActorMapYieldState(a)&&
     a->serial&&m->actorSerial==a->serial&&m->entered&&!m->invalid&&!m->force250&&
     m->selectionSerial&&m->lastSelectionFrame==a->mapPath.frame&&m->currentSource==a->mapPath.source&&
     (m->currentSource==2||m->currentSource==3)&&a->combat.receipt==graph&&
     GscMapCoverSource(a->combat.coverRoot)&&ActorMapCombatMoving(a);
 }
 /* Another actor can finish first and wake the caller during this
  * actor's yield. Rebind the unchanged path, keeping its old deadline
  * and peer. Do not treat the stop as arrival at the node. */
 if(a->mapPath.category==7){
  if(!a->combat.active)return !a->turretMount.currentTop&&a->turretMount.currentStack[0]==4&&
     !a->critical.top&&a->critical.stack[0]==4&&!a->critical.command_count&&
     !a->turretMount.claimedNode40&&!a->turretMount.mounted&&!a->pathPlanning&&
     a->mapPath.timeout>level.time&&ActorMapTravelStop(a,level.time);
  /* In open combat 53500 can stop for a peer or inherit a driver's
   * wait. The unchanged route must name that peer or driver at +6FE.
   * Keep the pair, cursor and deadline for the next decision. */
  if(!a->turretMount.currentTop){
   const cod1ActorScriptedController_t*m=&a->scriptedController;
   const int pair=ActorMapYieldState(a);
   const unsigned tail=a->defaults.pathWords[0x388/4]>>16;
   return a->alive&&a->turretMount.currentStack[0]==2&&!a->turretMount.mounted&&
      !a->critical.top&&a->critical.stack[0]==2&&!a->critical.command_count&&
      !a->turretMount.claimedNode40&&!a->combat.coverRoot&&a->combat.receipt==graph&&
      a->serial&&m->actorSerial==a->serial&&m->entered&&!m->invalid&&!m->force250&&
      m->selectionSerial&&m->lastSelectionFrame==a->mapPath.frame&&
      m->currentSource==1&&a->mapPath.source==1&&!a->pathPlanning&&!a->mapPath.contact.serial&&
      level.time>=0&&a->mapPath.timeout>level.time&&a->mapPath.timeout-level.time<=500&&
      !a->mapPath.singleWait&&
      (pair==1?tail==a->avoidance77c.owner.slot:pair==2&&tail==a->avoidance778.owner.slot)&&
      ActorMapCombatStopped(a);
  }
  /* The selected combat STOP can retain its path and pair beyond
   * the yield deadline while state 8 owns the animation. */
  if(a->turretMount.mounted||a->pathPlanning||!ActorMapCriticalStopOwner(a))return 0;
 }else if(a->mapPath.category!=1||(a->mapPath.source!=2&&a->mapPath.source!=3))return 0;
 if(a->critical.top!=1||a->critical.stack[1]!=COD1_CRITICAL_STATE)return 0;
 /* A second order can name the same node while the actor is travelling
  * in combat. Keep that live route only for the already selected 2/8
  * gait on this graph. No cover claim or command may be pending. */
 if(a->combat.active)
  return a->turretMount.currentStack[0]==2&&a->critical.stack[0]==2&&
     a->turretMount.currentTop==1&&a->turretMount.currentStack[1]==COD1_CRITICAL_STATE&&
     !a->critical.command_count&&!a->combat.coverRoot&&!a->turretMount.claimedNode40&&
     a->combat.receipt==graph&&(ActorMapCombatMoving(a)||ActorMapCombatStopped(a));
 if(a->turretMount.currentStack[0]!=4||a->critical.stack[0]!=4)return 0;
 if(a->turretMount.currentTop==1)
  return a->turretMount.currentStack[1]==COD1_CRITICAL_STATE&&!a->critical.command_count;
 return !a->turretMount.currentTop&&a->critical.command_count==1&&
    a->critical.commands[0].operation==2&&a->critical.commands[0].state==COD1_CRITICAL_STATE;
}
static int ActorGoalInvoke(void *user,const GscActorGoalRequest *input,char *error,size_t size,int (*current)(void *),void *context) {
    GscActorGoalRequest q;cod1ActorLease_t lease,after;cod1ActorGoalSnapshot_t goal,old;
    C1PostinitPosition prior,check,applied;
    cod1PlacedGoal_t placed,last;
    C1MapGoalOwner owner,verified;int mapped=0,applyPosition,follow=0,falling;
    const cod1SentientRecord_t*leader=NULL;
    cod1SentientRecord_t leaderBefore,receiverBefore;
    C1AC14Node claim;
    const char *failure="node validation";
    cod1NodeGoalSource_t node={0},currentNode;
    uint64_t previousGraph,initial,positionAssignment;int stationary,stationaryTick;float yaw;
    cod1ActorLease_t enemy={0},checkedEnemy;
    GscNodeFieldValue value;const GscNodeQueryHost *nodes=G_Cod1NodeQueryHost();int now,alive,i,ok=0;
    cod1ActorNativeData_t native;cod1SentientDefaults_t sentient;(void)user;
    if(!input||!current||!ActorGoalBuffers(input,sizeof(*input),NULL,0,error,size))return 0;
    q=*input;
    if(cod1ActorGoalBusy){cod1ActorGoalCancelled=1;return ActorGoalFailure(&q,error,size,"reentrant assignment");}
    now=level.time;if(q.now_ms<0||!cod1EntityReady||level.spawning||level.restarted||!ActorMapAvailable())return ActorGoalFailure(&q,error,size,"map lifetime");
    if(q.positional==2){
        if(ActorClockLease(&q.entity,&lease)){
            mapped=ActorMapFollowCapture(&lease,&owner);
            if(mapped<0)return ActorGoalFailure(&q,error,size,"follow controller or animation owner");
            if(mapped)return ActorMapSetDestination(input,&q,&lease,mapped,&owner,now,current,context,error,size);
        }
        return ActorSetEntityGoal(input,&q,now,error,size,current,context);
    }
    if(!nodes||!(q.positional?ActorGoalLease(&q.entity,&lease):ActorClockLease(&q.entity,&lease)))
        return ActorGoalFailure(&q,error,size,"actor lease or node host");
    if(q.positional){
        mapped=ActorMapPositionCapture(&lease,&owner);
        if(mapped<0)return ActorGoalFailure(&q,error,size,"position controller or animation owner");
        /* 74490 -> 739A0 also runs when the vector is self.origin.
         * Equal coordinates preserve the path but still replace a node
         * and its yaw. The mapped controller owns Think and 4E2D0 even
         * at rest. Only the separate Training host uses the old sweep. */
        if(mapped)return ActorMapSetDestination(input,&q,&lease,mapped,&owner,now,current,context,error,size);
        if(ActorGoalSetStationary(input,&q,&lease,now,current,context))return 1;
        if(ActorGoalBuffers(input,sizeof(*input),NULL,0,error,size))ActorGoalFailure(&q,error,size,"stationary position");
        return 0;
    }
    falling=!cod1Actors[lease.actorIndex].alive;
    old=cod1Actors[lease.actorIndex].goal;native=cod1Actors[lease.actorIndex].nativeData;sentient=cod1Sentients[lease.sentientIndex].defaults;
    if(old.assignment==UINT64_MAX)return ActorGoalFailure(&q,error,size,"assignment exhausted");
    previousGraph=cod1Actors[lease.actorIndex].goalGraphReceipt;
    initial=cod1Actors[lease.actorIndex].initialGoalAssignment;
    positionAssignment=cod1Actors[lease.actorIndex].positionAssignment;
    stationary=cod1Actors[lease.actorIndex].stationaryGoal;
    stationaryTick=cod1Actors[lease.actorIndex].stationaryGoalTick;
    placed=G_Cod1TrainingPlacedGoal(&q.entity,old.assignment+1,&q.node);
    if(placed.status<0||(falling&&placed.status))return ActorGoalFailure(&q,error,size,"placed goal");
    if(!placed.status){
        mapped=falling?ActorMapDeathNodeCapture(&lease,&owner):ActorMapNodeGoalCapture(&lease,&owner);
        if(mapped<0||(falling&&mapped!=2))return ActorGoalFailure(&q,error,size,"controller or animation owner");
        if(mapped&&q.now_ms!=now)return ActorGoalFailure(&q,error,size,"controller clock");
        if(mapped){
            const cod1SentientRecord_t*s=cod1Sentients+lease.sentientIndex;
            follow=s->rawGoal.entityGoal.epoch!=0;
            if((follow?!(leader=ActorFollowTarget(s)):s->followSerial!=0)||
               (s->rawGoal.node0040?!ActorClaimRead(&lease,now,&claim):s->claimGraph!=0)||
               !ActorGoalReadPosition(&lease,&prior,&enemy,follow))
                return ActorGoalFailure(&q,error,size,"sentient position or target");
            memcpy(&receiverBefore,s,sizeof(*s));
            if(follow)memcpy(&leaderBefore,leader,sizeof(*leader));
            node=G_Cod1NodeActorGoalSource(&q.node);
            /* A mapped order must also update the Sentient. A field
             * read alone cannot supply an Actor destination. */
            if(node.status!=1)return ActorGoalFailure(&q,error,size,"actor node source");
            if((follow||prior.node40)&&(!node.receipt||
               (follow&&node.receipt!=s->chainGraph)||(prior.node40&&node.receipt!=s->claimGraph)))
                return ActorGoalFailure(&q,error,size,"node and Sentient graph");
            if(previousGraph&&node.receipt!=previousGraph)return ActorGoalFailure(&q,error,size,"path graph changed");
        }
    }
    if(placed.status==1){
        if(!ActorGoalPosition(&lease,&prior))return ActorGoalFailure(&q,error,size,"placed position");
        applied=prior;
        if(!C1PostinitTargetApply(&applied,placed.position))return ActorGoalFailure(&q,error,size,"placed target");
    }
    cod1ActorGoalBusy=1;cod1ActorGoalCancelled=0;
    if(current(context)!=1||!nodes->validate(nodes->user,&q.node,q.now_ms,&alive,error,size,current,context)||alive!=1)goto done;
    failure="node origin";
    if(!nodes->read(nodes->user,&q.node,"origin",q.now_ms,&value,error,size,current,context)||value.kind!=GSC_NODE_VALUE_VECTOR)goto done;
    memset(&goal,0,sizeof(goal));goal.assigned=1;goal.node=q.node;goal.assignment=old.assignment+1;
    memcpy(goal.position,value.vector,sizeof(goal.position));goal.changed=!old.assigned||memcmp(old.position,goal.position,sizeof(goal.position))!=0;
    for(i=0;i<3;i++)if(!isfinite(goal.position[i]))goto done;
    failure="actor or request changed";
    if(current(context)!=1||cod1ActorGoalCancelled||level.time!=now||level.spawning||level.restarted||!ActorGoalBuffers(input,sizeof(*input),NULL,0,error,size)||memcmp(input,&q,sizeof(q))||
       !(falling?ActorClockLease(&q.entity,&after):ActorGoalLease(&q.entity,&after))||!ActorSameSenseOwner(&after,&lease)||
       previousGraph!=cod1Actors[lease.actorIndex].goalGraphReceipt||
       initial!=cod1Actors[lease.actorIndex].initialGoalAssignment||
       positionAssignment!=cod1Actors[lease.actorIndex].positionAssignment||
       stationary!=cod1Actors[lease.actorIndex].stationaryGoal||
       stationaryTick!=cod1Actors[lease.actorIndex].stationaryGoalTick||
       memcmp(&old,&cod1Actors[lease.actorIndex].goal,sizeof(old))||memcmp(&native,&cod1Actors[lease.actorIndex].nativeData,sizeof(native))||
       memcmp(&sentient,&cod1Sentients[lease.sentientIndex].defaults,sizeof(sentient)))goto done;
    /* Pure command commit. No movement completion, pose or initialized flag
     * is invented. The existing prefix has no active path to release. */
    failure="placed goal changed";
    last=G_Cod1TrainingPlacedGoal(&q.entity,old.assignment+1,&q.node);
    if(memcmp(&placed,&last,sizeof(placed)))goto done;
    applyPosition=placed.status==1;
    yaw=applyPosition?placed.yaw:-1.0f;
    if(!placed.status){
        failure="controller or animation owner changed";
        if((falling?ActorMapDeathNodeCapture(&lease,&verified):ActorMapNodeGoalCapture(&lease,&verified))!=mapped||
           memcmp(&owner,&verified,sizeof(owner)))goto done;
        if(mapped){
            failure="path node changed";
            currentNode=G_Cod1NodeActorGoalSource(&goal.node);
            if(memcmp(&node,&currentNode,sizeof(node))||memcmp(node.position,goal.position,12))goto done;
            applied=prior;
            failure="node target";
            if(!C1MappedPositionTargetApply(&applied,goal.position,mapped==2||(mapped==1&&!prior.path6f4),!!enemy.serial,
                                            follow,!!receiverBefore.claimGraph))goto done;
            /* 74471 follows the position call on changed and equal XYZ. */
            yaw=node.yaw;applyPosition=1;
        }
    }
    if(applyPosition){
        cod1ActorRecord_t *a=cod1Actors+lease.actorIndex;
        cod1SentientRecord_t *s=cod1Sentients+lease.sentientIndex;
        failure="sentient position or target changed";
        if(mapped&&(memcmp(&receiverBefore,s,sizeof(*s))||
           (follow&&(ActorFollowTarget(s)!=leader||memcmp(&leaderBefore,leader,sizeof(*leader))))||
           (prior.node40&&!ActorClaimRead(&lease,now,&claim))))goto done;
        if(!ActorGoalReadPosition(&lease,&check,mapped?&checkedEnemy:NULL,follow)||
           (mapped&&!ActorSameSenseOwner(&enemy,&checkedEnemy))||
           memcmp(&prior,&check,sizeof(prior)))goto done;
        if(prior.node40&&!applied.node40&&!ActorClaimChange(&lease,now,NULL))goto done;
        if(prior.node8&&!applied.node8)ActorGoalReleasePoint(s);
        memcpy(s->rawGoal.position,applied.goal,12);
        a->defaults.pathWords[(0x6f4-0x374)/4]=applied.path6f4;
        a->defaults.cell0774=applied.cell774;a->rawGoalCell07e4=applied.cell7e4;a->rawGoalCell078f=applied.cell78f;
    }
    cod1Sentients[lease.sentientIndex].defaults.cell0020=yaw;
    if(falling){
        /* 739A0 and 74471 have changed the Sentient position and yaw.
         * ENTER 6 still owns the original unrouted position record. */
        memcpy(cod1Actors[lease.actorIndex].goal.position,applied.goal,12);
        ok=1;goto done;
    }
    if(mapped&&applyPosition&&applied.node8){
        /* 74471 writes the node yaw even if 739A0 left a moving
         * leader intact. The next 73A80 still owns the position. */
        goal.changed=0;
        ActorGoalPublishPosition(cod1Actors+lease.actorIndex,cod1Sentients+lease.sentientIndex,
                                 mapped,node.receipt,0);
    }else{
        if(mapped==2&&applyPosition){
            cod1ActorRecord_t*a=cod1Actors+lease.actorIndex;
            if(applied.node40==prior.node40&&ActorMapRepeatTravelNode(a,&goal,&prior,node.receipt))
                a->mapPath.goal=goal.assignment;
            else if(!applied.node40&&!applied.path6f4&&ActorMapRepeatCustomNode(a,&goal,&prior,node.receipt))
                a->mapPath.goal=goal.assignment;
            else if(applied.node40==prior.node40&&ActorMapRepeatCoverGoal(a,&goal,&prior,node.receipt))
                goal.changed=1;
        }
        cod1Actors[lease.actorIndex].goalGraphReceipt=node.receipt;
        cod1Actors[lease.actorIndex].positionAssignment=0;
        cod1Actors[lease.actorIndex].positionRunSelection=0;
        /* A detached placed passenger can receive its first node in
         * the interval between a queued REPLACE 9 and its SELECT. */
        cod1Actors[lease.actorIndex].initialGoalAssignment=(mapped==3||mapped==4)&&applyPosition?goal.assignment:0;
        /* An Actor can play several scripted clips before receiving
         * its first node. Only a revalidated active record (mode 1)
         * can establish this selection. It is not an INIT order. */
        cod1Actors[lease.actorIndex].firstScriptedNodeSelection=
            mapped==1&&applyPosition&&!old.assignment&&!prior.path6f4&&!applied.path6f4&&
            !prior.node40&&!prior.node8&&cod1Actors[lease.actorIndex].scriptedController.currentSource==4?
            cod1Actors[lease.actorIndex].scriptedController.selectionSerial:0;
        cod1Actors[lease.actorIndex].stationaryGoal=0;
        cod1Actors[lease.actorIndex].goal=goal;
    }
    if(mapped==2&&applyPosition){
        cod1ActorRecord_t*a=cod1Actors+lease.actorIndex;
        if(!applied.path6f4)a->pathGraphReceipt=0;
        /* Multiple setgoalnode calls can arrive while a critical overlay
         * retains the same gait. Only the successful, contiguous chain of
         * writes can extend the owner of the retired path. */
        if(!applied.node8&&!applied.path6f4&&goal.changed&&a->mapPath.goal&&
           a->mapPath.goal<goal.assignment&&
           (old.assignment==a->mapPath.goal||old.assignment==a->mapPath.replacement))
            a->mapPath.replacement=goal.assignment;
        else a->mapPath.replacement=0;
        if(g_debugMove.integer)
            G_Printf("[map goal] owner=%u tick=%d node=%u goal=%llu changed=%d path=%d xyz=%.1f %.1f %.1f yaw=%.1f\n",
               q.entity.slot,now,q.node.index,goal.assignment,goal.changed,(int)(int16_t)applied.path6f4,
               goal.position[0],goal.position[1],goal.position[2],yaw);
    }
    if(g_debugMove.integer && g_entities[q.entity.slot].targetname &&
       !strcmp(g_entities[q.entity.slot].targetname,"runner")){
        unsigned step=G_Cod1RunnerStep(&q.entity,&goal.node);
        if(step)G_Printf("[runner course goal] owner=%u/%u tick=%d serial=%llu step=%u node=%u\n",
            q.entity.slot,q.entity.generation,now,(unsigned long long)goal.assignment,step,goal.node.index);
    }
    if(TrainingJumperExitNode(&q.entity,goal.assignment,&goal.node)){
        cod1Actors[lease.actorIndex].towerGoalTick=now;
        if(g_debugMove.integer)G_Printf("[tower goal assigned] owner=%u/%u host=%d logical=%d\n",
            q.entity.slot,q.entity.generation,now,q.now_ms);
    }
    {
        cod1ActorMotion_t *motion=&cod1Actors[lease.actorIndex].motion;
        if(old.assigned && motion->active && !motion->model && !motion->busy &&
           !cod1Actors[lease.actorIndex].turretMount.mounted && motion->arrived &&
           motion->assignment==old.assignment && motion->notified==old.assignment){
            ActorMotionAdoptGoal(motion,goal.assignment,0);
            if(g_debugMove.integer)G_Printf("[actor goal] owner=%u/%u tick=%d handoff=%llu->%llu\n",
                q.entity.slot,q.entity.generation,now,(unsigned long long)old.assignment,(unsigned long long)goal.assignment);
        }
    }
    ok=1;
done:
    cod1ActorGoalBusy=0;cod1ActorGoalCancelled=0;
    if(!ok&&ActorGoalBuffers(input,sizeof(*input),NULL,0,error,size))ActorGoalFailure(&q,error,size,failure);
    return ok;
}
/* GAME 4E2D0 tests 51EB0 each AI step. In the empty path, unclaimed
 * non-facing branch, every in-range step posts the real sentient goal.
 * There is no one-shot latch: scripts can re-register between steps. */
int G_Cod1TrainingStationaryGoals(int now,int (*current)(void*),
 int (*notify)(void*,const GscEntityRef*),void *context){
 int slot;
 if(!current || !notify || now!=level.time || !ActorMapAvailable())return 0;
 for(slot=MAX_CLIENTS;slot<level.num_entities;slot++){
  unsigned index;cod1ActorRecord_t *a;cod1ActorLease_t lease;C1PostinitPosition state;GscEntityRef ref;
  if(!cod1ActorByEntity[slot])continue;
  index=cod1ActorByEntity[slot]-1;if(index>=COD1_ACTOR_CAPACITY)return 0;
  a=cod1Actors+index;if(!a->stationaryGoal || a->stationaryGoalTick==now)continue;
  ref=a->owner;
  if(ref.slot!=(unsigned)slot || current(context)!=1 || !ActorGoalLease(&ref,&lease) ||
     lease.actorIndex!=index || a->stationaryGoalTick>now || a->goal.assigned ||
     a->motion.active || !ActorGoalPosition(&lease,&state) || (a->defaults.allocation.cell0120==5 && !a->defaults.allocation.cell0134) ||
     !g_entities[slot].r.linked || !isfinite(state.radius) || state.radius<0 ||
     (int16_t)state.path6f4 || state.cursor6fa)return 0;
  a->stationaryGoalTick=now;
  a->rawGoalCell078f=(unsigned char)C1TargetRange(state.position,state.goal,state.radius);
  if(a->rawGoalCell078f && notify(context,&ref)!=1)return 0;
 }
 return 1;
}
int G_Cod1ActorReadGoal(const GscEntityRef *input,cod1ActorGoalSnapshot_t *out,char *error,size_t size) {
    cod1ActorLease_t lease;
    if(!input||!out||!ActorGoalBuffers(input,sizeof(*input),out,sizeof(*out),error,size)||!ActorGoalLease(input,&lease))return 0;
    *out=cod1Actors[lease.actorIndex].goal;return 1;
}
const GscActorGoalHost *G_Cod1ActorGoalHost(void){static const GscActorGoalHost h={NULL,ActorGoalInvoke};return &h;}
