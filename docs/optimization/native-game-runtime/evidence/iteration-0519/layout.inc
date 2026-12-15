/* One immutable layout for the inventory projection and map writes.
 * An optional live projection is filled in the same pass. Only the non-AI
 * cell selection enters the reusable index. Never cache live state. */
static int AmmoInventoryLayout(const playerState_t *ps,const cod1AmmoRegistryReceipt_t *registry,
    cod1AmmoPickupPortMapping_t *mapping,uint32_t allowed[2],cod1AmmoPickupInventory_t *live){
    int ammoCell[COD1_AMMO_PICKUP_CELLS],clipCell[COD1_AMMO_PICKUP_CELLS];
    int ammoPool[MAX_WEAPONS],clipPool[MAX_WEAPONS],weaponRoots[WP_NUM_WEAPONS];
    int i,w,chosen,ac,cc;
    if(WP_NUM_WEAPONS>64 || registry->ammoCount<1 || registry->clipCount<1 ||
       strcmp(registry->ammo[0].name,"none") || strcmp(registry->clip[0].name,"none") ||
       registry->ammo[0].limit || registry->clip[0].limit)return 0;
    allowed[0]=allowed[1]=0;
    for(i=0;i<=CW_MAX_DEFS;++i)
        mapping[i].wp=mapping[i].ammoCell=mapping[i].clipCell=-1;
    for(i=0;i<COD1_AMMO_PICKUP_CELLS;++i)ammoCell[i]=clipCell[i]=-1;
    for(i=0;i<MAX_WEAPONS;++i)ammoPool[i]=clipPool[i]=-1;
    /* Pure registry projection: resolve each physical weapon root once,
     * instead of repeating name lookups for every definition. Duplicate
     * family mapping rejection below remains unchanged. */
    for(w=1;w<WP_NUM_WEAPONS;++w)weaponRoots[w]=CW_WeaponRoot(w);
    for(i=1;i<=registry->weaponCount;++i) {
        const cod1AmmoRegistryWeapon_t *weapon=&registry->weapons[i];
        const cod1AmmoPickupWeapon_t *pickup=&weapon->pickup;
        chosen=-1;
        for(w=1;w<WP_NUM_WEAPONS;++w)if(weaponRoots[w]==weapon->familyRoot) {
            if(chosen>=0)return 0;
            chosen=w;
        }
        if(live)live->weapons[i]=*pickup;
        /* The mounted bank also owns turret/non-player and currently unmapped
         * player definitions. These resources have no inventory bit or counter
         * cell; their metadata remains present and their ownership stays zero.
         * Grant/pickup callers still require an explicit physical mapping. */
        if(chosen<0)continue;
        if(chosen<=WP_NONE || chosen>=MAX_WEAPONS || chosen>=64 ||
           pickup->ammoIndex<=0 || pickup->ammoIndex>=registry->ammoCount ||
           pickup->clipIndex<=0 || pickup->clipIndex>=registry->clipCount)return 0;
        ac=(int)BG_PlayerAmmoIndex(ps,(weapon_t)chosen);
        cc=(int)BG_FindClipForWeapon((weapon_t)chosen);
        if(!AmmoInventoryMap(pickup->ammoIndex,ac,ammoCell,ammoPool) ||
           !AmmoInventoryMap(pickup->clipIndex,cc,clipCell,clipPool))return 0;
        mapping[i].wp=chosen;mapping[i].ammoCell=ac;mapping[i].clipCell=cc;
        allowed[chosen/32]|=UINT32_C(1)<<(chosen%32);
        if(live){
            if(ps->ammo[ac]<0 || ps->ammoclip[cc]<0)return 0;
            live->ammo[pickup->ammoIndex]=ps->ammo[ac];
            live->clip[pickup->clipIndex]=ps->ammoclip[cc];
            if((uint32_t)ps->weapons[chosen/32]&(UINT32_C(1)<<(chosen%32)))
                live->owned[i/32]|=UINT32_C(1)<<(i%32);
        }
    }
    return 1;
}

static int AmmoInventoryProject(const GscEntityRef *ref,
    const cod1AmmoRegistryReceipt_t *registry,cod1AmmoPickupInventorySnapshot_t *out) {
    const playerState_t *ps;
    uint32_t allowed[2]={0,0};
    int i,spawn;
    if(!AmmoInventoryPoolSafe() || !PlayerNativePlayer(ref) || !registry ||
       WP_NUM_WEAPONS>64 || sizeof(out->portWeapons)!=sizeof(level.clients[0].ps.weapons) ||
       !CAR_Current(registry))return 0;
    ps=&g_entities[ref->slot].client->ps;spawn=ps->persistant[PERS_SPAWN_COUNT];
    if(spawn<0 || spawn==INT_MAX)return 0;
    memset(out,0,sizeof(*out));
    out->version=COD1_AMMO_PICKUP_INVENTORY_VERSION;out->bytes=(uint32_t)sizeof(*out);
    out->player=*ref;out->spawnCount=spawn;
    out->clientOwner=(uintptr_t)g_entities[ref->slot].client;
    out->clientPool=(uintptr_t)level.clients;out->maxclients=level.maxclients;
    memcpy(&out->registry,registry,sizeof(*registry));
    memcpy(out->portWeapons,ps->weapons,sizeof(out->portWeapons));
    out->modeBits=ps->stats[STAT_COD1_MODE];out->inventory.weaponCount=registry->weaponCount;
    if(!AmmoInventoryLayout(ps,registry,out->mapping,allowed,&out->inventory))return 0;
    for(i=0;i<registry->ammoCount;++i)out->inventory.maxAmmo[i]=registry->ammo[i].limit;
    for(i=0;i<registry->clipCount;++i)out->inventory.maxClip[i]=registry->clip[i].limit;
    for(i=0;i<registry->sharedCapCount;++i)out->inventory.sharedCap[i]=registry->sharedCap[i].limit;
    if((out->portWeapons[0]&~allowed[0]) || (out->portWeapons[1]&~allowed[1]))return 0;
    return 1;
}
