/* ClientThink receives USE outside the script frame in which the link
 * host can install tag_player. Keep one edge for the next frame only.
 * Scripted useBy and forced rides retain their own seats. */
typedef struct {
    GscSession *session;
    GscEntityRef player,owner;
    uint64_t id,serial,program,life,binding;
    int tick,frame;
    float playerOrigin[3],vehicleOrigin[3];
} GscVehicleKeyEdge;
static GscVehicleKeyEdge gscVehiclePendingKey,gscVehicleManualSeat;

static void GscVehicleKeyReset(void){
    memset(&gscVehiclePendingKey,0,sizeof(gscVehiclePendingKey));
    memset(&gscVehicleManualSeat,0,sizeof(gscVehicleManualSeat));
}
static int GscVehicleKeyMap(uint64_t epoch){
    return gscVehicleFramesSelected&&gscOrdinaryBspSelected&&gscTestSession&&gscTestId&&
        epoch&&epoch==gscVehicleBankEpoch&&epoch==gscTestMapEpoch&&
        !gscTestStopRequested&&!gscTestCompleted&&!gscVehicleBusy&&!gscVehicleCancelled&&
        !GscVehicleDeleteInProgress()&&G_Cod1GscNativeCampaignActive()&&GscVehicleMapCurrent(epoch);
}
static int GscVehicleKeyOwner(const GscVehicleKeyEdge*k){
    const GscVehicleRow*r;
    cod1PlayerLifetime_t life;
    if(!GscVehicleKeyMap(k->owner.epoch)||k->session!=gscTestSession||k->id!=gscTestId||
       k->player.epoch!=k->owner.epoch||k->player.slot>=MAX_CLIENTS||
       !G_Cod1EntitySameAllocation(&k->player)||!G_Cod1EntitySameAllocation(&k->owner)||
       !G_Cod1PlayerLifetimeRead(&k->player,&life)||!GscVehicleRef(&life.entity,&k->player)||
       life.completion!=k->life||!k->life||!k->serial||!k->program)return 0;
    r=GscVehicleFind(&k->owner);
    return GscVehicleCommitted(r,&k->owner,k->serial)&&r->program==k->program&&
        !r->broken&&!r->deleteAttempted;
}
static int GscVehicleKeyReady(const GscVehicleKeyEdge*k){
    GscVehicleRow*r;
    const gentity_t*p;
    if(!GscVehicleKeyOwner(k)||!G_Cod1PlayerLinkReady(&k->player))return 0;
    p=g_entities+k->player.slot;
    r=GscVehicleFind(&k->owner);
    if(!p->client||p->health<=0||p->client->ps.stats[STAT_HEALTH]<=0||
       p->client->noclip||p->active||p->melee||p->client->ps.persistant[PERS_HWEAPON_USE]||
       (p->client->ps.pm_flags&PMF_LIMBO)||p->client->sess.sessionTeam==TEAM_SPECTATOR||
       !r||r->driverBlocked||(unsigned)r->record.definition>=gscVehicleBank.count||
       gscVehicleBank.count>C1V14_DEFINITIONS||!GscVehiclePrepared(r)||
       !GscVehicleSeatProof(r,NULL,NULL)||GscVehicleHealth(r)<=0)return 0;
    if(k->binding)return r->mode==2&&r->driverBinding==k->binding&&
       r->driverLife==k->life&&GscVehicleRef(&r->driver,&k->player);
    return (r->spawnFlags&1)&&!r->driver.epoch&&p->r.ownerNum==ENTITYNUM_NONE&&
        p->client->ps.grenadeTimeLeft<=0&&p->client->ps.weaponDelay<=0&&
       !p->client->ps.viewlocked&&!(p->client->ps.pm_flags&PMF_COD1_PRONE)&&
       !G_Cod1EntityLinkPlayerBound(&k->player)&&r->record.tags[C1VT14_PLAYER]>=0&&
       r->record.tags[C1VT14_BARREL]>=0&&
       !memcmp(k->playerOrigin,p->client->ps.origin,12)&&
       !memcmp(k->vehicleOrigin,g_entities[k->owner.slot].r.currentOrigin,12);
}
/* A null target requests an exit from the seat installed by this key.
 * Hints and both sides of the visibility query do not post commands. */
int G_Cod1VehicleUseKey(const GscEntityRef*player,const GscEntityRef*target,int post){
    GscVehicleKeyEdge k={0};
    GscVehicleRow*r;
    cod1PlayerLifetime_t life;
    if(!player||gscTestBusy||gscSeat||!GscVehicleKeyMap(player->epoch)||
       player->slot>=MAX_CLIENTS||!G_Cod1EntitySameAllocation(player)||
       !g_entities[player->slot].client||level.framenum<0||level.framenum==INT_MAX||
       level.time<0||!G_Cod1PlayerLifetimeRead(player,&life))return 0;
    if(!target){
        k=gscVehicleManualSeat;
        if(!k.binding||!GscVehicleRef(&k.player,player))return 0;
    }else{
        r=GscVehicleFind(target);
        if(!r||!G_Cod1EntitySameAllocation(target))return 0;
        k.session=gscTestSession;k.id=gscTestId;k.player=*player;k.owner=*target;
        k.serial=r->serial;k.program=r->program;k.life=life.completion;
        memcpy(k.playerOrigin,g_entities[player->slot].client->ps.origin,12);
        memcpy(k.vehicleOrigin,g_entities[target->slot].r.currentOrigin,12);
    }
    if(!GscVehicleKeyReady(&k))return 0;
    if(post){
        if(gscVehiclePendingKey.id)return 0;
        k.tick=level.time;k.frame=level.framenum;gscVehiclePendingKey=k;
    }
    return 1;
}
static int GscVehicleKeyCurrent(void*ctx){
    const GscVehicleKeyEdge*k=ctx;
    return k&&gscTestBusy&&G_Cod1ScriptFrameEntered()&&k->tick==level.previousTime&&
        level.time>k->tick&&level.framenum==k->frame+1&&GscVehicleKeyOwner(k);
}
static int GscVehicleKeyFlush(char*error,size_t cap){
    GscVehicleKeyEdge k=gscVehiclePendingKey;
    GscEntityUseRequest q={0};
    GscEventValue value={0};
    GscVehicleRow*r;
    int awakened=0;
    if(!k.id)return 1;
    memset(&gscVehiclePendingKey,0,sizeof(gscVehiclePendingKey));
    /* A stale key is ordinary cancelled input. After notification the
     * session owns the transition, just as it does for script useBy. */
    if(!GscVehicleKeyCurrent(&k)||!GscVehicleKeyReady(&k))return 1;
    q.owner=k.owner;q.activator=k.player;q.program=k.program;
    q.now_ms=q.game_time=level.time;
    value.kind=GSC_EVENT_ENTITY;value.entity=k.player;
    if(!gsc_session_notify_entity_with_payload(k.session,k.id,&k.owner,"trigger",&value,1,&awakened,error,cap)||
       !GscVehicleKeyCurrent(&k)||!GscVehicleKeyReady(&k)||
       !GscGameUseBy(NULL,&q,error,cap,GscVehicleKeyCurrent,&k)||!GscVehicleKeyCurrent(&k))return 0;
    r=GscVehicleFind(&k.owner);
    if(!r||!GscVehicleSeatProof(r,NULL,NULL))return 0;
    if(k.binding){
        if(r->driver.epoch)return 0;
        memset(&gscVehicleManualSeat,0,sizeof(gscVehicleManualSeat));
    }else{
        if(!r->driverBinding||!GscVehicleRef(&r->driver,&k.player))return 0;
        k.binding=r->driverBinding;
        gscVehicleManualSeat=k;
    }
    G_Printf("[vehicle use] tick=%d slot=%u action=%s awakened=%d\n",
             level.time,k.owner.slot,r->driver.epoch?"enter":"leave",awakened);
    return 1;
}
