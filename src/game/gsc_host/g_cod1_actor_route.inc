#include "../g_cod1_navigation_route.h"

typedef struct {
    cod1ActorLease_t lease,target;
    C1SentientPosition endpoint;
    uint64_t pursuitGraph;
    cod1ActorRouteGraphInput_t input;
    uint64_t pathReceipt,nearestReceipt;
    uint32_t nearestIndex;
    unsigned char nearestValid,nearestFallback;
    int frame,previousTime;
    GscEntityRef parent;
    Cod1ActorSuppressionPlane planes[4];
    int (*current)(void*);
    void*context;
} Cod1ActorRoute;

static int ActorRouteParent(const GscEntityRef*ref,GscEntityRef*out) {
    const C1EntityLink*link=cod1EntityLinks+ref->slot;
    const gentity_t*entity=g_entities+ref->slot;

    if(entity->tagParent||entity->tagName||cod1EntityLinkBusy)
        return 0;
    memset(out,0,sizeof(*out));
    if(!link->owner.epoch)
        return !link->parent.epoch;
    if(!EntityLinkOwner(ref))
        return 0;
    if(link->parent.epoch&&(!G_Cod1EntitySameAllocation(&link->parent)||
        !EntityLinkSame(&cod1EntityLinkParents[link->parent.slot],&link->parent)))
        return 0;
    *out=link->parent;
    return 1;
}

/* A second lookup constructs a new value. The x86 layout has alignment
 * holes between the flags and origin, and after the last lease field.
 * Compare all named fields, keeping the exact bits of each coordinate. */
static int ActorSameEndpoint(const C1SentientPosition*a,const C1SentientPosition*b){
 return a->graph==b->graph&&a->slot==b->slot&&a->valid==b->valid&&a->fallback==b->fallback&&
  !memcmp(a->origin,b->origin,sizeof(a->origin));
}
static int ActorSameSenseOwner(const cod1ActorLease_t*a,const cod1ActorLease_t*b){
 return ActorRefEqual(&a->entity,&b->entity)&&a->serial==b->serial&&a->kind==b->kind&&
  a->actorIndex==b->actorIndex&&a->sentientIndex==b->sentientIndex;
}
static int ActorEnemyEndpoint(const cod1ActorLease_t*,C1SentientPosition*);
static int ActorRouteSourceCurrent(const Cod1ActorRoute*c) {
    const cod1ActorRecord_t*actor;
    const cod1SentientRecord_t*sentient;
    GscEntityRef parent;

    if(!ActorLeaseValid(&c->lease)||!cod1EntityReady||level.spawning||level.restarted||
       level.time!=c->input.request.now||level.previousTime!=c->previousTime||
       level.framenum!=c->frame)
        return 0;
    actor=cod1Actors+c->lease.actorIndex;
    sentient=cod1Sentients+c->lease.sentientIndex;
    if(c->pursuitGraph){
        C1SentientPosition now={0};
        const C1SentientPosition*p=&c->endpoint;
        if(!sentient->enemyKnown||!ActorRefEqual(&sentient->enemy,&c->target.entity)||
           actor->goalGraphReceipt!=c->pursuitGraph||!ActorEnemyEndpoint(&c->target,&now)||
           !ActorSameEndpoint(&now,p))return 0;
    }
    return actor->nativeDataInitialized&&actor->pathPlanning&&
        actor->defaults.cell0774==c->input.path.actor0774&&actor->pathGraphReceipt==c->pathReceipt&&
        sentient->defaults.team==(unsigned)c->input.request.team&&
        sentient->nearestGraphReceipt==c->nearestReceipt&&sentient->observation54==c->nearestIndex&&
        sentient->observation58==c->nearestValid&&sentient->observation59==c->nearestFallback&&
        !memcmp(actor->suppressionPlanes,c->planes,sizeof(c->planes))&&
        !memcmp(g_entities[c->lease.entity.slot].r.currentOrigin,c->input.request.origin,12)&&
        ActorRouteParent(&c->lease.entity,&parent)&&ActorRefEqual(&parent,&c->parent);
}

static int ActorRouteCurrent(void*context) {
    Cod1ActorRoute*c=context;
    return ActorRouteSourceCurrent(c)&&c->current(c->context)==1&&ActorRouteSourceCurrent(c);
}

static void ActorRouteQuery(cod1SpatialTraceQuery_t*query,const float*a,const float*b,
    const float*mins,const float*maxs) {
    memset(query,0,sizeof(*query));
    query->version=COD1_SPATIAL_VERSION;
    query->bytes=sizeof(*query);
    query->passEntity[0]=query->passEntity[1]=ENTITYNUM_NONE;
    query->contentsMask=UINT32_C(0x00820011);
    memcpy(query->start,a,12);
    memcpy(query->end,b,12);
    memcpy(query->mins,mins,12);
    memcpy(query->maxs,maxs,12);
}

static int ActorRouteSpatialFailure(const cod1SpatialTraceQuery_t*q,const char*kind,int status,int hit){
    G_Printf("[route query] kind=%s status=%d hit=%d mask=%x z=%.1f/%.1f from=(%.2f %.2f %.2f) to=(%.2f %.2f %.2f)\n",
        kind,status,hit,q->contentsMask,q->mins[2],q->maxs[2],
        q->start[0],q->start[1],q->start[2],q->end[0],q->end[1],q->end[2]);
    return 0;
}

static int ActorRouteSight(void*context,const float*a,const float*mins,const float*maxs,const float*b,
    unsigned pass,unsigned pass2,unsigned mask,int*blocked) {
    cod1SpatialTraceQuery_t query;
    int blockedCode,status;

    (void)context;
    if(pass!=2047||pass2!=2047||mask!=UINT32_C(0x00820011))
        return 0;
    ActorRouteQuery(&query,a,b,mins,maxs);
    status=trap_Cod1PathWorldSight(&query,&blockedCode);
    if(status!=COD1_SPATIAL_OK)
        return ActorRouteSpatialFailure(&query,"sight",status,-1);
    *blocked=blockedCode!=0;
    return 1;
}

/* 68540 tests the four physical rows, irrespective of expiry or path
 * projection. The producer owns removal. Avoid testing inactive payloads. */
static int ActorIsSuppressed(const cod1ActorRecord_t*a){
    unsigned i;
    for(i=0;i<4;i++)if(a->suppressionPlanes[i].since&&!a->suppressionPlanes[i].friendly)return 1;
    return 0;
}
static int ActorEnemyRef(const cod1SentientRecord_t*s,cod1ActorLease_t*enemy){
    if(!s->enemyKnown)return -1;
    if(!s->enemy.epoch)return s->enemy.slot||s->enemy.generation?-1:0;
    return SentientLeaseForEntity(&s->enemy,enemy)?1:-1;
}
static int ActorMapCoverFailure(GscSession*,uint64_t,const GscActorMethodRequest*,void*,
    const cod1ActorLease_t*,const cod1ActorLease_t*,int*);
static const char*ActorCantAttackFromCover(const cod1ActorRecord_t*a,
    const cod1SentientRecord_t*s,int*answer,GscSession*session,uint64_t id,
    const GscActorMethodRequest*q,void*context,const cod1ActorLease_t*lease){
    cod1ActorLease_t target;
    int active,planned,enemy;
    if(!a->turretMount.initialized || a->turretMount.serial!=a->serial)
        return "cover state stack unavailable";
    active=a->turretMount.currentStack[0];
    planned=a->critical.stack[0];
    *answer=0;
    if(active!=1 && planned!=1){
        G_Printf("^3WARNING: cantAttackFromCover called outside cover behavior\n");
        return NULL;
    }
    /* 58E10 uses the base entries, not the current tops. A transition in
     * only one stack does not perform a search, even with an occupied node. */
    if(active!=1 || planned!=1)return NULL;
    if(!a->turretMount.claimedNode40Known ||
       !!a->turretMount.claimedNode40!=!!s->rawGoal.node0040)
        return "inconsistent Sentient cover claim";
    if(!s->rawGoal.node0040)return NULL;
    enemy=ActorEnemyRef(s,&target);
    if(enemy<0)return "cover enemy ownership unavailable";
    if(!enemy)return NULL;
    return ActorMapCoverFailure(session,id,q,context,lease,&target,answer)?
        NULL:"cover search lost its claim, route or current method";
}
typedef struct {
    C1EnemyNodeQuery query;
    cod1ActorLease_t lease[2];
} ActorEnemyPair;
static const ActorEnemyPair*actorEnemyPair;
static int ActorEnemyEndpoint(const cod1ActorLease_t*l,C1SentientPosition*point){
    const cod1SentientRecord_t*s;
    const gentity_t*e;
    if(!ActorLeaseValid(l))return 0;
    e=g_entities+l->entity.slot;
    s=cod1Sentients+l->sentientIndex;
    if(l->kind==COD1_ACTOR_LEASE_PLAYER){
        if(!level.clients || l->entity.slot>=MAX_CLIENTS || e->client!=level.clients+l->entity.slot ||
           e->client->pers.connected!=CON_CONNECTED)return 0;
    }else if(e->client || l->actorIndex>=COD1_ACTOR_CAPACITY ||
             !cod1Actors[l->actorIndex].nativeDataInitialized || cod1Actors[l->actorIndex].pathPlanning)
        return 0;
    if(s->observation54>2048 || s->observation58>1 || s->observation59>1)return 0;
    point->graph=s->nearestGraphReceipt;
    point->slot=s->observation54;
    point->valid=s->observation58;
    point->fallback=s->observation59;
    memcpy(point->origin,e->r.currentOrigin,12);
    return 1;
}
int G_Cod1ActorEnemyNodeCurrent(const C1EnemyNodeQuery*q){
    const ActorEnemyPair*c=actorEnemyPair;
    const cod1SentientRecord_t*s;
    unsigned i;
    if(!c || q!=&c->query || q->request->method!=GSC_ACTOR_CAN_ATTACK_ENEMY_NODE ||
       !G_Cod1GameSentientCurrent(q->session,q->id,q->request,q->context,0))return 0;
    for(i=0;i<2;i++){
        C1SentientPosition now={0};
        const C1SentientPosition*before=q->point+i;
        if(!ActorEnemyEndpoint(c->lease+i,&now) || !ActorSameEndpoint(&now,before))return 0;
    }
    s=cod1Sentients+c->lease[0].sentientIndex;
    return s->enemyKnown && ActorRefEqual(&s->enemy,&c->lease[1].entity);
}
int G_Cod1ActorEnemyNodeSight(const C1EnemyNodeQuery*q,const float*a,const float*mins,const float*maxs,
    const float*b,unsigned pass,unsigned pass2,unsigned mask,int*blocked){
    return actorEnemyPair && q==&actorEnemyPair->query &&
        ActorRouteSight(NULL,a,mins,maxs,b,pass,pass2,mask,blocked);
}
static const char*ActorCanAttackEnemyNode(ActorEnemyPair*c,int*answer){
    const cod1SentientRecord_t*s=cod1Sentients+c->lease[0].sentientIndex;
    C1EnemyNodeResult result;
    unsigned i;
    int current,enemy=ActorEnemyRef(s,&c->lease[1]);
    if(enemy<0)return "enemy Sentient unavailable";
    if(!enemy){*answer=0;return NULL;}
    c->query.same=c->lease[0].sentientIndex==c->lease[1].sentientIndex;
    if(actorEnemyPair || !ActorEnemyEndpoint(c->lease,c->query.point) ||
       !ActorEnemyEndpoint(c->lease+1,c->query.point+1))return "enemy node inputs unavailable";
    actorEnemyPair=c;
    result=G_Cod1NodeEnemyPair(&c->query);
    current=result.receipt && G_Cod1ActorEnemyNodeCurrent(&c->query);
    actorEnemyPair=NULL;
    if(!current)return "enemy node graph or allocation expired";
    /* No callback between validating the pair and publishing both. Preserve
     * original hit/no-candidate distinctions and 54,59,58 store order. */
    for(i=0;i<2;i++)if(result.refresh[i]){
        cod1SentientRecord_t*owner=cod1Sentients+c->lease[i].sentientIndex;
        owner->nearestGraphReceipt=result.receipt;
        if(result.replace[i])owner->observation54=result.slot[i];
        owner->observation59=result.fallback[i];
        owner->observation58=1;
    }
    *answer=result.visible;
    return NULL;
}
const char*G_Cod1ActorCover(GscSession*s,uint64_t id,const GscActorMethodRequest*q,
    void*context,int*answer){
    ActorEnemyPair c={0};
    cod1ActorLease_t*lease=c.lease;
    const cod1ActorRecord_t*a;
    if(!answer || !q || q->method<GSC_ACTOR_CANT_ATTACK_FROM_COVER ||
       q->method>GSC_ACTOR_CAN_ATTACK_ENEMY_NODE ||
       !G_Cod1GameSentientTake(s,id,q,context) || !SentientLeaseForEntity(&q->entity,lease) ||
       lease->kind!=COD1_ACTOR_LEASE_ACTOR || lease->actorIndex>=COD1_ACTOR_CAPACITY ||
       !G_Cod1GameSentientCurrent(s,id,q,context,1) || !ActorLeaseValid(lease))
        return "cover method requires a current Actor";
    a=cod1Actors+lease->actorIndex;
    if(!a->nativeDataInitialized || g_entities[lease->entity.slot].client)
        return "cover method requires a constructed Actor";
    if(q->method==GSC_ACTOR_IS_SUPPRESSED){*answer=ActorIsSuppressed(a);return NULL;}
    if(q->method==GSC_ACTOR_CANT_ATTACK_FROM_COVER)
        return ActorCantAttackFromCover(a,cod1Sentients+lease->sentientIndex,answer,s,id,q,context,lease);
    c.query.session=s;c.query.id=id;c.query.request=q;c.query.context=context;
    return ActorCanAttackEnemyNode(&c,answer);
}
static int ActorRouteTrace(void*context,int capsule,const float*a,const float*b,
    const float*mins,const float*maxs,int pass,uint32_t mask,c1mmp14Trace_t*out) {
    cod1SpatialTraceQuery_t query;
    trace_t trace;
    int status;

    (void)context;
    if(capsule!=1||pass!=2047||mask!=UINT32_C(0x00820011))
        return 0;
    ActorRouteQuery(&query,a,b,mins,maxs);
    status=trap_Cod1SpatialCapsuleTrace(&query,&trace);
    if(status!=COD1_SPATIAL_OK)
        return ActorRouteSpatialFailure(&query,"capsule",status,-1);
    if((trace.allsolid||trace.fraction<1)&&trace.entityNum<ENTITYNUM_WORLD){
        GscEntityRef hit;
        cod1ActorPathView_t other;
        if(trace.entityNum<MAX_CLIENTS||!G_Cod1EntityCapture(g_entities+trace.entityNum,&hit)||
           G_Cod1ActorPathRead(&hit,&other))
            return ActorRouteSpatialFailure(&query,"entity",status,trace.entityNum);
    }
    memset(out,0,sizeof(*out));
    out->world=trace.entityNum==ENTITYNUM_WORLD;
    out->fraction=trace.fraction;
    out->allsolid=trace.allsolid;
    out->startsolid=trace.startsolid;
    memcpy(out->end,trace.endpos,12);
    memcpy(out->normal,trace.plane.normal,12);
    return 1;
}

/* 52050 asks whether a new formation point can be reached. The real path
 * belongs to the movement turn, including while a retry is waiting. Pin
 * the actor and both Sentients across the reads and discard the trial. */
typedef struct {
 cod1ActorLease_t owner,leader;
 int now,previous,frame,goalBusy,dying;
 unsigned previousDestination;
 const C1FollowGoalPlan*plan;
 const cod1FollowRequest_t*query;
 const cod1ActorRouteGraphInput_t*in;
} C1FollowProbe;
static int ActorFollowProbeOwners(const C1FollowProbe*c){
 const cod1ActorLease_t*l=&c->owner;
 const cod1ActorRecord_t*a=cod1Actors+l->actorIndex;
 const cod1SentientRecord_t*s=cod1Sentients+l->sentientIndex;
 const cod1SentientRecord_t*t=cod1Sentients+c->leader.sentientIndex;
 const cod1FollowRequest_t*q=c->query;
 return c->now==level.time&&c->frame==level.framenum&&c->previous==level.previousTime&&
  !level.spawning&&!level.restarted&&cod1EntityReady&&!cod1ActorGoalCancelled&&
  c->goalBusy==!!cod1ActorGoalBusy&&ActorLeaseValid(l)&&ActorLeaseValid(&c->leader)&&
  (c->dying?(!a->alive&&c->plan->replacing&&a->critical.stack[0]==6):a->alive)&&
  a->nativeDataInitialized&&!a->pathPlanning&&
  s->nearestGraphReceipt==q->graph&&s->observation54==(unsigned)c->in->path.nearestNode+1&&
  s->rawGoal.node004c==c->previousDestination&&s->defaults.team==(unsigned)c->in->request.team&&
  a->defaults.allocation.followmin==q->minimum&&a->defaults.allocation.followmax==q->maximum&&
  t->chainGraph==q->graph&&t->node0044==q->anchor&&
  !memcmp(q->origin,g_entities[l->entity.slot].r.currentOrigin,12)&&
  !memcmp(q->target,g_entities[c->leader.entity.slot].r.currentOrigin,12);
}
static int ActorFollowProbeCurrent(void*ctx){
 const C1FollowProbe*c=ctx;
 return ActorFollowProbeOwners(c)&&c->plan->current(c->plan->context)==1&&ActorFollowProbeOwners(c);
}
static int ActorProbeFollowPath(const cod1ActorRecord_t*actor,const cod1SentientRecord_t*self,
 const cod1SentientRecord_t*target,const cod1FollowRequest_t*q,C1FollowGoalPlan*plan){
 C1FollowProbe c={0};
 cod1ActorRouteGraphInput_t in={0};
 cod1ActorRouteGraphServices_t services={ActorRouteSight,ActorRouteTrace,ActorFollowProbeCurrent,&c};
 cod1FollowRouteResult_t outcome;
 cod1ActorGoalSnapshot_t previous;
 uint64_t goalGraph=actor->goalGraphReceipt,pathGraph=actor->pathGraphReceipt;
 uint32_t previousCounts=actor->defaults.pathWords[(0x6f4-0x374)/4];
 Cod1ObservationTarget binding;
 uint32_t observation[5];
 cod1FollowResult_t*v=&plan->result;
 /* No callbacks on the common path. Only a proposed change needs
  * a trial and a snapshot of the other occupied formation points. */
 cod1SentientRecord_t members[COD1_SENTIENT_CAPACITY];
 if(!plan->current||!self->observation54||self->observation54>2048||
    !ActorPerceptionMemberLease(self,&c.owner)||c.owner.kind!=COD1_ACTOR_LEASE_ACTOR||
    actor!=cod1Actors+c.owner.actorIndex||!ActorPerceptionMemberLease(target,&c.leader)||
    (C1PFShort((const unsigned char*)actor->defaults.pathWords,0x380)>0&&actor->pathGraphReceipt!=q->graph))return 0;
 c.now=q->now;c.previous=level.previousTime;c.frame=level.framenum;c.goalBusy=!!cod1ActorGoalBusy;
 /* The mapped replacement already pinned the pending SET 6. A cached
  * node still needs the formation probe before the goal can commit.
  * Do not change lifetime during the trial or admit automatic refresh. */
 c.dying=!actor->alive;
 c.plan=plan;c.query=q;c.in=&in;c.previousDestination=self->rawGoal.node004c;
 memcpy(in.path.words,actor->defaults.pathWords,sizeof(in.path.words));
 /* A replacement starts the reachability trial with the counts already
  * cleared. The live path still belongs to the old order until commit. */
 if(plan->replacing)memset(in.path.words+0x380,0,4);
 in.path.nearestNode=(int)self->observation54-1;in.graphReceipt=q->graph;
 in.request.now=q->now;in.request.team=(int)self->defaults.team;
 memcpy(in.request.origin,q->origin,12);memcpy(in.request.goal,v->position,12);
 memcpy(members,cod1Sentients,sizeof(members));
 memcpy(&previous,&actor->goal,sizeof(previous));
 memcpy(&binding,actor->observationTargets+c.leader.sentientIndex,sizeof(binding));
 memcpy(observation,actor->observations.row[c.leader.sentientIndex].word,sizeof(observation));
 if(!ActorFollowProbeOwners(&c))return 0;
 outcome=G_Cod1NodeGraphFollowRoute(q->epoch,v->destination,q->previous,&in,&services);
 if(plan->replacing)memcpy(in.path.words+0x380,&previousCounts,4);
 if(!outcome.verified||!ActorFollowProbeOwners(&c)||
    actor->motion.busy||actor->pathGraphReceipt!=pathGraph||actor->goalGraphReceipt!=goalGraph||
    memcmp(&previous,&actor->goal,sizeof(previous))||
    memcmp(&binding,actor->observationTargets+c.leader.sentientIndex,sizeof(binding))||
    memcmp(observation,actor->observations.row[c.leader.sentientIndex].word,sizeof(observation))||
    memcmp(actor->defaults.pathWords,in.path.words,sizeof(in.path.words))||
    memcmp(members,cod1Sentients,sizeof(members)))return 0;
 if(!outcome.reachable){
  v->destination=q->previous;v->kept=!!q->previous;v->radius=v->square=0;
  memcpy(v->position,q->previous?outcome.previous:self->rawGoal.position,12);
 }
 return 1;
}

static int ActorRoutePublishBody(GscSession*session,uint64_t id,const cod1ActorRouteRequest_t*request,
    const cod1ActorLease_t*target,const C1PSRegion*region,
    int(*current)(void*),void*context,C1PNActorRouteResult*out) {
    Cod1ActorRoute call={0};
    cod1ActorPathView_t body;
    cod1ActorRouteRequest_t value;
    cod1ActorRouteGraphServices_t services={ActorRouteSight,ActorRouteTrace,ActorRouteCurrent,&call};
    cod1ActorRouteGraphPlan_t plan;
    cod1ActorRecord_t*actor;
    cod1SentientRecord_t*sentient;
    int ok=0;

    memcpy(&value,request,sizeof(value));
    if(value.time!=level.time||!G_Cod1ActorPathRead(&value.actor,&body)||
       !ActorRouteParent(&value.actor,&call.parent))
        return 0;
    call.lease=body.lease;
    actor=cod1Actors+call.lease.actorIndex;
    sentient=cod1Sentients+call.lease.sentientIndex;
    if(actor->pathPlanning||sentient->observation54>2048)
        return 0;
    if(target){
        C1PNActorRouteRequest*r=&call.input.request;
        if(!actor->goalGraphReceipt||value.nodeSlot||!sentient->enemyKnown||
           target->sentientIndex==call.lease.sentientIndex||!ActorRefEqual(&sentient->enemy,&target->entity)||
           !ActorEnemyEndpoint(target,&call.endpoint)||memcmp(value.goal,call.endpoint.origin,12))return 0;
        call.target=*target;
        call.pursuitGraph=actor->goalGraphReceipt;
        /* A linked passenger still observes the current enemy. The
         * parent controls movement, so request the native linked clear
         * and keep both identities pinned across its graph callbacks. */
        r->pursue=!call.parent.epoch&&!region;
        r->targetNode=-1;
        if(!call.parent.epoch&&region){
            r->regionSearch=1;
            r->region=*region;
        }else if(!call.parent.epoch&&call.endpoint.graph==call.pursuitGraph){
            r->targetNode=(int)call.endpoint.slot-1;
            r->targetValid=call.endpoint.valid;
            r->targetFallback=call.endpoint.fallback;
        }
    }
    call.current=current;
    call.context=context;
    call.frame=level.framenum;
    call.previousTime=level.previousTime;
    call.pathReceipt=actor->pathGraphReceipt;
    call.nearestReceipt=sentient->nearestGraphReceipt;
    call.nearestIndex=sentient->observation54;
    call.nearestValid=sentient->observation58;
    call.nearestFallback=sentient->observation59;
    memcpy(call.planes,actor->suppressionPlanes,sizeof(call.planes));
    call.input.request.now=value.time;
    call.input.request.nodeSlot=value.nodeSlot;
    call.input.request.allowTraverse=value.allowTraverse;
    call.input.request.moveAllowanceSquared=value.moveAllowanceSquared;
    call.input.request.team=(int)sentient->defaults.team;
    call.input.request.tagLinked=call.parent.epoch!=0;
    memcpy(call.input.request.origin,g_entities[value.actor.slot].r.currentOrigin,12);
    memcpy(call.input.request.goal,value.goal,12);
    memcpy(call.input.path.words,actor->defaults.pathWords,sizeof(call.input.path.words));
    call.input.path.actor0774=actor->defaults.cell0774;
    call.input.graphReceipt=C1PFShort(call.input.path.words,0x380)>0?call.pathReceipt:call.nearestReceipt;
    call.input.path.nearestNode=-1;
    if(call.input.graphReceipt&&call.input.graphReceipt==call.nearestReceipt){
        call.input.path.nearestNode=(int)call.nearestIndex-1;
        call.input.path.nearestValid=call.nearestValid;
        call.input.path.nearestFallback=call.nearestFallback;
    }
    for(unsigned i=0;i<4;i++){
        const Cod1ActorSuppressionPlane*plane=call.planes+i;
        unsigned n=call.input.request.planeCount;
        if(!plane->since)
            continue;
        memcpy(call.input.request.normals[n],plane->normal,8);
        call.input.request.limits[n]=plane->limit;
        ++call.input.request.planeCount;
    }
    actor->pathPlanning=1;
    if(!G_Cod1NodeGraphPlanActorPath(session,id,&call.input,&services,&plan)||
       (target&&plan.graphReceipt!=call.pursuitGraph)||
       !ActorRouteSourceCurrent(&call)||memcmp(request,&value,sizeof(value))||
       memcmp(actor->defaults.pathWords,call.input.path.words,sizeof(call.input.path.words)))
        goto done;

    /* After the last graph/world fence this commit has no callbacks. A retained
     * path changes neither owner. A nearest query writes only Sentient's cell. */
    if(plan.result.action!=C1PN_ACTOR_ROUTE_RETAINED){
        memcpy(actor->defaults.pathWords,plan.path.words,sizeof(plan.path.words));
        actor->defaults.cell0774=plan.path.actor0774;
        actor->pathGraphReceipt=C1PFShort(plan.path.words,0x380)>0?plan.graphReceipt:0;
    }
    if(!region&&plan.result.startQueries){
        sentient->nearestGraphReceipt=plan.graphReceipt;
        sentient->observation54=(uint32_t)(plan.path.nearestNode+1);
        sentient->observation58=(unsigned char)plan.path.nearestValid;
        sentient->observation59=(unsigned char)plan.path.nearestFallback;
    }
    if(target&&!region&&plan.result.goalQueries){
        cod1SentientRecord_t*other=cod1Sentients+call.target.sentientIndex;
        other->nearestGraphReceipt=plan.graphReceipt;
        other->observation54=(uint32_t)(plan.result.targetNode+1);
        other->observation58=(unsigned char)plan.result.targetValid;
        other->observation59=(unsigned char)plan.result.targetFallback;
    }
    *out=plan.result;
    ok=1;
done:
    if(ActorLeaseValid(&call.lease))
        actor->pathPlanning=0;
    return ok;
}
static int ActorRoutePublish(GscSession*session,uint64_t id,const cod1ActorRouteRequest_t*request,
    const cod1ActorLease_t*target,const C1PSRegion*region,
    int(*current)(void*),void*context,C1PNActorRouteResult*out) {
    if(!request||!current||!out||!ActorGoalBuffers(request,sizeof(*request),out,sizeof(*out),NULL,0))
        return 0;
    return ActorRoutePublishBody(session,id,request,target,region,current,context,out);
}
/* Ordinary map movement owns a point request and uses only the commit
 * status. Neither buffer is supplied by the caller. Keep the same graph
 * transaction, owner callbacks, input comparisons and path publication. */
static int ActorRoutePublishValue(GscSession*session,uint64_t id,cod1ActorRouteRequest_t request,
    int(*current)(void*),void*context) {
    C1PNActorRouteResult result;
    return current&&ActorRoutePublishBody(session,id,&request,NULL,NULL,current,context,&result);
}
/* Called immediately after an ordinary point query commits with no
 * waypoints. The planner guard compared the actor while it was busy.
 * Mirror only the fields published by that commit before another
 * owner check. Preserve all unrelated bytes, even on a combat return. */
static int ActorRouteEmptyResult(cod1ActorRecord_t*prior,cod1SentientRecord_t*member,
    const cod1ActorRecord_t*actor,const cod1SentientRecord_t*sentient){
    if(prior->pathPlanning!=1||actor->pathPlanning||actor->pathGraphReceipt||
       C1PFWord((const unsigned char*)actor->defaults.pathWords,0x380)||
       !prior->serial||prior->serial!=actor->serial||!ActorRefEqual(&prior->owner,&actor->owner)||
       prior->sentientIndex!=actor->sentientIndex||prior->goalGraphReceipt!=actor->goalGraphReceipt||
       member->serial!=sentient->serial||member->actorIndex!=sentient->actorIndex||
       !ActorRefEqual(&member->owner,&sentient->owner))return 0;
    prior->pathPlanning=0;
    prior->pathGraphReceipt=0;
    memcpy(prior->defaults.pathWords,actor->defaults.pathWords,sizeof(prior->defaults.pathWords));
    prior->defaults.cell0774=actor->defaults.cell0774;
    member->nearestGraphReceipt=sentient->nearestGraphReceipt;
    member->observation54=sentient->observation54;
    member->observation58=sentient->observation58;
    member->observation59=sentient->observation59;
    return 1;
}
int G_Cod1ActorRoutePublish(GscSession*session,uint64_t id,const cod1ActorRouteRequest_t*request,
    int(*current)(void*),void*context,C1PNActorRouteResult*out) {
    return ActorRoutePublish(session,id,request,NULL,NULL,current,context,out);
}
