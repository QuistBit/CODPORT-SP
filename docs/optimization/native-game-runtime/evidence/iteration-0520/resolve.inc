/* The map owns a bounded model string table and a separate server bank.
 * A consumer owns only its lease and the publication of a table index. */
enum { C1MR_READ, C1MR_VERIFY, C1MR_CREATE, C1MR_COMMIT };
typedef int (*C1MapModelGate)(void *,int);
static int MapModelReadString(uint32_t index,char *text,C1MapModelGate gate,void *owner){
    memset(text,0xa5,MAX_STRING_CHARS);
    trap_GetConfigstring(CS_MODELS+index,text,MAX_STRING_CHARS);
    return gate(owner,C1MR_READ)&&memchr(text,0,MAX_STRING_CHARS)!=NULL;
}
static int MapModelResolve(const cod1ModelPrecache_t *request,C1MapModelGate gate,void*owner,
                          cod1ModelResourceReference_t *resource,char *nativeName){
    char text[MAX_STRING_CHARS];
    uint32_t index;
    int found=0,status,slot;
    for(index=1;index<MAX_MODELS;++index){
        if(!MapModelReadString(index,text,gate,owner))return 0;
        if(!text[0])break;
        if(!Q_stricmp(text,request->name)){found=1;break;}
    }
    if(index==MAX_MODELS||(!found&&!gate(owner,C1MR_CREATE)))return 0;
    status=ActorModelQuery(0,request->name,resource);
    if(!gate(owner,C1MR_READ))return 0;
    if(status!=1){
        if(status!=COD1_PRECACHE_UNAVAILABLE||!gate(owner,C1MR_CREATE))return 0;
        slot=trap_Cod1ModelPrecache(request);
        if(!gate(owner,C1MR_VERIFY)||slot<1||slot>COD1_PRECACHE_MODELS)return 0;
        if(ActorModelQuery((uint32_t)slot,request->name,resource)!=1||!gate(owner,C1MR_READ))return 0;
    }
    if(!MapModelReadString(index,text,gate,owner))return 0;
    if(text[0]?Q_stricmp(text,request->name)!=0:found)return 0;
    if(!ActorModelValidateResource(resource)||!gate(owner,C1MR_READ))return 0;
    if(!text[0]){
        if(!gate(owner,C1MR_CREATE))return 0;
        /* The phase check may call the VM owner. Never overwrite another
         * publisher if that call changed the vacancy or retired the scene. */
        if(!MapModelReadString(index,text,gate,owner)||text[0]||
           !ActorModelValidateResource(resource)||!gate(owner,C1MR_READ))return 0;
        trap_SetConfigstring(CS_MODELS+index,request->name);
        if(!gate(owner,C1MR_VERIFY)||!MapModelReadString(index,text,gate,owner)||
           strcmp(text,request->name))return 0;
    }
    /* Resource validation and SV_GetConfigstring are pure in this build. */
    if(!Cod1PrecacheNameBytes(text,1,MAX_QPATH)||!ActorModelValidateResource(resource)||
       !gate(owner,C1MR_READ))return 0;
    strcpy(nativeName,text);return (int)index;
}
typedef struct {const cod1ActorLease_t *lease;int spawning,methodOwned;} C1ActorModelScope;
static int ActorMapModelGate(void *context,int action){
    C1ActorModelScope *c=context;
    if(action==C1MR_CREATE&&!c->spawning&&
       !(c->methodOwned&&G_Cod1MapModelStarting(c->lease->entity.epoch)))return 0;
    return ActorModelStage(c->lease,c->spawning);
}
