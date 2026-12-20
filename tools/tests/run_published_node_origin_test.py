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
    check(0);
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
    with tempfile.TemporaryDirectory() as work:
        path = Path(work)
        (path / "origin.c").write_text(FIXTURE + source[start:end] + CHECKS, encoding="utf-8")
        flags = ["/fsanitize=address", "/Zi"] if args.asan else ["/O2"]
        subprocess.run(["cl", "/nologo", "/W3", "/MT", *flags, "origin.c",
                        "/link", "/MACHINE:X86"], cwd=path, check=True)
        subprocess.run([path / "origin.exe"], cwd=path, check=True)


if __name__ == "__main__":
    main()
