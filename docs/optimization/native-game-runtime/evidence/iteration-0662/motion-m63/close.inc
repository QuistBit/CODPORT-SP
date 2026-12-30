/* Independent reverse-index closure. No pending slot may hide in an unused
 * Entity or a negative activation. Only read within M60Roster's current epoch. */
static int M63Close(const cod1ActorLease_t*self,const cod1ActorLease_t*player,
                    const cod1ActorPoolSnapshot_t*p,M60Result*r){
    unsigned i,k,actors=0,people=0,sources=0;
    uint32_t mask=0,reverse=0;
    if(self->sentientIndex>=36||player->sentientIndex>=36||
       player->kind!=COD1_ACTOR_LEASE_PLAYER||player->actorIndex!=COD1_ACTOR_NO_INDEX||
       player->entity.slot||memcmp(&r->row[player->sentientIndex].lease,player,sizeof(*player)))return 23;
    for(k=0;k<MAX_GENTITIES;k++){
        unsigned si=cod1SentientByEntity[k],ai=cod1ActorByEntity[k];
        const cod1ActorLease_t*l;
        if(!si&&!ai)continue;
        r->index=k+1;
        if(!si||si>36||ai>32)return 24;
        l=&r->row[si-1].lease;
        if(!l->serial||l->sentientIndex!=si-1||l->entity.slot!=k||
           !G_Cod1EntitySameAllocation(&l->entity))return 25;
        if(l->kind==COD1_ACTOR_LEASE_PLAYER){
            if(k||ai||l->serial!=player->serial)return 26;
        }else{
            if(l->kind!=COD1_ACTOR_LEASE_ACTOR||!ai||l->actorIndex!=ai-1)return 27;
            if(k<128||k>=1022)return 28;
            ++actors;
        }
        ++people;
    }
    r->index=0;
    if(actors!=r->actors||people!=r->occupied||people!=actors+1)return 29;
    for(i=0;i<36;i++){
        const M60Member*m=r->row+i;
        const cod1ActorLease_t*l=&m->lease;
        r->index=i+1;
        if((p->sentientActivation[i]>=0)!=!!l->serial||
           memcmp(l,m60Birth.bySentient+i,sizeof(*l)))return 30;
        if(!l->serial)continue;
        if(l->kind==COD1_ACTOR_LEASE_ACTOR){
            uint32_t bit;
            if(l->actorIndex>=32)return 31;
            bit=UINT32_C(1)<<l->actorIndex;
            if(mask&bit||p->actorActivation[l->actorIndex]<0)return 31;
            mask|=bit;
            if(i!=self->sentientIndex&&m->xy2>=1406.25f)reverse|=bit;
        }
        if(i==self->sentientIndex){
            if(memcmp(l,self,sizeof(*l)))return 32;
            continue;
        }
        ++sources;
        if(!isfinite(m->xy2)||m->xy2<0)return 33;
        if(m->xy2<1406.25f&&!r->closeIndex)r->closeIndex=i+1;
    }
    r->index=0;
    if(sources+1!=people||mask!=r->mask||reverse!=r->possibleReverse||
       (!!r->closeIndex)==!!r->allDistant)return 34;
    r->sources=sources;
    return 0;
}
