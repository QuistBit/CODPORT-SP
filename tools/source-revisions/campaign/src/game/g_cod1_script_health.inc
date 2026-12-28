/* Sole owner g_spawn.c. Immediate script dispatch of GAME rows 67..69.
 * The health mask is shared with placed kits. No BSP birth, variables,
 * delayed think or weapon interaction slot is synthesized here. */
int G_Cod1ScriptHealthInstall(const GscEntityRef *input,gitem_t *item,int modelSlot,
    const float point[3],int flags) {
    GscEntityRef ref;
    C1PathEntityRecord *r;
    C1HealthMask *h;
    gentity_t *e;
    const char *model;
    int index=Cod1HealthItemIndex(item),i;
    if(!input||!point||!g_cod1MapEntities||level.spawning||level.restarted||
       index<=0||modelSlot<=0||modelSlot>=MAX_MODELS||(flags!=0&&flags!=1))return 0;
    ref=*input;
    if(!G_Cod1EntitySameAllocation(&ref)||ref.slot<MAX_CLIENTS||ref.slot>=ENTITYNUM_MAX_NORMAL||
       G_Cod1ItemLifecycleOwns(&ref))return 0;
    e=g_entities+ref.slot;r=cod1PathEntities+ref.slot;h=cod1HealthMasks+ref.slot;
    model=Cod1HealthModel(e->classname);
    if(!model||!item->classname||strcmp(item->classname,e->classname)||item->giType!=IT_HEALTH||
       e->client||e->r.linked||e->r.bmodel||e->r.contents||e->item||e->model||e->targetname||
       e->flags||e->think||e->nextthink||e->touch||e->use||e->die||e->takedamage||
       e->s.eType!=ET_GENERAL||e->physicsObject||e->neverFree||e->scriptName||
       e->scriptEvents||e->numScriptEvents||e->scriptStatus.scriptEventIndex!=-1||
       e->scriptStatus.scriptFlags||e->count||e->wait||e->random||
       ((r->birth||r->present)&&!memcmp(&r->entity,&ref,sizeof(ref))))return 0;
    for(i=0;i<3;i++)if(!isfinite(point[i]))return 0;
    memset(r,0,sizeof(*r));memset(h,0,sizeof(*h));
    r->entity=ref;r->kind=8;r->birth=C1_HEALTH_SCRIPT_START;r->nativeContents=0x407c0108u;
    h->script=1;h->item=*item;h->itemIndex=index;h->modelIndex=modelSlot;
    memcpy(h->classText,e->classname,strlen(e->classname)+1);
    memcpy(h->modelText,model,strlen(model)+1);
    RegisterItem(item);
    e->item=item;e->model=(char*)model;e->s.modelindex2=modelSlot;
    e->spawnflags=flags;e->physicsBounce=0.5f;
    VectorCopy(point,e->s.origin);
    h->phase=1;h->snapshot=*e;
    FinishSpawningItem(e);
    return G_Cod1EntitySameAllocation(&ref)&&h->script&&h->phase==4&&
        Cod1HealthCurrent(&ref);
}

/* No configstring trap during delete. The caller also holds the ordinary
 * entity owner. Only a genuinely script-created kit may use the pose writer. */
int G_Cod1ScriptHealthOwner(const GscEntityRef *ref) {
    const C1PathEntityRecord *r;
    if(!G_Cod1EntitySameAllocation(ref))return 0;
    r=cod1PathEntities+ref->slot;
    return r->kind==8&&!memcmp(&r->entity,ref,sizeof(*ref))&&cod1HealthMasks[ref->slot].script;
}
int G_Cod1ScriptHealthBody(const GscEntityRef *ref) {
    const C1HealthMask *h;
    const C1PathEntityRecord *r;
    if(!G_Cod1ScriptHealthOwner(ref)||cod1HealthReadBusy||!G_Cod1PathHealthDataCurrent(ref))return 0;
    r=cod1PathEntities+ref->slot;h=cod1HealthMasks+ref->slot;
    return r->birth==3&&r->present&&h->phase==4&&r->nativeContents==0x407c0108u&&
        Cod1HealthSnapshotMatches(g_entities+ref->slot,h);
}

int G_Cod1ScriptHealthPose(const GscEntityRef *input,const float value[3],int angle) {
    GscEntityRef ref;
    C1PathEntityRecord *r;
    C1HealthMask *h;
    gentity_t *e,expected;
    vec3_t copy;
    int i,now=level.time;
    if(!input||!value||level.spawning||level.restarted||(angle!=0&&angle!=1)||
       G_Cod1EntityStorageProtected(value,sizeof(copy)))return 0;
    ref=*input;
    for(i=0;i<3;i++){if(!isfinite(value[i]))return 0;copy[i]=value[i];}
    if(!G_Cod1ScriptHealthBody(&ref)||!Cod1HealthCurrent(&ref)||
       memcmp(input,&ref,sizeof(ref))||memcmp(value,copy,sizeof(copy))||level.time!=now)return 0;
    r=cod1PathEntities+ref.slot;h=cod1HealthMasks+ref.slot;e=g_entities+ref.slot;
    /* Invalidate before the link. A reentrant setter cannot publish an
     * unrelated body after a callback, even if the slot is recycled. */
    r->present=0;
    if(angle){G_SetAngle(e,copy);VectorCopy(copy,e->s.angles);}
    else{G_SetOrigin(e,copy);VectorCopy(copy,e->s.origin);}
    expected=*e;
    trap_LinkEntity(e);
    if(!G_Cod1EntitySameAllocation(&ref)||!e->r.linked||level.time!=now||level.restarted||
       r->present||h->phase!=4||!G_Cod1ScriptHealthOwner(&ref))return 0;
    expected.r.linked=e->r.linked;expected.r.linkcount=e->r.linkcount;
    VectorCopy(e->r.absmin,expected.r.absmin);VectorCopy(e->r.absmax,expected.r.absmax);
    expected.s.solid=e->s.solid;
    if(memcmp(e,&expected,sizeof(expected))||!Cod1HealthResource(&ref)||level.time!=now||
       memcmp(input,&ref,sizeof(ref))||memcmp(value,copy,sizeof(copy)))return 0;
    h->snapshot=*e;r->present=1;return 1;
}
