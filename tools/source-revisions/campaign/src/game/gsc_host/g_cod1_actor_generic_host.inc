/* R232 full original generic_human hierarchy. Included after turret animation.
 * This owner retains source ordinals, never packs them as native handles.
 * Resource clock/publication admission is separate from hierarchy creation. */
#include "../g_cod1_actor_immediate.h"
#include "../../qcommon/cod1_actor_generic_frequency14.h"
#include "../../qcommon/cod1_actor_ancestor_knob14.h"
#include "../../qcommon/cod1_actor_flagged_leaf14.h"
#include "../../qcommon/cod1_actor_flagged_clock14.h"
#include "../bg_cod1_actor_look14.h"
#include "../../qcommon/cod1_actor_look_bank14.h"
#include "../../qcommon/cod1_actor_look_tree14_defs.h"
#include "../../qcommon/cod1_actor_root_interval14.h"
#include "../../qcommon/cod1_actor_unmounted_tree14.h"
#define C1GA_COUNT 2078u
#define C1AGO14_PREPARED_CAPACITY C1GA_COUNT
#include "../../qcommon/cod1_actor_prepared_order14.h"
#undef C1AGO14_PREPARED_CAPACITY
typedef struct {c1afl14State_t flags[C1GA_COUNT];unsigned nameCount;uint64_t generation[C1GA_COUNT],pending[C1GA_COUNT],serial,ownerIdentity;int32_t pendingTick[C1GA_COUNT];} C1GANotifyState;
typedef struct {unsigned ordinal;char text[64];} C1GANameEntry;
typedef struct {
 int used,tick,detachedMG,mgTick;cod1ActorLease_t lease;uint64_t runtime,catalog,revision;
 GscEntityRef lastMGGun;uint64_t detachedMGIdentity;
 c1atl14Node_t *nodes;C1GANotifyState *notify;C1GANameEntry *names;uint32_t lookCells[16];
} C1GARecord;
#include "g_cod1_actor_pose_read.h"
#include "g_cod1_actor_phase_command.h"
#include "g_cod1_actor_notify_names.inc"
static int ActorJumperTreeLeaf(const C1GARecord*,unsigned);
static int ActorLocomotionTarget(unsigned);
static int ActorLocomotionActive(const C1GARecord*);
static int ActorAimTarget(unsigned);
static int ActorAimFaceLeaf(unsigned);
static int ActorGeneralClockActive(const C1GARecord*);
static int ActorLocomotionClosure(const C1GARecord*);
static int ActorLocomotionMutate(C1GARecord*,const GscActorAnimationRequest*);
static const c1ar14Root_t*ActorLocomotionRoot(unsigned);
static const c1ab14Clip_t*ActorLocomotionBody(unsigned);
static int ActorFaceMutate(C1GARecord*,void*);
static int ActorScriptedMutate(C1GARecord*,void*);
static int ActorScriptedClockSelected(unsigned);
static int ActorScriptedIndex(unsigned);
static const c1ar14Root_t*ActorScriptedRoot(unsigned);
static const c1ab14Clip_t*ActorScriptedBody(unsigned);
static int ActorFaceLeafIndex(unsigned);
static const c1ar14Root_t*ActorFaceRoot(unsigned);
static const c1ab14Clip_t*ActorFaceBody(unsigned);
static int ActorFaceFrameCanMutate(const C1GARecord*,int,int);
static int ActorFaceFrameClosure(const C1GARecord*);
static int ActorRunnerFaceOwner(const C1GARecord*);
#include "g_cod1_actor_clone_storage45.h"
static int ActorGenericNamedActive(const C1GARecord*);
static int ActorGenericNamedPending(const C1GARecord*);
static int ActorGenericNamedAdvance(C1GARecord*,unsigned,const c1ar14Root_t*,float,int);
static C1GARecord cod1GenericActors[COD1_ACTOR_CAPACITY];
static c1agt14Definition_t cod1GenericDefinitions[C1GA_COUNT];
static c1ago14Prepared_t cod1GenericSourceOrder;
/* The compiled child order belongs to the ATR asset. A clock instance and
 * its clip bank have independent lifetimes and borrow this same topology. */
static c1agf14Topology_t cod1GenericTopology;
static GscAnimationCatalogEntry cod1GenericNames[C1GA_COUNT];
/* Names and parent links are immutable between catalog publication and reset. */
static struct {unsigned entries[2][25]; int ready;} cod1GenericMGMap;
static uint64_t cod1GenericEpoch,cod1GenericReceipt,cod1GenericNotifyIdentity;
static cod1ActorBankOwner_t cod1GenericMapOwner;
static uint64_t cod1GenericMapPeer;
static int TurretMapGunSelected(void){
 return cod1GenericMapOwner.program&&cod1GenericMapOwner.epoch==cod1EntityEpoch&&
   cod1GenericMapPeer&&cod1GenericMapPeer==cod1TurretAnimationReceipt;
}
static int cod1PlacedBankBusy;
/* A VFS callback can retire the Session within one load stage. This cheap
 * observation never calls the VFS or a map certificate recursively. */
static int ActorPlacedFileCurrent(void){
 return !cod1PlacedBankBusy||(cod1GenericMapOwner.program&&cod1GenericMapPeer==cod1TurretAnimationReceipt&&
  cod1GenericMapOwner.epoch==cod1EntityEpoch&&G_Cod1GscPreparedBankLive(&cod1GenericMapOwner));
}
/* One map-owned bank: the Look member remains the existing immutable view. */
static c1aut14Bank_t cod1GenericUnmountedBank;
#define cod1GenericLookBank (cod1GenericUnmountedBank.look)
static uint64_t cod1GenericLookEpoch,cod1GenericLookBusy,cod1GenericLookRevision;
struct C1ActorXAnimCommand;
static struct {int busy,cancelled;void *stage;size_t bytes;void *notifyStage;size_t notifyBytes;void *nameStage;size_t nameBytes;struct C1ActorXAnimCommand *command,*commandGuard;void *proposalStage;size_t proposalBytes;} cod1GenericOperation;
#include "g_cod1_actor_xanim.inc"
/* Compiled map storage only. The first 32 trees use the ordinary GAME
 * Actor headers. Keep the extra tree separate from the 64 body positions.
 * Indices below address source ordinals, never compact VM node numbers. */
enum { C1MAP_BODY_COUNT=64, C1MAP_OTHER_COUNT=1+C1MAP_BODY_COUNT };
typedef struct {
 cod1SpatialActorKey_t key;
 cod1DObjSummary_t model;
 uint64_t bank,tree;
 int busy,cancelled;
} C1BodyModel;
enum { C1BODY_POSE_CAPTURED=1, C1BODY_POSE_READY=2 };
typedef struct {
 uint32_t cells[6];
 int tick;
 unsigned char phase,support,open;
 uint64_t model,topology,frame;
 int gameFrame;
} C1BodyPose;
/* Private completed-tick bank. Preserve original ordinals even with holes.
 * Index bytes are hints. Source identity and the issued stamp are authority. */
enum { C1POSE_COUNT=COD1_ACTOR_CAPACITY+C1MAP_BODY_COUNT };
typedef struct {
 uint32_t cells[6];
 GscEntityRef entity;
 uint64_t stamp;
} C1PoseRow;
typedef struct {
 C1PoseRow rows[C1POSE_COUNT];
 unsigned char index[MAX_GENTITIES];
 uint64_t stamp,epoch,generation;
 int now;
 unsigned count;
} C1PoseTable;
typedef struct {
 C1PoseTable side[2];
 uint64_t issued;
 unsigned front;
} C1PoseOwner;

/* Only a committed state-9 request can carry an issued replacement
 * across an open clock, SELECT, EXIT9 and the next scripted MAIN.
 * The registration number belongs to the tree, not the selector. */
typedef struct {
 uint64_t lease,identity,frame,selection,registration,slot,record,aux;
 unsigned ordinal,detached;
} C1MapQueued;
static struct {
 c1XAnimTree_t other[C1MAP_OTHER_COUNT];
 C1GARecord body[C1MAP_BODY_COUNT];
 /* The displaced record follows the vacated Actor header until the
  * replacement model and pose have been linked. A placed declaration
  * survives recycling by its original lease, never by slot alone. */
 C1GARecord deferred[COD1_ACTOR_CAPACITY];
 cod1ActorLease_t evicted[COD1_ACTOR_CAPACITY];
 C1BodyModel models[C1MAP_BODY_COUNT];
 C1BodyPose pose[C1MAP_BODY_COUNT];
 int poseBusy,poseCancelled;
 C1PoseOwner publication;
 unsigned char closed[C1MAP_BODY_COUNT];
 unsigned char bodyByEntity[MAX_GENTITIES],detached[C1MAP_BODY_COUNT];
 int closing;
 unsigned retained;
 int moving,cancelled;
 struct {uint64_t record,tree;C1MapQueued queued;} projection[COD1_ACTOR_CAPACITY];
 uint64_t generation;
 int ready;
} cod1MapTrees;
static int ActorMapTreeStorageRanges(const void*p,size_t n,int scan){
 unsigned i;
 if(!p||!n||!cod1MapTrees.ready)return 0;
 if(ActorOverlap(p,n,&cod1MapTrees,sizeof(cod1MapTrees))||
    ActorOverlap(p,n,cod1ActorXAnim,sizeof(cod1ActorXAnim)))return 1;
 if(!scan)return 0;
 for(i=0;i<COD1_ACTOR_CAPACITY;i++){
  const C1GARecord*r=cod1MapTrees.deferred+i;
  if(ActorXAnimStoragePrivate(i,p,n)||(r->nodes&&ActorOverlap(p,n,r->nodes,sizeof(ActorCloneBlock45))))return 1;
 }
 if(cod1MapTrees.retained)for(i=0;i<C1MAP_BODY_COUNT;i++){
  const C1GARecord*r=cod1MapTrees.body+i;
  if(r->nodes&&ActorOverlap(p,n,r->nodes,sizeof(ActorCloneBlock45)))return 1;
 }
 for(i=0;i<C1MAP_OTHER_COUNT;i++){
  const c1XAnimTree_t*t=cod1MapTrees.other+i;
  if(ActorOverlap(p,n,t->slots,t->count*sizeof(*t->slots))||
     (t->rows&&ActorOverlap(p,n,t->rows,(t->capacity+1)*sizeof(*t->rows))))return 1;
 }
 return 0;
}
/* Reservation and release call this directly, before Generic admission.
 * Keep the full live directory check on both of those paths. */
static int ActorMapTreeStorage(const void*p,size_t n){
#ifdef C1_ACTOR_STORAGE_ISSUED
 if(ActorOverlap(p,n,cod1ActorStoragePages,sizeof(cod1ActorStoragePages)))return 1;
#endif
 return ActorMapTreeStorageRanges(p,n,1);
}
static void ActorMapTreesReset(void){
 unsigned i;
 if(cod1MapTrees.moving)cod1MapTrees.cancelled=1;
 for(i=0;i<COD1_ACTOR_CAPACITY;i++)if(cod1MapTrees.deferred[i].used)ActorGenericFreeOwned(cod1MapTrees.deferred+i);
 memset(cod1MapTrees.deferred,0,sizeof(cod1MapTrees.deferred));
 memset(cod1MapTrees.evicted,0,sizeof(cod1MapTrees.evicted));
 if(cod1MapTrees.retained){
  for(i=0;i<C1MAP_BODY_COUNT;i++)ActorGenericFreeOwned(cod1MapTrees.body+i);
  memset(cod1MapTrees.body,0,sizeof(cod1MapTrees.body));cod1MapTrees.retained=0;
 }
 memset(cod1MapTrees.models,0,sizeof(cod1MapTrees.models));
 if(cod1MapTrees.poseBusy)cod1MapTrees.poseCancelled=1;
 memset(cod1MapTrees.pose,0,sizeof(cod1MapTrees.pose));
 memset(&cod1MapTrees.publication,0,sizeof(cod1MapTrees.publication));
 memset(cod1MapTrees.closed,0,sizeof(cod1MapTrees.closed));
 memset(cod1MapTrees.bodyByEntity,0,sizeof(cod1MapTrees.bodyByEntity));
 memset(cod1MapTrees.detached,0,sizeof(cod1MapTrees.detached));
 cod1MapTrees.closing=0;
 cod1MapTrees.ready=0;memset(cod1MapTrees.projection,0,sizeof(cod1MapTrees.projection));
 for(i=0;i<C1MAP_OTHER_COUNT;i++)C1XAnimDestroy(cod1MapTrees.other+i);
}
static int ActorMapSlotMatches(const c1XAnimTree_t*t){
 return t->slots&&t->defs==cod1GenericDefinitions&&t->topology==&cod1GenericTopology&&
  t->count==C1GA_COUNT&&cod1GenericTopology.count==C1GA_COUNT&&
  t->revision!=UINT64_MAX&&t->serverPoseRevision!=UINT64_MAX&&t->serial!=UINT64_MAX;
}
/* Caller has just checked the registry. Never ask an external provider
 * while publishing this bank or committing an Actor reservation. */
static int ActorMapSlotBind(const cod1ActorLease_t*l){
 C1ActorXAnim*o=cod1ActorXAnim+l->actorIndex;
 if(cod1MapTrees.deferred[l->actorIndex].used||o->lease.serial||o->identity||o->tree.live||o->tree.rows||!ActorMapSlotMatches(&o->tree)||
    !G_Cod1EntitySameAllocation(&l->entity)||!ActorLeaseRecordsValid(l))return 0;
 o->lease=*l;return 1;
}
static int ActorMapTreeReserve(const cod1ActorLease_t*l){
 if(!cod1GenericMapOwner.program)return !cod1MapTrees.ready;
 return cod1MapTrees.ready&&cod1GenericMapOwner.epoch==l->entity.epoch&&ActorMapSlotBind(l);
}
static const c1XAnimTree_t*ActorMapTreeForLease(const cod1ActorLease_t*l){
 const C1ActorXAnim*o;
 if(!cod1MapTrees.ready||!cod1GenericMapOwner.program||!l||l->actorIndex>=COD1_ACTOR_CAPACITY||
    l->entity.epoch!=cod1GenericMapOwner.epoch||!G_Cod1EntitySameAllocation(&l->entity)||
    !ActorLeaseRecordsValid(l))return NULL;
 o=cod1ActorXAnim+l->actorIndex;
 return !memcmp(l,&o->lease,sizeof(*l))&&ActorMapSlotMatches(&o->tree)?&o->tree:NULL;
}
static void ActorMapDropRows(c1XAnimTree_t*t){
 if(t->high)memset(t->slots,0,t->count*sizeof(*t->slots));
 free(t->rows);t->rows=NULL;t->capacity=t->live=t->high=t->freeHead=0;
 /* Preserve both the stable header and the row serial high-water mark. */
 if(t->revision!=UINT64_MAX)++t->revision;
 if(t->serverPoseRevision!=UINT64_MAX)++t->serverPoseRevision;
}
static void ActorMapTreeUnbind(unsigned i,uint64_t serial,const GscEntityRef*entity){
 C1ActorXAnim*o=cod1ActorXAnim+i;
 c1XAnimTree_t*t=&o->tree;
 if(!cod1MapTrees.ready||!serial||o->lease.serial!=serial||!ActorRefEqual(entity,&o->lease.entity))return;
 ActorReserveRetire(i);
 if(!cod1MapTrees.deferred[i].used)ActorMapDropRows(t);
 else{
  if(t->revision!=UINT64_MAX)++t->revision;
  if(t->serverPoseRevision!=UINT64_MAX)++t->serverPoseRevision;
 }
 memset(&cod1MapTrees.projection[i],0,sizeof(cod1MapTrees.projection[i]));
 o->identity=o->importedRevision=0;
 o->importChecked=o->closureBaseValid=o->commandBaseValid=0;
 memset(&o->lease,0,sizeof(o->lease));
}
static int ActorMapTreesPrepare(void){
 unsigned i,n=0,m=0;
 if(cod1MapTrees.ready||cod1MapTrees.generation==UINT64_MAX||cod1NativeAnimEnabled||
    cod1GenericEpoch||cod1GenericReceipt||cod1GenericMapOwner.program)return 0;
 for(i=0;i<COD1_ACTOR_CAPACITY;i++){
  C1ActorXAnim*o=cod1ActorXAnim+i;
  if(o->tree.slots||o->identity||o->lease.serial||cod1GenericActors[i].used)return 0;
 }
 for(i=0;i<COD1_ACTOR_CAPACITY;i++){
  c1XAnimTree_t*t=&cod1ActorXAnim[i].tree;
  if(!C1XAnimInit(t,cod1GenericDefinitions,&cod1GenericTopology))goto fail;
  n++;
  if(!ActorMapSlotMatches(t))goto fail;
 }
 for(i=0;i<C1MAP_OTHER_COUNT;i++){
  c1XAnimTree_t*t=cod1MapTrees.other+i;
  if(!C1XAnimInit(t,cod1GenericDefinitions,&cod1GenericTopology))goto fail;
  m++;
  if(!ActorMapSlotMatches(t))goto fail;
 }
 /* The current spawn path may already have reserved BSP owners. Attach
  * only to exact live allocations. Ordinary later births bind at reserve. */
 for(i=0;i<COD1_ACTOR_CAPACITY;i++){
  const cod1ActorRecord_t*a=cod1Actors+i;
  cod1ActorLease_t l={0};
  if(a->activation<0)continue;
  l.entity=a->owner;l.serial=a->serial;l.actorIndex=i;
  l.sentientIndex=a->sentientIndex;l.kind=COD1_ACTOR_LEASE_ACTOR;
  if(!ActorMapSlotBind(&l))goto fail;
 }
 ++cod1MapTrees.generation;cod1MapTrees.ready=1;return 1;
fail:
 while(m)C1XAnimDestroy(cod1MapTrees.other+--m);
 while(n)ActorXAnimRetire(--n);
 return 0;
}
static int ActorOrdinaryClockOwner(const C1GARecord*);
static int ActorLocomotionCommandClosure(const C1GARecord*,C1ActorXAnimCommand*);
static int ActorGenericMutate(C1GARecord*,void*);
static int ActorGeneralClockActiveView(const C1GARecord*,const C1ActorXAnimView*);
static int ActorLocomotionClosureView(const C1GARecord*,const C1ActorXAnimView*);
static int ActorSpecializedSetCanStage(const C1GARecord*,const GscActorAnimationRequest*);
static int ActorSpecializedSetCurrent(const C1ActorXAnimCommand*);
static int ActorXAnimStageSpecializedSet(C1ActorXAnimCommand*,const GscActorAnimationRequest*);
static int ActorFaceCommandCanStage(const C1GARecord*,const GscActorAnimationRequest*);
static int ActorFaceCommandCurrent(const C1ActorXAnimCommand*);
static int ActorFaceFrameCanMutateProposal(const C1GARecord*,int,const c1XAnimTxn_t*);
static void ActorFaceFrameFinishSelection(const C1GARecord*,int);
/* Same selected time conversion as C1ATT14_AdvanceInner, with the complete
 * caller x87/SSE environment retained even for hostile caller rounding. */
static int ActorGenericDt(int milliseconds,float *out){
 float value;if(!out||milliseconds<0||milliseconds>60000)return 0;
#if defined(_MSC_VER)&&defined(_M_IX86)
 unsigned char saved[108];uint32_t mx,nearest=0x1f80;const unsigned short cw=0x027f;const double scale=.001;
 __asm fnsave saved
 __asm stmxcsr mx
 __asm fldcw cw
 __asm ldmxcsr nearest
 __asm fild milliseconds
 __asm fmul scale
 __asm fstp value
 __asm ldmxcsr mx
 __asm frstor saved
#else
 value=(float)((double)milliseconds*.001);
#endif
 *out=value;return 1;
}
static TurretClipExtent cod1GenericClipExtent;
static int ActorGenericClipRanges(const void *p,size_t n,TurretClipExtent *extent){
 unsigned i;
 for(i=0;i<C1AL14_COUNT;i++){
  if(TurretBodyRanges(p,n,cod1GenericLookBank.body[i],extent)||
     TurretClipRange(p,n,cod1GenericLookBank.root[i],sizeof(c1ar14Root_t),extent))return 1;
 }
 for(i=0;i<2;i++){
  if(TurretBodyRanges(p,n,cod1GenericUnmountedBank.body[i],extent)||
     TurretClipRange(p,n,cod1GenericUnmountedBank.root[i],sizeof(c1ar14Root_t),extent))return 1;
 }
 return 0;
}
/* Keep one list for building the enclosing span and for the exact
 * fallback. Only static objects belong here, including the pointer
 * fields themselves. None of their pointees may inherit this proof. */
static TurretClipExtent cod1GenericFixedExtent;
static int ActorGenericFixedRanges(const void *p,size_t n,TurretClipExtent *build){
 const uintptr_t a=(uintptr_t)p;
 const TurretClipExtent *e=&cod1GenericFixedExtent;
 if(!build&&cod1GenericLookEpoch&&p&&n&&n<=UINTPTR_MAX-a&&e->lo&&e->lo<=e->hi&&
    (a>e->hi||(a<e->lo&&n<=e->lo-a)))return 0;
 return TurretClipRange(p,n,&cod1GenericMGMap,sizeof(cod1GenericMGMap),build)||
    TurretClipRange(p,n,&cod1GenericClipExtent,sizeof(cod1GenericClipExtent),build)||
    TurretClipRange(p,n,&cod1GenericActors,sizeof(cod1GenericActors),build)||
    TurretClipRange(p,n,&cod1ActorXAnim,sizeof(cod1ActorXAnim),build)||
    TurretClipRange(p,n,&cod1GenericUnmountedBank,sizeof(cod1GenericUnmountedBank),build)||
    TurretClipRange(p,n,&cod1GenericLookEpoch,sizeof(cod1GenericLookEpoch),build)||
    TurretClipRange(p,n,&cod1GenericLookBusy,sizeof(cod1GenericLookBusy),build)||
    TurretClipRange(p,n,&cod1GenericLookRevision,sizeof(cod1GenericLookRevision),build)||
    TurretClipRange(p,n,&cod1GenericSourceOrder,sizeof(cod1GenericSourceOrder),build)||
    TurretClipRange(p,n,&cod1GenericTopology,sizeof(cod1GenericTopology),build)||
    TurretClipRange(p,n,&cod1GenericDefinitions,sizeof(cod1GenericDefinitions),build)||
    TurretClipRange(p,n,&cod1GenericNames,sizeof(cod1GenericNames),build)||
    TurretClipRange(p,n,&cod1GenericEpoch,sizeof(cod1GenericEpoch),build)||
    TurretClipRange(p,n,&cod1GenericMapOwner,sizeof(cod1GenericMapOwner),build)||
    TurretClipRange(p,n,&cod1GenericMapPeer,sizeof(cod1GenericMapPeer),build)||
    TurretClipRange(p,n,&cod1PlacedBankBusy,sizeof(cod1PlacedBankBusy),build)||
    TurretClipRange(p,n,&cod1GenericReceipt,sizeof(cod1GenericReceipt),build)||
    TurretClipRange(p,n,&cod1GenericNotifyIdentity,sizeof(cod1GenericNotifyIdentity),build)||
    TurretClipRange(p,n,&cod1GenericOperation,sizeof(cod1GenericOperation),build)||
    TurretClipRange(p,n,&cod1GenericFixedExtent,sizeof(cod1GenericFixedExtent),build);
}
static int ActorMapReviewPrivate(const void*,size_t);
static int ActorGenericPrivate(const void *p,size_t n) {
 unsigned i;
 int scan=1;
 if(ActorMapReviewPrivate(p,n))return 1;
#ifdef C1_ACTOR_STORAGE_ISSUED
 if(ActorOverlap(p,n,cod1ActorStoragePages,sizeof(cod1ActorStoragePages)))return 1;
 scan=ActorStorageMayOverlap(p,n);
#endif
 if(ActorReservePrivate(p,n)||ActorOverlap(p,n,cod1GenericOperation.proposalStage,cod1GenericOperation.proposalBytes)||ActorXAnimCommandPrivate(cod1GenericOperation.commandGuard,p,n)||ActorLocomotionPrivate(p,n)||ActorOverlap(p,n,actorGenericEmptyName,sizeof(actorGenericEmptyName))||ActorFacePrivate(p,n)||ActorOverlap(p,n,actorClonePool,sizeof(actorClonePool)))return 1;
 if(scan)for(i=0;i<2;i++)if(actorClonePool[i].nodes &&
   (ActorOverlap(p,n,actorClonePool[i].nodes,C1GA_COUNT*sizeof(c1atl14Node_t))||
    ActorOverlap(p,n,actorClonePool[i].names,C1GA_COUNT*sizeof(C1GANameEntry))||ActorOverlap(p,n,actorClonePool[i].notify,sizeof(C1GANotifyState))))return 1;
 if(ActorMapTreeStorageRanges(p,n,scan)||ActorGenericFixedRanges(p,n,NULL)||
    ActorOverlap(p,n,cod1GenericOperation.stage,cod1GenericOperation.bytes)||ActorOverlap(p,n,cod1GenericOperation.nameStage,cod1GenericOperation.nameBytes)||ActorOverlap(p,n,cod1GenericOperation.notifyStage,cod1GenericOperation.notifyBytes))return 1;
 /* All stages, callbacks, static owners and clip banks stay independent.
  * For a nonempty span on a ready map, ActorMapTreeStorage has already
  * covered every XAnim allocation for this exact p,n. */
 const int checkXAnim=cod1NativeAnimEnabled&&!(p&&n&&cod1MapTrees.ready);
 if(scan)for(i=0;i<COD1_ACTOR_CAPACITY;i++)if((checkXAnim&&ActorXAnimStoragePrivate(i,p,n))||ActorGenericNamesPrivate(p,n,cod1GenericActors+i)||ActorOverlap(p,n,cod1GenericActors[i].nodes,
     cod1GenericActors[i].nodes?C1GA_COUNT*sizeof(c1atl14Node_t):0)||ActorOverlap(p,n,cod1GenericActors[i].notify,cod1GenericActors[i].notify?sizeof(C1GANotifyState):0))return 1;
 if(cod1GenericLookEpoch && p && n){
  const uintptr_t address=(uintptr_t)p;
  if(address>cod1GenericClipExtent.hi ||
     (address<cod1GenericClipExtent.lo && n<=cod1GenericClipExtent.lo-address))return 0;
 }
 return ActorGenericClipRanges(p,n,NULL);
}
static void ActorGenericRetire(uint32_t index,const GscEntityRef*owner){
 C1GARecord*r;if(!owner||index>=COD1_ACTOR_CAPACITY)return;r=cod1GenericActors+index;
 if(!r->used||r->lease.actorIndex!=index||!ActorRefEqual(&r->lease.entity,owner))return;
 ActorFaceFrameRetire(index,owner);ActorFaceBonesRetire(index);if(!cod1MapTrees.ready)ActorXAnimRetire(index);
 if(cod1GenericOperation.busy)cod1GenericOperation.cancelled=1;
 ActorGenericFreeOwned(r);memset(r,0,sizeof(*r));
}
static void ActorSharedDObjReset(void);
static void ActorGenericReset(void) {
 unsigned i;
 ActorReserveClear();
 ActorSharedDObjReset();
 ActorMapTreesReset();
 cod1GenericTopology.count=0;C1AGO14_Retire(&cod1GenericSourceOrder);
 ActorLocomotionReset();ActorFaceReset();if(cod1GenericOperation.busy)cod1GenericOperation.cancelled=1;
 cod1NativeAnimEnabled=0;cod1NativeDObjEnabled=0;
 for(i=0;i<COD1_ACTOR_CAPACITY;i++){ActorXAnimRetire(i);ActorGenericFreeOwned(cod1GenericActors+i);memset(&cod1GenericActors[i],0,sizeof(C1GARecord));}
 ActorClonePoolClear();
 memset(&cod1GenericMGMap,0,sizeof(cod1GenericMGMap));
 memset(cod1GenericDefinitions,0,sizeof(cod1GenericDefinitions));
 memset(cod1GenericNames,0,sizeof(cod1GenericNames));cod1GenericEpoch=cod1GenericReceipt=0;
 memset(&cod1GenericMapOwner,0,sizeof(cod1GenericMapOwner));
 cod1GenericMapPeer=0;
 C1AUT14_Free(&cod1GenericUnmountedBank);cod1GenericLookEpoch=0;
 if(cod1GenericLookRevision!=UINT64_MAX)cod1GenericLookRevision++;
}
static int ActorGenericLookLoad(void) {
 c1aut14Bank_t stage;uint64_t epoch=cod1EntityEpoch,revision=cod1GenericLookRevision;unsigned i;char path[128];int ok=0;
 if(epoch&&cod1GenericLookEpoch==epoch)return C1AUT14_Ready(&cod1GenericUnmountedBank);
 if(!epoch||!level.spawning||!cod1EntityActive||cod1GenericLookBusy||revision==UINT64_MAX)return 0;
 memset(&stage,0,sizeof(stage));cod1GenericLookBusy=epoch;
 for(i=0;i<C1AL14_COUNT;i++){
  snprintf(path,sizeof(path),"xanim/%s",c1al14Names[i]);
  if(!TurretBankRead(path,&stage.look.root[i],&stage.look.body[i],epoch)||revision!=cod1GenericLookRevision||!C1AL14_Valid(i,stage.look.root[i],stage.look.body[i]))goto done;
 }
 for(i=0;i<2;i++){
  snprintf(path,sizeof(path),"xanim/%s",c1aut14Names[i]);
  if(!TurretBankRead(path,&stage.root[i],&stage.body[i],epoch)||revision!=cod1GenericLookRevision||!C1AUT14_ValidShuffle(stage.root[i],stage.body[i]))goto done;
 }
 if(epoch!=cod1EntityEpoch||revision!=cod1GenericLookRevision||!level.spawning||!cod1EntityActive||cod1GenericLookBusy!=epoch||cod1GenericLookEpoch||!C1AUT14_Ready(&stage))goto done;
 cod1GenericUnmountedBank=stage;
 cod1GenericClipExtent.lo=UINTPTR_MAX;cod1GenericClipExtent.hi=0;
 ActorGenericClipRanges(NULL,0,&cod1GenericClipExtent);
 cod1GenericFixedExtent.lo=UINTPTR_MAX;cod1GenericFixedExtent.hi=0;
 ActorGenericFixedRanges(NULL,0,&cod1GenericFixedExtent);
 memset(&stage,0,sizeof(stage));cod1GenericLookEpoch=epoch;ok=1;
done:C1AUT14_Free(&stage);if(cod1GenericLookBusy==epoch)cod1GenericLookBusy=0;return ok;
}
/* Compile source flags as ENGINE47E030: explicit sync roots acquire bit4;
 * descendants inherit their mode, while COMPLETE remains bit8. Nested explicit
 * sync roots are rejected. Clip loop-mode validation belongs to resource load. */
static int ActorGenericMapMatches(const cod1ActorBankOwner_t*b){
 return cod1MapTrees.ready&&b&&b->program&&b->epoch&&b->epoch==cod1EntityEpoch&&cod1GenericMapPeer==cod1TurretAnimationReceipt&&b->program==cod1GenericMapOwner.program&&
  b->epoch==cod1GenericMapOwner.epoch&&b->id==cod1GenericMapOwner.id&&b->early==cod1GenericMapOwner.early;
}
static int ActorGenericMapCurrent(const cod1ActorBankOwner_t*b){
 uint64_t peer=cod1TurretAnimationReceipt;
 return b&&cod1PlacedBankBusy&&b->epoch==cod1EntityEpoch&&
  !cod1GenericEpoch&&!cod1GenericReceipt&&(!cod1GenericMapOwner.program||ActorGenericMapMatches(b))&&
  G_Cod1GscPreparedBankCurrent(b,C1GA_COUNT-1)&&level.spawning&&!level.restarted&&cod1EntityActive&&
  b->epoch==cod1EntityEpoch&&peer==cod1TurretAnimationReceipt&&(!peer||TurretAnimationBanks())&&!cod1GenericEpoch&&!cod1GenericReceipt&&
  (!cod1GenericMapOwner.program||ActorGenericMapMatches(b));
}
static int ActorGenericBuildFrom(const cod1ActorBankOwner_t*b) {
 GscAnimationCatalog *catalog=NULL;GscAnimationCatalogEntry e;
 c1agt14Definition_t *d=NULL;c1atl14Node_t *nodes=NULL;
 GscAnimationCatalogEntry *names=NULL;size_t i;unsigned p,depth,mode;int ok=0;
 char why[256];uint64_t epoch=cod1EntityEpoch,receipt=cod1TurretAnimationReceipt;
 int useTree=0,useObject=0;uint64_t peer=receipt;
 if(b){
  if(cod1GenericOperation.busy||!cod1PlacedBankBusy||!G_Cod1GscPreparedBankLive(b)||
     b->epoch!=epoch||cod1GenericEpoch||cod1GenericReceipt||(peer&&!TurretAnimationBanks()))return 0;
  if(cod1GenericMapOwner.program)return ActorGenericMapMatches(b);
  receipt=b->program;
 }else{
  if(cod1GenericMapOwner.program||cod1PlacedBankBusy)return 0;
  if(cod1GenericEpoch==epoch&&epoch)return cod1GenericReceipt==receipt&&TurretAnimationBanks();
  if(!epoch||!receipt||cod1GenericOperation.busy||!TurretAnimationBanks())return 0;
 }
 cod1GenericOperation.busy=1;cod1GenericOperation.cancelled=0;
 d=calloc(C1GA_COUNT,sizeof(*d));nodes=calloc(C1GA_COUNT,sizeof(*nodes));
 names=b?G_Cod1GscPreparedBankCopy(b,C1GA_COUNT-1):calloc(C1GA_COUNT,sizeof(*names));
 if(!d||!names||!nodes||cod1GenericOperation.cancelled)goto done;
 cod1GenericOperation.stage=d;cod1GenericOperation.bytes=C1GA_COUNT*sizeof(*d);
 cod1GenericOperation.nameStage=names;cod1GenericOperation.nameBytes=C1GA_COUNT*sizeof(*names);
 if(!b||peer){
  if(peer!=cod1TurretAnimationReceipt||!TurretAnimationBanks())goto done;
  catalog=gsc_animation_catalog_parse("generic_human",cod1TurretAnimationATR[0],cod1TurretAnimationATRBytes[0],why,sizeof(why));
  if(!catalog||gsc_animation_catalog_count(catalog)!=C1GA_COUNT-1)goto done;
 }
 strcpy(names[0].name,"<implicit-root>");
 for(i=0;i<C1GA_COUNT-1;i++){
  if(b){
   e=names[i+1];
   /* Every authored row must agree. Neither numeric owner ID nor count
    * alone identifies a catalog shared by two playback consumers. */
   if(peer){
    GscAnimationCatalogEntry other;
    if(!gsc_animation_catalog_entry(catalog,i,&other)||e.ordinal!=other.ordinal||
       e.flags!=other.flags||e.parent!=other.parent||e.source_offset!=other.source_offset||
       strcmp(e.name,other.name))goto done;
   }
  }
  else if(!gsc_animation_catalog_entry(catalog,i,&e)||!e.ordinal||e.ordinal>=C1GA_COUNT||names[e.ordinal].ordinal)goto done;
  if(e.ordinal!=i+1||e.parent>=C1GA_COUNT||e.flags>15)goto done;
  if(!b)names[e.ordinal]=e;
  d[e.ordinal].parent=e.parent;
  d[e.ordinal].flags=((e.flags&2)?8:0)|((e.flags&4)?1:0)|((e.flags&8)?2:0);
  if((d[e.ordinal].flags&3)==3||(!(e.flags&1)&&e.flags))goto done;
  d[e.parent].children++;
 }
 for(i=1;i<C1GA_COUNT;i++){
  if(!names[i].ordinal||((names[i].flags&1)!=0)!=(d[i].children!=0))goto done;
  mode=0;
  for(p=(unsigned)i,depth=0;p;p=d[p].parent){
   unsigned explicitMode;
   if(p>=C1GA_COUNT||++depth>64)goto done;
   explicitMode=(names[p].flags&4)?1:((names[p].flags&8)?2:0);
   if(explicitMode){if(mode)goto done;mode=explicitMode;}
  }
  if(d[i].flags&3)d[i].flags|=4;else if(d[i].children)d[i].flags|=mode;
 }
 for(i=0;i<C1GA_COUNT;i++)nodes[i].rate=1;
 if(!C1AGT14_Valid(d,nodes,C1GA_COUNT)||epoch!=cod1EntityEpoch||cod1GenericOperation.cancelled)goto done;
 if(b){
  if(!ActorGenericMapCurrent(b)||peer!=cod1TurretAnimationReceipt||cod1GenericOperation.cancelled||cod1GenericMapOwner.program)goto done;
 }else{
  if(receipt!=cod1TurretAnimationReceipt)goto done;
  useTree=trap_Cvar_VariableIntegerValue("g_cod1NativeAnimTree")!=0;
  useObject=useTree&&trap_Cvar_VariableIntegerValue("g_cod1NativeDObj")!=0;
  if(epoch!=cod1EntityEpoch||receipt!=cod1TurretAnimationReceipt||cod1GenericOperation.cancelled)goto done;
 }
 /* No callback between this derived preparation and catalog publication.
  * A refusal leaves the old root scratch builder as the exact fallback. */
 if(C1AGO14_Prepare(&cod1GenericSourceOrder,d,C1GA_COUNT,epoch,receipt)){
  /* Build already visited these sibling lists in ascending native order.
   * Source-order -1 and the unsigned topology sentinel represent no child. */
  for(i=0;i<C1GA_COUNT;i++){
   cod1GenericTopology.first[i]=(unsigned)cod1GenericSourceOrder.first[i];
   cod1GenericTopology.next[i]=(unsigned)cod1GenericSourceOrder.next[i];
   cod1GenericTopology.order[i]=cod1GenericSourceOrder.order[i];
  }
  cod1GenericTopology.count=C1GA_COUNT;
 }
 else if(b)goto done;
 memcpy(cod1GenericDefinitions,d,C1GA_COUNT*sizeof(*d));memcpy(cod1GenericNames,names,C1GA_COUNT*sizeof(*names));
 /* A compiled map's program is a cache key. Keep execution receipts empty. */
 if(b){
  if(!ActorMapTreesPrepare()){
   cod1GenericTopology.count=0;C1AGO14_Retire(&cod1GenericSourceOrder);
   memset(cod1GenericDefinitions,0,sizeof(cod1GenericDefinitions));
   memset(cod1GenericNames,0,sizeof(cod1GenericNames));
   goto done;
  }
  cod1GenericMapOwner=*b;cod1GenericMapPeer=peer;
 }
 else{
  cod1NativeAnimEnabled=useTree;cod1NativeDObjEnabled=useObject;
  cod1GenericEpoch=epoch;cod1GenericReceipt=receipt;
 }
 ok=1;
done:
 gsc_animation_catalog_free(catalog);free(d);
 if(b)gsc_session_free_actor_catalog_copy(names);else free(names);
 free(nodes);cod1GenericOperation.stage=NULL;cod1GenericOperation.bytes=0;cod1GenericOperation.notifyStage=NULL;cod1GenericOperation.notifyBytes=0;cod1GenericOperation.nameStage=NULL;cod1GenericOperation.nameBytes=0;cod1GenericOperation.busy=0;return ok;
}
static int ActorGenericBuild(void){return ActorGenericBuildFrom(NULL);}
static int ActorGenericLookDefaults(const cod1ActorLease_t*lease,c1al14State_t*look){
 const cod1ActorLookAtDefaults_t*s=&cod1Actors[lease->actorIndex].nativeData.lookat;
 uint32_t known[10]={0};
 known[0]=s->active;memcpy(known+1,s->target,12);known[4]=s->cell01ec;known[5]=s->cell01f0;
 memcpy(known+6,&s->parameter,4);known[7]=s->animnodesReady;memcpy(known+8,s->yawLimits,8);
 return C1AL14_Fresh(known,look);
}
static int ActorGenericFresh(C1GARecord *r,const cod1ActorLease_t *lease,uint64_t runtime,uint64_t catalog,int now) {
 c1al14State_t look;unsigned i;
 memset(r,0,sizeof(*r));
 if(!ActorGenericLookDefaults(lease,&look)||cod1GenericNotifyIdentity==UINT64_MAX)return 0;
 if(!ActorGenericAllocateBlock45(r,1))return 0;
 for(i=0;i<C1GA_COUNT;i++)r->notify->flags[i].cursor=-1;
 r->notify->ownerIdentity=++cod1GenericNotifyIdentity;
 for(i=0;i<C1GA_COUNT;i++)r->nodes[i].rate=1;
 r->used=1;r->tick=now;r->lease=*lease;r->runtime=runtime;r->catalog=catalog;r->revision=1;
 memcpy(r->lookCells,&look,64);return 1;
}
static unsigned ActorGenericOrdinal(const char *name) {
 unsigned i,found=0;for(i=1;i<C1GA_COUNT;i++)if(!Q_stricmp(name,cod1GenericNames[i].name)){if(found)return 0;found=i;}return found;
}
static int ActorGenericShuffleIndex(const char *name){unsigned i;if(!name)return -1;for(i=0;i<2;i++)if(!strcmp(name,c1aut14Names[i]))return (int)i;return -1;}
static int ActorGenericMGMap(unsigned map[2][25]) {
 static const char *const role[2]={"aim","fire"};
 static const char *const height[3]={"15up","level","15down"};
 static const char *const yaw[7]={"45right","30right","15right","forward","15left","30left","45left"};
 unsigned t,r,k;char name[128];
 if(cod1GenericMGMap.ready){memcpy(map,cod1GenericMGMap.entries,sizeof(cod1GenericMGMap.entries));return 1;}
 for(t=0;t<2;t++){
  snprintf(name,sizeof(name),"standMG42gunner_%s",role[t]);map[t][0]=ActorGenericOrdinal(name);if(!map[t][0])return 0;
  for(r=0;r<3;r++){
   snprintf(name,sizeof(name),"standMG42gunner_%s_%s",role[t],height[r]);map[t][1+r]=ActorGenericOrdinal(name);
   if(!map[t][1+r]||cod1GenericDefinitions[map[t][1+r]].parent!=map[t][0])return 0;
   for(k=0;k<7;k++){
    snprintf(name,sizeof(name),"standMG42gunner_%s_%s_%s",role[t],yaw[k],height[r]);map[t][4+r*7+k]=ActorGenericOrdinal(name);
    if(!map[t][4+r*7+k]||cod1GenericDefinitions[map[t][4+r*7+k]].parent!=map[t][1+r])return 0;
   }
  }
 }
 memcpy(cod1GenericMGMap.entries,map,sizeof(cod1GenericMGMap.entries));
 cod1GenericMGMap.ready=1;
 return 1;
}
/* Each cell of the actor's generic tree survives a change of ROOT parent.
 * Reconstruct the synchronized MG view from those cells and the map's
 * immutable original clip metadata. The actor remains its sole writer. */
static int ActorDismountTrees(const C1GARecord *actor, unsigned map[2][25],
                             int now, c1att14Tree_t trees[2]){
    unsigned group, j, counts[21];
    const c1ar14Root_t *bank[21];
    if(!actor->detachedMG)return 0;
    if(!actor->used || now<actor->mgTick || !TurretAnimationBanks())return -1;
    for(group=0;group<2;group++){
        for(j=0;j<21;j++){
            bank[j]=cod1TurretRoots[group][20-j];
            counts[j]=bank[j]->noteCount;
        }
        if(!C1ATT14_Init(trees+group,bank,counts,actor->mgTick))return -1;
        for(j=0;j<25;j++)trees[group].node[j]=actor->nodes[map[group][j]];
        if(now!=actor->mgTick && !C1ATT14_Advance(trees+group,now))return -1;
    }
    return 1;
}

/* A map uses the same sparse tree for walking and operating a weapon.
 * Validate the physical link independently of MAIN selection: during the
 * transition the owner notification runs before the new MAIN is entered. */
static int ActorMapMountedPhysical(const cod1ActorLease_t*l){
 const cod1ActorRecord_t*a;
 const cod1ActorTurretMount_t*m;
 C1TRecord*r;
 GscEntityRef owner;
 if(!l||l->actorIndex>=COD1_ACTOR_CAPACITY||!TurretMapGunSelected()||
    !l->serial||!ActorLeaseValid(l)||!ActorMapTreeForLease(l))return 0;
 a=cod1Actors+l->actorIndex;m=&a->turretMount;
 return (a->alive||ActorMapGunnerDeath(a))&&a->serial==l->serial&&m->initialized&&m->serial==l->serial&&
   m->mounted&&!m->currentTop&&m->currentStack[0]==3&&m->occupiedGun.epoch==l->entity.epoch&&
   ActorRefEqual(&m->requestedGun,&m->occupiedGun)&&(r=TurretFind(&m->occupiedGun))!=NULL&&
   TurretMountOwnerCurrent(r,level.time,&owner)&&ActorRefEqual(&owner,&l->entity);
}
static int ActorDismountTransfer(const cod1ActorLease_t *lease,C1TRecord *gun,int now){
    C1GARecord *actor=cod1GenericActors+lease->actorIndex;
    c1att14Tree_t trees[2];
    unsigned map[2][25],group,j;
    int selected,available;
    /* The placed Actor already owns these rows. Copying an independent
     * Training clock would overwrite a newer animation and its flags. */
    if(cod1GenericMapOwner.program)return now==level.time&&gun&&
       ActorRefEqual(&gun->owner,&cod1Actors[lease->actorIndex].turretMount.occupiedGun)&&
       ActorMapMountedPhysical(lease)&&actor->used&&!actor->detachedMG&&
       !memcmp(&actor->lease,lease,sizeof(*lease));
    available=TurretAnimationActorRead(gun,now,trees,&selected);
    if(available<=0)return available==0;
    if(!actor->used || !actor->nodes || actor->tick>now ||
       actor->revision==UINT64_MAX || cod1GenericOperation.busy ||
       memcmp(lease,&actor->lease,sizeof(*lease)) || !ActorGenericMGMap(map))return 0;
    for(group=0;group<2;group++)for(j=0;j<25;j++)
        actor->nodes[map[group][j]]=trees[group].node[j];
    actor->detachedMG=1;
    actor->lastMGGun=gun->owner;
    actor->detachedMGIdentity=cod1TurretAnimations[gun-cod1Turrets].actorClockIdentity;
    actor->mgTick=now;
    actor->revision++;
    return 1;
}

static int ActorDismountRestore(C1TARecord *turret,int now){
    C1GARecord *actor=cod1GenericActors+turret->lease.actorIndex;
    unsigned map[2][25];
    if(!actor->detachedMG)return 1;
    if(memcmp(&actor->lease,&turret->lease,sizeof(actor->lease)) ||
       actor->runtime!=turret->runtime || actor->catalog!=turret->catalog ||
       !ActorGenericMGMap(map))return 0;
    return ActorDismountTrees(actor,map,now,turret->actorTree)==1;
}
static int ActorDismountSample(const C1GARecord *actor,float weights[98],float phases[2][21]){
    unsigned i,j;
    for(i=1;i<C1GA_COUNT;i++){
        if(cod1GenericDefinitions[i].children ||
           !(actor->nodes[i].currentWeight || actor->nodes[i].goalWeight))continue;
        for(j=0;j<C1ALT14_NODES;j++)
            if(c1alt14Definitions[j].ordinal==i && c1alt14Definitions[j].leaf>=0)break;
        if(j==C1ALT14_NODES)return 0;
    }
    for(j=0;j<C1ALT14_NODES;j++){
        const c1alt14Definition_t *d=c1alt14Definitions+j;
        const c1atl14Node_t *node=actor->nodes+d->ordinal;
        weights[j]=node->currentWeight;
        if(d->leaf>=0){
            const c1alt14Leaf_t *leaf=c1alt14Leaves+d->leaf;
            if(leaf->mgGroup>=0)phases[leaf->mgGroup][leaf->mgIndex]=node->phase;
        }
    }
    return 1;
}

/* Sync is a property of the prepared hierarchy, independent of which
 * subsystem advances the leaf. The topology has already passed Build. */
static int ActorGenericClipMode(unsigned n,const c1ar14Root_t*root){
 unsigned p,mode=0;
 for(p=cod1GenericDefinitions[n].parent;p;p=cod1GenericDefinitions[p].parent)
  if(cod1GenericDefinitions[p].flags&3){mode=cod1GenericDefinitions[p].flags&3;break;}
 return !mode||((root->flags&1)==((mode==1)?1u:0u));
}
/* Validate every activated leaf against its source and loop contract. The
 * sparse proposal includes newly linked leaves before publication. */
static int ActorGenericActiveAssets(const C1GARecord *r,int faceRequested,int haveMG,
 unsigned map[2][25],const c1att14Tree_t *mgBefore,uint64_t epoch,const C1ActorXAnimView *view){
 unsigned i,t,j;
 int generalClock=-1;
 /* Refuse an unsupported active leaf before committing any goals. A successful
  * generic command may not defer missing resource/loop contracts to next frame. */
 for(i=ActorXAnimClosureFirst(view);i<C1GA_COUNT;i=ActorXAnimClosureNext(view,i))if(i&&!cod1GenericDefinitions[i].children&&
    (r->nodes[i].currentWeight||r->nodes[i].goalWeight)){
  const c1ar14Root_t *root=NULL;
  int clip,shuffle,face=-1,scripted=-1;
  if(generalClock<0)generalClock=ActorGeneralClockActiveView(r,view);
  if(generalClock)root=ActorLocomotionRoot(i);
  if(!generalClock||(root&&root->noteCount)){
   face=ActorFaceLeafIndex(i);scripted=ActorScriptedIndex(i);
   if(scripted<0&&ActorJumperTreeLeaf(r,i))scripted=0;
  }
  if(!generalClock){
   if((clip=C1AL14_Index(cod1GenericNames[i].name))>=0){
   if(cod1GenericLookEpoch!=epoch||!C1AL14_Valid((unsigned)clip,cod1GenericLookBank.root[clip],cod1GenericLookBank.body[clip]))return 0;
   root=cod1GenericLookBank.root[clip];
  }else if((shuffle=ActorGenericShuffleIndex(cod1GenericNames[i].name))>=0){
   if(cod1GenericLookEpoch!=epoch||!C1AUT14_ValidShuffle(cod1GenericUnmountedBank.root[shuffle],cod1GenericUnmountedBank.body[shuffle]))return 0;
   root=cod1GenericUnmountedBank.root[shuffle];
  }else if(scripted>=0&&ActorScriptedClockSelected(r->lease.actorIndex)){root=ActorScriptedRoot(i);}
  else if(face>=0&&(faceRequested||ActorFaceClockSelected(r->lease.actorIndex))){root=ActorFaceRoot(i);}
  else for(t=0;t<2;t++)for(j=4;j<25;j++)if(i==map[t][j]){
   if(haveMG!=1)return 0;root=mgBefore[t].bank[j-4];
  }
  }
  if(!root||(root->noteCount&&face<0&&!(scripted>=0&&ActorScriptedClockSelected(r->lease.actorIndex))&&!ActorGeneralClockActiveView(r,view)))return 0;
  if(!ActorGenericClipMode(i,root))return 0;
 }
 return 1;
}

static int ActorXAnimFinishSpecialized(C1ActorXAnimCommand *edit,int faceRequested,unsigned map[2][25]){
 C1GARecord *r=edit->stage;
 C1ActorXAnimView view;
 C1ActorXAnimProjection projection={0};
 int ok=0;
 if(!(edit->faceProvider?ActorFaceCommandCurrent(edit):ActorSpecializedSetCurrent(edit)) ||
    !ActorXAnimClosureView(r,&edit->tx,&view) || !edit->owner->commandBaseValid)return 0;
 /* All callbacks are finished. The old sparse owner remains authoritative
  * while the provider checks the reversible read view. */
 if(ActorXAnimProjectCommand(edit,&projection)){
  ok=ActorGenericActiveAssets(r,faceRequested,0,map,NULL,cod1GenericEpoch,&view) &&
     (!edit->locomotionProvider || ActorLocomotionClosureView(r,&view)) &&
     ActorFaceFrameCanMutateProposal(r,faceRequested,&edit->tx) &&
     ActorXAnimCommitCommand(edit);
  if(ok){++r->revision;ActorFaceFrameFinishSelection(r,faceRequested);}
  else ActorXAnimRestoreCommand(edit,&projection);
 }
 ActorXAnimReleaseProjection(&projection);
 return ok;
}

/* Mutators are pure node/Look arithmetic: they must never call the engine.
 * Publication and MG tree synchronization are added by the concrete caller.
 * Until then this transaction refuses changes to mapped MG nodes rather than
 * creating an independent animation authority. */
static int ActorLookStateOnlyProposal(int(*)(C1GARecord*,void*),void*);
static int ActorLookNodeCommandProposal(int(*)(C1GARecord*,void*),void*);
static int ActorLookCommandPreservesNamed(const C1GARecord*,const C1GARecord*);
static int ActorGenericTransactionCore(const GscEntityRef *ref,uint64_t runtime,uint64_t catalog,int now,
 const void *borrowed,size_t bytes,char *error,size_t cap,int (*current)(void*),void *ctx,
 int (*mutate)(C1GARecord*,void*),void *user,int vmAnimationCommand) {
 cod1ActorLease_t lease,after;C1GARecord stage,*old=NULL;GscEntityRef owner;
 C1ActorXAnimCommand command={0};int mutationOk;const char *compatReason=NULL;
 cod1ActorRecord_t *actorCopy=NULL;gentity_t *entityCopy=NULL;
 void *copy=NULL;uint64_t revision=0,epoch;int ok=0,lookState=0,phaseCommand=0,lookNodes=0;C1ActorPhaseCommand phaseOwner;
 /* Callers grant the script command class only after choosing its source
  * and mutator. The existing row receipt and provider closure still decide
  * whether this transaction can edit before the selected clock runs. */
 unsigned i,t,j,map[2][25];float dt;C1TRecord *gun=NULL;c1att14Tree_t mgBefore[2],mgAfter[2];int selected=-1,haveMG=0,gunClock=0,faceRequested=mutate==ActorFaceMutate||mutate==ActorScriptedMutate;
 if(!ref||!runtime||!catalog||!current||!mutate||now!=level.time||now<0||!borrowed||!bytes||
    cod1GenericOperation.busy||!ActorGoalBuffers(borrowed,bytes,NULL,0,error,cap)||
    !ActorGoalBuffers(ref,sizeof(*ref),NULL,0,error,cap)||ActorGenericPrivate(ref,sizeof(*ref))||ActorGenericPrivate(borrowed,bytes)||ActorGenericPrivate(error,cap)||
    ActorOverlap(borrowed,bytes,error,cap)||!ActorGenericBuild())return 0;
 owner=*ref;memset(&stage,0,sizeof(stage));copy=malloc(bytes);if(!copy)return 0;memcpy(copy,borrowed,bytes);
 epoch=cod1GenericEpoch;
 cod1GenericOperation.busy=1;cod1GenericOperation.cancelled=0;
 if(!ActorGoalLease(&owner,&lease)){if(error&&cap)snprintf(error,cap,"generic core line=%d",__LINE__);goto done;}
 actorCopy=malloc(sizeof(*actorCopy));entityCopy=malloc(sizeof(*entityCopy));if(!actorCopy||!entityCopy){if(error&&cap)snprintf(error,cap,"generic core line=%d",__LINE__);goto done;}
 memcpy(actorCopy,&cod1Actors[lease.actorIndex],sizeof(*actorCopy));memcpy(entityCopy,&g_entities[owner.slot],sizeof(*entityCopy));
 if(current(ctx)!=1||memcmp(ref,&owner,sizeof(owner))||memcmp(copy,borrowed,bytes)||
    !R242ExactATRBytesEqual(actorCopy,&cod1Actors[lease.actorIndex],sizeof(*actorCopy))||!R242ExactATRBytesEqual(entityCopy,&g_entities[owner.slot],sizeof(*entityCopy))||
    cod1GenericOperation.cancelled||epoch!=cod1GenericEpoch){if(error&&cap)snprintf(error,cap,"generic core line=%d",__LINE__);goto done;}
 old=&cod1GenericActors[lease.actorIndex];revision=old->revision;
 if(old->used&&(memcmp(&old->lease,&lease,sizeof(lease))||old->runtime!=runtime||old->catalog!=catalog)){if(error&&cap)snprintf(error,cap,"generic core line=%d",__LINE__);goto done;}
 if(!ActorGenericMGMap(map)){if(error&&cap)snprintf(error,cap,"generic MG binding");goto done;}
 for(i=0;i<C1T_CAPACITY;i++)if(cod1Turrets[i].used&&ActorRefEqual(&cod1Turrets[i].actor,&owner)){
  if(gun){if(error&&cap)snprintf(error,cap,"generic MG owner");goto done;}gun=cod1Turrets+i;
 }
 /* A specialized provider must prove its binding and cursor sources before
  * the first mutation. Otherwise use the compatibility path below. */
 if(cod1NativeAnimEnabled && old->used && old->tick==now && !gun && !old->detachedMG){
  int ordinary=(mutate==ActorGenericMutate||mutate==ActorScriptedMutate)&&ActorOrdinaryClockOwner(old);
  int specialized=!ordinary&&mutate==ActorGenericMutate&&ActorSpecializedSetCanStage(old,user);
  int face=mutate==ActorFaceMutate&&ActorFaceCommandCanStage(old,user);
  C1ActorXAnim *x=(ordinary||specialized||face)?ActorXAnimAcquire(old):NULL;
  if((ordinary||specialized||face)&&!x)goto done;
  if(x && x->commandBaseValid && x->closureBaseValid && ActorXAnimCommandNamesCurrent(old)){
   command.specialized=specialized||face;command.faceProvider=face;
   if(face)command.owner=x; /* Reuse the exact tree checked above. */
   if(revision==UINT64_MAX || !ActorFaceFrameCanMutate(old,faceRequested,0))goto done;
   command.source=old;command.stage=old;command.direct=1;cod1GenericOperation.command=cod1GenericOperation.commandGuard=&command;
   mutationOk=mutate(old,user);cod1GenericOperation.command=NULL;
   if(!mutationOk || !command.owner)goto done;
   goto currentFence;
  }
 }
 if(cod1NativeAnimEnabled && g_debugMove.integer>1 && (mutate==ActorGenericMutate||mutate==ActorScriptedMutate))
  compatReason=!old->used?"initial":gun?"mounted":old->detachedMG?"detached":old->tick!=now?"advance":
   !ActorOrdinaryClockOwner(old)?"specialized":"unindexed receipts";
 if(old->used&&(old->tick==now||(old->tick<now&&ActorFaceClockSelected(lease.actorIndex)))&&!gun&&!old->detachedMG&&ActorLookStateOnlyProposal(mutate,user)){if(!old->nodes||!old->notify||!old->names||old->notify->nameCount>C1GA_COUNT){if(error&&cap)snprintf(error,cap,"generic core line=%d",__LINE__);goto done;}stage=*old;lookState=1;}else if(old->used){if(!ActorGenericClone(&stage,old)){if(error&&cap)snprintf(error,cap,"generic core line=%d",__LINE__);goto done;}}
 else if(!ActorGenericFresh(&stage,&lease,runtime,catalog,now)){if(error&&cap)snprintf(error,cap,"generic core line=%d",__LINE__);goto done;}
 cod1GenericOperation.stage=stage.nodes;cod1GenericOperation.bytes=C1GA_COUNT*sizeof(*stage.nodes);cod1GenericOperation.notifyStage=stage.notify;cod1GenericOperation.notifyBytes=sizeof(*stage.notify);cod1GenericOperation.nameStage=stage.names;cod1GenericOperation.nameBytes=C1GA_COUNT*sizeof(*stage.names);if(lookState){cod1GenericOperation.proposalStage=&stage;cod1GenericOperation.proposalBytes=sizeof(stage);}
 if(stage.tick>now||stage.revision==UINT64_MAX||(now!=stage.tick&&ActorGenericNamedPending(&stage))){if(error&&cap)snprintf(error,cap,"generic core line=%d",__LINE__);goto done;}
 /* The native trigger/current VM phase precedes actor animation preparation.
  * Target/limits may update Look parameters there, leaving both clocks,
  * weights, phases and pending notifications with their selected phase owner.
  * All normal owner/current fences and the final face-owner check still run. */
 if(lookState&&stage.tick<now&&ActorFaceClockSelected(lease.actorIndex)){
  if(!ActorFaceFrameCanMutate(&stage,0,0)||!mutate(&stage,user))goto done;
  goto currentFence;
 }
 /* The current VM may issue a typed animation command before the selected actor
  * clock runs. Authorize its unpublished stage explicitly; do not copy old
  * phases, advance weights/cursors, or acquire the dedicated clock here. */
  /* The operation changes a private command stage, not elapsed clock time.
   * Authenticate the prior owner first and the prospective clock closure after
   * mutation, instead of guessing that closure from the old active methods. */
  lookNodes=ActorLookNodeCommandProposal(mutate,user);
  if(old->used&&stage.tick<now&&ActorFaceClockSelected(lease.actorIndex)&&!gun&&!stage.detachedMG&&
     (vmAnimationCommand||lookNodes)){
  if(!ActorPhaseCommandBegin(old,now,&phaseOwner))goto done;
  phaseCommand=1;cod1GenericOperation.proposalStage=&phaseOwner;cod1GenericOperation.proposalBytes=sizeof(phaseOwner);
  if(!ActorFaceFrameCanMutate(&stage,0,0)||!mutate(&stage,user)||
     !C1AGT14_Valid(cod1GenericDefinitions,stage.nodes,C1GA_COUNT)||
     !ActorGenericActiveAssets(&stage,0,0,map,NULL,epoch,NULL)||
     (vmAnimationCommand&&!ActorFaceFrameClosure(&stage))||
     (lookNodes&&!ActorLookCommandPreservesNamed(old,&stage)))goto done;
  goto currentFence;
 }
 /* The selected phase owner prepares this row exactly once before callbacks.
  * A lazy legacy command must not advance it or replace that original order. */
 if(ActorFaceClockSelected(lease.actorIndex)&&stage.tick!=now){if(error&&cap)snprintf(error,cap,"generic core line=%d",__LINE__);goto done;}
 if(!ActorFaceFrameCanMutate(&stage,faceRequested,0)){if(error&&cap)snprintf(error,cap,"generic core line=%d",__LINE__);goto done;}
 haveMG=gun ? TurretAnimationActorRead(gun,now,mgBefore,&selected)
            : ActorDismountTrees(&stage,map,now,mgBefore);
 gunClock=gun && haveMG==1;
 if(gun && !haveMG && stage.detachedMG)haveMG=ActorDismountTrees(&stage,map,now,mgBefore);
 if(haveMG<0){if(error&&cap)snprintf(error,cap,"generic core line=%d",__LINE__);goto done;}
 if(faceRequested&&haveMG){if(error&&cap)snprintf(error,cap,"generic core line=%d",__LINE__);goto done;}
 if(!ActorGenericDt(now-stage.tick,&dt)){if(error&&cap)snprintf(error,cap,"generic core line=%d",__LINE__);goto done;}
 /* Until real resources/clocks are attached, any active animated leaf is held.
  * Zero-frame Look leaves are admitted later through their actual C1AR bank. */
 for(i=1;i<C1GA_COUNT;i++)if(!cod1GenericDefinitions[i].children&&
    (stage.nodes[i].currentWeight||stage.nodes[i].goalWeight)&&now!=stage.tick){
   int mapped=0;for(t=0;t<2;t++)for(j=4;j<25;j++)if(i==map[t][j])mapped=1;
   if(!mapped||haveMG!=1){
    int clip=C1AL14_Index(cod1GenericNames[i].name),shuffle=ActorGenericShuffleIndex(cod1GenericNames[i].name);
    if(cod1GenericLookEpoch!=epoch){if(error&&cap)snprintf(error,cap,"generic core line=%d",__LINE__);goto done;}
    if(shuffle>=0){
     unsigned p;if(!C1AUT14_ValidShuffle(cod1GenericUnmountedBank.root[shuffle],cod1GenericUnmountedBank.body[shuffle])){if(error&&cap)snprintf(error,cap,"generic core line=%d",__LINE__);goto done;}
     /* This exact original branch has no sync ancestor. Never replace a
      * future sync-tree frequency contract with independent leaf clocks. */
     for(p=i;p;p=cod1GenericDefinitions[p].parent)if(cod1GenericDefinitions[p].flags&3){if(error&&cap)snprintf(error,cap,"generic core line=%d",__LINE__);goto done;}
    }else{
     if(clip<0||!C1AL14_Ready(&cod1GenericLookBank)||!C1AL14_Valid((unsigned)clip,cod1GenericLookBank.root[clip],cod1GenericLookBank.body[clip])){if(error&&cap)snprintf(error,cap,"generic core line=%d",__LINE__);goto done;}
     /* Genuine zero-interval, zero-note leaf: its phase cannot advance. */
     if(stage.nodes[i].phase||stage.nodes[i].oldPhase||stage.nodes[i].cycle||stage.nodes[i].oldCycle){if(error&&cap)snprintf(error,cap,"generic core line=%d",__LINE__);goto done;}
    }
   }
 }
 if(now!=stage.tick)for(i=0;i<C1GA_COUNT;i++){
  /* Native47B190+3D/+4A copies actualphase/cycle before server weight update. */
  stage.nodes[i].oldPhase=stage.nodes[i].phase;stage.nodes[i].oldCycle=stage.nodes[i].cycle;
  if(!C1ATL14_AdvanceWeight(stage.nodes+i,dt)){if(error&&cap)snprintf(error,cap,"generic core line=%d",__LINE__);goto done;}
 }
 if(now!=stage.tick)for(i=0;i<2;i++){
  unsigned ordinal=ActorGenericOrdinal(c1aut14Names[i]);float delta;const c1ar14Root_t *root=cod1GenericUnmountedBank.root[i];
  if(!ordinal){if(error&&cap)snprintf(error,cap,"generic core line=%d",__LINE__);goto done;}if(stage.nodes[ordinal].currentWeight||stage.nodes[ordinal].goalWeight){
   if(!C1AUT14_ValidShuffle(root,cod1GenericUnmountedBank.body[i])){if(error&&cap)snprintf(error,cap,"generic core line=%d",__LINE__);goto done;}
   if(stage.notify->flags[ordinal].token){if(!ActorGenericNamedAdvance(&stage,ordinal,root,dt,now)){if(error&&cap)snprintf(error,cap,"generic core line=%d",__LINE__);goto done;}}
   else if(!C1ATL14_AdvanceLeaf(stage.nodes+ordinal,root->intervals,root->fps,root->flags&1,root->noteCount,dt,&delta)){if(error&&cap)snprintf(error,cap,"generic core line=%d",__LINE__);goto done;}
  }
 }
 if(haveMG==1)for(t=0;t<2;t++)for(j=0;j<25;j++)stage.nodes[map[t][j]]=mgBefore[t].node[j];
 stage.tick=now;
 if(stage.detachedMG && haveMG==1)stage.mgTick=now;
 /* An existing same-tick actor with no MG projection has exactly the source
  * numeric state here. The command journal can borrow its persistent owner. */
 if(cod1NativeAnimEnabled && old->used && old->tick==now && !gun && !haveMG && !stage.detachedMG) {
  command.source=old;command.stage=&stage;cod1GenericOperation.command=cod1GenericOperation.commandGuard=&command;
 }
 mutationOk=mutate(&stage,user);
 cod1GenericOperation.command=NULL;
 if(!mutationOk||!C1AGT14_Valid(cod1GenericDefinitions,stage.nodes,C1GA_COUNT)){if(error&&cap)snprintf(error,cap,"generic core line=%d",__LINE__);goto done;}
 if(!ActorGenericActiveAssets(&stage,faceRequested,haveMG,map,mgBefore,epoch,NULL)){
  if(error&&cap)snprintf(error,cap,"generic active animation resource");goto done;
 }
currentFence:
 if(phaseCommand&&!ActorPhaseCommandCurrent(old,now,&phaseOwner))goto done;
 if(cod1GenericOperation.cancelled||epoch!=cod1GenericEpoch||!cod1EntityReady||level.spawning||level.restarted||
    current(ctx)!=1||memcmp(copy,borrowed,bytes)||memcmp(ref,&owner,sizeof(owner))||
    !ActorGoalLease(&owner,&after)||memcmp(&lease,&after,sizeof(lease))||
    !R242ExactATRBytesEqual(actorCopy,&cod1Actors[lease.actorIndex],sizeof(*actorCopy))||!R242ExactATRBytesEqual(entityCopy,&g_entities[owner.slot],sizeof(*entityCopy))||
    cod1GenericOperation.cancelled||old->revision!=revision){if(error&&cap)snprintf(error,cap,"generic core line=%d",__LINE__);goto done;}
 if(phaseCommand&&!ActorPhaseCommandCurrent(old,now,&phaseOwner))goto done;
 if(command.direct){
  if(!ActorFaceFrameCanMutate(old,faceRequested,0))goto done;
  for(t=0;t<2;t++)for(j=0;j<25;j++){
   unsigned n=map[t][j];const c1XAnimRow_t*row=C1XAnimRead(&command.tx,n);
   if(row&&memcmp(&row->server,old->nodes+n,sizeof(row->server)))goto done;
  }
  if(command.specialized)ok=ActorXAnimFinishSpecialized(&command,faceRequested,map);
  else if(ActorLocomotionCommandClosure(old,&command))ok=ActorXAnimPublishCommand(&command);
  if(ok&&g_debugMove.integer>1)G_Printf("[XAnim GSC] direct owner=%u tick=%d method=%u node=%u\n",owner.slot,now,((GscActorAnimationRequest*)user)->method,command.target);
  goto done;
 }
 if(haveMG==1){
  memcpy(mgAfter,mgBefore,sizeof(mgAfter));for(t=0;t<2;t++)for(j=0;j<25;j++)mgAfter[t].node[j]=stage.nodes[map[t][j]];
  if(gunClock && !TurretAnimationActorCommit(gun,now,mgBefore,mgAfter)){if(error&&cap)snprintf(error,cap,"generic core line=%d",__LINE__);goto done;}
 }else{
  const c1atl14Node_t fresh={0,0,0,0,0,1,0,0};
  for(t=0;t<2;t++)for(j=0;j<25;j++)if(memcmp(stage.nodes+map[t][j],old->used?old->nodes+map[t][j]:&fresh,sizeof(fresh))){if(error&&cap)snprintf(error,cap,"generic core line=%d",__LINE__);goto done;}
 }
 if(!ActorFaceFrameCanMutate(&stage,faceRequested,1)){if(error&&cap)snprintf(error,cap,"generic core line=%d",__LINE__);goto done;}
 if(!ActorXAnimCommitCommand(&command)){if(error&&cap)snprintf(error,cap,"generic command revision");goto done;}
 if(lookState){memcpy(old->lookCells,stage.lookCells,64);++old->revision;ok=1;}else{stage.revision++;ActorGenericFreeOwned(old);*old=stage;stage.nodes=NULL;stage.notify=NULL;stage.names=NULL;ok=1;}
 if(compatReason)G_Printf("[XAnim GSC] compatibility owner=%u tick=%d method=%u reason=%s\n",owner.slot,now,((GscActorAnimationRequest*)user)->method,compatReason);
done:cod1GenericOperation.command=cod1GenericOperation.commandGuard=NULL;C1XAnimDiscard(&command.tx);if(lookState){stage.nodes=NULL;stage.notify=NULL;stage.names=NULL;}ActorGenericFreeOwned(&stage);free(copy);free(actorCopy);free(entityCopy);cod1GenericOperation.stage=NULL;cod1GenericOperation.bytes=0;cod1GenericOperation.notifyStage=NULL;cod1GenericOperation.notifyBytes=0;cod1GenericOperation.nameStage=NULL;cod1GenericOperation.nameBytes=0;cod1GenericOperation.proposalStage=NULL;cod1GenericOperation.proposalBytes=0;cod1GenericOperation.busy=0;return ok;
}
static int ActorGenericTransaction(const GscEntityRef*ref,uint64_t runtime,uint64_t catalog,int now,
 const void*borrowed,size_t bytes,char*error,size_t cap,int(*current)(void*),void*ctx,
 int(*mutate)(C1GARecord*,void*),void*user){
 int owned,ok,kind=mutate==ActorGenericMutate?1:mutate==ActorFaceMutate?2:mutate==ActorScriptedMutate?3:0;
 owned=ActorControllerGenericSourceEnter(ref,runtime,catalog,now,borrowed,bytes,current,ctx,user,kind);
 if(owned<0){if(error&&cap)snprintf(error,cap,"source command entry");return 0;}if(!owned&&!ActorControllerForeignMutationAllowed()){if(error&&cap)snprintf(error,cap,"foreign mutation");return 0;}
 ok=ActorGenericTransactionCore(ref,runtime,catalog,now,borrowed,bytes,error,cap,
   owned?ActorControllerGenericSourceCurrent:current,owned?ActorControllerGenericSourceContext():ctx,mutate,user,user&&kind!=0);
 return ActorControllerGenericSourceFinish(owned,ok);
}
static int ActorGenericBinding(const GscAnimationLengthRequest *a,uint64_t runtime) {
 unsigned n=a->ordinal;
 if(!n)return a->runtime_identity==runtime&&memchr(a->tree,0,sizeof(a->tree))&&memchr(a->name,0,sizeof(a->name))&&!strcmp(a->tree,"generic_human")&&!strcmp(a->name,"root")&&a->flags==(GSC_ANIMATION_NODE_BRANCH|GSC_ANIMATION_NODE_IMPLICIT_ROOT)&&cod1GenericDefinitions&&cod1GenericDefinitions[0].children>0;
 return n&&n<C1GA_COUNT&&a->runtime_identity==runtime&&memchr(a->tree,0,sizeof(a->tree))&&
  memchr(a->name,0,sizeof(a->name))&&!strcmp(a->tree,"generic_human")&&
  !strcmp(a->name,cod1GenericNames[n].name)&&a->flags==cod1GenericNames[n].flags;
}
#include "g_cod1_actor_named_notify.inc"
/* ENGINE101 only writes below its exclusive stop ancestor. The ended
 * script's named idle face occupies a disjoint subtree on this same tree. */
static int ActorOwnedEyeResetBody(const C1GARecord*,unsigned*);
static int ActorSpeakingFaceLeaf(unsigned);
static int ActorIndependentIdleLook(const C1GARecord *stage,const GscActorAnimationRequest *q){
 unsigned i,target=q->animation[0].ordinal,stop=q->animation[1].ordinal;
 unsigned body=0;
 int look=C1AL14_Index(cod1GenericNames[target].name);
 if(!ActorScriptedClockSelected(stage->lease.actorIndex)||ActorGenericNamedPending(stage)||look<0)return 0;
 if(!cod1Actors[stage->lease.actorIndex].scriptedController.resumed4){
  /* The four Look eyes are independent leaves. The two sideways Look
   * selectors write below their exclusive stop. Neither may change an
   * ancestor clock or any named subtree belonging to the body or face. */
  if(q->method==GSC_ACTOR_ANIMATION_SET){
   float weight;memcpy(&weight,q->scalar_bits,sizeof(weight));
   if(look>=4||!(weight>=0 && weight<=1)||q->scalar_bits[1]!=0x3dcccccdu||
      q->scalar_bits[2]!=0x3f800000u)return 0;
  }else{
   unsigned p;
   if(q->method!=GSC_ACTOR_ANIMATION_KNOB_ALL||!ActorGenericBinding(q->animation+1,q->runtime_identity)||
      (strcmp(cod1GenericNames[stop].name,"look_left")&&strcmp(cod1GenericNames[stop].name,"look_right"))||
      !C1AGT14_Descendant(cod1GenericDefinitions,target,stop)||target==stop)return 0;
   for(p=target;;p=cod1GenericDefinitions[p].parent){
    if(cod1GenericDefinitions[p].flags&7)return 0;
    if(!p)break;
   }
  }
  if(!ActorRunnerFaceOwner(stage)&&!ActorOwnedEyeResetBody(stage,&body))return 0;
 }
 if(q->method==GSC_ACTOR_ANIMATION_SET){
  unsigned p;
  /* With every ancestor already weighted and unsynchronized, original 109
   * can touch only this Look leaf. Neither the named sibling nor its
   * inherited notification eligibility can change. */
  if(cod1GenericDefinitions[target].children)return 0;
  for(p=cod1GenericDefinitions[target].parent;;p=cod1GenericDefinitions[p].parent){
   if(!stage->nodes[p].goalWeight||(cod1GenericDefinitions[p].flags&7))return 0;
   if(!p)break;
  }
  stop=target;
 }else if(q->method!=GSC_ACTOR_ANIMATION_KNOB_ALL||!ActorGenericBinding(q->animation+1,q->runtime_identity)||!stop||
    (strcmp(cod1GenericNames[stop].name,"look_left")&&strcmp(cod1GenericNames[stop].name,"look_right")&&
     strcmp(cod1GenericNames[stop].name,"look_straight")))return 0;
 for(i=0;i<C1GA_COUNT;i++)if(stage->notify->flags[i].token){
    if((i!=body&&ActorFaceLeafIndex(i)<2&&!ActorSpeakingFaceLeaf(i)&&!(ActorRunnerFaceOwner(stage)&&ActorFaceLeafIndex(i)>=0))||stage->notify->flags[i].descendant||
       C1AGT14_Descendant(cod1GenericDefinitions,i,stop)||C1AGT14_Descendant(cod1GenericDefinitions,stop,i))return 0;
 }
 return 1;
}
static int MoodyStopped(const C1GARecord*);
/* ENGINE100/101 with preallocated nodes: knob commands clear sibling goals
 * and may copy a sync clock. An ancestor knob writes below its exclusive stop.
 * Named animation state outside those subtrees is independent. Validate every
 * named ancestor after the real operation; the surrounding transaction
 * discards the clone on any change.
 * No actor name, Training step, or animation-name exception is involved. */
static int ActorIndependentNamedKnob(C1GARecord *stage,const GscActorAnimationRequest *q){
 unsigned n=q->animation[0].ordinal,root,sync,i,p;float f[3];
 int all=q->method==GSC_ACTOR_ANIMATION_KNOB_ALL||q->method==GSC_ACTOR_ANIMATION_KNOB_ALL_RESTART;
 c1atl14Node_t *before;int ok=0;
 if((!all&&q->method!=GSC_ACTOR_ANIMATION_KNOB)||!n||n>=C1GA_COUNT||ActorGenericNamedPending(stage))return 0;
 if(all){if(!ActorGenericBinding(q->animation+1,q->runtime_identity))return 0;root=q->animation[1].ordinal;}
 else root=cod1GenericDefinitions[n].parent;
 sync=n;while(sync&&(!cod1GenericDefinitions[sync].children||!(cod1GenericDefinitions[sync].flags&4)))sync=cod1GenericDefinitions[sync].parent;
 for(i=0;i<C1GA_COUNT;i++)if(stage->notify->flags[i].token){
  if(C1AGT14_Descendant(cod1GenericDefinitions,i,root)||
     (sync&&C1AGT14_Descendant(cod1GenericDefinitions,i,sync)))return 0;
 }
 before=malloc(C1GA_COUNT*sizeof(*before));if(!before)return 0;
 memcpy(before,stage->nodes,C1GA_COUNT*sizeof(*before));memcpy(f,q->scalar_bits,12);
 if(all){if(!C1AKR14_Select(cod1GenericDefinitions,stage->nodes,C1GA_COUNT,n,root,f[0],f[1],f[2],q->method==GSC_ACTOR_ANIMATION_KNOB_ALL_RESTART))goto done;}
 else if(!C1AKA14_Select(cod1GenericDefinitions,stage->nodes,C1GA_COUNT,n,root,f[0],f[1],f[2],0))goto done;
 for(i=0;i<C1GA_COUNT;i++)if(stage->notify->flags[i].token){
  for(p=i;;p=cod1GenericDefinitions[p].parent){
   if(memcmp(before+p,stage->nodes+p,sizeof(*before)))goto done;
   if(!p)break;
  }
 }
 ok=1;
done:free(before);return ok;
}

/* ENGINE109 on preallocated nodes. A named animation does not lock a
 * disjoint branch: execute the original setter on the transaction clone and
 * require every named node and ancestor to remain byte-identical, except a
 * duration-only retime of the requested unnotified ancestor. This cannot
 * change its current/goal weight, rate, phase or cycles. The caller
 * still owns the real tree, resources, frame and source receipt. No actor-name
 * or script-phase exception is needed for an independent body/eye write. */
static int ActorIndependentNamedSet(C1GARecord *stage,const GscActorAnimationRequest *q){
 unsigned n=q->animation[0].ordinal,i,p;float f[3];c1atl14Node_t *before;int ok=0;
 if(q->method!=GSC_ACTOR_ANIMATION_SET||n>=C1GA_COUNT||!stage->notify||ActorGenericNamedPending(stage))return 0;
 before=malloc(C1GA_COUNT*sizeof(*before));if(!before)return 0;
 memcpy(before,stage->nodes,C1GA_COUNT*sizeof(*before));memcpy(f,q->scalar_bits,12);
 if(!C1AGT14_SetAnim(cod1GenericDefinitions,stage->nodes,C1GA_COUNT,n,f[0],f[1],f[2],0))goto done;
 for(i=0;i<C1GA_COUNT;i++)if(stage->notify->flags[i].token){
  for(p=i;;p=cod1GenericDefinitions[p].parent){
   if(memcmp(before+p,stage->nodes+p,sizeof(*before))){
    c1atl14Node_t retimed=before[p];
    if(p!=n||stage->notify->flags[n].token||!cod1GenericDefinitions[n].children)goto done;
    retimed.remaining=stage->nodes[p].remaining;
    if(memcmp(&retimed,stage->nodes+p,sizeof(retimed)))goto done;
   }
   if(!p)break;
  }
 }
 ok=1;
done:free(before);return ok;
}

static int ActorGenericMutate(C1GARecord *stage,void *user) {
 const GscActorAnimationRequest *q=user;float f[3];unsigned n=q->animation[0].ordinal;
 if(ActorLocomotionTarget(n)||((ActorAimTarget(n)||ActorAimFaceLeaf(n))&&ActorScriptedClockSelected(stage->lease.actorIndex)&&!cod1Actors[stage->lease.actorIndex].turretMount.mounted)||ActorGeneralClockActive(stage))return ActorLocomotionMutate(stage,q);
 if((q->method==GSC_ACTOR_ANIMATION_FLAGGED_ALL_RESTART||q->method==GSC_ACTOR_ANIMATION_FLAGGED_ALL))return ActorGenericNamedLeafStage(stage,user);
 if(!ActorGenericBinding(q->animation,q->runtime_identity)||q->notify[0])return 0;
 memcpy(f,q->scalar_bits,sizeof(f));
 if(q->method==GSC_ACTOR_ANIMATION_CLEAR){if(!C1AGT14_Clear(cod1GenericDefinitions,stage->nodes,C1GA_COUNT,n,f[0]))return 0;ActorGenericNamedCancelSubtree(stage,n);return 1;}
 if(cod1GenericOperation.command && cod1GenericOperation.command->specialized &&
    cod1GenericOperation.command->stage==stage && q->method==GSC_ACTOR_ANIMATION_SET)
  return ActorXAnimStageSpecializedSet(cod1GenericOperation.command,q);
 if(ActorGenericNamedActive(stage)&&q->method==GSC_ACTOR_ANIMATION_SET)return ActorIndependentNamedSet(stage,q);
 if(ActorGenericNamedActive(stage)&&!ActorIndependentIdleLook(stage,q)){
  G_Printf("[376 generic named] method=%u node=%u name=%s\n",q->method,n,cod1GenericNames[n].name);
  return (q->method==GSC_ACTOR_ANIMATION_KNOB||q->method==GSC_ACTOR_ANIMATION_KNOB_ALL||
    q->method==GSC_ACTOR_ANIMATION_KNOB_ALL_RESTART)?ActorIndependentNamedKnob(stage,q):0;
 }
 if(q->method==GSC_ACTOR_ANIMATION_SET)return C1AGT14_SetAnim(cod1GenericDefinitions,stage->nodes,C1GA_COUNT,n,f[0],f[1],f[2],0);
 if(q->method==GSC_ACTOR_ANIMATION_KNOB && n)
  return C1AKA14_Select(cod1GenericDefinitions,stage->nodes,C1GA_COUNT,n,cod1GenericDefinitions[n].parent,f[0],f[1],f[2],0);
 if((q->method==GSC_ACTOR_ANIMATION_KNOB_ALL||q->method==GSC_ACTOR_ANIMATION_KNOB_ALL_RESTART)&&ActorGenericBinding(q->animation+1,q->runtime_identity))
  return C1AKR14_Select(cod1GenericDefinitions,stage->nodes,C1GA_COUNT,n,q->animation[1].ordinal,f[0],f[1],f[2],q->method==GSC_ACTOR_ANIMATION_KNOB_ALL_RESTART);
 return 0;
}
extern int MapCommandSessionTake(const GscActorAnimationRequest*,int(*)(void*),void*);
extern int R243CommandSessionTake(const GscActorAnimationRequest*,int(*)(void*),void*);
static int ActorGenericInvoke(void *unused,const GscActorAnimationRequest *input,char *error,size_t cap,int (*current)(void*),void *ctx) {
 GscActorAnimationRequest q;(void)unused;
 if(!input||!ActorGoalBuffers(input,sizeof(*input),NULL,0,error,cap)||ActorGenericPrivate(input,sizeof(*input)))return 0;
 q=*input;
 if(q.method==GSC_ACTOR_INTERRUPT_POINT){
  cod1ActorLease_t lease;cod1ActorRecord_t *actor;int row,top;
  if(!current || q.now_ms!=level.time || current(ctx)!=1 || memcmp(&q,input,sizeof(q)) ||
     !ActorGoalLease(&q.entity,&lease))return 0;
  actor=cod1Actors+lease.actorIndex;top=actor->turretMount.currentTop;
  if(top<0 || top>=COD1_CRITICAL_STACK_CAPACITY || top!=actor->critical.top)return 0;
  row=actor->turretMount.currentStack[top];
  if(row!=actor->critical.stack[top] || row<1 || row>11 || row==2){
   if(error&&cap)snprintf(error,cap,"interruptPoint state row %d outside generic callback",row);
   return 0;
  }
  G_DPrintf("^3WARNING: Actor_Generic_InterruptPoint was called... is this intended?\n");
  return 1;
 }
 if(q.precision_bits!=53||q.rounding||
   (q.method!=GSC_ACTOR_ANIMATION_KNOB_ALL_RESTART&&q.method!=GSC_ACTOR_ANIMATION_KNOB&&q.method!=GSC_ACTOR_ANIMATION_CLEAR&&q.method!=GSC_ACTOR_ANIMATION_SET&&q.method!=GSC_ACTOR_ANIMATION_KNOB_ALL&&q.method!=GSC_ACTOR_ANIMATION_FLAGGED_ALL_RESTART&&q.method!=GSC_ACTOR_ANIMATION_FLAGGED_ALL&&q.method!=GSC_ACTOR_ANIMATION_FLAGGED_KNOB&&q.method!=GSC_ACTOR_ANIMATION_FLAGGED_RESTART))return 0;
 if(q.method==GSC_ACTOR_ANIMATION_FLAGGED_ALL&&!R243CommandSessionTake(input,current,ctx)&&!MapCommandSessionTake(input,current,ctx))return 0;
 return ActorGenericTransaction(&input->entity,q.runtime_identity,q.catalog_identity,q.now_ms,input,sizeof(*input),error,cap,current,ctx,ActorGenericMutate,&q);
}
extern int MapSessionValidationCaller(int(*)(void*));
typedef struct C1ActorMapCommand C1ActorMapCommand;
static int ActorMapReceiverValidate(const GscEntityRef*,uint64_t,int,int(*)(void*),void*,const GscActorAnimationRequest*,C1ActorMapCommand*);
static int ActorGenericValidate(void *unused,const GscEntityRef *input,uint64_t runtime,int now,char *error,size_t cap,int (*current)(void*),void *ctx) {
 GscEntityRef owner;cod1ActorLease_t lease,after;int ok=0;(void)unused;
 /* The full input is already covered by ActorGoalBuffers through
  * TurretStoragePrivate and ActorGenericPrivate, before any callback. */
 if(!input||!runtime||now!=level.time||!current||cod1GenericOperation.busy||
    !ActorGoalBuffers(input,sizeof(*input),NULL,0,error,cap))return 0;
 if(MapSessionValidationCaller(current))return cod1GenericMapOwner.program&&ActorMapReceiverValidate(input,runtime,now,current,ctx,NULL,NULL);
 if(!ActorGenericBuild())return 0;
 owner=*input;cod1GenericOperation.busy=1;cod1GenericOperation.cancelled=0;
 if(ActorGoalLease(&owner,&lease)&&current(ctx)==1&&!memcmp(input,&owner,sizeof(owner))&&
    !cod1GenericOperation.cancelled&&cod1GenericEpoch==cod1EntityEpoch&&ActorGoalLease(&owner,&after)&&!memcmp(&lease,&after,sizeof(lease)))ok=1;
 cod1GenericOperation.busy=0;return ok;
}
const GscActorAnimationHost *G_Cod1ActorGenericAnimationHost(void) {
 static const GscActorAnimationHost host={NULL,ActorGenericValidate,ActorGenericInvoke};return &host;
}
/* Pure final half of the existing turret transaction. It runs AFTER that
 * owner's last external fence; neither owner may call out after this commit.
 * Legacy independently selected MG-only mechanisms have no generic record. */
static int ActorGenericTurretCommit(const GscTurretAnimationRequest *q,const C1TARecord *next) {
 C1GARecord *old,stage;unsigned map[2][25],i,t,j;float f[3],dt;int ok=0;
 if(!q||!next||!next->used||next->lease.actorIndex>=COD1_ACTOR_CAPACITY)return 0;
 old=cod1GenericActors+next->lease.actorIndex;
 if(!old->used)return 1;
 if(q->method!=GSC_ANIMATION_SET_KNOB_RESTART||!ActorRefEqual(&q->entity,&next->actor))return 1;
 if(ActorGenericNamedActive(old))return 0;
 if(cod1GenericOperation.busy||old->runtime!=q->animation.runtime_identity||old->catalog!=q->catalog_identity||
    old->revision==UINT64_MAX||old->tick>q->now_ms||q->now_ms!=level.time||
    cod1GenericEpoch!=cod1EntityEpoch||memcmp(&old->lease,&next->lease,sizeof(old->lease))||
    !ActorGenericBinding(&q->animation,old->runtime)||!ActorGenericMGMap(map))return 0;
 if(!ActorGenericClone(&stage,old))return 0;
 if(!ActorGenericDt(q->now_ms-old->tick,&dt))goto done;
 for(i=0;i<C1GA_COUNT;i++)if(!C1ATL14_AdvanceWeight(stage.nodes+i,dt))goto done;
 memcpy(f,&q->weight_bits,4);memcpy(f+1,&q->blend_bits,4);memcpy(f+2,&q->rate_bits,4);
 if(!C1AGT14_SetAnim(cod1GenericDefinitions,stage.nodes,C1GA_COUNT,q->animation.ordinal,f[0],f[1],f[2],1))goto done;
 for(t=0;t<2;t++)for(j=0;j<25;j++)stage.nodes[map[t][j]]=next->actorTree[t].node[j];
 if(!C1AGT14_Valid(cod1GenericDefinitions,stage.nodes,C1GA_COUNT))goto done;
 stage.tick=q->now_ms;stage.revision++;ActorGenericFreeOwned(old);*old=stage;stage.nodes=NULL;stage.notify=NULL;stage.names=NULL;ok=1;
done:ActorGenericFreeOwned(&stage);return ok;
}
int G_Cod1ActorGenericPresent(const GscEntityRef *ref) {
 cod1ActorLease_t lease;C1GARecord *row;
 if(!ref||!ActorGoalLease(ref,&lease))return -1;row=cod1GenericActors+lease.actorIndex;
 if(!row->used)return 0;
 return cod1GenericEpoch==cod1EntityEpoch&&!memcmp(&row->lease,&lease,sizeof(lease))?1:-1;
}
/* A callback may retire the actor and recycle its backing block. Compare the
 * captured header before following the current owner's notification pointer. */
static int ActorGenericReadOwnerCurrent(const C1GARecord *live,const C1GARecord *header,uint64_t identity){
 if(memcmp(live,header,sizeof(*live)))return 0;
 if(!live->used)return !identity&&!live->nodes;
 return live->nodes&&live->notify&&identity&&live->notify->ownerIdentity==identity;
}
static const c1al14Bank_t *ActorGenericLookBankView(const GscEntityRef *ref,int now) {
 if(now!=level.time||G_Cod1ActorGenericPresent(ref)!=1||cod1GenericLookEpoch!=cod1EntityEpoch||!C1AL14_Ready(&cod1GenericLookBank))return NULL;
 return &cod1GenericLookBank;
}
/* Keep the count as well as membership. A mounted tree can override a leaf
 * twice, and an active leaf outside the published projection must refuse the
 * sample even when the caller only requested weights. */
typedef struct {
 uint32_t leaves[(C1GA_COUNT+31)/32];
 unsigned count;
} C1ActorSampleCoverage;

static void ActorSampleSetLeaf(C1ActorSampleCoverage *coverage,unsigned ordinal,int active){
 uint32_t bit=(uint32_t)1<<(ordinal%32);
 uint32_t *word=coverage->leaves+ordinal/32;
 if(active && !(*word&bit)){*word|=bit;++coverage->count;}
 else if(!active && (*word&bit)){*word&=~bit;--coverage->count;}
}

/* Source ordinals of the wire projection are in ascending order. */
static int ActorSampleColumn(unsigned ordinal){
 unsigned low=0,high=C1ALT14_NODES;
 while(low<high){
  unsigned middle=low+(high-low)/2;
  if(c1alt14Definitions[middle].ordinal<ordinal)low=middle+1;
  else high=middle;
 }
 return low<C1ALT14_NODES&&c1alt14Definitions[low].ordinal==ordinal?(int)low:-1;
}

static int ActorSampleGenericWeights(const C1GARecord *saved,const C1ActorXAnimView *view,
 float dt,float values[C1ALT14_NODES],C1ActorSampleCoverage *coverage){
 unsigned i,sample=0;
 if(view){
  /* Import certified every dormant clock. Only a materialized leaf can
   * contribute an unrepresentable weight at the requested time. The fixed
   * output columns retain the old signed zero even for an absent row. */
  for(i=0;i<C1ALT14_NODES;i++){
   unsigned ordinal=c1alt14Definitions[i].ordinal;
   const c1XAnimRow_t *row;
   c1atl14Node_t node;
   if(ordinal>=C1GA_COUNT)return 0;
   row=ActorXAnimViewRow(view,ordinal);
   node=row?row->server:saved->nodes[ordinal];
   if(!C1ATL14_AdvanceWeight(&node,dt))return 0;
   values[i]=node.currentWeight;
  }
  for(i=ActorXAnimNextWeightedLeaf(saved,view,C1XANIM_NONE);i<C1GA_COUNT;i=ActorXAnimNextWeightedLeaf(saved,view,i)){
   int column=ActorSampleColumn(i);
   c1atl14Node_t node;
   if(column>=0 && c1alt14Definitions[column].leaf>=0)continue;
   node=ActorXAnimViewRow(view,i)->server;
   if(!node.goalWeight && !C1ATL14_AdvanceWeight(&node,dt))return 0;
   ActorSampleSetLeaf(coverage,i,node.currentWeight||node.goalWeight);
  }
  return 1;
 }
 for(i=0;i<C1GA_COUNT;i++){
  c1atl14Node_t node=saved->nodes[i];
  if(!C1ATL14_AdvanceWeight(&node,dt))return 0;
  if(!cod1GenericDefinitions[i].children && (node.currentWeight||node.goalWeight))
   ActorSampleSetLeaf(coverage,i,1);
  if(sample<C1ALT14_NODES&&c1alt14Definitions[sample].ordinal==i)values[sample++]=node.currentWeight;
 }
 return sample==C1ALT14_NODES;
}
/* Read-only current pose sample. It must not increment the generic revision:
 * Look's eye query uses this very pose before its next state transaction. */
int G_Cod1ActorGenericSample(const GscEntityRef *input,int now,float output[98],int (*current)(void*),void *ctx) {
 C1GARecord saved;GscEntityRef owner;cod1ActorLease_t lease,after;
 C1ActorSampleCoverage coverage={0};C1ActorXAnimView view;float values[C1ALT14_NODES],dt;C1TRecord *gun=NULL;c1att14Tree_t mg[2];
 cod1ActorRecord_t *actorCopy=NULL;gentity_t *entityCopy=NULL;
 unsigned i,t,j,map[2][25];uint64_t epoch;int selected=-1,have=0,ok=0;
 if(!input||!output||!current||now!=level.time||cod1GenericOperation.busy||
    !ActorGoalBuffers(input,sizeof(*input),output,sizeof(values),NULL,0)||ActorGenericPrivate(input,sizeof(*input))||ActorGenericPrivate(output,sizeof(values)))return 0;
 owner=*input;epoch=cod1EntityEpoch;cod1GenericOperation.busy=1;cod1GenericOperation.cancelled=0;
 if(!ActorGoalLease(&owner,&lease)||G_Cod1ActorGenericPresent(&owner)!=1)goto done;
 saved=cod1GenericActors[lease.actorIndex];if(saved.tick>now||!ActorGenericMGMap(map))goto done;
 actorCopy=malloc(sizeof(*actorCopy));entityCopy=malloc(sizeof(*entityCopy));if(!actorCopy||!entityCopy)goto done;
 memcpy(actorCopy,&cod1Actors[lease.actorIndex],sizeof(*actorCopy));memcpy(entityCopy,&g_entities[owner.slot],sizeof(*entityCopy));
 if(current(ctx)!=1||cod1GenericOperation.cancelled||epoch!=cod1EntityEpoch||memcmp(input,&owner,sizeof(owner))||
    memcmp(&saved,cod1GenericActors+lease.actorIndex,sizeof(saved))||memcmp(actorCopy,&cod1Actors[lease.actorIndex],sizeof(*actorCopy))||memcmp(entityCopy,&g_entities[owner.slot],sizeof(*entityCopy)))goto done;
 if(!ActorGenericDt(now-saved.tick,&dt))goto done;
 /* Validate input clocks before the turret read, which can commit its own
  * sample. The native view is borrowed only inside this synchronous section. */
 if(!ActorSampleGenericWeights(&saved,ActorXAnimClosureView(cod1GenericActors+lease.actorIndex,NULL,&view)?&view:NULL,
    dt,values,&coverage))goto done;
 for(i=0;i<C1T_CAPACITY;i++)if(cod1Turrets[i].used&&ActorRefEqual(&cod1Turrets[i].actor,&owner)){if(gun)goto done;gun=cod1Turrets+i;}
 have=gun ? TurretAnimationActorRead(gun,now,mg,&selected)
          : ActorDismountTrees(&saved,map,now,mg);
 if(gun && !have && saved.detachedMG)have=ActorDismountTrees(&saved,map,now,mg);
 if(have<0)goto done;
 if(have==1)for(t=0;t<2;t++)for(j=0;j<25;j++){
  unsigned ordinal=map[t][j];int column=ActorSampleColumn(ordinal);const c1atl14Node_t *node=&mg[t].node[j];
  ActorSampleSetLeaf(&coverage,ordinal,!cod1GenericDefinitions[ordinal].children&&(node->currentWeight||node->goalWeight));
  if(column>=0)values[column]=node->currentWeight;
 }
 for(i=0;i<C1ALT14_NODES;i++){
  unsigned ordinal=c1alt14Definitions[i].ordinal;
  if(ordinal>=C1GA_COUNT||(i&&strcmp(c1alt14NodeNames[i],cod1GenericNames[ordinal].name)))goto done;
  if(c1alt14Definitions[i].leaf>=0)ActorSampleSetLeaf(&coverage,ordinal,0);
 }
 if(coverage.count)goto done;
 if(current(ctx)!=1||cod1GenericOperation.cancelled||epoch!=cod1EntityEpoch||memcmp(input,&owner,sizeof(owner))||
    memcmp(&saved,cod1GenericActors+lease.actorIndex,sizeof(saved))||!ActorGoalLease(&owner,&after)||memcmp(&lease,&after,sizeof(lease))||
    memcmp(actorCopy,&cod1Actors[lease.actorIndex],sizeof(*actorCopy))||memcmp(entityCopy,&g_entities[owner.slot],sizeof(*entityCopy)))goto done;
 memcpy(output,values,sizeof(values));ok=1;
done:free(actorCopy);free(entityCopy);cod1GenericOperation.stage=NULL;cod1GenericOperation.bytes=0;cod1GenericOperation.notifyStage=NULL;cod1GenericOperation.notifyBytes=0;cod1GenericOperation.nameStage=NULL;cod1GenericOperation.nameBytes=0;cod1GenericOperation.busy=0;return ok;
}
/* Read only the actual already advanced unmounted tree. A future walk entry
 * must select and clock its genuine clips before this view can publish them. */
int G_Cod1ActorUnmountedSample(const GscEntityRef *input,int now,float output[98],float phases[2][21],int (*current)(void*),void *ctx){
 GscEntityRef owner;cod1ActorLease_t lease,after;C1GARecord saved;
 cod1ActorRecord_t *actorCopy=NULL;gentity_t *entityCopy=NULL;
 float values[98]={0},times[2][21]={{0}};c1ast14Node_t checked[50];uint64_t epoch;unsigned i,j;int ok=0;
 if(!input||!output||!phases||!current||now!=level.time||cod1GenericOperation.busy||
    !ActorGoalBuffers(input,sizeof(*input),output,sizeof(values),NULL,0)||!ActorGoalBuffers(input,sizeof(*input),phases,sizeof(times),NULL,0)||
    ActorOverlap(output,sizeof(values),phases,sizeof(times))||ActorGenericPrivate(input,sizeof(*input))||ActorGenericPrivate(output,sizeof(values))||ActorGenericPrivate(phases,sizeof(times)))return 0;
 owner=*input;epoch=cod1EntityEpoch;cod1GenericOperation.busy=1;cod1GenericOperation.cancelled=0;
 if(!ActorGoalLease(&owner,&lease)||G_Cod1ActorGenericPresent(&owner)!=1||cod1Actors[lease.actorIndex].turretMount.mounted||cod1GenericLookEpoch!=epoch||!C1AUT14_Ready(&cod1GenericUnmountedBank))goto done;
 saved=cod1GenericActors[lease.actorIndex];if(saved.tick!=now)goto done;
 actorCopy=malloc(sizeof(*actorCopy));entityCopy=malloc(sizeof(*entityCopy));if(!actorCopy||!entityCopy)goto done;
 memcpy(actorCopy,cod1Actors+lease.actorIndex,sizeof(*actorCopy));memcpy(entityCopy,g_entities+owner.slot,sizeof(*entityCopy));
 if(current(ctx)!=1||now!=level.time||epoch!=cod1EntityEpoch||cod1GenericOperation.cancelled||memcmp(input,&owner,sizeof(owner))||
    memcmp(&saved,cod1GenericActors+lease.actorIndex,sizeof(saved))||memcmp(actorCopy,cod1Actors+lease.actorIndex,sizeof(*actorCopy))||memcmp(entityCopy,g_entities+owner.slot,sizeof(*entityCopy)))goto done;
 if(saved.detachedMG){
  if(!ActorDismountSample(&saved,values,times))goto done;
 }else{
 C1ActorXAnimView v;const C1ActorXAnimView *view=ActorXAnimClosureView(cod1GenericActors+lease.actorIndex,NULL,&v)?&v:NULL;
 for(i=ActorXAnimNextWeightedLeaf(&saved,view,C1XANIM_NONE);i<C1GA_COUNT;i=ActorXAnimNextWeightedLeaf(&saved,view,i)){
  int covered=0;for(j=0;j<C1AUT14_NODES;j++)if(c1aut14Definitions[j].ordinal==i&&c1aut14Definitions[j].leaf>=0)covered=1;if(!covered)goto done;
 }
 for(i=0;i<C1AUT14_NODES;i++){
  const c1aut14Definition_t *d=c1aut14Definitions+i;
  if(d->ordinal>=C1GA_COUNT||(d->leaf>=0&&strcmp(c1aut14Names[d->leaf],cod1GenericNames[d->ordinal].name))||
     (i&&cod1GenericDefinitions[d->ordinal].parent!=c1aut14Definitions[d->parent].ordinal))goto done;
  values[i]=saved.nodes[d->ordinal].currentWeight;if(d->leaf>=0&&d->leaf<2)times[0][d->leaf]=saved.nodes[d->ordinal].phase;
 }
 if(!C1AUT14_Nodes(values,times,checked))goto done;
 }
 if(current(ctx)!=1||now!=level.time||epoch!=cod1EntityEpoch||cod1GenericOperation.cancelled||memcmp(input,&owner,sizeof(owner))||
    memcmp(&saved,cod1GenericActors+lease.actorIndex,sizeof(saved))||!ActorGoalLease(&owner,&after)||memcmp(&lease,&after,sizeof(lease))||
    memcmp(actorCopy,cod1Actors+lease.actorIndex,sizeof(*actorCopy))||memcmp(entityCopy,g_entities+owner.slot,sizeof(*entityCopy))||
    cod1GenericLookEpoch!=epoch||!C1AUT14_Ready(&cod1GenericUnmountedBank))goto done;
 memcpy(output,values,sizeof(values));memcpy(phases,times,sizeof(times));ok=1;
done:free(actorCopy);free(entityCopy);cod1GenericOperation.stage=NULL;cod1GenericOperation.bytes=0;cod1GenericOperation.notifyStage=NULL;cod1GenericOperation.notifyBytes=0;cod1GenericOperation.nameStage=NULL;cod1GenericOperation.nameBytes=0;cod1GenericOperation.busy=0;return ok;
}
static int ActorGenericNoChange(C1GARecord *record,void *unused){(void)record;(void)unused;return 1;}
/* ENGINE112 reads the interval of the already advanced authoritative tree.
 * The caller must provide the original script lifecycle's +268 byte. This
 * query neither selects that policy nor advances clocks a second time. */
static int ActorGenericRootMGCurrent(const GscEntityRef *owner,int index,const C1TRecord *gun,const C1TARecord *animation,int now){
 unsigned i;int found=-1;if(now!=level.time||cod1TurretAnimationOperation.busy)return 0;
 for(i=0;i<C1T_CAPACITY;i++)if(cod1Turrets[i].used&&ActorRefEqual(&cod1Turrets[i].actor,owner)){if(found>=0)return 0;found=(int)i;}
 if(found!=index)return 0;if(index<0)return 1;
 return !memcmp(cod1Turrets+index,gun,sizeof(*gun))&&!memcmp(cod1TurretAnimations+index,animation,sizeof(*animation))&&
  (!animation->used||(TurretAnimationLive(animation,cod1Turrets+index,now)&&animation->actorTree[0].sampleTick==now&&animation->actorTree[1].sampleTick==now));
}
int G_Cod1ActorRootInterval(const GscEntityRef *input,int now,int goalByte,c1ari14Result_t *output,int (*current)(void*),void *ctx){
 GscEntityRef owner;cod1ActorLease_t lease,after;C1GARecord saved;
 cod1ActorRecord_t *actorCopy=NULL;gentity_t *entityCopy=NULL;
 unsigned char mgIndex[C1GA_COUNT]={0};c1ari14Node_t nodes[C1ALT14_NODES];
 const c1ar14Root_t *bank[C1ALT14_LEAVES];c1ari14Result_t value;
 C1TRecord gunSaved;C1TARecord mgSaved;unsigned map[2][25],t;int gunIndex=-1;
 uint64_t epoch;unsigned i,j,count,leaves;int unmounted,ok=0;
 if(!input||!output||!current||now!=level.time||(goalByte!=0&&goalByte!=1)||cod1GenericOperation.busy||
    !ActorGoalBuffers(input,sizeof(*input),output,sizeof(*output),NULL,0)||ActorGenericPrivate(input,sizeof(*input))||ActorGenericPrivate(output,sizeof(*output)))return 0;
 owner=*input;epoch=cod1EntityEpoch;cod1GenericOperation.busy=1;cod1GenericOperation.cancelled=0;
 if(!ActorGoalLease(&owner,&lease)||G_Cod1ActorGenericPresent(&owner)!=1)goto done;
 saved=cod1GenericActors[lease.actorIndex];if(saved.tick!=now||!ActorGenericMGMap(map)||!TurretAnimationBanks()||cod1GenericLookEpoch!=epoch||!C1AL14_Ready(&cod1GenericLookBank))goto done;
 memset(&gunSaved,0,sizeof(gunSaved));memset(&mgSaved,0,sizeof(mgSaved));
 for(i=0;i<C1T_CAPACITY;i++)if(cod1Turrets[i].used&&ActorRefEqual(&cod1Turrets[i].actor,&owner)){if(gunIndex>=0)goto done;gunIndex=(int)i;}
 if(gunIndex>=0){gunSaved=cod1Turrets[gunIndex];mgSaved=cod1TurretAnimations[gunIndex];}
 if(!ActorGenericRootMGCurrent(&owner,gunIndex,&gunSaved,&mgSaved,now))goto done;
 actorCopy=malloc(sizeof(*actorCopy));entityCopy=malloc(sizeof(*entityCopy));
 if(!actorCopy||!entityCopy)goto done;
 memcpy(actorCopy,cod1Actors+lease.actorIndex,sizeof(*actorCopy));memcpy(entityCopy,g_entities+owner.slot,sizeof(*entityCopy));
 unmounted=!actorCopy->turretMount.mounted && !saved.detachedMG;count=unmounted?C1AUT14_NODES:C1ALT14_NODES;leaves=unmounted?C1AUT14_LEAVES:C1ALT14_LEAVES;
 if(current(ctx)!=1||now!=level.time||cod1GenericOperation.cancelled||epoch!=cod1EntityEpoch||memcmp(input,&owner,sizeof(owner))||!ActorGenericRootMGCurrent(&owner,gunIndex,&gunSaved,&mgSaved,now)||
    memcmp(&saved,cod1GenericActors+lease.actorIndex,sizeof(saved))||memcmp(actorCopy,cod1Actors+lease.actorIndex,sizeof(*actorCopy))||memcmp(entityCopy,g_entities+owner.slot,sizeof(*entityCopy)))goto done;
 C1ActorXAnimView v;const C1ActorXAnimView *view=ActorXAnimClosureView(cod1GenericActors+lease.actorIndex,NULL,&v)?&v:NULL;
 for(i=ActorXAnimNextWeightedLeaf(&saved,view,C1XANIM_NONE);i<C1GA_COUNT;i=ActorXAnimNextWeightedLeaf(&saved,view,i)){
  int covered=0;for(j=0;j<count;j++)if(unmounted?(c1aut14Definitions[j].ordinal==i&&c1aut14Definitions[j].leaf>=0):(c1alt14Definitions[j].ordinal==i&&c1alt14Definitions[j].leaf>=0))covered=1;if(!covered)goto done;
 }
 /* Copy an already advanced live MG owner, never ActorRead (which advances).
  * Same-tick mount selection may legitimately be newer than the generic copy. */
 if(gunIndex>=0)for(t=0;t<2;t++)for(j=0;j<25;j++){
  if(mgSaved.used&&mgSaved.selected>=0)mgIndex[map[t][j]]=(unsigned char)(1+t*25+j);
  else if(!saved.detachedMG && (saved.nodes[map[t][j]].currentWeight||saved.nodes[map[t][j]].goalWeight))goto done;
 }
 for(i=0;i<count;i++){
  const c1alt14Definition_t *d=c1alt14Definitions+i;const c1atl14Node_t *n;
  unsigned ordinal=unmounted?c1aut14Definitions[i].ordinal:d->ordinal;int parent=unmounted?c1aut14Definitions[i].parent:d->parent,leaf=unmounted?c1aut14Definitions[i].leaf:d->leaf;
  if(ordinal>=C1GA_COUNT||(!unmounted&&i&&strcmp(c1alt14NodeNames[i],cod1GenericNames[ordinal].name))||
     (unmounted&&leaf>=0&&strcmp(c1aut14Names[leaf],cod1GenericNames[ordinal].name)))goto done;
  if(mgIndex[ordinal]){
   unsigned cell=mgIndex[ordinal]-1;n=&mgSaved.actorTree[cell/25].node[cell%25];
  }else n=&saved.nodes[ordinal];
  nodes[i].ordinal=ordinal;nodes[i].parent=parent;nodes[i].leaf=leaf;
  nodes[i].currentWeight=n->currentWeight;nodes[i].goalWeight=n->goalWeight;nodes[i].oldPhase=n->oldPhase;nodes[i].phase=n->phase;
 }
 for(i=0;i<leaves;i++){
  const c1alt14Leaf_t *l=c1alt14Leaves+i;
  if(unmounted){bank[i]=i<2?cod1GenericUnmountedBank.root[i]:cod1GenericLookBank.root[i-2];continue;}
  /* Definitions use native runtime order, as TurretAnimationFresh's bank.
   * The immutable asset cache is loaded in the opposite yaw/height order. */
  if(l->mgGroup>=0){if(l->mgGroup>1||l->mgIndex<0||l->mgIndex>20)goto done;bank[i]=cod1TurretRoots[l->mgGroup][20-l->mgIndex];}
  else{if(l->lookIndex<0||l->lookIndex>=C1AL14_COUNT)goto done;bank[i]=cod1GenericLookBank.root[l->lookIndex];}
 }
 if(!C1ARI14_Interval(bank,leaves,nodes,count,goalByte,&value))goto done;
 if(current(ctx)!=1||now!=level.time||cod1GenericOperation.cancelled||epoch!=cod1EntityEpoch||memcmp(input,&owner,sizeof(owner))||!ActorGenericRootMGCurrent(&owner,gunIndex,&gunSaved,&mgSaved,now)||
    memcmp(&saved,cod1GenericActors+lease.actorIndex,sizeof(saved))||!ActorGoalLease(&owner,&after)||memcmp(&lease,&after,sizeof(lease))||
    memcmp(actorCopy,cod1Actors+lease.actorIndex,sizeof(*actorCopy))||memcmp(entityCopy,g_entities+owner.slot,sizeof(*entityCopy))||
    !TurretAnimationBanks()||cod1GenericLookEpoch!=epoch||!C1AL14_Ready(&cod1GenericLookBank))goto done;
 memcpy(output,&value,sizeof(value));ok=1;
done:free(actorCopy);free(entityCopy);cod1GenericOperation.stage=NULL;cod1GenericOperation.bytes=0;cod1GenericOperation.notifyStage=NULL;cod1GenericOperation.notifyBytes=0;cod1GenericOperation.nameStage=NULL;cod1GenericOperation.nameBytes=0;cod1GenericOperation.busy=0;return ok;
}
int G_Cod1ActorGenericFrame(const GscEntityRef *ref,int now,int (*current)(void*),void *ctx){
 cod1ActorLease_t lease;C1GARecord *row;int present;
 if(!ref||!current||now!=level.time||!ActorGoalBuffers(ref,sizeof(*ref),NULL,0,NULL,0)||ActorGenericPrivate(ref,sizeof(*ref))||!ActorGoalLease(ref,&lease))return 0;
 present=G_Cod1ActorGenericPresent(ref);if(present<0)return 0;if(!present)return current(ctx)==1;
 if(ActorFaceClockSelected(lease.actorIndex))return 0;
 row=cod1GenericActors+lease.actorIndex;
 return ActorGenericTransaction(ref,row->runtime,row->catalog,now,ref,sizeof(*ref),NULL,0,current,ctx,ActorGenericNoChange,NULL);
}

/* R233 original GetAnimLength metadata. No allocation, file IO, tree mutation,
 * fallback duration, notify, or lazy clip loading occurs in this provider. */
static int ActorLoadedLengthScope(uint64_t epoch,uint64_t receipt) {
 return epoch&&receipt&&epoch==cod1EntityEpoch&&epoch==cod1GenericEpoch&&
  receipt==cod1GenericReceipt&&receipt==cod1TurretAnimationReceipt&&
  cod1EntityReady&&!level.spawning&&!level.restarted&&
  !cod1GenericOperation.busy&&!cod1TurretAnimationOperation.busy&&TurretAnimationBanks();
}
static int ActorLoadedLengthMetadata(const GscAnimationLengthRequest *q,GscAnimationLengthReply *out) {
 const c1ar14Root_t *root=NULL;const c1ab14Clip_t *body=NULL;
 static const char *const role[2]={"aim","fire"};
 static const char *const height[3]={"15down","level","15up"};
 static const char *const yaw[7]={"45left","30left","15left","forward","15right","30right","45right"};
 int i,j,k,index;char name[128];
 if(!q->runtime_identity||!ActorGenericBinding(q,q->runtime_identity)||
    !q->ordinal||(q->flags&GSC_ANIMATION_NODE_BRANCH))return 0;
 index=C1AL14_Index(q->name);
 if(index>=0){if(cod1GenericLookEpoch!=cod1EntityEpoch||!C1AL14_Valid((unsigned)index,cod1GenericLookBank.root[index],cod1GenericLookBank.body[index]))return 0;
  root=cod1GenericLookBank.root[index];body=cod1GenericLookBank.body[index];
 }else if((index=ActorGenericShuffleIndex(q->name))>=0){
  if(cod1GenericLookEpoch!=cod1EntityEpoch||!C1AUT14_ValidShuffle(cod1GenericUnmountedBank.root[index],cod1GenericUnmountedBank.body[index]))return 0;
  root=cod1GenericUnmountedBank.root[index];body=cod1GenericUnmountedBank.body[index];
 }else if(ActorScriptedIndex(q->ordinal)>=0){root=ActorScriptedRoot(q->ordinal);body=ActorScriptedBody(q->ordinal);
 }else if(ActorFaceLeafIndex(q->ordinal)>=0){root=ActorFaceRoot(q->ordinal);body=ActorFaceBody(q->ordinal);
 }else if(ActorLocomotionRoot(q->ordinal)){root=ActorLocomotionRoot(q->ordinal);body=ActorLocomotionBody(q->ordinal);
 }else{
  if(cod1TurretBankEpoch!=cod1EntityEpoch)return 0;
  for(i=0;i<2;i++)for(j=0;j<3;j++)for(k=0;k<7;k++){
   snprintf(name,sizeof(name),"standMG42gunner_%s_%s_%s",role[i],yaw[k],height[j]);
   if(!strcmp(q->name,name)){root=cod1TurretRoots[i][j*7+k];body=cod1TurretBodies[i][j*7+k];}
  }
 }
 if(!root||!body||root->magic!=C1AR14_MAGIC||body->magic!=C1AB14_MAGIC||
    root->frames!=body->frames||root->flags!=body->flags||root->fps!=body->fps||
    root->intervals!=body->intervals||root->intervals>4095||!root->fps||root->fps>120||
    root->intervals!=root->frames-1+(root->flags&1u))return 0;
 out->frames=root->intervals;out->fps=root->fps;return 1;
}
static int ActorLoadedLengthQuery(void *user,const GscAnimationLengthRequest *input,
 GscAnimationLengthReply *output,char *error,size_t cap,int(*current)(void*),void *ctx){
 GscAnimationLengthRequest q;GscAnimationLengthReply reply,again;uint64_t epoch,receipt;(void)user;
 if(!input||!output||!current||!ActorGoalBuffers(input,sizeof(*input),output,sizeof(*output),error,cap)||
    ActorGenericPrivate(input,sizeof(*input))||ActorGenericPrivate(output,sizeof(*output))||ActorGenericPrivate(error,cap)||
    TurretAnimationPrivate(input,sizeof(*input))||TurretAnimationPrivate(output,sizeof(*output))||TurretAnimationPrivate(error,cap)||
    TurretBankPrivate(input,sizeof(*input))||TurretBankPrivate(output,sizeof(*output))||TurretBankPrivate(error,cap))return 0;
 q=*input;epoch=cod1EntityEpoch;receipt=cod1TurretAnimationReceipt;
 if(!ActorLoadedLengthScope(epoch,receipt)||current(ctx)!=1||!ActorLoadedLengthScope(epoch,receipt)||
    memcmp(input,&q,sizeof(q))||!ActorLoadedLengthMetadata(&q,&reply))return 0;
 /* A foreign current callback may retire/reload the banks. Never retain a
  * resource pointer across it; re-resolve the original copied intent. */
 if(current(ctx)!=1||!ActorLoadedLengthScope(epoch,receipt)||memcmp(input,&q,sizeof(q))||
    !ActorLoadedLengthMetadata(&q,&again)||memcmp(&reply,&again,sizeof(reply)))return 0;
 *output=reply;return 1;
}
const GscAnimationLengthHost *G_Cod1LoadedAnimationLengthHost(void){
 static const GscAnimationLengthHost host={NULL,ActorLoadedLengthQuery};return &host;
}
