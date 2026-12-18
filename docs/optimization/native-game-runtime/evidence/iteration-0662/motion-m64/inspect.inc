/* Internal stable M60Roster only. A geometric candidate is not a contact. */
static int M64Inspect(const M60Result*r,const cod1ActorLease_t*self,M64Index*out){
    M64Index a={0};
    unsigned i,j,seen=0,players=0;
    uint32_t mask=0;
    if(!r||!out||!self||!self->serial||self->kind!=COD1_ACTOR_LEASE_ACTOR||
       self->sentientIndex>=36||self->actorIndex>=32||m60Birth.failed||
       m60Birth.epoch!=cod1EntityEpoch||!m60Birth.epoch||
       memcmp(self,&r->row[self->sentientIndex].lease,sizeof(*self)))return 0;
    for(i=0;i<36;i++){
        const M60Member*m=r->row+i;
        const cod1ActorLease_t*k=&m->lease;
        unsigned slot=k->entity.slot,ai;
        if(memcmp(k,m60Birth.bySentient+i,sizeof(*k)))return 0;
        if(!k->serial)continue;
        if(slot>=MAX_GENTITIES||k->sentientIndex!=i||cod1SentientByEntity[slot]!=i+1||
           !G_Cod1EntitySameAllocation(&k->entity)||!ActorLeaseValid(k))return 0;
        ++seen;
        ai=cod1ActorByEntity[slot];
        if(!slot){
            if(ai||k->kind!=COD1_ACTOR_LEASE_PLAYER||k->actorIndex!=COD1_ACTOR_NO_INDEX)return 0;
            ++players;
        }else{
            uint32_t bit;
            if(!ai||ai>32||k->actorIndex!=ai-1||k->kind!=COD1_ACTOR_LEASE_ACTOR)return 0;
            bit=UINT32_C(1)<<(ai-1);
            if(mask&bit)return 0;
            mask|=bit;
        }
        if(i==self->sentientIndex)continue;
        {
            volatile float d[2];
            float sq;
            for(j=0;j<2;j++)d[j]=(float)((double)m->origin[j]-r->row[self->sentientIndex].origin[j]);
            if(!M60Distance(d[0],d[1],&sq)||sq!=m->xy2)return 0;
            if(sq>=1406.25f)continue;
            if(ai)a.actorMask|=UINT32_C(1)<<(ai-1);
            else a.player=1;
            if(!a.count++){
                a.si1=i+1;a.ai1=ai;a.slot=slot;a.generation=k->entity.generation;
                a.serial=k->serial;a.epoch=k->entity.epoch;memcpy(&a.bits,&sq,4);
            }
        }
    }
    if(players!=1||seen!=m60Birth.count||seen!=r->occupied||seen!=r->sources+1||
       mask!=r->mask||a.si1!=r->closeIndex||!!a.count==!!r->allDistant||
       (mask&~(a.actorMask|(UINT32_C(1)<<self->actorIndex)))!=r->possibleReverse)return 0;
    *out=a;
    return 1;
}
