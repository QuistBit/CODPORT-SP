/* 31A40/31B30 use the optional string getter only after the wrapper's
 * signed timestamp check. The arguments belong to the VM's current call. */
static int ActorFactoryTarget(const GscActorSpawnRequest*q,cod1NativeStaticText_t*target,char*error,size_t cap){
    cod1ActorModelValue_t value={0};
    cod1ActorModelString_t text;
    if(q->arg_count!=1)return 1;
    switch(q->single_kind) {
    case GSC_ACTOR_SPAWN_STRING:
        if(!memchr(q->single_string,0,sizeof(q->single_string)))return 0;
        strcpy(target->text,q->single_string);target->present=1;return 1;
    case GSC_ACTOR_SPAWN_NUMBER:
        if(q->scalar.integer) {
            double n=q->scalar.exact?(double)q->scalar.integer_value:(double)q->scalar.number;
            if(!isfinite(n)||n<INT32_MIN||n>INT32_MAX||n!=trunc(n))return 0;
            value.type=5;value.integer=(int32_t)n;
        }else {value.type=4;value.number=q->scalar.number;}
        break;
    case GSC_ACTOR_SPAWN_VECTOR:
        value.type=3;memcpy(value.vector,q->single_vector,sizeof(value.vector));break;
    default:
        EntityError(error,cap,"spawn optional value cannot be converted to string");return 0;
    }
    if(G_Cod1ActorConvertModelValue(&value,&text,error,cap)!=1)return 0;
    strcpy(target->text,text.string);target->present=1;return 1;
}

typedef struct {
    C1ActorFactory *owner;
    const GscActorSpawnRequest *input;
    const cod1SpawnerSnapshot_t *source;
    int count,now,previous,frame,initializing;
    GscEntityRef viewer;
    vec3_t eye;
} ActorSpawnQuery;

/* The original spawner remains unlinked. Losing its allocation, the exact
 * call, its position, a view sample or the GAME frame invalidates the query. */
static int ActorSpawnQueryCurrent(const ActorSpawnQuery *q) {
    C1ActorFactory *f=q->owner;
    const GscEntityRef *ref=&f->request.spawner;
    vec3_t eye;
    if(level.time!=q->now||level.previousTime!=q->previous||level.framenum!=q->frame||
       !ActorFactoryPrepareCurrent(f)||!gsc_session_spawn_call_current(f->session,f->id,q->input,q->now)||
       q->initializing!=gsc_session_model_starting(f->session,f->id,q->now)||
       g_entities[ref->slot].count!=q->count||
       memcmp(g_entities[ref->slot].r.currentOrigin,q->source->origin,sizeof(vec3_t)))return 0;
    return !q->viewer.epoch||(ActorPlayerEye(&q->viewer,eye)&&!memcmp(eye,q->eye,sizeof(eye)));
}

/* 13F00 uses the spatial service's area order. The native signed check
 * pm_type < 4 includes normal, linked and both special movement modes.
 * In this host PM_DEAD is 3. Do not compare the two enum layouts as numbers. */
static int ActorSpawnArea(ActorSpawnQuery*q) {
    cod1SpatialAreaQuery_t area={0},sent;
    int slots[MAX_GENTITIES],i,count=-1;
    area.version=COD1_SPATIAL_VERSION;area.bytes=sizeof(area);
    area.contentsMask=UINT32_C(0x0200c000);
    for(i=0;i<3;i++) {
        const double x=q->source->origin[i];
        area.mins[i]=C1TeleportFloat(x+(i==2?0:-15));
        area.maxs[i]=C1TeleportFloat(x+(i==2?72:15));
    }
    sent=area;
    if(trap_Cod1SpatialArea(&sent,slots,MAX_GENTITIES,&count)!=COD1_SPATIAL_OK||
       count<0||count>MAX_GENTITIES||memcmp(&sent,&area,sizeof(area))||!ActorSpawnQueryCurrent(q))return -1;
    for(i=0;i<count;i++) {
        int n=slots[i];
        const gentity_t*e;
        GscEntityRef ref;
        if(n<0||n>=ENTITYNUM_WORLD||n>=level.num_entities)return -1;
        e=g_entities+n;
        if(!e->r.linked||!G_Cod1EntityCapture(e,&ref))return -1;
        if(e->client) {
            if(e!=G_Cod1CompletedLocalPlayer())return -1;
            switch(e->client->ps.pm_type) {
            case PM_NORMAL:case PM_NOCLIP:return 0;
            case PM_DEAD:break;
            default:return -1;
            }
        }
        if(cod1ActorByEntity[n]) {
            unsigned index=cod1ActorByEntity[n]-1;
            if(index>=COD1_ACTOR_CAPACITY||!ActorInheritedCertificate(&ref,cod1Actors[index].serial))return -1;
            if(e->health>0)return 0;
        }
    }
    return 1;
}
static int ActorSpawnSample(void*context,const float eye[3],const float sample[3],int*blocked) {
    const ActorSpawnQuery*q=context;
    cod1SpatialTraceQuery_t trace={0},sent;
    trace.version=COD1_SPATIAL_VERSION;trace.bytes=sizeof(trace);trace.contentsMask=1;
    trace.passEntity[0]=(int)q->viewer.slot;
    trace.passEntity[1]=(int)q->source->entity.slot;
    VectorCopy(eye,trace.start);VectorCopy(sample,trace.end);
    sent=trace;
    return trap_Cod1SpatialBoxSight(&sent,blocked)==COD1_SPATIAL_OK&&
           !memcmp(&trace,&sent,sizeof(sent))&&ActorSpawnQueryCurrent(q);
}
/* 6AD50 first tests occupancy even while map main is executing. A genuine
 * synchronous map call skips only the second test. Missing input is distinct
 * from a native NULL, and neither case allocates or consumes a spawn. */
static int ActorFactoryAdmit(C1ActorFactory*f,const GscActorSpawnRequest*input,
                             const cod1SpawnerSnapshot_t*source,int count){
    ActorSpawnQuery q={0};
    cod1SpawnerSnapshot_t after;
    cod1DirectFogVisibility_t fog,end;
    int admitted;
    q.owner=f;q.input=input;q.source=source;q.count=count;
    q.now=level.time;q.previous=level.previousTime;q.frame=level.framenum;
    q.initializing=gsc_session_model_starting(f->session,f->id,q.now);
    if(!C1TeleportFinite(source->origin)||!ActorSpawnQueryCurrent(&q))return -1;
    admitted=ActorSpawnArea(&q);
    if(admitted<0)return -1;
    if(admitted&&!q.initializing){
        c1TeleportResult seen;
        const gentity_t*player=G_Cod1CompletedLocalPlayer();
        if(!player||!G_Cod1EntityCapture(player,&q.viewer)||!ActorPlayerEye(&q.viewer,q.eye)||
           !G_Cod1DirectFogVisibility(&fog)||!ActorSpawnQueryCurrent(&q))return -1;
        seen=C1TeleportVisible(q.eye,source->origin,fog.squared,ActorSpawnSample,&q);
        if(seen==C1_TELEPORT_UNAVAILABLE||!G_Cod1DirectFogVisibility(&end)||memcmp(&fog,&end,sizeof(fog)))return -1;
        admitted=seen==C1_TELEPORT_REFUSED;
    }
    if(!admitted){
        const char*name=g_entities[source->entity.slot].targetname;
        G_DPrintf("Actor spawn '%s' refused by %s.\n",name?name:"",q.viewer.epoch?"player view":"occupancy");
    }
    if(!ActorSpawnQueryCurrent(&q)||!G_Cod1SpawnerRead(&f->request.spawner,&after,NULL,0)||
       memcmp(source,&after,sizeof(after)))return -1;
    return admitted;
}
