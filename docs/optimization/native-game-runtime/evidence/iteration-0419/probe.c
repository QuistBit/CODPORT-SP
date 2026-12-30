/* Stage-only x86 differential witness. No GAME authority or BSP claim. */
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
static uint64_t cod1EntityEpoch=19,cod1GenericEpoch,cod1TurretAnimationReceipt=22,cod1GenericReceipt;
static int cod1EntityActive=1,cod1NativeAnimEnabled,cod1NativeDObjEnabled;
static struct {int busy,cancelled;void*stage,*notifyStage,*nameStage;size_t bytes,notifyBytes,nameBytes;} cod1GenericOperation;
static struct {c1asb14Bank_t bank;} cod1ScriptedResources;
static struct {c1anm14Metadata_t metadata;c1ar14Root_t*root;c1ab14Clip_t*body;} cod1JumperResources;
static unsigned char atr[90000],clipData[100000];
static void*cod1TurretAnimationATR[]={atr};
static size_t cod1TurretAnimationATRBytes[1];
static int TurretAnimationBanks(void){return 1;}
static int ActorScriptedReady(uint64_t e){return e==cod1EntityEpoch;}
static int ActorScriptedClockSelected(unsigned i){return i==1;}
static int ActorOrdinaryClockOwner(const C1GARecord*r){return 0;}
#define ActorJumperReady(e) 0
#define TrainingJumperAllocation(e) 0
#define MoodyStopped(r) 0
#define MoodyQueuedIdle(r) 0
#define ActorLocomotionMutate(r,q) (abort(),0)
#define trap_Cvar_VariableIntegerValue(k) 1
void QDECL G_Printf(const char*fmt,...){va_list v;va_start(v,fmt);vfprintf(stderr,fmt,v);va_end(v);}
static vmCvar_t dbg;
#define g_debugMove dbg
#include "common.inc"
#include "baseline.inc"
#include "candidate.inc"
#undef malloc
#undef calloc
#undef free

static C1FaceFrameCall frames[2];
static C1NormalRecord records[2];
static C1NormalOperation ops[2];
static cod1ActorRecord_t actor;
static gentity_t entity;
static C1GANotifyState flags[3];
static c1atl14Node_t nodes[3][C1GA_COUNT];
static C1GANameEntry names[3][C1GA_COUNT];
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
  sprintf(path,"%u.bin",n);
  CHECK(C1ASB14_Add(&cod1ScriptedResources.bank,leaf,clipData,readBytes(path,clipData,sizeof(clipData))));
  CHECK(cod1ScriptedResources.bank.metadata[leaf].loop==(n!=899));
  CHECK(C1AGT14_Descendant(cod1GenericDefinitions,n,body));
 }
 actor.nativeData.entity.nativeEntityFlags=0x20000;actor.nativeData.entity.nativeKind=0x0b;
 entity.health=100;
 for(i=0;i<2;i++){
  C1FaceFrameCall*c=frames+i;
  c->entity=&entity;c->actor=&actor;c->lease.actorIndex=1;c->lease.serial=19;
  c->frame.scripted=1;c->frame.tick=17050;c->stage.used=1;c->stage.lease=c->lease;
  c->stage.runtime=18;c->stage.catalog=22;c->stage.tick=17050;
  c->stage.nodes=nodes[i];c->stage.names=names[i];c->stage.notify=flags+i;
  ops[i].frame=c;ops[i].record=records+i;
 }
 printf("catalog=%u body=%u children=%u scratch=%u tree=%u\n",C1GA_COUNT,body,cod1GenericDefinitions[body].children,
  (unsigned)sizeof(C1ActorRootOrderScratch),(unsigned)sizeof(nodes[0]));
}
static void seed(unsigned kind,unsigned clip){
 C1GARecord t={0};unsigned j;
 t.nodes=nodes[2];t.names=names[2];t.notify=&flags[2];
 memset(nodes[2],0,sizeof(nodes[2]));memset(names[2],0,sizeof(names[2]));memset(&flags[2],0,sizeof(flags[2]));
 for(j=0;j<C1GA_COUNT;j++){
  c1atl14Node_t*n=t.nodes+j;n->rate=1;t.notify->flags[j].cursor=-1;
  if(kind==2||((j%13)==0&&kind==1)){
   n->currentWeight=.33f;n->goalWeight=.75f;n->remaining=.35f;n->phase=.5f;
   if(j%3==0){
    t.notify->flags[j].cursor=2;t.notify->flags[j].token=(uint16_t)(j+1);
    t.notify->generation[j]=++t.notify->serial;t.notify->pending[j]=7;t.notify->pendingTick[j]=3;
    CHECK(ActorGenericNameSet(&t,j,"old",3));
   }
  }
 }
 if(clip){
  for(j=clip;;j=cod1GenericDefinitions[j].parent){
   t.nodes[j].currentWeight=.25f;t.nodes[j].goalWeight=1;
   if(!j)break;
  }
  t.nodes[clip].phase=.625f;t.nodes[clip].oldPhase=.5f;t.nodes[clip].cycle=7;t.nodes[clip].oldCycle=6;
  CHECK(ActorGenericNameSet(&t,clip,"previous",8));t.notify->flags[clip].token=(uint16_t)(clip+1);
  t.notify->generation[clip]=++t.notify->serial;
 }
}
static void reset(unsigned k){
 memcpy(nodes[k],nodes[2],sizeof(nodes[k]));memcpy(names[k],names[2],sizeof(names[k]));flags[k]=flags[2];
 memset(records+k,0,sizeof(records[k]));records[k].lease=frames[k].lease;
}
static void equal(void){
 CHECK(!memcmp(nodes[0],nodes[1],sizeof(nodes[0])));
 CHECK(!memcmp(flags,flags+1,sizeof(flags[0])));
 CHECK(!memcmp(names[0],names[1],sizeof(names[0])));
}
static void controls(void){
 unsigned n,i,groups=0,previous=0,next=0,k;
 for(i=0;i<C1GA_COUNT;i++){
  CHECK(OldActorNormalNativeOrdinal(i,&previous)&&ActorNormalNativeOrdinal(i,&next)&&previous==next);
 }
 CHECK(!ActorNormalNativeOrdinal(C1GA_COUNT,&next)&&next==previous&&!ActorNormalNativeOrdinal(0,NULL));
 for(k=0;k<3;k++){
  seed(k,0);
  for(n=1;n<C1GA_COUNT;n++)if(cod1GenericDefinitions[n].children){
   reset(0);reset(1);
   for(i=1;i<C1GA_COUNT;i++)if(cod1GenericDefinitions[i].parent==n){
    CHECK(C1AGT14_Clear(cod1GenericDefinitions,nodes[0],C1GA_COUNT,i,.2f));
    OldActorGenericNamedCancelSubtree(&frames[0].stage,i);
   }
   CHECK(ActorNormalClearChildren(&frames[1].stage,n));equal();++groups;
  }
 }
 seed(1,899);reset(0);reset(1);
 cod1TurretAnimationReceipt++;
 CHECK(!ActorCurrentRootPrepared()&&ActorNormalNativeOrdinal(899,&previous));
 CHECK(ActorNormalClearChildren(&frames[0].stage,body));
 cod1TurretAnimationReceipt--;
 CHECK(ActorCurrentRootPrepared()&&ActorNormalNativeOrdinal(899,&next)&&previous==next);
 CHECK(ActorNormalClearChildren(&frames[1].stage,body));equal();
 reset(1);nodes[1][777].currentWeight=1.1f;
 CHECK(!ActorNormalClearChildren(&frames[1].stage,body));
 nodes[1][777]=nodes[2][777];reset(0);equal();
 printf("subtreeComparisons=%u ordinals=%u fallback=1 invalid=1\n",groups,C1GA_COUNT);
}
static void binding(GscAnimationLengthRequest*q,unsigned n){
 q->ordinal=n;q->flags=cod1GenericNames[n].flags;q->runtime_identity=18;
 strcpy(q->name,cod1GenericNames[n].name);strcpy(q->tree,"generic_human");
}
static void prepare(unsigned n,int active){
 unsigned k;
 seed(0,active?n:0);
 for(k=0;k<2;k++){
  GscActorScriptedPrefixRequest*q=&ops[k].q;
  q->now_ms=17050;q->runtime_identity=18;q->catalog_identity=22;q->root_present=1;q->argc=6;
  binding(&q->animation,n);binding(&q->root,body);strcpy(q->notify,"done");
 }
}
static void construct(unsigned k){
 reset(k);allocs=bytes=frees=0;
 CHECK(k?ActorNormalConstruct(ops+k):OldActorNormalConstruct(ops+k));CHECK(frees==allocs);
}
static void compare(unsigned n,int active){
 int loop=n!=899;size_t oldCount,oldBytes;
 unsigned child=cod1GenericDefinitions[body].children;
 prepare(n,active);construct(0);oldCount=allocs;oldBytes=bytes;construct(1);
 CHECK(records[0].present&&records[1].present&&records[1].clipNative==cod1GenericSourceOrder.order[n]);
 CHECK(oldCount==allocs+child+1&&oldBytes==bytes+sizeof(C1ActorRootOrderScratch)+child*sizeof(nodes[0]));
 CHECK(!nodes[0][n].phase&&!nodes[0][n].oldPhase&&!nodes[0][n].cycle&&!nodes[0][n].oldCycle);
 CHECK(flags[1].flags[n].token==n+1&&flags[1].flags[n].cursor==0);
 CHECK(!strcmp(ActorGenericName(&frames[1].stage,n),"done")&&flags[1].generation[n]==flags[2].serial+1);
 if(active&&loop){
  c1atl14Node_t*r=nodes[1]+n;
  CHECK(r->phase==.625f&&r->oldPhase==.5f&&r->cycle==7&&r->oldCycle==6);
  r->phase=r->oldPhase=0;r->cycle=r->oldCycle=0;
 }
 equal();CHECK(!memcmp(records,records+1,sizeof(records[0])));
 printf("clip=%u active=%d loop=%d kept=%d old=%u/%u new=%u/%u\n",n,active,loop,active&&loop,
  (unsigned)oldCount,(unsigned)oldBytes,(unsigned)allocs,(unsigned)bytes);
}
static uint64_t stamp(FILETIME f){return (((uint64_t)f.dwHighDateTime)<<32)|f.dwLowDateTime;}
static void bench(unsigned k,unsigned iterations){
 FILETIME c,e,k1,k2,u1,u2;LARGE_INTEGER a,b,f;unsigned i;
 prepare(899,1);CHECK(QueryPerformanceFrequency(&f));
 CHECK(GetThreadTimes(GetCurrentThread(),&c,&e,&k1,&u1));CHECK(QueryPerformanceCounter(&a));
 for(i=0;i<iterations;i++)construct(k);
 CHECK(QueryPerformanceCounter(&b));CHECK(GetThreadTimes(GetCurrentThread(),&c,&e,&k2,&u2));
 printf("%u,%u,%llu,%llu,%.6f\n",k,iterations,(unsigned long long)(stamp(u2)-stamp(u1)),
  (unsigned long long)(stamp(k2)-stamp(k1)),(b.QuadPart-a.QuadPart)/(double)f.QuadPart);
}
int main(int argc,char**argv){
 const unsigned clips[]={899,900,887,888,889};unsigned i;
 init();
 if(argc==2){
  unsigned n=atoi(argv[1]);CHECK(n>0&&n<=50000);
  prepare(899,1);for(i=0;i<24;i++)construct(i&1);
  for(i=0;i<8;i++)bench((i^(i>>1))&1,n);
 }else{
  controls();
  for(i=0;i<5;i++){compare(clips[i],0);compare(clips[i],1);}
 }
 C1ASB14_Free(&cod1ScriptedResources.bank);return 0;
}
