extern uint64_t G_Cod1MapSightLife(const GscEntityRef*,uint64_t);
static void M65Publish(const cod1ActorLease_t*k){
    unsigned i=k->sentientIndex;
    if(m65.stop)return;
    if(!m65.pending||m60Birth.failed||i>=36||k->entity.slot>=MAX_GENTITIES||
       !ActorRefEqual(&k->entity,&m65.ref)||k->actorIndex!=m65.ai||
       !k->serial||m65.born[i].end||m65.births+1!=m60Birth.count||
       memcmp(k,m60Birth.bySentient+i,sizeof(*k))||!ActorLeaseValid(k)){M65Fail(5);return;}
    m65.born[i].start=m65.start;m65.born[i].end=M65Tick();
    m65.born[i].lease=*k;
    ++m65.births;m65.pending=0;
    if(k->kind==COD1_ACTOR_LEASE_PLAYER){++m65.players;m65.playerSerial=k->serial;}
    else ++m65.actors;
}
/* site 1/2 main Pmove, 3/4 ClientImpacts, 5 unique pair, 6 eligible trigger,
 * 7..10 actual calls, 11 spectator. All numbers count observed sites only. */
void M65Player(unsigned site,gentity_t*e,int slot,unsigned flags){
    const cod1ActorLease_t*l;
    unsigned i;
    uint64_t life;
    if(e!=g_entities||!m60Birth.epoch||m65.stop)return;
    M65Tick();
    if(m65.pending||m60Birth.failed||m60Birth.epoch!=cod1EntityEpoch)M65Fail(6);
    if(site>=1&&site<=4){
        if(m65.phase+1!=site)M65Fail(16);
        m65.phase=site==4?0:site;
    }else if((site==5||site==7||site==8)&&m65.phase!=3)M65Fail(16);
    if(site==1)++m65.pm;
    else if(site==2)++m65.returned;
    else if(site==3)++m65.impact;
    else if(site==5)++m65.unique;
    else if(site==6)++m65.trigger;
    else if(site>=7&&site<=10)++m65.callbacks;
    else if(site!=4)M65Fail(7);
    i=cod1SentientByEntity[0];
    if(!i||i>36){M65Fail(8);return;}
    l=&m65.born[i-1].lease;
    if(!l->serial||l->serial!=m65.playerSerial||l->entity.slot||
       l->kind!=COD1_ACTOR_LEASE_PLAYER||!ActorLeaseValid(l)){M65Fail(9);return;}
    life=G_Cod1MapSightLife(&l->entity,l->serial);
    if(!life){++m65.early;if(m65.completed)M65Fail(10);}
    else if(m65.completed&&m65.completed!=life)M65Fail(10);
    else m65.completed=life;
    if(site!=5&&site!=6)return;
    if(slot<=0||slot>=MAX_GENTITIES){M65Fail(11);return;}
    i=cod1SentientByEntity[slot];
    if(!i&&!cod1ActorByEntity[slot])return;
    if(!i||i>36){M65Fail(12);return;}
    l=&m65.born[i-1].lease;
    if(!l->serial||l->entity.slot!=(unsigned)slot||l->kind!=COD1_ACTOR_LEASE_ACTOR||
       !ActorLeaseValid(l)){M65Fail(13);return;}
    if(!m65.first++){
        m65.firstAt=m65.order;m65.firstSlot=slot;m65.firstSerial=l->serial;
        m65.firstGen=l->entity.generation;m65.firstKind=site;
        m65.firstFlags=flags|(life?8u:0u);
    }
}
void M65Report(unsigned slot,int frame,int now){
    unsigned i;
    if(m65.stop||!m60Birth.epoch)return;
    m65.stop=1;
    if(m65.phase||m65.pending||m60Birth.failed||m60Birth.epoch!=cod1EntityEpoch||
       m65.births!=m60Birth.count||m65.players!=1||m65.pm!=m65.returned||
       m65.pm!=m65.impact||slot>=MAX_GENTITIES||!cod1ActorByEntity[slot])M65Fail(14);
    for(i=0;i<36;i++){
        const cod1ActorLease_t*l=&m65.born[i].lease;
        if(l->serial!=m60Birth.bySentient[i].serial||
           (l->serial&&(l->entity.slot>=MAX_GENTITIES||!ActorLeaseValid(l))))M65Fail(15);
    }
    G_Printf("[M65] f=%d now=%d slot=%u epoch=%llu issue=%u order=%u actor=%u player=%u retire=%u during=%u pm=%u returned=%u impact=%u unique=%u trigger=%u callback=%u noCompletion=%u pairs=%u first=%u,%u,%u,%u,%llu,%u history=unknown grant=0\n",
        frame,now,slot,(unsigned long long)m60Birth.epoch,m65.err,m65.order,m65.actors,m65.players,
        m65.retired,m65.rollback,m65.pm,m65.returned,m65.impact,m65.unique,m65.trigger,
        m65.callbacks,m65.early,m65.first,m65.firstAt,m65.firstKind,m65.firstSlot,
        m65.firstGen,(unsigned long long)m65.firstSerial,m65.firstFlags);
}
