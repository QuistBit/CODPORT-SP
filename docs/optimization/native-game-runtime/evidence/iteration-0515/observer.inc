static int dropped;
void map_observe(void){
    if(!observing||injected||!cod1PlayerNativeBusy)return;
    switch(issue){
        case 2:g_clients->pers.maxHealth++;break;
        case 3:G_Cod1PlayerLifetimeRetire(g_entities);break;
        case 4:assert(G_Cod1ActorRelease(&lease,NULL,0));dropped=1;break;
        case 5:cod1Actors->nativeData.entity.maxhealth++;break;
        default:return;
    }
    injected=1;
}
static uint32_t bits(float v){uint32_t t;memcpy(&t,&v,4);return t;}
int observed_player(void*u,const GscPlayerNativeRequest*q,GscPlayerNativeResult*out,char*why,size_t cap,int(*cur)(void*),void*ctx){
    static const int methods[]={GSC_PLAYER_GET_NORMAL_HEALTH,GSC_PLAYER_SET_NORMAL_HEALTH,GSC_PLAYER_SHELLSHOCK,GSC_PLAYER_STOP_SHELLSHOCK};
    const GscPlayerNativeHost*h=G_Cod1PlayerNativeHost();
    assert(h&&cur(ctx)==1&&q->now_ms==0&&level.time==17050&&numCalls<(unsigned)sample->count);
    int id=order[sample->first+numCalls++];
    const Oracle*r=gold+id;
    assert(!r->pre&&methods[r->kind]==q->kind&&q->player.slot==(r->player?0:144));
    assert(q->player.epoch==77&&q->player.generation==(r->player?1:3));
    if(bits(q->number)!=((r->kind==1||r->kind==2)?r->arg:0)){fprintf(stderr,"row %d bits %x expected %x\n",id,bits(q->number),r->arg);abort();}
    if(lastCurrent){assert(!lastCurrent(lastNonce)&&lastNonce!=ctx);retired++;}
    lastCurrent=cur;lastNonce=ctx;
    gentity_t*e=g_entities+q->player.slot;
    e->health=r->health;
    g_clients->pers.maxHealth=r->maximum;
    g_clients->ps.stats[STAT_MAX_HEALTH]=17;g_clients->ps.stats[STAT_HEALTH]=39;
    cod1Actors->nativeData.entity.maxhealth=r->maximum;
    cod1Actors->nativeData.entity.health=r->health;
    int alive=cod1Actors->alive;
    assert(!cod1PlayerNativeBusy&&!gscTestShellshockBusy);
    GscPlayerNativeRequest copy=*q;GscPlayerNativeResult other={77};
    char err[160]={0};
    assert(!h->invoke(h->user,&copy,out,err,sizeof(err),cur,ctx));
    assert(!h->invoke(h->user,q,&other,err,sizeof(err),cur,ctx)&&other.kind==77);
    wrong+=2;
    uint64_t epoch=cod1EntityEpoch;
    int before=level.time;
    cod1PlayerShock_t prev=read_player_shock();
    int written=shockWrites,read=shockReads,warn=plannedWarn;
    if(issue==1){level.time+=50;injected=1;}
    if(issue==9){cod1EntityEpoch++;injected=1;}
    unsigned short saved,fp=(unsigned short)r->cw;
    observing=activated=1;
    __asm fnstcw saved
    __asm fldcw fp
    int ok=h->invoke(h->user,q,out,why,cap,cur,ctx);
    __asm fldcw saved
    activated=observing=0;level.time=before;cod1EntityEpoch=epoch;
    assert(!cod1PlayerNativeBusy&&!gscTestShellshockBusy&&g_clients->ps.stats[STAT_HEALTH]==39&&g_clients->ps.stats[STAT_MAX_HEALTH]==17);
    cod1PlayerShock_t actual=read_player_shock();
    if(issue){
        assert(!ok&&e->health==r->health);
        if(issue==7||issue==10){
            assert(actual.index==r->index&&actual.start==r->start&&actual.duration==r->ms&&shockWrites==written+1);
            if(issue==10)assert(!strcmp(stored[CS_COD1_PLAYER_SHOCK],"foreign"));
        }else assert(!memcmp(&actual,&prev,sizeof(actual))&&shockWrites==written);
        ++rejected;
        return 0;
    }
    if(ok!=r->ok||(uint32_t)e->health!=r->after){
        fprintf(stderr,"mismatch %s id=%d rc %d expected %d hp %d vs %d why=%s\n",sample->name,id,ok,r->ok,e->health,(int)r->after,why);abort();
    }
    assert(alive==cod1Actors->alive&&cod1Actors->nativeData.entity.maxhealth==r->maximum&&g_clients->pers.maxHealth==r->maximum);
    if(!r->player)assert(cod1Actors->nativeData.entity.health==e->health);
    if((int)shockReads-read!=r->reads||plannedWarn-warn!=r->warn){fprintf(stderr,"row %d reads=%d vs %d warn=%d vs %d\n",id,shockReads-read,r->reads,plannedWarn-warn,r->warn);abort();}
    if(r->kind>=2&&ok){
        char packet[96]={0};
        if(r->index)snprintf(packet,sizeof(packet),"0 1 %d %d %d",r->index,r->start,r->ms);
        if(actual.index!=r->index||actual.start!=r->start||actual.duration!=r->ms){
            fprintf(stderr,"row %d observed shock %d %d %d vs %d %d %d\n",id,actual.index,actual.start,actual.duration,r->index,r->start,r->ms);abort();
        }
        assert(!strcmp(stored[CS_COD1_PLAYER_SHOCK],packet)&&shockWrites==written+1);
    }else assert(!memcmp(&actual,&prev,sizeof(actual))&&shockWrites==written);
    if(ok){
        if(!r->kind)assert(out->kind==GSC_PLAYER_RESULT_FLOAT&&bits(out->number)==r->result);
        else assert(out->kind==GSC_PLAYER_RESULT_VOID);
        good++;
    }else rejected++;
    matched++;
    assert(!h->invoke(h->user,q,out,err,sizeof(err),cur,ctx));
    repeats++;
    return ok;
}
static void start_player(void){
    sample=samples+fault;
    dropped=0;issue=sample->fault;
    observing=activated=measure=0;
    cfgChecks=registrationTiming=registrationTraps=registrationCfg=registrationSlots=registrationMarker=registrationWrites=registering=0;
    timeChecks=snapshots=published=traps=shockReads=shockWrites=wrong=retired=repeats=0;
    numCalls=matched=good=rejected=plannedWarn=0;
    validations=accepted=invokes=injected=0;
    memset(stored,0,sizeof(stored));cod1EntityGeneration[0]=0;
    setup_player();
}
void finish(void){
    int pre=gold[order[sample->first+sample->count-1]].pre;
    assert(numCalls+pre==sample->count&&(!issue||injected||issue==11));
    assert(!lastCurrent||!lastCurrent(lastNonce));
    assert(!cod1PlayerNativeBusy&&!gscTestShellshockBusy);
    assert(!validations&&!invokes&&!cod1ActorXAnim->tree.live&&!cod1GenericActors->used&&!cod1Actors->dobj.present);
    printf("observed name=%s calls=%u same=%u good=%u refused=%u pre=%d copies=%u repeated=%u retired=%u fault=%d injected=%d\n",
        sample->name,numCalls,matched,good,rejected,pre,wrong,repeats,retired,issue,injected);
    printf("table names=%u traps=%u checks=%u snapshots=%u reads=%u writes=%u warn=%u\n",published,traps,timeChecks,snapshots,shockReads,shockWrites,plannedWarn);
    printf("registration calls=%u slots=%u markers=%u writes=%u traps=%u timing=%u cfg=%u\n",published,registrationSlots,registrationMarker,registrationWrites,registrationTraps,registrationTiming,registrationCfg);
    assert(registrationTraps==registrationSlots+registrationMarker+registrationWrites);
    assert(!snapshots&&timeChecks&&traps);
    measure=gscTestShellshockInitialization=0;
    GscTestShellshockReset();G_Cod1PlayerLifetimeRetire(g_entities);
    assert(!read_player_shock().index&&!read_player_shock().start&&!read_player_shock().duration);
    if(!dropped)assert(G_Cod1ActorRelease(&lease,NULL,0));
    ActorPoolReset();ActorGenericReset();assert(!cod1GenericMapOwner.program&&!cod1LocoResources.epoch&&!cod1GenericTopology.count);
    gscTestSession=NULL;
}
