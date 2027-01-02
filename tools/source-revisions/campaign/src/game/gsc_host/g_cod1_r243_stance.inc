#include "../../qcommon/cod1_actor_path_stance14.h"
#include "../cod1_gsc/stance-profile.h"
#include "../cod1_gsc/stance-data.h"
typedef struct {
 const R243StanceRequest*source;
 cod1ActorLease_t lease;
 uint64_t epoch,nonce,receipt;
 int hostNow,previous,frame,physical,reading;
 uint32_t mask;
} R243StanceGameFrame;
static R243StanceGameFrame*r243StanceGameActive;
static uint64_t r243StanceGameNonce;
static const R243StanceHost r243StanceGameHost;
static int ActorStancePrivate(const void*p,size_t n){
 return ActorOverlap(p,n,&r243StanceGameActive,sizeof(r243StanceGameActive))||
  ActorOverlap(p,n,&r243StanceGameNonce,sizeof(r243StanceGameNonce))||
  ActorOverlap(p,n,&r243StanceGameHost,sizeof(r243StanceGameHost))||
  (r243StanceGameActive&&ActorOverlap(p,n,r243StanceGameActive,sizeof(*r243StanceGameActive)));
}
/* Method-specific read scope. The original predicate needs an actual Actor;
 * a Goal mutator's separate !initialized restriction is not this contract.
 * NativeData ownership and busy-state bounds stay explicit. No global lease
 * validator or Goal API is changed. */
/* A wait may wake after the hit but before the dispatcher consumes SET 6.
 * The current selection still owns the stance read during that wake. */
static int ActorStanceAccess(const cod1ActorRecord_t*a,int write){
 return a->alive||(!write&&ActorMapPendingCommand(a,NULL));
}
static int ActorStanceLease(const GscEntityRef*ref,cod1ActorLease_t*out){
 unsigned i;cod1ActorRecord_t*a;
 if(!ref||!G_Cod1EntitySameAllocation(ref)||ref->slot>=MAX_GENTITIES||!cod1ActorByEntity[ref->slot])return 0;
 i=cod1ActorByEntity[ref->slot]-1;if(i>=COD1_ACTOR_CAPACITY)return 0;a=cod1Actors+i;
 memset(out,0,sizeof(*out));out->entity=*ref;out->actorIndex=i;out->sentientIndex=a->sentientIndex;out->serial=a->serial;out->kind=COD1_ACTOR_LEASE_ACTOR;
 return ActorLeaseValid(out)&&ActorStanceAccess(a,0)&&a->nativeDataInitialized&&!a->spatial.busy&&!a->dobj.busy&&!a->modelBusy&&!a->modelMethodBusy;
}
static int r243_stance_game_validate(void*u,const GscEntityRef*input){
 cod1ActorLease_t lease;GscEntityRef entity;(void)u;
 if(!input||!R243StanceValidationRefCurrent(input)||ActorStancePrivate(input,sizeof(*input)))return 0;
 entity=*input;return ActorStanceLease(&entity,&lease);
}
static int StanceOwner(R243StanceGameFrame*f){
 cod1ActorLease_t after;
 return f&&r243StanceGameActive==f&&f->nonce==r243StanceGameNonce&&f->epoch==cod1EntityEpoch&&
  ActorMapAvailable()&&cod1EntityReady&&!level.spawning&&!level.restarted&&f->hostNow==level.time&&
  f->previous==level.previousTime&&f->frame==level.framenum&&
  ActorStanceLease(&f->source->entity,&after)&&!memcmp(&after,&f->lease,sizeof(after))&&
  cod1Actors[after.actorIndex].nativeData.actor.cell0234==f->mask;
}
static int StanceCurrent(R243StanceGameFrame*f){
 return R243StanceSessionCurrent(f->source,f->hostNow)&&StanceOwner(f);
}
/* 200682B0 clears before GetConstString(0). Each successful parameter,
 * including duplicates, has its own store. Classification carries a zero
 * at the first conversion or name error. No rollback or calls in this span. */
static int StanceWrite(volatile uint32_t*mask,const uint8_t*codes,unsigned count){
 unsigned i;
 if(!count)return 0;
 *mask=0;
 for(i=0;i<count;i++){
  unsigned k=codes[i];
  if(k!=1&&k!=2&&k!=4)return 0;
  *mask|=k;
 }
 return 1;
}
/* Canonical path at Actor+374. Only inspect the coordinates and indices
 * the selector needs. -1 is no node, -2 is a malformed nonempty path. */
static int StancePhysical(const unsigned char*p){
 int count=C1PFShort(p,0x380),low=C1PFShort(p,0x386),i,k,last,match=1;
 int32_t index;float a,b;
 if(count<1||count>32||low<0||low>=count)return -2;
 last=count-1;
 for(k=0;k<3;k++){
  a=C1PFFloat(p,0x3c8+k*4);b=C1PFFloat(p,last*28+k*4);
  if(!C1APS14_Finite(&a)||!C1APS14_Finite(&b))return -2;
  if(!C1APS14_Equal(&a,&b))match=0;
 }
 for(i=match?last:last-1;i>=low;i--){
  memcpy(&index,p+28*i+24,4);if(index>=0)return index;
 }
 memcpy(&index,p+28*last+24,4);return index<0?-1:index;
}
int G_Cod1StanceNodeCurrent(const R243StanceRequest*q,uint64_t receipt,int physical){
 R243StanceGameFrame*f=r243StanceGameActive;
 const cod1ActorRecord_t*a;
 if(!f||!f->reading||f->source!=q||f->receipt!=receipt||physical!=f->physical||!StanceOwner(f))return 0;
 a=cod1Actors+f->lease.actorIndex;
 /* The graph is already borrowed here. Pin the claim checked by
  * StancePathMask without starting another graph query. */
 if(f->reading==2)return !a->pathPlanning&&!a->pathGraphReceipt&&physical>=0&&
   !C1PFShort((const unsigned char*)a->defaults.pathWords,0x380)&&ActorCoverBinding(a)&&
   a->goalGraphReceipt==receipt&&cod1Sentients[f->lease.sentientIndex].rawGoal.node0040==(unsigned)physical+1;
 return !a->pathPlanning&&a->pathGraphReceipt==receipt&&StancePhysical((const unsigned char*)a->defaults.pathWords)==physical;
}
int G_Cod1TrainingJumperPathFlags(const GscEntityRef*,const GscNodeRef*,const float[6][3],uint16_t[6],uint64_t*);
/* Preserve the previously admitted, separately owned six-point route only
 * in the absence of a canonical path. Borrow just its consumed coordinates. */
typedef struct {
 uint64_t assignment;
 GscNodeRef goal;
 int length,cursor,phase;
 float base[3],points[6][3];
} StanceLocal;
static int StanceLocalRead(R243StanceGameFrame*f,StanceLocal*v){
 const cod1ActorRecord_t*a=cod1Actors+f->lease.actorIndex;
 const cod1ActorMotion_t*m=&a->motion;const cod1LocalRoute_t*r=&m->route;
 if(!a->goal.assigned||!m->active||m->busy||m->model||m->assignment!=a->goal.assignment||
    (r->phase!=1&&r->phase!=2)||r->tower.length<1||r->tower.length>6||r->cursor<0||r->cursor>=r->tower.length||
    a->pathPlanning||C1PFShort((const unsigned char*)a->defaults.pathWords,0x380)>0||
    cod1Sentients[f->lease.sentientIndex].rawGoal.node0040||!TrainingJumperAllocation(&f->lease.entity))return 0;
 memset(v,0,sizeof(*v));v->assignment=m->assignment;v->goal=a->goal.node;
 v->phase=r->phase;v->length=r->tower.length;v->cursor=r->cursor;
 memcpy(v->base,r->tower.base,sizeof(v->base));memcpy(v->points,r->points,sizeof(v->points));return 1;
}
static int StanceLocalMask(R243StanceGameFrame*f){
 const int32_t indices[6]={0,1,2,3,4,5};uint16_t flags[6],after[6];uint64_t receipt,again;int32_t selected;
 StanceLocal v,w;
 if(!StanceLocalRead(f,&v)||!G_Cod1TrainingJumperPathFlags(&f->lease.entity,&v.goal,v.points,flags,&receipt)||
    !C1APS14_SelectNode(v.length,v.cursor,v.base,v.points,indices,6,&selected)||
    !StanceCurrent(f)||!StanceLocalRead(f,&w)||memcmp(&v,&w,sizeof(v))||
    !G_Cod1TrainingJumperPathFlags(&f->lease.entity,&w.goal,w.points,after,&again)||
    receipt!=again||memcmp(flags,after,sizeof(flags))||!StanceOwner(f)||
    !StanceLocalRead(f,&w)||memcmp(&v,&w,sizeof(v)))return -1;
 return selected<0?7:(int)C1APS14_NodeMask(flags[selected]);
}
static int StanceRouteCurrent(const cod1ActorRecord_t*a){
 if(!a->alive)return !a->pathPlanning&&ActorMapPendingCommand(a,NULL)&&ActorMapCombatShape(a);
 return a->combat.active?ActorMapSelectedPath(a):ActorMapStopped(a);
}
typedef struct {
 GscActorCallable function;
 uint64_t graph,assignment,revision,selection,frame,pushSelection,pushFrame,tree,registration,init;
} R243CustomStanceOwner;
static int StanceCustomNode(const cod1ActorRecord_t*a){
 /* The first custom MAIN after search keeps the original unclaimed
  * INIT node and the PUSH on its tree. No path survives ENTER 10. */
 return ActorCustomStoppedNode(a)||
    (a->turretMount.currentStack[0]==2&&a->scriptedController.timer28==210&&
     a->rawGoalCell078f==1&&!a->pathGraphReceipt&&!a->defaults.pathWords[(0x6f4-0x374)/4]&&
     a->mapPath.push.tree==a->mapPath.directTree&&a->mapPath.push.selection&&
     a->mapPath.goal==a->goal.assignment&&ActorCustomArrival(a));
}
static int StanceStoppedCustom(R243StanceGameFrame*f,R243CustomStanceOwner*out){
 const cod1ActorRecord_t*a=cod1Actors+f->lease.actorIndex;
 const cod1SentientRecord_t*s=cod1Sentients+f->lease.sentientIndex;
 if(a->motion.active||a->motion.busy||s->rawGoal.node0040||s->claimGraph||
    a->scriptedAux.link!=FRESH_LINK_UNATTACHED||!StanceCustomNode(a)||!ActorCustomCurrent(a)||
    a->custom244.program!=f->source->program||a->custom244.runtime!=f->source->runtime||
    !ActorMapRouteGoal(&f->lease,a))return 0;
 out->function=a->custom244;out->graph=a->goalGraphReceipt;out->revision=a->scriptedAux.revision;
 out->assignment=a->goal.assignment;out->init=a->mapPath.directInit;
 out->selection=a->scriptedController.selectionSerial;out->frame=a->scriptedController.lastSelectionFrame;
 out->pushSelection=a->mapPath.push.selection;out->pushFrame=a->mapPath.push.frame;
 out->tree=a->mapPath.push.tree;out->registration=a->mapPath.push.registration;
 return 1;
}
typedef struct {
 GscActorCallable function;
 uint64_t graph,assignment,selection,frame,clock,dispatch,tree,revision;
} R243PushStanceOwner;
/* A final pose query can run after a linked PUSH 9 over combat or a
 * ground PUSH 10 over search. Neither command has taken the pose yet.
 * Pin the outgoing MAIN and the same dispatch as the last blend. */
static int StanceCombatPush(R243StanceGameFrame*f,R243PushStanceOwner*out){
 const unsigned i=f->lease.actorIndex;
 const cod1ActorRecord_t*a=cod1Actors+i;
 const cod1SentientRecord_t*s=cod1Sentients+f->lease.sentientIndex;
 const cod1ActorScriptedController_t*m=&a->scriptedController;
 const C1FaceFrame*clock=cod1FaceFrames+i;
 const int search=m->currentSource==GSC_MAP_REACQUIRE;
 if(!a->alive||!f->source||a->motion.active||a->motion.busy||a->pathPlanning||a->pathGraphReceipt||
    a->turretMount.claimedNode40||a->combat.coverRoot||s->rawGoal.node0040||s->claimGraph||
    a->turretMount.currentTop||!a->goal.assigned||a->mapPath.goal!=a->goal.assignment||
    !a->goalGraphReceipt||a->combat.receipt!=a->goalGraphReceipt||
    !m->selectionSerial||m->lastSelectionFrame!=a->mapPath.frame||
    m->runtime!=f->source->runtime||!ActorMapRouteGoal(&f->lease,a)||!ActorMapFaceBound(i))return 0;
 if(search){
  if(a->scriptedAux.link!=FRESH_LINK_UNATTACHED||m->timer28!=210||
     a->mapPath.category!=2||!ActorMapCombatSearching(a)||
     a->custom244.program!=f->source->program||a->custom244.runtime!=m->runtime)return 0;
  out->function=a->custom244;
 }else if(a->scriptedAux.link!=FRESH_LINK_ATTACHED||m->currentSource!=GSC_MAP_COMBAT||
          !ActorMapCombatStationary(a))return 0;
 out->dispatch=ActorMapPrefixFrame(clock);
 if(!out->dispatch||!ActorMapMovementBeforePush(&f->lease,a,out->dispatch,clock->identity,f->source->program))return 0;
 out->graph=a->goalGraphReceipt;out->assignment=a->goal.assignment;
 out->selection=m->selectionSerial;out->frame=m->lastSelectionFrame;
 out->clock=clock->frame;out->tree=clock->identity;out->revision=a->scriptedAux.revision;
 return 1;
}
static int StancePathMask(R243StanceGameFrame*f){
 const cod1ActorRecord_t*a=cod1Actors+f->lease.actorIndex;
 const unsigned char*p=(const unsigned char*)a->defaults.pathWords;
 int result;
 if(a->pathPlanning)return -1;
 if(C1PFShort(p,0x380)>0){
  if(!(f->receipt=a->pathGraphReceipt))return -1;
  f->physical=StancePhysical(p);
  if(f->physical< -1)return -1;
  f->reading=1;
  result=G_Cod1NodeGraphStance(f->source,f->receipt,f->physical);
  f->reading=0;return result;
 }
 /* +44 and +4c do not authorize a +40 occupied-node read. */
 if(cod1Sentients[f->lease.sentientIndex].rawGoal.node0040){
  C1AC14Node n;
  if(C1PFShort(p,0x380)||a->pathGraphReceipt||!a->combat.active||
     !ActorClaimRead(&f->lease,level.time,&n))return -1;
  f->receipt=a->goalGraphReceipt;f->physical=(int)n.index;
  f->reading=2;
  result=G_Cod1NodeGraphStance(f->source,f->receipt,f->physical);
  f->reading=0;return result;
 }
 if(a->critical.top==1&&a->critical.command_count==1&&
    ((a->scriptedAux.link==FRESH_LINK_ATTACHED&&a->scriptedController.currentSource==GSC_MAP_COMBAT&&
      a->critical.stack[1]==9)||
     (a->scriptedAux.link==FRESH_LINK_UNATTACHED&&a->scriptedController.currentSource==GSC_MAP_REACQUIRE&&
      a->critical.stack[1]==10))){
  R243PushStanceOwner before={0},after={0};
  if(!StanceCombatPush(f,&before)||!StanceCurrent(f)||!StanceCombatPush(f,&after)||
     memcmp(&before,&after,sizeof(before)))return -1;
  return 7;
 }
 /* PUSH 10 can inherit the spawn node from STOP without acquiring
  * a path or a claim. Pin that same ground MAIN across the Session
  * callback. Only the Actor stance mask applies to this pose. */
 if(a->scriptedController.currentSource==GSC_MAP_CUSTOM&&StanceCustomNode(a)){
  R243CustomStanceOwner before={0},after={0};
  if(!StanceStoppedCustom(f,&before)||!StanceCurrent(f)||!StanceStoppedCustom(f,&after)||
     memcmp(&before,&after,sizeof(before)))return -1;
  return 7;
 }
 /* A wait can resume between setgoalnode and the next Think. The new
  * node is a goal, not an occupied node. Check both the running MAIN
  * and the committed target across the borrowed Session callback. */
 if(ActorMapGoalReplaced(a)){
  C1MapGoalOwner before={0},after={0};
  const uint64_t assignment=a->goal.assignment,prior=a->mapPath.goal,graph=a->goalGraphReceipt;
  if(a->motion.busy||ActorMapRunningGoalOwner(&f->lease,&before,0)!=2||
     !StanceCurrent(f)||!ActorMapGoalReplaced(a)||a->motion.busy||
     a->goal.assignment!=assignment||a->mapPath.goal!=prior||a->goalGraphReceipt!=graph||
     cod1Sentients[f->lease.sentientIndex].rawGoal.node0040||
     ActorMapRunningGoalOwner(&f->lease,&after,0)!=2||memcmp(&before,&after,sizeof(before)))return -1;
  return 7;
 }
 /* A stop or exposed combat can retire the path while GSC owns the goal.
  * With neither path nor claimed node only Actor+234 restricts stance.
  * The standing-node cache (+44) must not supply a cover mask here. */
 if(StanceRouteCurrent(a)&&!a->motion.active&&!a->motion.busy&&
    a->goal.assignment&&ActorMapRouteGoal(&f->lease,a)){
  const int engaged=a->combat.active;
  const uint64_t assignment=a->goal.assignment,graph=a->goalGraphReceipt;
  if(!StanceCurrent(f)||!StanceRouteCurrent(a)||a->motion.active||a->motion.busy||
     a->combat.active!=engaged||a->goal.assignment!=assignment||a->goalGraphReceipt!=graph||
     cod1Sentients[f->lease.sentientIndex].rawGoal.node0040||
     !ActorMapRouteGoal(&f->lease,a))return -1;
  return 7;
 }
 return a->goal.assigned?StanceLocalMask(f):7;
}
static int r243_stance_game_query(void*u,const R243StanceRequest*q,R243StanceReply*out,char*error,size_t cap,int(*current)(void*),void*context){
 R243StanceGameFrame f={0};cod1ActorRecord_t*a;int ok=0,allowed=1,pathMask;(void)u;
 if(!q||!out||!current||r243StanceGameActive||r243StanceGameNonce==UINT64_MAX||
    !R243StanceSessionTake(q,out,error,cap,current,context,level.time)||
    ActorStancePrivate(q,sizeof(*q))||ActorStancePrivate(out,sizeof(*out))||ActorStancePrivate(error,cap)||
    !q->program||!q->runtime||!q->catalog||!q->call||q->writeCount>sizeof(q->codes)||
    !ActorStanceLease(&q->entity,&f.lease))return 0;
 a=cod1Actors+f.lease.actorIndex;
 f.source=q;f.hostNow=level.time;f.previous=level.previousTime;f.frame=level.framenum;f.epoch=cod1EntityEpoch;
 f.mask=a->nativeData.actor.cell0234;f.nonce=++r243StanceGameNonce;r243StanceGameActive=&f;
 if(!StanceCurrent(&f)||!ActorStanceAccess(a,q->writeCount!=0))goto done;
 if(q->writeCount){
  if(!StanceWrite(&a->nativeData.actor.cell0234,q->codes,q->writeCount)){
   if(error&&cap)snprintf(error,cap,"allowedStances requires stand, crouch or prone");goto done;
  }
 }else if(!Cod1StanceIndependentOfPath(f.mask,q->bit,&allowed)){
  pathMask=StancePathMask(&f);
  if(pathMask<0||!C1APS14_Allowed(f.mask,(unsigned)pathMask,q->bit,&allowed)){
   if(error&&cap)snprintf(error,cap,"isStanceAllowed requires the active path or occupied node owner");goto done;
  }
 }
 out->allowed=allowed;ok=1;
done:
 r243StanceGameActive=NULL;return ok;
}
static const R243StanceHost r243StanceGameHost={NULL,r243_stance_game_validate,r243_stance_game_query,1};
const R243StanceHost*R243GameStanceHost(void){return &r243StanceGameHost;}
