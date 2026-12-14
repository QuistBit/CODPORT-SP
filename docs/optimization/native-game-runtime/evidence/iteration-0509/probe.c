#include <stdio.h>
#include <stdlib.h>
#include <math.h>
#include "q_shared.h"
#include "cod1_spatial.h"
#include "gsc_fixture.h"
#include "../qcommon/cod1_actor_root_interval14.h"
#include "motion.inc"
#include "g_cod1_actor_ground6.h"
#include "g_cod1_actor_motion_area.h"
#define CHECK(x) do{if(!(x)){printf("row %d line %d failed %s\n",row,__LINE__,#x);exit(1);}}while(0)
static int row;
static void read32(void *dst,int count){
 for(int i=0;i<count;i++){
  unsigned value;
  CHECK(scanf("%u",&value)==1);memcpy((char*)dst+4*i,&value,4);
 }
}
typedef struct {
 Ground6Capsule q[10];
 C1APTrace hit[10];
 int pos,len;
} Stream;
static void readStream(Stream *s){
 read32(&s->len,1);
 CHECK(s->len>=0&&s->len<=10);
 for(int i=0;i<s->len;i++){
  read32(&s->q[i],14);read32(&s->hit[i],12);
 }
}
static int current(void *opaque,const Ground6Request *r){
 return opaque&&r->slot==144;
}
static int support(void *opaque,const Ground6Capsule *q,c1ap14Trace_t *hit){
 Stream *s=opaque;
 int i=s->pos++;
 CHECK(i<s->len&&!memcmp(q,&s->q[i],sizeof(*q)));
 memcpy(hit,&s->hit[i],48);
 return 1;
}
static int physics(void *opaque,const float *start,const float *end,const float *mins,const float *maxs,
                   int slot,uint32_t mask,C1APTrace *hit){
 Stream *s=opaque;
 int i=s->pos++;
 CHECK(i<s->len);
 const Ground6Capsule *q=s->q+i;
 CHECK(q->slot==slot&&q->mask==mask);
 CHECK(!memcmp(start,q->start,12)&&!memcmp(mins,q->mins,12)&&!memcmp(maxs,q->maxs,12)&&!memcmp(end,q->end,12));
 *hit=s->hit[i];return 1;
}
#include "host.inc"
static void same(const void *actual,const void *expected,int words){
 for(int i=0;i<words;i++){
  unsigned got=C1APU(actual,i*4),want=C1APU(expected,i*4);
  if(got!=want){printf("offset %x got %08x expected %08x\n",i*4,got,want);CHECK(got==want);}
 }
}
_Static_assert(sizeof(Ground6Capsule)==56&&sizeof(C1APTrace)==48&&sizeof(c1ap14Trace_t)==48,"record");
int main(void){
 int count,queries=0,links=0,notifications=0,scratch=0,areas=0;
 read32(&count,1);
 for(row=1;row<=count;row++){
  Ground6Request r={0};
  Stream first={0},move={0},last={0};
  Ground6Provider api={&first,current,support};Ground6Plan p;
  c1apr14State_t middle={0},after={0};
  C1PredictionFacing facing={0};
  c1ari14Result_t root;
  C1PredictionStep stage={0};
  unsigned char life[264],input[264],output[264],local[92],submitted[264];
  unsigned flags,expectedFlags,ground,counter,nextCounter;
  int mode,note,link;
  read32(&r.entry,1);read32(&r.now,1);read32(&r.base,1);read32(&r.mode,1);read32(&mode,1);read32(&r.mask,1);
  r.slot=144;read32(r.origin,3);read32(&r.yaw,1);
  read32(&r.pose.disabled,6);read32(&middle.disabled,6);read32(&after.disabled,6);read32(&root,5);
  read32(life,66);read32(input,66);read32(output,66);read32(local,23);
  read32(&counter,1);read32(&nextCounter,1);read32(&flags,1);read32(&expectedFlags,1);
  read32(&ground,1);read32(&note,1);read32(&link,1);
  readStream(&first);readStream(&move);readStream(&last);
  if(r.entry){
   CHECK(Ground6Prepare(&r,&api,&p));
   CHECK(p.setTimers&&p.phase==400&&p.next==r.now+50&&p.deadline==r.now+550);
   r.pose=p.pose;
  }
  same(&r.pose.disabled,&middle.disabled,6);
  facing.now=r.now;facing.disabled=r.pose.disabled;facing.start=r.pose.start;facing.duration=r.pose.duration;facing.body=r.yaw;
  CHECK(ActorPredictionCompute(&facing,mode,&root,&stage.motion));
  CHECK(stage.motion.category==mode);
  memcpy(submitted,life,264);memcpy(submitted,r.origin,12);memcpy(submitted+0x2c,stage.motion.world,12);
  C1APSetU(submitted,0x40,stage.motion.physics);C1APSetF(submitted,0x44,800.f);
  same(submitted,input,66);
  begin(&move,life);
  CHECK(ActorPredictionMask(life)==expectedMask&&expectedMask);
  CHECK(ActorPredictionSolve(&stage,life,r.origin,flags,800.f,counter,ActorPredictionTrace,&testContext,NULL,NULL));
  CHECK(worldCalls==!!move.len&&traceCalls==move.len);
  CHECK(ActorPredictionMask(stage.move.physics)==expectedMask&&ActorPredictionReadCurrent(&testContext));
  movement+=traceCalls;worlds+=worldCalls;
  CHECK(stage.move.result==1&&stage.flags==expectedFlags&&stage.move.counter==nextCounter);
  CHECK(stage.ground==ground&&stage.changed==note);
  same(stage.move.physics,output,66);
  if(memcmp(stage.move.local,local,92)){
   CHECK(counter==nextCounter&&move.len==0);
   for(int i=0;i<92;i++)CHECK(!stage.move.local[i]);
   scratch++;
  }
  unsigned team;
  read32(&team,1);
  for(int j=0;j<2;j++){
   C1ActorAreaQuery area,observed;
   float origin[3];
   int ready;
   read32(&ready,1);memcpy(origin,stage.move.physics,12);
   memset(&observed,0xab,sizeof(observed));area=observed;
   CHECK(C1ActorAreaPrepare(j?C1AreaSecondary:C1AreaTeam,team,origin,&area)==ready);
   if(ready){read32(&observed,8);areas++;}
   same(&area,&observed,8);
  }
  r.pose.start=stage.motion.body.start;r.pose.duration=stage.motion.body.duration;
  r.entry=0;r.mode=mode;r.yaw=stage.motion.body.yaw;
  memcpy(r.origin,stage.move.physics,12);api.owner=&last;
  CHECK(Ground6Prepare(&r,&api,&p));
  CHECK(!p.setTimers&&p.relink==link);
  same(&p.pose.disabled,&after.disabled,6);
  CHECK(first.pos==first.len&&move.pos==move.len&&last.pos==last.len);
  queries+=first.pos+move.pos+last.pos;
  links+=link;notifications+=note;
 }
 {
  C1ActorAreaQuery area,original;
  float v[3]={0};
  memset(&area,0xcd,sizeof(area));original=area;
  CHECK(C1ActorAreaPrepare(C1AreaTeam,5,v,&area)==C1AreaInvalid);
  memset(v,0xff,4);
  CHECK(C1ActorAreaPrepare(C1AreaSecondary,2,v,&area)==C1AreaInvalid);
  same(&area,&original,8);
 }
 denied();
 printf("PASS traces=%d worlds=%d refusals=%d rows=%d capsules=%d links=%d ground=%d scratch_differences=%d areas=%d\n",movement,worlds,controls,count,queries,links,notifications,scratch,areas);
 return 0;
}
