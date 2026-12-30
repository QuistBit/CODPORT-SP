/* GAME 31210/312C0/313E0. The ordered GAME list retains even rows
 * omitted by the DObj for a missing tag. Only the transaction owner
 * publishes this copied list, together with the corresponding topology. */
typedef struct {
    uint32_t method;
    const GscStringCastValue *args;
    int argc;
    char *error;
    size_t size;
    char duplicate[384];
} ScriptPartsArgs;
static int ScriptPartsPlan(void *context,cod1ScriptParts_t *list,int (*guard)(void *),void *owner) {
    ScriptPartsArgs *op=context;
    uint32_t method=op->method;
    const GscStringCastValue *args=op->args;
    char *error=op->error;
    int argc=op->argc;
    size_t size=op->size;
    cod1ScriptParts_t next=*list;
    cod1ActorModelString_t name,tag;
    unsigned i;
    int duplicate=0;
    char model[128]={0},lower[COD1_DOBJ_NAME_MAX]={0},message[384];
    if (next.count>=COD1_DOBJ_MODELS_MAX) return 0;
    if (method==GSC_ENTITY_METHOD_DETACH_ALL) {
        memset(&next,0,sizeof(next));
    } else {
        unsigned found=next.count;
        int valid=1;
        if (method!=GSC_ENTITY_METHOD_ATTACH && method!=GSC_ENTITY_METHOD_DETACH) return 0;
        if (!argc) { EntityError(error,size,"parameter 1 does not exist");return 0; }
        if (G_Cod1ActorConvertModelValue(args,&name,error,size)!=1 ||
            strlen(name.string)>=sizeof(model)) return 0;
        strcpy(model,name.string);
        memset(&tag,0,sizeof(tag));
        if (argc>1 && G_Cod1ActorConvertModelValue(args+1,&tag,error,size)!=1) return 0;
        if (strlen(tag.string)>=sizeof(lower)) return 0;
        for (i=0;tag.string[i];++i) {
            unsigned char c=(unsigned char)tag.string[i];
            if (c<32 || c>126) return 0;
            lower[i]=(char)(c>='A' && c<='Z' ? c+32 : c);
        }
        /* Original 44A90 compares the registered spelling, ignoring case,
         * only for the same lower-case tag. Do not register on a miss
         * in detach, or when all seven slots are occupied. */
        for (i=0;i<next.count;++i) {
            const cod1ScriptPart_t *p=next.part+i;
            char registered[MAX_STRING_CHARS]={0};
            if (strcmp(p->tag,lower)) continue;
            if (!p->index || p->index>=MAX_MODELS) { valid=0;break; }
            trap_GetConfigstring(CS_MODELS+p->index,registered,sizeof(registered));
            if (!guard(owner)) return 0;
            if (!memchr(registered,0,sizeof(registered)) || strcmp(registered,p->path)) return 0;
            if (!Q_stricmp(registered,model)) { found=i;break; }
        }
        if (valid && found<next.count) {
            memmove(next.part+found,next.part+found+1,(next.count-found-1)*sizeof(next.part[0]));
            memset(next.part+--next.count,0,sizeof(next.part[0]));
            duplicate=method==GSC_ENTITY_METHOD_ATTACH;
        } else if (valid && method==GSC_ENTITY_METHOD_DETACH) {
            snprintf(message,sizeof(message),"failed to detach model '%s' from tag '%s'",model,tag.string);
            EntityError(error,size,message);valid=0;
        } else if (valid && next.count==COD1_DOBJ_MODELS_MAX-1) {
            EntityError(error,size,"maximum attached models exceeded");valid=0;
        } else if (valid) {
            cod1ScriptPart_t *p=next.part+next.count;
            const char *path=NULL;
            int index=G_Cod1ScriptModelResolve(model,&path);
            if (!guard(owner)) return 0;
            if (index<=0 || index>=MAX_MODELS || !path ||
                strlen(path)>=sizeof(p->path) || strcmp(path,model)) valid=0;
            else {
                p->index=(unsigned)index;
                strcpy(p->path,path);strcpy(p->tag,lower);++next.count;
            }
        }
        if (!valid) return 0;
        if (duplicate) snprintf(op->duplicate,sizeof(op->duplicate),
            "model '%s' already attached to tag '%s'",model,tag.string);
    }
    *list=next;
    return 1;
}

typedef struct {
    const GscEntityRef *ref;
    ScriptModelThreadOwner *r;
    uint64_t lease,revision;
    int now,frame;
    int (*current)(void *);
    void *map;
} ScriptPartsRead;
static int ScriptPartsGuard(void *context) {
    ScriptPartsRead *l=context;
    ScriptModelThreadOwner *r=l->r;
    return r->loading && r->editing && !memcmp(&r->owner,l->ref,sizeof(*l->ref)) &&
        r->tree.key.lease==l->lease && r->tree.revision==l->revision &&
        level.time==l->now && level.framenum==l->frame && G_Cod1ScriptFrameEntered() &&
        ScriptTreeOwnerCurrent(l->ref) && l->current(l->map);
}
static int ScriptPartsApply(const GscEntityRef *ref,ScriptModelThreadOwner *r,
        ScriptPartsArgs *op,int (*current)(void *),void *map) {
    cod1ScriptParts_t next=r->parts;
    int now=level.time,frame=level.framenum;
    uint64_t lease=r->tree.key.lease,revision=r->tree.revision;
    ScriptPartsRead l={ref,r,lease,revision,now,frame,current,map};
    int planned;
    r->loading=1;
    planned=ScriptPartsPlan(op,&next,ScriptPartsGuard,&l);
    if (!r->loading || !r->editing || memcmp(&r->owner,ref,sizeof(*ref)) ||
        r->tree.key.lease!=lease) return 0;
    r->loading=0;
    if (!planned) return 0;
    if (!r->editing || r->tree.key.lease!=lease || r->tree.revision!=revision ||
        level.time!=now || level.framenum!=frame || level.restarted ||
        !ScriptSetModelReady(ref,r) || !current(map)) return 0;
    if (!lease && !ScriptTreeBeginLease(ref,r)) return 0;
    /* 313E0 always calls 448F0. A duplicate attach removes the old
     * descriptor and refreshes the model BEFORE the script error. */
    ActorNativeStaticInvalidateSource(ref);
    r->parts=next;
    if (!ScriptTreeRefresh(ref,r) || !current(map)) return 0;
    return 1;
}

int G_Cod1CampaignEntityMethod(const GscEntityRef *input,uint32_t method,
        const GscStringCastValue *args,int argc,char *error,size_t size,
        int (*current)(void *),void *map) {
    GscEntityRef ref;
    ScriptModelThreadOwner *r;
    ScriptPartsArgs op={method,args,argc,error,size,{0}};
    int ok;
    if (!input || argc<0 || argc>GSC_NATIVE_MAX_ARGS || (argc && !args) ||
        !ActorArguments(input,sizeof(*input),NULL,0,error,size) ||
        !ActorArguments(args,(size_t)argc*sizeof(*args),NULL,0,error,size) ||
        input->slot>=MAX_GENTITIES) return 0;
    ref=*input;r=scriptModelThreads+ref.slot;
    if (G_Cod1EntitySameAllocation(&ref) && g_entities[ref.slot].classname &&
        !strcmp(g_entities[ref.slot].classname,"script_vehicle")) {
        if (!G_Cod1VehicleChangeParts(&ref,ScriptPartsPlan,&op,current,map,error,size)) return 0;
        ActorNativeStaticInvalidateSource(&ref);
        if (op.duplicate[0]) { EntityError(error,size,op.duplicate);return 0; }
        return 1;
    }
    /* BSP script models can be dressed before UseAnimTree. Establish
     * an owned DObj from the map constructor, never from a classname. */
    if (!r->born || memcmp(&ref,&r->owner,sizeof(ref))) {
        if (!G_Cod1PlacedModelThreadCurrent(&ref,ref.generation) ||
            ScriptModelThreadKind(g_entities+ref.slot)!=1)
            return ActorScriptMethod(NULL,input,method,args,argc,error,size);
        if (!current || !current(map) || level.restarted ||
            !G_Cod1ScriptTreeSelectAcquire(&ref,1)) return 0;
    }
    if (!current || !current(map) || level.restarted || r->editing ||
        (r->kind!=1 && r->kind!=SCRIPT_TREE_PLACED) || !ScriptSetModelReady(&ref,r)) return 0;
    r->editing=1;
    ok=ScriptPartsApply(&ref,r,&op,current,map);
    if (memcmp(&ref,&r->owner,sizeof(ref)) || !r->editing) return 0;
    r->editing=0;
    if (ok && op.duplicate[0]) { EntityError(error,size,op.duplicate);return 0; }
    return ok;
}
