/* Actual E0659Current and E0659Visit with controlled providers. */
static struct { int previousTime,time,framenum; } level;
static struct { struct {int scriptEventIndex;} scriptStatus; } g_entities[1024];
static int g_frameSliceEntity,g_frameSliceCursor;
static int injected,reading,seen,observed,calls,finish,checks,witness;
static C141Seal expected;
static void G_Printf(const char*fmt,int time,int frame,int slot,int start,int result,int after,int count,int miss){
 assert(strstr(fmt,"grant=0")&&time==level.time&&frame==level.framenum&&slot==x42.slot);
 ++seen;observed=result;calls=start;finish=after;checks=count;witness=miss;
}
static int M47Check(const void*unused){(void)unused;return injected!=1;}
static int G_Cod1EntityCapture(const void*unused,GscEntityRef*ref){
 (void)unused;*ref=expected.ref;return injected!=2;
}
#include "../bound.inc"
int C141Read(C141Seal*p){
 size_t off=offsetof(C141Seal,session);
 if(injected==3)return -116;
 if(injected==4)return 0;
 if(injected==5&&!reading){reading=1;assert(!E0659Current(x42.row+1));reading=0;}
 memcpy((unsigned char*)p+off,(const unsigned char*)&expected+off,sizeof(*p)-off);
 if(injected>=1000)((unsigned char*)p)[injected-1000]^=1;
 return 1;
}
int E0659Observe(const C141Seal*p){
 C141Seal other=*p;
 ++observed;
 assert(!E0659Current(NULL)&&!E0659Current(&other));
 switch(injected){
 case 6:E0659Visit();break;
 case 7:++m47.stamp;break;
 case 8:++level.time;break;
 case 9:++g_frameSliceCursor;break;
 case 10:++g_entities[X42_SLOT].scriptStatus.scriptEventIndex;break;
 case 11:x42.active=0;break;
 case 12:++m47.aiMod;break;
 case 13:++x42Visits;break;
 case 14:++m47.id.task;break;
 case 15:++x42.row[0].actor;break;
 case 16:++x42.row[1].init;break;
 default:break;
 }
 if(injected)return E0659Current(p)?99:-20;
 assert(E0659Current(p));
 return 1;
}
static void setup(void){
 assert(!e0659Bound&&!e0659Checking);
 memset(&expected,0,sizeof(expected));memset(&x42,0,sizeof(x42));memset(&m47,0,sizeof(m47));
 expected.ref=(GscEntityRef){1,X42_SLOT,1};
 expected.previous=level.previousTime=1100;expected.now=level.time=1150;expected.gameFrame=level.framenum=19;
 expected.session=1;expected.early=12;expected.program=3;expected.runtime=2;expected.catalog=1;
 expected.actor=m47.id.serial=1;expected.identity=m47.id.identity=2;expected.init=m47.id.task=101;
 expected.controller=3;expected.aux=1;expected.tree=2;expected.record=3;
 memcpy(x42.row,&expected,sizeof(expected));memcpy(x42.row+1,&expected,sizeof(expected));
 x42.active=x42.taken=x42.link=x42.terminal=x42.rc[0]=x42.rc[1]=x42Visits=1;
 x42.check[0]=x42.check[1]=x42.passed=1;x42.event[1]=-1;
 x42.slot=x42.outer=g_frameSliceEntity=g_frameSliceCursor=X42_SLOT;
 g_entities[X42_SLOT].scriptStatus.scriptEventIndex=-1;
 injected=reading=seen=observed=calls=finish=checks=witness=0;
 assert(!E0659Current(x42.row+1));
}
static int total;
static void refused(int start){
 E0659Visit();
 assert(!e0659Bound&&!E0659Current(x42.row+1));
 assert(seen==1&&calls==start&&!finish&&witness<0&&observed==(start?-20:0));
 E0659Visit();assert(seen==1);
 ++total;
}
int main(void){
 int *v[]={&x42.taken,&x42.terminal,&x42.record,&x42.motion,&x42.link,&x42.rc[0],&x42.rc[1],
   &x42.event[1],&x42.check[0],&x42.check[1],&x42.passed,&x42Visits,&x42.slot,&x42.outer,&m47.phase};
 setup();E0659Visit();
 assert(seen==1&&calls==1&&observed==1&&finish==1&&!witness&&checks==3&&!e0659Bound);
 E0659Visit();assert(seen==1&&!E0659Current(x42.row+1));
 setup();x42.active=0;E0659Visit();assert(!seen);
 for(int i=1;i<=16;i++){setup();injected=i;refused(i>=6);}
 for(size_t j=0;j<sizeof(v)/sizeof(*v);++j){setup();*v[j]=!*v[j];refused(0);}
 for(size_t j=0;j<sizeof(C141Seal);++j){
  setup();injected=(int)j+1000;refused(0);
  for(unsigned k=0;k<2;k++){setup();((unsigned char*)&x42.row[k])[j]^=1;refused(0);}
 }
 assert(total==(int)(31+3*sizeof(C141Seal)));
 printf("E0659 guard OK one observed, inactive and repeat closed, refused=%d seal=%u\n",total,(unsigned)sizeof(C141Seal));
 return 0;
}
