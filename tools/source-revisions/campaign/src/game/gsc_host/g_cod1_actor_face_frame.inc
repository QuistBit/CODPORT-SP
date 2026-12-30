#include "../../qcommon/cod1_actor_frame_weights14.h"
static int FoleyNormalIdleOwner(const C1GARecord*);
static int ActorHasNormalRecord(unsigned index);
/* GAME phase2/3 dependency. Original GAME2001F327/3BF and ENGINE47B190,
 *47CCD0: old time/weight once; repeat the SAME full dt after a VM resumption.
 * Deliberately bounded to the actual unmounted Look/shuffle/five-face closure,
 * identity-rate unsynchronized ancestors and one named face leaf. It supplies
 * no actor FSM, source entry, trigger, sound or VM scheduling implementation. */
#include "../g_cod1_actor_face_frame.h"
#include "../../qcommon/cod1_actor_named_clock14.h"
#include "../../qcommon/cod1_actor_flagged_knob14.h"
typedef struct {
 int selected,open,done,tick,poisoned,scripted,gameFrame;
 int suppressed;
 uint64_t runtime,catalog,identity,frame;
 cod1ActorLease_t lease;
 unsigned count,nextNote;
 unsigned pairNative[C1ASB14_COUNT],faceNative[5],standNative;
 unsigned scriptedCount,scriptedSource[32],scriptedNative[32];int scriptedParent[32];
#if defined(COD1_ACTOR_FACE_BATCH) && COD1_ACTOR_FACE_BATCH
 uint64_t batch;
 cod1ActorFaceNote_t *notes;
#else
 cod1ActorFaceNote_t notes[C1ANC14_MAX_NOTES];
#endif
} C1FaceFrame;
static int ActorLocomotionFrameAdvance(const C1GARecord*,C1FaceFrame*,float,c1ClockChanges_t*);
static int ActorXAnimFrameAdvance(const C1GARecord*,C1FaceFrame*,float,c1XAnimTxn_t*);
static int ActorFaceFrameClosureNative(const C1GARecord*,const c1XAnimTxn_t*);
static C1FaceFrame cod1FaceFrames[COD1_ACTOR_CAPACITY];
#if defined(COD1_ACTOR_FACE_BATCH) && COD1_ACTOR_FACE_BATCH
/* A face clock is long-lived. A delivery batch exists only from a
 * successful Step to its Drain. Empty clocks own no packet storage.
 * Synchronous readers retain a private image of every published packet
 * across a callback, including those consumed earlier in this batch. */
typedef struct {
 cod1ActorFaceNote_t item[C1ANC14_MAX_NOTES];
} C1FacePackets;
typedef struct {
 cod1ActorLease_t lease;
 uint64_t revision,runtime,catalog,identity,frame;
 unsigned count;
 C1FacePackets packets;
} C1FacePublication;
static C1FacePublication cod1FaceQueues[COD1_ACTOR_CAPACITY];
/* A header is a value. Its publication never follows an arbitrary pointer. */
static int ActorFaceQueueBound(const C1FaceFrame *f){
 const C1FacePublication *p;
 if(!f->count)return !f->nextNote&&!f->notes&&!f->batch;
 if(f->nextNote>f->count||f->count>C1ANC14_MAX_NOTES||
    !f->selected||!f->batch||f->lease.actorIndex>=COD1_ACTOR_CAPACITY)return 0;
 p=&cod1FaceQueues[f->lease.actorIndex];
 return f->notes==p->packets.item&&f->batch==p->revision&&p->count==f->count&&
     f->runtime==p->runtime&&f->catalog==p->catalog&&f->identity==p->identity&&f->frame==p->frame&&
     !memcmp(&p->lease,&f->lease,sizeof(p->lease));
}
static size_t ActorFacePacketBytes(const C1FaceFrame *f){
 return f->count*sizeof(cod1ActorFaceNote_t);
}
/* Orphaned capacity is never a publication. A decoder initializes the
 * complete packet, including padding, before making its count visible. */
static void ActorFaceQueueClear(unsigned slot){
 C1FacePublication *p=cod1FaceQueues+slot;
 memset(p,0,offsetof(C1FacePublication,packets));
}
static size_t ActorFacePacketStore(unsigned char *dst,const C1FaceFrame *f){
 size_t n;
 if(!ActorFaceQueueBound(f))return SIZE_MAX;
 n=ActorFacePacketBytes(f);
 if(n)memcpy(dst,f->notes,n);
 return n;
}
static int ActorFacePacketSame(const C1FaceFrame *f,const unsigned char *src,size_t bytes){
 if(!ActorFaceQueueBound(f)||bytes!=ActorFacePacketBytes(f))return 0;
 return !bytes||R242ExactATRBytesEqual(f->notes,src,bytes);
}
#endif
#if defined(_MSC_VER) && defined(_M_IX86) && _M_IX86_FP >= 2
#include <emmintrin.h>
static struct {
 int valid;
 c1agt14Definition_t definitions[C1GA_COUNT];
} faceTopology;

/* Only the hierarchy can be reused. Every live phase, weight, rate and cycle
 * is checked each time. The fast path accepts nonnegative IEEE encodings in
 * the scalar validator's inclusive ranges; anything else uses that validator
 * with the caller's current FP environment, including negative zero. */
/* Four complete default nodes are valid in every supported FP mode.
 * Compare all 128 bytes on every call. Any non-default bit retains the
 * existing validator, including negative zero, subnormals and NaNs. */
static __forceinline int ActorFaceFourDefault(const c1atl14Node_t*n){
 const __m128i zero=_mm_setzero_si128(),last=_mm_setr_epi32(0,0x3f800000,0,0);
 __m128i first=_mm_or_si128(_mm_loadu_si128((const __m128i*)(n)),_mm_loadu_si128((const __m128i*)(n+1)));
 __m128i tail=_mm_or_si128(_mm_xor_si128(_mm_loadu_si128((const __m128i*)&n[0].currentWeight),last),_mm_xor_si128(_mm_loadu_si128((const __m128i*)&n[1].currentWeight),last));
 first=_mm_or_si128(first,_mm_or_si128(_mm_loadu_si128((const __m128i*)(n+2)),_mm_loadu_si128((const __m128i*)(n+3))));
 tail=_mm_or_si128(tail,_mm_or_si128(_mm_xor_si128(_mm_loadu_si128((const __m128i*)&n[2].currentWeight),last),_mm_xor_si128(_mm_loadu_si128((const __m128i*)&n[3].currentWeight),last)));
 return _mm_movemask_epi8(_mm_cmpeq_epi8(_mm_or_si128(first,tail),zero))==65535;
}
static int ActorFaceTreeValid(const c1atl14Node_t *nodes){
 const __m128i zero=_mm_setzero_si128();
 const __m128i firstNormal=_mm_set1_epi32(0x00800000);
 const __m128i lastNormal=_mm_setr_epi32(0x00800000,0x00800000,0,0);
 const __m128i firstMax=_mm_setr_epi32(0x3f800000,0x3f800000,0x7f7fffff,0x3f800000);
 const __m128i lastMax=_mm_setr_epi32(0x3f800000,0x42c80000,65535,65535);
 unsigned i;
 _Static_assert(sizeof(c1atl14Node_t)==32 && offsetof(c1atl14Node_t,oldCycle)==28 &&
   offsetof(c1atl14Node_t,rate)==20 && offsetof(c1atl14Node_t,goalWeight)==12,"animation node layout");
 if(!faceTopology.valid || !R242ExactATRBytesEqual(faceTopology.definitions,cod1GenericDefinitions,sizeof(faceTopology.definitions))){
  if(!C1AGT14_Valid(cod1GenericDefinitions,nodes,C1GA_COUNT))return 0;
  memcpy(faceTopology.definitions,cod1GenericDefinitions,sizeof(faceTopology.definitions));
  faceTopology.valid=1;return 1;
 }
 if(!nodes || ActorOverlap(nodes,C1GA_COUNT*sizeof(*nodes),cod1GenericDefinitions,sizeof(cod1GenericDefinitions)))return 0;
 for(i=0;i<C1GA_COUNT;i++){
  if(i+4<=C1GA_COUNT&&ActorFaceFourDefault(nodes+i)){i+=3;continue;}
  const __m128i first=_mm_loadu_si128((const __m128i *)&nodes[i].phase);
  const __m128i last=_mm_loadu_si128((const __m128i *)&nodes[i].currentWeight);
  const __m128i negative=_mm_cmpgt_epi32(zero,_mm_or_si128(first,last));
  const __m128i high=_mm_or_si128(_mm_cmpgt_epi32(first,firstMax),_mm_cmpgt_epi32(last,lastMax));
  /* Scalar comparisons on a subnormal may set the MXCSR denormal flag
   * or trap when unmasked. Run the original comparisons for these nodes. */
  const __m128i lowFirst=_mm_andnot_si128(_mm_cmpeq_epi32(first,zero),_mm_cmpgt_epi32(firstNormal,first));
  const __m128i lowLast=_mm_andnot_si128(_mm_cmpeq_epi32(last,zero),_mm_cmpgt_epi32(lastNormal,last));
  const __m128i exceptional=_mm_or_si128(_mm_or_si128(lowFirst,lowLast),_mm_or_si128(negative,high));
  if(_mm_movemask_epi8(exceptional))
   return C1AGT14_Valid(cod1GenericDefinitions,nodes,C1GA_COUNT);
 }
 return 1;
}
#else
#define ActorFaceTreeValid(nodes) C1AGT14_Valid(cod1GenericDefinitions,(nodes),C1GA_COUNT)
#endif

static void ActorFaceFrameWorkspaceClear(void);
static void ActorFaceFrameReset(void){
#if defined(_MSC_VER) && defined(_M_IX86) && _M_IX86_FP >= 2
 faceTopology.valid=0;
#endif
#if defined(COD1_ACTOR_FACE_BATCH) && COD1_ACTOR_FACE_BATCH
 for(unsigned i=0;i<COD1_ACTOR_CAPACITY;i++)ActorFaceQueueClear(i);
#endif
 memset(cod1FaceFrames,0,sizeof(cod1FaceFrames));ActorFaceFrameWorkspaceClear();}
static void ActorFaceFrameRetire(uint32_t index,const GscEntityRef*owner){
 if(index<COD1_ACTOR_CAPACITY&&owner&&cod1FaceFrames[index].selected&&ActorRefEqual(&cod1FaceFrames[index].lease.entity,owner)){
#if defined(COD1_ACTOR_FACE_BATCH) && COD1_ACTOR_FACE_BATCH
  ActorFaceQueueClear(index);
#endif
  memset(cod1FaceFrames+index,0,sizeof(C1FaceFrame));
 }
}
static int ActorFaceClockSelected(unsigned index){return index<COD1_ACTOR_CAPACITY&&cod1FaceFrames[index].selected;}
static int ActorScriptedClockSelected(unsigned index){return ActorFaceClockSelected(index)&&cod1FaceFrames[index].scripted;}
static int ActorScriptedFrameAdvance(const C1GARecord*,C1FaceFrame*,float,c1ClockChanges_t*);
static int MoodyIdleTree(const C1GARecord*);
static int MoodyNamedIdle(const C1GARecord*);
static int MoodyStopped(const C1GARecord*);
static int MoodyQueuedIdle(const C1GARecord*);
static int ActorFaceFrameClosure(const C1GARecord*);
/* Native actor field dispatch20041A6F/87 and generic type4 getter20041B73:
 * a live actor owns WORD+178 independently of collision/motion/publication.
 * A zero WORD pushes nothing (undefined), never an invented standing pose.
 * This wider read is explicitly limited to the selected current facial owner;
 * legacy constructor/motion admission and all setter predicates stay intact.
 * -1 means this profile is unselected, 0 an expired selected owner. */
static int ActorFacePoseRead(const GscEntityRef*ref,GscStringCastValue*out,char*error,size_t size){
 cod1ActorLease_t lease;const C1FaceFrame*f;const C1GARecord*r;const cod1ActorScriptStrings_t*s;GscStringCastValue value;
 if(!ref||!out||!ActorClockLease(ref,&lease))return -1;
 f=cod1FaceFrames+lease.actorIndex;if(!f->selected)return -1;
 /* ActorGoalBuffers passes every nonempty span to
  * G_Cod1EntityStorageProtected -> TurretStoragePrivate ->
  * ActorGenericPrivate. No intervening callback or write. The
  * zero-size error span takes the original explicit check. */
 if(!ActorGoalBuffers(ref,sizeof(*ref),out,sizeof(*out),error,size)||
    (!size&&ActorGenericPrivate(error,size)))return 0;
 if(!cod1EntityReady||!ActorMapAvailable()||level.spawning||level.restarted||cod1ActorEngineSceneBusyEpoch==ref->epoch||!EntityValidate(NULL,ref)||memcmp(&f->lease,&lease,sizeof(lease)))return 0;
 r=cod1GenericActors+lease.actorIndex;
 if(!r->used||!r->notify||memcmp(&r->lease,&lease,sizeof(lease))||f->runtime!=r->runtime||f->catalog!=r->catalog||f->identity!=r->notify->ownerIdentity)return 0;
 s=&cod1Actors[lease.actorIndex].scriptStrings;memset(&value,0,sizeof(value));
 if(s->posePresent){if(!memchr(s->pose,0,sizeof(value.string)))return 0;value.type=1;strcpy(value.string,s->pose);}
 *out=value;return 1;
}
/* Definitions are checked independently of a presumed ordering of the compact
 * transport. The authored source ordinal is the authoritative lookup key. */
static int ActorFaceLeafIndex(unsigned ordinal){unsigned i;for(i=0;i<C1AFU14_NODES;i++)if(c1afu14Definitions[i].ordinal==ordinal&&c1afu14Definitions[i].leaf>=42)return c1afu14Definitions[i].leaf-42;return -1;}
static const c1ar14Root_t*ActorFaceRoot(unsigned ordinal){int face=ActorFaceLeafIndex(ordinal);return face>=0&&ActorFaceReady(cod1EntityEpoch)?cod1FaceResources.root[face]:NULL;}
static const c1ab14Clip_t*ActorFaceBody(unsigned ordinal){int face=ActorFaceLeafIndex(ordinal);return face>=0&&ActorFaceReady(cod1EntityEpoch)?cod1FaceResources.body[face]:NULL;}
static void ActorFaceFrameFinishSelection(const C1GARecord*r,int requested){
 C1FaceFrame*f=cod1FaceFrames+r->lease.actorIndex;
 if(!requested||f->selected)return;
 memset(f,0,sizeof(*f));f->selected=1;f->tick=r->tick;f->runtime=r->runtime;f->catalog=r->catalog;
 f->identity=r->notify->ownerIdentity;f->lease=r->lease;
}
static int ActorFaceFrameCanMutateProposal(const C1GARecord*r,int requested,const c1XAnimTxn_t *tx){
 C1FaceFrame*f;if(!r||r->lease.actorIndex>=COD1_ACTOR_CAPACITY)return 0;f=cod1FaceFrames+r->lease.actorIndex;
 if(!f->selected&&!requested)return 1;
 if(!r->notify||!ActorFaceReady(cod1EntityEpoch)||cod1Actors[r->lease.actorIndex].turretMount.mounted)return 0;
 if(f->selected)return !f->poisoned&&!f->count&&f->tick==r->tick&&f->runtime==r->runtime&&f->catalog==r->catalog&&f->identity==r->notify->ownerIdentity&&!memcmp(&f->lease,&r->lease,sizeof(r->lease))&&(!f->scripted||(tx?ActorFaceFrameClosureNative(r,tx):ActorFaceFrameClosure(r)));
 return 1;
}
static int ActorFaceFrameCanMutate(const C1GARecord*r,int requested,int commit){
 if(!ActorFaceFrameCanMutateProposal(r,requested,NULL))return 0;
 if(commit)ActorFaceFrameFinishSelection(r,requested);
 return 1;
}
/* ENGINE 47D8B0/47E290. A leaf without a sync ancestor refreshes only its
 * own note cursor. Sibling cancellation does not read their clip metadata. */
static int ActorFaceCommandCanStage(const C1GARecord *r,const GscActorAnimationRequest *q){
 unsigned n,p;
 if(!r||!q||!ActorFaceReady(cod1EntityEpoch)||
    (q->method!=GSC_ACTOR_ANIMATION_FLAGGED_RESTART&&q->method!=GSC_ACTOR_ANIMATION_FLAGGED_KNOB))return 0;
 n=q->animation[0].ordinal;
 if(!n||n>=C1GA_COUNT||!cod1FaceResources.byOrdinal[n]||cod1GenericDefinitions[n].children)return 0;
 for(p=cod1GenericDefinitions[n].parent;p;p=cod1GenericDefinitions[p].parent)
  if(cod1GenericDefinitions[p].flags&4)return 0;
 return 1;
}
static int ActorFaceCommandCurrent(const C1ActorXAnimCommand *edit){
 return edit&&ActorFaceReady(cod1EntityEpoch)&&edit->resources==cod1FaceResources.revision&&
        edit->target<C1GA_COUNT&&cod1FaceResources.byOrdinal[edit->target]!=NULL;
}
/* Stage on the tree already owned by the caller. A map tree must never
 * be re-imported through ActorXAnimAcquire. Publication and the final
 * resource/lease fence remain with the transaction owner. */
static int ActorFaceStageOwned(C1ActorXAnimCommand *edit,const GscActorAnimationRequest *q){
 C1ActorXAnim *owner;
 const C1GARecord *r;
 const char *end;
 c1XAnimCommand_t cmd={0};
 float f[3];unsigned n;
 if(!edit||!edit->direct||!edit->faceProvider||edit->tx.tree||!(owner=edit->owner)||
    !(r=edit->source)||!r->used||!r->notify||!r->nodes||!r->names||
    r->lease.actorIndex>=COD1_ACTOR_CAPACITY||owner!=cod1ActorXAnim+r->lease.actorIndex||
    !owner->identity||owner->identity!=r->notify->ownerIdentity||
    memcmp(&owner->lease,&r->lease,sizeof(r->lease))||
    !ActorFaceCommandCanStage(r,q)||!ActorGenericBinding(q->animation,q->runtime_identity)||
    !(end=memchr(q->notify,0,sizeof(q->notify)))||end==q->notify||
    (size_t)(end-q->notify)>=sizeof(edit->name))return 0;
 n=q->animation[0].ordinal;memcpy(f,q->scalar_bits,sizeof(f));
 if(f[0]<=0)return 0;
 cmd.kind=C1XANIM_KNOB;cmd.target=n;cmd.token=n+1;
 cmd.weight=f[0];cmd.blend=f[1];cmd.rate=f[2];
 cmd.restart=q->method==GSC_ACTOR_ANIMATION_FLAGGED_RESTART;
 if(!C1XAnimStart(&edit->tx,&owner->tree)||
    !C1XAnimCommandStage(&edit->tx,&cmd,cod1FaceResources.byOrdinal))return 0;
 edit->identity=owner->identity;edit->revision=r->revision;
 edit->target=n;edit->named=1;edit->resources=cod1FaceResources.revision;
 memcpy(edit->name,q->notify,(size_t)(end-q->notify)+1);
 return ActorXAnimCommandGenerations(edit,n,1);
}
static int ActorFaceMutate(C1GARecord*r,void*user){
 const GscActorAnimationRequest*q=user;unsigned n=q->animation[0].ordinal,i;const char*end;float f[3];const c1anm14Metadata_t*m;
 C1ActorXAnimCommand *edit=cod1GenericOperation.command;
 if(edit&&edit->direct&&edit->stage==r){
  return ActorFaceStageOwned(edit,q);
 }
 if((q->method!=GSC_ACTOR_ANIMATION_FLAGGED_RESTART&&q->method!=GSC_ACTOR_ANIMATION_FLAGGED_KNOB)||!r->notify||!ActorGenericBinding(q->animation,q->runtime_identity)||!ActorFaceReady(cod1EntityEpoch)||n>=C1GA_COUNT||!(m=cod1FaceResources.byOrdinal[n])||!(end=memchr(q->notify,0,sizeof(q->notify)))||end==q->notify)return 0;
 memcpy(f,q->scalar_bits,sizeof(f));
 if(r->notify->serial==UINT64_MAX)return 0;
 if(!C1AFK14_Select(cod1GenericDefinitions,r->nodes,r->notify->flags,C1GA_COUNT,n,n+1,f[0],f[1],f[2],q->method==GSC_ACTOR_ANIMATION_FLAGGED_RESTART,m->notes,m->count))return 0;
 for(i=0;i<C1GA_COUNT;i++)if(!r->notify->flags[i].token){(void)ActorGenericNameSet(r,i,NULL,0);r->notify->generation[i]=r->notify->pending[i]=0;r->notify->pendingTick[i]=0;}
 if(!ActorGenericNameSet(r,n,q->notify,(size_t)(end-q->notify)))return 0;r->notify->pending[n]=0;r->notify->pendingTick[n]=0;r->notify->generation[n]=++r->notify->serial;return 1;
}
static int ActorFaceInvoke(void*unused,const GscActorAnimationRequest*input,char*error,size_t cap,int(*current)(void*),void*ctx){
 GscActorAnimationRequest q;(void)unused;
 if(!input||!ActorGoalBuffers(input,sizeof(*input),NULL,0,error,cap)||ActorGenericPrivate(input,sizeof(*input)))return 0;
 q=*input;if(ActorLocomotionTarget(q.animation[0].ordinal)||ActorAimTarget(q.animation[0].ordinal)||ActorAimFaceLeaf(q.animation[0].ordinal))return ActorGenericInvoke(NULL,input,error,cap,current,ctx);if((q.method!=GSC_ACTOR_ANIMATION_FLAGGED_RESTART&&q.method!=GSC_ACTOR_ANIMATION_FLAGGED_KNOB))return ActorGenericInvoke(NULL,input,error,cap,current,ctx);
 if(q.precision_bits!=53||q.rounding)return 0;
 return ActorGenericTransaction(&input->entity,q.runtime_identity,q.catalog_identity,q.now_ms,input,sizeof(*input),error,cap,current,ctx,ActorFaceMutate,&q);
}
const GscActorAnimationHost*G_Cod1ActorFacialAnimationHost(void){static const GscActorAnimationHost host={NULL,ActorGenericValidate,ActorFaceInvoke};return &host;}
extern int TrainingElderCurrent(const GscEntityRef*);
extern const cod1TrainingRoute_t *TrainingCurrentRoute(const GscEntityRef*);
/* This placed runner has already entered its scripted clock. Until it has a
 * body selection, its one facial channel has the original R237 single-leaf
 * ordering. Keep the clock, lease, notetrack receipts and wire identity. */
static int ActorRunnerFaceOwner(const C1GARecord*r){
 const cod1ActorRecord_t *a;
 if(!r||r->lease.actorIndex>=COD1_ACTOR_CAPACITY||!TrainingCurrentRoute(&r->lease.entity)||
    !ActorLeaseValid(&r->lease)||!ActorScriptedClockSelected(r->lease.actorIndex))return 0;
 a=cod1Actors+r->lease.actorIndex;
 return a->scriptedController.entered&&!a->scriptedController.invalid&&!a->scriptedController.selectionSerial&&
    !a->turretMount.mounted&&!a->turretMount.currentTop&&a->turretMount.currentStack[0]==4&&
    !ActorHasNormalRecord(r->lease.actorIndex)&&a->scriptedAux.record==FRESH_AUX_EMPTY&&
    a->scriptedAux.prefix==FRESH_PREFIX_UNUSED;
}
static int ActorStandingBody(const C1GARecord*r){
  static const unsigned ordinals[]={107,108,109,117,118};
  unsigned i;
  if(r->notify->flags[131].token||r->nodes[131].currentWeight||r->nodes[131].goalWeight)return 1;
  for(i=0;i<5;i++){
   unsigned n=ordinals[i];
   if(r->notify->flags[n].token||r->nodes[n].currentWeight||r->nodes[n].goalWeight)return 1;
  }
  return 0;
}
/* Four dormant nodes satisfy the original early-continue predicate.
 * Read every pending identity and token; do not cache mutable node state.
 * Only +0 weights enter this path. All other encodings, including -0,
 * subnormals and NaNs, retain the original FP comparisons and error order. */
static int ActorFaceFourDormant(const C1GARecord*r,unsigned i){
#if defined(_MSC_VER) && defined(_M_IX86) && _M_IX86_FP >= 2
 const __m128i zero=_mm_setzero_si128(),tokens=_mm_setr_epi32(0,65535,0,65535);
 __m128i pending=_mm_or_si128(_mm_loadu_si128((const __m128i*)(r->notify->pending+i)),_mm_loadu_si128((const __m128i*)(r->notify->pending+i+2)));
 __m128i flags=_mm_and_si128(tokens,_mm_or_si128(_mm_loadu_si128((const __m128i*)(r->notify->flags+i)),_mm_loadu_si128((const __m128i*)(r->notify->flags+i+2))));
 __m128i weights=_mm_or_si128(_mm_or_si128(_mm_loadl_epi64((const __m128i*)&r->nodes[i].goalWeight),_mm_loadl_epi64((const __m128i*)&r->nodes[i+1].goalWeight)),
   _mm_or_si128(_mm_loadl_epi64((const __m128i*)&r->nodes[i+2].goalWeight),_mm_loadl_epi64((const __m128i*)&r->nodes[i+3].goalWeight)));
 _Static_assert(sizeof(c1afl14State_t)==8 && offsetof(c1afl14State_t,token)==4,"flag layout");
 _Static_assert(offsetof(c1atl14Node_t,currentWeight)==offsetof(c1atl14Node_t,goalWeight)+4,"weight layout");
 return _mm_movemask_epi8(_mm_cmpeq_epi8(_mm_or_si128(weights,_mm_or_si128(flags,pending)),zero))==65535;
#else
 (void)r;(void)i;return 0;
#endif
}
static int ActorLocomotionClosureView(const C1GARecord*,const C1ActorXAnimView*);
static int ActorGeneralClockActiveView(const C1GARecord*,const C1ActorXAnimView*);
static int ActorFaceFrameClosureView(const C1GARecord*r,const C1ActorXAnimView *view){
 if(ActorGeneralClockActiveView(r,view))return ActorLocomotionClosureView(r,view);
 unsigned i,p;int named=0,idleNamed=0,scripted=r&&r->lease.actorIndex<COD1_ACTOR_CAPACITY&&ActorScriptedClockSelected(r->lease.actorIndex);
 if(!r||!r->nodes||!r->notify||!ActorFaceReady(cod1EntityEpoch))return 0;
 /* stop::main starts its idle face before selecting standanim. Moody's
  * initial stationary owner has the same single-face ordering until that
  * body token exists, then the retained body/face two-lane ordering. */
 int initialMoody=scripted&&MoodyStopped(r)&&
    !cod1Actors[r->lease.actorIndex].goal.assigned&&
    !cod1Actors[r->lease.actorIndex].motion.active&&
    !cod1Actors[r->lease.actorIndex].scriptedController.selectionSerial;
 int runnerFace=scripted&&(ActorRunnerFaceOwner(r)||initialMoody);
 int moodyHandoff=scripted&&((MoodyNamedIdle(r)&&(MoodyStopped(r)||MoodyQueuedIdle(r)))||
    (MoodyIdleTree(r)&&FoleyNormalIdleOwner(r)));
 int faceStart=(runnerFace&&!initialMoody)?0:2;
 if(ActorStandingBody(r)||(initialMoody&&MoodyNamedIdle(r)))runnerFace=0;
 if(runnerFace)scripted=0;
 for(i=ActorXAnimClosureFirst(view);i<C1GA_COUNT;i=ActorXAnimClosureNext(view,i)){
  int face=-1,look,shuffle,extra;
  if(!view&&i+4<=C1GA_COUNT&&ActorFaceFourDormant(r,i)){i+=3;continue;}
  if(r->notify->pending[i])return 0;
  if(!r->notify->flags[i].token && (cod1GenericDefinitions[i].children ||
      (!r->nodes[i].currentWeight && !r->nodes[i].goalWeight)))continue;
  extra=scripted?ActorScriptedIndex(i):-1;
  /* The factory jump leaf belongs to the verified moving body bank. In
   * closure this is a membership test; the regular bank index stays local. */
  if(scripted&&i==892&&TrainingJumperAllocation(&r->lease.entity))extra=0;
  if(r->notify->flags[i].token){face=ActorFaceLeafIndex(i);
   if(runnerFace&&(face<(initialMoody?2:0)||strcmp(ActorGenericName(r,i),"animscript faceanim")))return 0;
   /* The original idle expression replaces the ended facial leaf. A mixed
    * idle/gesture notify set needs a different multi-leaf order contract. */
   if(scripted&&face>=faceStart&&face<5){
    if(!(cod1Actors[r->lease.actorIndex].scriptedController.resumed4&&!ActorHasNormalRecord(r->lease.actorIndex))&&
       !ActorStandingBody(r) && !FoleyNormalIdleOwner(r) && !moodyHandoff)return 0;
    idleNamed++;
   }
   if((scripted?(extra<0&&(face<faceStart||face>=5)):face<0)||++named>(scripted?2:1)||r->notify->flags[i].token!=i+1||!r->notify->generation[i]||!ActorGenericName(r,i)[0])return 0;}
  if(cod1GenericDefinitions[i].children||(!r->nodes[i].currentWeight&&!r->nodes[i].goalWeight))continue;
  /* Resource classification is relevant only for a live leaf. The private
   * source hierarchy has 2078 nodes; do not rescan 40 names for every dormant
   * branch on every phase transaction. Pending/token guards still cover all. */
  if(face<0)face=ActorFaceLeafIndex(i);look=C1AL14_Index(cod1GenericNames[i].name);shuffle=ActorGenericShuffleIndex(cod1GenericNames[i].name);
  if((scripted?(extra<0&&(face<faceStart||face>=5)):face<0)&&look<0&&shuffle<0)return 0;
  if(extra>=0&&!ActorScriptedReady(cod1EntityEpoch))return 0;
  if(look>=0&&(r->nodes[i].phase||r->nodes[i].oldPhase||r->nodes[i].cycle||r->nodes[i].oldCycle))return 0;
  for(p=cod1GenericDefinitions[i].parent;p;p=cod1GenericDefinitions[p].parent)if((cod1GenericDefinitions[p].flags&3)||r->nodes[p].rate!=1)return 0;
 }
 if(idleNamed){
  if(idleNamed!=1)return 0;
  if(named!=1){
   if(named!=2||(!ActorStandingBody(r)&&!FoleyNormalIdleOwner(r)&&!MoodyNamedIdle(r)))return 0;
   for(i=ActorXAnimClosureFirst(view);i<C1GA_COUNT;i=ActorXAnimClosureNext(view,i))if(r->notify->flags[i].token&&ActorFaceLeafIndex(i)<0&&!C1ASB14_Standing(i)&&!C1ASB14_Body(ActorScriptedIndex(i)))return 0;
  }
 }
 return view!=NULL||ActorFaceTreeValid(r->nodes);
}
/* Dense callers may be inspecting an unpublished private workspace. The
 * native commit caller has projected its touched clocks/flags into that
 * same GAME numeric view before calling this function in the closed fence.
 * Gameplay/lease predicates still see current actor state on every call. */
static int ActorFaceFrameClosureInner(const C1GARecord*r){
 return ActorFaceFrameClosureView(r,NULL);
}
static int ActorFaceFrameClosureNative(const C1GARecord*r,const c1XAnimTxn_t*tx){
 C1ActorXAnimView view;
 if(!ActorXAnimClosureView(r,tx,&view))return ActorFaceFrameClosureInner(r);
 return ActorFaceFrameClosureView(r,&view);
}
static int ActorFaceFrameClosure(const C1GARecord*r){
 int ok=ActorFaceFrameClosureNative(r,NULL);
 if(!ok&&r&&r->lease.entity.slot==174&&g_debugMove.integer){unsigned i;
  G_Printf("[382 closure] tick=%d scripted=%d stopped=%d idle=%d runner=%d standing=%d normal=%d\n",r->tick,
   ActorScriptedClockSelected(r->lease.actorIndex),MoodyStopped(r),MoodyNamedIdle(r),ActorRunnerFaceOwner(r),ActorStandingBody(r),FoleyNormalIdleOwner(r));
  if(r->notify&&r->nodes)for(i=0;i<C1GA_COUNT;i++)if(r->notify->flags[i].token||r->notify->pending[i])
   G_Printf("[382 token] n=%u name=%s token=%u pending=%llu current=%.6f goal=%.6f phase=%.6f\n",i,ActorGenericName(r,i),r->notify->flags[i].token,(unsigned long long)r->notify->pending[i],r->nodes[i].currentWeight,r->nodes[i].goalWeight,r->nodes[i].phase);
 }
 return ok;
}
typedef struct {
 GscEntityRef owner;cod1ActorLease_t lease;C1GARecord saved,stage;
 const C1GARecord *tree; uint64_t treeIdentity;
 c1XAnimTxn_t *xanim;
 cod1ActorRecord_t*actor;gentity_t*entity;
 uint64_t epoch,faceRevision,scriptedRevision;int now;const GscEntityRef*borrowed;int(*current)(void*);void*ctx;
 /* Captured in full after admission, just like actor and entity. */
 C1FaceFrame frame;
#if defined(COD1_ACTOR_FACE_BATCH) && COD1_ACTOR_FACE_BATCH
 C1FacePackets packets;
#endif
} C1FaceFrameCall;
#include "g_cod1_face_frame_workspace45.h"
static C1FaceFrameCall*cod1FaceFrameOperation;
#if defined(COD1_ACTOR_FACE_BATCH) && COD1_ACTOR_FACE_BATCH
static int ActorFaceFrameReadPackets(C1FaceFrameCall *c){
 if(c->frame.count&&c->frame.lease.actorIndex!=c->lease.actorIndex)return 0;
 return ActorFacePacketStore((unsigned char*)c->packets.item,&c->frame)!=SIZE_MAX;
}
static int ActorFaceFrameSamePackets(const C1FaceFrameCall *c){
 const C1FaceFrame *f=&c->frame;
 return (!f->count||f->lease.actorIndex==c->lease.actorIndex)&&
     ActorFacePacketSame(f,(const unsigned char*)c->packets.item,ActorFacePacketBytes(f));
}
static int ActorFaceFrameCanPublish(const C1FaceFrameCall *c,const C1FaceFrame *f){
 if(f->count>C1ANC14_MAX_NOTES||f->nextNote>f->count)return 0;
 if(!f->count)return !f->batch&&(!f->notes||f->notes==c->packets.item);
 if(!f->selected||!f->open||f->poisoned||memcmp(&f->lease,&c->lease,sizeof(f->lease)))return 0;
 if(f->notes==c->packets.item)return !c->frame.count&&!f->nextNote&&!f->batch;
 return f->notes==c->frame.notes&&f->batch==c->frame.batch&&ActorFaceQueueBound(f);
}
#endif
/* Only cod1GenericActors owns the published tree. A synchronous reader borrows
 * it until the next host callback. Storage is private to GAME. Retirement and
 * map reset cancel the operation before releasing storage; no borrowed pointer
 * may be dereferenced after a callback until the lease has been checked. */
static int ActorMapClockPrivate(const void*,size_t);
static int ActorMapClockCallBound(const C1FaceFrameCall*);
static int ActorMapClockFrame(const C1FaceFrameCall*);
static const void*ActorMapClockInput(const C1FaceFrameCall*);
static const void*ActorMapClockCommitOwner(const C1FaceFrameCall*,const void*);
static int ActorMapClockFrameAfter(const C1FaceFrameCall*,const void*);
static int ActorMapClockRead(const C1FaceFrameCall*,const C1GARecord*);
static int ActorMapClockChanges(const C1FaceFrameCall*,const c1XAnimTxn_t*,const void*);
static int ActorFaceFramePrivate(const void *p,size_t n){
 if(ActorMapClockPrivate(p,n))return 1;
#if defined(_MSC_VER) && defined(_M_IX86) && _M_IX86_FP >= 2
 if(ActorOverlap(p,n,&faceTopology,sizeof(faceTopology)))return 1;
#endif
 const c1XAnimTxn_t *tx=cod1FaceFrameOperation ? cod1FaceFrameOperation->xanim : NULL;
 if(tx && (ActorOverlap(p,n,tx,sizeof(*tx)) ||
           ActorOverlap(p,n,tx->changes,tx->capacity*sizeof(*tx->changes)) ||
           ActorOverlap(p,n,tx->table,2*tx->capacity*sizeof(*tx->table))))return 1;
#if defined(COD1_ACTOR_FACE_BATCH) && COD1_ACTOR_FACE_BATCH
 if(ActorOverlap(p,n,cod1FaceQueues,sizeof(cod1FaceQueues)))return 1;
#endif
 return ActorOverlap(p,n,cod1FaceFrames,sizeof(cod1FaceFrames)) ||
        ActorOverlap(p,n,&cod1FaceFrameOperation,sizeof(cod1FaceFrameOperation)) ||
        ActorFaceFrameWorkspacePrivate(p,n);
}
static int ActorControllerMapFrame(const C1FaceFrameCall*);
/* A successful map clock current excludes a busy controller. In this
 * case the intervening controller test stops at that local flag. Check
 * the call binding and the full frame and tree even on this direct path. */
static int ActorFaceFrameFenceAfter(C1FaceFrameCall *c,const void*checked){
 cod1ActorLease_t after;
 const C1GARecord *r=c->tree;
 if(cod1FaceFrameOperation!=c || cod1GenericOperation.cancelled ||
    c->now!=level.time || c->epoch!=cod1EntityEpoch ||
    (c->epoch!=cod1GenericEpoch && !ActorControllerMapFrame(c) && !ActorMapClockFrameAfter(c,checked)) ||
    !cod1EntityReady || level.spawning || level.restarted || !ActorFaceReady(c->epoch) ||
    c->faceRevision!=cod1FaceResources.revision || c->scriptedRevision!=cod1ScriptedResources.revision ||
    (c->frame.scripted&&!ActorScriptedReady(c->epoch)))return 0;
 if(memcmp(c->borrowed,&c->owner,sizeof(c->owner)) ||
    !ActorClockLease(&c->owner,&after) || memcmp(&c->lease,&after,sizeof(after)))return 0;
 /* The header holds the revision, allocation, runtime, catalog and pointers.
  * Only inspect the pointed-to identity after checking cancellation and header. */
 return !memcmp(r,&c->saved,sizeof(c->saved)) && r->notify->ownerIdentity==c->treeIdentity &&
        R242ExactATRBytesEqual(cod1FaceFrames+c->lease.actorIndex,&c->frame,sizeof(c->frame)) &&
#if defined(COD1_ACTOR_FACE_BATCH) && COD1_ACTOR_FACE_BATCH
        ActorFaceFrameSamePackets(c) &&
#endif
        R242ExactATRBytesEqual(cod1Actors+c->lease.actorIndex,c->actor,sizeof(*c->actor)) &&
        R242ExactATRBytesEqual(g_entities+c->owner.slot,c->entity,sizeof(*c->entity));
}
static int ActorFaceFrameFence(C1FaceFrameCall *c){
 return ActorFaceFrameFenceAfter(c,NULL);
}
static int ActorFaceFrameReadCurrent(C1FaceFrameCall *c){
 const void*checked=ActorMapClockInput(c);
 return c->current(c->ctx)==1 && ActorFaceFrameFenceAfter(c,checked);
}
static void ActorFaceFrameLeave(C1FaceFrameCall *c){
 ActorGenericFreeOwned(&c->stage);
 cod1FaceFrameOperation=NULL;
 cod1GenericOperation.stage=NULL;cod1GenericOperation.bytes=0;
 cod1GenericOperation.notifyStage=NULL;cod1GenericOperation.notifyBytes=0;
 cod1GenericOperation.nameStage=NULL;cod1GenericOperation.nameBytes=0;
 cod1GenericOperation.busy=0;
 ActorFaceFrameFree(c);
}
static C1FaceFrameCall *ActorFaceFrameRead(const GscEntityRef *input,int now,int(*current)(void*),void *ctx){
 C1FaceFrameCall *c;
 const C1GARecord *r;
 if(!ActorControllerProviderEnter(C1CP_FRAME_ENTER,input,now,current,ctx))return NULL;
 /* ActorGoalBuffers includes ActorGenericPrivate via TurretStoragePrivate.
  * Keep this independent read after the controller gate, including on Step. */
 if(!input||!current||now<0||now!=level.time||cod1GenericOperation.busy||
    !ActorGoalBuffers(input,sizeof(*input),NULL,0,NULL,0))return NULL;
 /* Admission reads the header only. Copy the complete private frame
  * below before publishing this operation or calling current(). */
 c=ActorFaceFrameCheckout45(offsetof(C1FaceFrameCall,frame));
 if(!c)return NULL;
 c->owner=*input;c->borrowed=input;c->now=now;c->current=current;c->ctx=ctx;
 c->epoch=cod1EntityEpoch;c->faceRevision=cod1FaceResources.revision;c->scriptedRevision=cod1ScriptedResources.revision;
 if(!ActorClockLease(&c->owner,&c->lease))goto refused;
 /* Only the shared map clock can reopen a mounted human tree. The
  * separate Training clock continues to reject this entry. */
 if(cod1Actors[c->lease.actorIndex].turretMount.mounted&&
    (!ActorMapClockCallBound(c)||!ActorMapMountedPhysical(&c->lease)))goto refused;
 r=cod1GenericActors+c->lease.actorIndex;
 if(!r->used||!r->runtime||!r->catalog||!r->nodes||!r->notify||!r->names||
    r->notify->nameCount>C1GA_COUNT||memcmp(&r->lease,&c->lease,sizeof(c->lease))||
    r->revision==UINT64_MAX||(ActorMapClockCallBound(c)?
       !ActorMapClockRead(c,r):!ActorFaceFrameClosure(r)))goto refused;
 c->tree=r;c->saved=*r;c->treeIdentity=r->notify->ownerIdentity;
 c->frame=cod1FaceFrames[c->lease.actorIndex];
#if defined(COD1_ACTOR_FACE_BATCH) && COD1_ACTOR_FACE_BATCH
 if(!ActorFaceFrameReadPackets(c))goto refused;
#endif
 if(c->frame.poisoned||(c->frame.selected&&(memcmp(&c->frame.lease,&c->lease,sizeof(c->lease))||
    c->frame.runtime!=r->runtime||c->frame.catalog!=r->catalog||c->frame.identity!=c->treeIdentity)))goto refused;
 memcpy(c->actor,cod1Actors+c->lease.actorIndex,sizeof(*c->actor));
 memcpy(c->entity,g_entities+c->owner.slot,sizeof(*c->entity));
 cod1FaceFrameOperation=c;cod1GenericOperation.busy=1;cod1GenericOperation.cancelled=0;
 if(ActorFaceFrameReadCurrent(c))return c;
 ActorFaceFrameLeave(c);
 return NULL;
refused:
 ActorFaceFrameFree(c);
 return NULL;
}
/* Fallible edits kept private until commit. Readers and metadata changes
 * never allocate this workspace. */
static int ActorFaceFrameStage(C1FaceFrameCall *c){
 if(!ActorGenericClone(&c->stage,c->tree))return 0;
 cod1GenericOperation.stage=c->stage.nodes;cod1GenericOperation.bytes=C1GA_COUNT*sizeof(*c->stage.nodes);
 cod1GenericOperation.notifyStage=c->stage.notify;cod1GenericOperation.notifyBytes=sizeof(*c->stage.notify);
 cod1GenericOperation.nameStage=c->stage.names;cod1GenericOperation.nameBytes=C1GA_COUNT*sizeof(*c->stage.names);
 return 1;
}
static C1FaceFrameCall *ActorFaceFrameEnter(const GscEntityRef *input,int now,int(*current)(void*),void *ctx){
 C1FaceFrameCall *c=ActorFaceFrameRead(input,now,current,ctx);
 if(c&&!ActorFaceFrameStage(c)){ActorFaceFrameLeave(c);return NULL;}
 return c;
}
/* Caller completed every fallible operation and has revalidated the owner.
 * Publishing the frame and revision is one GAME-thread operation. */
static void ActorFaceFramePublish(C1FaceFrameCall *c,const C1FaceFrame *next){
 cod1GenericActors[c->lease.actorIndex].revision++;
#if defined(COD1_ACTOR_FACE_BATCH) && COD1_ACTOR_FACE_BATCH
 /* Only clock Step introduces new packets. A metadata transition may
  * retain an existing batch. A revision is issued by the normal graph
  * publisher which has already checked the allocation and overflow. */
 C1FacePublication *p=cod1FaceQueues+c->lease.actorIndex;
 C1FaceFrame *f=cod1FaceFrames+c->lease.actorIndex;
 *f=*next;
 if(f->count){
  if(next->notes!=p->packets.item)
   memcpy(p->packets.item,next->notes,ActorFacePacketBytes(next));
  p->lease=next->lease;p->runtime=next->runtime;p->catalog=next->catalog;
  p->identity=next->identity;p->frame=next->frame;p->count=next->count;
  p->revision=cod1GenericActors[c->lease.actorIndex].revision;
  f->notes=p->packets.item;f->batch=p->revision;
 }else{
  if(p->count)ActorFaceQueueClear(c->lease.actorIndex);
  f->notes=NULL;f->batch=0;
 }
#else
 cod1FaceFrames[c->lease.actorIndex]=*next;
#endif
}
#if defined(COD1_ACTOR_FACE_BATCH) && COD1_ACTOR_FACE_BATCH
/* c lives through the final validation. Proposal packets are still private.
 * A Begin or Step is admitted only after draining the old publication. */
static void ActorFaceFrameProposal(C1FaceFrame *to,C1FaceFrameCall *c){
 *to=c->frame;
 to->notes=c->packets.item;
}
static void ActorFaceFramePublishClock(C1FaceFrameCall *c,const C1FaceFrame *next,int zeroNotes){
 (void)zeroNotes;
 ActorFaceFramePublish(c,next);
}
#else
/* A native Begin or Step starts with no queued events. Encode an exact
 * all-zero notes image separately. The independent live snapshot in
 * c->frame is always complete and every callback still checks all bytes.
 * A dirty unused tail takes the original full copy path. */
static int ActorFaceZeroBytes(const void*address,size_t bytes){
 const unsigned char*p=(const unsigned char*)address;
#if C1EXACT242_VECTOR_PATH
 __m128i a=_mm_setzero_si128(),b=a,d=a,e=a;
 while(bytes>=64){
  a=_mm_or_si128(a,_mm_loadu_si128((const __m128i*)p));
  b=_mm_or_si128(b,_mm_loadu_si128((const __m128i*)(p+16)));
  d=_mm_or_si128(d,_mm_loadu_si128((const __m128i*)(p+32)));
  e=_mm_or_si128(e,_mm_loadu_si128((const __m128i*)(p+48)));
  p+=64;bytes-=64;
 }
 a=_mm_or_si128(_mm_or_si128(a,b),_mm_or_si128(d,e));
 if(_mm_movemask_epi8(_mm_cmpeq_epi8(a,_mm_setzero_si128()))!=65535)return 0;
#endif
 while(bytes--)if(*p++)return 0;
 return 1;
}
static int ActorFaceFrameProposal(C1FaceFrame*to,const C1FaceFrame*from){
 const size_t prefix=offsetof(C1FaceFrame,notes);
 if(!ActorFaceZeroBytes((const unsigned char*)from+prefix,sizeof(*from)-prefix)){
  memcpy(to,from,sizeof(*to));return 0;
 }
 memcpy(to,from,prefix);return 1;
}
static void ActorFaceFramePublishClock(C1FaceFrameCall*c,const C1FaceFrame*next,int zeroNotes){
 C1FaceFrame*target=cod1FaceFrames+c->lease.actorIndex;
 if(!zeroNotes){ActorFaceFramePublish(c,next);return;}
 /* ActorLocomotionDecodeFrame initializes all count packets, never a
  * later packet. Preserve the staged zeros even when a callback has
  * changed both the retained and the published tail in the same way. */
 size_t used=offsetof(C1FaceFrame,notes)+next->count*sizeof(next->notes[0]);
 unsigned char*tail=(unsigned char*)target+used;
 cod1GenericActors[c->lease.actorIndex].revision++;
 memcpy(target,next,used);
 if(!ActorFaceZeroBytes(tail,sizeof(*target)-used))memset(tail,0,sizeof(*target)-used);
}
#endif
static int ActorFaceFrameCommitMetadata(C1FaceFrameCall *c,const C1FaceFrame *next){
 /* Profile eligibility can also change outside the tree during current(). */
 int map;
 if(!ActorFaceFrameReadCurrent(c))return 0;
#if defined(COD1_ACTOR_FACE_BATCH) && COD1_ACTOR_FACE_BATCH
 if(!ActorFaceFrameCanPublish(c,next))return 0;
#endif
 map=ActorMapClockFrame(c);
 if(map){
  if(!ActorReserveFrameMetadata(c->tree,next->frame))return 0;
 }else if(!ActorFaceFrameClosure(c->tree))return 0;
 ActorFaceFramePublish(c,next);
 if(map||ActorControllerMapFrame(c))cod1MapTrees.projection[c->lease.actorIndex].record=c->tree->revision;
 else ActorXAnimAcceptMetadata(c->tree,c->saved.revision);
 return 1;
}
static void ActorFaceFramePublishStage(C1FaceFrameCall *c,const C1FaceFrame *next){
 C1GARecord *r=cod1GenericActors+c->lease.actorIndex;
 ActorGenericFreeOwned(r);*r=c->stage;c->stage.nodes=NULL;c->stage.notify=NULL;c->stage.names=NULL;
 ActorFaceFramePublish(c,next);
}
static int ActorFaceFrameCommit(C1FaceFrameCall *c,const C1FaceFrame *next){
#if defined(COD1_ACTOR_FACE_BATCH) && COD1_ACTOR_FACE_BATCH
 if(!ActorFaceFrameCanPublish(c,next))return 0;
#endif
 if(!ActorFaceFrameReadCurrent(c)||!ActorFaceFrameClosure(&c->stage))return 0;
 ActorFaceFramePublishStage(c,next);return 1;
}
int G_Cod1ActorFaceClockSelect(const GscEntityRef*input,int now,int(*current)(void*),void*ctx){
 C1FaceFrameCall*c=ActorFaceFrameRead(input,now,current,ctx);C1FaceFrame next;int ok=0;if(!c)return 0;
 if(c->frame.selected||c->saved.tick!=now)goto done;memset(&next,0,sizeof(next));next.selected=1;next.tick=now;next.runtime=c->saved.runtime;next.catalog=c->saved.catalog;next.identity=c->saved.notify->ownerIdentity;next.lease=c->lease;ok=ActorFaceFrameCommitMetadata(c,&next);
 done:ActorFaceFrameLeave(c);return ok;
}
/* Native 2001F34F and 2001F400 pass the same float 0.05 for each dispatched
 * body. SV_SpawnServer advances host time by 100 between settling frames.
 * A missed GAME frame, stale Session generation, or other cadence is held. */
static int ActorFrameCadence(const C1FaceFrame *frame,int now,uint64_t generation){
 if(!frame->scripted)return frame->tick<=INT_MAX-50&&now==frame->tick+50;
 if(now!=level.time||level.previousTime!=frame->tick||frame->gameFrame<0||
    frame->gameFrame==INT_MAX||level.framenum!=frame->gameFrame+1||
    (frame->frame&&(frame->frame==UINT64_MAX||generation!=frame->frame+1)))return 0;
 const int64_t delta=(int64_t)now-frame->tick;
 /* At map handoff the last settling call increments svs.time by 100;
  * SV_Frame increments it by another frameMsec before GAME_RUN_FRAME. */
 if(delta==150)G_Printf("[Foley cadence] actual adjacent GAME frames %d..%d times %d..%d generation=%llu\n",frame->gameFrame,level.framenum,frame->tick,now,(unsigned long long)generation);
 return delta==50||delta==100||delta==150;
}
/* Open one transaction per partial step so a notetrack can change the live
 * tree before GAME starts the next step with the same dt. */
static int ActorXAnimFrameStart(C1FaceFrameCall *call,c1XAnimTxn_t *tx) {
 C1ActorXAnim *owner=ActorMapClockFrame(call)?
     cod1ActorXAnim+call->lease.actorIndex:ActorXAnimAcquire(call->tree);
 if(!owner || !C1XAnimStart(tx,&owner->tree))return 0;
 call->xanim=tx;
 return 1;
}

/* Begin and Step edit or retire existing rows. The committed native row is
 * the rollback image. The numeric view is exposed only inside this closed
 * section, after the final reentrant callback. No second journal is needed. */
static void ActorXAnimFrameMirror(C1GARecord *r,const c1XAnimTxn_t *tx,int proposed) {
 const c1atl14Node_t emptyNode={0,0,0,0,0,1,0,0};
 const c1afl14State_t emptyFlag={0,-1,0,0};
 unsigned i;
 for(i=0;i<tx->count;i++) {
  const c1XAnimChange_t *edit=tx->changes+i;
  unsigned n=edit->ordinal;
  const c1XAnimRow_t *row=proposed?(edit->present?&edit->row:NULL):C1XAnimGet(tx->tree,n);
  r->nodes[n]=row?row->server:emptyNode;
  r->notify->flags[n]=row?row->flag:emptyFlag;
 }
}

/* Clock-only request after the owner has validated its step and packet.
 * No pending receipt may be retired by the exchange. No callbacks here. */
static int ActorReserveClock(C1GARecord *r,uint64_t frame,c1XAnimTxn_t *tx) {
    unsigned i;
    /* One final owner check. Apply validates clock registrations in
     * the same pass that records the touched cells, without callbacks. */
    if(!ActorReserveApply(r,frame,tx,1))return 0;
    ActorXAnimFrameMirror(r,tx,0);
    for(i=0;i<tx->count;i++)if(!tx->changes[i].present) {
        unsigned n=tx->changes[i].ordinal;
        (void)ActorGenericNameSet(r,n,NULL,0);
        r->notify->generation[n]=0;
        r->notify->pendingTick[n]=0;
    }
    ActorPredictionAdvance(r,cod1ActorReserve.owner);
    return 1;
}

static int ActorXAnimFrameCommit(C1FaceFrameCall *c,const C1FaceFrame *next,c1XAnimTxn_t *tx,int zeroNotes) {
 C1GARecord *r=cod1GenericActors+c->lease.actorIndex;
 unsigned i;int previous,map;
 /* Capture the callback identity before it runs. A foreign provider may
  * rewrite the call, including its current function and context. */
 const void*checked=ActorMapClockInput(c);
 if(!ActorFaceFrameReadCurrent(c) || tx->failed || tx->revision!=tx->tree->revision||
#if defined(COD1_ACTOR_FACE_BATCH) && COD1_ACTOR_FACE_BATCH
    !ActorFaceFrameCanPublish(c,next))return 0;
#else
    next->count>sizeof(next->notes)/sizeof(next->notes[0]))return 0;
#endif
 checked=ActorMapClockCommitOwner(c,checked);
 map=ActorMapClockFrameAfter(c,checked);
 if(map&&!ActorMapClockChanges(c,tx,checked))return 0;
 for(i=0;i<tx->count;i++){
  const c1XAnimChange_t *e=tx->changes+i;
  if(!e->present && r->notify->pending[e->ordinal])return 0;
 }
 if(map&&!G_Cod1ActorReserveSettled()){
  /* 1EEB0 can step after a predicting MAIN yields to a note relay.
   * Keep the original frame preparation. Validate and journal the
   * sparse rows before mirroring them into GAME, without a VM call. */
  if(next->tick!=r->tick||next->frame!=cod1ActorReserve.phase.selectedFrame||
     !ActorReserveExchange(r,next->frame,tx,1))return 0;
  ActorXAnimFrameMirror(r,tx,0);
 }else{
  previous=r->tick;
  r->tick=next->tick;
  ActorXAnimFrameMirror(r,tx,1);
  if((!map&&!ActorFaceFrameClosureNative(r,tx)) || !C1XAnimApply(tx)){
   ActorXAnimFrameMirror(r,tx,0);
   r->tick=previous;
   return 0;
  }
 }
 /* A retired row releases its registration. A queued face packet already
  * owns its strings and generation; a legacy pending receipt fenced above
  * retains the row until consumed. All operations below are infallible. */
 for(i=0;i<tx->count;i++)if(!tx->changes[i].present){
  unsigned n=tx->changes[i].ordinal;
  ActorGenericNameSet(r,n,NULL,0);
  r->notify->generation[n]=0;
  r->notify->pendingTick[n]=0;
 }
 ActorFaceFramePublishClock(c,next,zeroNotes);
 if(map){
  cod1MapTrees.projection[c->lease.actorIndex].record=r->revision;
  cod1MapTrees.projection[c->lease.actorIndex].tree=tx->tree->revision;
 }else ActorXAnimAcceptMetadata(r,c->saved.revision);
 return 1;
}

static int ActorXAnimRunFrame(C1FaceFrameCall *c,C1FaceFrame *next,float dt,int step,int zeroNotes) {
 c1XAnimTxn_t tx={0};
 int ok=ActorXAnimFrameStart(c,&tx) &&
        (step?ActorXAnimFrameAdvance(c->tree,next,dt,&tx):C1XAnimBegin(&tx,dt)) &&
        ActorXAnimFrameCommit(c,next,&tx,zeroNotes);
 c->xanim=NULL;
 C1XAnimDiscard(&tx);
 return ok;
}

/* current() may inspect or retire this actor. Supply its old state until it
 * returns. The closure below only reads map and actor state. In this closed
 * section the sparse exchange is reversible, and no callback can see it. */
static int ActorFaceClockCommit(C1FaceFrameCall *c,const C1FaceFrame *next,c1ClockChanges_t *changes,int tick){
 C1GARecord *owner;int oldTick,current;
 /* Nested host queries reject output buffers overlapping this proposal.
  * No more entries can be added, so both ranges stay fixed across current. */
 cod1GenericOperation.stage=changes;cod1GenericOperation.bytes=sizeof(*changes);
 cod1GenericOperation.notifyStage=changes->entries;
 cod1GenericOperation.notifyBytes=changes->capacity*sizeof(*changes->entries);
 current=ActorFaceFrameReadCurrent(c);
 cod1GenericOperation.stage=NULL;cod1GenericOperation.bytes=0;
 cod1GenericOperation.notifyStage=NULL;cod1GenericOperation.notifyBytes=0;
 if(!current)return 0;
 owner=cod1GenericActors+c->lease.actorIndex;
#if defined(COD1_ACTOR_FACE_BATCH) && COD1_ACTOR_FACE_BATCH
 if(!ActorFaceFrameCanPublish(c,next))return 0;
#endif
 oldTick=owner->tick;owner->tick=tick;
 C1ClockExchange(changes,owner->nodes,owner->notify->flags);
 if(!ActorFaceFrameClosureInner(owner)){
  C1ClockExchange(changes,owner->nodes,owner->notify->flags);
  owner->tick=oldTick;return 0;
 }
 ActorFaceFramePublish(c,next);
 return 1;
}
int G_Cod1ActorFaceFrameBegin(const GscEntityRef*input,int now,uint64_t generation,int(*current)(void*),void*ctx){
 C1FaceFrameCall*c=ActorFaceFrameRead(input,now,current,ctx);C1FaceFrame next;c1ClockChanges_t changes;float dt;int ok=0;if(!c)return 0;
 if(!c->frame.selected||c->frame.open||c->frame.count||!generation||generation<=c->frame.frame||c->saved.tick!=c->frame.tick||!ActorFrameCadence(&c->frame,now,generation)||!ActorGenericDt(50,&dt))goto done;
#if defined(COD1_ACTOR_FACE_BATCH) && COD1_ACTOR_FACE_BATCH
 int zeroNotes=0;
 ActorFaceFrameProposal(&next,c);
#else
 int zeroNotes=ActorFaceFrameProposal(&next,&c->frame);
#endif
 next.open=1;next.done=0;next.suppressed=0;next.tick=now;next.frame=generation;if(next.scripted)next.gameFrame=level.framenum;
 if(ActorMapClockCallBound(c)&&!ActorFaceFrameReadCurrent(c))goto done;
 if(cod1NativeAnimEnabled||ActorMapClockFrame(c))ok=ActorXAnimRunFrame(c,&next,dt,0,zeroNotes);
 else {
#if !defined(COD1_ACTOR_FACE_BATCH) || !COD1_ACTOR_FACE_BATCH
  if(zeroNotes)memset(next.notes,0,sizeof(next.notes));
#endif
  memset(&changes,0,sizeof(changes));
  ok=C1AFW601_Project(cod1GenericDefinitions,c->tree->nodes,C1GA_COUNT,dt,&changes) &&
     ActorFaceClockCommit(c,&next,&changes,now);
  C1ClockDispose(&changes);
 }
 done:ActorFaceFrameLeave(c);return ok;
}
static int ActorFaceFrameAdvanceLeaf(unsigned ordinal,c1atl14Node_t *node,c1afl14State_t *flag,float dt,int notify,c1anc14Step_t*out){
 int face=ActorFaceLeafIndex(ordinal),shuffle=ActorGenericShuffleIndex(cod1GenericNames[ordinal].name);const c1anm14Metadata_t*m;unsigned event;
 if(face>=0){m=cod1FaceResources.metadata+face;return m->loop?C1ANC14_AdvanceLoopEnd(node,flag,m->notes,m->frequency,dt,1,notify,out):C1ANC14_Advance(node,flag,m->notes,m->count,m->frequency,0,dt,1,notify,out);}
 if(shuffle>=0){const c1ar14Root_t*root=cod1GenericUnmountedBank.root[shuffle];c1afl14State_t flags=*flag;float frequency;
  if(flags.token||root->noteCount)return 0;
  /* Precomputed validated resource frequency, same PC53 checkpoint as loader. */
  {c1anm14Metadata_t metadata;if(!C1ANM14_Build(root,&metadata))return 0;frequency=metadata.frequency;}
  return C1AFC14_Advance(node,&flags,frequency,root->flags&1,dt,1,0,&event);
 }
 return C1AL14_Index(cod1GenericNames[ordinal].name)>=0;
}
static int ActorFaceFrameAdvanceNode(const C1GARecord *r,unsigned ordinal,float dt,int notify,c1anc14Step_t *out,c1ClockChanges_t *changes){
 c1atl14Node_t node=*C1ClockNode(changes,r->nodes,ordinal);
 c1afl14State_t flag=*C1ClockFlag(changes,r->notify->flags,ordinal);
 if(!ActorFaceFrameAdvanceLeaf(ordinal,&node,&flag,dt,notify,out))return 0;
 return C1ClockWriteNode(changes,r->nodes,ordinal,&node)&&C1ClockWriteFlag(changes,r->notify->flags,ordinal,&flag);
}
int G_Cod1ActorFaceFrameStep(const GscEntityRef*input,int now,uint64_t generation,int*resume,int(*current)(void*),void*ctx){
 C1FaceFrameCall*c;C1FaceFrame next;c1ClockChanges_t changes;c1anc14Step_t step,other;unsigned i,j,lead=0;float dt;int ok=0;
 /* Check both private ranges and their overlap before entering the provider. */
 if(!resume||!ActorGoalBuffers(input,input?sizeof(*input):0,resume,sizeof(*resume),NULL,0))return 0;
 c=ActorFaceFrameRead(input,now,current,ctx);if(!c)return 0;
 if(!c->frame.selected||!c->frame.open||c->frame.done||c->frame.count||!generation||generation!=c->frame.frame||c->saved.tick!=now||!ActorGenericDt(50,&dt))goto done;
#if defined(COD1_ACTOR_FACE_BATCH) && COD1_ACTOR_FACE_BATCH
 int zeroNotes=0;
 ActorFaceFrameProposal(&next,c);
#else
 int zeroNotes=ActorFaceFrameProposal(&next,&c->frame);
#endif
 if(cod1NativeAnimEnabled||ActorMapClockFrame(c)){
  ok=ActorXAnimRunFrame(c,&next,dt,1,zeroNotes);
  if(ok)*resume=next.done?0:1;
  goto done;
 }
#if !defined(COD1_ACTOR_FACE_BATCH) || !COD1_ACTOR_FACE_BATCH
 if(zeroNotes)memset(next.notes,0,sizeof(next.notes));
#endif
 memset(&changes,0,sizeof(changes));memset(&step,0,sizeof(step));step.usedDt=dt;
 if(ActorGeneralClockActive(c->tree)){
  if(!ActorLocomotionFrameAdvance(c->tree,&next,dt,&changes))goto legacyDone;
  if(!ActorFaceClockCommit(c,&next,&changes,now))goto legacyDone;
  *resume=next.done?0:1;ok=1;goto legacyDone;
 }
 if(c->frame.scripted&&(ActorStandingBody(c->tree)||!ActorRunnerFaceOwner(c->tree))){
  if(!ActorScriptedFrameAdvance(c->tree,&next,dt,&changes))goto legacyDone;
  if(!ActorFaceClockCommit(c,&next,&changes,now))goto legacyDone;*resume=next.done?0:1;ok=1;goto legacyDone;
 }
 for(i=1;i<C1GA_COUNT;i++)if(c->tree->notify->flags[i].token){if(lead||ActorFaceLeafIndex(i)<0)goto legacyDone;lead=i;}
 if(lead&&!ActorFaceFrameAdvanceNode(c->tree,lead,dt,1,&step,&changes))goto legacyDone;
 for(i=1;i<C1GA_COUNT;i++)if(i!=lead&&!cod1GenericDefinitions[i].children&&(c->tree->nodes[i].currentWeight||c->tree->nodes[i].goalWeight))if(!ActorFaceFrameAdvanceNode(c->tree,i,step.usedDt,0,&other,&changes))goto legacyDone;
 if(step.count){const c1anm14Metadata_t*m=cod1FaceResources.metadata+ActorFaceLeafIndex(lead);
  for(j=0;j<step.count;j++){cod1ActorFaceNote_t*q=next.notes+j;memset(q,0,sizeof(*q));q->entity=c->owner;q->runtime=c->saved.runtime;q->catalog=c->saved.catalog;q->owner_identity=c->saved.notify->ownerIdentity;q->generation=c->saved.notify->generation[lead];q->frame_generation=generation;q->ordinal=lead;q->produced_ms=now;memcpy(q->event,ActorGenericName(&c->saved,lead),64);if(!C1ANM14_Resolve(m,step.payload[j],q->payload))goto legacyDone;}
 }
 next.count=step.count;next.done=step.resume?0:1;if(next.done&&!next.count)next.open=0;
 if(!ActorFaceClockCommit(c,&next,&changes,now))goto legacyDone;*resume=(int)step.resume;ok=1;
 legacyDone:C1ClockDispose(&changes);
 done:ActorFaceFrameLeave(c);return ok;
}
static void ActorFaceFramePoison(C1FaceFrameCall*c){C1FaceFrame*f=cod1FaceFrames+c->lease.actorIndex;
 /* An external recipient may already have accepted an effect. Never retry it
  * after an invalid callback, and never poison a newly allocated actor owner. */
 if(f->selected&&f->identity==c->frame.identity&&f->frame==c->frame.frame&&f->runtime==c->frame.runtime&&f->catalog==c->frame.catalog&&!memcmp(&f->lease,&c->lease,sizeof(c->lease))){f->poisoned=1;f->open=f->count=f->nextNote=0;
#if defined(COD1_ACTOR_FACE_BATCH) && COD1_ACTOR_FACE_BATCH
  ActorFaceQueueClear(c->lease.actorIndex);f->batch=0;f->notes=NULL;
#else
  memset(f->notes,0,sizeof(f->notes));
#endif
 }
}
int G_Cod1ActorFaceFrameDrain(const GscEntityRef*input,int now,uint64_t generation,int(*current)(void*),cod1ActorFaceNoteCallback deliver,void*ctx){
 C1FaceFrameCall*c;C1FaceFrame next;cod1ActorFaceNote_t packet,copy;unsigned i;int accepted,ok=0;
 if(!deliver)return 0;c=ActorFaceFrameRead(input,now,current,ctx);if(!c)return 0;
 if(!c->frame.selected||!c->frame.open||!generation||generation!=c->frame.frame||c->saved.tick!=now)goto done;
 next=c->frame;
 for(i=next.nextNote;i<next.count;i++){packet=next.notes[i];copy=packet;
  if(!ActorFaceFrameReadCurrent(c))goto done;
  accepted=deliver(ctx,&packet);
  if(accepted!=1){if(memcmp(&packet,&copy,sizeof(packet))||!ActorFaceFrameFence(c))ActorFaceFramePoison(c);goto done;}
  if(memcmp(&packet,&copy,sizeof(packet))||!ActorFaceFrameFence(c)){ActorFaceFramePoison(c);goto done;}
  /* Accepted receipts are consumed immediately. A later external refusal must
   * never cause this already delivered notification to be delivered twice. */
#if defined(COD1_ACTOR_FACE_BATCH) && COD1_ACTOR_FACE_BATCH
  memset(cod1FaceFrames[c->lease.actorIndex].notes+i,0,sizeof(packet));
  memset(c->packets.item+i,0,sizeof(packet));
  cod1FaceFrames[c->lease.actorIndex].nextNote=i+1;c->frame.nextNote=i+1;
#else
  memset(cod1FaceFrames[c->lease.actorIndex].notes+i,0,sizeof(packet));c->frame.notes[i]=cod1FaceFrames[c->lease.actorIndex].notes[i];cod1FaceFrames[c->lease.actorIndex].nextNote=i+1;c->frame.nextNote=i+1;
#endif
 }
#if defined(COD1_ACTOR_FACE_BATCH) && COD1_ACTOR_FACE_BATCH
 next.notes=NULL;next.batch=0;
#else
 memset(next.notes,0,sizeof(next.notes));
#endif
 next.count=next.nextNote=0;if(next.done)next.open=0;
 ok=ActorFaceFrameCommitMetadata(c,&next);
 done:ActorFaceFrameLeave(c);return ok;
}
