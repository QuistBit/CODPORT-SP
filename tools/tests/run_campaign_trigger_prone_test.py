"""Check the real prior-pose, command, transition and Session gates on x86.
The external actor pool, active VM family and XAnim writer are controlled peers.
run_campaign_thread_test and run_campaign_prone_test exercise those last two internals.
"""
import argparse
from pathlib import Path
import subprocess
import tempfile

ROOT = Path(__file__).resolve().parents[2]
GAME = ROOT / "tools/source-revisions/campaign/src/game"
BASE = ROOT / "src/game"

CHECK = r"""
#include <assert.h>
#include <stdio.h>
#include <stdlib.h>
#include <limits.h>
#include "cod1_gsc/gsc_fixture.h"
#include "cod1_gsc/gsc_map_ordinary_source.h"
#include "bg_cod1_active_prone14.h"
#define G_Printf(...) ((void)0)
enum {C1GA_COUNT=12,NATIVE_TRIGGERS=1};
typedef struct {GscEntityRef entity;uint64_t serial;unsigned actorIndex;} cod1ActorLease_t;
typedef struct {uint64_t ownerIdentity,serial;unsigned pending[12],pendingTick[12],nameCount;} Notes;
typedef struct {cod1ActorLease_t lease;int tick,used,detachedMG;uint64_t revision,runtime,catalog;
 Notes*notify;int *nodes,*names;} C1GARecord;
#include "gsc_host/g_cod1_actor_pose_read.h"
typedef struct {int selected,done,open,count,nextNote,poisoned,scripted,tick,gameFrame;
 uint64_t frame,identity,runtime,catalog;cod1ActorLease_t lease;int suppressed;} C1FaceFrame;
typedef struct {int entered,invalid,currentSource,resumed4;uint64_t actorSerial,selectionSerial,lastSelectionFrame;
 int timer28;} cod1ActorScriptedController_t;
enum { FRESH_AUX_EMPTY=0,FRESH_LINK_UNATTACHED=0,COD1_CRITICAL_STATE=8 };
typedef struct {int alive,pathPlanning;struct{int mounted,currentTop,currentStack[2];}turretMount;
 struct{int top,command_count,stack[2];}critical;
 struct{int busy;}motion;struct{int record,link;}scriptedAux;
 struct{int active;uint64_t receipt;}combat;
 uint64_t goalGraphReceipt,pathGraphReceipt;
 struct{uint32_t pathWords[246];}defaults;
 struct{uint64_t frame,goal;int source,category,kind;cod1ActorLease_t contact;}mapPath;
 cod1ActorScriptedController_t scriptedController;
 struct{uint64_t assignment;}goal;} cod1ActorRecord_t;
typedef struct {uint64_t identity;struct{unsigned live,revision;}tree;} C1ActorXAnim;
typedef struct {cod1ActorLease_t lease;const C1ActorPoseRead*triggerPose;
 const GscActorAnimationRequest*q;const GscActorLookRequest*lookNodes;
 int(*current)(void*);void*ctx;int now;struct{uint64_t epoch,program;}bank;
 struct{uint64_t instance,space;}view;uint64_t rootTask,rootStep,rootGoal;int rootSource;} C1ActorMapCommand;
static cod1ActorRecord_t cod1Actors[1];
static C1GARecord cod1GenericActors[1];
static C1ActorXAnim cod1ActorXAnim[1];
static C1FaceFrame cod1FaceFrames[1];
static int cod1NormalRecords[1],cells;
static uint64_t cod1EntityEpoch=13;
static struct {uint64_t epoch;int busy;}cod1LocoResources={13};
static struct {int time,framenum;}level={129500,74};
static struct {int busy;}cod1GenericOperation;
static struct {void*session;uint64_t generation,id,epoch;int now;}bucket={&cells,611,5,13,129500};
static cod1ActorReadPhase_t phase;
static int settled,available,bound,receipt,vm,checked,edits,commits,mutation;
static Notes notes;
static cod1ActorLease_t lease={{13,165,4},23};
static int ActorLeaseValid(const cod1ActorLease_t*l){return !memcmp(l,&lease,sizeof(lease));}
static int ActorGoalLease(const GscEntityRef*e,cod1ActorLease_t*l){
 *l=lease;return cod1Actors->alive&&!memcmp(e,&lease.entity,sizeof(*e));}
int G_Cod1ActorReserveSettled(void){return settled;}
int G_Cod1GscActorReadPhase(cod1ActorReadPhase_t*p){*p=phase;return available;}
#define gscMapTriggerBucket (receipt?&bucket:NULL)
@prior@
typedef struct {GscActorAnimationRequest q;int weightsChanged,update;
 c1apr14State_t state;float weights[3];} C1ProneMutation;
typedef struct {int tree;} TestTx;
typedef struct {TestTx tx;int local[4],*items;uint64_t identity,revision,serial;
 uintptr_t clocks,notify,strings;} C1MapSetReview;
typedef struct {C1ActorXAnim*owner;C1GARecord*source,*stage;TestTx tx;char name[64];} C1ActorXAnimCommand;
static C1MapSetReview *cod1MapReview;
static int ActorMapFaceBound(unsigned i){return !i&&bound&&cod1FaceFrames->tick==cod1GenericActors->tick;}
static int ActorMapCommandOwned(C1ActorMapCommand*m,const GscActorAnimationRequest*q,
 const GscActorLookRequest*n,const cod1ActorLease_t*l,int(*fn)(void*),void*c){
 return m->q==q&&!n&&ActorLeaseValid(l)&&m->current==fn&&m->ctx==c&&m->now==level.time;}
#define ActorMapFacialPose(q) 0
/* Active prone transitions are live, never an outgoing death blend.
 * The full death group and pose are exercised in death_entry. */
static int ActorMapDeathAimEnd(const cod1ActorLease_t*l,const GscActorAnimationRequest*q){
 assert(!"death blend on a live prone trigger");
 return 0;
}
#define ActorMapTriggerAim(m) 0
#define ActorMapTriggerFaceEdit(m,r) 0
#define ActorMapTriggerInterrupt(m) 0
#define ActorMapSuppressedDeath(a,f) 0
static int partial,searchCurrent;
static int G_Cod1GscMapPathPartial(const cod1ActorLease_t*l,uint64_t id,uint64_t frame){
 return partial&&ActorLeaseValid(l)&&id==19&&frame==611;
}
static int ActorMapCombatRoot(const cod1ActorRecord_t*a){
 return searchCurrent&&a==cod1Actors&&a->mapPath.source==GSC_MAP_REACQUIRE&&
     a->mapPath.goal==a->goal.assignment;
}
static struct {unsigned children;}cod1GenericDefinitions[C1GA_COUNT]={{1}};
static struct {char name[64];unsigned flags;}cod1GenericNames[C1GA_COUNT];
@review@
typedef struct GscSession {int r243_controller_enabled,r237_frame_buckets_enabled,actor_construct_complete,
 actor_cache_ready,script_roots_ready,actor_cache_program,script_roots_program,map_flagged_all_enabled,
 actor_animation_end_enabled;struct{int map_certificate;}actor_bootstrap;} GscSession;
typedef struct {GscSession*s;void*r;int id,hostNow,origin,generation,serial;GscEntityRef owner;
 struct{int runtime,catalog;}key;} SessionMapControllerCall;
typedef struct {GscSession*s;void*r;int id,hostNow,origin,taken,checking,initialSetTaken;
 uintptr_t nonce;GscActorAnimationRequest q;const GscActorAnimationRequest*borrowed;
 int(*current)(void*);void*context;} SessionMapActorAnimationLease;
static SessionMapActorAnimationLease call,*sessionMapValidation=&call,*sessionMapCommandActive;
static SessionMapControllerCall controller,*sessionMapControllerCall;
static GscSession session={1,1,1,1,1,7,7,0,0,{44}};
static GscActorAnimationRequest original;
static int session_map_validation_current(void*p){return (uintptr_t)p==71;}
static int session_map_actor_animation_scope(const SessionMapActorAnimationLease*l){
 return l==&call&&!memcmp(&l->q,&original,sizeof(original));}
#define R243MapPathFlagged(...) 0
#define R243MapPathCommand(...) 0
static int R243MapPathResume(void*r,const GscActorAnimationRequest*q,int(*f)(void*),void*c,
 uint64_t s,uint64_t sel,uint64_t frame,int source,uint64_t selected,int proof){
 if(!vm||q!=&original||s!=23||sel!=8||frame!=611||source!=GSC_MAP_COMBAT||selected!=610||proof!=44)return 0;
 ++checked;return 1;
}
static uint64_t side;
uint64_t R232MapSideTask(const GscRuntime*r,const GscActorAnimationRequest*q,
 int(*fn)(void*),void*c,uint64_t serial){
 assert(q==&original&&serial==23);
 return side;
}
@session@
#include "bg_cod1_path_follow.h"
#define ActorLocomotionControllerCurrent(a,s) 1
#define ActorMapMovementBeforePush(...) 0
#define ActorMapClosingInterrupt(a) 0
#define ActorMapClosingAim(a) 0
#define ActorMapSearchAimPush(...) 0
#define ActorCustomCoverPush(a) 0
#define ActorMapPendingGunner(...) 0
#define ActorMapPendingCommand(...) 0
#define ActorMapPendingAim(...) 0
#define ActorMapRouteGoal(...) 1
#define MapSessionPathAim(...) 0
@path@
typedef struct {cod1ActorLease_t lease;C1ActorMapCommand*mapCommand;const void*source;} TestCall;
typedef struct {struct{TestCall*call;cod1ActorRecord_t actor;}owner;} C1CheckProneCall;
typedef struct {struct{struct{cod1ActorLease_t lease;}owner;}clock;uint64_t record,tree;} C1MapPoseCall;
typedef int C1MapGoalOwner;
#define ActorMapScriptedProne(cmd,sel,f) ((void)(sel),0)
#define ActorMapLookFrameCurrent(...) 0
#define ActorMapReviewRows(...) (mutation!=16)
#define ActorMapInitialNodes(...) 1
#define C1XAnimApply(...) (mutation!=17)
#define C1XAnimDiscard(...) ((void)0)
#define ActorXAnimPublishRows(e) (++commits)
#define ActorMapFaceProject(i) ((void)0)
static int ActorMapProneStage(C1MapSetReview*a,C1ActorXAnim*x,const C1ProneMutation*v){
 assert(v->q.method==GSC_ACTOR_ANIMATION_UPDATE_PRONE&&v->update&&v->weightsChanged);
 ++edits;a->tx.tree=1;return 1;
}
static int ActorProneFence(C1CheckProneCall*m){
 assert(cod1MapReview&&checked==(m->owner.call->mapCommand->rootTask?0:1)&&!call.initialSetTaken);
 switch(mutation){
 case 1:return 0;
 case 2:++phase.generation;break;
 case 3:++cod1GenericActors->revision;break;
 case 4:++lease.entity.generation;break;
 case 5:++notes.ownerIdentity;break;
 case 6:++cod1FaceFrames->nextNote;break;
 case 7:vm=0;break;
 case 8:receipt=0;break;
 case 9:settled=0;break;
 case 10:++call.q.scalar_bits[0];break;
 case 11:++cod1FaceFrames->gameFrame;break;
 case 12:++cod1ActorXAnim->identity;break;
 case 13:++cod1Actors->scriptedController.selectionSerial;break;
 case 14:++cod1FaceFrames->frame;break;
 case 15:++phase.session;break;
 case 18:m->owner.call->mapCommand->triggerPose=NULL;break;
 case 19:++cod1FaceFrames->tick;break;
 case 20:++cod1Actors->mapPath.frame;break;
 case 21:++notes.serial;break;
 case 22:++side;break;
 case 23:++cod1Actors->mapPath.goal;++cod1Actors->goal.assignment;break;
 case 24:++cod1Actors->mapPath.source;++cod1Actors->scriptedController.currentSource;break;
 }
 return 1;
}
@transition@
static C1ActorMapCommand cmd;
static int denied;
static void setup(unsigned method){
 lease.entity.generation=4;
 memset(&call,0,sizeof(call));call.taken=2;call.hostNow=level.time;call.nonce=71;call.s=&session;
 call.q.entity=lease.entity;call.q.precision_bits=53;call.q.method=method;call.q.now_ms=level.time;
 call.q.scalar_bits[0]=0x3e800000u;
 call.q.runtime_identity=4;call.q.catalog_identity=6;
 if(method==3){
  call.q.animation[0].ordinal=3;call.q.animation[1].ordinal=4;call.q.animation[2].ordinal=5;
  call.q.scalar_bits[0]=0xc2340000u;call.q.scalar_bits[1]=0x42340000u;
 }
 if(method==9){call.q.animation[0].ordinal=3;call.q.animation[1].ordinal=4;call.q.scalar_bits[2]=0x3f800000;}
 original=call.q;call.borrowed=&original;sessionMapControllerCall=NULL;
 memset(&cmd,0,sizeof(cmd));cmd.lease=lease;cmd.q=&call.q;cmd.now=level.time;
 cmd.current=session_map_validation_current;cmd.ctx=(void*)71;cmd.view.instance=4;cmd.view.space=6;
 phase=(cod1ActorReadPhase_t){&cells,13,5,611,0,129500,129450,74,129500,NATIVE_TRIGGERS};
 notes=(Notes){19,2};
 *cod1GenericActors=(C1GARecord){lease,129450,1,0,27,4,6,&notes,&cells,&cells};
 *cod1ActorXAnim=(C1ActorXAnim){19,{1,22}};
 *cod1FaceFrames=(C1FaceFrame){1,1,0,0,0,0,1,129450,73,610,19,4,6,lease};
 *cod1Actors=(cod1ActorRecord_t){0};
 cod1Actors->alive=1;cod1Actors->mapPath.frame=610;cod1Actors->mapPath.goal=cod1Actors->goal.assignment=42;
 cod1Actors->mapPath.source=GSC_MAP_COMBAT;
 cod1Actors->scriptedController=(cod1ActorScriptedController_t){1,0,GSC_MAP_COMBAT,0,23,8,610};
 settled=available=bound=receipt=vm=1;
 checked=edits=commits=mutation=partial=searchCurrent=0;
}
static int attempt(int active){
 TestCall t={lease,&cmd,&call.q};
 C1CheckProneCall m={0};
 C1ProneMutation v={0};
 const C1ActorPoseRead*initial=cmd.triggerPose;
 int ok,query,taken=call.initialSetTaken;
 m.owner.call=&t;m.owner.actor=*cod1Actors;v.q=call.q;
 if(active){v.state.start=128000;v.state.duration=0;}
 if(v.q.method==9)v.update=C1APR14_Active(&v.state,level.time);
 if(v.q.method==3||v.q.method==4||v.q.method==5||v.q.method==9){
  if(!ActorProneMath(&v,0,&query,1)){
   assert(v.q.method==3&&!commits);
   ++denied;return 0;
  }
  assert(query==(!active&&v.q.method==4));
  if(query)assert(v.state.start==level.time&&v.state.duration==250);
  if(v.q.method==3)assert(v.state.nodes[2]==call.q.animation[2].ordinal&&v.state.inverse[0]<0&&v.state.inverse[1]>0);
  if(active&&v.q.method==5&&v.q.scalar_bits[0]==0x3e800000u)
   assert(v.state.start==129500&&v.state.duration==-250);
 }
 ok=ActorMapProneChange(&cmd,NULL,&m,&v);
 assert(!cod1MapReview&&cmd.triggerPose==initial);
 if(!ok){
  assert(!commits&&(mutation==17||taken==call.initialSetTaken));++denied;
 }else{
  assert(checked==(cmd.rootTask?0:2)&&call.initialSetTaken&&edits==(active&&v.q.method==9)&&commits==edits);
 }
 return ok;
}
/* A late spawn thread can change the selected standing pose at the
 * explicit tree root without owning the locomotion MAIN. Keep the
 * selected actor and the same side task through both reads. */
static void root_knob(void){
 C1ActorPoseRead prior;
 int k,post;
 for(post=0;post<=1;post++)for(k=0;k<=18;k++){
  C1MapSetReview review={0};
  GscAnimationLengthRequest*root;
  setup(GSC_ACTOR_ANIMATION_KNOB_ALL);
  side=931;
  call.q.animation[0].ordinal=9;
  root=call.q.animation+1;
  root->runtime_identity=cmd.view.instance;
  memcpy(root->tree,"generic_human",sizeof("generic_human"));memcpy(root->name,"root",sizeof("root"));
  root->flags=GSC_ANIMATION_NODE_BRANCH|GSC_ANIMATION_NODE_IMPLICIT_ROOT;
  switch(k){
   case 1:memset(root,0,sizeof(*root));break;
   case 2:root->runtime_identity++;break;
   case 3:root->tree[0]='X';break;
   case 4:root->name[0]='X';break;
   case 5:root->flags=GSC_ANIMATION_NODE_BRANCH;break;
   case 6:root->ordinal=call.q.animation[0].ordinal;break;
   case 7:notes.pending[9]=1;break;
   case 8:notes.pendingTick[9]=1;break;
   case 14:side=0;break; /* Actual MAIN still uses its own receipt. */
   case 15:root->ordinal=3;vm=0;break;
  }
  original=call.q;
  if(k>=1&&k<=8){
   assert(!ActorMapTriggerPathEdit(&cmd,cod1GenericActors));
   continue;
  }
  assert(ActorMapTriggerPathEdit(&cmd,cod1GenericActors));
  if(post){
   cod1GenericActors->tick=cod1FaceFrames->tick=level.time;
   cod1FaceFrames->frame=611;cod1FaceFrames->gameFrame=level.framenum;
  }else{
   assert(ActorPoseReadBeginMode(&lease.entity,cmd.now,&prior,0));
   cmd.triggerPose=&prior;
  }
  assert(ActorMapReviewOwner(&cmd,&review,0));
  if(k==15){
   assert(!ActorMapPathCommandCurrent(&cmd,0)&&!cmd.rootTask&&!call.initialSetTaken);
   continue;
  }
  assert(ActorMapPathCommandCurrent(&cmd,0)&&!call.initialSetTaken);
  assert(cmd.rootTask==side&&checked==(k==14));
  switch(k){
   case 9:side=0;break;
   case 10:side++;break;
   case 11:cod1Actors->scriptedController.selectionSerial=0;break;
   case 12:cod1Actors->alive=0;break;
   case 13:call.checking=1;break;
   case 16:cod1FaceFrames->open=1;break;
   case 17:cod1FaceFrames->nextNote=1;break;
   case 18:cod1Actors->mapPath.frame=cod1Actors->scriptedController.lastSelectionFrame=609;break;
  }
  if(!k||k==14){
   assert(ActorMapReviewOwner(&cmd,&review,1)&&ActorMapPathCommandCurrent(&cmd,1));
   assert(call.initialSetTaken&&checked==2*(k==14));
   assert(!ActorMapPathCommandCurrent(&cmd,1));
  }else{
   assert(!ActorMapPathCommandCurrent(&cmd,1)&&!checked&&!call.initialSetTaken);
  }
  assert(cod1GenericActors->tick==(post?129500:129450)&&cod1FaceFrames->frame==610+post);
 }
 side=0;
 puts("PASS explicit root knob before and after STEP, side-task and MAIN leases, 34 refusals");
}
/* Select either valid first pose so switching between them across
 * current() cannot pass by checking the new pose in isolation. */
static void partial_selection(cod1ActorRecord_t*a,int stop){
 a->mapPath.source=a->scriptedController.currentSource=stop?1:GSC_MAP_REACQUIRE;
 a->scriptedController.timer28=stop?500:203;
 a->turretMount.currentStack[0]=a->critical.stack[0]=stop?4:2;
 a->combat.active=!stop;a->combat.receipt=stop?0:17;
 a->goalGraphReceipt=17;a->mapPath.category=stop?7:2;
}
/* The independent base-pose task wakes while STEP is advancing the
 * first selection. Keep the same partial face clock through both reads. */
static void partial_root_knob(int stop){
 int denied=0;
 for(int finish=0;finish<2;++finish)for(int k=0;k<=(stop?41:28);++k){
  if(!finish&&k>=24&&k<=28)continue; /* callback-only changes */
  C1MapSetReview review={0};
  setup(GSC_ACTOR_ANIMATION_KNOB_ALL);
  side=931;partial=searchCurrent=1;
  cod1ActorRecord_t*a=cod1Actors;
  C1FaceFrame*f=cod1FaceFrames;
  partial_selection(a,stop);
  a->scriptedController.selectionSerial=1;
  a->mapPath.goal=a->goal.assignment=1;
  cod1GenericActors->tick=f->tick=level.time;
  f->frame=611;f->gameFrame=level.framenum;f->done=0;f->open=1;
  call.q.animation[0].ordinal=9;
  GscAnimationLengthRequest*root=call.q.animation+1;
  root->runtime_identity=cmd.view.instance;
  memcpy(root->tree,"generic_human",sizeof("generic_human"));memcpy(root->name,"root",sizeof("root"));
  root->flags=GSC_ANIMATION_NODE_BRANCH|GSC_ANIMATION_NODE_IMPLICIT_ROOT;
  original=call.q;
  if(finish||!k){
   assert(ActorMapReviewOwner(&cmd,&review,0)&&ActorMapPathCommandCurrent(&cmd,0));
   assert(cmd.rootTask==side&&!call.initialSetTaken&&!checked);
  }
  switch(k){
   case 1:partial=0;break;
   case 2:++f->identity;break;
   case 3:++f->frame;break;
   case 4:++f->tick;break;
   case 5:++f->gameFrame;break;
   case 6:f->count=1;break;
   case 7:f->nextNote=1;break;
   case 8:f->suppressed=1;break;
   case 9:f->open=0;break;
   case 10:++a->scriptedController.selectionSerial;break;
   case 11:a->scriptedController.lastSelectionFrame=a->mapPath.frame=609;break;
   case 12:a->turretMount.currentTop=1;break;
   case 13:a->critical.top=1;break;
   case 14:a->critical.command_count=1;break;
   case 15:++a->goal.assignment;break;
   case 16:if(stop)++a->scriptedController.timer28;else searchCurrent=0;break;
   case 17:notes.pending[9]=1;break;
   case 18:notes.pendingTick[9]=1;break;
   case 19:memset(root,0,sizeof(*root));original=call.q;break;
   case 20:side=0;break;
   case 21:call.checking=1;break;
   case 22:a->mapPath.source=a->scriptedController.currentSource=GSC_MAP_COMBAT;break;
   case 23:a->alive=0;break;
   case 24:f->open=0;f->done=1;break;
   case 25:++side;break;
   case 26:++cmd.rootStep;break;
   case 27:partial_selection(a,!stop);break;
   case 28:++a->mapPath.goal;++a->goal.assignment;break;
   case 29:a->pathPlanning=1;break;
   case 30:a->combat.active=1;break;
   case 31:a->combat.receipt=17;break;
   case 32:a->turretMount.currentStack[0]=2;break;
   case 33:a->critical.stack[0]=2;break;
   case 34:a->goalGraphReceipt=0;break;
   case 35:a->pathGraphReceipt=a->goalGraphReceipt;break;
   case 36:a->mapPath.category=1;break;
   case 37:a->mapPath.kind=1;break;
   case 38:a->defaults.pathWords[0x380/4]=1;break;
   case 39:a->defaults.pathWords[0x380/4]=1u<<16;break;
   case 40:a->mapPath.source=a->scriptedController.currentSource=2;break;
   case 41:a->mapPath.source=a->scriptedController.currentSource=3;break;
  }
  if(!k){
   cod1ActorRecord_t prior=*a;
   assert(ActorMapReviewOwner(&cmd,&review,1)&&ActorMapPathCommandCurrent(&cmd,1));
   assert(call.initialSetTaken&&!checked&&!ActorMapPathCommandCurrent(&cmd,1));
   assert(!memcmp(&prior,a,sizeof(prior)));
   assert(f->open&&!f->done&&f->frame==611&&a->mapPath.frame==610);
  }else{
   assert(!ActorMapPathCommandCurrent(&cmd,finish)&&!checked);
   assert(finish||!cmd.rootTask);
   if(k>=27)assert(!call.initialSetTaken);
   ++denied;
  }
 }
 side=0;
 assert(denied==(stop?77:51));
 printf("PASS root knob on the first partial %s STEP and %d stale owners or callbacks\n",
        stop?"stop":"search",denied);
}
/* The spawn thread is independent of the selected MAIN. Neither
 * receipt may stand in for the other after a callback. */
static void spawn_prone(void){
 const int cases[]={0,2,3,7,10,13,14,18,19,20,22,23,24};
 for(int method=3;method<=5;method++)for(int k=0;k<sizeof(cases)/sizeof(*cases);k++){
  setup(method);side=931;vm=0;mutation=cases[k];
  cod1Actors->scriptedController.selectionSerial=1;
  int ok=attempt(0);
  assert(ok==(method!=5&&(!mutation||mutation==7))&&!checked);
  if(ok)assert(cmd.rootTask==side&&cmd.rootStep==611&&!attempt(0));
 }
 setup(3);side=931;vm=0;assert(!attempt(0)&&!cmd.rootTask);
 setup(4);side=0;vm=0;cod1Actors->scriptedController.selectionSerial=1;
 assert(!attempt(0)&&!cmd.rootTask);
}
int main(void){
 int n,active,method;
 spawn_prone();
 C1ActorPoseRead alien={0};
 root_knob();
 partial_root_knob(1);
 partial_root_knob(0);
 assert(GSC_ACTOR_ANIMATION_PRONE_NODES==3&&GSC_ACTOR_ANIMATION_ENTER_PRONE==4);
 assert(GSC_ACTOR_ANIMATION_EXIT_PRONE==5&&GSC_ACTOR_ANIMATION_UPDATE_PRONE==9);
 setup(5);
 if(!attempt(1)){puts("NEGATIVE: preceding trigger exit rejected");return 71;}
 assert(cod1GenericActors->tick==129450&&cod1FaceFrames->frame==610&&!edits&&!commits);
 assert(!attempt(1));
 for(method=3;method<=9;method++){
  if(method>5&&method<9)continue;
  for(active=0;active<=1;active++){
   setup(method);cod1GenericActors->tick=cod1FaceFrames->tick=level.time;
   cod1FaceFrames->gameFrame=level.framenum;cod1FaceFrames->frame=611;
   available=receipt=0;
   assert(attempt(active)&&cod1GenericActors->tick==129500);
   setup(method);
   assert(attempt(active));
   assert(cod1GenericActors->tick==129450&&cod1FaceFrames->tick==129450&&cod1FaceFrames->frame==610);
  }
  setup(method);cod1GenericActors->tick=cod1FaceFrames->tick=level.time;
  cod1FaceFrames->gameFrame=level.framenum;cod1FaceFrames->frame=611;
  cmd.triggerPose=&alien;assert(!attempt(1)&&!checked);
#define REFUSE(bad) do{setup(method);bad;original=call.q;assert(!attempt(1));}while(0)
  REFUSE(phase.instance=NULL);REFUSE(phase.session++);REFUSE(phase.epoch++);REFUSE(phase.nativeStage++);
  REFUSE(phase.generation++);REFUSE(phase.now++);REFUSE(phase.previousTime++);REFUSE(phase.gameFrame++);
  REFUSE(available=0);REFUSE(receipt=0);REFUSE(bound=0);REFUSE(settled=0);REFUSE(vm=0);
  REFUSE(cod1Actors->alive=0);REFUSE(cod1Actors->turretMount.mounted=1);REFUSE(cod1Actors->mapPath.frame=0);
  REFUSE(cod1Actors->mapPath.frame--);REFUSE(cod1Actors->scriptedController.lastSelectionFrame--);
  REFUSE(cod1Actors->scriptedController.invalid=1);REFUSE(cod1Actors->scriptedController.actorSerial++);
  REFUSE(cmd.triggerPose=&alien);REFUSE(cmd.lease.entity.generation++);REFUSE(cmd.now--);
  REFUSE(cod1FaceFrames->open=1);REFUSE(cod1FaceFrames->count=1);REFUSE(cod1FaceFrames->nextNote=1);
  REFUSE(cod1FaceFrames->done=0);REFUSE(cod1FaceFrames->poisoned=1);REFUSE(cod1FaceFrames->selected=0);
  REFUSE(cod1FaceFrames->scripted=0);REFUSE(cod1FaceFrames->identity++);REFUSE(cod1FaceFrames->gameFrame--);
  REFUSE(cod1FaceFrames->tick++);REFUSE(cod1FaceFrames->lease.entity.generation++);
  REFUSE(cod1GenericActors->runtime++);REFUSE(cod1GenericActors->tick--);REFUSE(cod1GenericActors->revision=0);
  REFUSE(notes.ownerIdentity++);REFUSE(call.taken=0);REFUSE(call.nonce++);
  REFUSE(sessionMapControllerCall=&controller);REFUSE(call.q.notify[0]='x');REFUSE(call.q.notify[59]='x');
  for(n=(method==3?3:method==9?2:0);n<6;n++)REFUSE(call.q.animation[n].ordinal=5);
  for(n=1;n<=15;n++)REFUSE(mutation=n);
  for(n=18;n<=21;n++)REFUSE(mutation=n);
  if(method==4||method==5){
   REFUSE(call.q.scalar_bits[1]=1);REFUSE(call.q.scalar_bits[2]=1);
   setup(method);call.q.scalar_bits[0]=0x80000000u;original=call.q;assert(attempt(1));
  }else{
   REFUSE(call.q.animation[0].ordinal=0);REFUSE(call.q.animation[1].ordinal=12);
   REFUSE(notes.pending[3]=1);REFUSE(notes.pendingTick[4]=1);
   if(method==9){REFUSE(mutation=16);REFUSE(mutation=17);}
   else{
    REFUSE(call.q.animation[2].ordinal=12);REFUSE(call.q.scalar_bits[2]=1);
    REFUSE(notes.pending[5]=1);REFUSE(notes.pendingTick[5]=1);REFUSE(call.q.scalar_bits[0]=0);
   }
  }
 }
 for(n=1;n<=22;n++)if((n<3||n>5)&&n!=9){setup((unsigned)n);assert(!attempt(0));}
 printf("PASS prior and current prone nodes, enter, exit, update, two fences, %d refusals\n",denied);
 return 0;
}
"""


def run(work, load, asan, expected=0):
    def part(text, name):
        import re
        m = re.search(r"^(?:static )?(?:int|uint64_t|__declspec\(noinline\) int) " +
                      name + r"\([^;]*\)\s*\{", text, re.M)
        assert m, name
        return text[m.start():text.index("\n}", m.start()) + 2]

    def parts(text, *names):
        return "\n".join(part(text, n) for n in names)

    host = GAME / "gsc_host"
    base = BASE / "gsc_host"
    placed = load(host / "g_cod1_actor_placed_init.inc")
    prone = load(host / "g_cod1_actor_active_prone.inc")
    route = load(base / "g_cod1_actor_map_route.inc")
    prior = part(load(host / "g_cod1_actor_generic_host.inc"), "ActorGenericReadOwnerCurrent")
    prior += "\n" + load(base / "g_cod1_actor_pose_read.inc")
    prior += "\n" + part(load(host / "g_cod1_native_thread_frame.inc"), "G_Cod1GscMapTriggerPhase")
    review = part(load(host / "g_cod1_actor_generic_host.inc"), "ActorGenericBinding")
    review += "\n" + parts(placed, "ActorMapTriggerPathEdit", "ActorMapTriggerPoseCurrent",
                           "ActorMapReviewRecord", "ActorMapReviewCore", "ActorMapReviewOwner")
    main = load(BASE / "cod1_gsc/gsc_session_map_main.inc")
    select = load(host / "g_cod1_actor_locomotion_select.inc")
    path = parts(select, "ActorMapCriticalStopOwner", "ActorMapStopGait", "ActorMapStopShape", "ActorMapStopped")
    path += "\n" + parts(route, "ActorMapBlendClock", "ActorMapPathDispatch", "ActorMapPathCommandCurrent")
    code = CHECK.replace("@prior@", prior).replace("@review@", review)
    scope = load(GAME / "cod1_gsc/gsc_session_map_actor_animations.inc")
    session = part(main, "MapSessionPathCommand") + "\n" + part(scope, "MapSessionSideTask")
    code = code.replace("@session@", session).replace("@path@", path)
    code = code.replace("@transition@", parts(prone, "ActorProneMath", "ActorMapProneChange"))
    (work / "trigger.c").write_text(code, encoding="utf-8")
    flags = ["/Od", "/Zi", "/fsanitize=address"] if asan else ["/O2"]
    includes = ["/I" + str(k) for k in (GAME, BASE, GAME / "cod1_gsc", BASE / "cod1_gsc", ROOT / "src/qcommon")]
    subprocess.run(["cl", "/nologo", "/std:c11", "/W3", "/MT", "/fp:precise", *includes,
                    *flags, "trigger.c", "/link", "/incremental:no"], check=True, cwd=work)
    status = subprocess.run([work / "trigger.exe"], cwd=work)
    if status.returncode != expected:
        raise SystemExit(f"trigger returned {status.returncode}, expected {expected}")


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--asan", action="store_true")
    args = parser.parse_args()
    with tempfile.TemporaryDirectory() as folder:
        run(Path(folder), lambda p: p.read_text(encoding="utf-8"), args.asan)
