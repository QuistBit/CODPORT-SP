"""Compare six live map aim operations to their dense GAME counterparts."""
import argparse
from pathlib import Path
import subprocess
import tempfile

ROOT = Path(__file__).resolve().parents[2]

FIXTURE = r"""
#include <assert.h>
#include <stdio.h>
#include <string.h>
#include "cod1_xanim_commands.h"
#include "cod1_actor_aim_weight14.h"
#include "cod1_actor_aim_math14.h"
/* commands */
enum { N=9 };
static c1agt14Definition_t defs[N]={
 {0,2,0},{0,3,1},{0,3,1},{1,0,0},{1,0,0},{1,0,0},{2,0,0},{2,0,0},{2,0,0}
};
static c1agf14Topology_t topology;
static c1anm14Metadata_t notes;
static const c1anm14Metadata_t*metadata[N];
static const unsigned ordinals[6]={5,3,4,8,6,7};
static void test(unsigned seed){
 c1XAnimTree_t tree={0};
 c1XAnimTxn_t tx={0};
 c1atl14Node_t dense[N]={{0}};
 float eye[3]={100,-7,15},target[3]={260,31,0},w[3];
 unsigned i,n,bad[6];
 target[2]=15.f+((int)seed-512)*.8f;
 assert(C1AAM14_Weights(target,eye,w));
 assert(C1XAnimInit(&tree,defs,&topology)&&C1XAnimStart(&tx,&tree));
 for(i=0;i<N;i++)assert(C1XAnimEnsure(&tx,i,C1XANIM_SERVER,C1XANIM_ZERO_ANCESTORS));
 for(i=0;i<N;i++){
  c1XAnimRow_t*r=C1XAnimEdit(&tx,i);
  c1atl14Node_t*d=dense+i;
  assert(r);
  d->currentWeight=d->goalWeight=i<3?(i?0:1):((seed+i)%5)*.25f;
  d->rate=1;d->phase=d->oldPhase=((seed*i)%16)*.0625f;
  r->server=*d;r->flag.cursor=-1;
  if(i==1||i==2){
   r->flag.descendant=i==1?3:6;
   assert(ActorMapAimAvailable(r,defs,N,i));
  }
 }
 assert(C1XAnimCommit(&tx));
 for(i=0;i<6;i++){
  memcpy(bad,ordinals,sizeof(bad));bad[i]=N;
  assert(C1XAnimStart(&tx,&tree));
  assert(!ActorMapAimStage(&tx,bad,w,metadata)&&!C1XAnimCommit(&tx));
  for(n=0;n<N;n++)assert(!memcmp(&C1XAnimGet(&tree,n)->server,dense+n,sizeof(*dense)));
 }
 assert(C1XAnimStart(&tx,&tree)&&ActorMapAimStage(&tx,ordinals,w,metadata)&&C1XAnimCommit(&tx));
 for(i=0;i<3;i++)assert(C1AGT14_SetAnim(defs,dense,N,ordinals[i],w[i],.1f,1,0));
 for(i=0;i<3;i++)assert(C1AAW14_SetWeight(defs,dense,N,ordinals[i+3],w[i],.1f,1));
 for(i=0;i<N;i++)assert(!memcmp(&C1XAnimGet(&tree,i)->server,dense+i,sizeof(*dense)));
 assert(dense[1].goalWeight==1&&dense[2].goalWeight==0);
 assert(!C1XAnimGet(&tree,1)->flag.descendant&&C1XAnimGet(&tree,2)->flag.descendant==6);
 C1XAnimDestroy(&tree);
}
static void cleared_group(void){
 c1XAnimTree_t tree={0};c1XAnimTxn_t tx={0};
 c1XAnimRow_t*r,copy;
 assert(C1XAnimInit(&tree,defs,&topology)&&C1XAnimStart(&tx,&tree));
 assert(C1XAnimEnsure(&tx,3,C1XANIM_SERVER,C1XANIM_ZERO_ANCESTORS));
 r=C1XAnimEdit(&tx,1);assert(r);
 r->flag.descendant=3;r->flag.token=2;r->flag.cursor=0;
 assert(!ActorMapAimAvailable(r,defs,N,1));
 assert(C1XAC_ClearOne(&tx,1,.1f));
 copy=*C1XAnimRead(&tx,1);
 assert(copy.flag.descendant==3&&ActorMapAimAvailable(&copy,defs,N,1));
 copy.registrationGeneration=1;assert(!ActorMapAimAvailable(&copy,defs,N,1));
 copy.registrationGeneration=0;copy.flag.clientType=1;assert(!ActorMapAimAvailable(&copy,defs,N,1));
 copy.flag.clientType=0;copy.flag.cursor=0;assert(!ActorMapAimAvailable(&copy,defs,N,1));
 copy.flag.cursor=-1;copy.flag.descendant=6;assert(!ActorMapAimAvailable(&copy,defs,N,1));
 copy.flag.descendant=N;assert(!ActorMapAimAvailable(&copy,defs,N,1));
 C1XAnimDiscard(&tx);C1XAnimDestroy(&tree);
}
int main(void){
 unsigned i,order[N];
 for(i=0;i<N;i++){order[i]=i;metadata[i]=i>=3?&notes:NULL;}
 notes.magic=C1ANM14_MAGIC;notes.count=1;notes.authoredCount=0;notes.frequency=2;
 notes.notes[0].token=1;notes.notes[0].phase=1;strcpy(notes.payload[0],"end");
 assert(C1AGM14_Valid(&notes)&&C1AGF14_Build(defs,N,order,&topology));
 cleared_group();
 for(i=0;i<=1024;i++)test(i);
 puts("PASS 1025 target elevations, 6150 discarded journals, exact dense clocks");
 return 0;
}
"""


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--asan", action="store_true")
    args = parser.parse_args()
    source = (ROOT / "src/game/gsc_host/g_cod1_actor_map_aim.inc").read_text(encoding="utf-8")
    start = source.index("static int ActorMapAimStage(")
    end = source.index("static int ActorMapAimClips(", start)
    check = source.index("static int ActorMapAimAvailable(")
    next_fn = source.index("static int ActorMapAimTransaction(", check)
    fixture = FIXTURE.replace("/* commands */", source[start:end] + source[check:next_fn])
    flags = ["/Od", "/Zi", "/fsanitize=address"] if args.asan else ["/O2"]
    with tempfile.TemporaryDirectory() as temp:
        path = Path(temp)
        (path / "aim.c").write_text(fixture, encoding="utf-8")
        subprocess.run(["cl", "/nologo", "/std:c11", "/MT", "/W3",
                        "/I" + str(ROOT / "src/qcommon"), *flags, "aim.c",
                        "/link", "/incremental:no"], cwd=path, check=True)
        subprocess.run([path / "aim.exe"], cwd=path, check=True)


if __name__ == "__main__":
    main()
