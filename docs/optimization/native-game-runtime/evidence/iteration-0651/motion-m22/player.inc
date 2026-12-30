/* Deliberately avoid Cod1PlayerLifeCompleted: failure can retire a live record. */
int M22Life(const GscEntityRef*ref,uint64_t serial,cod1PlayerLifetime_t*out){
 const C1PlayerLife*r=cod1PlayerLife;
 const gentity_t*e=g_entities;
 if(!ref||ref->slot||!serial||!out||!r->receipt.completion||
    !Cod1PlayerLifeRefEqual(ref,&r->receipt.entity)||!Cod1PlayerLifeDomain(0)||
    r->pending||!G_Cod1EntitySameAllocation(ref)||r->client!=level.clients||
    e->client!=r->client||!Cod1PlayerLifeSelection(e,0)||
    e->client->ps.persistant[PERS_SPAWN_COUNT]!=r->receipt.spawn_count||
    r->connection!=serial||!G_Cod1PlayerSentientCurrent(ref,serial))return 0;
 memcpy(out,&r->receipt,sizeof(*out));
 return 1;
}
