"""Exercise issued and BSP node targets under their synchronous sight and threat owners."""
from pathlib import Path
import argparse
import subprocess
import tempfile

GAME = Path(__file__).resolve().parents[2] / "tools/source-revisions/campaign/src/game/gsc_host"
TEST = r"""
#include <assert.h>
#include <math.h>
#include <stdint.h>
#include <stdio.h>
#include <string.h>
typedef struct {int api,session,id,program,frame;} ActorTargetScope;
typedef struct {uint64_t serial; unsigned sentientIndex;} cod1ActorLease_t;
typedef struct {int status;uint32_t physicalIndex,authoredIndex,type;float origin[3];} GscActorBootstrapNodeTarget;
typedef struct {uint64_t epoch;unsigned slot,generation;} GscEntityRef;
typedef struct {struct {float position[3];unsigned node004c;}rawGoal;
                uint64_t followSerial;unsigned followDirect,followPending;}cod1SentientRecord_t;
static cod1SentientRecord_t cod1Sentients[2];
static int cod1PlacedTargetBusy,cod1PlacedTargetCancelled,mode,sight,threat;
static ActorTargetScope scope;
static cod1ActorLease_t lease;
static GscActorBootstrapNodeTarget node;
static int ActorTargetPhaseCurrent(const ActorTargetScope*c,const cod1ActorLease_t*l,int used){
    return used&&l->serial==lease.serial&&l->sentientIndex==1&&c->program==scope.program&&c->frame==scope.frame;
}
static int ActorSpawnNative6AA70(const cod1ActorLease_t*,char*,size_t);
static int ActorSpawnNative6BA60(const cod1ActorLease_t*,char*,size_t);
static int ActorPlacedTargetBank(ActorTargetScope*c,const cod1ActorLease_t*l){
    if(!c->api||c->session||l->serial!=lease.serial||mode==11)return 0;
    c->program=9;c->id=7;return 1;
}
@SCAN@
static int ActorSpawnNative6AA70(const cod1ActorLease_t*l,char*e,size_t size){
    cod1ActorLease_t wrong=*l;
    assert(ActorTargetScanCurrent(cod1TargetScan,l));
    ++wrong.serial;assert(!ActorTargetScanCurrent(cod1TargetScan,&wrong));
    ++sight;assert(!threat);
    if(mode==1)return 0;
    if(mode==2)++scope.program;
    if(mode==3)++cod1Sentients[1].rawGoal.position[0];
    if(mode==4)cod1PlacedTargetCancelled=1;
    if(mode==5)assert(!ActorTargetScanNode(&scope,l,&node,e,size));
    if(mode==6)++scope.frame;
    if(mode==7)++lease.serial;
    return 1;
}
static int ActorSpawnNative6BA60(const cod1ActorLease_t*l,char*e,size_t size){
    assert(ActorTargetScanCurrent(cod1TargetScan,l));
    ++threat;assert(sight==1);
    if(mode==8)return 0;
    if(mode==9)cod1PlacedTargetBusy=0;
    if(mode==10)++scope.frame;
    return 1;
}
static void reset(void){
    scope=(ActorTargetScope){0,1,7,9,420};
    lease=(cod1ActorLease_t){UINT64_C(0x100000007),1};
    node=(GscActorBootstrapNodeTarget){2,47,19,3,{100,210,41}};
    memcpy(cod1Sentients[1].rawGoal.position,node.origin,12);
    cod1PlacedTargetBusy=1;cod1PlacedTargetCancelled=sight=threat=0;
}
static int drive(void){
    cod1ActorLease_t local=lease;
    int ok=ActorTargetScanNode(&scope,&local,&node,NULL,0);
    assert(!cod1TargetScan && !ActorTargetScanCurrent(NULL,&local));
    return ok;
}
int main(void){
    {
        cod1SentientRecord_t s={0};
        const GscEntityRef dest={10,200,7},empty={0};
        GscEntityRef bound=dest;
        uint32_t row[4]={0};
        assert(ActorTargetTracking(&s,&dest,NULL,&bound)&&!memcmp(&bound,&empty,sizeof(bound)));
        assert(ActorTargetTracking(&s,&dest,row,&bound)&&!memcmp(&bound,&dest,sizeof(bound)));
        s.followSerial=1;assert(!ActorTargetTracking(&s,&dest,NULL,&bound));
        s.followSerial=0;s.followPending=1;assert(!ActorTargetTracking(&s,&dest,NULL,&bound));
        s.followPending=0;s.followDirect=1;assert(!ActorTargetTracking(&s,&dest,NULL,&bound));
        s.followDirect=0;s.rawGoal.node004c=1;assert(!ActorTargetTracking(&s,&dest,NULL,&bound));
        assert(!memcmp(&bound,&dest,sizeof(bound)));
    }
    unsigned j;
    for(j=0;j<=17;++j){
        reset();node.type=j;
        assert(ActorTargetNodeReply(&node));
        assert(ActorTargetNeedsScan(&node)==(j>=2&&j<=12));
        assert(drive()==(j>=2&&j<=12));
        assert(sight==threat && sight==(j>=2&&j<=12));
    }
    reset();node.status=1;assert(ActorTargetNodeReply(&node)&&!ActorTargetNeedsScan(&node)&&!drive()&&!sight);
    reset();node.status=0;assert(!ActorTargetNodeReply(&node));
    reset();node.status=3;assert(!ActorTargetNodeReply(&node));
    reset();node.type=18;assert(!ActorTargetNodeReply(&node));
    reset();node.type=UINT32_MAX;assert(!ActorTargetNodeReply(&node));
    for(j=0;j<3;++j){
        reset();node.type=0;node.origin[j]=NAN;assert(!ActorTargetNodeReply(&node));
        node.origin[j]=INFINITY;assert(!ActorTargetNodeReply(&node));
    }
    reset();scope.id=0;assert(!drive()&&!sight);
    reset();scope.api=1;assert(!drive()&&!sight);
    for(mode=1;mode<=10;++mode){
        reset();assert(!drive()&&sight==1&&threat==(mode>=8));
    }
    for(mode=0;mode<=11;++mode){
        reset();scope.session=0;scope.api=1;scope.id=0;
        assert(drive()==(mode==0));
        assert(sight==(mode!=11)&&threat==(mode==0||mode==8||mode==9||mode==10));
    }
    reset();scope.session=0;assert(!drive()&&!sight);
    puts("PASS issued and placed node sight/ranking, lease, frame, cancellation and reentry");
    return 0;
}
"""


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--asan", action="store_true")
    args = parser.parse_args()
    flags = ["/Od", "/Zi", "/fsanitize=address"] if args.asan else ["/O2"]
    src = (GAME / "g_cod1_actor_postinit_placed_target.inc").read_text(encoding="utf-8")
    scan = src[src.index("/* 73941 runs inside"):src.index("/* Only fields that determine")]
    with tempfile.TemporaryDirectory() as output:
        path = Path(output)
        (path / "scan.c").write_text(TEST.replace("@SCAN@", scan), encoding="utf-8")
        subprocess.run(["cl", "/nologo", "/std:c11", "/MT", "/W2", *flags, "scan.c",
                        "/link", "/incremental:no"], check=True, cwd=path)
        subprocess.run([path / "scan.exe"], check=True, cwd=path)


if __name__ == "__main__":
    main()
