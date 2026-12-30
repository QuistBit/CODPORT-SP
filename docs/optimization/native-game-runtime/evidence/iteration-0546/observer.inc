#include "starting.inc"
extern void server_clear(int);
extern void server_close(void);
extern int server_read(void);
extern int server_alloc(void);
extern int SV_Cod1ModelPrecache(const cod1ModelPrecache_t *);
extern int SV_Cod1ModelResourceReference(const cod1ModelResourceReference_t *,cod1ModelResourceReference_t *);
static const GscPlayerNativeRequest *borrowed;
static int query,loads,csReads,csWrites,checks,actorChecks,was,at,actual;
static playerState_t expect;
static const GscPlayerNativeHost *host;
static int fromActor,coldResult,actorWrites,actorQueries,actorLoads,actorReads;
static void handle_cs(int op,int i,char*v,int n){
    char *t=stored[CS_MODELS+i];
    if(op==G_SET_CONFIGSTRING){
        assert(!*t&&strlen(v)<MAX_QPATH);
        strcpy(t,v);
        if(!observing)return;
        csWrites++;
        if(issue==7){level.spawning=qtrue;injected=1;}
        if(issue==8){strcpy(t,"xmodel/foreign");injected=1;}
        if(issue==15){level.restarted=qtrue;injected=1;}
        return;
    }
    assert(n==MAX_STRING_CHARS);
    snprintf(v,n,"%s",t);
    if(!observing)return;
    if(!csReads&&issue==2){G_Cod1PlayerLifetimeRetire(g_entities);injected=1;}
    csReads++;
    if(issue==16&&checks==2){server_clear(0);injected=1;}
}
static int model_op(int op,const void *q,void *out){
    if(op==G_COD1_MODEL_RESOURCE_REFERENCE){
        const cod1ModelResourceReference_t*r=q;
        int ok=SV_Cod1ModelResourceReference(q,out);
        if(observing){
            if(r->operation==COD1_MODEL_RESOURCE_QUERY)query++;
            else checks++;
        }
        return ok;
    }
    int result=SV_Cod1ModelPrecache(q);
    if(observing){
        ++loads;
        if(issue==4){server_clear(0);injected=1;}
        if(issue==5){strcpy(stored[CS_MODELS+1],"xmodel/concurrent");injected=1;}
        if(issue==14){gscTestResourceInitialization=0;injected=1;}
    }
    return result;
}
void map_observe(void){
    if(!observing||!cod1PlayerNativeBusy||injected)return;
    switch(issue){
    case 3:cod1PlayerNativeCancelled=1;break;
    case 6:((GscPlayerNativeRequest*)borrowed)->weapon[7]='?';break;
    case 9:{
        GscPlayerNativeResult other={73};
        assert(!host->invoke(host->user,borrowed,&other,NULL,0,lastCurrent,lastNonce)&&other.kind==73);
        break;
    }
    case 10:expect.cod1ViewHands=g_clients->ps.cod1ViewHands=3;break;
    default:return;
    }
    injected=1;
}
static void stage_actor(void){
    sample=samples+fault;issue=sample->fault;
    injected=0;observing=0;fromActor=0;
    coldResult=actorWrites=actorQueries=actorLoads=actorReads=0;
    was=server_read();server_clear(issue==11);
    memset(stored,0,sizeof(stored));
    if(issue<18||issue>21)return;
    if(issue==12)for(int i=1;i<MAX_MODELS;i++)snprintf(stored[CS_MODELS+i],MAX_QPATH,"xmodel/other_%d",i);
    if(issue>=18)strcpy(stored[CS_MODELS+7],sample->arg);
    if(issue==11||issue==12||issue>=18)injected=1;
    assert(level.spawning&&!level.restarted);
    cod1ModelPrecache_t request={COD1_PRECACHE_VERSION,sizeof(request)};
    cod1ActorModelRegistration_t bound={0};
    strcpy(request.name,sample->arg);
    csReads=csWrites=loads=query=checks=0;
    observing=1;
    int ok=G_Cod1ActorAcquireModelRegistration(&lease,&request,&bound,NULL,0);
    observing=0;level.spawning=qtrue;level.restarted=qfalse;
    assert(ok==(issue>=18)&&injected&&!cod1ActorModelRegistryBusyEpoch);
    assert(csWrites==(ok||issue==7||issue==8||issue==15));
    if(issue==8)assert(!strcmp(stored[CS_MODELS+1],"xmodel/foreign"));
    if(issue==5)assert(!strcmp(stored[CS_MODELS+1],"xmodel/concurrent"));
    if(ok){
        assert(bound.modelIndex==1&&bound.resource.slot==1&&G_Cod1ActorModelRegistrationCurrent(&bound,NULL,0));
        assert(!strcmp(stored[CS_MODELS+1],sample->arg)&&!strcmp(stored[CS_MODELS+7],sample->arg));
        fromActor=1;
    }else{
        memset(stored,0,sizeof(stored));server_clear(0);
    }
    coldResult=1+ok;
    actorReads=csReads;actorWrites=csWrites;actorQueries=query;actorLoads=loads;
}
static void start_player(void){
    sample=samples+fault;issue=sample->fault;
    observing=activated=measure=0;
    validations=accepted=invokes=0;
    numCalls=matched=good=rejected=plannedWarn=wrong=retired=repeats=0;
    cod1EntityGeneration[0]=0;
    setup_player();
    host=G_Cod1PlayerNativeHost();assert(host);
    g_clients->ps.cod1ViewHands=256+71;
    csReads=csWrites=loads=query=checks=actorChecks=0;
    at=actual=-1;
    int count=issue==12?MAX_MODELS:sample->idx;
    for(int i=1;i<count;i++)snprintf(stored[CS_MODELS+i],MAX_QPATH,"xmodel/other_%d",i);
    if(sample->idx){
        strcpy(stored[CS_MODELS+sample->idx],sample->cfg);
        if(issue!=13){
            cod1ModelPrecache_t request={COD1_PRECACHE_VERSION,sizeof(request)};
            strcpy(request.name,sample->cfg);
            assert(SV_Cod1ModelPrecache(&request)==1);
            /* Existing Actor consumer of this same map table. */
            cod1ActorModelRegistration_t bound={0};
            assert(G_Cod1ActorAcquireModelRegistration(&lease,&request,&bound,NULL,0));
            assert(bound.modelIndex==sample->idx&&bound.resource.slot==1);
            assert(G_Cod1ActorModelRegistrationCurrent(&bound,NULL,0));actorChecks++;
            char *cell=stored[CS_MODELS+sample->idx];*cell=0;
            assert(!G_Cod1ActorModelRegistrationCurrent(&bound,NULL,0));actorChecks++;
            strcpy(cell,sample->cfg);
        }
    }
    if(issue==11||issue==12||issue==13||issue==17||issue==18)injected=1;
    expect=g_clients->ps;
}
void next_model_frame(int frame){
    assert(!cod1ActorModelRegistryBusyEpoch&&!cod1PlayerNativeBusy);
    level.time=17050+frame*50;level.framenum=frame;
    gscTestResourceInitialization=0;
    server_close();
}
int observed_player(void *u,const GscPlayerNativeRequest*q,GscPlayerNativeResult*out,char*why,size_t cap,int(*cur)(void*),void*ctx){
    assert(cur(ctx)==1&&!numCalls++);
    assert(q->kind==GSC_PLAYER_SET_VIEWMODEL&&!strcmp(q->weapon,sample->arg));
    assert(q->player.epoch==77&&q->player.slot==sample->actor&&q->player.generation==(sample->actor?3:1));
    assert(q->now_ms==level.time-17050&&(!q->now_ms)==sample->start);
    assert(G_Cod1MapModelStarting(q->player.epoch)==sample->start);
    assert(!G_Cod1MapModelStarting(q->player.epoch+1));
    at=q->now_ms;
    if(lastCurrent){assert(!lastCurrent(lastNonce)&&lastNonce!=ctx);retired++;}
    lastCurrent=cur;lastNonce=ctx;
    assert(!cod1PlayerNativeBusy&&!cod1ActorModelRegistryBusyEpoch);
    GscPlayerNativeRequest copy=*q;GscPlayerNativeResult other={77};
    char err[160]={0};
    assert(!host->invoke(host->user,&copy,out,err,sizeof(err),cur,ctx));
    assert(!host->invoke(host->user,q,&other,err,sizeof(err),cur,ctx)&&other.kind==77);
    wrong+=2;
    int before=level.time;
    if(issue==1){level.time+=50;injected=1;}
    observing=1;borrowed=q;
    int ok=host->invoke(host->user,q,out,why,cap,cur,ctx);
    observing=0;borrowed=NULL;level.time=before;
    if(ok!=sample->ok){fprintf(stderr,"row=%s code=%d reason=%s at=%d cs=%d/%d queries=%d loads=%d tests=%d\n",sample->name,ok,why,at,csReads,csWrites,query,loads,checks);abort();}
    assert(!cod1PlayerNativeBusy&&!cod1ActorModelRegistryBusyEpoch);
    if(ok){
        assert(out->kind==GSC_PLAYER_RESULT_VOID);
        expect.cod1ViewHands=sample->expected?256+sample->expected:0;
        if(sample->expected){
            assert(!Q_stricmp(stored[CS_MODELS+sample->expected],sample->arg));
            if(sample->idx||fromActor)assert(csWrites==0&&!loads&&query==1&&checks==3);
            else assert(csWrites==1&&loads==1&&query==2&&checks==4&&sample->start);
        }else assert(!csReads&&!loads&&!csWrites&&!checks&&!query);
        good++;
    }else{
        assert(csWrites==(issue==7||issue==8||issue==15));
        if(issue==8)assert(!strcmp(stored[CS_MODELS+1],"xmodel/foreign"));
        if(issue==5)assert(!strcmp(stored[CS_MODELS+1],"xmodel/concurrent"));
        if(issue==7)level.spawning=qfalse;
        if(issue==15)level.restarted=qfalse;
        rejected++;
    }
    actual=g_clients->ps.cod1ViewHands;
    if(!issue)matched++;
    assert(!memcmp(&g_clients->ps,&expect,sizeof(expect)));
    assert(!host->invoke(host->user,q,out,err,sizeof(err),cur,ctx));repeats++;
    return ok;
}
void finish(void){
    if(issue==22){
        assert(!numCalls&&!injected&&!csReads&&!query&&!loads&&!csWrites);
        assert(!memcmp(&g_clients->ps,&expect,sizeof(expect)));
        actual=g_clients->ps.cod1ViewHands;at=0;
    }else assert(numCalls==1&&(!issue||injected));
    assert(!G_Cod1MapModelStarting(77));
    assert(!lastCurrent(lastNonce)&&!cod1PlayerNativeBusy&&!gscTestShellshockBusy);
    assert(!validations&&!invokes&&!cod1ActorXAnim->tree.live&&!cod1GenericActors->used&&!cod1Actors->dobj.present);
    printf("observed name=%s same=%u good=%u refused=%u copied=%u repeated=%u retired=%u fault=%d injected=%d at=%d result=%d\n",
       sample->name,matched,good,rejected,wrong,repeats,retired,issue,injected,at,actual);
    printf("bank reads=%d writes=%d queries=%d loads=%d checks=%d actors=%d files=%d total=%d cold=%d extra_reads=%d extra_writes=%d extra_queries=%d extra_loads=%d\n",
        csReads,csWrites,query,loads,checks,actorChecks,server_read()-was,server_alloc(),coldResult,actorReads,actorWrites,actorQueries,actorLoads);
    measure=gscTestResourceInitialization=gscTestShellshockInitialization=0;server_clear(0);
    GscTestShellshockReset();G_Cod1PlayerLifetimeRetire(g_entities);
    assert(G_Cod1ActorRelease(&lease,NULL,0));
    ActorPoolReset();ActorGenericReset();assert(!cod1GenericMapOwner.program&&!cod1LocoResources.epoch&&!cod1GenericTopology.count);
    gscTestSession=NULL;
}
