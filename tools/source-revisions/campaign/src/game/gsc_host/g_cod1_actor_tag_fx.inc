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

static int ActorTagFxObserve(C1ActorTagFxPin *out,const GscTagFxQuery *q,uint64_t session,int logical) {
    cod1ActorDObjLease_t owner;
    const cod1ActorRecord_t *actor;
    const gentity_t *entity;
    C1MapEyeRead pose;
    C1ActorTagFxPin p;
    if(!q || logical<0 || !session || !q->operation_id || !q->model_present || !q->model_identity ||
       !G_Cod1ScriptFrameEntered() || !G_Cod1GscNativeCampaignActive() ||
       !ActorGenericMapMatches(&cod1GenericMapOwner) || cod1GenericMapOwner.id!=session ||
       q->entity.epoch!=cod1GenericMapOwner.epoch || cod1NativeDObjEnabled ||
       !G_Cod1ActorCaptureDObj(&q->entity,&owner,NULL,0) ||
       q->model_identity!=owner.topologySerial ||
       !ActorMapEyeRead(&owner.lease,level.time,&pose,0))return 0;
    actor=cod1Actors+owner.lease.actorIndex;
    entity=g_entities+q->entity.slot;
    if(!actor->alive || actor->motion.busy || actor->dobj.summary.skippedCount ||
       actor->dobj.summary.modelCount!=actor->modelComposition.descriptorCount)return 0;
    memset(&p,0,sizeof(p));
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
        ActorTagFxObserve(pin,q,session,logical);
}
int G_Cod1ActorTagFxCurrent(const C1ActorTagFxPin *pin,const GscTagFxQuery *q) {
    C1ActorTagFxPin current;
    return pin && ActorTagFxObserve(&current,q,pin->session,pin->logical) &&
        !memcmp(pin,&current,sizeof(current));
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
    if(!G_Cod1EntityTagFxQuery(NULL,pin->logical,&lookup,NULL,0) ||
       memcmp(q,&before,sizeof(before)) || !G_Cod1ActorTagFxCurrent(pin,q))return 0;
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
        if(r.pin.partial || !ActorPoseReadBegin(&r.request.entity,r.pin.now,&prior))return 0;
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
