/* Native map actor PlayFxOnTag. Bind the animation view at MODEL and
 * retain the existing token spelling. Sample one world matrix at publish.
 * An ordinary script getter has a distinct Session owner and is not run. */
typedef struct {
    C1ActorTagFxPin pin;
    GscTagFxQuery request;
    const C1ActorTagFxPin *source;
    const GscTagFxQuery *borrowed;
    const C1ActorPoseRead *prior;
    int (*current)(void *);
    void *context;
} C1ActorTagFxRead;

/* A death notification can emit effects on both sides of SET 6. The
 * outgoing MAIN and the first death blend have distinct pose leases.
 * The ordinary DObj entry points continue to require a live actor. */
static int ActorTagFxDeathLease(const GscEntityRef *ref,cod1ActorLease_t *lease){
    if(ActorMapPendingTagLease(ref,lease))return 1;
    return ActorMapDeathBlendLease(ref,lease)?C1_POSE_DEATH_BLEND:0;
}
static int ActorDeathFxCurrent(const cod1ActorLease_t *lease,uint64_t serial) {
    cod1ActorLease_t current;
    return serial&&serial!=UINT64_MAX&&ActorTagFxDeathLease(&lease->entity,&current)&&
        !memcmp(&current,lease,sizeof(current))&&ActorHiddenTopology(lease,0,1)&&
        ActorDObjSummaryCurrent(cod1Actors+lease->actorIndex,serial);
}
static int ActorTagFxObserve(C1ActorTagFxPin *out,const GscTagFxQuery *q,uint64_t session,int logical,int deathMode) {
    cod1ActorDObjLease_t owner;
    const cod1ActorRecord_t *actor;
    const gentity_t *entity;
    C1MapEyeRead pose;
    C1ActorTagFxPin p;
    if(!q || logical<0 || !session || !q->operation_id || !q->model_present || !q->model_identity ||
       !G_Cod1ScriptFrameEntered() || !G_Cod1GscNativeCampaignActive() ||
       !ActorGenericMapMatches(&cod1GenericMapOwner) || cod1GenericMapOwner.id!=session ||
       q->entity.epoch!=cod1GenericMapOwner.epoch || cod1NativeDObjEnabled)return 0;
    if(deathMode){
        if(ActorTagFxDeathLease(&q->entity,&owner.lease)!=deathMode||
           !ActorDeathFxCurrent(&owner.lease,q->model_identity))return 0;
        owner.topologySerial=q->model_identity;
    }else if(!G_Cod1ActorCaptureDObj(&q->entity,&owner,NULL,0))return 0;
    if(q->model_identity!=owner.topologySerial ||
       !ActorMapEyeRead(&owner.lease,level.time,&pose,0))return 0;
    actor=cod1Actors+owner.lease.actorIndex;
    entity=g_entities+q->entity.slot;
    if(!!actor->alive==!!deathMode || actor->motion.busy || actor->dobj.summary.skippedCount ||
       actor->dobj.summary.modelCount!=actor->modelComposition.descriptorCount)return 0;
    memset(&p,0,sizeof(p));
    if(deathMode){
        const cod1ActorScriptedController_t *m=&actor->scriptedController;
        /* A script clip retains its original SELECT while its pose
         * advances. After lethal EXIT 9 the released clip must still
         * match that selection and tree. The eye read above checks
         * the pose clock independently of the clip's start frame. */
        if(!m->selectionSerial||!m->revision||m->actorSerial!=owner.lease.serial||
           !m->lastSelectionFrame||m->lastSelectionFrame>pose.frame||
           (pose.frame-m->lastSelectionFrame>1&&
            (deathMode!=1||!ActorMapScriptedDeathReady(&owner.lease,actor,pose.frame))))return 0;
        p.deathMode=deathMode;p.deathSelection=m->selectionSerial;p.deathRevision=m->revision;
    }
    p.logical=logical;p.session=session;p.early=cod1GenericMapOwner.early;p.program=cod1GenericMapOwner.program;
    p.operation=q->operation_id;p.index=q->index;p.epoch=q->entity.epoch;
    p.slot=q->entity.slot;p.generation=q->entity.generation;
    p.lease=owner.lease.serial;p.actorIndex=owner.lease.actorIndex;
    p.topology=owner.topologySerial;p.models=actor->dobj.summary.modelCount;
    p.bones=actor->dobj.summary.boneCount;
    p.now=level.time;p.gameFrame=level.framenum;
    p.frame=pose.frame;p.tree=pose.tree;p.record=pose.record;p.identity=pose.identity;
    p.bank=pose.bank;p.initTask=pose.initTask;p.initRevision=pose.initRevision;
    p.poseTime=pose.tick;p.poseFrame=pose.gameFrame;p.partial=pose.partial;
    memcpy(p.origin,entity->r.currentOrigin,sizeof(p.origin));
    memcpy(p.angles,entity->r.currentAngles,sizeof(p.angles));
    *out=p;
    return 1;
}
int G_Cod1ActorTagFxBind(C1ActorTagFxPin *pin,const GscTagFxQuery *q,uint64_t session,int logical) {
    return pin && q && q->phase==GSC_TAG_FX_MODEL && q->bone_index==-1 &&
        ActorGoalBuffers(q,sizeof(*q),pin,sizeof(*pin),NULL,0) &&
        ActorTagFxObserve(pin,q,session,logical,0);
}
int G_Cod1ActorTagFxCurrent(const C1ActorTagFxPin *pin,const GscTagFxQuery *q) {
    C1ActorTagFxPin current;
    return pin && ActorTagFxObserve(&current,q,pin->session,pin->logical,pin->deathMode) &&
        !memcmp(pin,&current,sizeof(current));
}
/* Zero leaves live actors, vehicles and script models to their provider.
 * Once a dying actor is identified, provider failure is final. */
int G_Cod1ActorDeathFxModel(C1ActorTagFxPin *pin,GscTagFxQuery *q,uint64_t session,int logical) {
    cod1ActorLease_t lease;
    cod1DObjQueryResult_t result;
    GscTagFxQuery before,copy;
    C1ActorTagFxPin observed;
    if(!pin||!q||!ActorGoalBuffers(q,sizeof(*q),pin,sizeof(*pin),NULL,0)||
       q->phase!=GSC_TAG_FX_MODEL||!tag_fx_query_valid(q))return -1;
    const int deathMode=ActorTagFxDeathLease(&q->entity,&lease);
    if(!deathMode)return 0;
    before=copy=*q;
    copy.model_present=1;copy.model_identity=cod1Actors[lease.actorIndex].dobj.summary.topologySerial;
    if(!ActorTagFxObserve(&observed,&copy,session,logical,deathMode)||
       !ActorDObjQueryRead(&lease,copy.model_identity,COD1_DOBJ_QUERY_MODEL,copy.tag,
                           &result,NULL,0,ActorDeathFxCurrent)||
       memcmp(&before,q,sizeof(before))||!G_Cod1ActorTagFxCurrent(&observed,&copy)||
       strlen(result.model)>=sizeof(copy.model_name))return -1;
    memset(copy.model_name,0,sizeof(copy.model_name));
    memcpy(copy.model_name,result.model,strlen(result.model)+1);
    if(!tag_fx_reply_valid(&before,&copy))return -1;
    *q=copy;*pin=observed;return 1;
}
int G_Cod1ActorTagFxBone(const C1ActorTagFxPin *pin,GscTagFxQuery *q) {
    GscTagFxQuery before,lookup;
    unsigned i;
    if(!pin || !q || !ActorGoalBuffers(pin,sizeof(*pin),q,sizeof(*q),NULL,0) ||
       !tag_fx_query_valid(q) || q->phase!=GSC_TAG_FX_BONE ||
       !G_Cod1ActorTagFxCurrent(pin,q))return 0;
    before=lookup=*q;
    /* Same ASCII key as C1AT14_Find. DObj lookup itself is case-sensitive.
     * q->tag and the dictionary always keep the original string. */
    for(i=0;lookup.tag[i];i++)if(lookup.tag[i]>='A' && lookup.tag[i]<='Z')
        lookup.tag[i]=(char)(lookup.tag[i]+('a'-'A'));
    if(pin->deathMode){
        cod1ActorLease_t lease;
        cod1DObjQueryResult_t result;
        if(ActorTagFxDeathLease(&q->entity,&lease)!=pin->deathMode||
           !ActorDObjQueryRead(&lease,pin->topology,COD1_DOBJ_QUERY_BONE,lookup.tag,
                               &result,NULL,0,ActorDeathFxCurrent)||
           strcmp(result.model,lookup.model_name))return 0;
        lookup.bone_index=result.boneIndex;
    }else if(!G_Cod1EntityTagFxQuery(NULL,pin->logical,&lookup,NULL,0))return 0;
    if(memcmp(q,&before,sizeof(before)) || !G_Cod1ActorTagFxCurrent(pin,q))return 0;
    q->bone_index=lookup.bone_index;
    return 1;
}
static int ActorTagFxReadCurrent(void *context) {
    const C1ActorTagFxRead *r=context;
    return r && r->current(r->context)==1 &&
        !memcmp(r->source,&r->pin,sizeof(r->pin)) &&
        !memcmp(r->borrowed,&r->request,sizeof(r->request)) &&
        G_Cod1ActorTagFxCurrent(&r->pin,&r->request);
}
static int ActorTagFxOwned(const C1FActorTagCall *c,uint64_t *bind,int bone) {
    const C1ActorTagFxRead *r=c->context;
    if(!r || c->current!=ActorTagFxReadCurrent || !c->scripted || c->jumper ||
       c->borrowed!=&r->request.entity || c->poseRead!=r->prior || c->now!=r->pin.now ||
       c->lease.actorIndex!=r->pin.actorIndex || c->lease.serial!=r->pin.lease ||
       c->treeOwnerIdentity!=r->pin.identity || c->genericBefore.revision!=r->pin.record ||
       strcmp(c->copiedName,r->request.tag) || (bone>=0 && bone!=r->request.bone_index) ||
       !G_Cod1ActorTagFxCurrent(&r->pin,&r->request))return 0;
    if(bind){*bind=r->pin.bank;return 1;}
    return c->sourcePose==3 && c->sourceRevision==r->pin.bank;
}
int G_Cod1ActorTagFxSample(const C1ActorTagFxPin *pin,const GscTagFxQuery *q,
                          int (*current)(void *),void *context,cod1TagPose_t *out) {
    C1ActorTagFxRead r;
    C1ActorPoseRead prior;
    GscTagFxQuery lookup;
    cod1TagPose_t result;
    float world[16];
    int i;
    if(!pin || !q || !out || !current ||
       !ActorGoalBuffers(pin,sizeof(*pin),out,sizeof(*out),NULL,0) ||
       !ActorGoalBuffers(q,sizeof(*q),out,sizeof(*out),NULL,0) ||
       q->phase!=GSC_TAG_FX_BONE || q->bone_index<0 || (unsigned)q->bone_index>=pin->bones)return 0;
    r.pin=*pin;r.request=*q;r.source=pin;r.borrowed=q;
    r.current=current;r.context=context;r.prior=NULL;
    lookup=r.request;lookup.bone_index=-1;
    if(!ActorTagFxReadCurrent(&r) || !G_Cod1ActorTagFxBone(&r.pin,&lookup) ||
       lookup.bone_index!=r.request.bone_index || !ActorTagFxReadCurrent(&r))return 0;
    /* Read the preceding committed tree only with the pre-Actor receipt. */
    if(r.pin.poseTime!=r.pin.now) {
        if(r.pin.partial || !ActorPoseReadBeginMode(&r.request.entity,r.pin.now,&prior,
                                                  r.pin.deathMode))return 0;
        r.prior=&prior;
    }
    if(!ActorFaceTagMatrixRead(&r.request.entity,r.request.tag,r.pin.now,world,
        ActorTagFxReadCurrent,&r,r.prior) || !ActorTagFxReadCurrent(&r))return 0;
    /* ActorFaceTagMatrixRead already applied the owner transform. */
    for(i=0;i<3;i++)memcpy(result.basis[i],world+4*i,12);
    memcpy(result.origin,world+12,12);
    if(!CT_PoseValid(&result))return 0;
    *out=result;
    return 1;
}
