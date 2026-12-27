"""Exercise the campaign sentient field callback, registry inverse and VM read."""
import argparse
from pathlib import Path
import subprocess
import tempfile

ROOT = Path(__file__).resolve().parents[2]
GAME = ROOT / "tools/source-revisions/campaign/src/game"
CHECK = r"""
#include <assert.h>
#include <stdio.h>
#include <stdint.h>
#include <string.h>
#include "gsc_fixture.h"
#include "gsc_sentient_node14.h"

typedef struct { unsigned count; unsigned char *records; } C1DPGraphCandidate;
typedef struct { int status; uint64_t receipt; unsigned physical; } cod1NodeGoalSource_t;
static unsigned char rows[2048*116];
static C1DPGraphCandidate graph={2048,rows},*cod1GraphStaged=&graph;
static uint64_t cod1NodePublication=UINT64_C(0x100000045),cod1NodeEpoch=UINT64_C(0x500000013);
static unsigned inverse[2048],ready=1;
static int Cod1NodeAvailable(void){return ready;}
static unsigned C1NAV14_SortU16(const unsigned char*r){return r[0]+256u*r[1];}
static cod1NodeGoalSource_t Cod1PublishedNode(unsigned id){
 cod1NodeGoalSource_t v={0};
 if(id<2048){v.status=1;v.receipt=cod1NodePublication;v.physical=inverse[id];}
 return v;
}
@REGISTRY@

typedef struct { unsigned index; } C1AC14Node;
typedef struct { unsigned sentientIndex; } Lease;
typedef struct {
 uint64_t chainGraph,claimGraph;
 struct { unsigned node0040,node004c; } rawGoal;
} cod1SentientRecord_t;
static cod1SentientRecord_t cod1Sentients[1];
static struct { int time; } level;
static int claim=1,valid=1,live=1,corrupt;
static unsigned physical;
static int ActorClaimRead(Lease*l,int now,C1AC14Node*n){n->index=physical;return claim;}
static int ActorLeaseValid(Lease*l){return valid;}
#define Q_stricmp _stricmp
#define EntityError(a,b,c) ((void)0)
static int field(const char *name,GscStringCastValue *out){
 int runtime=1;
 Lease lease={0};
 GscStringCastValue copy={0};
@FIELD@
 return 0;
}
static int read_field(void*u,const GscEntityRef*ref,const char*name,GscStringCastValue*out,char*e,size_t size){
 if(!field(corrupt==2?"node":name,out))return 0;
 if(corrupt==1)out->string[127]=1;
 return 1;
}
enum {V_NODE=17};
typedef struct { int kind; GscNodeRef node; } Value;
struct GscRuntime { char error[2]; int entity_field_busy; GscEntityFieldHost entity_fields; };
static int entity_field_import(GscStringCastValue*v,Value*out){
 if(v->type)return 0;
 memset(out,0,sizeof(*out));return 1;
}
static int node_ref_live(GscRuntime*r,GscNodeRef*v,int line,int*alive){
 assert(!r->entity_field_busy);
 *alive=live&&v->epoch==cod1NodeEpoch&&v->generation==1&&v->index<2048;
 return 1;
}
#define str_copy(s,n,v) strcpy_s(s,n,v)
#define state_ref_equal(a,b) (!memcmp(a,b,sizeof(*a)))
#define entity_field_finish(r,o,l,checked) (valid?1:-1)
#define entity_field_begin(r,l) ((r)->entity_field_busy=1)
#define entity_task_current(r) 1
#define rfail(...) 0
@VM@
static GscRuntime vm;
static GscEntityRef owner={123,2,7};
static void reject(const char*field){
 Value before,out;
 memset(&before,0xa5,sizeof(before));out=before;
 assert(!entity_field_read(&vm,&owner,field,7,&out,NULL)&&!vm.entity_field_busy&&!memcmp(&before,&out,sizeof(out)));
}
int main(void){
 cod1SentientRecord_t*s=cod1Sentients;
 Value out;
 vm.entity_fields.read=read_field;
 assert(entity_field_read(&vm,&owner,"Node",7,&out,NULL)&&!out.kind);
 assert(entity_field_read(&vm,&owner,"chainnode",7,&out,NULL)&&!out.kind);
 s->claimGraph=s->chainGraph=cod1NodePublication;
 for(unsigned i=0;i<2048;++i){
  unsigned id=(i*567+83)%2048;
  rows[116*i+40]=(unsigned char)id;rows[116*i+41]=(unsigned char)(id>>8);
  inverse[id]=i;
 }
 for(physical=0;physical<2048;++physical){
  unsigned id=(physical*567+83)%2048;
  s->rawGoal.node0040=physical+1;
  s->rawGoal.node004c=2048-physical;
  assert(entity_field_read(&vm,&owner,"NoDE",7,&out,NULL)&&out.kind==V_NODE&&
      out.node.epoch==cod1NodeEpoch&&out.node.index==id&&out.node.generation==1);
  assert(entity_field_read(&vm,&owner,"chainNode",7,&out,NULL)&&out.kind==V_NODE&&
      out.node.index==((2047-physical)*567+83)%2048);
  inverse[id]^=1;reject("node");inverse[id]^=1;
 }
 reject("node");physical=2047;
 claim=0;reject("node");assert(entity_field_read(&vm,&owner,"chainnode",7,&out,NULL));claim=1;
 --s->claimGraph;reject("node");++s->claimGraph;
 --s->chainGraph;reject("chainnode");++s->chainGraph;
 ++cod1NodePublication;reject("node");--cod1NodePublication;
 ready=0;reject("node");ready=1;
 valid=0;reject("node");valid=1;
 live=0;reject("node");live=1;
 corrupt=1;reject("node");corrupt=2;reject("other");corrupt=0;
 s->rawGoal.node004c=2049;reject("chainnode");
 s->rawGoal.node0040=0;assert(entity_field_read(&vm,&owner,"node",7,&out,NULL)&&!out.kind);
 puts("PASS 4096 node reads, 2048 inverse mismatches, independent claims, stale and null fields");
 return 0;
}
"""


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--asan", action="store_true")
    args = parser.parse_args()
    registry = (GAME / "g_cod1_node_registry.inc").read_text(encoding="utf-8")
    fields = (GAME / "gsc_host/g_cod1_actor_script_fields.inc").read_text(encoding="utf-8")
    vm = (GAME / "cod1_gsc/gsc_vm_entity_fields.inc").read_text(encoding="utf-8")
    a = registry.index("GscNodeRef G_Cod1SentientNodeRef(")
    b = fields.index("    if(runtime && GscFieldNode14Name(name))")
    c = vm.index("static int entity_field_read(")
    code = CHECK.replace("@REGISTRY@", registry[a:registry.index("\n}", a) + 2])
    code = code.replace("@FIELD@", fields[b:fields.index("\n    }", b) + 6])
    code = code.replace("@VM@", vm[c:vm.index("\n}", c) + 2])
    with tempfile.TemporaryDirectory() as work:
        path = Path(work)
        (path / "target.c").write_text(code, encoding="utf-8")
        flags = ["/Od", "/fsanitize=address", "/Zi"] if args.asan else ["/O2", "/fp:precise"]
        subprocess.run(["cl", "/nologo", "/W3", "/MT", "/std:c11", *flags,
                        "/I" + str(GAME / "cod1_gsc"), "/I" + str(GAME),
                        "/I" + str(ROOT / "src/game/cod1_gsc"), "/I" + str(ROOT / "src/game"), "/I" + str(ROOT / "src/qcommon"),
                        "target.c", "/link", "/incremental:no"], check=True, cwd=path)
        subprocess.run([path / "target.exe"], check=True, cwd=path)


if __name__ == "__main__":
    main()
