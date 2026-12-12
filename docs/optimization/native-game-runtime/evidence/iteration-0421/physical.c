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
}
void observe(void){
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
 ActorNormalReset();ActorGenericFreeOwned(r);ActorClonePoolClear();ActorFaceFrameWorkspaceClear();
}
