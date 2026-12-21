"""Regression test for the late dynamic-link scan in the Windows campaign profile."""
from pathlib import Path
import argparse
import subprocess
import tempfile

ROOT = Path(__file__).resolve().parents[2]
GAME = ROOT / "tools/source-revisions/campaign/src/game"

FIXTURE = r"""
/* Execute the two trace adapters on the same candidate, including
 * retirement or an error at each individual external trace. */
#include <assert.h>
#include <math.h>
#include <stdio.h>
#include <string.h>
#include <stddef.h>
#include "g_cod1_node_startup.h"
typedef struct { unsigned slot,generation; } GscEntityRef;
typedef struct { struct { GscEntityRef ref; int active;unsigned flags; } rows[4]; unsigned count; } cod1PathNodeOwners_t;
typedef struct { unsigned valid,calls,checks,fail,retire,world; } C1GraphAcquire;
static struct { int active; } cod1GraphLatePin;
enum { CONTENTS_SOLID=1,ET_MOVER=4 };
typedef struct {
 struct {int bmodel,linked,contents;float absmin[3],absmax[3];} r;
 struct {int eType;} s;
} gentity_t;
static gentity_t g_entities[4];
static int distant;
static int G_Cod1LateDisconnectHeld(unsigned world){return world==23;}
static int G_Cod1EntitySameAllocation(const GscEntityRef*r){return r&&r->slot<4&&r->generation==r->slot+11;}
static int misses(unsigned entity,const float*start,const float*end){
 const gentity_t*e=g_entities+entity;
 unsigned i;
 for(i=0;i<3;i++){
  double lo=(start[i]<end[i]?start[i]:end[i])+(i==2?18:-15)-1.0;
  double hi=(start[i]>end[i]?start[i]:end[i])+(i==2?72:15)+1.0;
  if(i){lo=(float)lo;hi=(float)hi;}
  if(hi<e->r.absmin[i]||lo>e->r.absmax[i])return 1;
 }
 return 0;
}
static C1GraphAcquire *active;
static unsigned logTrace[120];
static int Cod1GraphAcquireCurrent(C1GraphAcquire*a){
 assert(active==a);++a->checks;
 return a->valid!=0;
}
static int G_Cod1PathCandidateTrace(void*ctx,unsigned from,unsigned to,const float*start,const float*end,
 const float*mins,const float*maxs,unsigned entity,unsigned mask){
 const GscEntityRef*ref=ctx;
 C1GraphAcquire*a=active;
 assert(a->valid&&ref->slot==entity&&ref->generation==entity+11&&entity<4);
 assert(from<8&&to<8&&start[0]==from&&end[0]==to&&mins[0]==-15&&maxs[2]==72&&mask==0x02820011);
 assert(a->calls<120);
 logTrace[a->calls++]=entity*100+10*from+to;
 if(a->retire==a->calls)a->valid=0;
 if(a->fail==a->calls)return -1;
 if(distant&&misses(entity,start,end))return 0;
 return ((from*2+to+entity)%4)==0;
}
/* initial trace adapter */
static int ReferenceTrace(void*ctx,unsigned from,unsigned to,const float*start,const float*end,
 const float*mins,const float*maxs,unsigned entity,unsigned mask){
 C1GraphInitial*c=ctx;GscEntityRef ref;int result;
 if(entity>=c->owners->count||!c->owners->rows[entity].active||!Cod1GraphAcquireCurrent(c->acquire))return -1;
 ref=c->owners->rows[entity].ref;
 result=G_Cod1PathCandidateTrace(&ref,from,to,start,end,mins,maxs,entity,mask);
 if(!Cod1GraphAcquireCurrent(c->acquire)||result<0)return -1;
 c->traces++;c->hits+=(unsigned)result;
 return result;
}
typedef struct {
 C1DPNode n[8];
 C1DPLink l[32];
 C1DPRecord pool[2048];
 C1DPOwner d[4];
 unsigned log[120],calls,hits,checks;
 C1NSInitialResult first;
 int status;
} Data;
static void run(int late,int prior,int retired,int error,Data*out){
 unsigned i,j;
 C1GraphAcquire a={1,0,0,error,retired,23};
 cod1PathNodeOwners_t owners={0};
 C1GraphInitial c={&a,&owners};
 unsigned char activeOwners[4]={1,1,1,1};
 C1DPState state={out->n,out->l,out->pool,out->d,8,32,2048,4};
 memset(out,0,sizeof(*out));
 owners.count=4;active=&a;cod1GraphLatePin.active=late;
 for(i=0;i<4;i++){
  owners.rows[i].ref.slot=i;owners.rows[i].ref.generation=i+11;owners.rows[i].active=1;
  owners.rows[i].flags=i?0x3000u:0x1000u;
  g_entities[i].s.eType=ET_MOVER;
  g_entities[i].r.bmodel=g_entities[i].r.linked=distant;
  g_entities[i].r.contents=CONTENTS_SOLID;
  for(j=0;j<3;j++){
   g_entities[i].r.absmin[j]=-1000;
   g_entities[i].r.absmax[j]=1000;
  }
  if(i==1)g_entities[i].r.absmax[1]=-200;
  if(i==2)g_entities[i].r.absmin[2]=300;
  if(i==3)g_entities[i].r.absmin[0]=21;
  out->d[i].entity=(uint16_t)i;out->d[i].flags=i?0x3000:0x1000;
 }
 for(i=0;i<8;i++){
  out->n[i].first=i*4;out->n[i].active=out->n[i].count=4;out->n[i].origin[0]=(float)i;
  for(j=0;j<4;j++)out->l[i*4+j].target=(uint16_t)((i+j+1)%8);
 }
 assert(C1NS_PoolInit(out->pool,2048));
 out->status=C1NS_InitialDisconnect(&state,activeOwners,4,1150,
     prior?ReferenceTrace:Cod1GraphInitialTrace,&c,&out->first);
 out->calls=a.calls;out->hits=c.hits;out->checks=a.checks;
 assert(a.calls<=120);memcpy(out->log,logTrace,a.calls*sizeof(unsigned));active=NULL;
 if(retired||error)assert(out->status==C1DP_TRACE_FAILED&&a.calls==(retired?retired:error));
 else assert(out->status==C1DP_OK&&a.calls+c.pruned==96&&out->first.completed==3&&c.hits>0);
 assert(a.checks==((prior||!late)?a.calls*2:a.calls+1));
}
static void bounds(void){
 cod1PathNodeOwners_t owners={0};
 C1GraphAcquire a={0};
 C1GraphInitial c={&a,&owners};
 float lo[3]={-15,-15,18},hi[3]={15,15,72};
 float start[3]={0},end[3]={0};
 unsigned i,k,m=0x02820011;
 int x;
 GscEntityRef ref={1,12};
 gentity_t*e=g_entities+1;
 cod1GraphLatePin.active=1;a.world=23;
 c.lastEntity=1;c.traces=1;owners.rows[1].flags=0x3000u;
 for(i=0;i<3;i++){
  for(k=0;k<3;k++){
   e->r.absmin[k]=-1000000;e->r.absmax[k]=1000000;
   start[k]=end[k]=(float)((int)k-1)*999900;
  }
  for(x=-640;x<=640;x++){
   e->r.absmin[i]=e->r.absmax[i]=start[i]+(float)x*.25f;
   int p=Cod1GraphDistantEdge(&c,&ref,start,end,lo,hi,m);
   assert(!p||misses(1,start,end));
   if(x/4.f>hi[i]+2||x/4.f<lo[i]-2)assert(p);
  }
 }
 assert(!Cod1GraphDistantEdge(&c,&ref,start,end,lo,hi,0));
 c.traces=0;assert(!Cod1GraphDistantEdge(&c,&ref,start,end,lo,hi,m));
 c.traces=1;a.world=22;assert(!Cod1GraphDistantEdge(&c,&ref,start,end,lo,hi,m));
 a.world=23;ref.generation=11;assert(!Cod1GraphDistantEdge(&c,&ref,start,end,lo,hi,m));
 ref.generation=12;end[0]=NAN;assert(!Cod1GraphDistantEdge(&c,&ref,start,end,lo,hi,m));
}
int main(void){
 static Data prior,after;
 int late,kind,i,count=0;
 for(late=0;late<=1;late++)for(kind=0;kind<=1;kind++)for(i=0;i<=96;i++){
  run(late,1,kind?i:0,kind?0:i,&prior);
  run(late,0,kind?i:0,kind?0:i,&after);
  prior.checks=after.checks;
  assert(!memcmp(&prior,&after,sizeof(after)));count++;
 }
 distant=1;
 run(1,1,0,0,&prior);
 run(1,0,0,0,&after);
 assert(after.calls>=3&&after.calls<=34&&after.log[0]/100==1&&after.log[1]/100==2&&after.log[2]/100==3);
 assert(!memcmp(&prior,&after,offsetof(Data,log))&&prior.hits==after.hits&&
  !memcmp(&prior.first,&after.first,sizeof(prior.first)));
 for(i=1;i<=(int)after.calls;i++){
  Data failed;
  run(1,0,i,0,&failed);
  run(1,0,0,i,&failed);
 }
 bounds();
 printf("PASS 3843 bounds, same nodes, links and block records, callbacks 96 -> %u\n",after.calls);
 printf("PASS pairs=%d ordered=96 dynamic=3 entities=4 early=192 late=97 failures=384\n",count);
 return 0;
}

"""

def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--asan", action="store_true")
    args = parser.parse_args()
    text = (GAME / "g_cod1_node_graph_stage.inc").read_text(encoding="utf-8")
    start = text.index("typedef struct {C1GraphAcquire*acquire;const cod1PathNodeOwners_t*owners;")
    end = text.index("/* Native6FAD0", start)
    fixture = FIXTURE.replace("/* initial trace adapter */", text[start:end])
    flags = ["/Od", "/Zi", "/fsanitize=address"] if args.asan else ["/O2"]
    with tempfile.TemporaryDirectory() as temp:
        path = Path(temp)
        (path / "scan.c").write_text(fixture, encoding="utf-8")
        subprocess.run(["cl", "/nologo", "/std:c11", "/MT", "/W3", "/fp:precise",
                        "/I" + str(GAME), "/I" + str(ROOT / "src/game"),
                        *flags, "scan.c", "/link", "/incremental:no"], cwd=path, check=True)
        subprocess.run([path / "scan.exe"], cwd=path, check=True)


if __name__ == "__main__":
    main()
