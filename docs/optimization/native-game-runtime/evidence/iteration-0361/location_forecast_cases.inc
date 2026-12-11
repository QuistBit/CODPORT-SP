typedef struct {
    float fraction,normal[3];
    uint32_t flags,startsolid;
} C1ForecastRule;
typedef struct { int32_t duration,bounce; float speed; uint32_t count,gravity; } C1ForecastInput;
static C1ForecastRule forecastRules[16];
static unsigned forecastCount;
static int forecastFixture;
static cod1LocationTraceRequest_t forecastRays[16];

static void ForecastReply(const cod1LocationTraceRequest_t *request,cod1LocationTraceResult_t *out) {
    const C1ForecastRule clear={1,{0,0,0},0,0};
    const unsigned index=traceCalls-1;
    const C1ForecastRule *rule=index<forecastCount ? forecastRules+index : &clear;
    unsigned axis;
    assert(index<16 && request->mask==0x00802091);
    forecastRays[index]=*request;
    out->trace.fraction=rule->fraction;
    out->trace.entityNum=rule->fraction==1 ? ENTITYNUM_NONE : SLOT+1;
    out->trace.surfaceFlags=(int)rule->flags;
    out->trace.startsolid=(qboolean)rule->startsolid;
    VectorCopy(rule->normal,out->trace.plane.normal);
    for (axis=0;axis<3;++axis) out->trace.endpos[axis]=(float)((double)request->start[axis]+
        ((double)request->end[axis]-request->start[axis])*rule->fraction);
    if (out->trace.fraction<0) {
        out->part.kind=COD1_LOCATION_SURFACE;
        out->part.actor=(cod1SpatialActorKey_t){7,13,SLOT+1,19};
        out->part.topology=23;
    }
}

static void ForecastTestFile(const char *path) {
    FILE *f=NULL;
    gentity_t before;
    GscEntityRef handle;
    C1ForecastInput input={0};
    cod1NativeGrenadeForecast_t out={0};
    unsigned i;
    assert(!fopen_s(&f,path,"rb") && fread(&input,sizeof(input),1,f)==1);
    forecastCount=input.count;
    assert(forecastCount<=16 && fread(forecastRules,sizeof(*forecastRules),forecastCount,f)==forecastCount);
    assert(!fclose(f));
    handle=reset(0,qfalse);
    g_entities[SLOT].nextthink=level.time+input.duration;
    g_entities[SLOT].s.pos.trType=input.gravity ? TR_GRAVITY : TR_LINEAR;
    g_entities[SLOT].s.eFlags=input.bounce==2?EF_BOUNCE_HALF:input.bounce==1?EF_BOUNCE:0;
    g_entities[SLOT].s.pos.trTime=level.time;
    g_entities[SLOT].s.pos.trDelta[0]=input.speed;
    VectorSet(g_entities[SLOT].r.currentOrigin,90,60,30);
    memcpy(&before,g_entities+SLOT,sizeof(before));
    forecastFixture=1;
    assert(G_Cod1NativeGrenadeForecast(&handle,qtrue,&out));
    assert(!memcmp(&before,g_entities+SLOT,sizeof(before)) && !worldCalls);
    printf("%d %d %.9g %.9g %.9g %u\n",out.returnTime,out.sampleTime,
        out.origin[0],out.origin[1],out.origin[2],traceCalls);
    for (i=0;i<traceCalls;++i) {
        const cod1LocationTraceRequest_t *ray=forecastRays+i;
        printf("%u %.9g %.9g %.9g %.9g %.9g %.9g\n",ray->mask,
            ray->start[0],ray->start[1],ray->start[2],ray->end[0],ray->end[1],ray->end[2]);
    }
}

static void ForecastFailure(void) {
    GscEntityRef handle=reset(0,qfalse);
    cod1NativeGrenadeForecast_t untouched,out;
    memset(&untouched,0xa5,sizeof(untouched));
    memcpy(&out,&untouched,sizeof(out));
    g_entities[SLOT].s.pos.trTime=level.time;
    g_entities[SLOT].nextthink=level.time+250;
    forecastCount=0;
    forecastFixture=1;
    mode=CHANGE_ON_TRACE;
    assert(!G_Cod1NativeGrenadeForecast(&handle,qtrue,&out) && traceCalls==1);
    assert(!memcmp(&untouched,&out,sizeof(out)));
    forecastFixture=0;
}
