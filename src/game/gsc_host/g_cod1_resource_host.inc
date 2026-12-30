/* R108 original precache table effects. Client registration is asynchronous;
 * successful publication is not an acknowledgment of a renderer handle. */
static int gscTestResourceInitialization;
static char gscTestResourceValidated[MAX_MODELS][MAX_QPATH];
static int GscTestResourceCurrent(uint64_t id) {
    return gscTestResourceInitialization && id && id==gscTestId &&
        (gscTestEntityMode==15 || gscTestEntityMode==16 || gscTestEntityMode==17 || gscTestEntityMode==18||(gscTestEntityMode==19 || gscTestEntityMode==20 || gscTestEntityMode==21 || (gscTestEntityMode==22 || gscTestEntityMode==23 || gscTestEntityMode==24 || gscTestEntityMode==25 || (gscTestEntityMode==26 || (gscTestEntityMode==27 || (gscTestEntityMode==28 || (gscTestEntityMode==29 || (gscTestEntityMode==30 || (gscTestEntityMode==31 || (gscTestEntityMode==32 || (gscTestEntityMode==33 || (gscTestEntityMode==34 || gscTestEntityMode==35 || gscTestEntityMode==36 || gscTestEntityMode==37 || gscTestEntityMode==38 || gscTestEntityMode==39 || (gscTestEntityMode==40||(gscTestEntityMode==41||(gscTestEntityMode==42||gscTestEntityMode==43))))))))))))))) && !gscTestStopRequested && G_Cod1MapEntities() &&
        g_gametype.integer==GT_SINGLE_PLAYER && !level.restarted &&
        GscTestModuleReadCurrent();
}
/* GAME 44560 is shared by precacheShader, setShader and setClock.
 * Index zero stays empty. New names may be allocated only during startup.
 * Shader registration by CGAME happens after configstring publication. */
static int GscTestShaderIndex(const char *text,size_t bytes,int (*current)(void *),
    void *context,char *error,size_t capacity) {
    char name[MAX_STRING_CHARS],registered[MAX_STRING_CHARS];
    int i,initializing=gscTestResourceInitialization;
    if(!current||bytes>sizeof(name)||!Cod1PrecacheNameBytes(text,0,bytes)) {
        GscTestError(error,capacity,"invalid shader name");return 0;
    }
    strcpy(name,text);
    if(!current(context)||initializing!=gscTestResourceInitialization)goto stale;
    for(i=1;i<MAX_COD1_SHADERS;i++) {
        trap_GetConfigstring(CS_COD1_SHADERS+i,registered,sizeof(registered));
        if(!current(context)||initializing!=gscTestResourceInitialization)goto stale;
        if(!registered[0])break;
        if(!Q_stricmp(registered,name))return i;
    }
    if(i==MAX_COD1_SHADERS) {
        GscTestError(error,capacity,"shader configstring table full");return 0;
    }
    if(!initializing) {
        GscTestError(error,capacity,"shader not precached before end of map initialization");return 0;
    }
    trap_SetConfigstring(CS_COD1_SHADERS+i,name);
    if(!current(context)||!gscTestResourceInitialization)goto stale;
    trap_GetConfigstring(CS_COD1_SHADERS+i,registered,sizeof(registered));
    if(!current(context)||!gscTestResourceInitialization||strcmp(registered,name))goto stale;
    return i;
stale:
    GscTestError(error,capacity,"shader table, owner or startup phase changed");return 0;
}
static int GscTestShaderResourceCurrent(void *context) {
    return GscTestResourceCurrent(*(const uint64_t *)context);
}
static int GscTestResourceShader(void *user,uint64_t id,int logicalMs,
    const GscResourceEvent *event,char *error,size_t capacity) {
    (void)user;
    if(!event||logicalMs<0||event->kind!=GSC_RESOURCE_SHADER||!GscTestResourceCurrent(id)){
        GscTestError(error,capacity,"precacheshader requires map initialization");return 0;
    }
    return GscTestShaderIndex(event->name,sizeof(event->name),
        GscTestShaderResourceCurrent,&id,error,capacity)>0;
}
static int GscTestResourceModel(void *user,uint64_t id,int logicalMs,
    const GscResourceEvent *event,char *error,size_t capacity) {
    char name[MAX_QPATH],registered[MAX_STRING_CHARS];
    int i;
    (void)user;
    if (!event || logicalMs<0 || event->kind!=GSC_RESOURCE_MODEL ||
        !GscTestResourceCurrent(id)) goto refuse;
    if(!event->name[0])return 1;
    if(!Cod1PrecacheNameBytes(event->name,1,sizeof(name)))goto refuse;
    strcpy(name,event->name);
    for(i=1;i<MAX_MODELS;++i) {
        trap_GetConfigstring(CS_MODELS+i,registered,sizeof(registered));
        if(!GscTestResourceCurrent(id))goto refuse;
        if(!registered[0])break;
        if(!Q_stricmp(registered,name)) {
            if(!Q_stricmp(gscTestResourceValidated[i],name))return 1;
            /* Older port producers can publish a model CS without loading a
             * server resource. Verify/acquire such an inherited entry once;
             * a CS name alone is never accepted as a genuine loaded model. */
            break;
        }
    }
    if(i==MAX_MODELS)goto refuse;
    {
        cod1ModelPrecache_t request;
        memset(&request,0,sizeof(request));request.version=COD1_PRECACHE_VERSION;
        request.bytes=sizeof(request);strcpy(request.name,name);
        if(trap_Cod1ModelPrecache(&request)<=0 || !GscTestResourceCurrent(id))goto refuse;
        trap_GetConfigstring(CS_MODELS+i,registered,sizeof(registered));
        if(!GscTestResourceCurrent(id))goto refuse;
        if(registered[0]) {
            if(Q_stricmp(registered,name))goto refuse;
            strcpy(gscTestResourceValidated[i],name);return 1;
        }
    }
    trap_SetConfigstring(CS_MODELS+i,name);
    if(!GscTestResourceCurrent(id))goto refuse;
    strcpy(gscTestResourceValidated[i],name);
    return 1;
refuse:
    GscTestError(error,capacity,
        "precachemodel resource unavailable, invalid/full table or initialization changed");return 0;
}
