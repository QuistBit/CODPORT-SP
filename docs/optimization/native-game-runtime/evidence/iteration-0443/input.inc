/* A server command cannot infer a link from restored PS bytes. */
void G_Cod1PlayerLinkInput(gentity_t *e) {
    int slot=Cod1PlayerLifeSlot(e);
    C1PlayerLife *r;
    C1PlayerLinkRead read;
    int linked;
    if(slot<0 || !e->client)return;
    r=cod1PlayerLife+slot;
    if(!r->receipt.completion || !r->link.revision ||
       !Cod1LinkPlayerRead(&r->born,&read))return;
    linked=G_Cod1EntityLinkPlayerBound(&read.entity);
    if(!Cod1LinkPlayerCurrent(&read))return;
    e->client->ps.cod1LinkMode=Cod1LinkInputMode(e->client->noclip,0,
        e->client->ps.stats[STAT_HEALTH],linked);
}
