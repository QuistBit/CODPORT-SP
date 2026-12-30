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
static const char*ActorCantAttackFromCover(const cod1ActorRecord_t*a,
    const cod1SentientRecord_t*s,int*answer){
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
    /* 51B70, 586D0 and the follow-up state controller require live claim
     * and link owners. Neither goal004c nor a script node grants a claim. */
    return "occupied cover needs the native claim and replacement controller";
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
        if(!ActorEnemyEndpoint(c->lease+i,&now) || now.graph!=before->graph ||
           now.slot!=before->slot || now.valid!=before->valid || now.fallback!=before->fallback ||
           memcmp(now.origin,before->origin,12))return 0;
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
        return ActorCantAttackFromCover(a,cod1Sentients+lease->sentientIndex,answer);
    c.query.session=s;c.query.id=id;c.query.request=q;c.query.context=context;
    return ActorCanAttackEnemyNode(&c,answer);
}
