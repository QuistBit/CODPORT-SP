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
#include <stdio.h>
#include <string.h>
#include "g_cod1_node_startup.h"
typedef struct { unsigned slot,generation; } GscEntityRef;
typedef struct { struct { GscEntityRef ref; int active; } rows[4]; unsigned count; } cod1PathNodeOwners_t;
typedef struct { unsigned valid,calls,checks,fail,retire; } C1GraphAcquire;
static struct { int active; } cod1GraphLatePin;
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
 C1GraphAcquire a={1,0,0,error,retired};
 cod1PathNodeOwners_t owners={0};
 C1GraphInitial c={&a,&owners};
 unsigned char activeOwners[4]={1,1,1,1};
 C1DPState state={out->n,out->l,out->pool,out->d,8,32,2048,4};
 memset(out,0,sizeof(*out));
 owners.count=4;active=&a;cod1GraphLatePin.active=late;
 for(i=0;i<4;i++){
  owners.rows[i].ref.slot=i;owners.rows[i].ref.generation=i+11;owners.rows[i].active=1;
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
 else assert(out->status==C1DP_OK&&a.calls==96&&out->first.completed==3&&c.hits>0);
 assert(a.checks==((prior||!late)?a.calls*2:a.calls+1));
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
