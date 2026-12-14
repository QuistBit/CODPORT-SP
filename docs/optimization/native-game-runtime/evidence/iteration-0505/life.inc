/* 14800 owns the local entity and its Sentient. This transaction crosses
 * ClientConnect -> ClientBegin. No VM, link or completed-player authority is
 * implied by a connection. An ordinary rebirth invalidates the transaction. */
int G_Cod1PlayerLifetimeConnecting(const GscEntityRef*ref){
    C1PlayerLife*r=cod1PlayerLife;
    return ref==&r->born && r->connecting && !r->connection && !r->beginEntered &&
        !r->spawn_entered && !r->spawn_returned && !r->receipt.completion &&
        Cod1PlayerLifeBound(g_entities,r,0) && r->client->pers.connected==CON_CONNECTING;
}
static int Cod1PlayerLifeConnect(gentity_t*e){
    uint64_t token,serial;
    C1PlayerLife*r=cod1PlayerLife;
    if(e!=g_entities || !Cod1PlayerLifeDomain(0) || e->client!=level.clients ||
       e->client->pers.connected!=CON_CONNECTING || e->inuse || e->r.linked ||
       (e->r.svFlags&(SVF_BOT|SVF_CASTAI)))return 0;
    token=Cod1PlayerLifeBegin(e);
    if(!token)return 0;
    Cod1PlayerLifeExpectBirth(e,token);
    G_InitGentity(e);
    Cod1PlayerLifeBind(e,token);
    if(!Cod1PlayerLifeBound(e,r,0) || r->pending!=token)return 0;
    r->connecting=1;
    serial=G_Cod1PlayerSentientConnect(&r->born);
    r->connecting=0;
    if(!serial || r->pending!=token || !Cod1PlayerLifeBound(e,r,0))return 0;
    r->connection=serial;
    return 1;
}
static int Cod1PlayerLifeBeginCurrent(gentity_t*e,uint64_t token){
    C1PlayerLife*r=cod1PlayerLife;
    return e==g_entities && token && token==r->pending && !r->connecting && r->beginEntered &&
        !r->spawn_entered && !r->spawn_returned && Cod1PlayerLifeBound(e,r,0) &&
        G_Cod1PlayerSentientCurrent(&r->born,r->connection);
}
static uint64_t Cod1PlayerLifeContinue(gentity_t*e){
    C1PlayerLife*r=cod1PlayerLife;
    if(e!=g_entities || !Cod1PlayerLifeDomain(0) || e->client!=level.clients ||
       e->client!=r->client || r->connecting || !r->connection ||
       !G_Cod1PlayerSentientCurrent(&r->born,r->connection))return 0;
    if(r->pending){
        if(r->beginEntered || e->client->pers.connected!=CON_CONNECTING)return 0;
    }else{
        /* A second Begin on the same connection uses its existing birth.
         * The completed spawn must still be the one being replaced. */
        GscEntityRef born=r->born;
        uint64_t serial=r->connection;
        if(!r->receipt.completion || !Cod1PlayerLifeRefEqual(&born,&r->receipt.entity) ||
           e->client->pers.connected!=CON_CONNECTED ||
           e->client->ps.persistant[PERS_SPAWN_COUNT]!=r->receipt.spawn_count ||
           !Cod1PlayerLifeBegin(e))return 0;
        r->born=born;r->birth_done=1;r->connection=serial;
        Cod1PlayerLifeBind(e,r->pending);
    }
    r->beginEntered=1;
    return Cod1PlayerLifeBeginCurrent(e,r->pending)?r->pending:0;
}
