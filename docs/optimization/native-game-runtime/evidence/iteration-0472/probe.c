#include <stdio.h>
#include <stdlib.h>
#include "g_cod1_actor_ground6.h"
#include "../qcommon/cod1_actor_prone_controller14.h"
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
 c1ap14Trace_t hit[10];
 int pos,len,mode,checks;
 Ground6Request *live;
} Test;
static int current(void *opaque,const Ground6Request *r){
 Test *t=opaque;
 CHECK(r==t->live);t->checks++;
 return !(t->mode==1&&t->pos==t->len)&&!(t->mode==5&&t->checks==2*t->len+2);
}
static int trace(void *opaque,const Ground6Capsule *q,c1ap14Trace_t *hit){
 Test *t=opaque;
 int i=t->pos++;
 CHECK(i<t->len);
 if(memcmp(&t->q[i],q,sizeof(*q))){
  printf("trace %d xy got %.9g %.9g want %.9g %.9g\n",i,q->end[0],q->end[1],t->q[i].end[0],t->q[i].end[1]);
  CHECK(0);
 }
 *hit=t->hit[i];
 if(t->pos==t->len)switch(t->mode){
  case 2:memset(hit->end,0xff,4);break;
  case 3:t->live->now++;break;
  case 4:return 0;
  case 6:((Ground6Capsule*)q)->slot++;break;
 }
 return 1;
}
_Static_assert(sizeof(Ground6Capsule)==56&&sizeof(Ground6Request)-offsetof(Ground6Request,now)==44,"input");
int main(void){
 int count,traces=0,links=0,tags=0,controls=0;
 read32(&count,1);
 for(row=1;row<=count;row++){
  Ground6Request r={0};
  Test t={0};Ground6Provider api={&t,current,trace};Ground6Plan p;
  c1apr14State_t expected={0},observed={0},copy;
  int clock[4],link,tag;float raw[8];
  read32(&r.now,11);read32(&r.pose.disabled,6);
  read32(&expected.disabled,6);read32(&observed.disabled,6);read32(clock,4);read32(&link,1);read32(&tag,1);read32(&t.len,1);
  CHECK(t.len==0||t.len==9||t.len==10);t.live=&r;
  for(int j=0;j<t.len;j++){
   int solid;
   read32(&t.q[j],14);read32(&t.hit[j],4);read32(&solid,1);
   t.hit[j].startsolid=(unsigned char)solid;
  }
  CHECK(Ground6Prepare(&r,&api,&p));
  CHECK(t.pos==t.len&&p.setTimers==r.entry&&p.relink==link);
  if(r.entry)CHECK(clock[0]==r.now&&clock[1]==p.phase&&clock[2]==p.next&&clock[3]==p.deadline);
  if(memcmp(&p.pose,&expected,sizeof(expected))){
   printf("got %.9g %.9g %.9g want %.9g %.9g %.9g\n",p.pose.height,p.pose.bodyPitch,p.pose.feetPitch,expected.height,expected.bodyPitch,expected.feetPitch);
   CHECK(0);
  }
  copy=p.pose;CHECK(C1APR14_Controller(&copy,r.now,raw)==tag);
  CHECK(!memcmp(&observed,&copy,sizeof(copy)));
  traces+=t.len;links+=link;tags+=tag;
  if(row==1)for(int mode=1;mode<=6;mode++){
   Ground6Plan empty;
   Ground6Request old=r;
   memset(&empty,0xab,sizeof(empty));p=empty;
   t.mode=mode;t.pos=t.checks=0;
   CHECK(!Ground6Prepare(&r,&api,&p)&&!memcmp(&empty,&p,sizeof(p))&&t.pos==t.len);
   r=old;controls++;
  }
 }
 printf("PASS rows=%d traces=%d links=%d tags=%d controls=%d\n",count,traces,links,tags,controls);
 return 0;
}
