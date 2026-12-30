/* Actual record and frame code with controlled outer dependencies. */
#define WIN32_LEAN_AND_MEAN
#include <windows.h>
#include <stdio.h>
#include <stdint.h>
#include <stdlib.h>
#include <math.h>
#define COD1_GSC_TEST_WIP 1
#undef INFINITE
#include "g_local.h"
#include "g_cod1_actor.h"
#include "g_cod1_actor_face_frame.h"
#define CHECK(v) do{if(!(v)){fprintf(stderr,"%d %s\n",__LINE__,#v);exit(1);}}while(0)
static size_t allocs,bytes,frees;
static void *trackMalloc(size_t n){allocs++;bytes+=n;return malloc(n);}
static void *trackCalloc(size_t n,size_t sz){allocs++;bytes+=n*sz;return calloc(n,sz);}
static void trackFree(void*p){if(p)frees++;free(p);}
#define malloc trackMalloc
#define calloc trackCalloc
#define free trackFree
#include "cod1_actor_generic_frequency14.h"
#include "cod1_actor_flagged_knob14.h"
#include "cod1_actor_flagged_clock14.h"
#include "bg_cod1_actor_look14.h"
#include "cod1_actor_current_root14.h"
#include "cod1_actor_scripted_record14.h"
#include "cod1_xanim_instance.h"
#define COD1_TOWER_GREETING
#include "cod1_actor_scripted_bank14.h"
#include "types.inc"
static c1agt14Definition_t cod1GenericDefinitions[C1GA_COUNT];
static GscAnimationCatalogEntry cod1GenericNames[C1GA_COUNT];
static c1ago14Prepared_t cod1GenericSourceOrder;
static c1agf14Topology_t cod1GenericTopology;
static uint64_t cod1EntityEpoch=77,cod1GenericEpoch,cod1TurretAnimationReceipt=22,cod1GenericReceipt;
static int cod1EntityActive=1,cod1NativeAnimEnabled,cod1NativeDObjEnabled;
static struct {int busy,cancelled;void*stage,*notifyStage,*nameStage;size_t bytes,notifyBytes,nameBytes;} cod1GenericOperation;
static struct {c1asb14Bank_t bank;uint64_t revision;} cod1ScriptedResources;
static struct {c1anm14Metadata_t metadata;c1ar14Root_t*root;c1ab14Clip_t*body;} cod1JumperResources;
static unsigned char atr[90000],clipData[100000];
static void*cod1TurretAnimationATR[]={atr};
static size_t cod1TurretAnimationATRBytes[1];
static int TurretAnimationBanks(void){return 1;}
static int ActorScriptedReady(uint64_t e){return e==cod1EntityEpoch;}

static int ActorOrdinaryClockOwner(const C1GARecord*r){return 0;}
#define ActorJumperReady(e) 0
#define TrainingJumperAllocation(e) 0
#define MoodyStopped(r) 0
#define MoodyQueuedIdle(r) 0
#define ActorLocomotionMutate(r,q) (abort(),0)
#define trap_Cvar_VariableIntegerValue(k) 1
#define G_Printf testPrint
void QDECL G_Printf(const char*fmt,...){va_list v;va_start(v,fmt);vfprintf(stderr,fmt,v);va_end(v);}
static vmCvar_t dbg;
#define g_debugMove dbg
#include "common.inc"

static C1GARecord cod1GenericActors[2];
static cod1ActorRecord_t cod1Actors[2];
static C1FaceFrame cod1FaceFrames[2];
static C1FaceFrameCall *cod1FaceFrameOperation;
static struct {uint64_t revision;} cod1FaceResources;
level_locals_t level;
gentity_t g_entities[MAX_GENTITIES];
static int cod1EntityReady=1;
static int scenario,changed,checks;
static cod1ActorLease_t lease;
static int ActorGoalLease(const GscEntityRef*e,cod1ActorLease_t*l){
 if(memcmp(e,&lease.entity,sizeof(*e)))return 0;
 *l=lease;return 1;
}
#define ActorFaceReady(e) ((e)==77)
#define ActorFaceFrameClosure(r) C1AGT14_Valid(cod1GenericDefinitions,(r)->nodes,C1GA_COUNT)
#define ActorGoalBuffers(a,b,c,d,e,f) 1
#define ActorGenericPrivate(a,b) 0
#define ActorControllerProviderEnter(a,b,c,d,e) 1
#define ActorXAnimAcceptMetadata(a,b) abort()
#define ActorControllerAnimationMutationAllowed() (scenario!=28)
#define ActorControllerForeignMutationAllowed() 1
#define ActorFactoryCompletedTarget(l,r,c) 0
#define FreshDynamicBindings(q) 0
#define FreshBootstrapTarget(l) ((l)->serial==901||(l)->serial==902)
#define FreshExternal(a,b) 1
#define R242ExactATRBytesEqual(a,b,n) (!memcmp(a,b,n))
static int ActorScriptedClockSelected(unsigned i){return i==1&&cod1FaceFrames[i].selected&&cod1FaceFrames[i].scripted;}
#include "ops.inc"
#include "g_cod1_actor_clone_storage45.h"
#include "g_cod1_face_frame_workspace45.h"
#include "frame.inc"
#include "record.inc"
#undef malloc
#undef calloc
#undef free
static unsigned body;
static size_t readBytes(const char*path,unsigned char*d,size_t n){
 FILE*f=fopen(path,"rb");size_t got;CHECK(f);got=fread(d,1,n,f);CHECK(got&&feof(f));fclose(f);return got;
}
static void init(void){
 const unsigned ordinals[]={899,900,887,888,889};
 unsigned i;char path[64];
 cod1TurretAnimationATRBytes[0]=readBytes("../iteration-0418/human.atr",atr,sizeof(atr));
 CHECK(ActorGenericBuild()&&ActorCurrentRootPrepared());
 for(i=1;i<C1GA_COUNT;i++)if(!strcmp(cod1GenericNames[i].name,"body"))body=i;
 CHECK(body&&cod1GenericDefinitions[body].children);
 for(i=0;i<5;i++){
  unsigned n=ordinals[i];int leaf=ActorScriptedIndex(n);CHECK(leaf>=0&&C1ASB14_Body(leaf));
  sprintf(path,"../iteration-0419/%u.bin",n);
  CHECK(C1ASB14_Add(&cod1ScriptedResources.bank,leaf,clipData,readBytes(path,clipData,sizeof(clipData))));
  CHECK(cod1ScriptedResources.bank.metadata[leaf].loop==(n!=899));
  CHECK(C1AGT14_Descendant(cod1GenericDefinitions,n,body));
 }

}
static C1NormalRecord *first,snapshot;
static c1atl14Node_t *tree;
static uint64_t original;
static unsigned target,peer,parent;
static cod1ActorCriticalState_t savedQ;
static int noRecord(int n){return n==37||n==38||n==47||n==49;}
#define TrainingJumperLanding(o,a) 0
#define FoleyArrivedSelect(o,a) 0
#define FoleyArrivedBody(o,a) 0
#define ActorControllerScope(o) (!memcmp(cod1Actors+1,(o)->before,sizeof(*(o)->before)))
#include "controller.inc"
static int observed;
static int stateCall(void*ctx,int phase,int state,int related,int*out){
 C1ControllerOperation*o=ctx;
 C1GARecord*r=cod1GenericActors+1;
 int pop=scenario==51;
 if(!observed){
  CHECK(phase==COD1_ACTOR_STATE_EXIT&&state==9&&related==(pop?4:9));
  CHECK(o->recordPointerBefore&&cod1NormalRecords[1]);
 }else{
  CHECK(observed==1&&phase==(pop?COD1_ACTOR_STATE_RESUME:COD1_ACTOR_STATE_ENTER));
  CHECK(state==(pop?4:9)&&related==9&&!o->recordPointerBefore&&!cod1NormalRecords[1]);
  CHECK(cod1Actors[1].scriptedAux.record==FRESH_AUX_EMPTY&&o->before->scriptedAux.record==FRESH_AUX_EMPTY);
  CHECK(!strcmp(ActorGenericName(r,target),"act")&&r->notify->pending[target]==4);
  if(scenario==53){++observed;return 0;}
 }
 ++observed;
 return ActorControllerStateCallback(ctx,phase,state,related,out);
}
static void consumeExit(void){
 static C1ControllerOperation o;
 static cod1ActorRecord_t before,stage;
 cod1ActorRecord_t*a=cod1Actors+1;
 cod1ActorStateCallbacks_t cb={&o,stateCall};
 cod1ActorActualState_t actual;
 cod1ActorCriticalState_t q=savedQ;
 int pop=scenario==51;
 memset(&o,0,sizeof(o));observed=0;
 a->turretMount.currentTop=1;a->turretMount.currentStack[0]=4;a->turretMount.currentStack[1]=9;
 a->turretMount.initialized=a->turretMount.blocker1164Known=a->turretMount.claimedNode40Known=1;
 a->turretMount.serial=a->serial=lease.serial;
 a->dataInitialized=a->nativeDataInitialized=a->alive=1;a->defaults.cell0774=13;
 stage=before=*a;o.stage=&stage;o.before=&before;o.lease=lease;
 o.kind=pop?C1CTRL_UPDATE:C1CTRL_SELECT;o.replacing9=!pop;
 o.recordPointerBefore=cod1NormalRecords[1];o.recordBefore=*o.recordPointerBefore;
 o.q.step.runtime_identity=o.recordBefore.runtime;o.q.step.catalog_identity=o.recordBefore.catalog;
 o.resourceRevision=cod1ScriptedResources.revision;
 if(scenario==52)++o.recordBefore.revision;
 ActorControllerActualRead(a,&actual);
 int result=Cod1ActorStateConsume(&actual,&q,level.time,&cb);
 CHECK(result==(scenario<52));
 if(result){
  CHECK(!q.command_count&&actual.top==!pop&&q.top==actual.top&&!o.replacing9);
  CHECK(stage.scriptedController.force250==!pop&&stage.defaults.cell0774==(pop?13:0));
  ActorControllerActualCommit(&stage,&actual);ActorStateQueueCommit(&stage,&q);*a=stage;
 }else CHECK(a->critical.command_count==1&&!memcmp(&q,&savedQ,sizeof(q)));
 CHECK(observed==(scenario==52?1:2));
 CHECK((cod1NormalRecords[1]!=NULL)==(scenario==52));
 CHECK(a->scriptedAux.revision==(scenario==52?2:3));
 printf("exit=%d callbacks=%d consumed=%d retained=%d top=%d force=%d cell=%d\n",scenario,observed,result,cod1NormalRecords[1]!=NULL,a->turretMount.currentTop,a->scriptedController.force250,a->defaults.cell0774);
}
static void stopSetup(int n){
 cod1ActorRecord_t*a=cod1Actors+1;
 cod1ActorCriticalState_t q={0};
 q.native_cell02a4=1;q.top=n==36||n==40||n==49?0:1;q.stack[0]=4;q.stack[1]=9;
 a->defaults.lifeWords[(0x2a4-0x26c)/4]=1;
 if(n==33||n==34||n==37||n>=50){
  q.command_count=1;q.commands[0].state=9;q.commands[0].operation=n==34||n==37?2:1;
 }
 if(n==51){q.top=0;q.commands[0].operation=3;q.commands[0].state=0;}
 if(n==37||n==47)a->scriptedAux.prefix=FRESH_PREFIX_QUEUE_COMMITTED;
 if(n==46)q.command_count=COD1_CRITICAL_COMMAND_CAPACITY;
 ActorStateQueueCommit(a,&q);savedQ=ActorStateQueueKernel(a);
 target=n==36?900:899;peer=1799-target;parent=cod1GenericDefinitions[target].parent;
}
static void stopWatch(void){
 C1GARecord*r=cod1GenericActors+1;C1NormalRecord*p=cod1NormalRecords[1];
 cod1ActorRecord_t*a=cod1Actors+1;
 if(!cod1NormalOperation.busy&&!actorStop.busy&&!first&&p){
  unsigned i;
  CHECK(p->value.clip==target&&p->revision==1);
  first=p;tree=r->nodes;snapshot=*p;
  for(i=target;;i=cod1GenericDefinitions[i].parent){
   r->nodes[i].goalWeight=r->nodes[i].currentWeight=1;
   r->nodes[i].remaining=.15f;
   if(!i)break;
  }
  c1atl14Node_t*n=r->nodes+target;
  n->phase=.625f;n->oldPhase=.5f;n->cycle=7;n->oldCycle=6;
  n->remaining=.35f;n->goalWeight=(scenario==35||scenario==36)?.75f:0;
  n->currentWeight=scenario==34?0:.375f;n->rate=.5f;
  if(scenario==35)r->nodes[parent].goalWeight=r->nodes[parent].currentWeight=0;
  r->notify->pending[target]=4;r->notify->pendingTick[target]=17099;
  CHECK(ActorGenericNameSet(r,peer,"sibling",7));
  r->notify->flags[peer].token=(uint16_t)(peer+1);r->notify->generation[peer]=++r->notify->serial;
  r->notify->pending[peer]=3;r->notify->pendingTick[peer]=17098;
  if(scenario==54)p->value.clip=0;
  if(scenario==48)a->scriptedAux.prefix=FRESH_PREFIX_QUEUE_COMMITTED;
  original=allocs;
 }
 if(!actorStop.busy||!cod1FaceFrameOperation||!cod1FaceFrameOperation->stage.nodes)return;
 CHECK(p==first&&!memcmp(p,&snapshot,sizeof(snapshot))&&tree==r->nodes&&!strcmp(ActorGenericName(r,target),"act"));
 CHECK(!changed);changed=1;
 if(scenario==41){
  ActorNormalRetire(1,&lease.entity);
  ++lease.serial;a->scriptedAux.actorSerial=lease.serial;
  C1NormalRecord*replacement=malloc(sizeof(*p));CHECK(replacement);
  *replacement=snapshot;replacement->lease=lease;replacement->revision=6;
  cod1NormalRecords[1]=replacement;
 }
 if(scenario==42)++cod1ScriptedResources.revision;
 if(scenario==43)a->critical.stack[1]=8;
 if(scenario==44)++level.time;
 if(scenario==45)ActorNormalRetire(1,&lease.entity);
}
static void stopFinish(int success){
 C1GARecord*r=cod1GenericActors+1;
 C1NormalRecord*p=cod1NormalRecords[1];
 cod1ActorRecord_t*a=cod1Actors+1;
 cod1ActorCriticalState_t q=ActorStateQueueKernel(a);
 c1atl14Node_t*n=r->nodes+target;
 CHECK(!actorStop.busy&&!actorStop.input);
 if(scenario>=50){
  CHECK(success&&first);
  if(scenario!=54){
   CHECK(p==first&&p->revision==1);
   consumeExit();
   p=cod1NormalRecords[1];q=ActorStateQueueKernel(a);
  }else CHECK(!p&&q.top==0&&q.command_count==1&&q.commands[0].operation==3&&!changed);
  CHECK(r->nodes==tree&&r->revision==2);
  CHECK(!strcmp(ActorGenericName(r,target),"act")&&r->notify->pending[target]==4&&n->goalWeight==0);
 }else if(!success){
  CHECK(scenario>=41&&scenario<=48&&changed==(scenario<=45));
  if(scenario==43)savedQ.stack[1]=8;
  CHECK(!memcmp(&q,&savedQ,sizeof(q)));
  if(scenario==47)CHECK(!p&&r->revision==1&&a->scriptedAux.prefix==FRESH_PREFIX_QUEUE_COMMITTED);
  else{
   CHECK(r->nodes==tree&&r->revision==2&&!strcmp(ActorGenericName(r,target),"act"));
   if(scenario==41)CHECK(p&&p->revision==6&&p->lease.serial==902);
   else if(scenario==45)CHECK(!p);
   else CHECK(p==first&&!memcmp(p,&snapshot,sizeof(snapshot)));
  }
 }else{
  int pop=scenario!=34&&scenario!=36&&scenario!=37&&scenario!=40&&scenario!=49;
  CHECK(q.top==0&&q.stack[0]==4&&q.command_count==pop);
  if(pop)CHECK(q.commands[0].operation==3&&!q.commands[0].state);
  CHECK(a->scriptedAux.prefix==FRESH_PREFIX_UNUSED);
  if(noRecord(scenario))CHECK(!p&&r->revision==1&&!changed);
  else if(scenario==40){
   CHECK(changed&&p&&p->revision==1&&p->value.origin[0]==9&&r->revision==4);
   CHECK(!strcmp(ActorGenericName(r,target),"again")&&a->scriptedAux.revision==4);
  }else{
   CHECK(changed&&!p&&r->revision==3&&a->scriptedAux.record==FRESH_AUX_EMPTY&&a->scriptedAux.revision==3);
   CHECK(!ActorGenericName(r,target)[0]&&!r->notify->flags[target].token&&r->notify->flags[target].cursor==-1);
   CHECK(!r->notify->generation[target]&&!r->notify->pending[target]&&!r->notify->pendingTick[target]);
   CHECK(!strcmp(ActorGenericName(r,peer),"sibling")&&r->notify->generation[peer]&&r->notify->pending[peer]==3);
   CHECK(n->phase==.625f&&n->oldPhase==.5f&&n->cycle==7&&n->oldCycle==6);
   CHECK(n->goalWeight==1&&n->rate==1);
  }
 }
 if((scenario>=33&&scenario<=36)||scenario==50){
  c1atl14Node_t*b=r->nodes+parent;
  printf("sample %d %.10g %.10g %u %u %.10g %.10g %.10g %.10g %.10g %.10g %.10g %.10g\n",scenario,n->phase,n->oldPhase,n->cycle,n->oldCycle,n->remaining,n->goalWeight,n->currentWeight,n->rate,b->remaining,b->goalWeight,b->currentWeight,b->rate);
 }
 printf("stop=%d top=%d commands=%d record=%d tree=%u late=%d alloc=%u\n",scenario,q.top,q.command_count,p!=NULL,(unsigned)r->revision,changed,(unsigned)(allocs-original));
}
void setup(int n,uint64_t runtime,uint64_t catalog){
 C1GARecord*r=cod1GenericActors+1;
 cod1ActorRecord_t*a=cod1Actors+1;
 C1FaceFrame*f=cod1FaceFrames+1;
 unsigned j;
 if(!body)init();
 scenario=n;changed=checks=0;first=NULL;tree=NULL;
 memset(r,0,sizeof(*r));memset(a,0,sizeof(*a));memset(f,0,sizeof(*f));
 lease.actorIndex=1;lease.serial=n==27?902:901;lease.entity=(GscEntityRef){77,145,3};
 level.time=n==32?17050:17100;cod1ScriptedResources.revision=13;cod1FaceResources.revision=9;
 a->nativeData.entity.nativeEntityFlags=0x20000;a->nativeData.entity.nativeKind=0x0b;
 g_entities[145].health=100;
 a->scriptedAux=(cod1ActorScriptedAux_t){lease.serial,1,FRESH_AUX_EMPTY,FRESH_LINK_UNATTACHED,(n==26||n==30)?FRESH_PREFIX_QUEUE_COMMITTED:FRESH_PREFIX_UNUSED,0};
 CHECK(ActorGenericAllocateBlock45(r,1));
 r->used=1;r->lease=lease;r->runtime=runtime;r->catalog=catalog;r->tick=level.time;r->revision=1;
 for(j=0;j<C1GA_COUNT;j++){r->nodes[j].rate=1;r->notify->flags[j].cursor=-1;}
 r->notify->ownerIdentity=61;
 f->selected=f->scripted=1;f->lease=lease;f->tick=level.time;f->runtime=runtime;f->catalog=catalog;f->identity=61;
 original=allocs;
 if(n>=33)stopSetup(n);
}
void observe(void){
 if(scenario>=33){stopWatch();return;}
 C1NormalOperation*o=&cod1NormalOperation;
 C1NormalRecord*p=cod1NormalRecords[1];
 if(!o->busy&&p&&!first){
  CHECK(p->revision==1&&p->value.clip==899&&p->created==17100);
  p->value.plant[2]=.75f;first=p;snapshot=*p;tree=cod1GenericActors[1].nodes;
  original=allocs;
 }
 if(o->busy&&o->frame&&o->frame->stage.nodes){
  ++checks;
  if(!p||changed)return;
  CHECK(p==first&&!memcmp(&snapshot,p,sizeof(snapshot)));
  changed=1;
  if(scenario==21)ActorNormalRetire(1,&lease.entity);
  if(scenario==22)++cod1ScriptedResources.revision;
  if(scenario==23)++lease.serial;
  if(scenario==24)++cod1Actors[1].scriptedAux.revision;
  if(scenario==25)++cod1GenericActors[1].revision;
  if(scenario==29)++p->revision;
 }
}
void finish(int success){
 C1NormalRecord*p=cod1NormalRecords[1];
 C1GARecord*r=cod1GenericActors+1;
 CHECK(!cod1NormalOperation.busy&&!cod1GenericOperation.busy&&!actorFaceActive45);
 if(scenario>=33){stopFinish(success);goto cleanup;}
 if(scenario==30){
  CHECK(!success&&first&&p==first&&p->revision==1&&r->revision==2&&checks==1);
  CHECK(cod1Actors[1].scriptedAux.prefix==FRESH_PREFIX_UNUSED);
 }else if((scenario>=26&&scenario<=28)||scenario>=31){
  CHECK(!success&&!p&&r->revision==1&&!checks);
 }else{
  CHECK(first&&changed&&checks==2);
  if(success){
   CHECK(scenario==20&&p==first&&p->revision==2&&p->value.plant[2]==.75f&&p->value.origin[0]==9);
   CHECK(r->nodes!=tree&&r->revision==3&&r->nodes[899].goalWeight==1&&!strcmp(ActorGenericName(r,899),"again"));
   CHECK(cod1Actors[1].scriptedAux.revision==3&&cod1Actors[1].scriptedAux.prefix==FRESH_PREFIX_UNUSED);
  }else{
   CHECK(r->nodes==tree&&r->revision==2+(scenario==25)&&!strcmp(ActorGenericName(r,899),"act"));
   if(scenario==21)CHECK(!p);
   else{snapshot.revision+=scenario==29;CHECK(p==first&&!memcmp(p,&snapshot,sizeof(snapshot)));}
  }
 }
 printf("frame=%d late=%d record=%d tree=%u alloc=%u\n",scenario,checks,p?(int)p->revision:0,(unsigned)r->revision,(unsigned)(allocs-original));
cleanup:
 ActorNormalReset();ActorGenericFreeOwned(r);ActorClonePoolClear();ActorFaceFrameWorkspaceClear();
}
