"""Exercise GAME's graph reader against sorted and retired map records on x86."""
import argparse
from pathlib import Path
import subprocess
import tempfile

ROOT = Path(__file__).resolve().parents[2]
SOURCE = ROOT / "src/game/g_cod1_training_goal_placement.inc"

FIXTURE = r"""
#include <assert.h>
#include <stdint.h>
#include <string.h>
#include <stdio.h>
#include <math.h>
typedef struct { uint64_t incarnation; } cod1NavigationResource_t;
typedef struct { float position[3],yaw; } cod1PlacedGoal_t;
typedef struct { int unused; } Cod1NodeRecord;
typedef struct {
    unsigned count;
    unsigned char authoredToPhysical[4],records[2*116];
} C1DPGraphCandidate;
static Cod1NodeRecord cod1Nodes[2];
static C1DPGraphCandidate graph={2,{1,0,0,0}};
static C1DPGraphCandidate *cod1GraphStaged=&graph;
static struct { uint64_t registryEpoch; } prepared={4},*cod1GraphPrepared=&prepared;
static struct {uint64_t epoch,graphReceipt;int busy,worldReady;} trainingGoals;
static int cod1NodeCount=2,cod1GraphPublished,cod1GraphCancelled,cod1GraphBusy;
static uint64_t cod1NodeEpoch=4,cod1GraphReceipt=9,cod1NodeRetiredResource;
static cod1NavigationResource_t cod1GraphResource={3},cod1NodeResource={3};
static unsigned C1NAV14_SortU16(const unsigned char *p){return p[0]+256u*p[1];}
static unsigned C1NAV14_SortU32(const unsigned char *p){unsigned v;memcpy(&v,p,4);return v;}
"""
STANDING = r"""
typedef float vec3_t[3];
typedef struct { uint64_t epoch;unsigned index,generation; } GscNodeRef;
typedef struct { int version,bytes,contentsMask,passEntity[2];vec3_t start,end,mins,maxs; } cod1SpatialTraceQuery_t;
typedef struct { int startsolid;float fraction; } trace_t;
enum { COD1_SPATIAL_VERSION=1, COD1_SPATIAL_OK=1, ENTITYNUM_NONE=2047 };
#define VectorCopy(a,b) memcpy((b),(a),sizeof(vec3_t))
static int registry=1,traceChange,traceCalls;
static int Cod1NodeAvailable(void){return registry;}
static int Cod1NodeRefCurrent(const GscNodeRef*r){
    return r->epoch==cod1NodeEpoch && r->generation==1 && r->index<2;
}
static int trap_Cod1SpatialCapsuleTrace(const cod1SpatialTraceQuery_t*q,trace_t*out){
    assert(q->version==1 && q->bytes==sizeof(*q) && q->contentsMask==0x820011);
    assert(q->passEntity[0]==2047 && q->passEntity[1]==2047);
    assert(q->mins[2]==17 && q->maxs[2]==72 && q->end[0]==17);
    ++traceCalls;
    out->startsolid=0;out->fraction=1;
    switch(traceChange){
    case 1: cod1GraphReceipt++;break;
    case 2: cod1GraphCancelled=1;break;
    case 3: registry=0;break;
    case 4: cod1GraphBusy=1;break;
    case 5: return 0;
    case 6: cod1GraphStaged=NULL;break;
    }
    return COD1_SPATIAL_OK;
}
"""
STANDING_CHECKS = r"""
static void standing(void){
    const vec3_t placed={17,-34,-23.875f},offset={55,-34,-23.875f};
    const GscNodeRef empty={0},current={4,0,1},invalid={3,0,1},guard={14,11,7};
    GscNodeRef result=guard;
    graph.records[116+0x24]=1;
    assert(!G_Cod1StandingNode(placed,&empty,&result));
    assert(!memcmp(&result,&guard,sizeof(guard)));
    cod1GraphPublished=1;
    assert(G_Cod1StandingNode(placed,&empty,&result));
    assert(!memcmp(&result,&current,sizeof(current))&&!traceCalls);
    assert(G_Cod1StandingNode(offset,&empty,&result)&&traceCalls==1);
    assert(!memcmp(&result,&current,sizeof(current)));
    graph.records[116+0x20]=1;
    assert(G_Cod1StandingNode(offset,&current,&result)&&traceCalls==1);
    result=guard;
    assert(!G_Cod1StandingNode(placed,&invalid,&result));
    graph.authoredToPhysical[0]=0;
    assert(!G_Cod1StandingNode(placed,&current,&result));
    assert(!G_Cod1StandingNode(placed,&empty,&result));
    graph.authoredToPhysical[0]=1;
    for(traceChange=1;traceChange<=6;traceChange++){
        assert(!G_Cod1StandingNode(offset,&empty,&result));
        assert(!memcmp(&result,&guard,sizeof(guard)));
        cod1GraphReceipt=9;cod1GraphCancelled=0;registry=1;cod1GraphBusy=0;cod1GraphStaged=&graph;
    }
    assert(traceCalls==7);
    traceChange=0;
    graph.records[116+0x20]=graph.records[116+0x24]=0;
    assert(G_Cod1StandingNode(placed,&empty,&result)&&!result.epoch);
    assert(G_Cod1StandingNode(placed,&current,&result)&&result.epoch==4);
    graph.records[116+0x24]=1;
    trainingGoals.epoch=4;trainingGoals.graphReceipt=8;
    assert(!G_Cod1StandingNode(placed,&empty,&result));
    trainingGoals.graphReceipt=9;
    assert(!G_Cod1StandingNode(placed,&empty,&result));
    trainingGoals.worldReady=1;
    assert(G_Cod1StandingNode(placed,&empty,&result)&&!memcmp(&result,&current,sizeof(current)));
    memset(&trainingGoals,0,sizeof(trainingGoals));
    cod1GraphPublished=0;
    puts("PASS standing node map, course, empty, cache, reverse mapping and six trace interruptions");
}
"""
CHECKS = r"""
static void check(int status){
    float out[3]={12,13,14};
    assert(TrainingGraphOrigin(cod1Nodes,out)==status);
    if(status==1)assert(out[0]==17 && out[1]==-34 && out[2]==-23.875f);
    else assert(out[0]==12 && out[1]==13 && out[2]==14);
}
int main(void){
    const float placed[3]={17,-34,-23.875f};
    graph.records[0x28]=1;
    memcpy(graph.records+116+0x38,placed,sizeof(placed));
    standing();check(0);
    cod1GraphPublished=1;check(1);
    cod1GraphBusy=1;check(-1);cod1GraphBusy=0;
    cod1GraphCancelled=1;check(-1);cod1GraphCancelled=0;
    cod1GraphResource.incarnation=0;check(0);
    cod1GraphResource.incarnation=2;check(-1);cod1GraphResource.incarnation=3;
    cod1NodeRetiredResource=3;check(-1);cod1NodeRetiredResource=0;
    prepared.registryEpoch++;check(-1);prepared.registryEpoch--;
    graph.authoredToPhysical[0]=0;check(-1);
    graph.authoredToPhysical[0]=2;check(-1);graph.authoredToPhysical[0]=1;
    trainingGoals.epoch=4;trainingGoals.graphReceipt=8;check(-1);
    trainingGoals.graphReceipt=9;check(-1);
    trainingGoals.worldReady=1;check(1);
    trainingGoals.busy=1;check(-1);trainingGoals.busy=0;
    cod1GraphPublished=0;check(-1);
    puts("PASS published origin: sorted rows, map, course, stale owners, no partial writes");
    return 0;
}
"""


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--asan", action="store_true")
    args = parser.parse_args()
    source = SOURCE.read_text(encoding="utf-8")
    start = source.index("static int TrainingGraphCurrent(")
    end = source.index("void G_Cod1PrepareTrainingGoals(", start)
    node = source.index("int G_Cod1StandingNode(")
    finish = source.index("\n}", node) + 2
    fixture = FIXTURE + source[start:end] + STANDING + source[node:finish] + STANDING_CHECKS + CHECKS
    with tempfile.TemporaryDirectory() as work:
        path = Path(work)
        (path / "origin.c").write_text(fixture, encoding="utf-8")
        flags = ["/fsanitize=address", "/Zi"] if args.asan else ["/O2"]
        subprocess.run(["cl", "/nologo", "/W3", "/MT", *flags, "origin.c",
                        "/link", "/MACHINE:X86"], cwd=path, check=True)
        subprocess.run([path / "origin.exe"], cwd=path, check=True)


if __name__ == "__main__":
    main()
