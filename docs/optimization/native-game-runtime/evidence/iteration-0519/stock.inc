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
    if(c->slot&&CW_SlotStackable(c->remove)){
        /* B1D0 tests the source slot against itself. Respect native
         * definition order. Refuse an unrepresentable first match. */
        for(i=1;i<=index->count;i++){
            int candidate=index->row[i].cells.wp;
            if(!PlayerStockOwns(c,candidate)||CW_OccupiedSlot(ps,candidate))continue;
            if(!CW_SlotCompatible(c->slot,candidate))return 0;
            c->replacement=candidate;break;
        }
    }
    return 1;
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
static int PlayerMapStockInvoke(const GscPlayerNativeRequest *input,GscPlayerNativeResult *output,
 char *error,size_t size,int(*current)(void*),void *lease){
    GscPlayerNativeRequest q=*input;
    cod1PlayerLifetime_t life;
    C1PlayerStockChange c;
    gclient_t *client;
    unsigned revision=CW_RegistryRevision();
    int now=level.time,target,ok=0;
    if(cod1AmmoInventoryGuard.active||cod1AmmoInventorySerial==UINT64_MAX||
       !revision||q.kind!=GSC_PLAYER_GIVE_MAX_AMMO||q.now_ms<0||q.value||q.number!=0.0f||
       !memchr(q.weapon,0,sizeof(q.weapon))||!PlayerNativePlayer(&q.player)||
       !G_Cod1PlayerLifetimeRead(&q.player,&life)||!AmmoInventoryPoolSafe()||
       AmmoInventoryPrivate(input,sizeof(*input))||AmmoInventoryPrivate(output,sizeof(*output))||
       AmmoInventoryPrivate(error,size))return 0;
    client=g_entities[q.player.slot].client;
    cod1PlayerNativeBusy=1;cod1PlayerNativeCancelled=0;
    cod1AmmoInventoryGuard.active=1;cod1AmmoInventoryGuard.cancelled=0;
    cod1AmmoInventoryGuard.serial=++cod1AmmoInventorySerial;
    if(revision!=playerStockIndex.revision&&!PlayerStockBuild(&client->ps,revision))goto done;
    memset(&c,0,offsetof(C1PlayerStockChange,peer));
    target=CW_Find(q.weapon)+1;
    if(playerStockIndex.count!=CW_Count()||target<0||target>playerStockIndex.count||
       !PlayerStockPlan(&client->ps,target,&c))goto done;
    if(!target)G_DPrintf("Unknown inventory name '%s'\n",q.weapon);
    if(cod1PlayerNativeCancelled||current(lease)!=1||!cod1PlayerNativeBusy||cod1PlayerNativeCancelled||
       !cod1AmmoInventoryGuard.active||cod1AmmoInventoryGuard.cancelled||
       level.time!=now||revision!=CW_RegistryRevision()||playerStockIndex.revision!=revision||
       memcmp(input,&q,sizeof(q))||!G_Cod1PlayerLifetimeSameCompleted(&life)||
       !PlayerNativePlayer(&q.player)||client!=g_entities[q.player.slot].client||
       !PlayerStockCurrent(&client->ps,&c))goto done;
    /* No callback follows the first write. Unrelated client state stays live. */
    if(c.nextStock!=c.stock)client->ps.ammo[c.ac]=c.nextStock;
    if(c.nextClip!=c.clip)client->ps.ammoclip[c.cc]=c.nextClip;
    if(c.remove){
        if(c.slot)client->ps.cod1Slots[c.slot]=c.replacement;
        client->ps.weapons[c.remove/32]=(int)(c.owned[c.remove/32]&~(UINT32_C(1)<<(c.remove%32)));
    }
    memset(output,0,sizeof(*output));ok=1;
done:
    cod1AmmoInventoryGuard.active=0;cod1AmmoInventoryGuard.cancelled=0;
    cod1PlayerNativeBusy=0;
    if(!ok)EntityError(error,size,"map inventory request lost its owner, table or counter projection");
    return ok;
}
