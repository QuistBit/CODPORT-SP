/* Synthetic topology, actual dense validators, SetGoal and SetWeight wrappers.
 * Instrument just the two explicit transfers in each SetWeightInner. */
#include <stdio.h>
#include <assert.h>
#include <windows.h>
#include "cod1_actor_generic_tree14.h"
static unsigned attempts,failAt,releases,traffic,requested;
static void *reserve45(size_t n){
 requested+=(unsigned)n;
 if(++attempts==failAt)return NULL;
 return malloc(n);
}
static void release45(void*p){assert(p);releases++;free(p);}
static void *copy45(void*d,const void*s,size_t n){
 traffic+=(unsigned)n;
 return memcpy(d,s,n);
}
#define malloc reserve45
#define free release45
#define memcpy copy45
#include "cod1_actor_aim_weight14.h"
#undef COD1_ACTOR_AIM_WEIGHT14_H
#define C1AAW14_SetWeightInner NewInner
#define C1AAW14_SetWeight NewWeight
#include "proposal.h"
#undef C1AAW14_SetWeightInner
#undef C1AAW14_SetWeight
#undef memcpy
#undef free
#undef malloc
typedef c1atl14Node_t Node;
typedef c1agt14Definition_t Def;
typedef int (*Proc)(const Def*,Node*,unsigned,unsigned,float,float,float);
enum {MAX45=4096, ACTOR=2078};
static Def d[MAX45],backup[MAX45];
static Node original[MAX45+2],a[MAX45+2],b[MAX45+2];
static unsigned pairs,passes,denials,batches;
static void reset(unsigned fail){
 attempts=releases=traffic=requested=0;
 failAt=fail;
}
static void make(unsigned count,unsigned sync){
 unsigned i;
 memset(d,0,sizeof d);memset(original,0,sizeof original);
 for(i=0;i<count;i++){
  Node*n=original+1+i;
  if(i){d[i].parent=(i-1)/2;d[d[i].parent].children++;}
  n->rate=1;
  if(i<11||i==count-1){
   n->currentWeight=n->goalWeight=(float)(i%3)*.25f;
   n->phase=.875f;n->oldPhase=.625f;n->cycle=i;n->oldCycle=i+1;
  }
 }
 if(sync)d[sync].flags=4;
 memset(original,0xb7,sizeof(Node));memset(original+count+1,0x88,sizeof(Node));
}
static void pair(unsigned count,unsigned t,float weight,float time,float rate,unsigned fail,int expected){
 int old,now;unsigned req,copies,alloc,frees,csr;
 memcpy(backup,d,sizeof d);memcpy(a,original,sizeof a);memcpy(b,original,sizeof b);
 csr=_mm_getcsr();reset(fail);
 old=C1AAW14_SetWeight(d,a+1,count,t,weight,time,rate);
 assert(csr==_mm_getcsr());
 req=requested;copies=traffic;alloc=attempts;frees=releases;
 reset(fail);
 now=NewWeight(d,b+1,count,t,weight,time,rate);
 assert(csr==_mm_getcsr());
 assert(old==now&&old==expected&&!memcmp(a,b,sizeof a)&&!memcmp(backup,d,sizeof d));
 assert(alloc==attempts&&req==requested&&frees==releases);
 assert(req==alloc*count*sizeof(Node)&&alloc<=1);
 assert(copies==traffic*count&&traffic==(releases+now)*sizeof(Node));
 assert(!memcmp(original,b,sizeof(Node)));
 if(count<=MAX45)assert(!memcmp(original+count+1,b+count+1,sizeof(Node)));
 if(!now){assert(!memcmp(original,b,sizeof b));denials++;}else passes++;
 pairs++;
}
typedef struct {unsigned owner,epoch,revision,busy,calls;Node live[ACTOR];} Owner;
static Owner x,y;
static int transaction(Proc p,Owner*o,int mode){
 unsigned who=o->owner,epoch=o->epoch,revision=o->revision,i;
 static const unsigned target[3]={283,255,281};
 Node stage[ACTOR];int ok=0;
 if(o->busy)return 0;
 o->busy=1;
 memcpy(stage,o->live,sizeof stage);
 for(i=0;i<3;i++)
  if(!p(d,stage,ACTOR,target[i],mode==4+(int)i?-1:.5f,.05f,1))goto done;
 /* Simulate current. Entry, lease and callback logic are not compiled GAME. */
 o->calls++;
 assert(!memcmp(o->live,original+1,sizeof stage));
 if(mode==7)o->owner++;
 if(mode==8)o->revision++;
 if(mode==9){o->epoch++;memset(o->live,0x71,sizeof stage);}
 if(mode==10)assert(!transaction(p,o,0));
 if(mode==11||who!=o->owner||epoch!=o->epoch||revision!=o->revision)goto done;
 memcpy(o->live,stage,sizeof stage);o->revision++;ok=1;
done:o->busy=0;return ok;
}
static void batch(int mode){
 int old,now;unsigned bytes,alloc,frees;
 memset(&x,0,sizeof x);x.owner=5;x.epoch=42;x.revision=77;
 memcpy(x.live,original+1,sizeof x.live);y=x;
 reset(mode>=1&&mode<=3?mode:0);
 old=transaction(C1AAW14_SetWeight,&x,mode);bytes=traffic;alloc=attempts;frees=releases;
 reset(mode>=1&&mode<=3?mode:0);
 now=transaction(NewWeight,&y,mode);
 assert(old==now&&now==(mode==0||mode==10)&&!memcmp(&x,&y,sizeof x));
 assert(bytes==traffic*ACTOR&&attempts==alloc&&releases==frees);
 if(!now&&mode!=9)assert(!memcmp(y.live,original+1,sizeof y.live));
 if(now)assert(traffic==192&&bytes==398976&&memcmp(y.live,original+1,sizeof y.live));
 batches++;
}
static long long cost(Proc p){
 unsigned i;
 LARGE_INTEGER start,end;
 memcpy(a,original,sizeof a);
 reset(0);
 QueryPerformanceCounter(&start);
 for(i=0;i<3933;i++)assert(p(d,a+1,ACTOR,i%3==0?283:i%3==1?255:281,(i&1)?.4f:.6f,.05f,1));
 QueryPerformanceCounter(&end);
 assert(attempts==3933&&releases==3933);
 assert(traffic==(p==NewWeight?251712u:523057536u));
 return end.QuadPart-start.QuadPart;
}
int main(void){
 static unsigned sizes[]={1,2,7,31,255,2078,4096};
 unsigned i,j,k,t,csr=_mm_getcsr();LARGE_INTEGER hz;
 float nanValue,denormValue,negZero;uint32_t bits=0x7fc00001;
 _set_error_mode(_OUT_TO_STDERR);memcpy(&nanValue,&bits,4);bits=1;memcpy(&denormValue,&bits,4);bits=0x80000000;memcpy(&negZero,&bits,4);
 for(i=0;i<sizeof(sizes)/sizeof(sizes[0]);i++){
  unsigned n=sizes[i];
  for(j=0;j<2;j++){
   make(n,j&&n>=7?1:0);
   for(k=0;k<6;k++){
    t=k==0?0:k==1?n-1:k==2?n/2:k==3?n/4:k==4?n/3:n/5;
    pair(n,t,.5f,.05f,1,0,1);pair(n,t,negZero,0,1,0,1);
    pair(n,t,denormValue,.1f,1,0,1);pair(n,t,1,.05f,1,1,0);
    pair(n,t,nanValue,.05f,1,0,0);pair(n,t,1,-1,1,0,0);
    pair(n,t,1,.05f,-1,0,t==0);pair(n,n,1,0,1,0,0);
   }
  }
 }
 make(7,1);
 original[1].currentWeight=original[2].currentWeight=original[4].currentWeight=1;
 pair(7,3,.8f,0,1,0,1);pair(7,1,.5f,.01f,1,0,1);
 original[7].phase=nanValue;pair(7,1,.3f,0,1,0,0);
 make(7,1);d[3].parent=9;pair(7,3,.3f,0,1,0,0);
 make(7,1);d[1].children++;pair(7,3,.3f,0,1,0,0);
 pair(0,0,1,0,1,0,0);pair(MAX45+1,0,1,0,1,0,0);
 for(i=65;i<=66;i++){
  make(i,1);
  for(j=0;j<i;j++){d[j].parent=j?j-1:0;d[j].children=j+1<i;}
  pair(i,i-1,.8f,0,1,0,i==65);
 }
 make(ACTOR,0);
 _mm_setcsr((csr&~0x6000u)|0x2000u);
 pair(ACTOR,255,.25f,.05f,1,0,1);_mm_setcsr(csr);
 for(i=0;i<12;i++)batch((int)i);
 QueryPerformanceFrequency(&hz);
 printf("pairs=%u passes=%u denials=%u batches=%u hz=%lld\n",pairs,passes,denials,batches,hz.QuadPart);
 cost(C1AAW14_SetWeight);cost(NewWeight);
 for(i=0;i<8;i++){
  long long first=cost(i%2?NewWeight:C1AAW14_SetWeight);
  long long second=cost(i%2?C1AAW14_SetWeight:NewWeight);
  printf("%lld %lld\n",i%2?second:first,i%2?first:second);
 }
 return 0;
}
