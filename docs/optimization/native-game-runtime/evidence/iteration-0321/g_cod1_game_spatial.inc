#include "../cod1_gsc/gsc_spatial_borrow.h"
#include "../g_cod1_spatial_borrow.h"

typedef struct {
 GscSession *session;
 GscSpatialNativeHost backend;
 int (*ownerCurrent)(void *);
 uint64_t epoch;
 int actorPose;
} GscGameSpatialBinding;

typedef struct {
 const GscGameSpatialBinding *binding;
 GscSessionSpatialReceipt receipt;
 const GscSpatialNativeRequest *input,*physical;
 GscSpatialNativeRequest expected;
 int (*current)(void *);
 void *context;
 int checking,gameFrame,previousTime;
} GscGameSpatialLease;

static GscGameSpatialBinding gscGameSpatialBinding;
static GscGameSpatialLease *gscGameSpatialActive;

static int GscGameSpatialPrivate(const void *p,size_t bytes){
 const GscGameSpatialLease *l=gscGameSpatialActive;
 return WeaponRegistrationPrivate(p,bytes)||
  CAR_Overlap(p,bytes,&gscGameSpatialBinding,sizeof(gscGameSpatialBinding))||
  CAR_Overlap(p,bytes,&gscGameSpatialActive,sizeof(gscGameSpatialActive))||
  (l&&CAR_Overlap(p,bytes,l,sizeof(*l)));
}
static int GscGameSpatialBuffers(const GscSpatialNativeRequest *q,void *out,size_t bytes,char *error,size_t cap){
 return q&&!GscGameSpatialPrivate(q,sizeof(*q))&&
  (!bytes||(out&&!GscGameSpatialPrivate(out,bytes)))&&
  (!cap||(error&&!GscGameSpatialPrivate(error,cap)))&&
  !CAR_Overlap(q,sizeof(*q),out,bytes)&&!CAR_Overlap(q,sizeof(*q),error,cap)&&
  !CAR_Overlap(out,bytes,error,cap);
}

/* Pure provenance. Session has already sealed the logical request and the
 * corresponding physical time. Actor consumers check their phase separately. */
static int GscGameSpatialScope(const GscGameSpatialLease *l){
 const GscGameSpatialBinding *binding;
 if(!l||gscGameSpatialActive!=l||l->checking||gscTestStopRequested||gscTestCompleted)return 0;
 binding=l->binding;
 return binding==&gscGameSpatialBinding&&binding->session==gscTestSession&&
  binding->epoch==gscTestMapEpoch&&binding->epoch==G_Cod1EntityMapEpoch()&&
  l->receipt.session_id==gscTestId&&l->receipt.host_ms==level.time&&
  l->gameFrame==level.framenum&&l->previousTime==level.previousTime&&
  l->input&&l->physical&&!memcmp(l->physical,&l->expected,sizeof(l->expected))&&
  gsc_session_spatial_request_current(binding->session,&l->receipt,l->input,l->current,l->context);
}
static int GscGameSpatialOwnerCurrent(const GscGameSpatialBinding *binding){
 return !binding->ownerCurrent||binding->ownerCurrent(NULL)==1;
}
static int GscGameSpatialCurrent(void *context){
 GscGameSpatialLease *l=context;
 int ok;
 if(!GscGameSpatialScope(l))return 0;
 l->checking=1;
 ok=GscGameSpatialOwnerCurrent(l->binding)&&l->current(l->context)==1&&
    GscGameSpatialOwnerCurrent(l->binding);
 l->checking=0;
 return ok&&GscGameSpatialScope(l);
}
int G_Cod1GscSpatialRequestCurrent(const GscSpatialNativeRequest *q,int (*current)(void *),void *context){
 const GscGameSpatialLease *l=gscGameSpatialActive;
 return l&&q==l->physical&&current==GscGameSpatialCurrent&&context==l&&GscGameSpatialScope(l);
}
static const GscGameSpatialLease *GscGameSpatialPoseLease(
 const GscSpatialNativeRequest *q,int (*current)(void *),void *context){
 const GscGameSpatialLease *l=gscGameSpatialActive;
 if(!G_Cod1GscSpatialRequestCurrent(q,current,context)||!l->binding->actorPose||
    q->kind!=GSC_SPATIAL_GET_EYE)return NULL;
 return l;
}
int G_Cod1GscSpatialActorReadPhase(const GscSpatialNativeRequest *q,int (*current)(void *),void *context,
 uint64_t runtime,cod1ActorReadPhase_t *out){
 const GscGameSpatialLease *l=GscGameSpatialPoseLease(q,current,context);
 cod1ActorReadPhase_t phase;
 if(!l||!out||!runtime||l->receipt.vm.runtime_identity!=runtime||!l->receipt.vm.frame_open||
    !GscGameSpatialBuffers(q,out,sizeof(*out),NULL,0)||
    !G_Cod1GscActorReadPhase(&phase)||phase.instance!=l->binding->session||
    phase.session!=l->receipt.session_id||phase.epoch!=l->binding->epoch||
    phase.now!=l->receipt.host_ms||phase.logical!=l->receipt.vm.request.now_ms||
    phase.gameFrame!=l->gameFrame||phase.previousTime!=l->previousTime||
    phase.generation!=l->receipt.vm.frame_generation)return 0;
 *out=phase;
 return 1;
}
int G_Cod1GscSpatialControllerRead(const GscSpatialNativeRequest *q,int (*current)(void *),void *context,
 cod1SpatialControllerRead_t *out){
 const GscGameSpatialLease *l=GscGameSpatialPoseLease(q,current,context);
 cod1SpatialControllerRead_t read={0};
 if(!l||!out||l->receipt.vm.frame_open||!l->receipt.vm.frame_generation||
    !l->receipt.vm.controller.actor_serial||
    (int64_t)level.time-level.previousTime!=(int64_t)l->receipt.vm.request.now_ms-l->receipt.vm.controller.previous_ms||
    !GscGameSpatialBuffers(q,out,sizeof(*out),NULL,0))return 0;
 read.controller=l->receipt.vm.controller;
 read.runtime=l->receipt.vm.runtime_identity;read.generation=l->receipt.vm.frame_generation;
 read.now=l->receipt.host_ms;read.previousTime=l->previousTime;read.gameFrame=l->gameFrame;
 *out=read;
 return 1;
}
int G_Cod1GscSpatialStageCompletion(const GscSpatialNativeRequest *q,int (*current)(void *),void *context,
 GscSpatialComplete complete,void *payload,size_t bytes){
 const GscGameSpatialLease *l=gscGameSpatialActive;
 cod1ActorReadPhase_t phase;
 cod1SpatialControllerRead_t controller;
 if(!l||(!G_Cod1GscSpatialActorReadPhase(q,current,context,l->receipt.vm.runtime_identity,&phase)&&
          !G_Cod1GscSpatialControllerRead(q,current,context,&controller))||
    !G_Cod1ActorEyeOwnsCompletion(complete,payload,bytes)||
    CAR_Overlap(payload,bytes,l,sizeof(*l))||CAR_Overlap(payload,bytes,q,sizeof(*q)))return 0;
 return gsc_session_spatial_stage_completion(l->binding->session,&l->receipt,l->input,
  l->current,l->context,complete,payload,bytes);
}
static int GscGameSpatialInvoke(void *user,const GscSpatialNativeRequest *input,GscSpatialNativeResult *out,
 char *error,size_t cap,int (*current)(void *),void *context){
 const GscGameSpatialBinding *binding=user;
 GscSpatialNativeRequest physical;
 GscGameSpatialLease lease={0};
 int ok=0;
 if(gscGameSpatialActive||binding!=&gscGameSpatialBinding||!binding->backend.invoke||
    !GscGameSpatialBuffers(input,out,sizeof(*out),error,cap)||
    !gsc_session_spatial_request_receipt(binding->session,gscTestId,input,current,context,&lease.receipt))return 0;
 lease.binding=binding;lease.input=input;lease.current=current;lease.context=context;
 lease.expected=lease.receipt.vm.request;lease.expected.now_ms=lease.receipt.host_ms;
 physical=lease.expected;lease.physical=&physical;
 lease.gameFrame=level.framenum;lease.previousTime=level.previousTime;
 gscGameSpatialActive=&lease;
 if(GscGameSpatialCurrent(&lease)){
  ok=binding->backend.invoke(binding->backend.user,&physical,out,error,cap,GscGameSpatialCurrent,&lease)==1&&
     GscGameSpatialCurrent(&lease);
 }
 gscGameSpatialActive=NULL;
 return ok;
}
static const GscSpatialNativeHost *GscGameSpatialSelect(const GscSpatialNativeHost *backend,
 int (*ownerCurrent)(void *),int actorPose){
 static const GscSpatialNativeHost host={&gscGameSpatialBinding,GscGameSpatialInvoke};
 if(gscGameSpatialActive||gscGameSpatialBinding.session||!gscTestSession||!gscTestMapEpoch||
    !backend||!backend->invoke)return NULL;
 gscGameSpatialBinding.session=gscTestSession;
 gscGameSpatialBinding.epoch=gscTestMapEpoch;
 gscGameSpatialBinding.backend=*backend;
 gscGameSpatialBinding.ownerCurrent=ownerCurrent;
 gscGameSpatialBinding.actorPose=actorPose;
 return &host;
}
