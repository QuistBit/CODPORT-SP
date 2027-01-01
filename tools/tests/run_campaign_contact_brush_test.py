"""Exercise overlapping broadphase candidates in the real brush contact code."""
import argparse
from pathlib import Path
import subprocess
import tempfile

ROOT = Path(__file__).resolve().parents[2]
FIXTURE = r"""
#include <assert.h>
#include <math.h>
#include <stdint.h>
#include <stdio.h>
#include <string.h>
enum {qfalse,qtrue,CONTENTS_TRIGGER=0x40000000};
typedef float vec3_t[3];
typedef struct {uint64_t epoch;unsigned slot,generation;} GscEntityRef;
typedef struct {int contents,linked,bmodel;vec3_t currentOrigin,currentAngles,mins,maxs;} Shape;
typedef struct {int modelindex;} State;
typedef struct ent {
 State s;Shape r;int client,touch,use,spawnflags;
 const char*classname,*target;float wait,random;int nextthink;void(*think)(struct ent*);
} gentity_t;
void multi_wait(gentity_t*e){e->nextthink=0;}
void G_FreeEntity(gentity_t*e){e->r.linked=0;}
uint32_t G_Cod1TriggerMultipleContents(int f){
 return ((f&8)?0u:0x40000000u)|((uint32_t)(f&7)<<18)|((f&16)?8u:0u);
}
typedef struct {GscEntityRef ref;int kind;unsigned nativeContents,flags;Shape shape;State state;} C1NWRow;
typedef int (*C1CWNotify)(void*,const GscEntityRef*,int(*)(void*),void*);
typedef struct {GscEntityRef entity;uint64_t serial;int kind;} cod1ActorLease_t;
typedef struct {int version,bytes;unsigned contentsMask;vec3_t mins,maxs;} cod1SpatialAreaQuery_t;
enum {MAX_GENTITIES=6, COD1_SPATIAL_OK=1, COD1_SPATIAL_VERSION=1, COD1_ACTOR_LEASE_ACTOR=2};
static struct {int sealed,revision;} cod1ContactMap={1,3};
static struct {int num_entities,time,framenum;} level={6,1100,22};
static int G_Cod1EntitySameAllocation(const GscEntityRef*r){return r&&r->slot==0&&r->epoch==17&&r->generation==1;}
typedef struct {
 cod1ActorLease_t lease;
 cod1SpatialAreaQuery_t box;
 uint64_t revision,epoch;
 int busy,count,frame;
 int now,cancelled,used;unsigned teamMask;
 void*pending;C1NWRow rows[6];
} C1CWWorld;
static C1CWWorld cod1ContactWorld;
static gentity_t g_entities[6];
static int hit,clockOk,generation[6],probes,offers,recipient,fail,queued,history[6],order[6];
static int G_Cod1PathTriggerMultipleCurrent(const GscEntityRef*r){
 return r->epoch==17&&r->slot>0&&r->slot<=3&&generation[r->slot]==r->generation;
}
static int G_Cod1PathTriggerHurtCurrent(const GscEntityRef*r){
 return G_Cod1PathTriggerMultipleCurrent(r)&&g_entities[r->slot].r.contents==0x405c0008u&&
        g_entities[r->slot].classname&&!strcmp(g_entities[r->slot].classname,"trigger_hurt");
}
static int Cod1DoorCurrent(const GscEntityRef*r){
 if(r->slot==5)return r->epoch==17&&r->generation==generation[5]&&
    g_entities[5].classname&&!strcmp(g_entities[5].classname,"func_door_rotating")&&generation[1]==1;
 return G_Cod1PathTriggerMultipleCurrent(r)&&g_entities[r->slot].classname&&
        !strcmp(g_entities[r->slot].classname,"noclass")&&generation[5]==1;
}
static int authored[6];
static int Cod1PathProjectionRecord(const GscEntityRef*r){
 return r->epoch==17&&r->slot>=1&&r->slot<=3&&g_entities[r->slot].spawnflags==authored[r->slot];
}
int G_Cod1DamageTriggerThreadCurrent(const GscEntityRef*r,uint64_t serial){
 return r->generation==serial&&generation[r->slot]==serial;
}
static int Cod1ContactWorldSame(const C1CWWorld*w){return !w->cancelled&&w->now==1100;}
static int Cod1ContactSweep(C1CWWorld*w,int prepare){
 if(w->busy){
  if(prepare)w->used=5;
  assert(w->count==6&&w->frame==22&&w->revision==3&&w->epoch==17);
 }else assert(!prepare&&w->pending);
 return Cod1ContactWorldSame(w)&&g_entities[0].r.currentOrigin[0]==100;
}
static int trap_EntityContactCapsule(float*lo,float*hi,const gentity_t*b){
 int i=(int)(b-g_entities);
 assert(i>=1&&i<=3&&lo[0]==85&&lo[1]==185&&hi[0]==115&&hi[1]==215&&lo[2]==4&&hi[2]==76);
 assert(!(probes&(1<<i)));
 probes|=1<<i;
 if(fail==1)hi[1]+=1;
 if(fail==2)clockOk=0;
 if(fail==3)g_entities[0].r.currentOrigin[0]+=1;
 if(fail==4)return -1;
 if(fail==5&&i==3)generation[1]++;
 if(fail==15&&i==1)g_entities[1].r.currentAngles[2]+=1;
 return (hit>>i)&1;
}
#include "g_cod1_contact_damage.inc"
int G_Cod1MapActorTriggerOffer(const GscEntityRef*actor,uint64_t serial,int now,
 const GscEntityRef*brush,int(*check)(void*),void*ctx){
 assert(offers>0&&recipient==brush->slot&&check(ctx));
 assert(!G_Cod1MapActorTriggerClaim(actor,serial+1,now,brush,check,ctx));
 assert(!G_Cod1MapActorTriggerClaim(actor,serial,now+1,brush,check,ctx));
 if(fail==10)return 1;
 assert(!G_Cod1MapTouchOwned(actor,serial,now,brush,check,ctx));
 assert(G_Cod1MapActorTriggerClaim(actor,serial,now,brush,check,ctx));
 assert(!G_Cod1MapTouchOwned(actor,serial,now,brush,check,ctx));
 assert(!G_Cod1MapActorTriggerClaim(actor,serial,now,brush,check,ctx));
 if(fail==11)return 0;
 if(fail==12){clockOk=0;return 1;}
 ++queued;
 if(fail==13)generation[recipient]++;
 return 1;
}
static int current(void*x){return x==&clockOk&&clockOk;}
static int deliver(void*x,const GscEntityRef*brush,int(*check)(void*),void*ctx){
 C1CWWorld*w=&cod1ContactWorld;
 assert(x==&clockOk&&probes==14&&offers<3&&check(ctx));
 assert(G_Cod1MapTouchOwned(&w->lease.entity,4,w->now,brush,check,ctx));
 assert(!G_Cod1MapTouchOwned(&w->lease.entity,4,w->now+50,brush,check,ctx));
 assert(!G_Cod1MapTouchOwned(&w->lease.entity,4,w->now,brush,check,x));
 assert(!G_Cod1MapActorTriggerClaim(&w->lease.entity,4,w->now,brush,check,ctx));
 history[offers++]=recipient=brush->slot;
 if(fail==14&&offers==1)generation[2]++;
 if(fail==9)g_entities[recipient].random=.25f;
 if(fail==6)generation[recipient]++;
 if(fail==7)clockOk=0;
 return fail==8?0:1;
}
static void reset(int a,int b,int c){
 C1CWWorld*w=&cod1ContactWorld;
 int slots[]={a,b,c,4,5};
 memset(w,0,sizeof(*w));memset(g_entities,0,sizeof(g_entities));memset(authored,0,sizeof(authored));
 w->lease.entity=(GscEntityRef){17,0,1};w->lease.serial=4;
 w->now=1100;w->teamMask=0x40000;w->used=5;
 g_entities[0].r=(Shape){0,1,0,{100,200,4},{0},{-15,-15,0},{15,15,72}};
 for(int j=0;j<w->used;j++){
  int i=order[j]=slots[j];
  C1NWRow*v=w->rows+j;
  v->ref=(GscEntityRef){17,i,1};generation[i]=1;
  v->kind=i==4?28:25;
  v->nativeContents=i==5?0x200000:0x405c0008u;
  g_entities[i].r.linked=g_entities[i].r.bmodel=1;
  g_entities[i].r.contents=CONTENTS_TRIGGER;g_entities[i].s.modelindex=17+i;
  v->shape=g_entities[i].r;v->state=g_entities[i].s;
 }
 hit=offers=recipient=probes=fail=queued=0;clockOk=1;
}
static int run(void){
 int n=Cod1ContactBrushes(&cod1ContactWorld,current,&clockOk,deliver,order);
 assert(!cod1ContactWorld.pending);return n;
}
static void multiple(int at,int flags){
 C1CWWorld*w=&cod1ContactWorld;
 C1NWRow*v=w->rows+at;
 gentity_t*e=g_entities+v->ref.slot;
 e->classname="trigger_multiple";e->spawnflags=flags;e->wait=.5f;
 e->r.linked=e->r.bmodel=1;e->r.contents=(int)G_Cod1TriggerMultipleContents(flags);
 v->shape=e->r;v->kind=22;v->nativeContents=e->r.contents;
}
/* Reproduce the actual area handoff. The first list sees all linked
 * rows, the second sees a single physical team brush. Neither list
 * substitutes for a positive capsule test. */
static int areaFault,maskedPasses;
static int Cod1ContactPickup(int kind){return kind==28;}
static int trap_EntitiesInBox(float*lo,float*hi,int*ids,int cap){
 assert(cap==6&&lo[0]==60&&hi[2]==56);
 for(int i=0;i<5;i++)ids[i]=5-i;
 if(areaFault==1)ids[4]=2;
 return 5;
}
static int trap_Cod1SpatialArea(cod1SpatialAreaQuery_t*q,int*ids,int cap,int*n){
 assert(cap==6&&q->version==1&&q->bytes==sizeof(*q));
 maskedPasses++;
 *n=0;
 if(q->contentsMask==0x800000u){
  if(areaFault==6){ids[0]=1;*n=1;}
  if(areaFault>=7&&areaFault!=9){ids[0]=5;*n=1;}
  if(areaFault==10)generation[5]++;
  return COD1_SPATIAL_OK;
 }
 assert(q->contentsMask==0x80000u);
 ids[0]=1;*n=1;
 if(areaFault>=7&&areaFault!=8){ids[1]=5;*n=2;}
 if(areaFault==2)*n=0;
 if(areaFault==3)ids[0]=2;
 if(areaFault==4)q->mins[0]++;
 if(areaFault==5)return 0;
 return COD1_SPATIAL_OK;
}
@AREA@
static void area(void){
 /* A team chain still accepts Actor touches with player touch disabled.
  * A box match alone must not queue activation or change the chain. */
 for(int bad=0;bad<=15;bad++){
  reset(1,2,3);multiple(0,bad==2?2:10);
  C1NWRow*v=cod1ContactWorld.rows;
  gentity_t*e=g_entities+1;
  v->kind=34;e->classname="trigger_friendlychain";e->target="red";
  areaFault=0;maskedPasses=0;hit=bad==1?0:2;
  cod1ActorLease_t a=cod1ContactWorld.lease;
  a.kind=COD1_ACTOR_LEASE_ACTOR;
  if(bad==2||bad==6)e->touch=1;
  if(bad==3)e->target=NULL;
  if(bad==4)e->target="";
  if(bad==5)e->classname="trigger_multiple";
  if(bad==7)e->think=multi_wait;
  if(bad==8)e->nextthink=1100;
  if(bad==9)e->r.currentOrigin[1]++;
  if(bad==10)fail=2;
  if(bad==11)generation[1]++;
  if(bad==12)v->kind=22;
  if(bad==13)fail=10;
  if(bad==14)fail=11;
  if(bad==15)fail=12;
  assert(G_Cod1MapActorContacts(&a,2,current,&clockOk,deliver)==(bad>2?0:bad==1?1:2));
  assert(!cod1ContactWorld.pending&&!cod1ContactWorld.busy&&!cod1ContactWorld.used);
  assert(offers==(bad==0||bad==2||bad>=13)&&queued==(bad==0||bad==2));
  if(bad<=2)assert(probes==14&&maskedPasses==2);
 }
 for(int i=0;i<=6;i++){
  for(int solid=0;solid<=1;solid++){
   reset(1,2,3);multiple(0,10);
   areaFault=i;maskedPasses=0;hit=solid?2:0;
   cod1ActorLease_t a=cod1ContactWorld.lease;
   a.kind=COD1_ACTOR_LEASE_ACTOR;
   int result=G_Cod1MapActorContacts(&a,2,current,&clockOk,deliver);
   assert(result==(i?0:1+solid));
   assert(!cod1ContactWorld.pending&&!cod1ContactWorld.busy&&!cod1ContactWorld.used);
   assert(probes==((i==0||i==6)?14:0));
   assert(offers==((i==0||i==6)?solid:0)&&queued==offers);
   assert(maskedPasses==(i==1?0:(i==0||i==6)?2:1));
  }
 }
 reset(1,2,3);multiple(0,10);hit=14;areaFault=0;maskedPasses=0;
 {
  cod1ActorLease_t a=cod1ContactWorld.lease;
  a.kind=COD1_ACTOR_LEASE_ACTOR;
  assert(G_Cod1MapActorContacts(&a,2,current,&clockOk,deliver)==2&&offers==3&&queued==1);
  assert(maskedPasses==2&&history[0]==3&&history[1]==2&&history[2]==1);
 }
 reset(1,2,3);multiple(0,10);hit=2;areaFault=0;
 cod1ActorLease_t a=cod1ContactWorld.lease;
 a.kind=COD1_ACTOR_LEASE_ACTOR;
 assert(!G_Cod1MapEmptyContacts(&a,2,current,&clockOk)&&!offers&&!probes&&!queued);
 for(int bad=0;bad<=9;bad++){
  reset(1,2,3);areaFault=0;maskedPasses=0;hit=bad==1?0:2;
  cod1ActorLease_t a=cod1ContactWorld.lease;
  C1NWRow*v=cod1ContactWorld.rows;
  gentity_t*e=g_entities+1;
  a.kind=COD1_ACTOR_LEASE_ACTOR;
  e->classname="noclass";e->r.bmodel=0;e->s.modelindex=0;
  e->r.contents=0x1c0000;v->nativeContents=e->r.contents;v->kind=33;
  v->shape=e->r;v->state=e->s;
  if(bad==2)generation[5]++;
  if(bad==3)generation[1]++;
  if(bad==4)e->r.currentOrigin[0]++;
  if(bad==5)v->shape.bmodel=e->r.bmodel=1;
  if(bad==6)v->state.modelindex=e->s.modelindex=2;
  if(bad==7)v->nativeContents=v->shape.contents=e->r.contents=0x80000;
  if(bad==8)fail=6;
  if(bad==9)e->classname="trigger_multiple";
  assert(G_Cod1MapActorContacts(&a,2,current,&clockOk,deliver)==(bad==0?2:bad==1?1:0));
  assert(offers==(bad==0||bad==8)&&!queued&&!cod1ContactWorld.pending&&!cod1ContactWorld.busy);
  if(bad<2)assert(probes==14&&maskedPasses==2);
 }
 for(int bad=0;bad<=12;bad++){
  reset(1,2,3);areaFault=bad<4?7+bad:7;maskedPasses=0;hit=2;
  cod1ActorLease_t a=cod1ContactWorld.lease;
  C1NWRow*v=cod1ContactWorld.rows;
  gentity_t*e=g_entities+1;
  a.kind=COD1_ACTOR_LEASE_ACTOR;
  e->classname="noclass";e->r.bmodel=0;e->s.modelindex=0;
  e->r.contents=0x1c0000;v->nativeContents=e->r.contents;v->kind=33;
  v->shape=e->r;v->state=e->s;
  v+=4;e=g_entities+5;
  e->classname="func_door_rotating";e->r.contents=-1;
  v->kind=10;v->flags=0x1000u;v->nativeContents=0xffffffffu;
  v->shape=e->r;v->state=e->s;
  if(bad==4)v->kind=11;
  if(bad==5)v->flags=0;
  if(bad==6)v->nativeContents&=~1u;
  if(bad==7)v->shape.contents=0;
  if(bad==8)v->shape.bmodel=0;
  if(bad==9)v->state.modelindex=0;
  if(bad==10)e->r.currentAngles[0]++;
  if(bad==11)e->classname="script_brushmodel";
  if(bad==12)generation[5]++;
  assert(G_Cod1MapActorContacts(&a,2,current,&clockOk,deliver)==(bad?0:2));
  assert(!queued&&!cod1ContactWorld.pending&&!cod1ContactWorld.busy);
  if(!bad)assert(offers==1&&recipient==1&&probes==14&&maskedPasses==2);
 }
 areaFault=0;
 puts("PASS team area, exact capsule, secondary mask, rotating door solid and box, stale or mismatched lists");
}
static void hurt(int at){
 C1NWRow*v=cod1ContactWorld.rows+at;
 gentity_t*e=g_entities+v->ref.slot;
 e->classname="trigger_hurt";e->r.contents=0x405c0008u;
 e->r.linked=e->r.bmodel=1;v->shape=e->r;v->kind=36;
}
static void teams(void){
 for(int i=1;i<=4;i*=2){
  reset(1,2,3);hurt(0);hurt(1);multiple(2,i);
  cod1ContactWorld.teamMask=i<<18;hit=14;
  order[0]=2;order[1]=3;order[2]=1;
  assert(run()==2&&queued==3&&history[0]==2&&history[1]==3&&history[2]==1);
  reset(1,2,3);hurt(0);hit=4;
  assert(run()==2&&offers==1&&!queued);
  reset(1,2,3);hurt(0);hit=2;fail=6;
  assert(!run()&&!queued);
  reset(1,2,3);hurt(0);hit=2;fail=10;
  assert(!run()&&!queued);
  reset(1,2,3);hurt(0);hit=2;g_entities[1].r.contents^=8;
  assert(!run()&&!offers);
 }
 puts("PASS hurt, multiple, damage brush mix across three teams, stale touch, missed claim");
 C1CWWorld*w=&cod1ContactWorld;
 for(int k=1;k<=4;k*=2)for(int other=0;other<4;other++){
  const int bits=k|(other<<3);
  reset(1,2,3);multiple(0,bits);w->teamMask=k<<18;
  hit=0;assert(run()==1&&probes==14&&!offers&&!queued);
  reset(1,2,3);multiple(0,bits);w->teamMask=k<<18;
  hit=2;assert(run()==2&&probes==14&&offers==1&&recipient==1&&queued==1);
  reset(1,2,3);multiple(0,bits);w->teamMask=k<<18;
  hit=4;assert(run()==2&&probes==14&&offers==1&&recipient==2&&!queued);
  reset(1,2,3);multiple(0,bits);w->teamMask=k<<18;
  hit=6;assert(run()==2&&offers==2&&queued==1&&history[0]==1&&history[1]==2);
  reset(1,2,3);multiple(0,bits);multiple(1,bits);multiple(2,bits);w->teamMask=k<<18;
  order[0]=3;order[1]=1;order[2]=2;hit=14;
  assert(run()==2&&offers==3&&queued==3&&history[0]==3&&history[1]==1&&history[2]==2);
 }
 reset(1,2,3);hit=14;fail=14;assert(!run()&&offers==1&&!queued);
 reset(1,2,3);hit=14;order[2]=order[1];assert(!run()&&!offers&&!queued);
 reset(1,2,3);hit=14;order[0]=MAX_GENTITIES;assert(!run()&&!offers&&!queued);
 for(int i=1;i<=13;i++){
  reset(1,2,3);multiple(0,10);hit=2;w->teamMask=0x80000;fail=i;
  assert(!run()&&queued==(i==13));
 }
 reset(1,2,3);multiple(0,10);hit=2;assert(run()==1&&probes==12&&!offers&&!queued);
 reset(1,2,3);multiple(0,9);hit=2;
 g_entities[1].think=G_FreeEntity;g_entities[1].wait=0;g_entities[1].nextthink=1200;
 assert(run()==1&&probes==12&&!offers&&!queued);
 reset(1,2,3);multiple(0,9);hit=2;g_entities[1].think=multi_wait;g_entities[1].nextthink=1500;
 assert(run()==2&&offers==1&&queued==1);
 reset(1,2,3);multiple(0,9);hit=2;g_entities[1].nextthink=1500;
 assert(!run()&&!offers&&!queued);
 reset(1,2,3);multiple(0,9);hit=2;g_entities[1].think=multi_wait;g_entities[1].wait=0;
 assert(!run()&&!offers&&!queued);
 reset(1,2,3);multiple(0,9);hit=2;g_entities[1].random=NAN;
 assert(!run()&&!offers&&!queued);
 reset(1,2,3);multiple(0,9);hit=2;g_entities[1].classname="trigger_friendlychain";
 assert(!run()&&!offers&&!queued);
 reset(1,2,3);multiple(0,9);hit=2;g_entities[1].spawnflags=10;
 assert(!run()&&!offers&&!queued);
 puts("PASS 3 team masks and 4 channel combinations, broad-only, ordered overlaps, invalid lists, registration and one-shot");
}
/* The UPDATE call owns exactly one matching touch in each direction per
 * brush. Exercise the real VM entry with a synchronous guarded delivery. */
enum { GSC_MAP_ENTITY_SLOTS=1024 };
typedef struct { @CONTACT@ } R243MainCapture;
typedef struct {
 int events_enabled,event_payloads_enabled,entities_enabled;
 int entity_prepare_busy,entity_certificate_busy,hud_elements_busy;
 int entity_method_busy,entity_field_busy,entity_sequence_busy;
 R243MainCapture*r243_controller_capture;char error[2];
} GscRuntime;
typedef struct {GscEntityRef entity;uint64_t ended_selection;} GscActorControllerRequest;
typedef struct {int kind;GscEntityRef entity;} Value;
enum {V_ENTITY=13};
static int vmEvents,vmLoss,vmBrush;
static int R243MapUpdateOwner(GscRuntime*r,const GscActorControllerRequest*q,int(*f)(void*),void*c,uint64_t serial){
 return r&&q&&serial==74&&f(c)==1;
}
static int state_ref_equal(const GscEntityRef*a,const GscEntityRef*b){return !memcmp(a,b,sizeof(*b));}
static int gsc_runtime_r243_controller_storage_separate(GscRuntime*r,const void*p,size_t n){return !!r&&!!p&&n==sizeof(GscEntityRef);}
static int event_owner_live(GscRuntime*r,const GscEntityRef*owner){return owner->epoch==17;}
static void endon_collect_retired(GscRuntime*r){assert(r);}
static int payload_deliver_guarded(GscRuntime*r,const GscEntityRef*owner,const char*n,const Value*v,int count,int extra,
 void*data,int nil,int(*guard)(void*),void*ctx){
 assert(!strcmp(n,"touch")&&count==1&&v->kind==V_ENTITY&&guard(ctx)==1);
 assert(owner->slot==(vmEvents%2?0:vmBrush)&&v->entity.slot==(vmEvents%2?vmBrush:0));
 assert(r->r243_controller_capture->contact==1);
 vmEvents++;
 if(vmLoss)clockOk=0;
 return 0;
}
#include "cod1_gsc/gsc_vm_map_touch.inc"
static void controller(void){
 R243MainCapture c={0};
 GscActorControllerRequest q={{17,0,9}};
 GscRuntime r={1,1,1};
 const unsigned slots[]={1,31,32,63,64,1001,1021};
 GscEntityRef brush={17,0,1};r.r243_controller_capture=&c;
 clockOk=1;
 for(unsigned i=0;i<sizeof(slots)/sizeof(slots[0]);i++){
  vmBrush=brush.slot=slots[i];
  q.ended_selection=74;
  assert(!R243MapTouch(&r,&q,current,&clockOk,74,&brush,current,&clockOk));
  q.ended_selection=0;
  assert(R243MapTouch(&r,&q,current,&clockOk,74,&brush,current,&clockOk));
  assert(vmEvents==2*(i+1)&&c.contact==2);
  assert(!R243MapTouch(&r,&q,current,&clockOk,74,&brush,current,&clockOk));
  brush.generation++;
  assert(!R243MapTouch(&r,&q,current,&clockOk,74,&brush,current,&clockOk));
 }
 brush.slot=1024;assert(!R243MapTouch(&r,&q,current,&clockOk,74,&brush,current,&clockOk));
 brush.slot=0;assert(!R243MapTouch(&r,&q,current,&clockOk,74,&brush,current,&clockOk));
 vmBrush=brush.slot=19;vmLoss=1;
 assert(!R243MapTouch(&r,&q,current,&clockOk,74,&brush,current,&clockOk)&&c.contact==1);
 clockOk=1;vmLoss=0;brush.slot=20;
 assert(!R243MapTouch(&r,&q,current,&clockOk,74,&brush,current,&clockOk));
 assert(vmEvents==15);
 puts("PASS UPDATE brush/actor pairs, bitset boundaries, duplicates and interrupted delivery");
}
static void rotations(void){
 for(int kind=0;kind<3;++kind)for(int mode=0;mode<9;++mode){
  reset(1,2,3);
  if(kind==1)multiple(0,1);
  if(kind==2)hurt(0);
  C1NWRow*v=cod1ContactWorld.rows;
  gentity_t*e=&g_entities[1];
  e->r.currentAngles[0]=.94f;e->r.currentAngles[1]=358.99f;e->r.currentAngles[2]=1.09f;
  if(mode>=2&&mode<=4)e->r.currentAngles[mode-2]=NAN;
  if(mode==5)e->r.currentAngles[1]=INFINITY;
  if(mode==6)e->r.bmodel=0;
  if(mode==7)e->r.linked=0;
  v->shape=e->r;
  if(mode==8)fail=15;
  hit=mode?2:0;
  if(mode==0)assert(run()==1&&probes==14&&!offers&&!queued);
  else if(mode==1)assert(run()==2&&probes==14&&offers==1&&recipient==1&&queued==!!kind);
  else assert(!run()&&!offers&&!queued);
 }
 puts("PASS rotated brush hits and misses, finite axes, link and changed pose");
}
int main(void){
 controller();
 area();
 teams();rotations();
 int tests=0;
 for(int k=0;k<3;k++)for(int flags=0;flags<512;flags++){
  reset(1,2,3);
  cod1ContactWorld.teamMask=0x40000u<<k;
  authored[2]=g_entities[2].spawnflags=flags;
  hit=4;assert(run()==2&&offers==1&&recipient==2&&!queued&&probes==14);
  g_entities[2].spawnflags^=1;assert(!Cod1ContactBrushesCurrent(&cod1ContactWorld));
 }
 puts("PASS 1536 authored damage filter and team pairs, changed flags rejected");
 for(int a=1;a<=3;a++)for(int b=1;b<=3;b++)if(a!=b)for(int mask=0;mask<=14;mask+=2){
  reset(a,b,6-a-b);hit=mask;
  if(!mask)assert(run()==1&&probes==14&&!offers);
  else {
   int n=0;
   assert(run()==2&&!queued&&probes==14);
   for(int j=0;j<3;j++)if(mask&(1<<order[j]))assert(history[n++]==order[j]);
   assert(n==offers);
  }
  assert(Cod1ContactBrushesCurrent(&cod1ContactWorld));tests++;
 }
 for(int i=1;i<=8;i++){
  reset(1,2,3);hit=2;fail=i;
  assert(!run()&&offers==(i>=6));tests++;
 }
 reset(1,2,3);hit=2;generation[3]++;
 assert(!run()&&!offers);
 reset(1,2,3);hit=2;g_entities[2].spawnflags=1;
 assert(!run()&&!offers);
 reset(1,2,3);hit=2;assert(run()==2);
 generation[2]++;assert(!Cod1ContactBrushesCurrent(&cod1ContactWorld));
 printf("PASS %d area permutations and invalidation cases, brush ownership and unique ordered pairs\n",tests+3);
 return 0;
}
"""

def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--asan", action="store_true")
    args = parser.parse_args()
    flags = ["/Od", "/Zi", "/fsanitize=address"] if args.asan else ["/O2"]
    world = (ROOT / "src/game/g_cod1_contact_world.inc").read_text(encoding="utf-8")
    listed = world[world.index("static int Cod1ContactListed("):world.index('#include "g_cod1_contact_damage.inc"')]
    areas = world[world.index("static int Cod1ContactAreas("):]
    driver = ROOT / "tools/source-revisions/campaign/src/game/cod1_gsc/gsc_vm_r243_controller_driver.inc"
    source = driver.read_text(encoding="utf-8")
    fields = source[source.index(" int contact;"):source.index("} R243MainCapture;")]
    code = FIXTURE.replace("@AREA@", listed + areas).replace("@CONTACT@", fields)
    with tempfile.TemporaryDirectory() as temp:
        path = Path(temp)
        (path / "work.c").write_text(code, encoding="utf-8")
        subprocess.run(["cl", "/nologo", "/std:c11", "/MT", "/W2", "/fp:precise",
                        "/I" + str(ROOT / "tools/source-revisions/campaign/src/game"),
                        "/I" + str(ROOT / "src/game"), *flags, "work.c",
                        "/link", "/incremental:no"], cwd=path, check=True)
        subprocess.run([path / "work.exe"], cwd=path, check=True)


if __name__ == "__main__":
    main()
