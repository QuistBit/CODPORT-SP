#include "reference.inc"
static unsigned allCalls,cold,hostOk,resolved,projections,bad,diverted;
static void check_projection(const GscEntityRef*ref,int a,int poison){
    playerState_t *ps=&g_clients->ps;
    cod1AmmoRegistryReceipt_t table;
    cod1AmmoPickupInventorySnapshot_t live,legacy;
    assert(CAR_Build(&table));
    assert(BeforeStockProjection(ref,&table,&legacy)&&AmmoInventoryProject(ref,&table,&live));
    assert(!memcmp(&legacy,&live,sizeof(live)));
    ++projections;
    if(poison){
        for(int i=1;i<=table.weaponCount;i++){
            int other=live.mapping[i].ammoCell;
            if(other<1||other==a)continue;
            ps->ammo[other]=-1;
            assert(!BeforeStockProjection(ref,&table,&legacy)&&!AmmoInventoryProject(ref,&table,&live));
            ++bad;
            return;
        }
        abort();
    }
}
static int cellA,cellC,peerCell,selected,position;
static playerState_t expect;
static const GscPlayerNativeRequest *borrowed;
static int readcount;
static int registry_current(void*user){return user==&readcount;}
static int registry_list(void*user,char*data,int capacity){
    int i,at=0;
    for(i=1;i<=48;i++){
        int n=(int)strlen(tableNames[i])+1;
        assert(at+n<=capacity);
        memcpy(data+at,tableNames[i],n);at+=n;
    }
    return 48;
}
static int registry_read(void*user,const char*path,char*data,int capacity){
    int len;
    assert(!strncmp(path,"weapons/sp/",11));
    printf("?%s\n",path);
    assert(fread(&len,4,1,stdin)==1&&len>0&&len<=capacity);
    assert(fread(data,1,len,stdin)==len);
    readcount++;
    return len;
}
static void start_player(void){
    cwTableHost_t reader={&readcount,registry_current,registry_list,registry_read};
    sample=samples+fault;issue=sample->fault;
    observing=activated=measure=0;
    validations=accepted=invokes=injected=0;
    numCalls=matched=good=rejected=plannedWarn=wrong=retired=repeats=0;
    memset(stored,0,sizeof(stored));cod1EntityGeneration[0]=0;
    setup_player();
    readcount=0;
    assert(CW_LoadOriginalTable(&reader)==48&&readcount==48);
    for(int i=1;i<=48;i++)assert(CW_Find(tableNames[i])==i-1);
    assert(CW_RegistryRevision()&&playerStockIndex.revision!=CW_RegistryRevision());
}
static int physical(int i){
    int wp,chosen=-1;
    if(!i)return -1;
    for(wp=1;wp<WP_NUM_WEAPONS;wp++){
        if(CW_WeaponRoot(wp)==CW_FamilyRoot(i-1)){
            assert(chosen<0);chosen=wp;
        }
    }
    return chosen;
}
static void set_control(const Oracle *r){
    playerState_t *ps=&g_clients->ps;
    memset(ps->weapons,0,sizeof(ps->weapons));
    memset(ps->cod1Slots,0,sizeof(ps->cod1Slots));
    memset(ps->ammo,0,sizeof(ps->ammo));
    memset(ps->ammoclip,0,sizeof(ps->ammoclip));
    ps->stats[STAT_HEALTH]=53;
    selected=physical(r->id);
    position=peerCell=cellA=cellC=0;
    if(selected>0){
        cellA=BG_PlayerAmmoIndex(ps,selected);
        cellC=BG_FindClipForWeapon(selected);
        assert(cellA>0&&cellC>0);
        if(r->held)COM_BitSet(ps->weapons,selected);
        ps->ammo[cellA]=r->a;
        ps->ammoclip[cellC]=r->c;
        if(r->occupied){
            position=CW_SlotKind(selected);assert(position>0);ps->cod1Slots[position]=selected;
        }
    }else assert(!r->held);
    if(r->peer){
        int peer=physical(r->peer);
        assert(peer>0&&peer!=selected);
        COM_BitSet(ps->weapons,peer);
        peerCell=BG_FindClipForWeapon(peer);
        assert(peerCell>0&&peerCell!=cellC);
        ps->ammoclip[peerCell]=r->other;
    }
    expect=*ps;
}
void map_observe(void){
    if(!observing||injected||!cod1PlayerNativeBusy)return;
    playerState_t *ps=&g_clients->ps;
    assert(cod1AmmoInventoryGuard.active);
    switch(issue){
    case 2:expect.ammo[cellA]=++ps->ammo[cellA];break;
    case 3:G_Cod1PlayerLifetimeRetire(g_entities);break;
    case 4:COM_BitClear(ps->weapons,selected);COM_BitClear(expect.weapons,selected);break;
    case 5:expect.ammoclip[cellC]=++ps->ammoclip[cellC];break;
    case 6:CW_ResetRegistry();break;
    case 7:{
        const GscPlayerNativeHost*h=G_Cod1PlayerNativeHost();
        GscPlayerNativeResult other={77};
        assert(!h->invoke(h->user,borrowed,&other,NULL,0,lastCurrent,lastNonce)&&other.kind==77);
        break;
    }
    case 8:((GscPlayerNativeRequest*)borrowed)->value=1;break;
    case 10:expect.stats[STAT_HEALTH]=++ps->stats[STAT_HEALTH];break;
    case 11:assert(peerCell);expect.ammoclip[peerCell]=--ps->ammoclip[peerCell];break;
    case 12:assert(position);expect.cod1Slots[position]=ps->cod1Slots[position]=0;break;
    default:return;
    }
    injected=1;
}
int observed_player(void*u,const GscPlayerNativeRequest*q,GscPlayerNativeResult*out,char*why,size_t cap,int(*cur)(void*),void*ctx){
    const GscPlayerNativeHost*h=G_Cod1PlayerNativeHost();
    assert(h&&cur(ctx)==1&&q->now_ms==0&&level.time==17050&&numCalls<(unsigned)sample->count);
    int id=order[sample->first+numCalls++];
    const Oracle*r=gold+id;
    assert(q->kind==GSC_PLAYER_GIVE_MAX_AMMO&&q->player.slot==r->actor);
    assert(q->player.epoch==77&&q->player.generation==(r->actor?3:1));
    assert(!q->value&&q->number==0&&CW_Find(q->weapon)+1==r->id);
    if(lastCurrent){assert(!lastCurrent(lastNonce)&&lastNonce!=ctx);retired++;}
    lastCurrent=cur;lastNonce=ctx;
    assert(!cod1PlayerNativeBusy&&!cod1AmmoInventoryGuard.active);
    GscPlayerNativeRequest copy=*q;GscPlayerNativeResult other={77};
    char err[160]={0};
    assert(!h->invoke(h->user,&copy,out,err,sizeof(err),cur,ctx));
    assert(!h->invoke(h->user,q,&other,err,sizeof(err),cur,ctx)&&other.kind==77);
    wrong+=2;
    uint64_t epoch=cod1EntityEpoch;
    int before=level.time;
    set_control(r);
    int was=playerStockIndex.revision==CW_RegistryRevision();
    if(!r->actor)check_projection(&q->player,cellA,issue==13);
    if(issue==13){expect=g_clients->ps;injected=1;assert(was==(numCalls==2));}
    if(issue==1){level.time+=50;injected=1;}
    if(issue==9){cod1EntityEpoch++;injected=1;}
    observing=1;borrowed=q;
    int ok=h->invoke(h->user,q,out,why,cap,cur,ctx);
    observing=0;borrowed=NULL;level.time=before;cod1EntityEpoch=epoch;
    assert(!cod1PlayerNativeBusy&&!cod1AmmoInventoryGuard.active);
    if(!was&&playerStockIndex.revision==CW_RegistryRevision())cold++;
    allCalls++;
    if(issue==1||issue==9){assert(!cur(ctx));++diverted;}
    if(ok!=sample->ok){fprintf(stderr,"row=%d fault=%d code=%d reason=%s revision=%u/%u\n",id,issue,ok,why,CW_RegistryRevision(),playerStockIndex.revision);abort();}
    if(ok){
        assert(out->kind==GSC_PLAYER_RESULT_VOID);
        if(selected>0){
            expect.ammo[cellA]=r->afterA;
            expect.ammoclip[cellC]=r->afterC;
            if(!r->afterHeld)COM_BitClear(expect.weapons,selected);
            if(r->occupied)expect.cod1Slots[position]=r->newslot?physical(r->newslot):0;
        }
        good++;hostOk++;
    }else rejected++;
    if(!issue){resolved++;matched++;}
    if(memcmp(&g_clients->ps,&expect,sizeof(expect))){
        fprintf(stderr,"state mismatch row=%d fault=%d slot=%d\n",id,issue,position);abort();
    }
    assert(!h->invoke(h->user,q,out,err,sizeof(err),cur,ctx));repeats++;
    return ok;
}
void finish(void){
    assert(numCalls==sample->count&&(!issue||injected));
    assert(!lastCurrent||!lastCurrent(lastNonce));
    assert(!cod1PlayerNativeBusy&&!gscTestShellshockBusy);
    assert(!validations&&!invokes&&!cod1ActorXAnim->tree.live&&!cod1GenericActors->used&&!cod1Actors->dobj.present);
    printf("observed name=%s calls=%u same=%u good=%u refused=%u copies=%u repeated=%u retired=%u fault=%d injected=%d\n",
        sample->name,numCalls,matched,good,rejected,wrong,repeats,retired,issue,injected);
    printf("total calls=%u accepted=%u resolved=%u cold=%u row=%u index=%u stage=%u prefix=%u state=%u projection=%u bad=%u expired=%u\n",allCalls,hostOk,resolved,cold,
        (unsigned)sizeof(C1PlayerStockRow),(unsigned)sizeof(C1PlayerStockIndex),(unsigned)sizeof(C1PlayerStockChange),(unsigned)offsetof(C1PlayerStockChange,peer),(unsigned)sizeof(expect),projections,bad,diverted);
    measure=gscTestShellshockInitialization=0;
    GscTestShellshockReset();G_Cod1PlayerLifetimeRetire(g_entities);
    assert(G_Cod1ActorRelease(&lease,NULL,0));
    ActorPoolReset();ActorGenericReset();assert(!cod1GenericMapOwner.program&&!cod1LocoResources.epoch&&!cod1GenericTopology.count);
    gscTestSession=NULL;
}
