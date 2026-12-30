/* Use the checked GAME owner and its actual mutation functions. No assets. */
#include <stdio.h>
#include <stdlib.h>
#include <stdint.h>
#include <string.h>
#define CHECK(x) do { if(!(x)){fprintf(stderr,"check failed at %d\n",__LINE__);exit(2);} } while(0)
static unsigned attempt,failAt,live,requests[12];
static void *reserve53(size_t n){
 void*p;CHECK(attempt<12);requests[attempt++]=(unsigned)n;
 if(attempt==failAt)return NULL;
 p=malloc(n);CHECK(p);live++;return p;
}
static void release53(void*p){if(p){CHECK(live);live--;}free(p);}
#define malloc reserve53
#define free release53
#include "src/qcommon/cod1_actor_aim_weight14.h"
#include "types.inc"
#undef COD1_ACTOR_AIM_WEIGHT14_H
#define C1AAW14_SetWeight PrivateWeight
#define C1AAW14_SetWeightInner PrivateInner
#include "src/game/gsc_host/g_cod1_actor_private_weight.inc"
#undef C1AAW14_SetWeight
#undef C1AAW14_SetWeightInner
#undef malloc
#undef free

/* The resource and context fixtures expose only fields read by the extracted bodies. */
typedef struct {cod1ActorLease_t lease;} Look;
typedef struct {Look *call;GscActorLookRequest request;struct {unsigned aimNodes154[6];} actor;float weights[3];} C1AimPosition;
static int rejectClosure,closureCalls;
static int ActorLocomotionClosure(const C1GARecord*r){
 return ++closureCalls!=rejectClosure&&C1AGT14_Valid(cod1GenericDefinitions,r->nodes,C1GA_COUNT);
}
static int ActorLocomotionRoot(unsigned n){return !!n;}
static int ActorLocomotionBody(unsigned n){return !!n;}
#include "apply.inc"
#define C1AAW14_SetWeight PrivateWeight
#define ActorAimApply Aim53
#define ActorProneApply Prone53
#include "apply.inc"
#undef ActorAimApply
#undef ActorProneApply
#undef C1AAW14_SetWeight

static struct {int cancelled;} cod1GenericOperation;
static struct {int spawning,restarted;} level;
static int cod1EntityReady=1,cod1Actors[1],g_entities[1];
static uint64_t cod1GenericEpoch=1;
static int fault;
static cod1ActorLease_t lease;
static int ActorGoalLease(const GscEntityRef*owner,cod1ActorLease_t*out){
 *out=lease;if(fault==3)out->serial++;if(fault==16)out->entity.generation++;
 return !memcmp(owner,&lease.entity,sizeof(*owner));
}
static int current(void *ctx){
 C1GARecord *old=ctx;
 if(fault==1)cod1GenericOperation.cancelled=1;
 if(fault==2)old->revision++;
 if(fault==4)cod1Actors[0]++;
 if(fault==5)g_entities[0]++;
 if(fault==6||fault==14)cod1GenericEpoch++;
 if(fault==14)cod1GenericOperation.cancelled=1;
 return fault!=7;
}

typedef struct {
 int ok,mutation;
 unsigned attempts,sizes[12],syncPhase;
 uint64_t revision;
 c1atl14Node_t nodes[C1GA_COUNT];
 C1GANotifyState notify;
 C1GANameEntry name;
} Outcome;
static Outcome control,proposed;
static c1atl14Node_t before[C1GA_COUNT];
static C1GANotifyState priorNotify;
static void test(Outcome*out,int fast,int path,int mode,int event,int failure,int pooled){
 C1GARecord record={0},stage={0},*old=&record,spare={0};
 C1ProneMutation prone={0};C1AimPosition aim={0};Look look={0};
 unsigned i,targets[]={15,16,17,22,23,24};
 float pair[]={.5f,.05f,1};
 int ok=0,lookState=0,cap=0,actor=0,entity=0,*actorCopy=&actor,*entityCopy=&entity;
 char *error=NULL;unsigned char guard=9,word=9,*copy=&guard,*borrowed=&word;size_t bytes=1;
 GscEntityRef owner={1,0,9},*ref=&owner;cod1ActorLease_t after;
 uint64_t epoch=1,revision=10;void *ctx=old;
 c1agt14Definition_t*d=cod1GenericDefinitions;
 memset(out,0,sizeof(*out));memset(d,0,sizeof(cod1GenericDefinitions));
 memset(&lease,0,sizeof(lease));lease.entity=owner;lease.serial=42;
 cod1GenericEpoch=1;cod1Actors[0]=g_entities[0]=cod1GenericOperation.cancelled=0;
 fault=event;rejectClosure=event==9?2:0;closureCalls=0;
 failAt=attempt=0;CHECK(!live&&ActorGenericAllocateBlock45(old,1));
 old->used=1;old->runtime=77;old->catalog=9;old->revision=revision;old->lease=lease;
 for(i=0;i<C1GA_COUNT;i++){
  unsigned parent=(i>=22&&i<=24)?2:(i==2?1:(i==25&&mode==3?22:0));
  d[i].parent=parent;if(i)d[parent].children++;
  old->nodes[i].rate=1;old->nodes[i].currentWeight=1;old->nodes[i].goalWeight=1;
  old->nodes[i].phase=.5f;old->nodes[i].oldPhase=.25f;
  old->nodes[i].cycle=3;old->nodes[i].oldCycle=2;old->notify->flags[i].cursor=-1;
 }
 d[1].flags=mode?4:0;old->nodes[1].phase=.75f;old->nodes[1].oldPhase=.625f;
 old->nodes[1].cycle=7;old->nodes[1].oldCycle=6;
 if(mode==2)old->nodes[1].currentWeight=0;
 if(mode==0)old->nodes[2].currentWeight=0;
 old->notify->nameCount=1;memset(old->names,0,sizeof(*old->names));
 old->names[0].ordinal=38;strcpy(old->names[0].text,"other");
 if(event==8)old->notify->pending[2]=1;
 if(event==10)old->names[0].ordinal=2;
 if(event==11)old->nodes[99].phase=2;
 memcpy(before,old->nodes,sizeof(before));priorNotify=*old->notify;
 if(pooled){CHECK(ActorGenericClone(&spare,old));ActorGenericFreeOwned(&spare);}
 look.lease=lease;aim.call=&look;aim.request.runtime_identity=77;aim.request.catalog_identity=9;
 memcpy(aim.actor.aimNodes154,targets,sizeof(targets));
 prone.update=path==2;prone.weightsChanged=1;prone.q.animation[0].ordinal=30;prone.q.animation[1].ordinal=31;
 memcpy(prone.q.scalar_bits,pair,sizeof(pair));
 for(i=0;i<3;i++){
  prone.state.nodes[i]=targets[3+i];
  aim.weights[i]=prone.weights[i]=(event==12&&i==1)?2.f:.25f*(i+1);
 }
 memset(requests,0,sizeof(requests));attempt=0;failAt=failure;
 if(!ActorGenericClone(&stage,old))goto done;
 CHECK(stage.nodes!=old->nodes&&stage.notify!=old->notify&&stage.names!=old->names);
 out->mutation=path?(fast?Prone53:ActorProneApply)(&stage,&prone):(fast?Aim53:ActorAimApply)(&stage,&aim);
 CHECK(!memcmp(before,old->nodes,sizeof(before))&&!memcmp(&priorNotify,old->notify,sizeof(priorNotify)));
 if(!out->mutation||!C1AGT14_Valid(d,stage.nodes,C1GA_COUNT))goto done;
 if(event==13)word++;
 if(event==15)cod1GenericEpoch++;
#include "fence.inc"
 /* Other active asset, face, MG and command gates are outside this fixture. */
#include "commit.inc"
done:
 ActorGenericFreeOwned(&stage);
 out->ok=ok;out->attempts=attempt;out->revision=old->revision;
 memcpy(out->sizes,requests,sizeof(requests));memcpy(out->nodes,old->nodes,sizeof(before));
 out->notify=*old->notify;out->name=old->names[0];
 CHECK(!memcmp(&out->notify,&priorNotify,sizeof(priorNotify)));
 CHECK(!strcmp(out->name.text,"other"));
 if(!ok){
  CHECK(!memcmp(before,out->nodes,sizeof(before)));
  CHECK(old->revision==revision+(event==2&&out->mutation));
 }else{
  CHECK(old->revision==revision+1);
  CHECK(out->nodes[22].phase==(mode==1||mode==3?.75f:0.f));
  CHECK(out->nodes[22].oldPhase==(mode==1||mode==3?.625f:0.f));
  CHECK(out->nodes[22].cycle==(mode==1||mode==3?7u:0u));
  CHECK(out->nodes[22].oldCycle==(mode==1||mode==3?6u:0u));
  if(mode==3)CHECK(out->nodes[25].phase==.75f&&out->nodes[25].cycle==7);
 }
 ActorGenericFreeOwned(old);ActorClonePoolClear();CHECK(!live);
}

int main(void){
 int path,mode,pool,event,fail,count=0,commits=0;
 unsigned mx,checkMx,host;unsigned short cw,prior,checkCw;
 CHECK(sizeof(void*)==4);
 __asm stmxcsr host
 __asm fnstcw prior
 mx=(host&~0x6000)|0x2000;cw=(prior&~0xc00)|0x800;
 __asm ldmxcsr mx
 __asm fldcw cw
 for(path=0;path<3;path++)for(mode=0;mode<4;mode++)for(pool=0;pool<=1;pool++)
 for(event=0;event<=16;event++)for(fail=0;fail<=(!event?(path==0?6:path==2?5:3)+1-pool:0);fail++){
  test(&control,0,path,mode,event,fail,pool);
  test(&proposed,1,path,mode,event,fail,pool);
  CHECK(!memcmp(&control,&proposed,sizeof(control)));
  CHECK(proposed.ok==((!event&&!fail)||event==6));
  if(!event&&!fail)CHECK(proposed.attempts==(path==0?6:path==2?5:3)+1-pool);
  commits+=proposed.ok&&event!=6;count++;
  __asm stmxcsr checkMx
  __asm fnstcw checkCw
  CHECK((checkMx&~63u)==(mx&~63u)&&checkCw==cw);
 }
 __asm ldmxcsr host
 __asm fldcw prior
 printf("cases=%d commits=%d refusals=%d synthetic_epoch_only=24 block=%u\n",count,commits,count-commits-24,(unsigned)sizeof(ActorCloneBlock45));
 return 0;
}
