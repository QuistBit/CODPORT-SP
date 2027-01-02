#include "../cod1_gsc/gsc_map_ordinary_source.h"
/* WORK ONLY: include after current normal-record, queue and generic/frame
 * owners. ROOT must wire member/lifecycle/private hooks described in README.
 * SAME canonical turretMount.currentStack/currentTop; no second live stack.
 * Only fresh normal4->9 source selection, then live-main normal update/pop.
 * Unsupported callbacks return refusal, never successful placeholders. */
#include "../g_cod1_actor_state_consumer_core.h"
#include "../g_cod1_actor_scripted_queue_core.h"
#include "../g_cod1_actor_scripted_controller.h"

enum {C1CTRL_INIT=1,C1CTRL_SELECT,C1CTRL_UPDATE};
typedef union {GscActorInitReturnRequest init;GscActorControllerRequest step;} C1ControllerRequest;
typedef struct {
 cod1ActorBankOwner_t bank;GscSession*session;GscEntityRef source;int frame;
 const GscPlacedInitReturnRequest*placed;const void*service;
 uint64_t generation,peer,look,loco;c1XAnimTree_t tree;
 C1MapQueued queued;int exited9;
} C1ControllerMap;
/* One live controller. Retain the header by value and keep an
 * independent packet image across every reentrant host call. */
typedef struct C1ControllerFrame {
#if defined(COD1_ACTOR_FACE_BATCH) && COD1_ACTOR_FACE_BATCH
 unsigned char head[sizeof(C1FaceFrame)];
#else
 unsigned char head[offsetof(C1FaceFrame,notes)];
#endif
 size_t nonzero;
} C1ControllerFrame;
#if defined(COD1_ACTOR_FACE_BATCH) && COD1_ACTOR_FACE_BATCH
typedef struct {unsigned char bytes[sizeof(C1FacePackets)];} C1ControllerNotes;
#else
typedef struct {unsigned char bytes[sizeof(C1FaceFrame)-offsetof(C1FaceFrame,notes)];} C1ControllerNotes;
#endif
static C1ControllerNotes cod1ControllerNotes;
static int ActorSightZeroBytes(const void*,size_t);
static void ActorControllerFrameStore(C1ControllerFrame*out,const C1FaceFrame*f){
#if defined(COD1_ACTOR_FACE_BATCH) && COD1_ACTOR_FACE_BATCH
 memcpy(out->head,f,sizeof(out->head));
 out->nonzero=ActorFacePacketStore(cod1ControllerNotes.bytes,f);
#else
 const unsigned char*p=(const unsigned char*)f+sizeof(out->head);
 const size_t n=sizeof(cod1ControllerNotes.bytes);
 size_t i=0,end=n;
 memcpy(out->head,f,sizeof(out->head));
 out->nonzero=0;
 if(ActorSightZeroBytes(p,n))return;
 memcpy(cod1ControllerNotes.bytes,p,n);
 /* Retain a one-based nonzero byte position. Verify it and the entire
  * retained tail on each read, including a sparse or late delivery. */
 while(end-i>128){
  const size_t mid=i+(end-i)/2;
  if(ActorSightZeroBytes(p+i,mid-i))i=mid;else end=mid;
 }
 while(i<end&&!p[i])++i;
 out->nonzero=i+1;
#endif
}
static int ActorControllerFrameSame(const C1ControllerFrame*saved,const C1FaceFrame*f){
#if defined(COD1_ACTOR_FACE_BATCH) && COD1_ACTOR_FACE_BATCH
 const size_t n=saved->nonzero<=sizeof(cod1ControllerNotes.bytes)?saved->nonzero:0;
#else
 const unsigned char*p=(const unsigned char*)f+sizeof(saved->head);
 const size_t n=sizeof(cod1ControllerNotes.bytes);
#endif
 if(!R242ExactATRBytesEqual(f,saved->head,sizeof(saved->head)))return 0;
#if defined(COD1_ACTOR_FACE_BATCH) && COD1_ACTOR_FACE_BATCH
 return n==saved->nonzero&&ActorFacePacketSame(f,cod1ControllerNotes.bytes,n);
#else
 if(!saved->nonzero)return ActorSightZeroBytes(p,n);
 return saved->nonzero<=n&&cod1ControllerNotes.bytes[saved->nonzero-1]&&
   R242ExactATRBytesEqual(p,cod1ControllerNotes.bytes,n);
#endif
}
/* Called only after ActorControllerScope has validated the full frame. */
static void ActorControllerFrameRestore(C1FaceFrame*out,const C1ControllerFrame*saved){
#if defined(COD1_ACTOR_FACE_BATCH) && COD1_ACTOR_FACE_BATCH
 memcpy(out,saved->head,sizeof(*out));
#else
 unsigned char*p=(unsigned char*)out+sizeof(saved->head);
 memcpy(out,saved->head,sizeof(saved->head));
 if(saved->nonzero)memcpy(p,cod1ControllerNotes.bytes,sizeof(cod1ControllerNotes.bytes));
 else memset(p,0,sizeof(cod1ControllerNotes.bytes));
#endif
}
static int ActorControllerFrameSelected(const C1ControllerFrame*saved){
 int selected;
 memcpy(&selected,saved->head+offsetof(C1FaceFrame,selected),sizeof(selected));
 return selected;
}
typedef struct {
 int busy,cancelled,checking,kind,now,replacing9;uint64_t epoch,resourceRevision,faceResourceRevision;
 C1ControllerMap map;
 C1GARecord genericHeaderBefore;uint64_t treeOwnerIdentity;C1ControllerFrame frameBefore;
 C1NormalRecord *recordPointerBefore;C1NormalRecord recordBefore;
 cod1EntityNativeStaticRecord_t nativeStaticBefore;int nativeStaticPresent;
 struct C1ControllerExpected *expected;
 cod1ActorLease_t lease;const void *input;size_t inputBytes;C1ControllerRequest q;
 cod1ActorRecord_t *before,*stage;gentity_t *entity;
 int(*current)(void*);void*context;
} C1ControllerOperation;
static C1ControllerOperation cod1ControllerOperation;
/* The controller admits one synchronous operation, including its provider
 * callbacks. Keep independent input, staged Actor and entity images outside
 * the operation header saved by ActorControllerHold. All three are fully
 * overwritten before use, including padding compared by exact observers. */
typedef struct {
 int held;
 cod1ActorRecord_t before,stage;
 gentity_t entity;
} C1ControllerWorkspace;
static C1ControllerWorkspace cod1ControllerWorkspace;
/* held starts before map capture. The normal busy flag retains its
 * original publication point, after the map and clock have been read. */
static int ActorControllerWorkspaceBound(const C1ControllerOperation*o){
 const C1ControllerWorkspace*w=&cod1ControllerWorkspace;
 return w->held==1&&o->before==&w->before&&o->stage==&w->stage&&o->entity==&w->entity;
}
static int ActorControllerWorkspacePrivate(const void*p,size_t n){
 return ActorOverlap(p,n,&cod1ControllerWorkspace,sizeof(cod1ControllerWorkspace));
}
static void ActorControllerStoreLive(C1ControllerOperation*o){
 C1ControllerWorkspace *w=&cod1ControllerWorkspace;
 o->before=&w->before;o->stage=&w->stage;o->entity=&w->entity;
 memcpy(o->before,cod1Actors+o->lease.actorIndex,sizeof(*o->before));
 memcpy(o->stage,o->before,sizeof(*o->stage));
 memcpy(o->entity,g_entities+o->lease.entity.slot,sizeof(*o->entity));
}
/* Preserve both independent snapshots across a host call. A callback
 * that changes live and private bytes identically must still fail. */
static void ActorControllerHold(const C1ControllerOperation*o,C1ControllerOperation*saved,C1ControllerNotes*notes){
 memcpy(saved,o,sizeof(*saved));
#if defined(COD1_ACTOR_FACE_BATCH) && COD1_ACTOR_FACE_BATCH
 const size_t n=saved->frameBefore.nonzero;
 if(n&&n<=sizeof(*notes))memcpy(notes,&cod1ControllerNotes,n);
#else
 if(saved->frameBefore.nonzero)memcpy(notes,&cod1ControllerNotes,sizeof(*notes));
#endif
}
static int ActorControllerHoldSame(const C1ControllerOperation*o,const C1ControllerOperation*saved,const C1ControllerNotes*notes){
#if defined(COD1_ACTOR_FACE_BATCH) && COD1_ACTOR_FACE_BATCH
 const size_t n=saved->frameBefore.nonzero;
 return R242ExactATRBytesEqual(o,saved,sizeof(*saved))&&n<=sizeof(*notes)&&
   (!n||R242ExactATRBytesEqual(&cod1ControllerNotes,notes,n));
#else
 return R242ExactATRBytesEqual(o,saved,sizeof(*saved))&&
   (!saved->frameBefore.nonzero||R242ExactATRBytesEqual(&cod1ControllerNotes,notes,sizeof(*notes)));
#endif
}
/* Fully private expected output, computed before the real provider. No
 * actual output bytes are accepted by a whitelist after current callbacks. */
typedef struct C1ControllerExpected {
 C1GARecord generic;C1FaceFrame frame;
 C1NormalRecord *recordPointer;C1NormalRecord record;
 cod1EntityNativeStaticRecord_t nativeStatic;int nativeStaticPresent;
 cod1ActorRecord_t actor;gentity_t entity;
 int committed,present;
 uint64_t readTreeRevision;
} C1ControllerExpected;
typedef struct {
 int pending,parent,entered,frames;
 GscEntityRef owner;
 int now;
 int (*current)(void*);
 void *context;
} C1ControllerProviderGate;
static C1ControllerProviderGate cod1ControllerProviderGate;

static int ActorControllerProviderDeny(void) {
 if(cod1ControllerOperation.busy||cod1ControllerWorkspace.held)cod1ControllerOperation.cancelled=1;
 cod1ControllerProviderGate.pending=C1CP_NONE;
 return 0;
}
/* Only the trusted controller direct-call sites call Arm. No callback,
 * allocation, validation or unrelated operation may occur between Arm and
 * the corresponding provider call. Nothing public exposes this capability. */
static int ActorControllerProviderArm(int kind,const GscEntityRef *owner,
 int now,int(*current)(void*),void *context) {
 C1ControllerOperation *o=&cod1ControllerOperation;
 C1ControllerProviderGate *g=&cod1ControllerProviderGate;
 if(!o->busy||o->cancelled||o->checking||!owner||!current||
    !ActorRefEqual(owner,&o->lease.entity)||now!=o->now||
    g->pending||g->parent||g->entered||g->frames||
    (kind!=C1CP_CLOCK_SELECT&&kind!=C1CP_RECORD_UPDATE))
  return ActorControllerProviderDeny();
 g->pending=kind;g->owner=*owner;g->now=now;
 g->current=current;g->context=context;
 return 1;
}
/* Actual provider entrance BEFORE its first callback or busy check. A
 * foreign call during controller.current cannot reuse an entered grant. */
static int ActorControllerProviderEnter(int kind,const GscEntityRef *owner,
 int now,int(*current)(void*),void *context) {
 C1ControllerOperation *o=&cod1ControllerOperation;
 C1ControllerProviderGate *g=&cod1ControllerProviderGate;
 if(kind==C1CP_FRAME_ENTER){if(!ActorControllerAnimationFrameEnter(owner,now,current,context))return ActorControllerProviderDeny();}
 else if(!ActorControllerAnimationMutationAllowed())return ActorControllerProviderDeny();
 if(!o->busy)return cod1ControllerWorkspace.held?ActorControllerProviderDeny():1; /* Exact legacy/default behavior remains outside scope. */
 if(o->cancelled||o->checking||!owner||g->pending!=kind||
    !ActorRefEqual(owner,&g->owner)||now!=g->now||
    current!=g->current||context!=g->context)
  return ActorControllerProviderDeny();
 if(kind==C1CP_FRAME_ENTER) {
  if(!g->entered||!g->parent||g->frames)
   return ActorControllerProviderDeny();
  ++g->frames;
 } else {
  if(g->parent||g->entered||g->frames||
     (kind!=C1CP_CLOCK_SELECT&&kind!=C1CP_RECORD_UPDATE))
   return ActorControllerProviderDeny();
  g->parent=kind;g->entered=1;
 }
 g->pending=C1CP_NONE;g->current=NULL;g->context=NULL;
 return 1;
}
/* Called solely immediately before the legitimate nested FrameEnter in the
 * real ClockSelect or RecordUpdate implementation. No implicit "parent is
 * active => all frame entries allowed" state exists. Child current differs
 * for NormalUpdate, hence bind this exact immediate-call callback/context. */
static int ActorControllerProviderArmFrame(int parent,const GscEntityRef *owner,
 int now,int(*current)(void*),void *context) {
 C1ControllerOperation *o=&cod1ControllerOperation;
 C1ControllerProviderGate *g=&cod1ControllerProviderGate;
 if(!o->busy)return cod1ControllerWorkspace.held?ActorControllerProviderDeny():1;
 if(o->cancelled||o->checking||!owner||!current||
    !g->entered||g->parent!=parent||g->pending||g->frames||
    !ActorRefEqual(owner,&g->owner)||now!=g->now)
  return ActorControllerProviderDeny();
 g->pending=C1CP_FRAME_ENTER;g->current=current;g->context=context;
 return 1;
}
static int ActorControllerProviderFinish(int parent,int expectedFrames) {
 C1ControllerOperation *o=&cod1ControllerOperation;
 C1ControllerProviderGate *g=&cod1ControllerProviderGate;
 int ok=o->busy&&!o->cancelled&&!o->checking&&g->entered==1&&
  g->parent==parent&&!g->pending&&g->frames==expectedFrames;
 memset(g,0,sizeof(*g));
 if(!ok&&o->busy)o->cancelled=1;
 return ok;
}
/* No legitimately required constructor or generic host transaction is
 * entered inside this controller transaction. Genuine VM mutation belongs
 * to root's SEPARATE AnimationStep owner, not to this scope. */
static int ActorControllerForeignMutationAllowed(void) {
 return ActorControllerAnimationGenericAllowed()&&(!cod1ControllerOperation.busy&&!cod1ControllerWorkspace.held?1:ActorControllerProviderDeny());
}
static void ActorControllerProviderReset(void) {
 memset(&cod1ControllerProviderGate,0,sizeof(cod1ControllerProviderGate));
}

/* REQUIRED REAL service implemented by ROOT. No body/success stub here. */
static int ActorControllerAnimationStep(void*,const GscActorControllerRequest*,
 const GscActorControllerAnimationServices*,char*,size_t,int(*)(void*),void*);
static int ActorControllerInitReturn(void*,const GscActorInitReturnRequest*,char*,size_t,int(*)(void*),void*);
static int ActorControllerSelectMain(void*,const GscActorControllerRequest*,GscActorControllerSelection*,char*,size_t,int(*)(void*),void*);
static int ActorControllerNormalUpdate(void*,const GscActorControllerRequest*,int*,char*,size_t,int(*)(void*),void*);
/* Map sessions bind this host directly. The training wrapper copies
 * the same table and replaces only its INIT callback. */
extern int G_Cod1MapDisarmedRunFrame(const GscEntityRef*,uint64_t,uint64_t,uint64_t,uint64_t,uint64_t,int);
static const GscActorScriptedControllerHost cod1ControllerHost={NULL,
 ActorControllerInitReturn,ActorControllerSelectMain,ActorControllerAnimationStep,ActorControllerNormalUpdate,
 G_Cod1MapDisarmedRunFrame};

/* A dynamic grant exists only on the synchronous real INIT call stack.
 * No public request can supply a returned-task certificate or select it. */
typedef struct {
 int active,cancelled,now;GscSession *session;uint64_t id,program;
 GscEntityRef source;cod1ActorLease_t lease;GscEntityScriptRun run;
 GscActorInitReturnRequest seal;const GscActorInitReturnRequest *borrowed;
} C1SpawnControllerScope;
static C1SpawnControllerScope cod1SpawnControllerScope;
static int cod1PlacedInitBusy,cod1PlacedInitCancelled;
typedef struct {
 int active,popActive,cancelled,checking,completed,now;
 const GscActorBootstrapServices*input;GscActorBootstrapServices api;
 const cod1ActorLease_t*inputLease;cod1ActorLease_t lease;
 const GscPlacedInitReturnRequest*borrowed;GscPlacedInitReturnRequest seal;
 const GscActorInitReturnRequest*controllerBorrowed;GscActorInitReturnRequest controllerSeal;
 int(*vmCurrent)(void*);void*vmContext;
} C1PlacedControllerScope;
static C1PlacedControllerScope cod1PlacedControllerScope;
static int ActorPlacedControllerPure(C1PlacedControllerScope*f){
 return f==&cod1PlacedControllerScope&&f->active&&!f->cancelled&&cod1PlacedInitBusy&&!cod1PlacedInitCancelled&&
  f->now==level.time&&!level.spawning&&!level.restarted&&cod1EntityReady&&ActorMapAvailable()&&
  f->input&&f->inputLease&&!memcmp(f->input,&f->api,sizeof(f->api))&&!memcmp(f->inputLease,&f->lease,sizeof(f->lease))&&
  ActorLeaseValid(&f->lease)&&G_Cod1ActorBootstrapPostinitCurrent(&f->lease)&&ActorInheritedCertificate(&f->lease.entity,f->lease.serial)&&
  cod1Actors[f->lease.actorIndex].placedInitAttempted&&!cod1Actors[f->lease.actorIndex].initialized;
}
static int ActorPlacedControllerCurrent(void*ctx){C1PlacedControllerScope*f=ctx;int ok;
 if(!ActorPlacedControllerPure(f)||!f->popActive||!f->borrowed||!f->controllerBorrowed||!f->vmCurrent||
  memcmp(f->borrowed,&f->seal,sizeof(f->seal))||memcmp(f->controllerBorrowed,&f->controllerSeal,sizeof(f->controllerSeal)))return 0;
 if(f->checking){f->cancelled=1;return 0;}f->checking=1;
 ok=f->vmCurrent(f->vmContext)==1&&ActorPlacedControllerPure(f)&&
  f->api.placed_init_return_current(f->api.context,f->borrowed)==1&&ActorPlacedControllerPure(f)&&
  f->api.program_identity(f->api.context)==f->seal.program_identity&&f->api.current(f->api.context)==1;
 f->checking=0;return ok&&ActorPlacedControllerPure(f)&&!memcmp(f->borrowed,&f->seal,sizeof(f->seal))&&!memcmp(f->controllerBorrowed,&f->controllerSeal,sizeof(f->controllerSeal));
}
static int ActorPlacedControllerAdmission(const GscActorInitReturnRequest*q,const cod1ActorLease_t*l,int(*current)(void*),void*ctx){
 C1PlacedControllerScope*f=&cod1PlacedControllerScope;
 return q==f->controllerBorrowed&&current==ActorPlacedControllerCurrent&&ctx==f&&!memcmp(l,&f->lease,sizeof(*l))&&ActorPlacedControllerCurrent(f);
}
static int ActorSpawnControllerCurrent(void*context){
 C1SpawnControllerScope*f=&cod1SpawnControllerScope;
 return context==f&&f->active&&!f->cancelled&&f->borrowed&&
  !memcmp(f->borrowed,&f->seal,sizeof(f->seal))&&f->now==level.time&&
  !level.spawning&&!level.restarted&&cod1EntityReady&&ActorMapAvailable()&&
  ActorLeaseValid(&f->lease)&&EntityValidate(NULL,&f->source)&&
  G_Cod1SpawnerIntakeIdentity(&f->source)&&
  f->run.status==GSC_ENTITY_ENTRY_RETURNED&&f->run.task_serial==f->seal.task_serial&&
  ActorRefEqual(&f->run.entity,&f->lease.entity)&&
  gsc_session_spawn_issued_owner_program(f->session,f->id,&f->source,
   &f->lease.entity,f->lease.serial)==f->program;
}
static int ActorSpawnControllerAdmission(const GscActorInitReturnRequest*q,
 const cod1ActorLease_t*l,int(*current)(void*),void*ctx){
 C1SpawnControllerScope*f=&cod1SpawnControllerScope;
 return q==f->borrowed&&current==ActorSpawnControllerCurrent&&ctx==f&&
  !memcmp(l,&f->lease,sizeof(*l))&&ActorSpawnControllerCurrent(f);
}

static int ActorControllerPrivate(const void*p,size_t n){C1ControllerOperation*o=&cod1ControllerOperation;
 C1ControllerExpected*e=o->expected;
 return ActorOverlap(p,n,&g_cod1AIDebugThreat,sizeof(g_cod1AIDebugThreat))||
  ActorOverlap(p,n,&cod1SpawnControllerScope,sizeof(cod1SpawnControllerScope))||
  ActorOverlap(p,n,&cod1PlacedControllerScope,sizeof(cod1PlacedControllerScope))||
  ActorOverlap(p,n,&cod1PlacedInitBusy,sizeof(cod1PlacedInitBusy))||ActorOverlap(p,n,&cod1PlacedInitCancelled,sizeof(cod1PlacedInitCancelled))||
  ActorControllerAnimationPrivate(p,n)||ActorOverlap(p,n,&cod1ControllerHost,sizeof(cod1ControllerHost))||
  ActorOverlap(p,n,&cod1ControllerProviderGate,sizeof(cod1ControllerProviderGate))||
  ActorOverlap(p,n,&cod1ControllerNotes,sizeof(cod1ControllerNotes))||
  ActorControllerWorkspacePrivate(p,n)||
  ActorOverlap(p,n,o,sizeof(*o))||ActorOverlap(p,n,o->before,o->before?sizeof(*o->before):0)||
  ActorOverlap(p,n,o->stage,o->stage?sizeof(*o->stage):0)||
  ActorOverlap(p,n,o->entity,o->entity?sizeof(*o->entity):0)||
  ActorOverlap(p,n,e,e?sizeof(*e):0)||
  (e&&(ActorOverlap(p,n,e->generic.nodes,e->generic.nodes?C1GA_COUNT*sizeof(*e->generic.nodes):0)||
       ActorGenericNamesPrivate(p,n,&e->generic)||ActorOverlap(p,n,e->generic.notify,e->generic.notify?sizeof(*e->generic.notify):0)));
}
static void ActorControllerExpectedFree(C1ControllerOperation*o){
 if(o->expected){
  if(!o->expected->readTreeRevision)ActorGenericFreeOwned(&o->expected->generic);
  free(o->expected);o->expected=NULL;
 }
}
static void ActorControllerGrantPoison(void){
 if(cod1ControllerOperation.busy||cod1ControllerWorkspace.held)cod1ControllerOperation.cancelled=1;
 cod1ControllerProviderGate.pending=C1CP_NONE;
}
/* Allocation hook only; not entered/ready. Called once after actual serial. */
static void ActorControllerFresh(uint32_t i,uint64_t serial){
 cod1ActorScriptedController_t*m;if(i>=COD1_ACTOR_CAPACITY||!serial)return;
 m=&cod1Actors[i].scriptedController;memset(m,0,sizeof(*m));m->initialized=1;m->actorSerial=serial;m->revision=1;
}
static void ActorControllerRetire(uint32_t i,const GscEntityRef*owner){
 if(!owner||i>=COD1_ACTOR_CAPACITY)return;ActorControllerAnimationCancelOwner(owner);
 if((cod1ControllerOperation.busy||cod1ControllerWorkspace.held)&&ActorRefEqual(&cod1ControllerOperation.lease.entity,owner))ActorControllerGrantPoison();
 if(ActorRefEqual(&cod1Actors[i].owner,owner))memset(&cod1Actors[i].scriptedController,0,sizeof(cod1ActorScriptedController_t));
}
static void ActorControllerReset(void){
 unsigned i;ActorControllerAnimationReset();ActorControllerGrantPoison();
 for(i=0;i<COD1_ACTOR_CAPACITY;i++)memset(&cod1Actors[i].scriptedController,0,sizeof(cod1ActorScriptedController_t));
}
/* This identity-only portion is also safe at the closed provider return
 * seam BEFORE legitimate output bytes have been rebased. No foreign callback. */
static int ActorControllerMapCapture(C1ControllerOperation*);
static int ActorControllerMapSame(const C1ControllerOperation*,uint64_t);
static int ActorControllerLease(const C1ControllerOperation*o,const GscEntityRef*ref,cod1ActorLease_t*l){
 if(o->kind==C1CTRL_SELECT&&o->inputBytes==sizeof(o->q.step)&&o->q.step.locomotion_source==GSC_MAP_DEATH)
  return ActorClockLease(ref,l)&&ActorDeathLifetime(cod1Actors+l->actorIndex);
 return ActorGoalLease(ref,l);
}
static int ActorControllerIdentityGraph(const C1ControllerOperation*o,uint64_t graph){
 cod1ActorLease_t l;const C1GARecord*r;const cod1ActorScriptedController_t*m;
 const GscEntityRef*ref;uint64_t runtime,catalog;
 if(!o||o!=&cod1ControllerOperation||!o->busy||o->cancelled||!ActorControllerWorkspaceBound(o)||
    o->now!=level.time||o->epoch!=cod1EntityEpoch||
    (o->map.bank.program?!ActorControllerMapSame(o,graph):(graph||o->epoch!=cod1GenericEpoch))||
    !cod1EntityReady||level.spawning||level.restarted||!o->input||
    memcmp(o->input,&o->q,o->inputBytes)||!ActorControllerLease(o,&o->lease.entity,&l)||
    memcmp(&l,&o->lease,sizeof(l)))return 0;
 ref=o->kind==C1CTRL_INIT?&o->q.init.entity:&o->q.step.entity;
 runtime=o->kind==C1CTRL_INIT?o->q.init.runtime_identity:o->q.step.runtime_identity;
 catalog=o->kind==C1CTRL_INIT?o->q.init.catalog_identity:o->q.step.catalog_identity;
 if(!ActorRefEqual(ref,&l.entity)||!ActorInheritedCertificate(&l.entity,l.serial))return 0;
 r=cod1GenericActors+l.actorIndex;m=&cod1Actors[l.actorIndex].scriptedController;
 return m->initialized&&!m->invalid&&m->actorSerial==l.serial&&m->revision&&m->revision!=UINT64_MAX&&
  r->used&&r->runtime==runtime&&r->catalog==catalog&&!memcmp(&r->lease,&l,sizeof(l))&&
  o->resourceRevision==cod1ScriptedResources.revision&&ActorScriptedReady(o->epoch)&&
  o->faceResourceRevision==cod1FaceResources.revision&&ActorFaceReady(o->epoch);
}
static int ActorControllerIdentity(const C1ControllerOperation*o){
 return ActorControllerIdentityGraph(o,0);
}
static int ActorControllerSnapshotStable(const C1ControllerOperation*o){
 const C1GARecord*g=cod1GenericActors+o->lease.actorIndex;
 const C1NormalRecord*r=cod1NormalRecords[o->lease.actorIndex];
 const cod1EntityNativeStaticRecord_t*s=NativeStaticFind(&o->lease.entity);
 /* The controller holds a read lease. Published tree writes advance revision,
  * retirement drops the owner, and public buffers exclude its private storage. */
 if(memcmp(g,&o->genericHeaderBefore,sizeof(*g))||!g->nodes||!g->notify||
    g->notify->ownerIdentity!=o->treeOwnerIdentity||
    !ActorControllerFrameSame(&o->frameBefore,cod1FaceFrames+o->lease.actorIndex)||
    r!=o->recordPointerBefore||(r&&!R242ExactATRBytesEqual(r,&o->recordBefore,sizeof(*r)))||
    ((s!=NULL)!=o->nativeStaticPresent)||(s&&!R242ExactATRBytesEqual(s,&o->nativeStaticBefore,sizeof(*s))))return 0;
 return 1;
}
static int ActorControllerScopeGraph(const C1ControllerOperation*o,uint64_t graph){
 return ActorControllerIdentityGraph(o,graph)&&
  R242ExactATRBytesEqual(cod1Actors+o->lease.actorIndex,o->before,sizeof(*o->before))&&
  R242ExactATRBytesEqual(g_entities+o->lease.entity.slot,o->entity,sizeof(*o->entity))&&
  ActorControllerSnapshotStable(o);
}
static int ActorControllerScope(const C1ControllerOperation*o){
 return ActorControllerScopeGraph(o,0);
}
#if defined(COD1_GSC_TEST_WIP) && COD1_GSC_TEST_WIP && defined(COD1_GSC_EVAL_SCOPE) && COD1_GSC_EVAL_SCOPE
#include "../../qcommon/cod1_program_input.h"
#endif
#if defined(COD1_GSC_TEST_WIP) && COD1_GSC_TEST_WIP && defined(COD1_GSC_EVAL_SCOPE) && COD1_GSC_EVAL_SCOPE && defined(COD1_PROGRAM_INPUT_API)
#define C1_CONTROLLER_LOCAL_READ 1
/* A live packet cannot outlast an import that can reenter GAME. It changes
 * on replacement and cannot wrap. Recognize only the private map readers
 * that use the allocation checker, fixed catalog and live map cohort.
 * Only a successful check in the same interval shares its first snapshot. */
static uint64_t ActorControllerLocalInput(const C1ControllerOperation *o){
 extern int gsc_session_controller_local(const GscActorControllerRequest *,int (*)(void *),void *);
 uint64_t ticket;
 if(!o->map.bank.program||(o->kind!=C1CTRL_SELECT&&o->kind!=C1CTRL_UPDATE)||
    o->inputBytes!=sizeof(o->q.step)||o->before->turretMount.mounted||
    o->before->avoidance77c.serial||cod1TurretWatches[0].base||cod1TurretWatches[1].base||
    !(ticket=G_Cod1ProgramInputIdentity()))return 0;
 return gsc_session_controller_local(o->input,o->current,o->context)?ticket:0;
}
#endif
static int ActorControllerCurrent(void*context){
 C1ControllerOperation*o=context;C1ControllerOperation saved;C1ControllerNotes notes;int ok;
 if(!ActorControllerScope(o))return 0;
 if(o->checking){o->cancelled=1;return 0;}o->checking=1;ActorControllerHold(o,&saved,&notes);
#if defined(C1_CONTROLLER_LOCAL_READ)
 const uint64_t ticket=ActorControllerLocalInput(o);
#endif
 ok=o->current(o->context)==1;
 if(!ActorControllerHoldSame(o,&saved,&notes))ok=0;
#if defined(C1_CONTROLLER_LOCAL_READ)
 const int local=ok&&ticket&&ticket==G_Cod1ProgramInputIdentity();
 if(!local&&!ActorControllerScope(o))ok=0;
#else
 if(!ActorControllerScope(o))ok=0;
#endif
 o->checking=0;return ok;
}
#undef C1_CONTROLLER_LOCAL_READ
static void ActorControllerEnd(void){C1ControllerOperation*o=&cod1ControllerOperation;
 ActorControllerProviderReset();ActorControllerExpectedFree(o);
#if defined(COD1_ACTOR_FACE_BATCH) && COD1_ACTOR_FACE_BATCH
 size_t n=o->frameBefore.nonzero;
 if(n&&n<=sizeof(cod1ControllerNotes))memset(&cod1ControllerNotes,0,n);
#else
 memset(&cod1ControllerNotes,0,sizeof(cod1ControllerNotes));
#endif
 memset(o,0,sizeof(*o));cod1ControllerWorkspace.held=0;
}
static int C1ObserveInit(const char *predicate,int accepted){if(!accepted)G_Printf("[Foley private] init rejected %s\n",predicate);return accepted;}
static int ActorControllerBegin(const void*input,size_t bytes,int kind,const GscEntityRef*ref,
 int now,int(*current)(void*),void*ctx){C1ControllerOperation*o=&cod1ControllerOperation;
 if(!ActorControllerAnimationMutationAllowed())return 0;
 if(o->busy||cod1ControllerWorkspace.held){o->cancelled=1;return 0;}
 if(!input||!ref||!current||bytes>sizeof(o->q)||!ActorGoalBuffers(input,bytes,NULL,0,NULL,0)||
    ActorControllerPrivate(input,bytes)||now!=level.time||
    ActorControllerWorkspacePrivate(ref,sizeof(*ref))||
    (ctx&&ActorControllerWorkspacePrivate(ctx,1)))return 0;
 cod1ControllerWorkspace.held=1;
 memset(o,0,sizeof(*o));o->input=input;o->inputBytes=bytes;memcpy(&o->q,input,bytes);
 o->kind=kind;o->now=now;o->current=current;o->context=ctx;o->epoch=cod1EntityEpoch;
 if(!C1ObserveInit("ActorControllerLease",ActorControllerLease(o,ref,&o->lease)))goto fail;
 if(o->cancelled||cod1ControllerWorkspace.held!=1)goto fail;
 ActorControllerStoreLive(o);
 o->resourceRevision=cod1ScriptedResources.revision;o->faceResourceRevision=cod1FaceResources.revision;
 o->genericHeaderBefore=cod1GenericActors[o->lease.actorIndex];
 if(!o->genericHeaderBefore.nodes||!o->genericHeaderBefore.notify||!o->genericHeaderBefore.names||
    o->genericHeaderBefore.notify->nameCount>C1GA_COUNT)goto fail;
 o->treeOwnerIdentity=o->genericHeaderBefore.notify->ownerIdentity;
 ActorControllerFrameStore(&o->frameBefore,cod1FaceFrames+o->lease.actorIndex);
 o->recordPointerBefore=cod1NormalRecords[o->lease.actorIndex];
 if(o->recordPointerBefore)o->recordBefore=*o->recordPointerBefore;
 {const cod1EntityNativeStaticRecord_t*s=NativeStaticFind(&o->lease.entity);
  o->nativeStaticPresent=s!=NULL;if(s)o->nativeStaticBefore=*s;}
 if(!C1ObserveInit("ActorControllerMapCapture(o)",ActorControllerMapCapture(o))||
    o->cancelled||!ActorControllerWorkspaceBound(o))goto fail;
 o->busy=1;
 if(!C1ObserveInit("ActorControllerCurrent(o)",ActorControllerCurrent(o)))goto fail;return 1;
 fail:ActorControllerEnd();return 0;
}
/* +11B0 may be written by aitype or a map thread before the first
 * Think. A request has no ROOT link, claim, or selected animation. */
static int ActorControllerPendingGun(const cod1ActorTurretMount_t*m){
 C1TRecord*r;
 char module[128];
 return !m->requestedGun.epoch||(TurretMapGunSelected()&&
   (r=TurretFind(&m->requestedGun))!=NULL&&G_Cod1EntitySameAllocation(&r->owner)&&
   TurretRecordModule(r,module,sizeof(module)));
}
/* Only PUSH 10 suspends the base. At a stopped INIT node, leaving
 * critical and requesting the action together reduces POP 8 + PUSH 10
 * to SET 10. The suspension of 4 then belongs to the existing 8. */
static int ActorCustomGroundPush(const cod1ActorRecord_t*a){
 const int base=a->turretMount.currentStack[0];
 const cod1ActorScriptedController_t*m=&a->scriptedController;
 /* An initial node can be reached before a search MAIN finishes.
  * Only action 210 at rest may hand its pathless pose to PUSH 10. */
 const int search=base==2&&m->currentSource==GSC_MAP_REACQUIRE&&m->timer28==210&&
    !a->pathGraphReceipt&&!a->defaults.pathWords[(0x6f4-0x374)/4]&&
    !a->mapPath.replacement&&!a->mapPath.timeout&&!a->mapPath.singleWait;
 if(a->turretMount.currentTop){
  if(a->turretMount.currentTop!=1||a->turretMount.currentStack[1]!=COD1_CRITICAL_STATE||
     base!=4||m->criticalEnteredMs<m->base_entered_ms||m->currentSource!=1||m->timer28!=500||
     a->defaults.allocation.cell025c!=7||a->mapPath.replacement||!a->goal.assignment)return 0;
  /* SET 10 can replace state 8 while STOP is yielding to a neighbour.
   * Keep the path until ENTER. The visit checks the live wait and the
   * selected tree, then ActorCustomPositionPath checks the staged path. */
  if(a->pathGraphReceipt){
   if(a->pathGraphReceipt!=a->goalGraphReceipt||a->defaults.allocation.cell0120!=2||
      a->goal.assigned||a->positionAssignment!=a->goal.assignment||
      a->mapPath.goal!=a->goal.assignment||a->mapPath.timeout<=0||a->mapPath.contact.serial)return 0;
  }else if(a->defaults.allocation.cell0120!=4||a->defaults.pathWords[(0x6f4-0x374)/4]||
     a->rawGoalCell078f!=1||a->goal.assigned!=1||a->positionAssignment)return 0;
  else if(a->mapPath.directInit||a->mapPath.directTree){
   if(a->initialGoalAssignment!=a->goal.assignment||!m->initTask||
      m->initTask!=a->mapPath.directInit||!a->mapPath.directTree)return 0;
  }else if(a->initialGoalAssignment||a->goal.assignment<=1||a->mapPath.goal!=a->goal.assignment||
     a->mapPath.contact.serial||a->mapPath.timeout||a->mapPath.singleWait||
     !a->mapPath.releasedSerial||!a->mapPath.releasedSelection||
     a->mapPath.releasedSelection>=m->selectionSerial||!a->mapPath.releasedFrame||
     a->mapPath.releasedFrame>=m->lastSelectionFrame)return 0;
 }
 return a->critical.stack[0]==base&&
   a->critical.top==1&&a->critical.stack[1]==10&&
   a->critical.command_count==1&&a->critical.commands[0].operation==(a->turretMount.currentTop?1:2)&&
   a->critical.commands[0].state==10&&a->goalGraphReceipt&&
   (base==1?(a->turretMount.claimedNode40&&a->combat.active&&a->combat.receipt==a->goalGraphReceipt):
    !a->turretMount.claimedNode40&&
    ((base==4&&!a->combat.active&&!a->combat.receipt)||
     (base==2&&a->combat.active==1&&a->combat.receipt==a->goalGraphReceipt&&
      !a->combat.coverRoot&&(search||m->timer28==215)&&a->defaults.allocation.cell0120==4))&&
    ((base==4&&a->scriptedController.currentSource==1)||
     ((search||m->currentSource==2||m->currentSource==3)&&
      a->rawGoalCell078f==1&&a->goal.assigned==1&&a->goal.assignment&&
      a->initialGoalAssignment==a->goal.assignment&&!a->positionAssignment&&
      a->mapPath.directInit&&a->mapPath.directInit==a->scriptedController.initTask&&
      a->mapPath.directTree)))&&
   a->scriptedAux.record==FRESH_AUX_EMPTY&&a->scriptedAux.prefix==FRESH_PREFIX_UNUSED&&
   a->scriptedAux.link==FRESH_LINK_UNATTACHED&&
   a->custom244.program&&a->custom244.runtime==a->scriptedController.runtime&&
   a->custom244.module>=0&&a->custom244.function>=0&&
   !memcmp(a->customLabel248,"<custom>",sizeof(a->customLabel248));
}
static int ActorCustomCoverPush(const cod1ActorRecord_t*a){
 return a->turretMount.currentStack[0]==1&&ActorCustomGroundPush(a);
}
static int ActorControllerMobileBase(const cod1ActorRecord_t*a){
 const cod1ActorTurretMount_t*m=&a->turretMount;
 return m->initialized&&m->serial==a->serial&&!m->mounted&&ActorControllerPendingGun(m)&&!m->occupiedGun.epoch&&
  !m->pendingOwnerNotify&&!m->pendingStateNotify&&!m->pendingStand&&
  m->blocker1164Known&&!m->blocker1164&&m->claimedNode40Known&&
  (!m->claimedNode40||(m->currentStack[0]==1&&a->critical.stack[0]==1&&a->combat.active&&
    ((a->critical.top==1&&a->critical.stack[1]==9)||ActorCustomCoverPush(a)||
     (!a->critical.top&&a->mapPath.push.heldNode&&a->scriptedController.resumed4))&&ActorCoverBinding(a)))&&
  !a->motion.active&&a->dataInitialized&&a->nativeDataInitialized&&a->alive;
}
static int ActorControllerUnrouted(const cod1ActorRecord_t*a){
 const unsigned lower=a->defaults.pathWords[(0x6f8-0x374)/4]>>16;
 /* 52A30 clears the count and total, not the lower index. A nonzero
  * retained index belongs only to a witnessed PUSH from a real path. */
 return ActorControllerMobileBase(a)&&!a->defaults.pathWords[(0x6f4-0x374)/4]&&
    (a->mapPath.push.selection?(a->mapPath.push.lower==lower&&lower<=32):!lower);
}
/* Cover may be interrupted by PUSH 9, or by REPLACE(8,9) while
 * travelling. Only REPLACE inherits the physical node. Verify its
 * exact identity until the recorded clip releases it on RESUME. */
static int ActorMapScriptedBase(const cod1ActorLease_t*l,const cod1ActorRecord_t*a){
 const int base=a->turretMount.currentStack[0];
 const cod1SentientRecord_t*t;
 if(base!=a->critical.stack[0])return 0;
 if(base==4)return !a->combat.active&&!a->combat.receipt&&!a->combat.enemy.epoch;
 if((base!=2&&base!=1)||a->combat.active!=1||!a->goalGraphReceipt||a->combat.receipt!=a->goalGraphReceipt||
     /* The first assignment may have no explicit positionAssignment.
      * A vehicle passenger can retain this same position through its
      * custom MAIN. The outgoing owner must still prove the selection,
      * tree and pending command before entry. */
    !a->goal.assignment||(!a->goal.assigned&&a->positionAssignment!=a->goal.assignment&&
      (a->goal.assignment!=1||a->positionAssignment||a->initialGoalAssignment||
       (base!=1&&a->scriptedController.currentSource!=GSC_MAP_REACQUIRE&&
         a->scriptedController.currentSource!=GSC_MAP_COMBAT&&!a->mapPath.push.selection&&
         !(a->scriptedController.currentSource==GSC_MAP_CUSTOM&&
           a->scriptedAux.link==FRESH_LINK_ATTACHED&&a->spawnCompletion.operation&&
           a->spawnCompletion.serial==l->serial&&a->dynamicTargetApplied==1&&!a->placedTargetApplied&&
           a->mapPath.releasedSerial&&a->mapPath.releasedTree&&a->mapPath.source==GSC_MAP_CUSTOM)&&
        !(a->mapPath.directInit&&a->mapPath.directTree&&
          a->scriptedController.currentSource>=1&&a->scriptedController.currentSource<=3))))||
    !ActorLeaseValid(l))return 0;
 t=cod1Sentients+l->sentientIndex;
 if(!t->enemyKnown||!ActorRefEqual(&a->combat.enemy,&t->enemy))return 0;
 if(base==1&&(!a->mapPath.push.selection||a->mapPath.push.heldNode))
  return a->turretMount.claimedNode40&&t->rawGoal.node0040&&t->claimGraph==a->goalGraphReceipt&&
   (!a->mapPath.push.selection?!a->mapPath.push.heldNode:
                               t->rawGoal.node0040==a->mapPath.push.heldNode);
 return !a->turretMount.claimedNode40&&!t->rawGoal.node0040&&!t->claimGraph&&!a->mapPath.push.heldNode;
}
/* Only a witnessed overlay can suspend a combat base. At record construction
 * the caller checks the exact pre-registration serial. Every live or
 * released clip must be newer on that same tree, even at path index 0. */
static int ActorMapScriptedPush(const cod1ActorRecord_t*a,uint64_t tree,uint64_t registration){
 const cod1ActorScriptedController_t*m=&a->scriptedController;
 return m->currentSource==4&&m->selectionSerial>1&&a->mapPath.push.selection==m->selectionSerial-1&&
    m->lastSelectionFrame&&a->mapPath.push.frame==m->lastSelectionFrame&&
    tree&&a->mapPath.push.tree==tree&&(!registration||a->mapPath.push.registration<registration);
}
static int ActorMapScriptedStack(const cod1ActorLease_t*l,const cod1ActorRecord_t*a,
 uint64_t tree,uint64_t registration){
 return a->turretMount.currentTop==1&&a->turretMount.currentStack[1]==9&&
    a->critical.top==1&&a->critical.stack[1]==9&&!a->critical.command_count&&
    ActorMapScriptedBase(l,a)&&(!a->combat.active||ActorMapScriptedPush(a,tree,registration));
}
/* A script notification can replace its destination after PUSH 9.
 * 52A30 cleared both counts, but the path cursor is still the one
 * saved by ActorMapRouteEnter. A fresh INIT has no such predecessor.
 * The record registration follows that PUSH on the very same tree. */
static int ActorMapScriptedGoalPath(const cod1ActorRecord_t*a,uint64_t tree,uint64_t registration){
 const unsigned lower=a->defaults.pathWords[(0x6f8-0x374)/4]>>16;
 if(!ActorControllerUnrouted(a))return 0;
 if(!lower)return 1;
 return lower<32&&!a->pathPlanning&&!a->pathGraphReceipt&&
    !a->mapPath.frame&&!a->mapPath.goal&&!a->mapPath.source&&
    registration&&ActorMapScriptedPush(a,tree,registration);
}
static int ActorMapSpawnGoalCurrent(const cod1ActorRecord_t*a){
 return a->initialGoalAssignment==a->goal.assignment&&a->spawnCompletion.operation&&
    a->spawnCompletion.serial==a->serial&&a->dynamicTargetApplied==1&&!a->placedTargetApplied;
}
/* UNLINK moves an already updated passenger clip into world space.
 * The old parent and its inverse must both have been retired. A new
 * prefix cannot use this path to start an unlinked animation. */
static int ActorMapUnlinkedPassenger(const cod1ActorRecord_t*a,const C1NormalRecord*p){
 static const float unbound[12]={0};
 return p&&a->scriptedAux.link==FRESH_LINK_UNATTACHED&&
    (a->turretMount.currentStack[0]==4||
     (a->turretMount.currentStack[0]==2&&a->combat.active&&a->defaults.allocation.cell0120==4))&&
    ActorMapSpawnGoalCurrent(a)&&
    p->value.firstUpdate&&p->updated>=p->created&&p->revision>1&&
    !p->parent.epoch&&!p->parent.slot&&!p->parent.generation&&
    !memcmp(p->bindInverse,unbound,sizeof(unbound));
}
/* On later frames the queued prefix has already been consumed.
 * The old movement source no longer identifies this actor. Check
 * the clip pinned to this clock before dispatching its next SELECT. */
static int ActorMapScriptedClockOwner(const cod1ActorLease_t*l,const cod1ActorRecord_t*a,const C1NormalRecord*p){
 const int base=a->turretMount.currentStack[0];
 return cod1GenericMapOwner.program&&
    cod1GenericMapOwner.epoch==l->entity.epoch&&a->scriptedAux.record==FRESH_AUX_OWNED&&
    a->scriptedAux.prefix==FRESH_PREFIX_UNUSED&&p&&p->present&&p->revision&&p->mapSlot&&p->mapRegistration&&
    p->mapSelection==a->scriptedController.selectionSerial&&p->mapIdentity==cod1FaceFrames[l->actorIndex].identity&&
    (base==2||base==1||(base==4&&a->mapPath.contact.serial&&
      (a->scriptedAux.link==FRESH_LINK_ATTACHED||ActorMapUnlinkedPassenger(a,p))&&
      ActorMapScriptedPush(a,p->mapIdentity,p->mapRegistration)))&&
    !memcmp(&p->lease,l,sizeof(*l))&&ActorMapScriptedStack(l,a,p->mapIdentity,p->mapRegistration);
}
/* A waittill can issue consecutive node commands inside the current
 * animation notification. No new controller selection has happened yet.
 * 0 is unrelated, -1 invalid, 1 owns a live record, 2 owns the ordinary
 * MAIN, 3 belongs to a completed INIT awaiting SELECT, 4 pins the first
 * passenger node and 5 replaces a suspended combat passenger's order.
 * Only the first node establishes an initial assignment. */
static int ActorMapInitialGoalOwner(const cod1ActorLease_t*,C1MapGoalOwner*);
static int ActorMapRunningGoalOwner(const cod1ActorLease_t*,C1MapGoalOwner*,int);
static int ActorMapRecordTracks(const C1GARecord*,unsigned,uint64_t,int);
static int ActorMapDetachedNode(const cod1ActorLease_t*,const cod1ActorRecord_t*,
 const C1GARecord*,const C1NormalRecord*);
static int ActorMapLinkedNode(const cod1ActorLease_t*,const cod1ActorRecord_t*,
 const C1GARecord*,const C1NormalRecord*);
static int ActorMapQueuedPosition(const cod1ActorLease_t*,const cod1ActorRecord_t*,
 const C1GARecord*,const C1NormalRecord*);
static int ActorMapCaptureGoalOwner(const cod1ActorLease_t*l,C1MapGoalOwner*out,int position){
 const unsigned i=l->actorIndex;
 const cod1ActorRecord_t*a=cod1Actors+i;
 const cod1ActorScriptedController_t*m=&a->scriptedController;
 const C1NormalRecord*p=cod1NormalRecords[i];
 const C1GARecord*r=cod1GenericActors+i;
 const int queued=cod1MapTrees.projection[i].queued.selection!=0;
 const int passenger=!position&&!queued&&a->scriptedAux.link==FRESH_LINK_ATTACHED;
 /* A group order can arrive in the wake that queued the dismount.
  * For a first node on a linked crewman, bind the same outgoing record
  * and parent as a vector. Only the node establishes an INIT serial. */
 const int queuedDestination=queued&&(position||a->scriptedAux.link==FRESH_LINK_ATTACHED);
 memset(out,0,sizeof(*out));
 if(cod1GenericMapOwner.program&&!p&&m->entered&&!m->currentSource&&!m->selectionSerial&&
    !a->mapPath.frame&&(a->spawnCompletion.operation?a->dynamicTargetApplied:a->placedTargetApplied))
  return ActorMapInitialGoalOwner(l,out);
 if(cod1GenericMapOwner.program&&a->mapPath.frame&&!p&&GscMapControllerSource(m->currentSource))
  return ActorMapRunningGoalOwner(l,out,!!cod1ActorGoalBusy);
 if(!cod1GenericMapOwner.program||(!(p&&p->mapSlot)&&
    !(m->entered&&m->currentSource==4&&a->turretMount.currentTop==1&&a->turretMount.currentStack[1]==9)))return 0;
 if(!ActorGenericMapMatches(&cod1GenericMapOwner)||cod1GenericMapOwner.epoch!=l->entity.epoch||
    a->motion.busy||a->motion.model||a->stationaryGoal||
    !m->entered||!m->initTask||m->invalid||m->actorSerial!=l->serial||m->currentSource!=4||
    m->force250||m->resumed4||!m->selectionSerial||!m->lastSelectionFrame||
    a->scriptedAux.actorSerial!=l->serial||a->scriptedAux.record!=FRESH_AUX_OWNED||
    (!passenger&&!queuedDestination&&a->scriptedAux.link!=FRESH_LINK_UNATTACHED)||
    !r->used||!r->notify||!p||!p->present||!p->revision||!p->mapSlot||!p->mapRegistration||
    p->mapSelection!=m->selectionSerial||!p->mapIdentity||p->mapIdentity!=r->notify->ownerIdentity||
    (passenger&&!ActorMapLinkedNode(l,a,r,p))||
    (queued?!(queuedDestination?ActorMapQueuedPosition(l,a,r,p):ActorMapDetachedNode(l,a,r,p)):
       (a->scriptedAux.prefix!=FRESH_PREFIX_UNUSED||!ActorMapScriptedStack(l,a,p->mapIdentity,p->mapRegistration)||
        !ActorMapRecordTracks(r,p->value.clip?p->value.clip:p->endOrdinal,p->mapRegistration,p->value.clip!=0)))||
    !ActorMapScriptedGoalPath(a,p->mapIdentity,p->mapRegistration)||
    memcmp(&p->lease,l,sizeof(*l))||
    p->resources!=cod1ScriptedResources.revision||p->runtime!=m->runtime||p->catalog!=m->catalog)return -1;
 out->record=p;out->controller=*m;out->aux=a->scriptedAux.revision;
 out->program=cod1GenericMapOwner.program;out->bank=cod1GenericMapOwner.id;
 out->early=cod1GenericMapOwner.early;out->peer=cod1GenericMapPeer;
 out->resources=p->resources;out->revision=p->revision;out->tree=p->mapIdentity;
 out->slot=p->mapSlot;out->registration=p->mapRegistration;
 if(passenger)return a->turretMount.currentStack[0]==2?5:4;
 return queued&&!position?4:1;
}
static int ActorMapGoalCapture(const cod1ActorLease_t*l,C1MapGoalOwner*out){
 return ActorMapCaptureGoalOwner(l,out,0);
}
static int ActorMapPositionCapture(const cod1ActorLease_t*l,C1MapGoalOwner*out){
 return ActorMapCaptureGoalOwner(l,out,1);
}
static int ActorMapRawGoalCurrent(const cod1ActorLease_t*l,const float position[3]){
 const float*raw;
 if(!ActorLeaseValid(l)||l->kind!=COD1_ACTOR_LEASE_ACTOR)return 0;
 raw=cod1Sentients[l->sentientIndex].rawGoal.position;
 /* 739A0 retains the original bits for a numerically identical target. */
 return position[0]==raw[0]&&position[1]==raw[1]&&position[2]==raw[2];
}
static int ActorControllerFreshDomain(const cod1ActorRecord_t*a){
 return !a->goal.assigned&&!a->positionAssignment&&ActorControllerUnrouted(a);
}
static int ActorMapStoredGoal(const cod1ActorLease_t*,const cod1ActorRecord_t*);
/* A spawned crew member can receive a new node after a vector order
 * while the same scripted state is still running. A first node needs
 * its own write witness from that state. Neither order was the INIT
 * node and there is no displaced gait to carry into REPLACE. */
static int ActorMapRevisedCrewNode(const cod1ActorRecord_t*a){
 const int first=a->goal.assignment==1&&a->goal.changed==1&&a->firstScriptedNodeSelection&&
    a->firstScriptedNodeSelection<=a->scriptedController.selectionSerial&&
    a->scriptedController.currentSource==4;
 return a->alive&&a->spawnCompletion.operation&&a->dynamicTargetApplied==1&&!a->placedTargetApplied&&
    a->goal.assigned==1&&(a->goal.assignment>1||first)&&!a->initialGoalAssignment&&!a->positionAssignment&&
    a->scriptedAux.link==FRESH_LINK_UNATTACHED&&
    a->turretMount.currentStack[0]==4&&a->turretMount.currentTop==1&&a->turretMount.currentStack[1]==9&&
    a->critical.stack[0]==4&&a->critical.top==1&&a->critical.stack[1]==9&&
    !a->turretMount.claimedNode40&&!a->mapPath.push.heldNode&&!a->mapPath.push.selection&&
    !a->mapPath.push.frame&&!a->mapPath.push.tree&&!a->mapPath.push.registration&&!a->mapPath.push.lower;
}
/* PUSH 9 clears the route count and retains the Sentient position
 * and the script's node from INIT or the intervening ordinary MAIN. */
static int ActorMapScriptedGoal(const cod1ActorLease_t*l,const cod1ActorRecord_t*a,int heldContact){
 return (a->goal.assigned==1||(!a->goal.assigned&&(a->positionAssignment==a->goal.assignment||
      (a->combat.active&&a->goal.assignment==1&&!a->initialGoalAssignment&&!a->positionAssignment&&
       a->mapPath.push.selection))))&&
    a->goal.assignment&&
   (a->initialGoalAssignment==a->goal.assignment||
    /* A new vector or node can arrive between two scripted clips,
     * with no route and no intervening ordinary MAIN. */
    (a->spawnCompletion.operation&&a->spawnCompletion.serial==l->serial&&
     a->dynamicTargetApplied&&!a->placedTargetApplied&&!a->initialGoalAssignment&&
     ((!a->goal.assigned&&a->positionAssignment==a->goal.assignment)||ActorMapRevisedCrewNode(a))&&
     !a->mapPath.push.selection&&a->scriptedController.currentSource==4&&
     a->scriptedController.selectionSerial&&a->scriptedController.lastSelectionFrame)||
    (a->mapPath.push.selection&&a->scriptedController.currentSource==4&&
     a->mapPath.push.selection==a->scriptedController.selectionSerial-1&&
     a->mapPath.push.frame==a->scriptedController.lastSelectionFrame))&&
    a->serial==l->serial&&l->serial&&ActorRefEqual(&a->owner,&l->entity)&&
    !cod1ActorGoalBusy&&!a->stationaryGoal&&!a->pathPlanning&&!a->pathGraphReceipt&&
    !a->motion.busy&&!a->motion.model&&ActorMapScriptedBase(l,a)&&
    !a->mapPath.frame&&!a->mapPath.goal&&!a->mapPath.source&&(!a->mapPath.contact.serial||heldContact)&&
    ActorControllerUnrouted(a)&&ActorMapStoredGoal(l,a);
}
static int ActorMapContactPeer(const cod1ActorLease_t*,const cod1ActorLease_t*);
/* A stationary reacquire MAIN retains its search action after ENTER.
 * The category changes from 2 to 4 before the old MAIN is released.
 * Routed sidesteps and a new cover claim belong to another visit. */
static int ActorMapSearchPeerState(const cod1ActorRecord_t*a){
 const cod1ActorScriptedController_t*m=&a->scriptedController;
 return (m->currentSource==GSC_MAP_REACQUIRE||m->currentSource==4)&&
    ((m->timer28>=203&&m->timer28<=206)||m->timer28==208||m->timer28==210)&&
    a->defaults.allocation.cell0120==4&&!a->mapPath.kind&&
    (a->mapPath.push.selection?(!a->mapPath.category&&a->defaults.allocation.cell025c==4):
      (a->mapPath.category==2&&a->defaults.allocation.cell025c==2))&&
    a->initialGoalAssignment==a->goal.assignment&&!a->turretMount.claimedNode40&&!a->mapPath.push.heldNode;
}
/* An attached shooter or a stopped passenger can still touch a second
 * Actor when PUSH 9 retires the route. A passenger must retain the INIT
 * node and the completed PUSH. No branch starts a separation scan. */
static int ActorMapScriptPeer(const cod1ActorLease_t*l,const cod1ActorRecord_t*a,const C1NormalRecord*record){
 const cod1ActorScriptedController_t*m=&a->scriptedController;
 if(l->kind!=COD1_ACTOR_LEASE_ACTOR||l->actorIndex>=COD1_ACTOR_CAPACITY||
    a!=cod1Actors+l->actorIndex||!a->alive||a->serial!=l->serial||m->actorSerial!=l->serial||
    !ActorRefEqual(&a->owner,&l->entity)||!ActorLeaseValid(l)||
    (a->scriptedAux.link!=FRESH_LINK_ATTACHED&&!ActorMapUnlinkedPassenger(a,record))||!EntityLinkScripted(a)||
    a->goal.assigned!=1||a->positionAssignment||a->mapPath.replacement||
    a->pathGraphReceipt||C1PFWord((const unsigned char*)a->defaults.pathWords,0x380)||
    !ActorMapContactPeer(l,&a->mapPath.contact))return 0;
 if(a->turretMount.currentStack[0]==2){
  if(!a->combat.active||a->combat.coverRoot)return 0;
  if(m->timer28==200)return m->currentSource!=GSC_MAP_REACQUIRE&&
     a->defaults.allocation.cell025c==4&&a->defaults.allocation.cell0120==3;
  return ActorMapSearchPeerState(a);
 }
 return a->turretMount.currentStack[0]==4&&!a->combat.active&&!a->combat.coverRoot&&a->defaults.allocation.cell025c==4&&
    m->timer28==500&&a->defaults.allocation.cell0120==2&&a->initialGoalAssignment==a->goal.assignment&&
    !a->turretMount.claimedNode40&&!a->mapPath.push.heldNode&&!a->mapPath.push.lower&&
    !a->mapPath.category&&!a->mapPath.kind&&!a->mapPath.frame&&!a->mapPath.source&&!a->mapPath.goal&&
    ActorMapScriptedPush(a,cod1FaceFrames[l->actorIndex].identity,0);
}
static int ActorMapScriptedStartDomain(const cod1ActorLease_t*l,const cod1ActorRecord_t*a,
 const C1NormalRecord*registered){
 /* ENTER 9 clears the route, not the physical separation peer. Only
  * the live, newly selected overlay may carry it to record start
  * and its first STEP. Registration consumes the queued prefix. */
 const int held=a->mapPath.contact.serial&&a->mapPath.push.registration&&
    (a->scriptedAux.link==FRESH_LINK_UNATTACHED?
      (a->turretMount.currentStack[0]==2&&ActorMapContactHeld(l,a)):ActorMapScriptPeer(l,a,NULL))&&
    (registered?ActorMapScriptedClockOwner(l,a,registered):
     (a->scriptedAux.record==FRESH_AUX_EMPTY&&a->scriptedAux.prefix==FRESH_PREFIX_QUEUE_COMMITTED&&
      ActorMapScriptedStack(l,a,cod1FaceFrames[l->actorIndex].identity,0)));
 return ActorControllerFreshDomain(a)||ActorMapScriptedGoal(l,a,held);
}
static int ActorMapFirstRecordGoal(const C1ControllerOperation*o,const cod1ActorRecord_t*a){
 const cod1ActorLease_t*l=&o->lease;
 const cod1ActorScriptedController_t*m=&a->scriptedController;
 return o->kind==C1CTRL_SELECT&&o->map.bank.program&&o->epoch==o->map.bank.epoch&&
    l->entity.epoch==o->epoch&&l->actorIndex<COD1_ACTOR_CAPACITY&&
    !o->q.step.locomotion_source&&o->q.step.frame_generation&&!o->map.queued.selection&&
    !o->replacing9&&o->before&&!o->recordPointerBefore&&!cod1NormalRecords[l->actorIndex]&&
    !memcmp(&a->goal,&o->before->goal,sizeof(a->goal))&&
    a->positionAssignment==o->before->positionAssignment&&
    a->initialGoalAssignment==o->before->initialGoalAssignment&&a->goalGraphReceipt==o->before->goalGraphReceipt&&
    m->initialized&&m->entered&&!m->invalid&&m->actorSerial==l->serial&&m->initTask&&
    !m->currentSource&&!m->selectionSerial&&!m->lastSelectionFrame&&!m->resumed4&&!m->force250&&
    !a->turretMount.currentTop&&a->turretMount.currentStack[0]==4&&
    a->critical.top==1&&a->critical.stack[0]==4&&a->critical.stack[1]==9&&
    a->critical.command_count==1&&a->critical.commands[0].operation==2&&a->critical.commands[0].state==9&&
    a->scriptedAux.actorSerial==l->serial&&a->scriptedAux.admitted==1&&
    a->scriptedAux.record==FRESH_AUX_EMPTY&&a->scriptedAux.prefix==FRESH_PREFIX_QUEUE_COMMITTED&&
    EntityLinkScripted(a)&&ActorMapScriptedGoal(l,a,0);
}
/* The initial node is read again on SELECT and UPDATE. The same
 * contact can survive registration, unlink and the one visit that
 * frees the clip. ActorMapRecordGoal checks registration, tree,
 * selection and adjacent end frame before calling this predicate. */
static int ActorMapInitialRecordGoal(const C1ControllerOperation*o,const cod1ActorRecord_t*a){
 const cod1ActorLease_t*l=&o->lease;
 const cod1ActorRecord_t*live=cod1Actors+l->actorIndex;
 if(!a->mapPath.contact.serial&&!o->before->mapPath.contact.serial&&!live->mapPath.contact.serial)
  return ActorMapScriptedGoal(l,a,0);
 if(!a->mapPath.push.registration||memcmp(a,live,sizeof(*a))||!ActorMapScriptPeer(l,live,&o->recordBefore)||
    !ActorMapScriptedPush(a,o->recordBefore.mapIdentity,o->recordBefore.mapRegistration))return 0;
 if(memcmp(a,o->before,sizeof(*a))){
  /* The provider has returned but the controller still holds its old
   * snapshot. A linked parent moves the child during this call. Accept
   * the complete, independently predicted actor only at this boundary.
   * ExpectedMatches also checks the entity, tree and real record before
   * publishing the new snapshot. Never rebase a contact or a new PUSH. */
  const C1ControllerExpected*e=o->expected;
  const C1NormalRecord*p=&o->recordBefore;
  if(a!=live||o->kind!=C1CTRL_UPDATE||!o->busy||!e||!o->recordPointerBefore||
     memcmp(a,&e->actor,sizeof(*a))||memcmp(&a->mapPath,&o->before->mapPath,sizeof(a->mapPath))||
     !ActorMapScriptedClockOwner(l,o->before,p))return 0;
  if(p->value.clip){
   if(!e->committed||!e->present||e->recordPointer!=o->recordPointerBefore||
      e->record.updated!=o->now||!cod1NormalRecords[l->actorIndex]||
      !ActorMapScriptedClockOwner(l,live,p))return 0;
  }else if(e->committed||e->present||e->recordPointer||cod1NormalRecords[l->actorIndex]||
      !p->endOrdinal||!p->endFrame||p->endFrame==UINT64_MAX||p->endFrame+1!=o->q.step.frame_generation||
      a->scriptedAux.record!=FRESH_AUX_EMPTY||a->scriptedAux.prefix!=FRESH_PREFIX_UNUSED||
      o->before->scriptedAux.revision==UINT64_MAX||a->scriptedAux.revision!=o->before->scriptedAux.revision+1)return 0;
 }else if(o->recordPointerBefore){
  if(!cod1NormalRecords[l->actorIndex]||!ActorMapScriptedClockOwner(l,live,&o->recordBefore))return 0;
 }else if(cod1NormalRecords[l->actorIndex]||a->scriptedAux.record!=FRESH_AUX_EMPTY||
    a->scriptedAux.prefix!=FRESH_PREFIX_UNUSED||o->recordBefore.mapIdentity!=cod1FaceFrames[l->actorIndex].identity)return 0;
 return ActorMapScriptedGoal(l,a,1);
}
/* A script goal may change during CURRENT, before the next controller choice.
 * Preserve the committed destination while the existing script record owns
 * row 9. A queued restart, path following and a new MAIN remain separate.
 * ActorMapRecordRegistration checks the live row and the single adjacent
 * update allowed to free it, including the period after the pointer clears. */
static int ActorMapSightGoal(const cod1ActorLease_t*,const cod1ActorRecord_t*,uint64_t);
static int ActorMapRecordGoal(const C1ControllerOperation*o,const cod1ActorRecord_t*a,uint64_t graph){
 const cod1ActorScriptedController_t*m=&a->scriptedController;
 const cod1ActorGoalSnapshot_t*g=&a->goal;
 const C1NormalRecord*p=&o->recordBefore;
 const cod1ActorLease_t*l=&o->lease;
 if(!o->map.bank.program||(o->kind!=C1CTRL_SELECT&&o->kind!=C1CTRL_UPDATE)||
    o->q.step.locomotion_source||o->map.queued.selection||o->replacing9||
    o->epoch!=o->map.bank.epoch||l->actorIndex>=COD1_ACTOR_CAPACITY||
    a->serial!=l->serial||!ActorRefEqual(&a->owner,&l->entity)||
    !o->before||!ActorControllerUnrouted(a)||a->motion.busy||a->motion.model||
    a->stationaryGoal||cod1ActorGoalBusy||!g->assignment||
    a->positionAssignment!=o->before->positionAssignment||
    (a->positionAssignment?(g->assigned||g->assignment!=a->positionAssignment):
      g->assigned!=1&&(g->assigned||!a->combat.active||g->assignment!=1||
       a->initialGoalAssignment||!a->mapPath.push.selection))||
    memcmp(g,&o->before->goal,sizeof(*g))||
    !m->entered||m->invalid||m->actorSerial!=l->serial||m->currentSource!=4||
    m->force250||m->resumed4||!m->selectionSerial||!m->lastSelectionFrame||
    m->lastSelectionFrame>o->q.step.frame_generation||
    (m->lastSelectionFrame==o->q.step.frame_generation&&
      (o->kind!=C1CTRL_UPDATE||!o->recordPointerBefore||p->created!=o->now||!p->value.clip||
       (p->value.firstUpdate?p->updated!=o->now:p->updated!=-1)))||
    !p->present||!p->revision||!p->mapSlot||!p->mapRegistration||
    !ActorMapScriptedStack(l,a,p->mapIdentity,p->mapRegistration)||
    p->mapSelection!=m->selectionSerial||p->mapIdentity!=o->treeOwnerIdentity||
    memcmp(&p->lease,l,sizeof(*l))||p->resources!=o->resourceRevision||
    p->runtime!=m->runtime||p->catalog!=m->catalog)return 0;
 if(!o->recordPointerBefore&&(o->kind!=C1CTRL_UPDATE||!o->busy||p->value.clip||
    !p->endOrdinal||!p->endFrame||p->endFrame==UINT64_MAX||
    p->endFrame+1!=o->q.step.frame_generation))return 0;
 {
  /* UPDATE can observe an enemy after a script has committed a goal,
   * before the path takes ownership. Only the current sight callback
   * holds a graph. Check the same record, target and actor without an
   * idle lookup into that busy graph. The outer checks use graph=0. */
  if(graph)return o->kind==C1CTRL_UPDATE&&o->busy&&o->recordPointerBefore&&
     p->updated==o->now&&a->initialGoalAssignment==o->before->initialGoalAssignment&&
     graph==o->before->goalGraphReceipt&&ActorMapSightGoal(l,a,graph);
  if(a->positionAssignment||!g->assigned)
   return a->initialGoalAssignment==o->before->initialGoalAssignment&&
     a->goalGraphReceipt==o->before->goalGraphReceipt&&ActorMapStoredGoal(l,a);
 if(a->initialGoalAssignment==g->assignment)
   return a->initialGoalAssignment==o->before->initialGoalAssignment&&
      a->goalGraphReceipt==o->before->goalGraphReceipt&&ActorMapInitialRecordGoal(o,a);
  if(a->initialGoalAssignment)return 0;
  cod1NodeGoalSource_t node=G_Cod1NodeActorGoalSource(&g->node);
  if(node.status!=1||node.receipt!=a->goalGraphReceipt||memcmp(node.position,g->position,12)||
     !ActorMapRawGoalCurrent(l,g->position))return 0;
  return !node.receipt||node.yaw==cod1Sentients[l->sentientIndex].defaults.cell0020;
 }
}
static int ActorMapSelectedPath(const cod1ActorRecord_t*);
static int ActorMapCombatMoving(const cod1ActorRecord_t*);
static int ActorMapCombatStationary(const cod1ActorRecord_t*);
static int ActorMapCoverFiring(const cod1ActorRecord_t*);
static int ActorMapCombatSearching(const cod1ActorRecord_t*);
static int ActorCustomScriptOwner(const cod1ActorRecord_t*,uint64_t);
static int ActorMapCombatStopped(const cod1ActorRecord_t*);
static int ActorMapClearPath(cod1ActorRecord_t*,const float*);
static int ActorMapDirectInitOwner(const cod1ActorRecord_t*,const cod1ActorLease_t*,uint64_t);
static int ActorMapPainSource(const cod1ActorRecord_t*);
static int ActorPainRelay(const cod1ActorLease_t*,int);
static int ActorMapChangedTravelOwner(const cod1ActorRecord_t*);
static int ActorMapCombatTravel(const cod1ActorRecord_t*);
/* A script may start a clip on arrival or as soon as the actor touches
 * a trigger along the route. The arrival bit describes the old target.
 * The selected gait owns that path until the node write retires it. */
static int ActorMapTravelPushNode(const cod1ActorRecord_t*a,uint64_t frame,int changed){
 const cod1ActorScriptedController_t*m=&a->scriptedController;
 if(!frame||!m->lastSelectionFrame||m->lastSelectionFrame!=frame-1)return 0;
 /* A group order can reach a mounted passenger between the end of
  * a custom firing action and entry into its dismount. The caller
  * checks the exact EXIT 10 / ENTER 9 queue and the released leaf.
  * Only the initial implicit position may become a first node. */
 if(m->currentSource==GSC_MAP_CUSTOM){
  if(a->turretMount.currentStack[0]!=4||a->turretMount.currentStack[1]!=10||
     a->turretMount.claimedNode40||a->combat.active||a->combat.receipt||
     a->scriptedAux.link!=FRESH_LINK_ATTACHED||!a->spawnCompletion.operation||
     a->spawnCompletion.serial!=a->serial||a->dynamicTargetApplied!=1||a->placedTargetApplied||
     a->mapPath.push.selection||a->mapPath.push.heldNode||a->mapPath.goal!=1||
     a->mapPath.source!=GSC_MAP_CUSTOM||a->mapPath.kind!=1||a->mapPath.category!=4||
     a->mapPath.frame!=m->lastSelectionFrame||a->mapPath.contact.serial||
     a->mapPath.singleWait||a->mapPath.timeout||a->pathGraphReceipt||
     a->positionAssignment||a->initialGoalAssignment)return 0;
  return changed?(a->goal.assigned==1&&a->goal.changed==1&&a->goal.assignment==2&&
                  a->mapPath.replacement==a->goal.assignment):
                 (!a->goal.assigned&&!a->goal.changed&&a->goal.assignment==1&&!a->mapPath.replacement);
 }
 if(a->turretMount.currentTop||a->turretMount.currentStack[0]!=2||
    a->critical.stack[0]!=2||a->critical.top!=1||a->critical.stack[1]!=9||
    a->critical.command_count!=1||a->critical.commands[0].operation!=2||
    a->critical.commands[0].state!=9||!ActorMapCombatTravel(a)||
    a->turretMount.claimedNode40||a->combat.coverRoot||a->mapPath.push.selection||
    a->scriptedAux.link!=FRESH_LINK_UNATTACHED||a->goal.assigned!=1||a->positionAssignment||
    a->initialGoalAssignment||a->mapPath.category!=1||a->mapPath.kind||
    (a->mapPath.source!=2&&a->mapPath.source!=3))return 0;
 if(!changed)return a->rawGoalCell078f<=1&&!a->mapPath.singleWait&&!a->mapPath.timeout&&
     !a->nativeMode264&&a->defaults.allocation.cell025c==1&&ActorMapCombatMoving(a);
 return a->mapPath.replacement==a->goal.assignment&&a->goal.assignment-1==a->mapPath.goal&&
        ActorMapChangedTravelOwner(a);
}
/* A motion MAIN still owns its instructions between the animscripted PUSH
 * and the controller service which sends killanimscript. Check the same
 * movement, planned stack, graph and tree at both boundaries. Only SELECT
 * has a saved input for ENTER and may observe the post-ENTER witness. */
static int ActorMapRouteScriptOwner(const cod1ActorLease_t*l,const cod1ActorRecord_t*a,
 const cod1ActorRecord_t*before,uint64_t frame,uint64_t tree,uint64_t program,int writing){
 const cod1ActorScriptedController_t*m=&a->scriptedController;
 const int custom=!before&&ActorCustomGroundPush(a);
 const int pain=m->currentSource==GSC_MAP_PAIN;
 const int retarget=a->mapPath.goal!=a->goal.assignment;
 /* A script can issue SetGoalPos and AnimScripted in the same visit.
  * A stationary shooter still owns the preceding selection until PUSH
  * consumes it. Only accept its next published position. The checks
  * below still validate the live goal, idle path and combat stack. */
 const int positionPush=!writing&&m->currentSource==GSC_MAP_COMBAT&&
    !a->turretMount.currentTop&&a->scriptedAux.link==FRESH_LINK_UNATTACHED&&
    !a->goal.assigned&&a->goal.changed==1&&a->goal.assignment>1&&
    a->positionAssignment==a->goal.assignment&&!a->initialGoalAssignment&&
    a->mapPath.goal==a->goal.assignment-1&&!a->mapPath.replacement;
 /* A passenger at the door may receive the very same node again
  * immediately before boarding. This advances the goal serial without
  * retiring a path. Only the just-completed stationary search owns it. */
 const int refreshedSearch=!writing&&m->currentSource==GSC_MAP_REACQUIRE&&
    m->lastSelectionFrame==frame-1&&!a->turretMount.currentTop&&
    a->turretMount.currentStack[0]==2&&a->scriptedAux.link==FRESH_LINK_UNATTACHED&&
    a->goal.assigned==1&&!a->goal.changed&&a->goal.assignment>1&&
    !a->positionAssignment&&!a->initialGoalAssignment&&!a->mapPath.replacement&&
    a->mapPath.goal==a->goal.assignment-1&&ActorMapSearchStop(a);
 const C1GARecord*r;
 if(l->actorIndex>=COD1_ACTOR_CAPACITY||!frame||!tree||!program||cod1NormalRecords[l->actorIndex]||
    !l->serial||a->serial!=l->serial||!ActorRefEqual(&a->owner,&l->entity)||
    !m->entered||!m->initialized||!m->initTask||m->invalid||m->force250||m->resumed4||
    m->actorSerial!=l->serial||!m->selectionSerial||m->selectionSerial==UINT64_MAX||
    !m->lastSelectionFrame||m->lastSelectionFrame>=frame||m->currentSource<1||
    /* ENTER 7 retires travel but preserves the base action. The queued
     * script can replace pain over combat without an intermediate RESUME.
     * Cover claims and mounted/linked actions need their own handoff. */
    (pain&&(a->turretMount.claimedNode40||m->painHeldNode||m->lastSelectionFrame!=frame-1||
      (a->turretMount.currentStack[0]==4?m->timer28!=500:
       (a->turretMount.currentStack[0]!=2||a->combat.coverRoot||
        a->scriptedAux.link!=FRESH_LINK_UNATTACHED||
        (m->timer28!=200&&!ActorMapCombatTravel(a))))))||
    (m->currentSource>3&&!pain&&m->currentSource!=GSC_MAP_CUSTOM&&
      ((m->currentSource!=GSC_MAP_REACQUIRE&&m->currentSource!=GSC_MAP_COMBAT)||!a->combat.active)&&
      !(a->turretMount.currentStack[0]==1&&m->currentSource>=GSC_MAP_COVER_FIRST&&
        m->currentSource<=GSC_MAP_COVER_LAST))||
    !ActorControllerMobileBase(a)||!ActorMapScriptedBase(l,a)||
    a->stationaryGoal||a->pathPlanning||a->motion.busy||a->motion.model||
    !!cod1ActorGoalBusy!=writing||!a->goal.assignment||!a->goalGraphReceipt||
    (writing&&(before||cod1ActorGoalCancelled||!ActorMapTravelPushNode(a,frame,0)))||
    (before&&(a->goalGraphReceipt!=before->goalGraphReceipt||
      a->initialGoalAssignment!=before->initialGoalAssignment||
      memcmp(&a->goal,&before->goal,sizeof(a->goal))))||!ActorMapStoredGoal(l,a)||
    a->scriptedAux.actorSerial!=l->serial||a->scriptedAux.record!=FRESH_AUX_EMPTY||
    !EntityLinkScripted(a)||a->critical.top!=1||
    (custom?(a->custom244.program!=program||
       (a->turretMount.currentStack[0]==1&&!ActorMapCoverFiring(a))):
      (a->scriptedAux.admitted!=1||a->scriptedAux.prefix!=FRESH_PREFIX_QUEUE_COMMITTED||
       a->critical.stack[1]!=9)))return 0;
 /* A combat walk can enter a critical stop near its script position.
  * SET 9 replaces that physical 8. The outgoing selection still owns
  * category 7 and any retained waypoints until ENTER clears them. */
 const int combatStop=!writing&&m->lastSelectionFrame==frame-1&&
    (m->currentSource==1||m->currentSource==3)&&a->turretMount.currentTop==1&&
    a->turretMount.currentStack[0]==2&&a->scriptedAux.link==FRESH_LINK_UNATTACHED&&
    !a->combat.coverRoot&&ActorMapCombatTravel(a)&&
    (a->mapPath.push.selection?
     (a->turretMount.currentStack[1]==9&&!a->pathGraphReceipt):
     (a->turretMount.currentStack[1]==COD1_CRITICAL_STATE&&!retarget&&ActorMapCombatStopped(a)));
 /* 4E187 owns separation. An attached shooter can push from its
  * stationary aim or pathless search. Only accept that same Actor
  * peer on both SELECT images and the live allocation. The
  * checks below verify the outgoing MAIN or its exact ENTER receipt. */
 if(before&&(m->currentSource==GSC_MAP_COMBAT||m->currentSource==GSC_MAP_REACQUIRE)&&
    a->scriptedAux.link==FRESH_LINK_ATTACHED&&
    (a->mapPath.contact.serial||before->mapPath.contact.serial||cod1Actors[l->actorIndex].mapPath.contact.serial)){
  const cod1ActorRecord_t*live=cod1Actors+l->actorIndex;
  if(writing||m->lastSelectionFrame!=frame-1||memcmp(a,before,sizeof(*a))||
     memcmp(a,live,sizeof(*a))||!ActorMapScriptPeer(l,live,NULL)||
     (a->mapPath.push.selection?(a->mapPath.category||a->mapPath.kind):
      (a->turretMount.currentTop||retarget||
        !(m->currentSource==GSC_MAP_REACQUIRE?ActorMapCombatSearching(a):ActorMapCombatStationary(a)))))return 0;
 }else if(a->mapPath.contact.serial||(before&&before->mapPath.contact.serial)){
  /* A stopped passenger or a combat walker can still touch a neighbour. */
  const cod1ActorRecord_t*live=cod1Actors+l->actorIndex;
  if(!before||writing||m->lastSelectionFrame!=frame-1||
     (!combatStop&&(m->currentSource!=1||a->turretMount.currentStack[0]!=4||a->pathGraphReceipt))||
     live->scriptedController.selectionSerial!=m->selectionSerial||live->pathGraphReceipt!=a->pathGraphReceipt||
     (combatStop&&(memcmp(&before->mapPath,&a->mapPath,sizeof(a->mapPath))||
        memcmp(&live->mapPath,&a->mapPath,sizeof(a->mapPath))||
        memcmp(live->defaults.pathWords,a->defaults.pathWords,sizeof(a->defaults.pathWords))))||
     (a->mapPath.push.selection?
       (live->mapPath.frame||live->mapPath.goal||live->mapPath.source||
        memcmp(&a->mapPath.push,&live->mapPath.push,sizeof(a->mapPath.push))):
       (live->mapPath.source!=m->currentSource||live->mapPath.frame!=m->lastSelectionFrame||
        live->mapPath.push.selection||(combatStop?!ActorMapCombatStopped(live):!ActorMapSelectedPath(live))))||
     memcmp(&before->mapPath.contact,&a->mapPath.contact,sizeof(a->mapPath.contact))||
     memcmp(&live->mapPath.contact,&a->mapPath.contact,sizeof(a->mapPath.contact))||
     !ActorMapContactHeld(l,live))return 0;
 }
 r=cod1GenericActors+l->actorIndex;
 if(!r->notify||r->notify->ownerIdentity!=tree||r->notify->serial==UINT64_MAX||
    r->runtime!=m->runtime||r->catalog!=m->catalog||memcmp(&r->lease,l,sizeof(*l)))return 0;
 /* Before EXIT 10 a grounded custom action still owns the PUSH that
  * released its old cover. ENTER 9 replaces that witness on this tree. */
 if(a->mapPath.push.selection&&!(m->currentSource==GSC_MAP_CUSTOM&&
     a->turretMount.currentStack[1]==10))
  return before&&a->mapPath.push.selection==m->selectionSerial&&a->mapPath.push.frame==frame&&
     a->mapPath.push.tree==tree&&a->mapPath.push.registration==r->notify->serial&&
     a->turretMount.currentTop==1&&a->turretMount.currentStack[1]==9&&!a->critical.command_count&&
     !a->mapPath.frame&&!a->mapPath.goal&&!a->mapPath.source&&!a->pathGraphReceipt&&ActorControllerUnrouted(a);
 if(custom){
  if(m->lastSelectionFrame!=frame-1)return 0;
 }else if(m->currentSource==GSC_MAP_CUSTOM){
  if(!ActorCustomScriptOwner(a,program)||
     (a->mapPath.push.selection&&(a->mapPath.push.tree!=tree||
      a->mapPath.push.registration>r->notify->serial||m->lastSelectionFrame!=frame-1)))return 0;
  }else if(pain){
   /* Only a selected injury reaction with its retired path can
    * be replaced. ActorMapScriptedBase still checks the combat pair. */
   if(!ActorMapPainSource(a)||a->critical.command_count!=1||
      a->critical.commands[0].state!=9||a->critical.commands[0].operation!=1)return 0;
  }else{
   if(a->critical.command_count!=1||a->critical.commands[0].state!=9)return 0;
   if(a->turretMount.currentTop){
    if(a->turretMount.currentTop!=1||a->turretMount.currentStack[1]!=COD1_CRITICAL_STATE||
       a->critical.commands[0].operation!=1)return 0;
    /* A goal notification can resume the script during the last gait
     * or its STOP animation. Only a selected, pathless arrival can
     * replace STOP. A node replacement can remain recorded after travel
     * has bound the new assignment. It must name that same node.
     * ActorMapSelectedPath checks both cleared counts. */
    const int stopped=m->currentSource==1&&m->timer28==500&&
       a->scriptedAux.link==FRESH_LINK_UNATTACHED&&!a->mapPath.contact.serial&&
       (!a->mapPath.replacement||(!retarget&&a->goal.assignment>1&&a->goal.assigned==1&&
         a->goal.changed==1&&!a->positionAssignment&&!a->initialGoalAssignment&&
         a->mapPath.replacement==a->goal.assignment))&&
       !a->pathGraphReceipt&&a->mapPath.category==7&&
       a->defaults.allocation.cell025c==7&&a->defaults.allocation.cell0120==4;
    /* A spawned Actor can start its next clip during the critical
     * part of a run after the previous clip released its tree. The
     * explicit vector is still the active destination, not an arrival.
     * Check the outgoing route below before clearing it on ENTER 9. */
    const int running=!writing&&!retarget&&a->alive&&m->timer28==500&&
       m->currentSource==2&&a->scriptedAux.link==FRESH_LINK_UNATTACHED&&
       a->spawnCompletion.operation&&a->spawnCompletion.serial==l->serial&&
       a->dynamicTargetApplied==1&&!a->placedTargetApplied&&!a->goal.assigned&&
       a->goal.assignment>1&&a->positionAssignment==a->goal.assignment&&!a->initialGoalAssignment&&
       !a->rawGoalCell078f&&!a->mapPath.contact.serial&&a->mapPath.timeout>=0&&
       a->mapPath.timeout<=level.time&&!a->mapPath.singleWait&&!ActorMapYieldState(a)&&
       !a->mapPath.replacement&&a->mapPath.releasedFrame&&
       a->defaults.allocation.cell025c==1&&a->defaults.allocation.cell0120==2&&
       C1PFShort((const unsigned char*)a->defaults.pathWords,0x380)>0;
    if(a->turretMount.currentStack[0]!=1&&m->currentSource!=GSC_MAP_COMBAT&&!combatStop&&
       (a->turretMount.currentStack[0]!=4||a->combat.active||a->turretMount.claimedNode40||
        (a->rawGoalCell078f!=1&&!running)||m->lastSelectionFrame!=frame-1||a->mapPath.kind||
        (!stopped&&((m->currentSource!=2&&m->currentSource!=3)||
          a->mapPath.category!=1||a->pathGraphReceipt!=a->goalGraphReceipt))))return 0;
   }else if(a->critical.commands[0].operation!=2)return 0;
  }
 if(a->mapPath.frame!=m->lastSelectionFrame||
    a->mapPath.source!=m->currentSource||a->mapPath.kind!=m->nativeClass268||
    !a->mapPath.goal||(retarget&&!positionPush&&!refreshedSearch&&!ActorMapTravelPushNode(a,frame,1))||
    /* A stationary aiming MAIN can finish its blend after PUSH 9 or
     * replacement of a retained 8. State 2 has no pending cover or path. */
    (m->currentSource==GSC_MAP_COMBAT&&(a->turretMount.currentStack[0]!=2||
     m->lastSelectionFrame!=frame-1||m->timer28!=200||
     a->pathGraphReceipt||!ActorMapCombatStationary(a)))||
    /* OrdinaryStack would reject the prospective 9. Check the real
     * outgoing travel action against its own path and orientation. */
    (!retarget&&!pain&&m->currentSource!=GSC_MAP_CUSTOM&&m->currentSource!=GSC_MAP_COMBAT&&
     !(a->combat.active?(m->currentSource==GSC_MAP_REACQUIRE?ActorMapCombatSearching(a):
      (ActorMapCombatMoving(a)||ActorMapCombatStopped(a)||ActorMapCoverFiring(a))):ActorMapSelectedPath(a)))||
    (a->pathGraphReceipt&&!C1PFData((const unsigned char*)a->defaults.pathWords,
      g_entities[l->entity.slot].r.currentOrigin)))return 0;
 if(a->mapPath.directInit||a->mapPath.directTree)
  return a->mapPath.directInit==m->initTask&&a->mapPath.directTree==tree&&
     !a->mapPath.releasedFrame&&!a->mapPath.releasedSelection&&!a->mapPath.releasedSerial&&
     !a->mapPath.releasedLeaf&&!a->mapPath.releasedSlot&&!a->mapPath.releasedTree&&
     ActorMapDirectInitOwner(a,l,program);
 return a->mapPath.releasedFrame&&a->mapPath.releasedFrame<=m->lastSelectionFrame&&
    a->mapPath.releasedSelection&&a->mapPath.releasedSelection<m->selectionSerial&&
    a->mapPath.releasedTree==tree&&a->mapPath.releasedSlot&&a->mapPath.releasedLeaf&&
    a->mapPath.releasedSerial&&a->mapPath.releasedSerial<=r->notify->serial;
}
static int ActorMapMovementBeforePush(const cod1ActorLease_t*l,const cod1ActorRecord_t*a,
 uint64_t frame,uint64_t tree,uint64_t program){
 const uint64_t selected=a->scriptedController.lastSelectionFrame;
 /* The outgoing MAIN still owns its last notes after LinkTo. Verify
  * the live edge through ActorMapRouteScriptOwner before each write. */
 return (a->scriptedAux.prefix==FRESH_PREFIX_QUEUE_COMMITTED||ActorCustomCoverPush(a)||
         (a->scriptedController.currentSource==GSC_MAP_REACQUIRE&&ActorCustomGroundPush(a)))&&
        (a->scriptedAux.link==FRESH_LINK_UNATTACHED||a->scriptedAux.link==FRESH_LINK_ATTACHED)&&
        ((a->combat.active&&(a->turretMount.currentStack[0]==2||a->turretMount.currentStack[0]==1))||
         (a->scriptedController.currentSource==GSC_MAP_CUSTOM&&
          a->turretMount.currentStack[0]==4))&&
        selected&&frame>selected&&frame-selected==1&&
        ActorMapRouteScriptOwner(l,a,NULL,frame,tree,program,0);
}
/* A search or a linked gunner can finish the aim it began with
 * SetAimAnims before the scripted action enters. The caller also
 * checks the exact movement owner and instruction receipt. */
static int ActorMapClosingAim(const cod1ActorRecord_t*a){
 const cod1ActorScriptedController_t*c=&a->scriptedController;
 if(c->currentSource==GSC_MAP_CUSTOM)
  return a->scriptedAux.link==FRESH_LINK_ATTACHED&&a->turretMount.currentTop==1&&
      a->turretMount.currentStack[0]==2&&a->turretMount.currentStack[1]==10&&
      a->mapPath.category==4&&c->timer28==210&&a->mapPath.goal==a->goal.assignment&&
      a->critical.command_count==1&&a->critical.commands[0].operation==1&&
      a->critical.commands[0].state==9&&!a->pathGraphReceipt&&
      !C1PFWord((const unsigned char*)a->defaults.pathWords,0x380);
 return c->currentSource==GSC_MAP_REACQUIRE&&!a->turretMount.currentTop&&
     a->turretMount.currentStack[0]==2&&a->mapPath.category==2&&
     (c->timer28==208||c->timer28==210)&&a->mapPath.goal==a->goal.assignment&&
     !a->pathGraphReceipt&&!C1PFWord((const unsigned char*)a->defaults.pathWords,0x380);
}
/* 36E05 can queue a PUSH over a movement visit. A completed
 * scripted POP is not required. Validate the outgoing MAIN and the
 * intermediate post-ENTER actor separately, on each VM service fence. */
static int ActorMapRouteScript(const C1ControllerOperation*o,const cod1ActorRecord_t*a){
 const cod1ActorLease_t*l=&o->lease;
 const uint64_t frame=o->q.step.frame_generation;
 if(o->kind!=C1CTRL_SELECT||!o->map.bank.program||o->map.bank.epoch!=o->epoch||
    l->entity.epoch!=o->epoch||l->actorIndex>=COD1_ACTOR_CAPACITY||!frame||
    o->q.step.locomotion_source||o->map.queued.selection||o->replacing9||!o->before||
    o->recordPointerBefore)return 0;
 return ActorMapRouteScriptOwner(l,a,o->before,frame,o->treeOwnerIdentity,o->map.bank.program,0);
}
/* Work on the private state consumer copy. 5F2E0 carries the traversed
 * area before 52A30 clears the route count. The destination survives. */
static int ActorMapRouteEnter(const C1ControllerOperation*o,cod1ActorRecord_t*a){
 const cod1ActorLease_t*l=&o->lease;
 const unsigned lower=a->defaults.pathWords[(0x6f8-0x374)/4]>>16;
 if(lower>32||!ActorMapClearPath(a,g_entities[l->entity.slot].r.currentOrigin))return 0;
 if(a->turretMount.currentStack[0]==1&&a->scriptedController.currentSource!=GSC_MAP_CUSTOM){
  if(!a->turretMount.claimedNode40||a->mapPath.push.heldNode)return 0;
  if(a->turretMount.currentTop==1)
   a->mapPath.push.heldNode=cod1Sentients[l->sentientIndex].rawGoal.node0040;
  else{
   /* Private prediction of EXIT1. The live claim is released only
    * after the retained MAIN and live node pass replacement checks. */
   a->turretMount.claimedNode40=0;a->combat.coverRoot=0;
  }
 }
 a->mapPath.push.lower=lower;
 a->mapPath.push.selection=a->scriptedController.selectionSerial;
 a->mapPath.push.frame=o->q.step.frame_generation;
 a->mapPath.push.tree=o->treeOwnerIdentity;
 a->mapPath.push.registration=cod1GenericActors[l->actorIndex].notify->serial;
 a->mapPath.frame=a->mapPath.goal=0;
 a->mapPath.replacement=0;
 a->mapPath.source=a->mapPath.kind=a->mapPath.category=0;
 a->mapPath.directInit=a->mapPath.directTree=0;
 a->mapPath.releasedFrame=a->mapPath.releasedTree=a->mapPath.releasedSlot=0;
 a->mapPath.releasedSelection=a->mapPath.releasedSerial=a->mapPath.releasedLeaf=0;
 a->mapPath.releasedQueueFrame=0;
 memset(&a->mapPath.releasedParent,0,sizeof(a->mapPath.releasedParent));
 a->mapPath.releasedAux=0;
 return ActorControllerUnrouted(a);
}
/* A spawned actor may reach a later script node before PUSH 9 or
 * receive setgoalpos between clips. On foot the suspended stop
 * must still be under the same scripted state on both stacks. */
static int ActorMapStoppedScriptGoal(const cod1ActorRecord_t*a){
 return a->turretMount.currentStack[0]==4&&
    (a->scriptedAux.link==FRESH_LINK_ATTACHED||
     (a->scriptedAux.link==FRESH_LINK_UNATTACHED&&a->alive&&
      a->scriptedController.timer28==500&&
      a->turretMount.currentTop==1&&a->turretMount.currentStack[1]==9&&
      a->critical.top==1&&a->critical.stack[1]==9))&&
    a->spawnCompletion.operation&&a->spawnCompletion.serial==a->serial&&
    a->dynamicTargetApplied==1&&!a->placedTargetApplied&&
    a->goal.assignment>1&&!a->initialGoalAssignment&&
    ((a->goal.assigned==1&&!a->positionAssignment)||
     (!a->goal.assigned&&a->positionAssignment==a->goal.assignment))&&
    !a->turretMount.claimedNode40&&!a->mapPath.push.heldNode&&!a->mapPath.push.lower&&
    a->mapPath.push.selection&&a->mapPath.push.registration;
}
/* REPLACE 9 keeps a suspended base. The live queue certified the old
 * clip and tree before EXIT. Chain its registration to the next MAIN. */
static void ActorMapRenewPush(cod1ActorRecord_t*a,int base,uint64_t selection,uint64_t frame,uint64_t registration){
 if(base==2||base==1||ActorMapStoppedScriptGoal(a)||
    (base==4&&a->scriptedAux.link==FRESH_LINK_UNATTACHED&&
     a->spawnCompletion.operation&&a->initialGoalAssignment==a->goal.assignment)){
  a->mapPath.push.selection=selection;
  a->mapPath.push.frame=frame;
  a->mapPath.push.registration=registration;
 }else memset(&a->mapPath.push,0,sizeof(a->mapPath.push));
}
/* A loop may restart on an INIT node or position. A spawned crewman
 * can also receive setgoalpos between two scripted clips. Keep the
 * existing graph, require the same receiver and exclude routed goals. */
static int ActorMapRestartPosition(const cod1ActorLease_t*l,const cod1ActorRecord_t*a){
 const cod1SentientRecord_t*s;
 const int base=a->turretMount.currentStack[0];
 /* A spawner may give an Actor a node before its first scripted clip.
  * A stationary loop and a linked passenger both retain that node
  * while there is no displaced movement, node claim or combat visit. */
 const int spawned=a->spawnCompletion.operation&&a->spawnCompletion.serial==l->serial&&
    a->dynamicTargetApplied&&!a->placedTargetApplied;
 const int initialNode=base==4&&a->goal.assigned==1&&!a->positionAssignment&&
    a->initialGoalAssignment==a->goal.assignment&&!a->mapPath.push.selection&&
    !a->mapPath.push.heldNode&&!a->combat.active&&!a->combat.receipt;
 if(!a->goal.assignment||base!=a->critical.stack[0]||l->actorIndex>=COD1_ACTOR_CAPACITY||
    (base!=4&&((base!=2&&base!=1)||!a->mapPath.push.selection||!a->mapPath.push.registration)))return 0;
 /* A placed soldier can board or start a sequence on foot. A spawned
  * passenger can receive a new node on board. Each REPLACE 9 must own
  * the same node, suspended combat base and selection on the live tree. */
 const int placed=a->placedTargetApplied==1&&!a->dynamicTargetApplied&&
     !a->spawnCompletion.operation&&!a->spawnCompletion.serial;
 if(base==1){
  /* PUSH 9 suspended cover and released the physical node. A second
   * clip can keep the pending leader without claiming the node again.
   * ActorMapScriptedGoal checks the live leader and its graph. */
  if(!placed||!a->alive||a->scriptedAux.link!=FRESH_LINK_UNATTACHED||!EntityLinkScripted(a)||
     a->turretMount.currentTop!=1||a->turretMount.currentStack[1]!=9||
     a->critical.top!=1||a->critical.stack[1]!=9||a->combat.coverRoot||
     a->goal.assigned||a->goal.assignment<=1||a->positionAssignment!=a->goal.assignment||
     a->initialGoalAssignment||a->mapPath.push.lower||a->mapPath.push.heldNode||
     !ActorMapScriptedPush(a,cod1FaceFrames[l->actorIndex].identity,0)||
     !ActorMapScriptedGoal(l,a,0))return 0;
  s=cod1Sentients+l->sentientIndex;
  return s->rawGoal.entityGoal.epoch==l->entity.epoch&&s->rawGoal.entityGoal.generation&&
      s->followPending==1&&!s->rawGoal.node004c;
 }
 const int combatGoal=base==2&&a->combat.active&&
     (placed||(spawned&&a->dynamicTargetApplied==1&&a->scriptedAux.link==FRESH_LINK_ATTACHED))&&
     ((a->goal.assigned==1&&!a->positionAssignment)||
      (!a->goal.assigned&&a->scriptedAux.link==FRESH_LINK_ATTACHED&&
       a->positionAssignment==a->goal.assignment))&&
     !a->initialGoalAssignment&&a->goal.assignment>1&&
     ActorMapScriptedPush(a,cod1FaceFrames[l->actorIndex].identity,0);
 if(a->scriptedAux.link==FRESH_LINK_ATTACHED||
    (a->scriptedAux.link==FRESH_LINK_UNATTACHED&&combatGoal)){
  /* A linked idle may receive its first vector after INIT while a
   * replacement is queued. A live-record write has no INIT serial.
   * Combat may instead have populated the position without a script. */
  const int initialPosition=!a->goal.assigned&&
     ((a->initialGoalAssignment==a->goal.assignment&&a->positionAssignment==a->goal.assignment)||
      (base==4&&a->goal.assignment==1&&a->positionAssignment==1&&!a->initialGoalAssignment&&
       !a->mapPath.push.selection&&!a->mapPath.push.heldNode&&!a->turretMount.claimedNode40)||
      (base==2&&a->combat.active&&a->goal.assignment==1&&
       !a->initialGoalAssignment&&!a->positionAssignment));
  const int stoppedGoal=ActorMapStoppedScriptGoal(a)&&
     ActorMapScriptedPush(a,cod1FaceFrames[l->actorIndex].identity,0);
  if((!combatGoal&&!stoppedGoal&&!(spawned&&(initialNode||initialPosition)))||
     !EntityLinkScripted(a)||a->mapPath.push.lower||
     (a->mapPath.push.selection?
       (!a->mapPath.push.tree||a->scriptedController.selectionSerial<=1||
        a->mapPath.push.selection!=a->scriptedController.selectionSerial-1||
        !a->mapPath.push.frame||a->mapPath.push.frame!=a->scriptedController.lastSelectionFrame):
       (a->mapPath.push.frame||a->mapPath.push.tree||a->mapPath.push.registration)))return 0;
 }else if(a->scriptedAux.link==FRESH_LINK_UNATTACHED&&a->mapPath.push.selection){
  /* The walk and subsequent goal writes retain the live PUSH. */
  const int initial=a->initialGoalAssignment==a->goal.assignment;
  const int stopped=base==4&&ActorMapStoppedScriptGoal(a);
  const int combat=base==2&&a->combat.active&&a->dynamicTargetApplied==1&&
      (initial||(!a->initialGoalAssignment&&a->goal.assignment>1));
  const int node=base==4&&(initial||stopped)&&a->alive&&a->dynamicTargetApplied==1&&
      a->goal.assigned==1&&!a->positionAssignment&&!a->turretMount.claimedNode40&&
      a->turretMount.currentTop==1&&a->turretMount.currentStack[1]==9&&
      a->critical.top==1&&a->critical.stack[1]==9;
  if(!(base==4?(initial||stopped):combat)||!spawned||
     (!node&&(a->goal.assigned||a->positionAssignment!=a->goal.assignment))||
     !EntityLinkScripted(a)||a->mapPath.push.lower||a->mapPath.push.heldNode||
     !ActorMapScriptedPush(a,cod1FaceFrames[l->actorIndex].identity,0))return 0;
 }else if(a->scriptedAux.link!=FRESH_LINK_UNATTACHED||
    a->mapPath.push.selection||a->mapPath.push.frame||a->mapPath.push.tree||
    a->mapPath.push.registration||a->mapPath.push.lower)return 0;
 else if(a->spawnCompletion.operation){
  if(!spawned||!EntityLinkScripted(a)||
     ((a->initialGoalAssignment||a->goal.assigned)&&!initialNode&&!ActorMapRevisedCrewNode(a)))return 0;
 }else if(!a->placedTargetApplied||a->dynamicTargetApplied||
    a->initialGoalAssignment!=a->goal.assignment)return 0;
 if(!ActorMapScriptedGoal(l,a,0))return 0;
 s=cod1Sentients+l->sentientIndex;
 if(s->rawGoal.node004c&&base==4&&a->goal.assigned&&a->scriptedAux.link==FRESH_LINK_UNATTACHED&&
    (a->mapPath.push.selection||ActorMapRevisedCrewNode(a)))return 0;
 return !s->rawGoal.entityGoal.epoch&&!s->followPending&&!s->rawGoal.node0040&&!s->claimGraph;
}
static int ActorMapQueuedSelection(const C1ControllerOperation*,const C1GARecord*);
/* Before EXIT9 the previous record and the replace command still exist.
 * After EXIT9 only this operation may use the released row and aux+1.
 * Keep both checks on the live selection, also when validating the stage. */
static int ActorMapRestartSelection(const C1ControllerOperation*o,const cod1ActorRecord_t*a){
 const cod1ActorLease_t*l=&o->lease;
 const cod1ActorRecord_t*live;
 if(o->kind!=C1CTRL_SELECT||!o->map.bank.program||o->epoch!=o->map.bank.epoch||
    l->entity.epoch!=o->epoch||l->actorIndex>=COD1_ACTOR_CAPACITY||!o->before||
    o->q.step.locomotion_source||!o->map.queued.selection)return 0;
 live=cod1Actors+l->actorIndex;
 return (a==live||(a==o->stage&&!memcmp(a,live,sizeof(*a))))&&
    !memcmp(&a->goal,&o->before->goal,sizeof(a->goal))&&
    a->positionAssignment==o->before->positionAssignment&&
    a->initialGoalAssignment==o->before->initialGoalAssignment&&
    a->goalGraphReceipt==o->before->goalGraphReceipt&&ActorMapRestartPosition(l,a)&&
    ActorMapQueuedSelection(o,cod1GenericActors+l->actorIndex);
}
static int ActorMapScriptedPredecessor(int source){
 return (source>=1&&source<=3)||source==GSC_MAP_REACQUIRE||source==GSC_MAP_COMBAT||
        source==GSC_MAP_PAIN||source==GSC_MAP_CUSTOM||
        (source>=GSC_MAP_COVER_FIRST&&source<=GSC_MAP_COVER_LAST);
}
static int ActorControllerRecordDomain(const C1ControllerOperation*o,const cod1ActorRecord_t*a){
 if(o->map.bank.program&&ActorMapScriptedPredecessor(a->scriptedController.currentSource))
  return ActorMapRouteScript(o,a);
 if(a->turretMount.currentStack[0]==2||a->turretMount.currentStack[0]==1)
  return (o->map.bank.program&&o->map.queued.selection)?
    ActorMapRestartSelection(o,a):ActorMapRecordGoal(o,a,0);
 return ActorControllerFreshDomain(a)||ActorMapFirstRecordGoal(o,a)||ActorMapRecordGoal(o,a,0)||
    (o->map.bank.program&&o->map.queued.selection&&ActorMapRestartSelection(o,a));
}
/* After a grounded first goal, the empty native path and real script record still own row4/9 transitions. */
static int TrainingJumperLanding(const C1ControllerOperation *o,const cod1ActorRecord_t *a){
 const cod1ActorScriptedController_t*m=&a->scriptedController;
 return TrainingJumperExitNode(&o->lease.entity,a->goal.assignment,&a->goal.node)&&
    a->goal.assigned&&!a->motion.active&&!a->turretMount.mounted&&a->alive&&
    m->entered&&!m->invalid&&m->actorSerial==o->lease.serial&&m->currentSource==4&&
    a->turretMount.currentTop==1&&a->turretMount.currentStack[1]==9&&
    a->critical.top==1&&a->critical.stack[1]==9&&!a->critical.command_count;
}
static int FoleyArrivedGround(const C1ControllerOperation *o,const cod1ActorRecord_t *a){
 const cod1ActorTurretMount_t*m=&a->turretMount;
 const cod1ActorMotion_t*move=&a->motion;
 const gentity_t*e=o->entity;
 if((o->kind!=C1CTRL_SELECT&&o->kind!=C1CTRL_UPDATE) || o->stage!=a || !ActorLeaseValid(&o->lease) ||
    !ActorRefEqual(&a->owner,&o->lease.entity) || a->serial!=o->lease.serial ||
    !e->targetname || strcmp(e->targetname,"foley") ||
    !e->classname || strcmp(e->classname,"actor_ally_airborne_officer_thompson") ||
    !e->r.linked || !(e->r.svFlags&SVF_NOCLIENT) || e->client || e->r.bmodel ||
    !a->spatial.linked || !a->dobj.present || a->dobj.busy || a->spatial.busy ||
    !a->alive || !a->nativeDataInitialized || !a->dataInitialized)return 0;
 if(!m->initialized || m->serial!=a->serial || m->mounted || m->requestedGun.epoch ||
    m->occupiedGun.epoch || m->pendingOwnerNotify || m->pendingStateNotify || m->pendingStand ||
    !m->blocker1164Known || m->blocker1164 || !m->claimedNode40Known || m->claimedNode40 ||
    a->defaults.pathWords[(0x6f4-0x374)/4] || (a->defaults.pathWords[(0x6f8-0x374)/4]>>16))return 0;
 if(!a->goal.assigned || !G_Cod1FoleyCourseGoal(a->goal.assignment,&a->goal.node) || !move->active || move->model ||
    move->busy || move->moving || move->blocked || !move->arrived ||
    move->assignment!=a->goal.assignment || move->notified!=a->goal.assignment ||
    !(move->travelled>0.f) || move->lastTime>o->now ||
    memcmp(e->r.currentOrigin,a->nativeData.entity.origin,12) ||
    memcmp(e->r.currentOrigin,a->goal.position,2*sizeof(float)))return 0;
 return 1;
}
/* While an original animscripted gesture owns row 9, setgoalnode
 * changes the sentient's destination. Native GAME keeps applying the
 * scripted root until the normal record releases it, including mid-walk. */
static int InstructorCourseGoal(const C1ControllerOperation *o,const cod1ActorRecord_t *a){
 const gentity_t *e=o->entity;
 const cod1ActorTurretMount_t *m=&a->turretMount;
 cod1PlacedGoal_t placed;
 if((o->kind!=C1CTRL_SELECT && o->kind!=C1CTRL_UPDATE) || o->stage!=a ||
    !ActorLeaseValid(&o->lease) || !ActorRefEqual(&a->owner,&o->lease.entity) ||
    a->serial!=o->lease.serial || !e->targetname || (strcmp(e->targetname,"moody") && strcmp(e->targetname,"foley")) ||
    !e->classname || strcmp(e->classname,"actor_ally_airborne_officer_thompson") ||
    !e->r.linked || !(e->r.svFlags&SVF_NOCLIENT) || e->client || e->r.bmodel ||
    !a->spatial.linked || !a->dobj.present || a->spatial.busy || a->dobj.busy ||
    !a->alive || !a->dataInitialized || !a->nativeDataInitialized || !m->initialized ||
    m->serial!=a->serial || m->mounted || m->requestedGun.epoch || m->occupiedGun.epoch ||
    m->pendingOwnerNotify || m->pendingStateNotify || m->pendingStand ||
    !m->blocker1164Known || m->blocker1164 || !m->claimedNode40Known || m->claimedNode40 ||
    a->motion.busy || a->motion.model || !a->goal.assigned ||
    !(strcmp(e->targetname,"foley") ? G_Cod1MoodyCourseGoal(a->goal.assignment,&a->goal.node) : G_Cod1FoleyCourseGoal(a->goal.assignment,&a->goal.node)) ||
    a->defaults.pathWords[(0x6f4-0x374)/4] || (a->defaults.pathWords[(0x6f8-0x374)/4]>>16) ||
    memcmp(e->r.currentOrigin,a->nativeData.entity.origin,12))return 0;
 placed=G_Cod1TrainingPlacedGoal(&o->lease.entity,a->goal.assignment,&a->goal.node);
 return placed.status==1 &&
    !memcmp(placed.position,cod1Sentients[o->lease.sentientIndex].rawGoal.position,12);
}
static int TowerOrArrivedGround(const C1ControllerOperation *o,const cod1ActorRecord_t *a){
 return FoleyArrivedGround(o,a) || InstructorCourseGoal(o,a);
}
static int FoleyArrivedBody(const C1ControllerOperation *o,const cod1ActorRecord_t *a){
 const C1NormalRecord *n;
 if((o->kind!=C1CTRL_UPDATE && o->kind!=C1CTRL_SELECT)||!TowerOrArrivedGround(o,a)||
    !a->scriptedController.entered||a->scriptedController.invalid||a->scriptedController.resumed4||
    a->scriptedController.actorSerial!=o->lease.serial||!a->scriptedController.selectionSerial||
    a->scriptedController.currentSource!=4||a->scriptedController.force250||
    a->turretMount.currentTop!=1||a->turretMount.currentStack[0]!=4||a->turretMount.currentStack[1]!=9||
    a->critical.command_count||a->critical.top!=1||a->critical.stack[0]!=4||a->critical.stack[1]!=9)return 0;
 n=cod1NormalRecords[o->lease.actorIndex];
 if(!n)return a->scriptedAux.record==FRESH_AUX_EMPTY && !o->recordPointerBefore;
 return o->recordPointerBefore==n && n->present && n->revision && !memcmp(&n->lease,&o->lease,sizeof(n->lease)) &&
    n->runtime==a->scriptedController.runtime && n->catalog==a->scriptedController.catalog &&
    n->resources==cod1ScriptedResources.revision && a->scriptedAux.record==FRESH_AUX_OWNED &&
    ((InstructorCourseGoal(o,a) && C1ASB14_Body(ActorScriptedIndex(n->value.clip))) ||
     n->value.clip==893 || n->value.clip==895 || n->value.clip==896 || n->value.clip==897 || (!n->value.clip && n->value.firstUpdate && n->updated>=n->created));
}
static int FoleyArrivedSelect(const C1ControllerOperation *o,const cod1ActorRecord_t *a){
 const cod1ActorTurretMount_t*m=&a->turretMount;
 if(o->kind!=C1CTRL_SELECT || !TowerOrArrivedGround(o,a))return 0;
 return a->scriptedController.resumed4 && a->scriptedController.entered &&
    !a->scriptedController.invalid && a->scriptedController.selectionSerial &&
    a->scriptedController.actorSerial==o->lease.serial && a->scriptedController.currentSource==4 &&
    !m->currentTop && m->currentStack[0]==4 && !o->recordPointerBefore &&
    a->critical.command_count==1 && a->critical.top==1 && a->critical.stack[0]==4 &&
    a->critical.stack[1]==9 && a->critical.commands[0].operation==2 &&
    a->critical.commands[0].state==9 && a->scriptedAux.prefix==FRESH_PREFIX_QUEUE_COMMITTED &&
    a->scriptedAux.record==FRESH_AUX_EMPTY && a->scriptedAux.link==FRESH_LINK_UNATTACHED;
}

static void ActorControllerRouteEmptyEnter(cod1ActorRecord_t*a){
 /* Actual5F2E0 count0/index0 path has no effect. Exact row4/9 clears6F4/6F6,
  * NOT index6FA. Both words are this one actual canonical path DWORD. */
 a->defaults.pathWords[(0x6f4-0x374)/4]=0;a->defaults.cell0774=0;
}
static int ActorMapSuppressedDeath(const cod1ActorRecord_t*,const C1FaceFrame*);
static int ActorControllerClosedFrame(const C1ControllerOperation*o){
 const C1FaceFrame*f=cod1FaceFrames+o->lease.actorIndex;
 return o->q.step.frame_generation&&ActorScriptedClockSelected(o->lease.actorIndex)&&
  f->frame==o->q.step.frame_generation&&f->tick==o->now&&!f->open&&!f->count&&!f->poisoned&&
  (f->done||(o->kind==C1CTRL_SELECT&&o->map.bank.program&&o->q.step.locomotion_source==GSC_MAP_DEATH&&
             ActorMapSuppressedDeath(cod1Actors+o->lease.actorIndex,f)))&&
  f->runtime==o->q.step.runtime_identity&&f->catalog==o->q.step.catalog_identity&&
  !memcmp(&f->lease,&o->lease,sizeof(o->lease));
}
/* Expected heap is protected by ActorControllerPrivate. Clone allocation
 * is completed before a provider grant or any irreversible effect. */
static int ActorControllerExpectedBase(C1ControllerOperation*o){
 C1ControllerExpected*e;if(o->expected||!ActorControllerScope(o))return 0;
 e=calloc(1,sizeof(*e));if(!e)return 0;o->expected=e;
 e->actor=*o->before;e->entity=*o->entity;ActorControllerFrameRestore(&e->frame,&o->frameBefore);
 e->recordPointer=o->recordPointerBefore;e->record=o->recordBefore;
 e->nativeStaticPresent=o->nativeStaticPresent;e->nativeStatic=o->nativeStaticBefore;
 const C1GARecord *g=cod1GenericActors+o->lease.actorIndex;
 if(g->names && g->notify && g->notify->nameCount<=C1GA_COUNT && (e->readTreeRevision=ActorXAnimReadRevision(g))!=0){
  e->generic=*g;return 1;
 }
 return ActorGenericClone(&e->generic,g);
}
/* Metadata-only providers cannot publish tree edits. Promote the expectation
 * to a private copy only when predicting the finished-clip SetAnim. */
static int ActorControllerExpectedOwnTree(C1ControllerExpected *e){
 C1GARecord source;
 if(!e->readTreeRevision)return 1;
 source=e->generic;e->readTreeRevision=0;
 return ActorGenericClone(&e->generic,&source);
}
static int ActorControllerExpectedTree(const C1ControllerOperation *o,const C1ControllerExpected *e,const C1GARecord *g){
 C1GARecord h=e->generic;
 if(!g->nodes || !g->notify || !e->generic.nodes || !e->generic.notify)return 0;
 if(e->readTreeRevision)
  return !memcmp(g,&h,sizeof(h)) && g->notify->ownerIdentity==o->treeOwnerIdentity &&
         ActorXAnimReadRevision(g)==e->readTreeRevision;
 h.nodes=g->nodes;h.notify=g->notify;h.names=g->names;
 return !memcmp(g,&h,sizeof(h)) &&
        R242ExactATRBytesEqual(g->nodes,e->generic.nodes,C1GA_COUNT*sizeof(*g->nodes)) &&
        R242ExactATRBytesEqual(g->notify,e->generic.notify,sizeof(*g->notify)) && ActorGenericNamesEqual(g,&e->generic);
}
/* Full callback-free output comparison. Non-null replacement owned arrays
 * may reuse an address; identity is not inferred from malloc address novelty. */
static int ActorControllerExpectedMatches(C1ControllerOperation*o){
 const C1ControllerExpected*e=o->expected;const C1GARecord*g;
 const C1NormalRecord*r;const cod1EntityNativeStaticRecord_t*s;
 if(!e||!ActorControllerIdentity(o)||o->checking||cod1GenericOperation.busy||
    cod1FaceFrameOperation||cod1NormalUpdate.busy||cod1NormalOperation.busy)return 0;
 g=cod1GenericActors+o->lease.actorIndex;r=cod1NormalRecords[o->lease.actorIndex];
 s=NativeStaticFind(&o->lease.entity);
 return ActorControllerExpectedTree(o,e,g)&&
  R242ExactATRBytesEqual(cod1FaceFrames+o->lease.actorIndex,&e->frame,sizeof(e->frame))&&
#if defined(COD1_ACTOR_FACE_BATCH) && COD1_ACTOR_FACE_BATCH
  (!e->frame.count||ActorFacePacketSame(&e->frame,cod1ControllerNotes.bytes,o->frameBefore.nonzero))&&
#endif
  r==e->recordPointer&&(!r||R242ExactATRBytesEqual(r,&e->record,sizeof(*r)))&&
  ((s!=NULL)==e->nativeStaticPresent)&&(!s||R242ExactATRBytesEqual(s,&e->nativeStatic,sizeof(*s)))&&
  R242ExactATRBytesEqual(cod1Actors+o->lease.actorIndex,&e->actor,sizeof(e->actor))&&
  R242ExactATRBytesEqual(g_entities+o->lease.entity.slot,&e->entity,sizeof(e->entity));
}
/* No callback between output verification and accepting the new owner stamp. */
static void ActorControllerExpectedRebase(C1ControllerOperation*o,int actorStage){
 C1ControllerExpected*e=o->expected;
 o->treeOwnerIdentity=e->generic.notify->ownerIdentity;
 o->genericHeaderBefore=cod1GenericActors[o->lease.actorIndex];ActorControllerFrameStore(&o->frameBefore,&e->frame);
 o->recordPointerBefore=e->recordPointer;o->recordBefore=e->record;
 o->nativeStaticPresent=e->nativeStaticPresent;o->nativeStaticBefore=e->nativeStatic;
 *o->before=e->actor;*o->entity=e->entity;if(actorStage)*o->stage=e->actor;
 ActorControllerExpectedFree(o);
}
static int ActorControllerInitClock(C1ControllerOperation*o){
 C1ControllerExpected*e;GscEntityRef ref=o->lease.entity;int called,finished;
 if(!C1ObserveInit("ActorControllerExpectedBase(o)",ActorControllerExpectedBase(o)))return 0;e=o->expected;
 if(e->frame.selected||e->frame.count||e->generic.tick!=o->now||
    ActorGenericNamedActive(e->readTreeRevision ? cod1GenericActors+o->lease.actorIndex : &e->generic)||e->generic.revision==UINT64_MAX)return 0;
 memset(&e->frame,0,sizeof(e->frame));e->frame.selected=e->frame.scripted=1;
 e->frame.tick=o->now;e->frame.gameFrame=level.framenum;e->frame.runtime=e->generic.runtime;e->frame.catalog=e->generic.catalog;
 e->frame.identity=e->generic.notify->ownerIdentity;e->frame.lease=o->lease;
 if(!ActorScriptedMap(&e->frame))return 0;++e->generic.revision;e->committed=1;
 if(!ActorControllerCurrent(o)||!ActorControllerProviderArm(C1CP_CLOCK_SELECT,&ref,o->now,ActorControllerCurrent,o))return 0;
 called=G_Cod1ActorScriptedClockSelect(&ref,o->now,ActorControllerCurrent,o);
 finished=ActorControllerProviderFinish(C1CP_CLOCK_SELECT,1);
 if(!called||!finished||!ActorControllerExpectedMatches(o))return 0;
 /* Preserve staged row4 entry/timers: those are not committed actor bytes yet. */
 ActorControllerExpectedRebase(o,0);return ActorControllerCurrent(o);
}
static int ActorControllerInitReturnSelected(void*u,const GscActorInitReturnRequest*input,char*error,size_t cap,
 int(*current)(void*),void*ctx,int dynamic){C1ControllerOperation*o=&cod1ControllerOperation;
 cod1ActorScriptedController_t*m;cod1ActorRecord_t*a;GscEntityRef ref;int ok=0;(void)u;
 if(!input||!ActorGoalBuffers(input,sizeof(*input),NULL,0,error,cap))return 0;ref=input->entity;
 /* Trust boundary: configured Session invokes ONLY after actual canonical
  * animscripts/init::main normal pop, with authenticated returningFrame.self.
  * task_serial is an identity supplied by that VM owner, never ready proof. */
 if(g_debugMove.integer&&ref.slot<MAX_GENTITIES && cod1ActorByEntity[ref.slot]){
 unsigned idx=cod1ActorByEntity[ref.slot]-1;
 if(idx<COD1_ACTOR_CAPACITY){C1GARecord *g=cod1GenericActors+idx;
 G_Printf("[Foley private] init source slot=%u used=%d nodes=%d notify=%d tick=%d now=%d controller=%d\n",ref.slot,g->used,g->nodes!=NULL,g->notify!=NULL,g->tick,input->now_ms,cod1Actors[idx].scriptedController.initialized);}}
 if(!input->task_serial||!input->runtime_identity||!input->catalog_identity||input->now_ms<0||
    input->now_ms>INT_MAX-2000||!ActorControllerBegin(input,sizeof(*input),C1CTRL_INIT,&ref,input->now_ms,current,ctx))return 0;
 a=o->stage;m=&a->scriptedController; if(g_debugMove.integer)G_Printf("[Foley private] stage top=%d row=%d criticalTop=%d criticalRow=%d commands=%d genericTick=%d selected=%d\n",a->turretMount.currentTop,a->turretMount.currentStack[0],a->critical.top,a->critical.stack[0],a->critical.command_count,o->genericHeaderBefore.tick,ActorControllerFrameSelected(&o->frameBefore));
 if(m->entered||m->initTask||m->currentSource||!(dynamic==2?ActorPlacedControllerAdmission(input,&o->lease,current,ctx):dynamic==1?ActorSpawnControllerAdmission(input,&o->lease,current,ctx):dynamic==0?C1ObserveInit("FreshBootstrapTarget(&o->lease)",FreshBootstrapTarget(&o->lease)):0)||
    !C1ObserveInit("ActorControllerFreshDomain(a)",ActorControllerFreshDomain(a))||a->turretMount.currentTop||a->turretMount.currentStack[0]!=4||
    a->critical.command_count||a->critical.top||a->critical.stack[0]!=4)goto done;
 ActorControllerRouteEmptyEnter(a);m->runtime=input->runtime_identity;m->catalog=input->catalog_identity;
 m->initTask=input->task_serial;m->entered=1;m->entered_ms=input->now_ms;
 m->timer28=500;m->timer2c=input->now_ms+50;m->timer34=input->now_ms+2000;
 ++m->revision;
 if(!C1ObserveInit("ActorControllerInitClock(o)",ActorControllerInitClock(o))||!ActorControllerCurrent(o))goto done;
 cod1Actors[o->lease.actorIndex]=*a;ok=1;
 done:ActorControllerEnd();return ok;
}
static int ActorControllerInitReturn(void*u,const GscActorInitReturnRequest*q,char*e,size_t n,
 int(*current)(void*),void*ctx){return ActorControllerInitReturnSelected(u,q,e,n,current,ctx,0);}

/* 4D7E0 after current target selection, immediately-returning INIT branch. This does not
 * run deferred INIT children, Think2, perception, spawned or count/time tail.
 * Original INIT is executed here; caller-provided completion is never used. */
int G_Cod1ActorSpawnPostinitSession(GscSession*s,uint64_t id,const GscEntityRef*source,
 const cod1ActorLease_t*input,GscEntityScriptRun*out,char*error,size_t cap){
 C1SpawnControllerScope*f=&cod1SpawnControllerScope;GscEntityRef src;
 cod1ActorLease_t lease;GscEntityScriptRun run;GscActorInitReturnRequest q;
 const C1GARecord*g;uint64_t program;int ok=0;
 if(f->active){f->cancelled=1;return 0;}
 if(!s||!source||!input||!out||!ActorGoalBuffers(input,sizeof(*input),out,sizeof(*out),error,cap)||
    ActorGoalPrivate(source,sizeof(*source))||
    !gsc_session_spawn_entry_storage_separate(s,source,sizeof(*source))||
    !gsc_session_spawn_entry_storage_separate(s,input,sizeof(*input))||
    !gsc_session_spawn_entry_storage_separate(s,out,sizeof(*out))||
    !gsc_session_spawn_entry_storage_separate(s,error,cap)||
    ActorOverlap(source,sizeof(*source),out,sizeof(*out))||ActorOverlap(input,sizeof(*input),out,sizeof(*out))||
    ActorOverlap(error,cap,source,sizeof(*source)))return 0;
 src=*source;lease=*input;memset(&run,0,sizeof(run));
 if(!G_Cod1ActorSpawnInitSession(s,id,&src,&lease,&run,error,cap)){*out=run;return 0;}
 *out=run;
 if(run.status!=GSC_ENTITY_ENTRY_RETURNED||!run.task_serial||!ActorRefEqual(&run.entity,&lease.entity)){
  EntityError(error,cap,"spawn postinit requires its own returned INIT; deferred continuation remains open");return 0;}
 program=gsc_session_spawn_issued_owner_program(s,id,&src,&lease.entity,lease.serial);
 if(!program||!ActorLeaseValid(&lease)){EntityError(error,cap,"spawn postinit owner retired after INIT");return 0;}
 g=cod1GenericActors+lease.actorIndex;
 if(!g->used||!g->runtime||!g->catalog||memcmp(&g->lease,&lease,sizeof(lease))){
  EntityError(error,cap,"spawn postinit requires its actual INIT animation owner");return 0;}
 memset(&q,0,sizeof(q));q.entity=lease.entity;q.runtime_identity=g->runtime;
 q.catalog_identity=g->catalog;q.task_serial=run.task_serial;q.now_ms=level.time;
 memset(f,0,sizeof(*f));f->session=s;f->id=id;f->program=program;f->source=src;
 f->lease=lease;f->run=run;f->seal=q;f->borrowed=&q;f->now=level.time;f->active=1;
 if(ActorSpawnControllerCurrent(f)&&ActorControllerInitReturnSelected(NULL,&q,error,cap,
    ActorSpawnControllerCurrent,f,1)&&ActorSpawnControllerCurrent(f)){
  /* Callback-free original 4D89E/4D8A4 entity stores after the actual row4
   * handler. Do not mark Actor initialized or emit any script notification. */
  cod1Actors[lease.actorIndex].nativeData.entity.cell01a4=(uint32_t)f->now;
  cod1Actors[lease.actorIndex].nativeData.entity.cell01a8=2;
  /* Original6AF28 peer inheritance follows the completed4D7E0 stores.
   * This private scope still owns the actual returned INIT/controller. */
  if(ActorSpawnControllerCurrent(f)&&ActorObservationInheritPeers(&lease)){
   if(ActorSpawnControllerCurrent(f)&&ActorSpawnNative6AA70(&lease,error,cap)&&
      ActorSpawnControllerCurrent(f)&&ActorSpawnNative6BA60(&lease,error,cap)&&
      ActorSpawnControllerCurrent(f))ok=1;
  }else EntityError(error,cap,"spawn postinit peer inheritance requires current typed history provenance");
 }
 memset(f,0,sizeof(*f));
 if(!ok&&error&&cap&&!error[0])EntityError(error,cap,"spawn postinit returned INIT; current row4 controller or peer inheritance refused");
 return ok;
}

/* Actual callbacks ONLY. Source entry/controller Think is not a callback
 * substitute here. The selected initial push/pop each have exact fixed shape. */
/* DC40 consumes the genuine reduced replace command (operation 1, state 9).
 * The old session MAIN is separately released by the existing 57080 service. */
static int ActorMapReplaceRow(const C1ControllerOperation*,const cod1ActorRecord_t*);
static int InstructorReplaceRow(const C1ControllerOperation *o,const cod1ActorRecord_t *a){
 const C1NormalRecord *n=o->recordPointerBefore;
 const cod1ActorLease_t *l=&o->lease;
 const gentity_t *e=o->entity;
 return o->kind==C1CTRL_SELECT && n && n==cod1NormalRecords[l->actorIndex] &&
   n->present && n->revision && !memcmp(&n->lease,l,sizeof(*l)) &&
   n->runtime==o->q.step.runtime_identity && n->catalog==o->q.step.catalog_identity &&
   n->resources==o->resourceRevision && e->targetname && (!strcmp(e->targetname,"moody")||!strcmp(e->targetname,"foley")) &&
   e->classname && !strcmp(e->classname,"actor_ally_airborne_officer_thompson") &&
   (ActorControllerFreshDomain(a)||InstructorCourseGoal(o,a)) &&
   a->scriptedController.entered && !a->scriptedController.invalid && !a->scriptedController.resumed4 &&
   a->scriptedController.actorSerial==l->serial && a->scriptedController.selectionSerial &&
   a->scriptedController.currentSource==4 && !a->scriptedController.force250 &&
   a->turretMount.currentTop==1 && a->turretMount.currentStack[0]==4 && a->turretMount.currentStack[1]==9 &&
   a->critical.top==1 && a->critical.stack[0]==4 && a->critical.stack[1]==9 &&
   a->critical.command_count==1 && a->critical.commands[0].operation==1 && a->critical.commands[0].state==9 &&
   a->scriptedAux.prefix==FRESH_PREFIX_QUEUE_COMMITTED && a->scriptedAux.record==FRESH_AUX_OWNED &&
   a->scriptedAux.link==FRESH_LINK_UNATTACHED && a->scriptedAux.revision<UINT64_MAX;
}
/* GAME 57610 executes inside DC40, before the next enter/resume. Do
 * not defer releasing a live record until the whole queue succeeds. */
static int ActorControllerExitNine(C1ControllerOperation*o){
 unsigned i=o->lease.actorIndex;cod1ActorRecord_t*a=o->stage;
 C1NormalRecord*n=o->recordPointerBefore;cod1ActorScriptedAux_t*aux;
 if(i>=COD1_ACTOR_CAPACITY||!a||!o->before||cod1NormalRecords[i]!=n)return 0;
 if(!n)return a->scriptedAux.record==FRESH_AUX_EMPTY;
 aux=&cod1Actors[i].scriptedAux;
 if(!ActorControllerScope(o)||!n->present||!n->revision||
    memcmp(n,&o->recordBefore,sizeof(*n))||memcmp(&n->lease,&o->lease,sizeof(o->lease))||
    n->runtime!=o->q.step.runtime_identity||n->catalog!=o->q.step.catalog_identity||
    n->resources!=o->resourceRevision||aux->actorSerial!=o->lease.serial||
    !aux->revision||aux->revision==UINT64_MAX||aux->record!=FRESH_AUX_OWNED||
    !EntityLinkScripted(a)||memcmp(aux,&a->scriptedAux,sizeof(*aux)))return 0;
 ActorNormalReleaseOwned(i,aux);
 if(o->map.bank.program&&o->replacing9)o->map.exited9=1;
 a->scriptedAux=o->before->scriptedAux=*aux;
 o->recordPointerBefore=NULL;memset(&o->recordBefore,0,sizeof(o->recordBefore));
 return 1;
}
static int ActorControllerStateCallback(void*context,int phase,int state,int related,int*out){
 C1ControllerOperation*o=context;cod1ActorRecord_t*a=o->stage;(void)related;
 if(!out)return 0;
 if(o->replacing9){
  if(related!=9||state!=9||o->kind!=C1CTRL_SELECT)return 0;
  if(phase==COD1_ACTOR_STATE_EXIT){
   if(!o->recordPointerBefore||!ActorControllerExitNine(o))return 0;
   *out=0;return 1;
  }
  if(phase!=COD1_ACTOR_STATE_ENTER||o->recordPointerBefore||
     cod1NormalRecords[o->lease.actorIndex]||a->scriptedAux.record!=FRESH_AUX_EMPTY)return 0;
  o->replacing9=0;
 }else if(o->map.bank.program&&ActorMapScriptedPredecessor(a->scriptedController.currentSource)){
  if(!ActorMapRouteScript(o,a)||(a->mapPath.push.selection&&
     (a->scriptedController.currentSource!=GSC_MAP_CUSTOM||a->turretMount.currentStack[1]!=10)))return 0;
  if(a->scriptedController.currentSource==GSC_MAP_CUSTOM){
   /* POP 8 resumes 10 only until the next queued command. No tick or
    * MAIN elapses before SET 9 performs the same empty route enter. */
   if(a->turretMount.currentTop==2&&
      ((phase==COD1_ACTOR_STATE_EXIT&&state==COD1_CRITICAL_STATE&&related==10)||
       (phase==COD1_ACTOR_STATE_RESUME&&state==10&&related==COD1_CRITICAL_STATE))){*out=0;return 1;}
   if(phase==COD1_ACTOR_STATE_EXIT&&state==10&&related==9){*out=0;return 1;}
  }
  /* Relay the remaining impact at publication, outside the private
   * queue prediction. A replacement has no intervening RESUME 4. */
  if(phase==COD1_ACTOR_STATE_EXIT&&state==7&&related==9&&
     a->scriptedController.currentSource==GSC_MAP_PAIN){*out=0;return 1;}
  if(phase==COD1_ACTOR_STATE_EXIT&&state==COD1_CRITICAL_STATE&&related==9&&
      a->turretMount.currentTop==1&&
      (a->turretMount.currentStack[0]==1||a->turretMount.currentStack[0]==4||
       a->turretMount.currentStack[0]==2)){
    *out=0;return 1;
   }
  if(phase==COD1_ACTOR_STATE_SUSPEND&&state==a->turretMount.currentStack[0]&&related==9){*out=0;return 1;}
  if(phase!=COD1_ACTOR_STATE_ENTER||state!=9||related!=a->turretMount.currentStack[1]||!ActorMapRouteEnter(o,a))return 0;
 }else if(a->turretMount.currentStack[0]==2||a->turretMount.currentStack[0]==1){
  if(o->kind!=C1CTRL_UPDATE||!ActorMapRecordGoal(o,a,0)||cod1NormalRecords[o->lease.actorIndex])return 0;
  /* Visibility and path queries need the closed map pose. Re-entry
   * continues in the same visit once the VM releases this record. */
  if(phase==COD1_ACTOR_STATE_RESUME&&state==a->turretMount.currentStack[0]&&related==9){*out=0;return 1;}
  if(phase!=COD1_ACTOR_STATE_EXIT||state!=9||related!=a->turretMount.currentStack[0])return 0;
 }else if(!ActorControllerFreshDomain(a)&&!TrainingJumperLanding(o,a)){
  if(!(((phase==COD1_ACTOR_STATE_SUSPEND&&state==4)||(phase==COD1_ACTOR_STATE_ENTER&&state==9))&&
       (FoleyArrivedSelect(o,a)||ActorMapFirstRecordGoal(o,a))) &&
     !(((phase==COD1_ACTOR_STATE_EXIT&&state==9)||(phase==COD1_ACTOR_STATE_RESUME&&state==4))&&!cod1NormalRecords[o->lease.actorIndex]&&(FoleyArrivedBody(o,a)||ActorMapRecordGoal(o,a,0))))return 0;
 }
 if(phase==COD1_ACTOR_STATE_SUSPEND&&state==4){*out=0;return 1;}
 if(phase==COD1_ACTOR_STATE_ENTER&&state==9){
  ActorControllerRouteEmptyEnter(a);a->scriptedController.force250=1;*out=0;return 1;}
 if(phase==COD1_ACTOR_STATE_EXIT&&state==9){
  if(!ActorControllerExitNine(o))return 0;
  *out=0;return 1;}
 if(phase==COD1_ACTOR_STATE_RESUME&&state==4){*out=0;return 1;}
 return 0;
}
static void ActorControllerActualRead(const cod1ActorRecord_t*a,cod1ActorActualState_t*out){
 memset(out,0,sizeof(*out));out->top=a->turretMount.currentTop;
 memcpy(out->stack,a->turretMount.currentStack,sizeof(out->stack));
 out->base_entered_ms=a->scriptedController.base_entered_ms;
}
static void ActorControllerActualCommit(cod1ActorRecord_t*a,const cod1ActorActualState_t*in){
 a->turretMount.currentTop=in->top;memcpy(a->turretMount.currentStack,in->stack,sizeof(in->stack));
 a->scriptedController.base_entered_ms=in->base_entered_ms;
}
/* The descriptor is borrowed. Validate its opaque context at the
 * actual call, including the second phase after a service return. */
static int ActorControllerReplacement(const GscMainReplacementService*service,int phase,
 uint64_t selection,C1ControllerOperation*o){
 return service&&service->run&&
  (!service->context||!ActorControllerWorkspacePrivate(service->context,1))&&
  service->run(service->context,phase,selection,ActorControllerCurrent,o);
}
/* A queued script can enter over the bare base or replace its final
 * critical action. Only a verified movement handoff can replace 8 on 4. */
static int ActorControllerScriptStart(C1ControllerOperation*o,cod1ActorActualState_t*actual,
 cod1ActorCriticalState_t*queue){
 cod1ActorRecord_t*a=o->stage;
 const int base=actual->stack[0];
 cod1ActorStateCallbacks_t cb={o,ActorControllerStateCallback};
 if(actual->top==1&&actual->stack[1]==7){
  if((base!=4&&base!=2)||base!=a->turretMount.currentStack[0]||
     a->scriptedController.currentSource!=GSC_MAP_PAIN||!ActorMapRouteScript(o,a))return 0;
 }else if(actual->top&&(actual->top!=1||actual->stack[1]!=COD1_CRITICAL_STATE||
     (base!=1&&((base!=4&&base!=2)||base!=a->turretMount.currentStack[0]||
                !ActorMapRouteScript(o,a)))))return 0;
 if(queue->command_count!=1||queue->commands[0].operation!=(actual->top?1:2)||queue->commands[0].state!=9||
    queue->top!=1||queue->stack[0]!=base||queue->stack[1]!=9||
    a->scriptedAux.prefix!=FRESH_PREFIX_QUEUE_COMMITTED||a->scriptedAux.record!=FRESH_AUX_EMPTY)return 0;
 return Cod1ActorStateConsume(actual,queue,o->now,&cb)&&actual->top==1&&
    actual->stack[0]==base&&actual->stack[1]==9;
}
#include "g_cod1_actor_locomotion_select.inc"
int G_Cod1ActorSelectWithCleanup(void*u,const GscActorControllerRequest*input,
 GscActorControllerSelection*out,char*error,size_t cap,int(*current)(void*),void*ctx,const GscMainReplacementService*service){
 C1ControllerOperation*o=&cod1ControllerOperation;cod1ActorRecord_t*a;cod1ActorScriptedController_t*m;
 cod1ActorActualState_t actual;cod1ActorCriticalState_t queue;cod1ActorStateCallbacks_t cb;
 GscActorControllerSelection result;GscEntityRef ref;int base,changed,replaced=0,ok=0;(void)u;
 if((input&&ActorControllerWorkspacePrivate(input,sizeof(*input)))||
    (service&&ActorControllerWorkspacePrivate(service,sizeof(*service))))return 0;
 if(input&&input->locomotion_source)return ActorLocomotionSelect(input,out,error,cap,current,ctx,service);
 if(!input||!out||!ActorGoalBuffers(input,sizeof(*input),out,sizeof(*out),error,cap)||
    ActorOverlap(input,sizeof(*input),out,sizeof(*out)))return 0;ref=input->entity;
 if(!ActorControllerBegin(input,sizeof(*input),C1CTRL_SELECT,&ref,input->now_ms,current,ctx))return 0;
 a=o->stage;m=&a->scriptedController;
 if(input->actor_serial!=o->lease.serial||!m->entered||m->runtime!=input->runtime_identity||
    m->catalog!=input->catalog_identity||(!ActorControllerRecordDomain(o,a)&&!TrainingJumperLanding(o,a)&&!FoleyArrivedSelect(o,a)&&!FoleyArrivedBody(o,a)&&!InstructorReplaceRow(o,a))||
    !ActorControllerClosedFrame(o)||a->scriptStateBusy||!C1AST14_State(&a->scriptState))goto done;
 ActorControllerActualRead(a,&actual);queue=ActorStateQueueKernel(a);
 if(m->resumed4 && (!m->selectionSerial||m->selectionSerial==UINT64_MAX||m->actorSerial!=o->lease.serial||
    m->currentSource!=4||m->force250||a->defaults.allocation.cell025c!=4||m->lastSelectionFrame>=input->frame_generation||
    actual.top!=0||actual.stack[0]!=4||o->recordPointerBefore||!EntityLinkScripted(a)))goto done;
 base=actual.stack[0];
 if(base!=4&&(!o->map.bank.program||!ActorMapScriptedBase(&o->lease,a)))goto done;
 if(o->map.bank.program&&m->currentSource==GSC_MAP_CUSTOM){
  if((base!=4&&base!=1&&base!=2)||o->recordPointerBefore||!ActorMapRouteScript(o,a))goto done;
  cb.context=o;cb.invoke=ActorControllerStateCallback;
  if(!Cod1ActorStateConsume(&actual,&queue,o->now,&cb)||actual.top!=1||actual.stack[0]!=base||
     actual.stack[1]!=9||!m->force250||queue.command_count)goto done;
  ActorControllerActualCommit(a,&actual);ActorStateQueueCommit(a,&queue);
 }else if(actual.top==0||(actual.top==1&&(actual.stack[1]==COD1_CRITICAL_STATE||
          (actual.stack[1]==7&&m->currentSource==GSC_MAP_PAIN&&o->map.bank.program)))){
  if(!ActorControllerScriptStart(o,&actual,&queue))goto done;
  ActorControllerActualCommit(a,&actual);ActorStateQueueCommit(a,&queue);
 }else if(o->map.bank.program?ActorMapReplaceRow(o,a):InstructorReplaceRow(o,a)){
  /* 57610..57634 frees only the old 0x68-byte record and clears its
   * entity pointer. No end or completion is sent for an interrupted clip. */
  if(!service || !service->run || m->selectionSerial==UINT64_MAX ||
     m->lastSelectionFrame>=input->frame_generation || !ActorControllerCurrent(o))goto done;
  /* The caller above still validates the complete replacement domain. */
  o->replacing9=1;cb.context=o;cb.invoke=ActorControllerStateCallback;
  if(!Cod1ActorStateConsume(&actual,&queue,o->now,&cb) || o->replacing9 ||
     o->recordPointerBefore || actual.top!=1 || actual.stack[1]!=9 ||
     !m->force250 || queue.command_count)goto done;
  ActorControllerActualCommit(a,&actual);ActorStateQueueCommit(a,&queue);

  *o->before=cod1Actors[o->lease.actorIndex]=*a;replaced=1;
 }else if(actual.top!=1||actual.stack[1]!=9||queue.command_count||
          queue.top!=actual.top||queue.stack[0]!=base||queue.stack[1]!=9)goto done;
 ActorSelectCategory(a,4,0,0);
 changed=m->force250||m->currentSource!=4;
 /* On restart, native 57080 retires the retained MAIN before clearing tracking. */
 if(changed){
  int route=o->map.bank.program&&ActorMapScriptedPredecessor(m->currentSource)&&
     a->mapPath.push.selection==m->selectionSerial&&a->mapPath.push.frame==input->frame_generation;
  int repeat=m->resumed4 || replaced || route;
  /* The service exists only for an actual retained reference. The initial
   * stop reference has selection zero; native57080 depends on that reference,
   * independently of the old source/category request producers. */
  int cleanup=repeat || (!m->currentSource&&!m->selectionSerial&&service&&service->run);
  uint64_t selection=m->selectionSerial;
  if(repeat){
   if(!service||!service->run||!m->force250||actual.top!=1||actual.stack[1]!=9||queue.command_count||
      m->revision>=UINT64_MAX-1||!ActorControllerReplacement(service,0,selection,o)||
      !ActorControllerCurrent(o))goto done;
  }else if(m->currentSource||selection)goto done;
  else if(cleanup && (m->revision>=UINT64_MAX-1||
          !ActorControllerReplacement(service,0,selection,o)||!ActorControllerCurrent(o)))goto done;
  m->force250=0;
  a->defaults.allocation.cell0134=0;a->nativeInteraction1170=0;a->nativeMode264=0;
  a->nativeData.entity.nativeEntityFlags&=~UINT32_C(0x10000);
  if(cleanup){
   if(route&&base==1&&m->currentSource!=GSC_MAP_CUSTOM){
    C1AC14Node node;
    if(!ActorClaimRead(&o->lease,o->now,&node)||!ActorControllerCurrent(o))goto done;
    if(a->mapPath.push.heldNode){
     if(a->mapPath.push.heldNode!=node.index+1||!a->turretMount.claimedNode40)goto done;
    }else if(a->turretMount.claimedNode40||!ActorClaimChange(&o->lease,o->now,NULL))goto done;
   }
   if(route&&m->currentSource==GSC_MAP_PAIN){
    /* EXIT7 reports an injury once, even if its 500 ms wake has not
     * run. Preserve any observation sent to this actor as well. */
    const cod1ActorRecord_t*live=cod1Actors+o->lease.actorIndex;
    if(!ActorPainRelay(&o->lease,o->now))goto done;
    a->damageAttacker=live->damageAttacker;
    a->damageWorldEpoch=live->damageWorldEpoch;
    a->damageReportedEpoch=live->damageReportedEpoch;
    a->observations=live->observations;
    memcpy(a->observationTargets,live->observationTargets,sizeof(a->observationTargets));
   }
   /* Native 57127..57149 precede 57080. Seal the actual intermediate actor before calling the VM. */
   ++m->revision;
   cod1Actors[o->lease.actorIndex]=*a;*o->before=*a;
   if(!ActorControllerCurrent(o)||!ActorControllerReplacement(service,1,selection,o)||
      !ActorControllerCurrent(o))goto done;
   m->resumed4=0;
  }
  if(!C1AST14_MainSelected(&a->scriptState))goto done;
  if(replaced&&o->map.bank.program&&a->mapPath.push.selection)
   ActorMapRenewPush(a,base,selection,input->frame_generation,o->map.queued.registration);
  m->currentSource=4;m->selectionSerial=selection+1;
  m->lastSelectionFrame=input->frame_generation;
 }else if(!m->selectionSerial)goto done;
 ActorFinishCategory(a);
 ++m->revision;memset(&result,0,sizeof(result));result.certificate.owner=o->lease.entity;
 result.certificate.serial=o->lease.serial;result.certificate.current=ActorInheritedCertificate;
 result.selection_serial=m->selectionSerial;result.source_changed=changed;
 if(!ActorControllerCurrent(o))goto done;
 cod1Actors[o->lease.actorIndex]=*a;*out=result;ok=1;
 done:ActorControllerEnd();return ok;
}
static int ActorControllerSelectMain(void*u,const GscActorControllerRequest*q,GscActorControllerSelection*out,char*error,size_t cap,int(*current)(void*),void*ctx){
 return G_Cod1ActorSelectWithCleanup(u,q,out,error,cap,current,ctx,NULL);
}
/* Precompute the entire genuine13590 output using the actual sampled leaf
 * and native-tested C1ASR14 math. This never mutates a live record/tree. */
static int ActorControllerPrepareRecordUpdate(C1ControllerOperation*o){
 C1ControllerExpected*e;C1NormalRecord*n;const c1atl14Node_t*node;
 c1arc14Result_t sample;c1asr14Pose_t pose;float rate;unsigned clip;int finished;
 float local[12];
 if(!ActorControllerExpectedBase(o))return 0;e=o->expected;n=&e->record;
 if(!e->recordPointer||n->resources!=o->resourceRevision||n->runtime!=e->generic.runtime||
    n->catalog!=e->generic.catalog||memcmp(&n->lease,&o->lease,sizeof(o->lease))||
    o->now<n->created||o->now<n->updated||!e->nativeStaticPresent||!e->nativeStatic.extrasPresent||
    e->actor.scriptedAux.record!=FRESH_AUX_OWNED||!EntityLinkScripted(&e->actor))return 0;
 clip=n->value.clip;
 if(!clip){
  if(e->actor.scriptedAux.revision==UINT64_MAX)return 0;
  e->recordPointer=NULL;e->present=0;e->committed=0;
  e->actor.scriptedAux.record=FRESH_AUX_EMPTY;++e->actor.scriptedAux.revision;
  return 1;
 }
 if(clip>=C1GA_COUNT||n->value.mode||!n->present||e->frame.count||
    e->generic.tick!=o->now||!(e->generic.nodes[clip].goalWeight>0)||
    !ActorRecordUpdateSample(clip,n->clipNative,e->generic.nodes+clip,&sample))return 0;
 memcpy(&rate,&e->nativeStatic.stored.anglelerprateBits,4);
 if(!C1ASR14_UpdatePose(&n->value,sample.q2,sample.translation,rate,&pose)||
    !ActorRecordParentPose(n,&pose,local))return 0;
 if(!n->value.firstUpdate)n->value.firstUpdate=1;
 else{
  node=e->generic.nodes+clip;
  finished=C1ASR14_Finished(1,node->phase,node->oldPhase,(uint16_t)node->cycle,(uint16_t)node->oldCycle);
  if(finished<0)return 0;
  if(finished){
   if(o->map.bank.program&&!ActorMapFinishMark(n,clip))return 0;
   if(!ActorControllerExpectedOwnTree(e)||!C1AGT14_SetAnim(cod1GenericDefinitions,e->generic.nodes,C1GA_COUNT,clip,1,.2f,1,0))return 0;
   ActorGenericNamedCancelSubtree(&e->generic,clip);n->value.clip=0;
  }
 }
 if(n->revision==UINT64_MAX||e->generic.revision==UINT64_MAX)return 0;
 ++n->revision;n->updated=o->now;++e->generic.revision;e->present=1;e->committed=1;
 memcpy(e->entity.r.currentOrigin,pose.origin,12);memcpy(e->entity.r.currentAngles,pose.angles,12);
 memcpy(e->actor.nativeData.entity.origin,pose.origin,12);memcpy(e->actor.nativeData.entity.angles,pose.angles,12);
 e->nativeStatic.sourceCertified=0;e->nativeStatic.everChanged=1;
 return 1;
}
static int ActorControllerRealRecordUpdate(C1ControllerOperation*o,int*present,char*error,size_t cap){
 GscEntityRef owner=o->lease.entity;int returned=-1,called,finished,frames;
 if(!ActorControllerPrepareRecordUpdate(o))return 0;frames=o->expected->committed;
 if(!ActorControllerCurrent(o)||!ActorControllerProviderArm(C1CP_RECORD_UPDATE,&owner,o->now,ActorControllerCurrent,o))return 0;
 called=G_Cod1ActorScriptedRecordUpdate(&owner,o->now,&returned,error,cap,ActorControllerCurrent,o);
 finished=ActorControllerProviderFinish(C1CP_RECORD_UPDATE,frames);
 if(!called||!finished||returned!=o->expected->present||!ActorControllerExpectedMatches(o))return 0;
 *present=returned;ActorControllerExpectedRebase(o,1);return ActorControllerCurrent(o);
}
#include "foley_state9_tail.inc"
#include "g_cod1_actor_map_record_link.inc"
static int ActorMapSequencePop(C1ControllerOperation*,cod1ActorActualState_t*);
static int ActorControllerNormalUpdate(void*u,const GscActorControllerRequest*input,int*outFrontier,
 char*error,size_t cap,int(*current)(void*),void*ctx){
 C1ControllerOperation*o=&cod1ControllerOperation;cod1ActorRecord_t*a;cod1ActorScriptedController_t*m;
 cod1ActorActualState_t actual;cod1ActorCriticalState_t queue;cod1ActorStateCallbacks_t cb;
 GscEntityRef ref;int base,present,ok=0;(void)u;
 vec3_t oldOrigin,oldAngles;
 if(!input||!outFrontier||!ActorGoalBuffers(input,sizeof(*input),outFrontier,sizeof(*outFrontier),error,cap)||
    ActorOverlap(input,sizeof(*input),outFrontier,sizeof(*outFrontier)))return 0;ref=input->entity;
 if(!ActorControllerBegin(input,sizeof(*input),C1CTRL_UPDATE,&ref,input->now_ms,current,ctx))return 0;
 a=o->stage;m=&a->scriptedController;
 if(input->actor_serial!=o->lease.serial||!m->entered||m->runtime!=input->runtime_identity||
    m->catalog!=input->catalog_identity||m->currentSource!=4||m->force250||!m->selectionSerial||
    m->resumed4||(!ActorControllerRecordDomain(o,a)&&!TrainingJumperLanding(o,a)&&!FoleyArrivedBody(o,a))||!ActorControllerClosedFrame(o))goto done;
 ActorControllerActualRead(a,&actual);
 base=actual.stack[0];
 if(actual.top!=1||actual.stack[1]!=9||a->critical.command_count||
    (base!=4&&(!o->map.bank.program||!ActorMapScriptedBase(&o->lease,a))))goto done;
  if(input->ended_selection){
   if(!ActorMapSequencePop(o,&actual))goto done;
   *outFrontier=GSC_ACTOR_CONTROLLER_RESUMED4_THINK_HELD;ok=1;goto done;
  }
 VectorCopy(o->entity->r.currentOrigin,oldOrigin);VectorCopy(o->entity->r.currentAngles,oldAngles);
 present=cod1NormalRecords[o->lease.actorIndex]!=NULL;
 if(present){
  if(a->scriptedAux.record!=FRESH_AUX_OWNED||
     !ActorControllerRealRecordUpdate(o,&present,error,cap))goto done;
  a=o->stage;m=&a->scriptedController;
 }else if(a->scriptedAux.record!=FRESH_AUX_EMPTY||!ActorControllerCurrent(o))goto done;
 if(present){
  int changed=!VectorCompare(oldOrigin,o->entity->r.currentOrigin)||
              !VectorCompare(oldAngles,o->entity->r.currentAngles);
  if(o->map.bank.program&&!ActorMapRecordLink(o,changed))goto done;
  int result=ActorState9Tail(o,changed,error,cap);
  if(o->map.bank.program&&!result)goto done;
  *outFrontier=result?result:GSC_ACTOR_CONTROLLER_STATE9_TAIL_HELD;
  ok=1;goto done;
 }
 queue=ActorStateQueueKernel(a);
 if(queue.top!=1||queue.stack[0]!=base||queue.stack[1]!=9||queue.command_count||
    Cod1ActorScriptedQueuePop(&queue)!=1)goto done;
 cb.context=o;cb.invoke=ActorControllerStateCallback;
 if(!Cod1ActorStateConsume(&actual,&queue,o->now,&cb)||actual.top||actual.stack[0]!=base||queue.stack[0]!=base)goto done;
 ActorControllerActualCommit(a,&actual);ActorStateQueueCommit(a,&queue);
 /* Release belongs to the completed scripted record, independent of
  * whether a script replaced the sentient position with a node. */
 if(o->map.bank.program){
  const C1NormalRecord*p=&o->recordBefore;
  if(o->recordPointerBefore||!p->endOrdinal||!p->endRegistration||p->endFrame==UINT64_MAX||
     p->endFrame+1!=input->frame_generation||p->endSelection!=m->selectionSerial||
     p->endTree!=o->treeOwnerIdentity||p->endSlot!=p->mapSlot||!p->endSlot)goto done;
  a->mapPath.releasedFrame=input->frame_generation;
  a->mapPath.releasedTree=p->endTree;a->mapPath.releasedSlot=p->endSlot;
  a->mapPath.releasedSerial=p->endRegistration;a->mapPath.releasedSelection=p->endSelection;
  a->mapPath.releasedLeaf=p->endOrdinal;
  if(a->scriptedAux.link==FRESH_LINK_ATTACHED){
   if(!EntityLinkScripted(a)||!ActorRefEqual(&p->parent,&cod1EntityLinks[a->owner.slot].parent)||
      !a->scriptedAux.revision||a->scriptedAux.record!=FRESH_AUX_EMPTY)goto done;
   a->mapPath.releasedParent=p->parent;
   a->mapPath.releasedAux=a->scriptedAux.revision;
  }else{
   memset(&a->mapPath.releasedParent,0,sizeof(a->mapPath.releasedParent));
   a->mapPath.releasedAux=0;
  }
 }
 /* The VM frontier marks the held return from source 4. The actual
  * base beneath state 9 remains available in the two state stacks. */
 m->resumed4=1;++m->revision;
 if(!ActorControllerCurrent(o))goto done;
 cod1Actors[o->lease.actorIndex]=*a;*outFrontier=GSC_ACTOR_CONTROLLER_RESUMED4_THINK_HELD;ok=1;
 done:ActorControllerEnd();return ok;
}
const GscActorScriptedControllerHost*G_Cod1ActorScriptedControllerHost(void){return &cod1ControllerHost;}
