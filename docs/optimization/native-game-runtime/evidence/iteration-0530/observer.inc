static unsigned totalCalls,totalOk,totalExact,totalExpired,windows,totalWindows,missed;
static const GscPlayerNativeRequest*borrowed;
static unsigned referenceCalls;
static void start_player(void){
    sample=samples+fault;issue=sample->fault;
    observing=activated=measure=0;
    validations=accepted=invokes=injected=0;
    numCalls=matched=good=rejected=plannedWarn=wrong=retired=repeats=windows=0;
    memset(stored,0,sizeof(stored));cod1EntityGeneration[0]=0;
    setup_player();
}
void next_host(int time){
    assert(issue==16&&level.time==17000+50*time);
    level.time+=50;
}
void map_observe(void){
    if(!observing||!cod1PlayerNativeBusy)return;
    ++windows;++totalWindows;
    if(injected)return;
    if((issue==3||issue==4||issue==10)&&windows!=referenceCalls)return;
    switch(issue){
    case 2:level.time+=50;break;
    case 3:G_Cod1PlayerLifetimeRetire(g_entities);break;
    case 4:g_clients->ps.pm_flags^=PMF_COD1_PRONE;break;
    case 5:g_clients->ps.pm_flags^=0x40;break;
    case 6:{
        const GscPlayerNativeHost*h=G_Cod1PlayerNativeHost();
        GscPlayerNativeResult other={77};
        assert(!h->invoke(h->user,borrowed,&other,NULL,0,lastCurrent,lastNonce)&&other.kind==77);
        break;
    }
    case 7:((GscPlayerNativeRequest*)borrowed)->value=1;break;
    case 10:
        CW_ResetRegistry();g_clients->ps.stats[STAT_COD1_MODE]^=COD1_STANCE_PERMISSION_MASK;break;
    case 11:g_clients->pers.connected=CON_DISCONNECTED;break;
    case 12:assert(!lastCurrent(lastNonce));break;
    case 17:g_clients->ps.pm_flags^=2;break;
    default:return;
    }
    injected=1;
}
int observed_player(void*u,const GscPlayerNativeRequest*q,GscPlayerNativeResult*out,char*why,size_t cap,int(*cur)(void*),void*ctx){
    const GscPlayerNativeHost*h=G_Cod1PlayerNativeHost();
    assert(h&&cur(ctx)==1&&(issue==16||q->now_ms==0)&&level.time==17050+q->now_ms);
    if(issue==16)printf("stance-sample=%u physical=%d\n",numCalls,level.time);
    assert(numCalls<(unsigned)sample->count&&q->kind==GSC_PLAYER_GET_STANCE);
    assert(q->player.epoch==77&&q->player.slot==(issue==15?144:0)&&q->player.generation==(issue==15?3:1));
    assert(!q->value&&q->number==0&&!q->weapon[0]);
    if(lastCurrent){assert(!lastCurrent(lastNonce)&&lastNonce!=ctx);retired++;totalExpired++;}
    lastCurrent=cur;lastNonce=ctx;
    assert(!cod1PlayerNativeBusy);
    int id=order[sample->first+numCalls++];
    const Oracle*r=gold+id;
    GscPlayerNativeRequest copy=*q;GscPlayerNativeResult other={77},beforeOut=*out;
    char err[160]={0};
    assert(!h->invoke(h->user,&copy,out,err,sizeof(err),cur,ctx));
    assert(!h->invoke(h->user,q,&other,err,sizeof(err),cur,ctx)&&other.kind==77);
    assert(!h->invoke(h->user,q,out,err,sizeof(err),cur,&other));
    assert(!h->invoke(h->user,q,(GscPlayerNativeResult*)&g_clients->ps,err,sizeof(err),cur,ctx));
    assert(!memcmp(&beforeOut,out,sizeof(beforeOut)));wrong+=4;
    ++totalCalls;
    if(issue==8){
        out->kind=GSC_PLAYER_RESULT_STRING;strcpy(out->text,r->name);
        injected=1;missed++;return 1;
    }
    uint64_t epoch=cod1EntityEpoch;
    int before=level.time;
    assert(PMF_DUCKED==1&&PMF_COD1_PRONE==128);
    unsigned flags=r->flags;
    g_clients->ps.pm_flags=(int)((flags&~131u)|((flags&1u)?PMF_COD1_PRONE:0u)|((flags&2u)?PMF_DUCKED:0u)|((flags&128u)?2u:0u));
    g_clients->ps.stats[STAT_COD1_MODE]=(id&7)<<COD1_STANCE_PERMISSION_SHIFT;
    playerState_t expect=g_clients->ps;
    if(issue==1){level.time+=50;injected=1;}
    if(issue==9){cod1EntityEpoch++;injected=1;}
    if(issue==15||issue==16)injected=1;
    if(issue==5)expect.pm_flags^=0x40;
    if(issue==4)expect.pm_flags^=PMF_COD1_PRONE;
    if(issue==10)expect.stats[STAT_COD1_MODE]^=COD1_STANCE_PERMISSION_MASK;
    if(issue==17)expect.pm_flags^=2;
    observing=1;borrowed=q;
    unsigned last=windows;
    int ok=h->invoke(h->user,q,out,why,cap,cur,ctx);
    observing=0;borrowed=NULL;level.time=before;cod1EntityEpoch=epoch;g_clients->pers.connected=CON_CONNECTED;
    assert(!cod1PlayerNativeBusy);
    if(ok!=sample->ok){fprintf(stderr,"row=%d fault=%d code=%d reason=%s\n",id,issue,ok,why);abort();}
    if(ok){
        assert(out->kind==GSC_PLAYER_RESULT_STRING&&!strcmp(out->text,r->name));
        if(!referenceCalls)referenceCalls=windows-last;
        assert(referenceCalls==2&&windows==last+referenceCalls);
        assert(!cur(ctx));
        good++;totalOk++;
    }else{
        assert(!memcmp(&beforeOut,out,sizeof(beforeOut)));rejected++;
    }
    if(!issue){matched++;totalExact++;}
    assert(!memcmp(&g_clients->ps,&expect,sizeof(expect)));
    assert(!h->invoke(h->user,q,out,err,sizeof(err),cur,ctx));repeats++;
    return ok;
}
void finish(void){
    assert(numCalls==sample->count&&(!issue||injected||!sample->count));
    assert(!lastCurrent||!lastCurrent(lastNonce));
    assert(!cod1PlayerNativeBusy&&!gscTestShellshockBusy);
    assert(!validations&&!invokes&&!cod1ActorXAnim->tree.live&&!cod1GenericActors->used&&!cod1Actors->dobj.present);
    printf("observed name=%s calls=%u same=%u good=%u refused=%u foreign=%u repeated=%u retired=%u fault=%d injected=%d checked=%u\n",
        sample->name,numCalls,matched,good,rejected,wrong,repeats,retired,issue,injected,windows);
    printf("total calls=%u accepted=%u resolved=%u expired=%u callbacks=%u fake=%u window=%u\n",totalCalls,totalOk,totalExact,totalExpired,totalWindows,missed,referenceCalls);
    measure=gscTestShellshockInitialization=0;
    GscTestShellshockReset();G_Cod1PlayerLifetimeRetire(g_entities);
    assert(G_Cod1ActorRelease(&lease,NULL,0));
    ActorPoolReset();ActorGenericReset();assert(!cod1GenericMapOwner.program&&!cod1LocoResources.epoch&&!cod1GenericTopology.count);
    gscTestSession=NULL;
}
