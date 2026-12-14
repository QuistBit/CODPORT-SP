/* 32280 writes +44 for every accepted command. It does not set +4C,
 * update a radius or abandon a claim on a client. Physical references
 * use index + 1 and belong to this exact published graph, never a pointer. */
void G_Cod1SentientGraphReleased(uint64_t receipt){
    unsigned i;
    if(!G_Cod1NodeRetiringChain(receipt))return;
    for(i=0;i<COD1_SENTIENT_CAPACITY;i++){
        cod1SentientRecord_t*s=cod1Sentients+i;
        if(s->chainGraph!=receipt)continue;
        s->chainGraph=0;s->node0044=0;
        if(s->kind==COD1_ACTOR_LEASE_ACTOR)s->rawGoal.node004c=0;
    }
}
static const char*SentientChainWrite(const cod1ActorLease_t*lease,C1SentientNode node,int method){
    cod1SentientRecord_t*s;
    const gentity_t*e;
    float radius=0,square=0;
    int destination;
    if(!node.receipt || !node.slot || node.slot>2048 || !ActorLeaseValid(lease))
        return "friendly chain has no current Sentient or node";
    s=cod1Sentients+lease->sentientIndex;
    e=g_entities+lease->entity.slot;
    if((s->chainGraph && s->chainGraph!=node.receipt) ||
       (!!s->chainGraph!=!!s->node0044))return "friendly chain belongs to a different graph";
    if(lease->kind==COD1_ACTOR_LEASE_PLAYER){
        if(!level.clients || lease->entity.slot>=MAX_CLIENTS ||
           e->client!=level.clients+lease->entity.slot || e->client->pers.connected!=CON_CONNECTED)
            return "friendly chain lost its client";
    }else if(e->client || lease->actorIndex>=COD1_ACTOR_CAPACITY ||
             !cod1Actors[lease->actorIndex].nativeDataInitialized)
        return "friendly chain requires a constructed Sentient";
    destination=method && !e->client;
    if(destination){
        /* No producer currently binds a live 40 claim to the graph's
         * neighbor counters. Refuse before either store if one appears. */
        if(s->rawGoal.node0040 || (s->rawGoal.node004c && !s->chainGraph))
            return "friendly chain requires a bound node claim";
        if(node.radius!=0){
            radius=node.radius<4.0f?4.0f:node.radius;
            square=radius*radius;
            if(!isfinite(radius) || !isfinite(square))return "friendly chain radius unavailable";
        }
    }
    s->chainGraph=node.receipt;
    s->node0044=node.slot;
    if(destination){
        if(s->rawGoal.node004c!=node.slot)s->rawGoal.node004c=node.slot;
        if(radius!=0){s->defaults.goalradius=radius;s->defaults.goalradiusSquared=square;}
    }
    return NULL;
}
const char*G_Cod1SentientSetFriendlyChain(GscSession*session,uint64_t id,
    const GscActorMethodRequest*q,void*context){
    cod1ActorLease_t lease;
    C1SentientNode node;
    const cod1SentientRecord_t*s;
    gclient_t*client;
    uint64_t graph;
    uint32_t node40,node44,node4c,radius,square;
    if(!G_Cod1GameChainTake(session,id,q,context) || !SentientLeaseForEntity(&q->entity,&lease))
        return "SetFriendlyChain requires a current Sentient";
    client=g_entities[lease.entity.slot].client;
    s=cod1Sentients+lease.sentientIndex;
    graph=s->chainGraph;
    node40=s->rawGoal.node0040;node44=s->node0044;node4c=s->rawGoal.node004c;
    radius=ActorFloatBits(s->defaults.goalradius);square=ActorFloatBits(s->defaults.goalradiusSquared);
    node=G_Cod1NodeResolveChain(session,id,q,context);
    if(!node.receipt || !G_Cod1GameChainCurrent(session,id,q,context,0) ||
       !ActorLeaseValid(&lease) || client!=g_entities[lease.entity.slot].client ||
       graph!=s->chainGraph || node40!=s->rawGoal.node0040 || node44!=s->node0044 ||
       node4c!=s->rawGoal.node004c || radius!=ActorFloatBits(s->defaults.goalradius) ||
       square!=ActorFloatBits(s->defaults.goalradiusSquared))
        return "SetFriendlyChain requires a current published chain node";
    return SentientChainWrite(&lease,node,1);
}
