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
typedef struct {State s;Shape r;int client,touch,use,spawnflags;} gentity_t;
typedef struct {GscEntityRef ref;int kind;unsigned nativeContents;Shape shape;State state;} C1NWRow;
typedef int (*C1CWNotify)(void*,const GscEntityRef*,int(*)(void*),void*);
typedef struct {
 struct {GscEntityRef entity;uint64_t serial;} lease;
 int now,cancelled,used;unsigned teamMask;
 void*pending;C1NWRow rows[6];
} C1CWWorld;
static C1CWWorld cod1ContactWorld;
static gentity_t g_entities[6];
static int hit,clockOk,generation[6],probes,offers,recipient,fail;
static int Cod1PathProjectionRecord(const GscEntityRef*r){return r->epoch==17&&r->slot>=1&&r->slot<=3;}
int G_Cod1DamageTriggerThreadCurrent(const GscEntityRef*r,uint64_t serial){
 return r->generation==serial&&generation[r->slot]==serial;
}
static int Cod1ContactWorldSame(const C1CWWorld*w){return !w->cancelled&&w->now==1100;}
static int Cod1ContactSweep(C1CWWorld*w,int prepare){
 assert(!prepare&&w->pending);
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
static int current(void*x){return x==&clockOk&&clockOk;}
static int deliver(void*x,const GscEntityRef*brush,int(*check)(void*),void*ctx){
 C1CWWorld*w=&cod1ContactWorld;
 assert(x==&clockOk&&probes==14&&!offers&&check(ctx));
 assert(G_Cod1MapTouchOwned(&w->lease.entity,4,w->now,brush,check,ctx));
 assert(!G_Cod1MapTouchOwned(&w->lease.entity,4,w->now+50,brush,check,ctx));
 assert(!G_Cod1MapTouchOwned(&w->lease.entity,4,w->now,brush,check,x));
 offers++;recipient=brush->slot;
 if(fail==6)generation[recipient]++;
 if(fail==7)clockOk=0;
 return fail==8?0:1;
}
static void reset(int a,int b,int c){
 C1CWWorld*w=&cod1ContactWorld;
 int slots[]={a,b,c,4,5};
 memset(w,0,sizeof(*w));memset(g_entities,0,sizeof(g_entities));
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
 hit=offers=recipient=probes=fail=0;clockOk=1;
}
static int run(void){
 int n=Cod1ContactBrushes(&cod1ContactWorld,current,&clockOk,deliver);
 assert(!cod1ContactWorld.pending);return n;
}
int main(void){
 int tests=0;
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
    code = FIXTURE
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
