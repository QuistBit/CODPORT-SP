"""Compare live negotiation endpoint reads with the controlled GAME vector stream."""
import argparse
import hashlib
from pathlib import Path
import subprocess
import tempfile

ROOT = Path(__file__).resolve().parents[2]
GAME = ROOT / "tools/source-revisions/campaign/src/game"
SRC = ROOT / "src/game"

CHECK = r"""
#include <assert.h>
#include <stdio.h>
#include <math.h>
#define COD1_GSC_TEST_WIP 1
#include "g_cod1_node_host.h"
#include "g_cod1_dynamic_path_core.h"
#include "g_cod1_node_sort_data.h"
#include "bg_cod1_path_follow.h"

typedef struct {
 unsigned count,linkCount,ownerCount;
 unsigned char *records,*authoredToPhysical;
 C1DPNode *nodes;
 C1DPLink *links;
 int *owners;
} C1DPGraphCandidate;
static unsigned char records[32*116],mapping[64];
static C1DPNode nodes[32];
static C1DPLink links[2];
static GscNodeScriptRef scripts[32];
static C1NPPrepared prepared,*cod1GraphPrepared=&prepared;
static int owner;
static C1DPGraphCandidate graph={32,2,1,records,mapping,nodes,links,&owner};
static C1DPGraphCandidate *cod1GraphStaged=&graph;
static uint64_t cod1GraphReceipt=11,cod1NodeEpoch=21;
static int cod1NodeBusy,cod1GraphBusy,cod1GraphCancelled,active,privateOutput;
static int TrainingGraphCurrent(uint64_t receipt){
 return receipt==cod1GraphReceipt&&receipt&&prepared.registryEpoch==cod1NodeEpoch;
}
static int Cod1NodeAvailable(void){return active;}
static int Cod1NodeRefCurrent(const GscNodeRef*ref){
 return ref&&ref->epoch==cod1NodeEpoch&&ref->generation==1&&ref->index<32;
}
static int Cod1GraphTargetPrivate(const void*p,size_t n){return privateOutput;}
@PAIR@
typedef struct {
 unsigned pathWords[C1PF_BYTES/4];
 struct {unsigned cell024c;} allocation;
} cod1ActorLocalDefaults_t;
typedef struct {
 cod1ActorLocalDefaults_t defaults;
 int pathPlanning;
 struct {uint64_t assignment;} goal;
 uint64_t pathGraphReceipt,goalGraphReceipt;
 struct {struct {float origin[3];}entity;}nativeData;
}cod1ActorRecord_t;
typedef struct {GscEntityRef entity;struct {unsigned actorIndex;}lease;}C1ALCall;
static cod1ActorRecord_t cod1Actors[1];
static struct {struct {float currentOrigin[3];} r;}g_entities[2];
static struct {int integer;}g_debugMove;
static struct {int time;}level;
static unsigned char*path=(unsigned char*)cod1Actors->defaults.pathWords;
static int fault,reads;
static unsigned b,e,auth;
#define G_Printf(...) ((void)0)
static void EntityError(char*p,size_t n,const char*reason){snprintf(p,n,"%s",reason);}
static int ActorLookFence(C1ALCall*c){
 if(++reads==1)return fault!=1;
 switch(fault){
  case 2:return 0;
  case 3:cod1Actors->goal.assignment++;break;
  case 4:cod1Actors->goalGraphReceipt++;break;
  case 5:cod1Actors->pathGraphReceipt++;break;
  case 6:cod1Actors->pathPlanning=1;break;
  case 7:links[0].blockers=1;break;
  case 8:scripts[auth].entry++;break;
  case 9:cod1NodeEpoch++;break;
  case 10:cod1Actors->nativeData.entity.origin[1]++;break;
  case 11:g_entities[1].r.currentOrigin[0]++;break;
  case 12:C1PFSetShort(path,0x386,1);break;
  case 13:C1PFSetFloat(records+116*e,0x38,700);break;
  case 14:prepared.sessionId++;break;
  case 15:cod1GraphBusy=1;break;
 }
 return 1;
}
#include "gsc_host/g_cod1_actor_traverse_methods.inc"

static unsigned physical(int j){return (j*7u+3)%32;}
static void setup(int count,int lower){
 const float o[3]={-600.f,30.f,20.f};
 cod1ActorRecord_t*a=cod1Actors;
 active=1;cod1NodeBusy=cod1GraphCancelled=cod1GraphBusy=privateOutput=reads=fault=0;
 prepared.count=graph.count=32;prepared.scripts=scripts;cod1NodeEpoch=prepared.registryEpoch=21;
 prepared.sessionId=9;
 memset(a,0,sizeof(*a));memset(records,0,sizeof(records));memset(nodes,0,sizeof(nodes));
 memset(links,0,sizeof(links));memset(scripts,0,sizeof(scripts));
 a->goal.assignment=8;a->pathGraphReceipt=a->goalGraphReceipt=11;
 memcpy(a->nativeData.entity.origin,o,12);memcpy(g_entities[1].r.currentOrigin,o,12);
 for(int j=0;j<32;j++){
  const unsigned dest=physical(j),index=31-j;
  unsigned char*r=records+116*j;
  C1PFSetShort(mapping,2*index,j);C1PFSetShort(r,0x28,index);
  C1PFSetFloat(r,0x38,128.f+j);C1PFSetFloat(r,0x3c,224.f+j);C1PFSetFloat(r,0x40,32.f+j);
  C1PFSetFloat(path,28*j,700.f+j);C1PFSetFloat(path,28*j+4,800.f+j);C1PFSetFloat(path,28*j+8,48.f+j);
  C1PFSetWord(path,28*j+24,dest);
 }
 C1PFSetShort(path,0x380,count);C1PFSetShort(path,0x382,count);C1PFSetShort(path,0x386,lower);
 if(!count||!lower){a->pathGraphReceipt=0;active=0;return;}
 b=physical(lower);e=physical(lower-1);auth=31-b;
 C1PFSetWord(records+116*b,0x24,16);C1PFSetWord(records+116*e,0x24,17);
 C1PFSetShort(records+116*b,0x30,71);C1PFSetShort(records+116*e,0x2c,71);
 C1PFSetShort(records+116*b,0x32,12);C1PFSetFloat(records+116*b,0x44,90.f);
 scripts[auth]=(GscNodeScriptRef){13,3};
 nodes[b].first=0;nodes[b].active=nodes[b].count=1;links[0].target=(uint16_t)e;
}
static int query(float xyz[3]){
 char error[128]={0};
 C1ALCall c={0};
 GscActorLookRequest q={0};
 GscActorLookReply result,prior;
 memset(&result,0x55,sizeof(result));prior=result;
 c.entity.slot=1;q.entity=c.entity;q.method=GSC_ACTOR_NEGOTIATION_END;
 q.precision_bits=53;q.runtime_identity=8;q.catalog_identity=2;
 if(!ActorTraverseMethod(&c,&q,&result,error,sizeof(error))){
  assert(!memcmp(&result,&prior,sizeof(prior)));return 0;
 }
 assert(!*error&&reads==2&&result.kind==GSC_ACTOR_LOOK_RESULT_VECTOR);
 memcpy(xyz,result.vector_bits,12);return 1;
}
int main(void){
 float xyz[3];int bad=0;
 FILE*f=fopen("vectors.bin","wb");assert(f);
 for(int n=0;n<=32;n++)for(int k=0;k<(n?n:32);k++){
  setup(n,k);
  cod1ActorRecord_t saved=*cod1Actors;
  assert(query(xyz)&&!memcmp(&saved,cod1Actors,sizeof(saved)));
  assert(fwrite(xyz,12,1,f)==1);
 }
 assert(!fclose(f));
 for(int i=1;i<=38;i++){
  setup(6,5);fault=i;
  switch(i){
   case 16:cod1Actors->pathPlanning=1;break;
   case 17:cod1Actors->goal.assignment=0;break;
   case 18:cod1Actors->pathGraphReceipt++;break;
   case 19:cod1Actors->goalGraphReceipt++;break;
   case 20:C1PFSetShort(path,0x380,33);break;
   case 21:C1PFSetShort(path,0x386,6);break;
   case 22:C1PFSetShort(path,0x386,-1);break;
   case 23:C1PFSetWord(path,5*28+24,0xffffffff);break;
   case 24:C1PFSetWord(path,4*28+24,32);break;
   case 25:C1PFSetWord(path,4*28+24,b);break;
   case 26:C1PFSetShort(mapping,2*auth,e);break;
   case 27:C1PFSetWord(records+116*b,0x24,17);break;
   case 28:C1PFSetWord(records+116*e,0x24,16);break;
   case 29:C1PFSetShort(records+116*e,0x2c,72);break;
   case 30:links[0].target=(uint16_t)b;break;
   case 31:links[1]=links[0];nodes[b].active=nodes[b].count=2;break;
   case 32:nodes[b].active=0;break;
   case 33:scripts[auth].cache=0;break;
   case 34:privateOutput=1;break;
   case 35:cod1NodeBusy=1;break;
   case 36:cod1GraphCancelled=1;break;
   case 37:C1PFSetFloat(records+116*e,0x40,NAN);break;
   case 38:C1PFSetFloat(path,0x398,NAN);break;
  }
  assert(!query(xyz));bad++;
 }
 printf("PASS %d refused route, owner, script, node and active edge changes\n",bad);
 return 0;
}
"""


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--asan", action="store_true")
    args = parser.parse_args()
    pair = (SRC / "g_cod1_node_negotiation_pair.inc").read_text(encoding="utf-8")
    code = CHECK.replace("@PAIR@", pair[:pair.index("int G_Cod1NodeGraphNegotiationPair(")])
    with tempfile.TemporaryDirectory() as work:
        path = Path(work)
        (path / "endpoint.c").write_text(code, encoding="utf-8")
        flags = ["/Od", "/fsanitize=address", "/Zi"] if args.asan else ["/O2"]
        subprocess.run(["cl", "/nologo", "/W3", "/MT", "/std:c11", *flags,
                        "/I" + str(GAME), "/I" + str(GAME / "cod1_gsc"),
                        "/I" + str(SRC), "/I" + str(SRC / "cod1_gsc"),
                        "/I" + str(ROOT / "src/qcommon"),
                        "endpoint.c", "/link", "/incremental:no"], check=True, cwd=path)
        subprocess.run([path / "endpoint.exe"], check=True, cwd=path)
        data = (path / "vectors.bin").read_bytes()
        assert len(data) == 560 * 12
        assert hashlib.sha256(data).hexdigest() == "960141b144668fd4e9e3e27d67812238c5e348e914312aa2cd3e9221a68a3577"
        print("PASS 560 GAME endpoint vectors, reversed paths and retained empty cursors")


if __name__ == "__main__":
    main()
