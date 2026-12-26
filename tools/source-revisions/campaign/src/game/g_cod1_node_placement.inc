/* Legacy servers reject the optional probe. Once acknowledged there
 * is no scalar retry: a stale or refused span invalidates the stage. */
static int Cod1GraphSpanSupport(const C1GraphAcquire*a,unsigned operation){
    cod1NavigationRequest_t q={0},before;
    cod1NavigationResource_t value={0};
    int status;
    if(!a)return -1;
    if(!a->resource.incarnation)return 0;
    q.version=COD1_NAV_RESOURCE_VERSION;q.bytes=sizeof(q);
    q.incarnation=a->resource.incarnation;q.length=a->resource.length;
    q.operation=operation;before=q;
    status=trap_Cod1NavigationResource(&q,&value,NULL,0);
    if(memcmp(&q,&before,sizeof(q))||!Cod1GraphAcquireCurrent(a))return -1;
    if(!status)return 0;
    return status==1&&!memcmp(&value,&a->resource,sizeof(value))?1:-1;
}

static int Cod1GraphPlacementSupport(const C1GraphAcquire*a){
 return Cod1GraphSpanSupport(a,COD1_NAV_PLACE_PROBE);
}
static int Cod1GraphPlaceBatch(C1GraphAcquire*a,unsigned char*records,unsigned count){
    cod1NavigationRequest_t q={0},before;
    cod1NavigationResource_t value={0};
    cod1NavigationPlacement_t batch={0};
    unsigned i,start=0,tick=0,traces=0;
    int status;
    if(!a||!records||!count||count>COD1_NAV_PLACE_MAX||!a->resource.incarnation||cod1SpawnTraceBusy||
       !Cod1PlacementIdentity(a->world))return 0;
    if(cod1OptNav.active)start=Cod1OptNavNow();
    q.version=COD1_NAV_RESOURCE_VERSION;q.bytes=sizeof(q);
    q.incarnation=a->resource.incarnation;q.length=a->resource.length;
    q.operation=COD1_NAV_PLACE;before=q;batch.count=count;
    for(i=0;i<count;i++)memcpy(batch.start[i],records+116*i+0x38,12);
    if(!Cod1GraphAcquireCurrent(a)||!Cod1PlacementIdentity(a->world)||cod1SpawnTraceBusy)return 0;
    /* The only external operation inside this bracket is one synchronous
     * request. Each fence still includes a full masked world comparison. */
    cod1SpawnTraceBusy=1;
    if(cod1OptNav.active)tick=Cod1OptNavNow();
    status=trap_Cod1NavigationResource(&q,&value,&batch,sizeof(batch));
    if(cod1OptNav.active){
        unsigned dt=Cod1OptNavNow()-tick;
        ++cod1OptNav.traceCalls;cod1OptNav.traceMs+=dt;cod1OptNav.backendMs+=dt;
    }
    cod1SpawnTraceBusy=0;
    if(status!=1||batch.count!=count||memcmp(&q,&before,sizeof(q))||
       memcmp(&value,&a->resource,sizeof(value))||!Cod1PlacementIdentity(a->world)||
       !G_Cod1PathNodeWorldCurrent(a->world)||!Cod1GraphAcquireCurrent(a)||!Cod1PlacementIdentity(a->world))return 0;
    for(i=0;i<count;i++){
        const cod1NavigationEnd_t*end=batch.result+i;
        if(memcmp(batch.start[i],records+116*i+0x38,12)||end->reason>C1DP_PLACE_NO_CLEARANCE||
           !isfinite(end->end[0])||!isfinite(end->end[1])||!isfinite(end->end[2]))return 0;
        traces+=end->reason==C1DP_PLACE_NO_FLOOR||end->reason==C1DP_PLACE_SOLID?1u:2u;
    }
    if(batch.traces!=traces)return 0;
    for(i=0;i<count;i++){
        unsigned char*r=records+116*i;
        if(batch.result[i].reason)memset(r+0x24,0,4);
        memcpy(r+0x38,batch.result[i].end,12);
    }
    if(cod1OptNav.active){
        cod1OptNav.placeCalls+=traces;cod1OptNav.backendCalls+=traces;
        Cod1OptNavAdd(&cod1OptNav.placeMs,start);
    }
    return 1;
}

static int Cod1GraphPlaceRows(void*ctx,unsigned char*records,unsigned count,unsigned*index){
    unsigned first=0;
    C1GraphAcquire*a=ctx;
    if(!a||!records||!count||count>2048||!index)return 0;
    while(first<count){
        unsigned n=count-first;
        if(n>COD1_NAV_PLACE_MAX)n=COD1_NAV_PLACE_MAX;
        *index=first;
        if(!Cod1GraphPlaceBatch(a,records+116*first,n))return 0;
        first+=n;
    }
    return 1;
}
