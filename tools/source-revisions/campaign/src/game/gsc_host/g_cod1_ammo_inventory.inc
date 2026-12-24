/* R213 read-only canonical SP inventory -> separate native-shaped CAP domains.
 * The dedicated synchronous guard is outside map-resettable storage. */
static struct { int active, cancelled; uint64_t serial; } cod1AmmoInventoryGuard;
static uint64_t cod1AmmoInventorySerial;

static int AmmoInventoryRange(const void *p,size_t n) {
    return !n || (p && n<=UINTPTR_MAX-(uintptr_t)p);
}
/* Malformed active-pool bounds cannot safely classify an error alias. */
static int AmmoInventoryPoolSafe(void) {
    return level.clients && level.maxclients>0 && level.maxclients<=MAX_CLIENTS &&
        AmmoInventoryRange(level.clients,sizeof(gclient_t)*(size_t)level.maxclients);
}
static int AmmoInventoryPrivate(const void *p,size_t n) {
    int i,count=CW_Count();
    if(!AmmoInventoryRange(p,n))return 1;
    if(CAR_StorageProtected(p,n) || G_Cod1EntityStorageProtected(p,n) ||
       CAR_Overlap(p,n,G_Cod1PlayerNativeHost(),sizeof(GscPlayerNativeHost)) ||
       CAR_Overlap(p,n,cod1ItemCompiled,sizeof(cod1ItemCompiled)) ||
       CAR_Overlap(p,n,&cod1AmmoInventoryGuard,sizeof(cod1AmmoInventoryGuard)) ||
       CAR_Overlap(p,n,&cod1AmmoInventorySerial,sizeof(cod1AmmoInventorySerial)) ||
       CAR_Overlap(p,n,cod1PlayerFreezeOwners,sizeof(cod1PlayerFreezeOwners)) ||
       CAR_Overlap(p,n,&cod1PlayerNativeBusy,sizeof(cod1PlayerNativeBusy)) ||
       CAR_Overlap(p,n,&cod1PlayerNativeCancelled,sizeof(cod1PlayerNativeCancelled)))return 1;
    if(count<0 || count>CW_MAX_DEFS)return 1;
    for(i=0;i<count;++i) {
        const cwDef_t *d=CW_Get(i);
        if(!d || CAR_Overlap(p,n,d,sizeof(*d)))return 1;
    }
    return 0;
}
/* A pool identifies exactly one physical cell and vice versa, independently
 * for ammo and clip. Coincident counter values do not resolve ambiguous cells. */
static int AmmoInventoryMap(int pool,int cell,int poolCell[COD1_AMMO_PICKUP_CELLS],
    int cellPool[MAX_WEAPONS]) {
    if(pool<=0 || pool>=COD1_AMMO_PICKUP_CELLS || cell<=0 || cell>=MAX_WEAPONS ||
       (poolCell[pool]>=0 && poolCell[pool]!=cell) ||
       (cellPool[cell]>=0 && cellPool[cell]!=pool))return 0;
    poolCell[pool]=cell;cellPool[cell]=pool;return 1;
}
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

/* Map receiver of GAME 15570. The mounted CW table is immutable for a
 * nonzero revision. Derive only the definition-to-cell map once using
 * R207/R213. Never retain player values, host pointers or ownership bits. */
typedef struct {
    cod1AmmoPickupPortMapping_t cells;
    cod1AmmoPickupWeapon_t type;
    int maximum,capacity,groupLimit;
} C1PlayerStockRow;
typedef struct {
    unsigned revision;
    int count;
    C1PlayerStockRow row[CW_MAX_DEFS+1];
    uint32_t mapped[2];
} C1PlayerStockIndex;
static C1PlayerStockIndex playerStockIndex;
static int PlayerStockPrivate(const void *p,size_t n){
    return CAR_Overlap(p,n,&playerStockIndex,sizeof(playerStockIndex));
}

#if defined(_MSC_VER)
__declspec(noinline)
#endif
static int PlayerStockBuild(const playerState_t *ps,unsigned revision){
    cod1AmmoRegistryReceipt_t registry;
    cod1AmmoPickupPortMapping_t cells[CW_MAX_DEFS+1];
    C1PlayerStockIndex *index=&playerStockIndex;
    int i;
    memset(index,0,sizeof(*index));
    if(!revision||!CAR_Build(&registry)||registry.registryRevision!=revision||
       !AmmoInventoryLayout(ps,&registry,cells,index->mapped,NULL))return 0;
    for(i=1;i<=registry.weaponCount;i++){
        C1PlayerStockRow *r=index->row+i;
        int wp;
        r->cells=cells[i];
        r->type=registry.weapons[i].pickup;
        wp=r->cells.wp;
        if(wp<0)continue;
        if(!CAP_WeaponValid(&r->type)||wp<=0||wp>=64)return 0;
        r->maximum=registry.ammo[r->type.ammoIndex].limit;
        r->capacity=registry.clip[r->type.clipIndex].limit;
        if(r->type.sharedCapIndex>=0)
            r->groupLimit=registry.sharedCap[r->type.sharedCapIndex].limit;
    }
    if(revision!=CW_RegistryRevision())return 0;
    index->count=registry.weaponCount;
    index->revision=revision;
    return 1;
}

typedef struct {
    int ac,cc,stock,clip,nextStock,nextClip,remove,slot,replacement;
    uint32_t owned[2];
    int slots[CW_SLOT_COUNT];
    unsigned peerCount;
    struct {const int *address;int value;} peer[CW_MAX_DEFS];
} C1PlayerStockChange;

static int PlayerStockOwns(const C1PlayerStockChange *c,int wp){
    return wp>0&&wp<64&&(c->owned[wp/32]&(UINT32_C(1)<<(wp%32)))!=0;
}
/* GAME B150 may put another stacked weapon into the vacated slot.
 * B1D0 compares the source category against itself. Examine the first
 * owned, unslotted definition in native order. A candidate the port
 * cannot put there is an error, never a reason to try a later row. */
static int PlayerStockReplacement(const playerState_t *ps,const uint32_t owned[2],
                                  int slot,int old,int *replacement){
    *replacement=0;
    if(!slot||!CW_SlotStackable(old))return 1;
    for(int i=1;i<=playerStockIndex.count;i++){
        int wp=playerStockIndex.row[i].cells.wp;
        if(wp<=0||wp>=64||!(owned[wp/32]&(UINT32_C(1)<<(wp%32)))||
           CW_OccupiedSlot(ps,wp))continue;
        if(!CW_SlotCompatible(slot,wp))return 0;
        *replacement=wp;break;
    }
    return 1;
}
typedef struct {
    uint32_t owned[2];
    int slots[CW_SLOT_COUNT],mode,rechamber;
} C1PlayerSlots;
typedef struct {
    C1PlayerSlots before,after;
    int grant; /* One-based native definition. Zero when no grant ran. */
} C1PlayerSlotChange;
static int PlayerSlotCurrent(const playerState_t *ps,const C1PlayerSlotChange *change){
    const C1PlayerSlots *p=&change->before;
    return !memcmp(ps->weapons,p->owned,sizeof(p->owned))&&
           !memcmp(ps->cod1Slots,p->slots,sizeof(p->slots))&&
           ps->stats[STAT_COD1_MODE]==p->mode&&ps->cod1Rechamber==p->rechamber;
}
/* GAME 16460 -> B150 / B000. A slot assignment does not refill ammo
 * or switch the active weapon. The port owns alternate definitions as
 * one WP with a mode bit. Remove the family, then add the requested mode. */
static int PlayerSlotPlan(const playerState_t *ps,int slot,const char *name,C1PlayerSlotChange *change){
    const C1PlayerStockIndex *index=&playerStockIndex;
    C1PlayerSlots *p=&change->before;
    int old,target=0,wp=WP_NONE;
    _Static_assert(sizeof(ps->weapons)==sizeof(p->owned)&&sizeof(ps->cod1Slots)==sizeof(p->slots),"slot storage");
    if(!name||!ps||ps->aiChar||slot<=0||slot>=CW_SLOT_COUNT||!index->revision||
       index->revision!=CW_RegistryRevision()||index->count!=CW_Count()||index->count>CW_MAX_DEFS)return 0;
    if(Q_stricmp(name,"none")){
        target=CW_Find(name)+1;
        if(target<=0||target>index->count)return 0;
        wp=index->row[target].cells.wp;
        if(wp<=WP_NONE||wp>=WP_NUM_WEAPONS||wp>=64||!CW_SlotCompatible(slot,wp)||
           CW_FamilyRoot(target-1)!=CW_WeaponRoot(wp))return 0;
        if(target-1!=CW_WeaponRoot(wp)&&(!CW_ModeBit(wp)||CW_WeaponDef(wp)->altIndex!=target-1))return 0;
    }
    memcpy(p->owned,ps->weapons,sizeof(p->owned));
    memcpy(p->slots,ps->cod1Slots,sizeof(p->slots));
    p->mode=ps->stats[STAT_COD1_MODE];p->rechamber=ps->cod1Rechamber;
    if(p->slots[0]||(p->owned[0]&~index->mapped[0])||(p->owned[1]&~index->mapped[1]))return 0;
    for(int i=1;i<CW_SLOT_COUNT;i++)
        if(p->slots[i]&&CW_OccupiedSlot(ps,p->slots[i])!=i)return 0;
    change->grant=0;change->after=*p;p=&change->after;
    old=p->slots[slot];
    if(old){
        if(!PlayerStockReplacement(ps,p->owned,slot,old,&p->slots[slot]))return 0;
        p->owned[old/32]&=~(UINT32_C(1)<<(old%32));
    }
    if(!target)return 1;
    /* B000 gives both primary categories to the first free primary.
     * 165E0 explicitly moves that first result to an empty secondary. */
    int second=slot==CW_SLOT_PRIMARYB&&!p->slots[CW_SLOT_PRIMARY];
    uint32_t mask=UINT32_C(1)<<(wp%32);
    if(!(p->owned[wp/32]&mask)){
        int vacant=slot;
        change->grant=target;
        p->owned[wp/32]|=mask;
        p->rechamber&=~CW_BoltBit(wp);
        if(CW_WeaponRoot(wp)==target-1)p->mode&=~CW_ModeBit(wp);
        else p->mode|=CW_ModeBit(wp);
        if(slot==CW_SLOT_PRIMARY||slot==CW_SLOT_PRIMARYB)
            vacant=p->slots[CW_SLOT_PRIMARY]?CW_SLOT_PRIMARYB:CW_SLOT_PRIMARY;
        if(!p->slots[vacant])p->slots[vacant]=wp;
    }
    if(second){
        p->slots[CW_SLOT_PRIMARYB]=p->slots[CW_SLOT_PRIMARY];
        p->slots[CW_SLOT_PRIMARY]=WP_NONE;
    }
    return 1;
}
static void PlayerSlotCommit(playerState_t *ps,const C1PlayerSlotChange *change){
    const C1PlayerSlots *p=&change->after;
    memcpy(ps->weapons,p->owned,sizeof(p->owned));
    memcpy(ps->cod1Slots,p->slots,sizeof(p->slots));
    ps->stats[STAT_COD1_MODE]=p->mode;
    ps->cod1Rechamber=p->rechamber;
}
/* The original shared-cap pass runs after the tentative changes. It sees
 * each occupied pool once, even when two definitions share a counter. */
static int PlayerStockGroup(const playerState_t *ps,int target,C1PlayerStockChange *c){
    const C1PlayerStockIndex *index=&playerStockIndex;
    const C1PlayerStockRow *r=index->row+target;
    cod1AmmoPickupInventory_t v={0};
    int i,group=r->type.sharedCapIndex;
    int32_t room;
    v.weaponCount=index->count;
    v.sharedCap[group]=r->groupLimit;
    for(i=1;i<=index->count;i++){
        const C1PlayerStockRow *p=index->row+i;
        int wp=p->cells.wp;
        const int *cell;
        if(p->type.sharedCapIndex!=group||!PlayerStockOwns(c,wp))continue;
        v.owned[i/32]|=UINT32_C(1)<<(i%32);
        v.weapons[i]=p->type;
        if(p->type.clipOnly){
            cell=&ps->ammoclip[p->cells.clipCell];
            v.clip[p->type.clipIndex]=p->cells.clipCell==c->cc?c->nextClip:*cell;
        }else{
            cell=&ps->ammo[p->cells.ammoCell];
            v.ammo[p->type.ammoIndex]=p->cells.ammoCell==c->ac?c->nextStock:*cell;
        }
        if(*cell<0)return 0;
        c->peer[c->peerCount].address=cell;
        c->peer[c->peerCount++].value=*cell;
    }
    if(!CAP_AmmoHeadroom(&v,target,&room))return 0;
    if(room>=0)return 1;
    if(!r->type.clipOnly){
        c->nextStock=room < -c->nextStock?0:c->nextStock+room;
        return 1;
    }
    c->nextClip+=room;
    if(c->nextClip>0)return 1;
    /* 2001AAAD -> 2000B150. A family with alternates would also have
     * per-mode ownership to retire. Do not invent it for a shared WP. */
    if(CW_Get(target-1)->altIndex>=0)return 0;
    c->nextClip=0;
    c->remove=r->cells.wp;
    c->slot=CW_OccupiedSlot(ps,c->remove);
    memcpy(c->slots,ps->cod1Slots,sizeof(c->slots));
    return PlayerStockReplacement(ps,c->owned,c->slot,c->remove,&c->replacement);
}
static int PlayerStockPlan(const playerState_t *ps,int target,C1PlayerStockChange *c){
    const C1PlayerStockIndex *index=&playerStockIndex;
    const C1PlayerStockRow *r;
    _Static_assert(sizeof(ps->weapons)==sizeof(c->owned),"ownership width");
    _Static_assert(sizeof(ps->cod1Slots)==sizeof(c->slots),"slot width");
    memcpy(c->owned,ps->weapons,sizeof(c->owned));
    if((c->owned[0]&~index->mapped[0])||(c->owned[1]&~index->mapped[1]))return 0;
    if(!target)return 1;
    r=index->row+target;
    if(!PlayerStockOwns(c,r->cells.wp))return 1;
    c->ac=r->cells.ammoCell;c->cc=r->cells.clipCell;
    c->stock=c->nextStock=ps->ammo[c->ac];
    c->clip=c->nextClip=ps->ammoclip[c->cc];
    if(c->stock<0||c->clip<0)return 0;
    /* No call to AddAmmo at or above the maximum. In particular there
     * is no clamp on an unrelated existing clip in this case. */
    if(c->stock>=r->maximum)return 1;
    c->nextStock=r->maximum;
    if(r->type.clipOnly){
        int space=r->capacity-c->clip;
        c->nextClip=c->clip+(space<r->maximum?space:r->maximum);
        c->nextStock=0;
    }else if(c->nextClip>r->capacity)c->nextClip=r->capacity;
    return r->type.sharedCapIndex<0||PlayerStockGroup(ps,target,c);
}
static int PlayerStockCurrent(const playerState_t *ps,const C1PlayerStockChange *c){
    unsigned i;
    if(memcmp(ps->weapons,c->owned,sizeof(c->owned))||
       (c->ac&&(ps->ammo[c->ac]!=c->stock||ps->ammoclip[c->cc]!=c->clip))||
       (c->remove&&memcmp(ps->cod1Slots,c->slots,sizeof(c->slots))))return 0;
    for(i=0;i<c->peerCount;i++)if(*c->peer[i].address!=c->peer[i].value)return 0;
    return 1;
}
extern int GscMapPlayerSlotPublish(const GscPlayerNativeRequest *,int,char *,size_t);
_Static_assert((int)GSC_SLOT_PRIMARY==(int)CW_SLOT_PRIMARY&&(int)GSC_SLOT_PRIMARYB==(int)CW_SLOT_PRIMARYB&&
               (int)GSC_SLOT_PISTOL==(int)CW_SLOT_PISTOL&&(int)GSC_SLOT_GRENADE==(int)CW_SLOT_GRENADE&&
               (int)GSC_SLOT_SMOKE==(int)CW_SLOT_SMOKE,"VM/GAME inventory positions");
static int PlayerMapStockInvoke(const GscPlayerNativeRequest *input,GscPlayerNativeResult *output,
 char *error,size_t size,int(*current)(void*),void *lease){
    GscPlayerNativeRequest q=*input;
    cod1PlayerLifetime_t life;
    C1PlayerStockChange c;
    C1PlayerSlotChange change;
    int slot=q.kind==GSC_PLAYER_SET_SLOT_WEAPON;
    gclient_t *client;
    unsigned revision=CW_RegistryRevision();
    int now=level.time,target,ok=0;
    if(cod1AmmoInventoryGuard.active||cod1AmmoInventorySerial==UINT64_MAX||
       !revision||(!slot&&(q.kind!=GSC_PLAYER_GIVE_MAX_AMMO||q.value))||q.now_ms<0||q.number!=0.0f||
       q.angles_bits[0]||q.angles_bits[1]||q.angles_bits[2]||
       !memchr(q.weapon,0,sizeof(q.weapon))||!PlayerNativePlayer(&q.player)||
       !G_Cod1PlayerLifetimeRead(&q.player,&life)||!AmmoInventoryPoolSafe()||
       AmmoInventoryPrivate(input,sizeof(*input))||AmmoInventoryPrivate(output,sizeof(*output))||
       AmmoInventoryPrivate(error,size))return 0;
    client=g_entities[q.player.slot].client;
    cod1PlayerNativeBusy=1;cod1PlayerNativeCancelled=0;
    cod1AmmoInventoryGuard.active=1;cod1AmmoInventoryGuard.cancelled=0;
    cod1AmmoInventoryGuard.serial=++cod1AmmoInventorySerial;
    if(revision!=playerStockIndex.revision&&!PlayerStockBuild(&client->ps,revision))goto done;
    if(slot){
        if(!PlayerSlotPlan(&client->ps,q.weapon_slot,q.weapon,&change)){
            EntityError(error,size,"setWeaponSlotWeapon has an unknown weapon, incompatible slot or invalid inventory");
            goto done;
        }
        if(change.grant&&!GscMapPlayerSlotPublish(input,change.grant,error,size))goto done;
    }else{
        memset(&c,0,offsetof(C1PlayerStockChange,peer));
        target=CW_Find(q.weapon)+1;
        if(playerStockIndex.count!=CW_Count()||target<0||target>playerStockIndex.count||
           !PlayerStockPlan(&client->ps,target,&c))goto done;
        if(!target)G_DPrintf("Unknown inventory name '%s'\n",q.weapon);
    }
    if(cod1PlayerNativeCancelled||current(lease)!=1||!cod1PlayerNativeBusy||cod1PlayerNativeCancelled||
       !cod1AmmoInventoryGuard.active||cod1AmmoInventoryGuard.cancelled||
       level.time!=now||revision!=CW_RegistryRevision()||playerStockIndex.revision!=revision||
       memcmp(input,&q,sizeof(q))||!G_Cod1PlayerLifetimeSameCompleted(&life)||
       !PlayerNativePlayer(&q.player)||client!=g_entities[q.player.slot].client||
       (slot?!PlayerSlotCurrent(&client->ps,&change):!PlayerStockCurrent(&client->ps,&c)))goto done;
    /* No callback follows the first write. Unrelated client state stays live. */
    if(slot)PlayerSlotCommit(&client->ps,&change);
    else{
        if(c.nextStock!=c.stock)client->ps.ammo[c.ac]=c.nextStock;
        if(c.nextClip!=c.clip)client->ps.ammoclip[c.cc]=c.nextClip;
        if(c.remove){
            if(c.slot)client->ps.cod1Slots[c.slot]=c.replacement;
            client->ps.weapons[c.remove/32]=(int)(c.owned[c.remove/32]&~(UINT32_C(1)<<(c.remove%32)));
        }
    }
    memset(output,0,sizeof(*output));ok=1;
done:
    cod1AmmoInventoryGuard.active=0;cod1AmmoInventoryGuard.cancelled=0;
    cod1PlayerNativeBusy=0;
    if(!ok&&(!error||!size||!*error))EntityError(error,size,"map inventory request lost its owner, table or registration");
    return ok;
}

/* Compare relevant fields, never incidental structure padding or unrelated
 * player trajectory/weapon animation state. All domains below are copied. */
static int AmmoInventoryEqual(const cod1AmmoPickupInventorySnapshot_t *a,
    const cod1AmmoPickupInventorySnapshot_t *b) {
    return a->version==b->version && a->bytes==b->bytes &&
        PlayerNativeRefEqual(&a->player,&b->player) && a->spawnCount==b->spawnCount &&
        a->clientOwner==b->clientOwner && a->clientPool==b->clientPool &&
        a->maxclients==b->maxclients && a->modeBits==b->modeBits &&
        !memcmp(&a->registry,&b->registry,sizeof(a->registry)) &&
        !memcmp(&a->inventory,&b->inventory,sizeof(a->inventory)) &&
        !memcmp(a->mapping,b->mapping,sizeof(a->mapping)) &&
        !memcmp(a->portWeapons,b->portWeapons,sizeof(a->portWeapons));
}
int G_Cod1AmmoPickupInventoryCurrent(const cod1AmmoPickupInventorySnapshot_t *input) {
    cod1AmmoPickupInventorySnapshot_t fresh;
    if(!input || !AmmoInventoryPoolSafe() || AmmoInventoryPrivate(input,sizeof(*input)) ||
       input->version!=COD1_AMMO_PICKUP_INVENTORY_VERSION || input->bytes!=sizeof(*input))return 0;
    return AmmoInventoryProject(&input->player,&input->registry,&fresh) &&
        AmmoInventoryEqual(input,&fresh);
}
static int AmmoInventoryBuffers(const GscEntityRef *ref,const cod1AmmoRegistryReceipt_t *registry,
    cod1AmmoPickupInventorySnapshot_t *out,char *error,size_t size) {
    return AmmoInventoryPoolSafe() && !AmmoInventoryPrivate(ref,sizeof(*ref)) &&
        !AmmoInventoryPrivate(registry,sizeof(*registry)) && !AmmoInventoryPrivate(out,sizeof(*out)) &&
        !AmmoInventoryPrivate(error,size) &&
        !CAR_Overlap(ref,sizeof(*ref),registry,sizeof(*registry)) &&
        !CAR_Overlap(ref,sizeof(*ref),out,sizeof(*out)) &&
        !CAR_Overlap(registry,sizeof(*registry),out,sizeof(*out)) &&
        !CAR_Overlap(ref,sizeof(*ref),error,size) &&
        !CAR_Overlap(registry,sizeof(*registry),error,size) &&
        !CAR_Overlap(out,sizeof(*out),error,size);
}
static int AmmoInventoryFence(uint64_t serial,const GscEntityRef *input,
    const cod1AmmoRegistryReceipt_t *inputRegistry,const GscEntityRef *ref,
    const cod1AmmoRegistryReceipt_t *registry,const cod1AmmoPickupInventorySnapshot_t *staged,
    cod1AmmoPickupInventorySnapshot_t *out,char *error,size_t size) {
    cod1AmmoPickupInventorySnapshot_t fresh;
    return cod1AmmoInventoryGuard.active && !cod1AmmoInventoryGuard.cancelled &&
        cod1AmmoInventoryGuard.serial==serial &&
        AmmoInventoryBuffers(input,inputRegistry,out,error,size) &&
        !memcmp(input,ref,sizeof(*ref)) && !memcmp(inputRegistry,registry,sizeof(*registry)) &&
        AmmoInventoryProject(ref,registry,&fresh) && AmmoInventoryEqual(&fresh,staged);
}
int G_Cod1ReadAmmoPickupInventory(const GscEntityRef *input,
    const cod1AmmoRegistryReceipt_t *inputRegistry,cod1AmmoPickupInventorySnapshot_t *out,
    char *error,size_t size,int (*current)(void *),void *context) {
    GscEntityRef ref;
    cod1AmmoRegistryReceipt_t registry;
    cod1AmmoPickupInventorySnapshot_t staged;
    uint64_t serial;
    int ok=0,phase;
    if(!AmmoInventoryBuffers(input,inputRegistry,out,error,size))return 0;
    if(!input || !inputRegistry || !out || !current)return 0;
    if(cod1AmmoInventoryGuard.active) {
        cod1AmmoInventoryGuard.cancelled=1;
        EntityError(error,size,"ammo inventory read reentered");return 0;
    }
    if(cod1AmmoInventorySerial==UINT64_MAX) {
        EntityError(error,size,"ammo inventory operation serial exhausted");return 0;
    }
    memcpy(&ref,input,sizeof(ref));memcpy(&registry,inputRegistry,sizeof(registry));
    serial=++cod1AmmoInventorySerial;
    cod1AmmoInventoryGuard.active=1;cod1AmmoInventoryGuard.cancelled=0;
    cod1AmmoInventoryGuard.serial=serial;
    if(!AmmoInventoryProject(&ref,&registry,&staged))goto done;
    for(phase=0;phase<2;++phase) {
        if(!AmmoInventoryFence(serial,input,inputRegistry,&ref,&registry,&staged,out,error,size) ||
           current(context)!=1 ||
           !AmmoInventoryFence(serial,input,inputRegistry,&ref,&registry,&staged,out,error,size))goto done;
    }
    /* All borrowed code is over. Commit one staged copy, with no later call. */
    memcpy(out,&staged,sizeof(staged));ok=1;
done:
    cod1AmmoInventoryGuard.active=0;cod1AmmoInventoryGuard.cancelled=0;
    if(!ok && AmmoInventoryBuffers(input,inputRegistry,out,error,size))
        EntityError(error,size,"ammo inventory read lost current owner, registry or relevant state");
    return ok;
}
