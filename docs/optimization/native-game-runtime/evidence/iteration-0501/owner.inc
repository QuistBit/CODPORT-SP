/* One key for the body record and the bound model. No Actor lease or
 * simulation permission follows from this key. It is local to GAME. */
typedef struct {
 cod1ActorBankOwner_t bank;
 GscEntityRef entity;
 unsigned slot;
 uint64_t generation,identity,record,tree,model,topology;
 int now;
} C1BodyPoseKey;
static int BodyPoseOwner(const C1BodyPoseKey*k,int phase){
 unsigned i=k->slot;
 const C1GARecord*r;
 const C1BodyModel*m;
 const C1BodyPose*p;
 const c1XAnimTree_t*t;
 const GscEntityRef*ref=&k->entity;
 if(i>=C1MAP_BODY_COUNT||!k->generation||k->generation!=cod1MapTrees.generation||
    !k->identity||!k->tree||!k->record||!k->model||!k->topology||
    !cod1MapTrees.ready||!cod1MapTrees.retained||cod1MapTrees.moving||cod1MapTrees.closing||
    cod1MapTrees.closed[i]||cod1MapTrees.detached[i]||cod1MapReview||cod1DisplacedReview||
    cod1GenericOperation.busy||cod1ActorLookOperation.busy||level.spawning||level.restarted||
    !cod1EntityActive||!cod1EntityReady||level.time!=k->now||k->bank.epoch!=ref->epoch||
    !G_Cod1ActorReserveSettled()||!G_Cod1ActorPlacedMapDataCurrent(&k->bank,C1GA_COUNT-1)||
    !BodyMemberAt(i,ref)||!G_Cod1EntitySameAllocation(ref)||!BodyPoseUnattached(ref)||
    cod1ActorByEntity[ref->slot]||cod1SentientByEntity[ref->slot]||AmmoCandidateOwned(ref))return 0;
 p=cod1MapTrees.pose+i;r=cod1MapTrees.body+i;m=cod1MapTrees.models+i;t=cod1MapTrees.other+i+1;
 return p->phase==phase&&p->tick<=k->now&&
    (phase==C1BODY_POSE_CAPTURED?p->tick==k->now:p->model==k->model&&p->topology==k->topology)&&
    r->nodes&&r->names&&r->notify&&r->notify->ownerIdentity==k->identity&&r->revision==k->record&&
    ActorMapSlotMatches(t)&&t->live&&t->rows&&t->revision==k->tree&&
    !m->busy&&!m->cancelled&&m->tree==k->identity&&m->bank==k->generation&&
    m->key.lease==k->model&&m->model.topologySerial==k->topology&&
    m->key.epoch==ref->epoch&&m->key.generation==ref->generation&&m->key.slot==ref->slot;
}
typedef struct {
 const C1BodyPoseKey*live;
 C1BodyPoseKey key;
 C1BodyPose saved;
 Ground6Provider outer;
 const Ground6Provider*api;
} C1BodyPoseWork;
static int BodyPoseFence(void*ctx,const Ground6Request*request){
 C1BodyPoseWork*w=ctx;
 const gentity_t*e=g_entities+w->key.entity.slot;
 if(cod1MapTrees.poseCancelled||w->outer.current(w->outer.owner,request)!=1||cod1MapTrees.poseCancelled||
    memcmp(w->live,&w->key,sizeof(w->key))||memcmp(w->api,&w->outer,sizeof(w->outer))||
    !BodyPoseOwner(&w->key,C1BODY_POSE_CAPTURED))return 0;
 return !memcmp(cod1MapTrees.pose+w->key.slot,&w->saved,sizeof(w->saved))&&
    !memcmp(e->r.currentOrigin,request->origin,12)&&!memcmp(&e->r.currentAngles[YAW],&request->yaw,4);
}
static int BodyPoseTrace(void*ctx,const Ground6Capsule*q,c1ap14Trace_t*hit){
 C1BodyPoseWork*w=ctx;
 return w->outer.trace(w->outer.owner,q,hit)==1;
}
static int BodyPoseSample(C1BodyPoseWork*w,Ground6Request*request,c1apr14State_t*pose){
 Ground6Borrow b;
 const gentity_t*e=g_entities+w->key.entity.slot;
 b.live=request;b.api.owner=w;b.api.current=BodyPoseFence;b.api.trace=BodyPoseTrace;
 request->now=w->key.now;request->slot=w->key.entity.slot;request->entry=1;
 /* Original conversion writes the body's mask before the first support sample. */
 request->mask=UINT32_C(0x00820011);
 memcpy(request->origin,e->r.currentOrigin,12);request->yaw=e->r.currentAngles[YAW];
 memcpy(&request->pose.disabled,w->saved.cells,sizeof(w->saved.cells));
 if(w->saved.support&&!request->pose.disabled){
  request->pose.disabled=1;request->pose.start=request->now;request->pose.duration=500;
  request->pose.bodyPitch=request->pose.feetPitch=0;
 }
 *pose=request->pose;b.in=*request;
 if(!Ground6Point(request->origin)||!(request->yaw>=-65536&&request->yaw<=65536)||
    !Ground6Current(&b))return 0;
 if(w->saved.support&&(!w->outer.trace||!Ground6Sample(&b,pose)))return 0;
 return Ground6Current(&b);
}
static __declspec(noinline) int BodyPoseFinalize(const C1BodyPoseKey*k,const Ground6Provider*api){
 C1BodyPoseWork w={0};
 c1apr14State_t pose;
 Ground6Request request={0};
 C1BodyPose*p;
 unsigned char fp[108];uint32_t mx;
 int ok;
 if(cod1MapTrees.poseBusy){cod1MapTrees.poseCancelled=1;return 0;}
 if(!k||!api||!api->current||!ActorGoalBuffers(k,sizeof(*k),NULL,0,NULL,0)||ActorGenericPrivate(k,sizeof(*k))||ActorGenericPrivate(api,sizeof(*api))||
    !BodyPoseOwner(k,C1BODY_POSE_CAPTURED))return 0;
 p=cod1MapTrees.pose+k->slot;
 w.live=k;w.key=*k;w.saved=*p;w.api=api;w.outer=*api;
 cod1MapTrees.poseBusy=1;cod1MapTrees.poseCancelled=0;
 __asm fnsave fp
 __asm stmxcsr mx
 Ground6FP();
 ok=BodyPoseSample(&w,&request,&pose);
 __asm ldmxcsr mx
 __asm frstor fp
 ok=ok&&!cod1MapTrees.poseCancelled;
 cod1MapTrees.poseBusy=cod1MapTrees.poseCancelled=0;
 if(!ok)return 0;
 memcpy(p->cells,&pose.disabled,sizeof(p->cells));
 p->model=w.key.model;p->topology=w.key.topology;p->phase=C1BODY_POSE_READY;
 return 1;
}
/* Six simulation fields. Never reinterpret as the v29 controller. */
static int BodyPoseRead(const C1BodyPoseKey*k,uint32_t out[6]){
 if(!k||!out||!ActorGoalBuffers(k,sizeof(*k),out,24,NULL,0)||ActorGenericPrivate(k,sizeof(*k))||ActorGenericPrivate(out,24)||
    !BodyPoseOwner(k,C1BODY_POSE_READY))return 0;
 memcpy(out,cod1MapTrees.pose[k->slot].cells,24);
 return 1;
}
