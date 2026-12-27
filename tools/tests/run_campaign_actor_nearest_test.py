"""Verify the Actor think boundary and next nearest-node query on a physical tree."""
import argparse
from pathlib import Path
import subprocess
import tempfile

ROOT = Path(__file__).resolve().parents[2]
GAME = ROOT / "tools/source-revisions/campaign/src/game"
CHECK = r"""
#include <assert.h>
#include <stdio.h>
/* Select the campaign search ABI before the base path builder includes it. */
#include "bg_cod1_path_search.h"
#include "bg_cod1_path_navigation.h"
enum { COD1_ACTOR_CAPACITY=2, COD1_SENTIENT_CAPACITY=3, COD1_ACTOR_NO_INDEX=99,
       COD1_ACTOR_LEASE_PLAYER=1, COD1_ACTOR_LEASE_ACTOR=2 };
typedef struct {uint64_t epoch;unsigned slot,generation;} GscEntityRef;
typedef struct {GscEntityRef entity;uint64_t serial;unsigned actorIndex,sentientIndex,kind;} cod1ActorLease_t;
@PLANE@
typedef struct {GscEntityRef owner;uint64_t serial;unsigned sentientIndex;int activation;
 struct {uint64_t frame;}mapPath;
 int nativeDataInitialized;
 struct {struct {uint32_t nativeEntityFlags,nativeContents;}entity;}nativeData;
 struct {int linked;}spatial;
 struct {struct {int32_t suppressionwait;}allocation;}defaults;
 Cod1ActorSuppressionPlane suppressionPlanes[4];
} cod1ActorRecord_t;
typedef struct {GscEntityRef owner;uint64_t serial;unsigned actorIndex,kind;int activation;
 uint64_t nearestGraphReceipt;unsigned observation54;unsigned char observation58,observation59;} cod1SentientRecord_t;
typedef struct {struct {struct {cod1ActorLease_t lease;} owner;} clock;} C1MapPoseCall;
static cod1ActorRecord_t cod1Actors[COD1_ACTOR_CAPACITY];
static cod1SentientRecord_t cod1Sentients[COD1_SENTIENT_CAPACITY];
#define MAX_GENTITIES 8
static unsigned cod1ActorByEntity[MAX_GENTITIES],cod1SentientByEntity[MAX_GENTITIES];
static unsigned g_entities[8],cod1EntityGeneration[8],cod1EntityRetired[8];
static unsigned mapReads,allocationReads;
typedef struct {cod1ActorLease_t lease;uint32_t flags,contents;int linked;} cod1ActorPathView_t;
static int motion,visits,change,queries,blocked;
static int ActorMapAvailable(void){++mapReads;return change!=3;}
static int G_Cod1EntitySameAllocation(const GscEntityRef*r){
 ++allocationReads;return r->epoch==17&&r->slot==5&&r->generation==29&&change!=4;
}
@LEASE@
typedef struct {uint64_t generation;int now;} C1MCRequest;
typedef struct {cod1ActorLease_t lease;int body;} C1MCPrepared;
static C1MCRequest clockRow;
static C1MCPrepared borrowed;
static int dispatch;
static int G_Cod1GscMapPoseCurrent(const C1MCRequest*q,const C1MCPrepared*row){
 return q==&clockRow&&row==&borrowed&&change!=10;
}
static int ActorMapControllerReady(const C1MCPrepared*row,int now,uint64_t generation){
 assert(row==&borrowed&&now==clockRow.now&&generation==clockRow.generation);
 return dispatch;
}
@BEGIN@
static int ActorMapPublishCurrent(C1MapPoseCall*c){++visits;return c&&change!=2;}
@FAILURE@
static int ActorMapMotionStep(C1MapPoseCall*c,char*error,size_t cap){
 ++motion;
 assert(c->clock.owner.lease.actorIndex==1);
 assert(cod1Sentients[2].observation58);
 if(change==5)cod1Sentients[2].serial++;
 if(change==6)cod1Actors[1].serial++;
 if(change==7)cod1ActorByEntity[5]=0;
 if(change==8)cod1SentientByEntity[5]=0;
 if(change==9)cod1Sentients[2].owner.generation++;
 return change!=1||ActorMapMotionFailure(&c->clock.owner.lease,1,error,cap);
}
@END@
static int sight(void*p,const float*a,const float*b,const float*c,const float*d,
                 unsigned pass,unsigned skip,unsigned mask,int*hit){
 assert(!p&&a&&b&&c&&d&&pass==2047&&skip==2047&&mask==0x820011);
 *hit=blocked;++queries;return 1;
}
static void setup(C1MapPoseCall*c,int mode,int fallback){
 cod1ActorLease_t l={{17,5,29},37,1,2,COD1_ACTOR_LEASE_ACTOR};
 c->clock.owner.lease=l;motion=visits=change=queries=blocked=0;
 cod1ActorByEntity[5]=2;cod1SentientByEntity[5]=3;
 cod1Actors[1]=(cod1ActorRecord_t){l.entity,37,2,1,{mode?81:0}};
 cod1Sentients[2]=(cod1SentientRecord_t){l.entity,37,1,l.kind,1,41,1,1,(unsigned char)fallback};
 cod1Sentients[1].observation58=1;
}
@PATH_READ@
static void views(void){
 C1MapPoseCall c;cod1ActorPathView_t out,prior;
 setup(&c,1,1);
 GscEntityRef ref=c.clock.owner.lease.entity;
 cod1ActorRecord_t*a=cod1Actors+1;
 a->nativeDataInitialized=1;a->spatial.linked=1;
 a->nativeData.entity.nativeEntityFlags=0x1020;a->nativeData.entity.nativeContents=0x800011;
 memset(&out,0x55,sizeof(out));memcpy(&prior,&out,sizeof(out));
 mapReads=allocationReads=0;
 for(unsigned i=0;i<8192;i++){
  ref.slot=i%5;assert(!G_Cod1ActorPathRead(&ref,&out));
 }
 ref.slot=MAX_GENTITIES;assert(!G_Cod1ActorPathRead(&ref,&out));
 ref.slot=UINT32_MAX;assert(!G_Cod1ActorPathRead(&ref,&out));
 ref.slot=5;cod1ActorByEntity[5]=COD1_ACTOR_CAPACITY+1;
 assert(!G_Cod1ActorPathRead(&ref,&out));cod1ActorByEntity[5]=2;
 assert(!mapReads&&!allocationReads&&!memcmp(&out,&prior,sizeof(out)));
 assert(G_Cod1ActorPathRead(&ref,&out)&&mapReads==1&&allocationReads==1);
 assert(out.flags==0x1020&&out.contents==0x800011&&out.linked&&out.lease.serial==37&&
        out.lease.kind==COD1_ACTOR_LEASE_ACTOR&&out.lease.actorIndex==1&&out.lease.sentientIndex==2&&
        ActorRefEqual(&ref,&out.lease.entity));
 memcpy(&out,&prior,sizeof(out));
#define STALE(x,v) do {unsigned char before[sizeof(x)];memcpy(before,&(x),sizeof(x));(x)=(v);  assert(!G_Cod1ActorPathRead(&ref,&out)&&!memcmp(&out,&prior,sizeof(out)));memcpy(&(x),before,sizeof(x));}while(0)
 STALE(ref.epoch,18);STALE(ref.generation,30);STALE(change,3);STALE(change,4);
 STALE(a->nativeDataInitialized,0);STALE(a->serial,0);STALE(a->activation,-1);
 STALE(a->sentientIndex,COD1_SENTIENT_CAPACITY);STALE(a->owner.slot,6);
 STALE(cod1SentientByEntity[5],0);STALE(cod1Sentients[2].serial,38);STALE(cod1Sentients[2].activation,-1);
#undef STALE
 void*aliases[]={&ref,cod1Actors,cod1Sentients,cod1ActorByEntity,cod1SentientByEntity,
                 g_entities,cod1EntityGeneration,cod1EntityRetired};
 for(unsigned i=0;i<sizeof(aliases)/sizeof(*aliases);i++)
  assert(!G_Cod1ActorPathRead(&ref,(cod1ActorPathView_t*)aliases[i]));
 assert(!G_Cod1ActorPathRead(NULL,&out)&&!G_Cod1ActorPathRead(&ref,NULL));
 puts("PASS 8192 absent slots without allocation probes, one lookup for a live actor, 12 stale and 8 overlapping views");
}
static void cases(const C1PNGraph*g,int mode,int before,int scenario){
 C1MapPoseCall c;
 unsigned count=0;
 C1NRResult answer={0};
 float where[3]={scenario==0?400.f:scenario==1?470.f:scenario==2?700.f:0.f,0,0};
 setup(&c,mode,before);
 cod1SentientRecord_t*s=cod1Sentients+2;
 int node=(int)s->observation54-1,valid=s->observation58,fallback=s->observation59;
 assert(C1PNSentientNearest(g,where,NULL,NULL,0,sight,NULL,0,&node,&valid,&fallback,&count,&answer));
 assert(!count&&node==0&&valid&&fallback==before);
 assert(ActorMapEndThink(&c,mode?15:0,mode==2,NULL,0));
 assert(visits==1&&motion==(mode==1)&&!s->observation58&&s->nearestGraphReceipt==41);
 assert(s->observation54==1&&s->observation59==before&&cod1Sentients[1].observation58);
 valid=s->observation58;
 blocked=scenario==1;
 assert(C1PNSentientNearest(g,where,NULL,NULL,0,sight,NULL,0,&node,&valid,&fallback,&count,&answer));
 assert(count==1&&valid&&node==(scenario<2)&&fallback==(scenario==1||scenario==2));
 assert(queries==(scenario==1));
 assert(C1PNSentientNearest(g,where,NULL,NULL,0,sight,NULL,0,&node,&valid,&fallback,&count,&answer));
 assert(count==1&&queries==(scenario==1));
}
static void suppression(void){
 static const int now[]={0,299,300,1200,4999,5000,INT32_MAX};
 static const int wait[]={INT32_MIN,-1,0,1,299,300,4999,5000,INT32_MAX};
 static const uint32_t ages[]={0,1,299,300,4999,5000,0x7fffffff,0x80000000u,0xffffffffu};
 cod1ActorRecord_t*a=cod1Actors+1,before,expected;
 cod1SentientRecord_t*s=cod1Sentients+2,want;
 C1MapPoseCall c;
 unsigned n=0;
 setup(&c,1,1);
 borrowed.lease=c.clock.owner.lease;clockRow.generation=82;
 for(unsigned t=0;t<sizeof(now)/sizeof(*now);t++)
 for(unsigned w=0;w<sizeof(wait)/sizeof(*wait);w++)
 for(unsigned k=0;k<sizeof(ages)/sizeof(*ages);k++)
 for(unsigned mask=0;mask<16;mask++){
  int suppressed=0;
  clockRow.now=now[t];dispatch=1+(n%3);
  a->defaults.allocation.suppressionwait=wait[w];s->observation58=1;
  for(unsigned j=0;j<4;j++){
   Cod1ActorSuppressionPlane*p=&a->suppressionPlanes[j];
   p->since=(uint32_t)now[t]-ages[(k+j)%9];p->friendly=(mask&(1u<<j))?-7:0;
   p->source=(GscEntityRef){17,2+j,71+j};p->normal[0]=.5f;p->normal[1]=-.25f;p->limit=23.f+(float)j;
  }
  memcpy(&expected,a,sizeof(expected));memcpy(&want,s,sizeof(want));
  for(unsigned j=0;j<4;j++){
   Cod1ActorSuppressionPlane*p=&expected.suppressionPlanes[j];
   int64_t age=(int64_t)now[t]-p->since;
   if(age<INT32_MIN)age+=INT64_C(4294967296);
   if(age>=wait[w]||(p->friendly&&age>=300)){p->since=0;want.observation58=0;}
   if(p->since&&!p->friendly)suppressed=1;
  }
  assert(G_Cod1MapControllerBegin(&clockRow,&borrowed)==dispatch);
  assert(!memcmp(a,&expected,sizeof(expected))&&!memcmp(s,&want,sizeof(want)));
  assert(ActorIsSuppressed(a)==suppressed&&cod1Sentients[1].observation58);
  ++n;
 }
 setup(&c,1,1);a->defaults.allocation.suppressionwait=5000;
 for(dispatch=-1;dispatch<=0;dispatch++)
  assert(G_Cod1MapControllerBegin(&clockRow,&borrowed)==dispatch&&s->observation58);
 dispatch=3;clockRow.now=4999;
 assert(G_Cod1MapControllerBegin(&clockRow,&borrowed)==3&&s->observation58);
 clockRow.now++;
 assert(G_Cod1MapControllerBegin(&clockRow,&borrowed)==3&&!s->observation58);
 assert(s->observation54==1&&s->observation59==1&&s->nearestGraphReceipt==41);
 a->suppressionPlanes[0].since=1;s->observation58=1;clockRow.now++;
 memcpy(&before,a,sizeof(before));memcpy(&want,s,sizeof(want));
 C1MCPrepared copy=borrowed;C1MCRequest other=clockRow;
 assert(G_Cod1MapControllerBegin(&clockRow,&copy)<0&&G_Cod1MapControllerBegin(&other,&borrowed)<0);
 borrowed.body=1;assert(G_Cod1MapControllerBegin(&clockRow,&borrowed)<0);borrowed.body=0;
 borrowed.lease.serial++;assert(G_Cod1MapControllerBegin(&clockRow,&borrowed)<0);borrowed.lease.serial--;
 const int stale[]={3,4,10};
 for(unsigned i=0;i<sizeof(stale)/sizeof(*stale);i++){
  change=stale[i];assert(G_Cod1MapControllerBegin(&clockRow,&borrowed)<0);
 }
 change=0;
 assert(!memcmp(a,&before,sizeof(before))&&!memcmp(s,&want,sizeof(want)));
 printf("PASS %u suppression clocks, wrapping ages, empty rows and stale Think owners\n",n);
}
int main(void){
 views();suppression();
 unsigned char records[232]={0};
 C1PSNode nodes[2]={0};
 for(int i=0;i<2;i++){
  nodes[i].active=1;nodes[i].origin[0]=400.f*i;
  records[116*i+0x20]=records[116*i+0x24]=1;
  memcpy(records+116*i+0x38,nodes[i].origin,12);
 }
 C1NTree*tree=C1NTreeBuild(records,sizeof(records),2);
 C1PNGraph g={records,2,tree,nodes};
 assert(tree&&C1PNGraphMatchesSearch(&g));
 for(int i=0;i<3;i++)for(int j=0;j<2;j++)for(int k=0;k<4;k++)cases(&g,i,j,k);
 C1MapPoseCall c;
 for(int i=1;i<=9;i++){
  setup(&c,1,1);change=i;
  char message[128]={0};
  assert(!ActorMapEndThink(&c,1,0,message,sizeof(message))&&cod1Sentients[2].observation58);
  if(i==1)assert(!strcmp(message,"actor 5/29 movement 1: movement owner"));else assert(!message[0]);
 }
 setup(&c,1,0);
 assert(!ActorMapEndThink(&c,0,0,NULL,0)&&!motion&&cod1Sentients[2].observation58);
 c.clock.owner.lease.kind=COD1_ACTOR_LEASE_PLAYER;
 assert(!ActorMapEndThink(&c,1,0,NULL,0)&&!motion&&cod1Sentients[2].observation58);
 for(int j=-1;j<=13;j++){
  char text[96]={0},shortText[5]={0,1,2,3,4};
  const cod1ActorLease_t*l=&c.clock.owner.lease;
  assert(!ActorMapMotionFailure(l,j,text,sizeof(text)));
  assert(strstr(text,"actor 5/29 movement ")==text);
  assert(!!strstr(text,"unknown phase")==(j<0||j>12));
  if(j==11)assert(strstr(text,"traverse edge"));
  memcpy(text,"script reason",14);
  assert(!ActorMapMotionFailure(l,j,text,sizeof(text))&&!strcmp(text,"script reason"));
  assert(!ActorMapMotionFailure(l,j,shortText,4)&&!shortText[3]&&shortText[4]==4);
  assert(!ActorMapMotionFailure(l,j,NULL,0));
 }
 puts("PASS 13 motion diagnostics, first error, bounded buffers and end-of-think forwarding");
 C1NTreeFree(tree);
 puts("PASS 24 Actor tails and nearest queries, moved, stationary, fallback, no candidates, 11 refusals");
 return 0;
}
"""


def source():
    def function(text, token):
        start = text.index("static int " + token + "(")
        return text[start:text.index("\n}", start) + 2]

    ready = (ROOT / "src/game/gsc_host/g_cod1_actor_map_ready.inc").read_text(encoding="utf-8")
    registry = (GAME / "gsc_host/g_cod1_actor_registry.inc").read_text(encoding="utf-8")
    lease = "\n".join(function(registry, key) for key in
                      ("ActorRefEqual", "ActorLeaseRecordsValid", "ActorLeaseValid"))
    path = (ROOT / "src/game/gsc_host/g_cod1_actor_path_contents.inc").read_text(encoding="utf-8")
    start = registry.index("static inline int ActorOverlap(")
    view = registry[start:registry.index("\n}", start) + 2] + "\n"
    view += path[path.index("static int ActorPathOutputPrivate("):path.index("int G_Cod1ActorPathRetired(")]
    route = (ROOT / "src/game/gsc_host/g_cod1_actor_route.inc").read_text(encoding="utf-8")
    stop = registry.index("} Cod1ActorSuppressionPlane;")
    plane = registry[registry.rindex("typedef struct {", 0, stop):registry.index(";", stop) + 1]
    begin = ready[ready.index("static void ActorMapExpireSuppression("):ready.index("/* This transfer runs between")]
    begin += function(route, "ActorIsSuppressed")
    step = (ROOT / "src/game/gsc_host/g_cod1_actor_path_step.inc").read_text(encoding="utf-8")
    return (CHECK.replace("@FAILURE@", function(step, "ActorMapMotionFailure")).replace("@LEASE@", lease).replace("@END@", function(ready, "ActorMapEndThink"))
            .replace("@BEGIN@", begin).replace("@PLANE@", plane.replace("vec2_t normal;", "float normal[2];"))
            .replace("@PATH_READ@", view))


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--asan", action="store_true")
    args = parser.parse_args()
    with tempfile.TemporaryDirectory() as work:
        path = Path(work)
        (path / "nearest.c").write_text(source(), encoding="utf-8")
        flags = ["/Od", "/fsanitize=address", "/Zi"] if args.asan else ["/O2", "/fp:precise"]
        subprocess.run(["cl", "/nologo", "/W3", "/MT", "/std:c11", *flags,
                        "/I" + str(GAME), "/I" + str(ROOT / "src/game"), "/I" + str(ROOT / "src/qcommon"),
                        "nearest.c", "/link", "/incremental:no"], check=True, cwd=path)
        subprocess.run([path / "nearest.exe"], check=True, cwd=path)


if __name__ == "__main__":
    main()
