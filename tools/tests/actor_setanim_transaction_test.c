/* Typed GAME Invoke -> Transaction -> Core on actual GAME records and original
 * 2078-ordinal ATR. Selected mutators, clone pool, XAnim journals and arithmetic
 * are production. Controller/current/resource/frame admission are fixtures;
 * mounted/detached clocks and VM/Session marshalling are not executed. */
#include <stdio.h>
#include <stdlib.h>
#include <stdint.h>
#include <string.h>
#include <stdarg.h>
#include <inttypes.h>
typedef struct {uint64_t allocations,allocatedBytes,frees,copies,copiedBytes,clones,cloneBytes,poolHits,poolMisses;
    uint64_t reallocations,reallocatedBytes;
    uint64_t imports,importRows,stages,journalCells,ordinaryCommits,specializedCommits,denseStages,denseGuardRows;
    uint64_t bufferChecks,leaseChecks,callbacks,invokes,accepted;} SACounters;
static SACounters saCounts;static unsigned saObserve=1,saCloneDepth;
#ifdef ACTOR_FLOAT_QUERY_TIMING
#define SACOUNT(field,n) ((void)0)
#else
#define SACOUNT(field,n) (saCounts.field+=(uint64_t)(n))
#endif
static void *SAMalloc(size_t n){void *p=malloc(n);if(p){SACOUNT(allocations,1);SACOUNT(allocatedBytes,n);}return p;}
static void *SACalloc(size_t n,size_t width){void *p=calloc(n,width);if(p){SACOUNT(allocations,1);SACOUNT(allocatedBytes,n*width);}return p;}
static void *SARealloc(void *old,size_t n){void *p=realloc(old,n);SACOUNT(reallocations,1);SACOUNT(reallocatedBytes,n);return p;}
static void SAFree(void *p){if(p)SACOUNT(frees,1);free(p);}
static void *SACopy(void *a,const void *b,size_t n){SACOUNT(copies,1);SACOUNT(copiedBytes,n);
#ifndef ACTOR_FLOAT_QUERY_TIMING
    if(saCloneDepth)SACOUNT(cloneBytes,n);
#endif
    return memcpy(a,b,n);}
#define main ActorFloatFixtureMain
#include "actor_float_query_test.c"
#undef main
#include "actor_setanim_profile.h"
#define malloc SAMalloc
#define calloc SACalloc
#define free SAFree
#define realloc SARealloc
#define memcpy SACopy
#include "../../src/game/bg_cod1_turret_resources.h"
#include "../../src/qcommon/cod1_actor_generic_flagged14.h"
#include "../../src/qcommon/cod1_actor_turret_tree14.h"
#include "../../src/qcommon/cod1_actor_face_unmounted14_defs.h"
#define ActorGenericClone SAOriginalClone
#include "setanim_layout.inc"
#undef ActorGenericClone
#include "setanim_names.inc"
static unsigned saMode,saResourceReady=1,saFrameReady=1,saBrokerAllowed=1,saBranchTarget;
vmCvar_t g_debugMove;
static int ActorGenericPrivate(const void*,size_t);
const GscActorGoalHost *G_Cod1ActorGoalHost(void){static const GscActorGoalHost host={0};return &host;}
int G_Cod1EntityStorageProtected(const void *p,size_t n){if(!n)return 0;return ActorGenericPrivate(p,n);}
#define EYECOUNT SACOUNT
#include "actor_eye_goals.inc"
#undef EYECOUNT
static int ActorGoalBuffers(const void *p,size_t n,void *out,size_t bytes,char *error,size_t size){int ok;
    SAP_ENTER(SAP_GOAL);ok=SAObservedGoalBuffers(p,n,out,bytes,error,size);SAP_LEAVE(SAP_GOAL);return ok;}
void QDECL G_Error(const char *format,...){(void)format;fputs("GAME G_Error\n",stderr);exit(1);}
void QDECL G_DPrintf(const char *format,...){(void)format;}
int QDECL Q_stricmp(const char *a,const char *b){return _stricmp(a,b);}
static unsigned char *saATR;static size_t saATRBytes;
static const void *cod1TurretAnimationATR[2];static size_t cod1TurretAnimationATRBytes[2];
static uint64_t cod1TurretAnimationReceipt=19;
int trap_Cvar_VariableIntegerValue(const char *name){return !strcmp(name,"g_cod1NativeAnimTree")?1:0;}
static int TurretAnimationBanks(void){return saResourceReady!=0;}
#define Cod1ModelStringOverlap ActorOverlap
#define GSC_RUNTIME_CALLOC SACalloc
#define GSC_RUNTIME_FREE SAFree
#define str_copy(out,n,text) snprintf(out,n,"%s",text)
#include "../../src/game/cod1_gsc/gsc_animation_catalog.inc"
#undef str_copy
#define ActorXAnimStageCommand SAOriginalStage
#define ActorXAnimPublishCommand SAOriginalPublish
#include "setanim_xanim.inc"
#undef ActorXAnimStageCommand
#undef ActorXAnimPublishCommand
static C1ActorXAnim *ActorXAnimAcquire(const C1GARecord *r){C1ActorXAnim *result;int imported;
    if(!r||!r->notify||r->lease.actorIndex>=COD1_ACTOR_CAPACITY)return SAOriginalAcquire(r);
    imported=!cod1ActorXAnim[r->lease.actorIndex].importChecked||cod1ActorXAnim[r->lease.actorIndex].importedRevision!=r->revision||
        cod1ActorXAnim[r->lease.actorIndex].identity!=r->notify->ownerIdentity||
        memcmp(&cod1ActorXAnim[r->lease.actorIndex].lease,&r->lease,sizeof(r->lease));
    result=SAOriginalAcquire(r);if(result&&imported){SACOUNT(imports,1);SACOUNT(importRows,C1GA_COUNT);}return result;
}
static int ActorXAnimStageCommand(C1ActorXAnimCommand *edit,const c1XAnimCommand_t *cmd,const c1anm14Metadata_t *const *metadata){
    int ok;SAP_ENTER(SAP_JOURNAL);ok=SAOriginalStage(edit,cmd,metadata);SAP_LEAVE(SAP_JOURNAL);SACOUNT(stages,1);if(ok)SACOUNT(journalCells,edit->tx.count);return ok;}
static int ActorXAnimPublishCommand(C1ActorXAnimCommand *edit){int ok;SAP_ENTER(SAP_COMMIT);ok=SAOriginalPublish(edit);SAP_LEAVE(SAP_COMMIT);if(ok)SACOUNT(ordinaryCommits,1);return ok;}
static int ActorGenericClone(C1GARecord *stage,const C1GARecord *old){c1atl14Node_t *first=actorClonePool[0].nodes,*second=actorClonePool[1].nodes;int ok;
    SACOUNT(clones,1);
#ifndef ACTOR_FLOAT_QUERY_TIMING
    ++saCloneDepth;
#endif
    ok=SAOriginalClone(stage,old);
#ifndef ACTOR_FLOAT_QUERY_TIMING
    --saCloneDepth;
#endif
    if(ok){if(stage->nodes==first||stage->nodes==second)SACOUNT(poolHits,1);else SACOUNT(poolMisses,1);}return ok;
}
static int ActorLocomotionPrivate(const void *p,size_t n){return ActorOverlap(p,n,&cod1LocoResources,sizeof(cod1LocoResources));}
static int ActorFacePrivate(const void *p,size_t n){(void)p;(void)n;return 0;}
static int ActorGenericClipRanges(const void *p,size_t n,TurretClipExtent *extent){(void)p;(void)n;(void)extent;return 0;}
#define ActorGenericPrivate SAOriginalPrivate
#include "setanim_ActorGenericPrivate.inc"
#undef ActorGenericPrivate
static int ActorGenericPrivate(const void *p,size_t n){int ok;SAP_ENTER(SAP_PRIVATE);ok=SAOriginalPrivate(p,n);SAP_LEAVE(SAP_PRIVATE);return ok;}
static int ActorScriptedClockSelected(unsigned i){return i<COD1_ACTOR_CAPACITY;}
static int ActorFaceClockSelected(unsigned i){(void)i;return 0;}
/* This retained fixture has no early live Session phase. It grants no
 * pre-clock write authority; the dedicated phase-command test composes the
 * real validator with explicit phase/resource leaves instead. */
static int ActorPhaseCommandBegin(const C1GARecord*r,int n,C1ActorPhaseCommand*out){(void)r;(void)n;(void)out;return 0;}
static int ActorPhaseCommandCurrent(const C1GARecord*r,int n,const C1ActorPhaseCommand*c){(void)r;(void)n;(void)c;return 0;}
static int ActorLocomotionReady(uint64_t epoch){return saResourceReady&&epoch==cod1EntityEpoch;}
static int ActorOrdinaryClockOwner(const C1GARecord *r){return r&&saMode!=1;}
static int ActorLocomotionTarget(unsigned n){return saMode!=1&&n<C1GA_COUNT&&(cod1LocoResources.metadata[n]!=NULL||n==saBranchTarget);}
static int ActorAimTarget(unsigned n){(void)n;return 0;}
static int ActorAimFaceLeaf(unsigned n){(void)n;return 0;}
static int ActorGeneralClockActive(const C1GARecord *r){(void)r;return 0;}
static int ActorGeneralClockActiveView(const C1GARecord *r,const C1ActorXAnimView *v){(void)r;(void)v;return 1;}
static int ActorJumperTreeLeaf(const C1GARecord *r,unsigned n){(void)r;(void)n;return 0;}
static const c1ar14Root_t *ActorLocomotionRoot(unsigned n){return saResourceReady&&n<C1GA_COUNT?cod1LocoResources.leaf[n].root:NULL;}
static const c1ar14Root_t *ActorScriptedRoot(unsigned n){return ActorLocomotionRoot(n);}
static const c1ar14Root_t *ActorFaceRoot(unsigned n){return ActorLocomotionRoot(n);}
static int ActorFaceLeafIndex(unsigned n){(void)n;return -1;}
static int ActorScriptedIndex(unsigned n){(void)n;return -1;}
static int ActorFaceTreeValid(const c1atl14Node_t *nodes){return C1AGT14_Valid(cod1GenericDefinitions,nodes,C1GA_COUNT);}
static int ActorFaceFrameCanMutate(const C1GARecord *r,int face,int commit){(void)r;(void)commit;return saFrameReady&&!face;}
static int ActorFaceFrameCanMutateProposal(const C1GARecord *r,int face,const c1XAnimTxn_t *tx){return r&&tx&&saFrameReady&&!face;}
static void ActorFaceFrameFinishSelection(const C1GARecord *r,int face){CHECK(r&&!face);}
static int ActorRunnerFaceOwner(const C1GARecord *r){(void)r;return 0;}
static int ActorOwnedEyeResetBody(const C1GARecord *r,unsigned *n){(void)r;(void)n;return 0;}
static int ActorSpeakingFaceLeaf(unsigned n){(void)n;return 0;}
static int ActorFaceMutate(C1GARecord *r,void *q){(void)r;(void)q;return 0;}
static int ActorScriptedMutate(C1GARecord *r,void *q){(void)r;(void)q;return 0;}
static int ActorFaceCommandCanStage(const C1GARecord *r,const void *q){(void)r;(void)q;return 0;}
static int ActorFaceCommandCurrent(const C1ActorXAnimCommand *c){(void)c;return 0;}
static int ActorControllerGenericSourceEnter(const GscEntityRef *r,uint64_t runtime,uint64_t catalog,int now,const void *p,size_t n,int(*current)(void*),void *ctx,const void *q,int kind){(void)r;(void)runtime;(void)catalog;(void)now;(void)p;(void)n;(void)current;(void)ctx;(void)q;(void)kind;return 0;}
static int ActorControllerForeignMutationAllowed(void){return saBrokerAllowed;}
static int ActorControllerGenericSourceCurrent(void *ctx){(void)ctx;return 0;}
static void *ActorControllerGenericSourceContext(void){return NULL;}
static int ActorControllerGenericSourceFinish(int owned,int ok){CHECK(!owned);return ok;}
int MapCommandSessionTake(const GscActorAnimationRequest *q,int(*f)(void*),void *ctx){(void)q;(void)f;(void)ctx;return 0;}
int R243CommandSessionTake(const GscActorAnimationRequest *q,int(*f)(void*),void *ctx){(void)q;(void)f;(void)ctx;return 0;}
static int TurretAnimationActorRead(const C1TRecord *gun,int now,c1att14Tree_t trees[2],int *selected){(void)gun;(void)now;(void)trees;(void)selected;return -1;}
static int TurretAnimationActorCommit(C1TRecord *gun,int now,const c1att14Tree_t before[2],const c1att14Tree_t after[2]){(void)gun;(void)now;(void)before;(void)after;return 0;}
static int ActorGenericMutate(C1GARecord*,void*);
static int ActorGenericBinding(const GscAnimationLengthRequest*,uint64_t);
static int ActorGenericNamedPending(const C1GARecord*);
#include "setanim_ActorGenericDt.inc"
#include "setanim_ActorGenericBuild.inc"
#include "setanim_ActorGenericFresh.inc"
#include "setanim_ActorGenericOrdinal.inc"
#include "setanim_ActorGenericShuffleIndex.inc"
#include "setanim_ActorGenericMGMap.inc"
#include "setanim_ActorDismountTrees.inc"
#include "setanim_ActorGenericBinding.inc"
#include "setanim_named.inc"
#include "setanim_ActorLocomotionFourInactive.inc"
#include "setanim_ActorLocomotionClosureView.inc"
#include "setanim_ActorLocomotionClosure.inc"
#include "setanim_ActorSpecializedSetCanStage.inc"
#include "setanim_ActorSpecializedSetCurrent.inc"
#include "setanim_ActorXAnimStageSpecializedSet.inc"
#define ActorLocomotionCommandClosure SAOriginalOrdinaryClosure
#include "setanim_ActorLocomotionCommandClosure.inc"
#undef ActorLocomotionCommandClosure
static int ActorLocomotionCommandClosure(const C1GARecord *r,C1ActorXAnimCommand *edit){int ok;
    SAD_ENTER(SAD_CLOSURE);ok=SAOriginalOrdinaryClosure(r,edit);SAD_LEAVE(SAD_CLOSURE);return ok;}
#include "setanim_ActorLocomotionMutate.inc"
#include "setanim_ActorIndependentIdleLook.inc"
#include "setanim_ActorIndependentNamedKnob.inc"
#include "setanim_ActorIndependentNamedSet.inc"
#define ActorGenericMutate SAOriginalMutate
#include "setanim_ActorGenericMutate.inc"
#undef ActorGenericMutate
static int ActorGenericMutate(C1GARecord *r,void *q){if(!cod1GenericOperation.command||!cod1GenericOperation.command->direct){SACOUNT(denseStages,1);SACOUNT(denseGuardRows,C1GA_COUNT-1);}return SAOriginalMutate(r,q);}
#include "setanim_ActorGenericActiveAssets.inc"
#define ActorXAnimFinishSpecialized SAOriginalFinish
#include "setanim_ActorXAnimFinishSpecialized.inc"
#undef ActorXAnimFinishSpecialized
static int ActorXAnimFinishSpecialized(C1ActorXAnimCommand *c,int face,unsigned map[2][25]){int ok;SAP_ENTER(SAP_COMMIT);ok=SAOriginalFinish(c,face,map);SAP_LEAVE(SAP_COMMIT);if(ok)SACOUNT(specializedCommits,1);return ok;}
#ifdef SETANIM_STANDALONE_LOOK
#include "../../src/game/bg_cod1_actor_look14.h"
#include "setanim_look.inc"
/* ActorFaceClockSelected and ActorPhaseCommandBegin both reject this lane. */
static int ActorFaceFrameClosure(const C1GARecord*r){(void)r;abort();return 0;}
#endif
#define ActorGenericTransactionCore SAOriginalCore
#include "setanim_ActorGenericTransactionCore.inc"
#undef ActorGenericTransactionCore
static int ActorGenericTransactionCore(const GscEntityRef *ref,uint64_t runtime,uint64_t catalog,int now,
 const void *borrowed,size_t bytes,char *error,size_t cap,int(*current)(void*),void *ctx,
 int(*mutate)(C1GARecord*,void*),void *user,int vmAnimationCommand){int ok;SAD_ENTER(SAD_RESIDUAL);
    ok=SAOriginalCore(ref,runtime,catalog,now,borrowed,bytes,error,cap,current,ctx,mutate,user,vmAnimationCommand);
    SAD_LEAVE(SAD_RESIDUAL);return ok;}
#include "setanim_ActorGenericTransaction.inc"
#include "setanim_ActorGenericInvoke.inc"
static void ActorSharedDObjReset(void){}
static void ActorLocomotionReset(void){++cod1LocoResources.revision;}
static void ActorFaceReset(void){}
#include "setanim_ActorGenericReset.inc"
#undef memcpy
#undef malloc
#undef calloc
#undef free
#undef realloc

static c1ar14Root_t *saRoots[5];static c1anm14Metadata_t saMetadata[5];static unsigned saTargets[5],saCases,saCallback,saInject,saFault,saNested,saRawResourceFault;
static GscActorAnimationRequest saRequest;static char saError[256];
static float saBlend=.125f;
static void *SAReadFile(const char *name,size_t *bytes){FILE *f=fopen(name,"rb");long n;void *p;CHECK(f&&!fseek(f,0,SEEK_END)&&(n=ftell(f))>0&&!fseek(f,0,SEEK_SET));p=malloc((size_t)n);CHECK(p&&fread(p,1,(size_t)n,f)==(size_t)n&&!fclose(f));*bytes=(size_t)n;return p;}
static void SAAssets(void){unsigned i;char path[32];size_t n;void *p;saATR=SAReadFile("generic_human.atr",&saATRBytes);cod1TurretAnimationATR[0]=saATR;cod1TurretAnimationATRBytes[0]=saATRBytes;
    Setup(1,0,R243_ACTOR_FLOAT_PATH);
    CHECK(ActorGenericBuild()&&cod1GenericTopology.count==C1GA_COUNT);
    for(i=0;i<5;++i){sprintf(path,"%u.clip",i);p=SAReadFile(path,&n);CHECK(C1AR14_Decode(p,n,saRoots+i)&&C1ANM14_Build(saRoots[i],saMetadata+i));free(p);}
    for(i=0;i<C1AFU14_NODES;++i)if(c1afu14Definitions[i].leaf>=42){unsigned f=(unsigned)c1afu14Definitions[i].leaf-42;CHECK(f<5);saTargets[f]=c1afu14Definitions[i].ordinal;
        cod1LocoResources.leaf[saTargets[f]].root=saRoots[f];cod1LocoResources.metadata[saTargets[f]]=saMetadata+f;}
    cod1LocoResources.epoch=77;cod1LocoResources.revision=9;
    saBranchTarget=cod1GenericDefinitions[saTargets[0]].parent;
}
static void SACleanup(void){unsigned i;for(i=0;i<COD1_ACTOR_CAPACITY;++i){ActorXAnimRetire(i);ActorGenericFreeOwned(cod1GenericActors+i);memset(cod1GenericActors+i,0,sizeof(*cod1GenericActors));}ActorClonePoolClear();memset(&cod1GenericOperation,0,sizeof(cod1GenericOperation));}
static void SAWorld(unsigned actors,unsigned mode){unsigned i;cod1ActorLease_t lease;SACleanup();Setup(actors,0,R243_ACTOR_FLOAT_PATH);saMode=mode;saResourceReady=saFrameReady=saBrokerAllowed=1;
    if(cod1GenericTopology.count!=C1GA_COUNT){cod1GenericEpoch=0;CHECK(ActorGenericBuild());}
    cod1GenericEpoch=cod1EntityEpoch;cod1GenericReceipt=cod1TurretAnimationReceipt;cod1NativeAnimEnabled=mode!=2;
    saInject=saFault=saCallback=saNested=saRawResourceFault=0;saError[0]=0;saBlend=.125f;
    for(i=0;i<actors;++i){CHECK(ActorGoalLease(&cod1Actors[i].owner,&lease));CHECK(ActorGenericFresh(cod1GenericActors+i,&lease,71,73,level.time));
        cod1GenericActors[i].nodes[0].currentWeight=cod1GenericActors[i].nodes[0].goalWeight=1;}
}
static GscActorAnimationRequest SARequest(unsigned actor,unsigned target,float weight){GscActorAnimationRequest q={0};float f[3]={weight,saBlend,1};q.entity=cod1Actors[actor].owner;q.runtime_identity=71;q.catalog_identity=73;q.now_ms=level.time;q.method=GSC_ACTOR_ANIMATION_SET;q.precision_bits=53;
    q.animation[0].ordinal=target;q.animation[0].runtime_identity=q.runtime_identity;q.animation[0].flags=cod1GenericNames[target].flags;strcpy(q.animation[0].tree,"generic_human");strcpy(q.animation[0].name,cod1GenericNames[target].name);memcpy(q.scalar_bits,f,12);return q;}
enum {SA_REQUEST=1,SA_ACTOR,SA_ENTITY,SA_REUSE,SA_REVISION,SA_RESOURCE,SA_MAP_RESET,SA_REFUSE,SA_MAP_OWNER,SA_FRAME,SA_FAULTS};
static int SACurrent(void *ctx){unsigned actor=*(unsigned*)ctx;C1GARecord *r=cod1GenericActors+actor;SACOUNT(callbacks,1);
    if(saObserve){++saCallback;
        if(saNested==1){GscActorAnimationRequest nested=SARequest(actor,saTargets[1],.5f);saNested=2;CHECK(!ActorGenericInvoke(NULL,&nested,saError,sizeof(saError),SACurrent,ctx));}
        if(saCallback==saInject){switch(saFault){
            case SA_REQUEST:saRequest.scalar_bits[0]^=1;break;
            case SA_ACTOR:cod1Actors[actor].defaults.lifeWords[0]^=1;break;
            case SA_ENTITY:++g_entities[saRequest.entity.slot].health;break;
            case SA_REUSE:++cod1EntityGeneration[saRequest.entity.slot];break;
            case SA_REVISION:++r->revision;break;
            case SA_RESOURCE:++cod1LocoResources.revision;if(!saRawResourceFault)return 0;break;
            case SA_MAP_RESET:ActorGenericReset();break;
            case SA_REFUSE:return 0;
            case SA_MAP_OWNER:mapAuthority=0;break;
            case SA_FRAME:saFrameReady=0;break;
        }}
        if(cod1GenericOperation.commandGuard)CHECK(!ActorGoalBuffers(cod1GenericOperation.commandGuard,sizeof(*cod1GenericOperation.commandGuard),NULL,0,NULL,0));
        if(cod1GenericOperation.stage)CHECK(!ActorGoalBuffers(cod1GenericOperation.stage,cod1GenericOperation.bytes,NULL,0,NULL,0));
    }return 1;
}
static int SAInvoke(unsigned actor,unsigned target,float weight){int ok,selected;saRequest=SARequest(actor,target,weight);if(saObserve)saCallback=0;SACOUNT(invokes,1);selected=SAP_BEGIN();ok=ActorGenericInvoke(NULL,&saRequest,saError,sizeof(saError),SACurrent,&actor);SAP_END(selected);if(ok)SACOUNT(accepted,1);return ok;}
typedef struct {c1atl14Node_t nodes[C1GA_COUNT];C1GANotifyState notify;C1GANameEntry names[C1GA_COUNT];} SASnapshot;
static SASnapshot saSnapshot[2];
static void SASave(SASnapshot *out,unsigned actor){const C1GARecord *r=cod1GenericActors+actor;memset(out,0,sizeof(*out));memcpy(out->nodes,r->nodes,sizeof(out->nodes));out->notify=*r->notify;out->notify.ownerIdentity=0;memcpy(out->names,r->names,r->notify->nameCount*sizeof(*r->names));}
static void SAMatch(const SASnapshot *before,unsigned actor){SASave(saSnapshot+1,actor);CHECK(!memcmp(before,saSnapshot+1,sizeof(*before)));}
static void SARegister(unsigned actor,unsigned target){C1GARecord *r=cod1GenericActors+actor;r->notify->flags[target].token=(uint16_t)(target+1);r->notify->flags[target].cursor=0;
    r->notify->generation[target]=r->notify->serial=17;CHECK(ActorGenericNameSet(r,target,"keep",4));++r->revision;}
static void SARegistrationCases(void){unsigned mode,target=saTargets[0];c1atl14Node_t before;c1atl14Node_t client;C1ActorXAnim *owner=NULL;
    for(mode=0;mode<3;++mode){C1GARecord *r;SAWorld(1,mode);saBlend=0;CHECK(SAInvoke(0,target,.25f));r=cod1GenericActors;SARegister(0,target);before=r->nodes[target];
        if(mode!=2){owner=ActorXAnimAcquire(r);CHECK(owner&&C1XAnimPublish(&owner->tree));client=C1XAnimGet(&owner->tree,target)->client;}
        CHECK(SAInvoke(0,target,.25f));CHECK(!memcmp(&before,r->nodes+target,sizeof(before))&&!r->notify->flags[target].token&&!r->notify->generation[target]&&!r->notify->nameCount&&r->notify->serial==17);
        if(mode!=2)CHECK(!memcmp(&client,&C1XAnimGet(&owner->tree,target)->client,sizeof(client)));
        if(mode==0)SASave(saSnapshot,0);else SAMatch(saSnapshot,0);++saCases;
    }
    for(mode=0;mode<3;++mode){C1GARecord *r;SAWorld(1,mode);CHECK(SAInvoke(0,target,.25f));r=cod1GenericActors;SARegister(0,target);
        CHECK(SAInvoke(0,saBranchTarget,.5f));CHECK(r->notify->flags[target].token==target+1&&r->notify->generation[target]==17&&!strcmp(ActorGenericName(r,target),"keep"));
        if(mode==0)SASave(saSnapshot,0);else SAMatch(saSnapshot,0);++saCases;
    }
    for(mode=0;mode<3;++mode){SAWorld(1,mode);CHECK(SAInvoke(0,target,.25f));SARegister(0,target);cod1GenericActors[0].notify->pending[target]=17;cod1GenericActors[0].notify->pendingTick[target]=level.time;++cod1GenericActors[0].revision;
        SASave(saSnapshot,0);CHECK(!SAInvoke(0,target,.75f));SAMatch(saSnapshot,0);++saCases;
        SAWorld(1,mode);CHECK(SAInvoke(0,target,.25f));cod1GenericActors[0].revision=UINT64_MAX;SASave(saSnapshot,0);CHECK(!SAInvoke(0,target,.75f));SAMatch(saSnapshot,0);++saCases;
    }
    /* No authority refusal: direct paths must independently retain their
     * captured resource revision through callback 2. Dense authority is a
     * separate contract and is not assigned this private closure invariant. */
    for(mode=0;mode<2;++mode){SAWorld(1,mode);CHECK(SAInvoke(0,target,.25f));SASave(saSnapshot,0);saInject=2;saFault=SA_RESOURCE;saRawResourceFault=1;
        CHECK(!SAInvoke(0,target,.75f));SAMatch(saSnapshot,0);++saCases;}
}
static void SAInvalidCases(void){unsigned mode,i,actor=0;GscActorAnimationRequest q;
    for(mode=0;mode<3;++mode){SAWorld(1,mode);CHECK(SAInvoke(0,saTargets[0],.25f));SASave(saSnapshot,0);
        for(i=0;i<8;++i){q=SARequest(0,saTargets[0],.75f);switch(i){case 0:q.precision_bits=24;break;case 1:q.rounding=1;break;case 2:q.runtime_identity=0;break;case 3:q.catalog_identity=0;break;case 4:q.animation[0].ordinal=C1GA_COUNT;break;case 5:q.scalar_bits[0]=UINT32_C(0x7fc00000);break;case 6:q.method=999;break;case 7:q.notify[0]='x';break;}
            CHECK(!ActorGenericInvoke(NULL,&q,saError,sizeof(saError),SACurrent,&actor));SAMatch(saSnapshot,0);++saCases;}
        q=SARequest(0,saTargets[0],.75f);saBrokerAllowed=0;CHECK(!ActorGenericInvoke(NULL,&q,saError,sizeof(saError),SACurrent,&actor));SAMatch(saSnapshot,0);saBrokerAllowed=1;++saCases;
    }
}
static void SAFunctional(void){unsigned mode,fault,callback,i;uint64_t revision;
    for(mode=0;mode<3;++mode){SAWorld(1,mode);CHECK(SAInvoke(0,saTargets[0],.25f));CHECK(saCallback==2);CHECK(SAInvoke(0,saTargets[0],.75f));++saCases;
        if(mode==0)SASave(saSnapshot,0);else SAMatch(saSnapshot,0);}
    for(mode=0;mode<3;++mode)for(callback=1;callback<=2;++callback)for(fault=SA_REQUEST;fault<SA_FAULTS;++fault){
        /* The generic header is first captured after callback 1. Its revision
         * is a stale-owner guard at callback 2, not a pre-capture invariant. */
        if(fault==SA_REVISION&&callback==1)continue;
        SAWorld(1,mode);CHECK(SAInvoke(0,saTargets[0],.25f));SASave(saSnapshot,0);revision=cod1GenericActors[0].revision;saInject=callback;saFault=fault;
        CHECK(!SAInvoke(0,saTargets[0],.75f));CHECK(!cod1GenericOperation.busy&&!cod1GenericOperation.commandGuard&&!cod1GenericOperation.stage);
        if(fault!=SA_MAP_RESET){SAMatch(saSnapshot,0);CHECK(cod1GenericActors[0].revision==revision+(fault==SA_REVISION));}++saCases;
        SAWorld(1,mode);CHECK(SAInvoke(0,saTargets[0],.5f));++saCases;
    }
    for(mode=0;mode<3;++mode){SAWorld(1,mode);saNested=1;CHECK(SAInvoke(0,saTargets[0],.5f)&&saNested==2);++saCases;}
    SAWorld(32,0);for(i=0;i<32;++i){CHECK(SAInvoke(i,saTargets[0],.5f));++saCases;}
    SARegistrationCases();SAInvalidCases();
    printf("SETANIM_FUNCTIONAL original_ordinals=%u target=%u branch=%u callbacks_per_operation=2\n",C1GA_COUNT,saTargets[0],saBranchTarget);
}
static void SAPrintCounters(void){printf("SETANIM_COUNTERS {\"allocations\":%" PRIu64 ",\"allocated_bytes\":%" PRIu64 ",\"frees\":%" PRIu64 ",\"copy_calls\":%" PRIu64 ",\"copy_requested_bytes\":%" PRIu64 ",\"clones\":%" PRIu64 ",\"clone_requested_bytes\":%" PRIu64 ",\"pool_hits\":%" PRIu64 ",\"pool_misses\":%" PRIu64 ",\"completed_imports\":%" PRIu64 ",\"completed_import_rows\":%" PRIu64 ",\"command_stages\":%" PRIu64 ",\"journal_cells\":%" PRIu64 ",\"ordinary_commits\":%" PRIu64 ",\"specialized_commits\":%" PRIu64 ",\"dense_stages\":%" PRIu64 ",\"dense_guard_rows_before_mutator\":%" PRIu64 ",\"goal_buffers\":%" PRIu64 ",\"goal_leases\":%" PRIu64 ",\"current_callbacks\":%" PRIu64 ",\"invokes\":%" PRIu64 ",\"accepted\":%" PRIu64 "}\n",
    saCounts.allocations,saCounts.allocatedBytes,saCounts.frees,saCounts.copies,saCounts.copiedBytes,saCounts.clones,saCounts.cloneBytes,saCounts.poolHits,saCounts.poolMisses,saCounts.imports,saCounts.importRows,saCounts.stages,saCounts.journalCells,saCounts.ordinaryCommits,saCounts.specializedCommits,saCounts.denseStages,saCounts.denseGuardRows,saCounts.bufferChecks,saCounts.leaseChecks,saCounts.callbacks,saCounts.invokes,saCounts.accepted);
    printf("SETANIM_REALLOC {\"calls\":%" PRIu64 ",\"requested_bytes\":%" PRIu64 "}\n",saCounts.reallocations,saCounts.reallocatedBytes);}
/* Profile-only tests exercise the selected production call, never a timer
 * replacement or simplified handler. The pre-existing 193 gameplay cases and
 * counted receipts remain unchanged. */
static void SAProfileFunctional(void){unsigned i,cases=0;uint64_t before;SADetailState detailBefore;
    saObserve=traceEnabled=0;SAWorld(32,0);for(i=0;i<32;++i){CHECK(SAInvoke(i,saTargets[0],.5f));CHECK(ActorXAnimAcquire(cod1GenericActors+i));}
    SAProfileConfigure(127*34+4,32,127,3);
    SAP_SELECT(4,4);CHECK(SAInvoke(4,saTargets[0],.25f));CHECK(!saProfile.reads&&!saProfile.samples&&!saProfile.depth);++cases;
    for(i=0;i<32;++i){unsigned ordinal=3+127*i,actor=ordinal%32;SAP_SELECT(ordinal,actor);CHECK(SAInvoke(actor,saTargets[0],.75f));SAProfileCheck();}
#ifdef SETANIM_PROFILE_ENABLED
    CHECK(saProfile.samples==32&&saProfile.entries[SAP_GOAL]==3*32&&saProfile.entries[SAP_PRIVATE]==10*32&&saProfile.entries[SAP_REQUEST]==32&&saProfile.entries[SAP_ACTOR_ENTITY]==32&&saProfile.entries[SAP_JOURNAL]==32&&saProfile.entries[SAP_COMMIT]==32&&saProfile.entries[SAP_CURRENT]==2*32&&saProfile.entries[SAP_OTHER]==32);
    for(i=0;i<32;++i)CHECK(saProfile.owners[i]==1);
#ifdef SETANIM_DETAIL_ENABLED
    CHECK(saDetail.samples==32&&saDetail.entries[SAD_ENTRY]==32&&saDetail.entries[SAD_FENCE]==64&&saDetail.entries[SAD_MG_PREPARE]==32&&saDetail.entries[SAD_MG_ROWS]==32&&saDetail.entries[SAD_CLOSURE]==32&&saDetail.entries[SAD_CLEANUP]==32&&saDetail.entries[SAD_RESIDUAL]==32&&saDetail.entries[SAD_BOOKKEEPING]==54*32&&saDetail.extraReads==28*32&&saDetail.maxDepth==3);
    for(i=0;i<32;++i)CHECK(saDetail.owners[i]==1);
#endif
#else
    CHECK(!saProfile.reads&&!saProfile.samples&&!SAProfileSum());
#endif
    ++cases;
    /* Both callback-fence refusal and real Reset cancellation must unwind all
     * profile frames. Fault injection is intentionally separate from counters. */
    saObserve=1;SAWorld(1,0);CHECK(SAInvoke(0,saTargets[0],.5f));saInject=1;saFault=SA_REFUSE;
    detailBefore=saDetail;SAP_SELECT(3+127*32,0);CHECK(!SAInvoke(0,saTargets[0],.25f));SAProfileCheck();++cases;
#ifdef SETANIM_DETAIL_ENABLED
    CHECK(saDetail.entries[SAD_FENCE]==detailBefore.entries[SAD_FENCE]+1&&saDetail.entries[SAD_CLEANUP]==detailBefore.entries[SAD_CLEANUP]+1&&saDetail.entries[SAD_MG_PREPARE]==detailBefore.entries[SAD_MG_PREPARE]);
#endif
    SAWorld(1,0);CHECK(SAInvoke(0,saTargets[0],.5f));saInject=2;saFault=SA_MAP_RESET;
    detailBefore=saDetail;SAP_SELECT(3+127*33,0);CHECK(!SAInvoke(0,saTargets[0],.25f));SAProfileCheck();++cases;
#ifdef SETANIM_DETAIL_ENABLED
    CHECK(saDetail.entries[SAD_FENCE]==detailBefore.entries[SAD_FENCE]+2&&saDetail.entries[SAD_CLEANUP]==detailBefore.entries[SAD_CLEANUP]+1&&saDetail.entries[SAD_MG_PREPARE]==detailBefore.entries[SAD_MG_PREPARE]+1&&saDetail.entries[SAD_MG_ROWS]==detailBefore.entries[SAD_MG_ROWS]);
#endif
    detailBefore=saDetail;before=saProfile.reads;SAP_SELECT(5,0);CHECK(!SAInvoke(0,saTargets[0],.25f));CHECK(saProfile.reads==before&&!memcmp(&detailBefore,&saDetail,sizeof(saDetail)));SAProfileCheck();++cases;
    printf("SETANIM_PROFILE_TESTS PASS cases=%u original_cases=%u\n",cases,saCases);
    printf("SETANIM_DETAIL_TESTS PASS cases=3\n");
    SAProfilePrint();SADetailPrint();
}
static int SAUnsigned(const char *text,unsigned limit,unsigned *out){char *end;unsigned long value;
    if(!text||!*text||strspn(text,"0123456789")!=strlen(text))return 0;
    errno=0;value=strtoul(text,&end,10);if(errno||*end||value>limit)return 0;*out=(unsigned)value;return 1;
}
static int SABenchmark(int argc,char **argv){unsigned iterations,actors=1,mode,i,period=127,offset=0;uint64_t accepted=0,checksum=0;int (*volatile invoke)(unsigned,unsigned,float)=SAInvoke;
    if(argc<4||argc>7||argc==6||!(iterations=Positive(argv[2],1000000)))return 2;
    if(!strcmp(argv[3],"ordinary"))mode=0;else if(!strcmp(argv[3],"specialized"))mode=1;else if(!strcmp(argv[3],"dense"))mode=2;else return 2;
    if(argc>=5&&(!(actors=Positive(argv[4],32))||(actors!=1&&actors!=32)))return 2;
    if(argc==7&&(!SAUnsigned(argv[5],1000000,&period)||!period||!SAUnsigned(argv[6],1000000,&offset)||offset>=period||(actors==32&&!(period&1))))return 2;
    saObserve=traceEnabled=0;SAWorld(actors,mode);for(i=0;i<actors;++i){CHECK(SAInvoke(i,saTargets[0],.5f));if(mode!=2)CHECK(ActorXAnimAcquire(cod1GenericActors+i));}
    memset(&saCounts,0,sizeof(saCounts));SAProfileConfigure(iterations,actors,period,offset);
    for(i=0;i<iterations;++i){unsigned actor=i%actors;uint32_t bits;int ok;SAP_SELECT(i,actor);ok=invoke(actor,saTargets[0],(i/actors)&1?.75f:.25f);accepted+=ok==1;memcpy(&bits,&cod1GenericActors[actor].nodes[saTargets[0]].goalWeight,4);checksum=checksum*UINT64_C(16777619)^bits;}
    CHECK(accepted==iterations);printf("SETANIM_BENCHMARK {\"iterations\":%u,\"mode\":%u,\"actors\":%u,\"accepted\":%" PRIu64 ",\"checksum\":%" PRIu64 ",\"ordinals\":2078,\"target\":%u}\n",iterations,mode,actors,accepted,checksum,saTargets[0]);SAPrintCounters();SAProfilePrint();SADetailPrint();return 0;
}
int main(int argc,char **argv){unsigned i;int result=0;SAAssets();printf("SETANIM_LAYOUT {\"actor\":%zu,\"entity\":%zu,\"generic_header\":%zu,\"request\":%zu,\"clone_block\":%zu,\"actor_capacity\":%u,\"ordinals\":%u}\n",sizeof(cod1ActorRecord_t),sizeof(gentity_t),sizeof(C1GARecord),sizeof(GscActorAnimationRequest),sizeof(ActorCloneBlock45),COD1_ACTOR_CAPACITY,C1GA_COUNT);
    if(argc>1)result=!strcmp(argv[1],"benchmark")?SABenchmark(argc,argv):2;else{SAFunctional();printf("PASS actor setanim transaction cases=%u\n",saCases);SAPrintCounters();SAProfileFunctional();}
    SACleanup();C1AGO14_Retire(&cod1GenericSourceOrder);for(i=0;i<5;++i)C1AR14_Free(saRoots[i]);free(saATR);return result;}
