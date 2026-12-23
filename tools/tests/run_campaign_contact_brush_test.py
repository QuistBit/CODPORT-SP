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
 const char*classname;float wait,random;int nextthink;void(*think)(struct ent*);
} gentity_t;
void multi_wait(gentity_t*e){e->nextthink=0;}
void G_FreeEntity(gentity_t*e){e->r.linked=0;}
uint32_t G_Cod1TriggerMultipleContents(int f){
 return ((f&8)?0u:0x40000000u)|((uint32_t)(f&7)<<18)|((f&16)?8u:0u);
}
typedef struct {GscEntityRef ref;int kind;unsigned nativeContents;Shape shape;State state;} C1NWRow;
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
static int hit,clockOk,generation[6],probes,offers,recipient,fail,queued;
static int G_Cod1PathTriggerMultipleCurrent(const GscEntityRef*r){
 return r->epoch==17&&r->slot>0&&r->slot<=3&&generation[r->slot]==r->generation;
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
 return (hit>>i)&1;
}
#include "g_cod1_contact_damage.inc"
int G_Cod1MapActorTriggerOffer(const GscEntityRef*actor,uint64_t serial,int now,
 const GscEntityRef*brush,int(*check)(void*),void*ctx){
 assert(offers==1&&recipient==brush->slot&&check(ctx));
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
 assert(x==&clockOk&&probes==14&&!offers&&check(ctx));
 assert(G_Cod1MapTouchOwned(&w->lease.entity,4,w->now,brush,check,ctx));
 assert(!G_Cod1MapTouchOwned(&w->lease.entity,4,w->now+50,brush,check,ctx));
 assert(!G_Cod1MapTouchOwned(&w->lease.entity,4,w->now,brush,check,x));
 assert(!G_Cod1MapActorTriggerClaim(&w->lease.entity,4,w->now,brush,check,ctx));
 offers++;recipient=brush->slot;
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
  int i=slots[j];
  C1NWRow*v=w->rows+j;
  v->ref=(GscEntityRef){17,i,1};generation[i]=1;
  v->kind=i==4?28:25;
  v->nativeContents=i==5?0x200000:0x405c0008u;
  g_entities[i].r.contents=CONTENTS_TRIGGER;g_entities[i].s.modelindex=17+i;
  v->shape=g_entities[i].r;v->state=g_entities[i].s;
 }
 hit=offers=recipient=probes=fail=queued=0;clockOk=1;
}
static int run(void){
 int n=Cod1ContactBrushes(&cod1ContactWorld,current,&clockOk,deliver);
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
  return COD1_SPATIAL_OK;
 }
 assert(q->contentsMask==0x80000u);
 ids[0]=1;*n=1;
 if(areaFault==2)*n=0;
 if(areaFault==3)ids[0]=2;
 if(areaFault==4)q->mins[0]++;
 if(areaFault==5)return 0;
 return COD1_SPATIAL_OK;
}
@AREA@
static void area(void){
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
 reset(1,2,3);multiple(0,10);hit=2;areaFault=0;
 cod1ActorLease_t a=cod1ContactWorld.lease;
 a.kind=COD1_ACTOR_LEASE_ACTOR;
 assert(!G_Cod1MapEmptyContacts(&a,2,current,&clockOk)&&!offers&&!probes&&!queued);
 puts("PASS physical team area, exact capsule, separate secondary mask, stale or mismatched lists");
}
static void teams(void){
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
  hit=6;assert(!run()&&!offers&&!queued);
 }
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
 puts("PASS 3 team masks and 4 channel combinations, broad-only, touch pair, duplicate hit, registration and one-shot");
}
int main(void){
 area();
 teams();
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
  else if(mask&(mask-1))assert(!run()&&!offers);
  else assert(run()==2&&offers==1&&(1<<recipient)==mask);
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
 printf("PASS %d area permutations and invalidation cases, brush ownership and unique touch\n",tests+3);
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
    code = FIXTURE.replace("@AREA@", listed + areas)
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
