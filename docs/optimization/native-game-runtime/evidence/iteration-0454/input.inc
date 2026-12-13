int G_Cod1PlayerLinkInput(gentity_t *e) {
    int slot=Cod1PlayerLifeSlot(e);
    C1PlayerLife *r;
    C1PlayerLinkRead read;
    int linked;
    if(slot<0 || !e->client)return 1;
    r=cod1PlayerLife+slot;
    if(!r->receipt.completion || !r->link.revision ||
       !Cod1LinkPlayerRead(&r->born,&read)){
        /* Normal AI and the pre-completion spawn path have no player
         * binding. A failed lifetime must not turn a bound command free. */
        if(e->client->ps.cod1LinkMode==C1LINK_BOUND ||
           e->client->ps.cod1LinkMode==C1LINK_DEAD_BOUND)return 0;
        return !G_Cod1PlayerLinkOccupied(slot);
    }
    linked=G_Cod1EntityLinkPlayerBound(&read.entity);
    if(linked!=G_Cod1PlayerLinkOccupied(slot) || !Cod1LinkPlayerCurrent(&read))return 0;
    e->client->ps.cod1LinkMode=Cod1LinkInputMode(e->client->noclip,0,
        e->client->ps.stats[STAT_HEALTH],linked);
    return 1;
}
