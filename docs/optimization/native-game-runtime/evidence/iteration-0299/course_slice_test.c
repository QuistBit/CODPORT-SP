/* Actual dispatcher/cursor; authored clock/VM/deadline/lease services.
 * E0300 qualifies the real sparse clock/drain/command boundary separately. */
#include <assert.h>
#include <stdint.h>
#include <stdio.h>
#include <string.h>
#include <stdlib.h>
#define COD1_ACTOR_CAPACITY 32u
#define C1GA_COUNT 2078u
#define CHECK(x) do{if(!(x)){fprintf(stderr,"FAIL %u: %s\n",__LINE__,#x);returnFail();}}while(0)
static void returnFail(void){fflush(stdout);exit(1);}
#include <stdlib.h>
typedef struct {uint64_t epoch,generation;unsigned slot,reserved;} GscEntityRef;
typedef struct {GscEntityRef entity;uint64_t serial;unsigned actorIndex,sentientIndex;} cod1ActorLease_t;
typedef struct {float goalWeight,currentWeight,phase;} Node;
typedef struct {unsigned token;} Flag;
typedef struct {uint64_t ownerIdentity;Flag flags[C1GA_COUNT];} Notify;
typedef struct {int used,tick;uint64_t runtime,catalog,revision;cod1ActorLease_t lease;Node nodes[C1GA_COUNT];Notify*notify;} C1GARecord;
typedef struct {int selected,scripted,open,done,count,poisoned,tick,gameFrame;uint64_t frame,runtime,catalog,identity;cod1ActorLease_t lease;} C1FaceFrame;
typedef struct {int entered,invalid,entered_ms;uint64_t initTask,actorSerial,runtime,catalog;} cod1ActorScriptedController_t;
typedef struct {cod1ActorScriptedController_t scriptedController;struct {struct {unsigned nativeEntityFlags;}entity;}nativeData;} Actor;
typedef struct {unsigned unused;} cod1ActorFaceNote_t;
static C1GARecord cod1GenericActors[COD1_ACTOR_CAPACITY];static C1FaceFrame cod1FaceFrames[COD1_ACTOR_CAPACITY];static Actor cod1Actors[COD1_ACTOR_CAPACITY];static Notify notes[COD1_ACTOR_CAPACITY];
static struct {int time,previousTime,framenum,spawning,restarted;}level;
static struct {int integer;}g_debugMove;
static uint64_t cod1EntityEpoch,cod1GenericEpoch,cod1GenericReceipt,cod1GenericLookRevision;
static struct {uint64_t revision;}cod1FaceResources,cod1ScriptedResources,cod1JumperResources,cod1LocoResources;
static int alive[COD1_ACTOR_CAPACITY],retired[COD1_ACTOR_CAPACITY],parts[COD1_ACTOR_CAPACITY];
static unsigned begins[COD1_ACTOR_CAPACITY],steps[COD1_ACTOR_CAPACITY],drains[COD1_ACTOR_CAPACITY],vms[COD1_ACTOR_CAPACITY],samples[COD1_ACTOR_CAPACITY];
static unsigned totalVM,budgetTarget,budgetChecks,budgetFault,retireActor,markerSeen,cases;static int sessionOK,contextValue,cod1EntityReady;
static char trace[4096];static size_t traceLen;
static void Trace(char what,unsigned n){int k=snprintf(trace+traceLen,sizeof(trace)-traceLen,"%c%u ",what,n);CHECK(k>0&&(size_t)k<sizeof(trace)-traceLen);traceLen+=(size_t)k;}
static void G_Printf(const char*fmt,...){(void)fmt;}
static int ActorRefEqual(const GscEntityRef*a,const GscEntityRef*b){return a&&b&&!memcmp(a,b,sizeof(*a));}
static int ActorGoalLease(const GscEntityRef*ref,cod1ActorLease_t*out){unsigned i;if(!ref)return 0;for(i=0;i<3;i++)if(alive[i]&&ActorRefEqual(ref,&cod1GenericActors[i].lease.entity)){*out=cod1GenericActors[i].lease;return 1;}return 0;}
static int ActorLeaseValid(const cod1ActorLease_t*l){cod1ActorLease_t now;return ActorGoalLease(&l->entity,&now)&&!memcmp(&now,l,sizeof(now));}
static int G_Cod1EntitySameAllocation(const GscEntityRef*ref){cod1ActorLease_t l;return ActorGoalLease(ref,&l);}
static int G_Cod1EntityDeleteRetiredIdentity(const GscEntityRef*ref,const cod1ActorLease_t*l){unsigned i=l->actorIndex;return i<3&&retired[i]&&ActorRefEqual(ref,&l->entity);}
static int FoleySameBucketRetirement(const GscEntityRef*ref,const cod1ActorLease_t*l){return G_Cod1EntityDeleteRetiredIdentity(ref,l);}
static int Current(void*u){CHECK(u==&contextValue);return sessionOK;}
static volatile unsigned differentCalls;
static int DifferentCurrent(void*u){++differentCalls;return Current(u);}
static int ActorScriptedClockSelected(unsigned i){return i<COD1_ACTOR_CAPACITY&&cod1FaceFrames[i].selected&&cod1FaceFrames[i].scripted;}
static int ActorStandingBody(const C1GARecord*r){return r!=NULL;}
static int ActorRunnerFaceOwner(const C1GARecord*r){(void)r;return 0;}
static int ActorOrdinaryClockOwner(const C1GARecord*r){(void)r;return 0;}
static int TrainingJumperAllocation(const GscEntityRef*r){(void)r;return 0;}
static int MoodyIdleTree(const C1GARecord*r){(void)r;return 0;}
static int G_Cod1ActorGenericFrame(const GscEntityRef*r,int n,int(*c)(void*),void*u){cod1ActorLease_t l;CHECK(n==1000&&c(u)&&ActorGoalLease(r,&l));Trace('G',l.actorIndex);return 1;}
static int FoleyPrivateFrameNote(void*u,const cod1ActorFaceNote_t*n){(void)u;(void)n;CHECK(0);return 0;}
static unsigned Owner(const GscEntityRef*r,int now,uint64_t gen,int(*c)(void*),void*u){cod1ActorLease_t l;CHECK(now==1000&&gen==3&&c(u)&&ActorGoalLease(r,&l));return l.actorIndex;}
static int CourseClockBegin46(const GscEntityRef*r,int n,uint64_t gen,int(*c)(void*),void*u){unsigned i=Owner(r,n,gen,c,u);C1FaceFrame*f=cod1FaceFrames+i;CHECK(!f->open&&f->tick==950&&!begins[i]);++begins[i];Trace('B',i);f->open=1;f->done=f->count=0;f->tick=cod1GenericActors[i].tick=n;f->frame=gen;f->gameFrame=level.framenum;return 1;}
static int CourseClockStep46(const GscEntityRef*r,int n,uint64_t gen,int*resume,int(*c)(void*),void*u){unsigned i=Owner(r,n,gen,c,u);C1FaceFrame*f=cod1FaceFrames+i;CHECK(f->open&&!f->done&&!f->count);++steps[i];Trace('S',i);*resume=steps[i]<=(unsigned)parts[i];f->done=!*resume;f->count=1;markerSeen=(unsigned)cod1GenericActors[i].revision;return 1;}
static int CourseClockDrain46(const GscEntityRef*r,int n,uint64_t gen,int(*c)(void*),int(*deliver)(void*,const cod1ActorFaceNote_t*),void*u){unsigned i=Owner(r,n,gen,c,u);C1FaceFrame*f=cod1FaceFrames+i;CHECK(deliver==FoleyPrivateFrameNote&&f->count==1);++drains[i];Trace('D',i);f->count=0;if(f->done)f->open=0;return 1;}
static int CourseClockBucket46(const GscEntityRef*r,int n,uint64_t gen,const cod1ActorLease_t*l,int*dead){unsigned i=Owner(r,n,gen,Current,&contextValue);CHECK(l&&ActorLeaseValid(l)&&cod1FaceFrames[i].open&&!cod1FaceFrames[i].count);++vms[i];++totalVM;Trace('V',i);*dead=0;if(retireActor==i+1){alive[i]=0;retired[i]=1;cod1FaceFrames[i].open=0;*dead=1;retireActor=0;}return 1;}
static int CourseClockSample46(const GscEntityRef*r,int n,float*w,float p[2][21],float f[2][25],int(*c)(void*),void*u){cod1ActorLease_t l;CHECK(n==1000&&c(u)&&ActorGoalLease(r,&l));(void)w;(void)p;(void)f;++samples[l.actorIndex];Trace('P',l.actorIndex);return 1;}
static int Expired(void){++budgetChecks;if(budgetFault){unsigned f=budgetFault;budgetFault=0;switch(f){case 1:cod1LocoResources.revision++;break;case 2:level.time++;break;case 3:sessionOK=0;break;default:CHECK(0);}}return totalVM>=budgetTarget;}
#include "slice_dispatch.inc"
#include "slice_course.inc"
static void Reset(void){unsigned i;memset(cod1GenericActors,0,sizeof(cod1GenericActors));memset(cod1FaceFrames,0,sizeof(cod1FaceFrames));memset(cod1Actors,0,sizeof(cod1Actors));memset(notes,0,sizeof(notes));memset(alive,0,sizeof(alive));memset(retired,0,sizeof(retired));memset(begins,0,sizeof(begins));memset(steps,0,sizeof(steps));memset(drains,0,sizeof(drains));memset(vms,0,sizeof(vms));memset(samples,0,sizeof(samples));
 level.time=1000;level.previousTime=950;level.framenum=11;level.spawning=level.restarted=0;cod1EntityEpoch=cod1GenericEpoch=77;cod1GenericReceipt=19;cod1GenericLookRevision=1;cod1FaceResources.revision=2;cod1ScriptedResources.revision=3;cod1JumperResources.revision=4;cod1LocoResources.revision=5;totalVM=budgetChecks=budgetFault=retireActor=markerSeen=0;sessionOK=cod1EntityReady=1;budgetTarget=1;traceLen=0;trace[0]=0;
 for(i=0;i<3;i++){C1GARecord*r=cod1GenericActors+i;C1FaceFrame*f=cod1FaceFrames+i;cod1ActorScriptedController_t*o=&cod1Actors[i].scriptedController;alive[i]=1;parts[i]=i==2?1:2;r->used=1;r->tick=950;r->runtime=71;r->catalog=73;r->notify=notes+i;r->notify->ownerIdentity=i+40;r->lease.entity.epoch=77;r->lease.entity.generation=i+1;r->lease.entity.slot=i+10;r->lease.serial=i+20;r->lease.actorIndex=i;f->selected=f->scripted=1;f->tick=950;f->frame=2;f->gameFrame=10;f->runtime=71;f->catalog=73;f->identity=r->notify->ownerIdentity;f->lease=r->lease;o->entered=1;o->initTask=1;o->actorSerial=r->lease.serial;o->runtime=71;o->catalog=73;}
}
static int Run(CourseClockCursor*c){return TrainingCourseClockSteps(c,&cod1GenericActors[0].lease.entity,1000,3,Current,&contextValue,Expired);}
static void Mutate(unsigned k,C1ActorClockContinuation*c){switch(k){case 0:level.time++;break;case 1:level.previousTime++;break;case 2:level.framenum++;break;case 3:cod1EntityEpoch++;break;case 4:cod1GenericEpoch++;break;case 5:cod1GenericReceipt++;break;case 6:cod1GenericLookRevision++;break;case 7:cod1FaceResources.revision++;break;case 8:cod1ScriptedResources.revision++;break;case 9:cod1JumperResources.revision++;break;case 10:cod1LocoResources.revision++;break;case 11:cod1GenericActors[0].lease.serial++;break;case 12:cod1GenericActors[0].notify->ownerIdentity++;break;case 13:cod1FaceFrames[0].frame++;break;case 14:cod1FaceFrames[0].count=1;break;case 15:cod1FaceFrames[0].poisoned=1;break;case 16:cod1FaceFrames[0].open=0;break;case 17:c->current=DifferentCurrent;break;case 18:c->context=NULL;break;case 19:alive[0]=0;break;case 20:cod1FaceFrames[0].runtime++;break;case 21:level.restarted=1;break;case 22:cod1EntityReady=0;break;default:CHECK(0);}}
int main(void){CourseClockCursor c;unsigned k,initialVM;Reset();memset(&c,0,sizeof(c));CHECK(Run(&c)==2);initialVM=totalVM;
#if SLICE_CANDIDATE
 CHECK(initialVM==1&&c.stage==3&&c.next==0&&c.continuation.active&&cod1FaceFrames[0].open&&!cod1FaceFrames[0].done);budgetTarget=2;CHECK(Run(&c)==2&&totalVM==2&&begins[0]==1);budgetTarget=3;CHECK(Run(&c)==2&&c.stage==4&&c.next==0&&totalVM==3&&cod1FaceFrames[1].open);budgetTarget=4;CHECK(Run(&c)==2&&c.next==0&&totalVM==4);budgetTarget=5;CHECK(Run(&c)==2&&c.next==1&&totalVM==5);budgetTarget=100;CHECK(Run(&c)==1&&c.next==2&&!c.continuation.active);CHECK(totalVM==5&&begins[0]==1&&begins[1]==1&&begins[2]==1&&steps[0]==3&&steps[1]==3&&steps[2]==2);++cases;
 for(k=0;k<23;k++){unsigned before;Reset();memset(&c,0,sizeof(c));CHECK(Run(&c)==2);before=steps[0];Mutate(k,&c.continuation);{int result=Run(&c);if(result||steps[0]!=before||c.continuation.active)fprintf(stderr,"FAULT k=%u result=%d step=%u before=%u active=%d\n",k,result,steps[0],before,c.continuation.active);CHECK(!result&&steps[0]==before&&!c.continuation.active);}++cases;}
 for(k=1;k<=3;k++){Reset();memset(&c,0,sizeof(c));budgetFault=k;/* Fault only on post-VM deadline,not preparation. */budgetTarget=1;CHECK(!FoleyPrivateSelectedBeforeVm(&cod1GenericActors[0].lease.entity,1000,3,Current,&contextValue,&c.instructorLease,&c.continuation,Expired)&&!c.continuation.active);++cases;}
 Reset();memset(&c,0,sizeof(c));CHECK(Run(&c)==2);cod1GenericActors[0].revision=99;budgetTarget=2;CHECK(Run(&c)==2&&markerSeen==99&&begins[0]==1);++cases;
 Reset();memset(&c,0,sizeof(c));retireActor=1;CHECK(Run(&c)==2&&c.stage==4&&!alive[0]&&retired[0]&&!c.continuation.active);budgetTarget=3;CHECK(Run(&c)==2&&c.next==0&&totalVM==3);++cases;
 Reset();memset(&c,0,sizeof(c));CHECK(Run(&c)==2);cod1GenericActors[0].lease.entity.generation++;CHECK(!Run(&c)&&!c.continuation.active);++cases;
 Reset();memset(&c,0,sizeof(c));budgetTarget=0;CHECK(Run(&c)==2&&c.stage==1&&c.next==1&&!begins[0]&&!begins[1]&&!c.continuation.active);budgetTarget=100;CHECK(Run(&c)==1&&totalVM==5&&begins[0]==1&&begins[1]==1&&begins[2]==1);++cases;
 Reset();CHECK(TrainingCourseClocksBeforeVmSlice(&cod1GenericActors[0].lease.entity,1000,3,Current,&contextValue,0,Expired)==2&&steps[0]==1);budgetTarget=100;CHECK(TrainingCourseClocksBeforeVmSlice(&cod1GenericActors[0].lease.entity,1000,3,Current,&contextValue,1,Expired)==1&&totalVM==5&&begins[0]==1);++cases;
 Reset();retireActor=1;CHECK(TrainingCourseClocksBeforeVmSlice(&cod1GenericActors[0].lease.entity,1000,3,Current,&contextValue,0,Expired)==2&&!alive[0]&&retired[0]);budgetTarget=100;CHECK(TrainingCourseClocksBeforeVmSlice(&cod1GenericActors[0].lease.entity,1000,3,Current,&contextValue,1,Expired)==1&&totalVM==4&&begins[0]==1);++cases;
 Reset();CHECK(TrainingCourseClocksBeforeVmSlice(&cod1GenericActors[0].lease.entity,1000,3,Current,&contextValue,0,Expired)==2);alive[0]=0;retired[0]=1;CHECK(!TrainingCourseClocksBeforeVmSlice(&cod1GenericActors[0].lease.entity,1000,3,Current,&contextValue,1,Expired)&&steps[0]==1);alive[0]=1;CHECK(!TrainingCourseClocksBeforeVmSlice(&cod1GenericActors[0].lease.entity,1000,3,Current,&contextValue,1,Expired)&&steps[0]==1);++cases;
#else
 CHECK(initialVM==2&&c.stage==3&&c.next==0&&!c.continuation.active&&cod1FaceFrames[0].done&&!cod1FaceFrames[0].open);++cases;
#endif
 Reset();memset(&c,0,sizeof(c));CHECK(TrainingCourseClockSteps(&c,&cod1GenericActors[0].lease.entity,1000,3,Current,&contextValue,NULL)==1&&totalVM==5&&begins[0]==1&&begins[1]==1&&begins[2]==1);++cases;
 printf("COURSE_SLICE_RESULT candidate=%d cases=%u initial_vm=%u native_deadline_after_partial=%d no_repeat_begin=1\n",SLICE_CANDIDATE,cases,initialVM,SLICE_CANDIDATE);return 0;
}
