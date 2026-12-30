"""Exercise campaign prone transitions and atomic terrain/pose commands on x86."""
import argparse
from pathlib import Path
import subprocess
import tempfile

ROOT = Path(__file__).resolve().parents[2]
GAME = ROOT / "tools/source-revisions/campaign/src/game"
CHECK = r"""
#include "bg_cod1_active_prone14.h"
#define main xanim_command_cases
#include "xanim_commands_test.c"
#undef main
#define C1GA_COUNT N
typedef struct {c1XAnimTree_t tree;} C1ActorXAnim;
typedef struct {c1XAnimTxn_t tx;int *items,local[4];unsigned capacity;} C1MapSetReview;
typedef struct {
 c1apr14State_t state;
 struct {float scalar_bits[3];struct {unsigned ordinal;} animation[2];} q;
 int update;float weights[3];
} C1ProneMutation;
static struct {const c1anm14Metadata_t **metadata;} cod1LocoResources={meta};
/* map stage */
static void transitions(void){
 c1apr14State_t s={0};
 CHECK(!C1APR14_Active(&s,10000));
 CHECK(C1APR14_Enter(&s,10000,1000));
 CHECK(!C1APR14_Enter(&s,10100,1000)&&s.start==10000);
 CHECK(!C1APR14_Enter(&s,10250,800)&&s.start==10050);
 CHECK(C1APR14_Fraction(&s,10250)==.25);
 CHECK(C1APR14_Active(&s,10850)&&s.duration==800);
 CHECK(C1APR14_Active(&s,10851)&&!s.duration);
 C1APR14_Exit(&s,10900,1000);
 CHECK(s.duration==-1000&&C1APR14_Fraction(&s,11150)==.75);
 CHECK(C1APR14_Active(&s,11900)&&!C1APR14_Fraction(&s,11900));
 CHECK(!C1APR14_Active(&s,11901)&&!s.start);
 s.disabled=1;CHECK(C1APR14_Enter(&s,12000,500)&&!s.disabled);
}
int main(void){
 const unsigned nodes[3]={5,8,9};
 unsigned i,j,rev;
 transitions();
 for(rev=0;rev<2;rev++){
  resources(rev);
  for(iteration=0;iteration<720;iteration++){
   C1ActorXAnim owner={0};C1MapSetReview a={0};
   C1ProneMutation m={0};
   populate(&owner.tree,iteration);
   CHECK(C1APR14_Nodes(&m.state,nodes,-45,45));
   m.state.bodyPitch=5;m.state.feetPitch=(float)((int)iteration-355);
   CHECK(C1APR14_Weights(&m.state,1,m.weights));
   CHECK(!C1APR14_Weights(&m.state,0,m.weights));
   CHECK(m.weights[0]>=0&&m.weights[2]>=0&&m.weights[1]>0);
   CHECK(m.weights[0]+m.weights[1]+m.weights[2]==1.f);
   m.q.scalar_bits[0]=1;m.q.scalar_bits[1]=.1f;m.q.scalar_bits[2]=1;
   m.q.animation[0].ordinal=6;m.q.animation[1].ordinal=7;
   m.update=iteration%2;
   m.state.nodes[2]=N;
   CHECK(!ActorMapProneStage(&a,&owner,&m));
   C1XAnimDiscard(&a.tx);
   for(i=0;i<N;i++)CHECK(!memcmp(server+i,&C1XAnimGet(&owner.tree,i)->server,sizeof(server[i])));
   m.state.nodes[2]=nodes[2];
   CHECK(ActorMapProneStage(&a,&owner,&m));
   CHECK(C1XAnimCommit(&a.tx));
   for(j=m.update?0:2;j<5;j++){
    c1XAnimCommand_t cmd={0};
    cmd.kind=j<2?C1XANIM_SET:C1XANIM_SET_WEIGHT;
    cmd.target=j<2?6+j:nodes[j-2];cmd.weight=j<2?1:m.weights[j-2];
    cmd.blend=j<2?.1f:.05f;cmd.rate=1;
    CHECK(reference(&cmd));
   }
   for(i=0;i<N;i++){
    const c1XAnimRow_t *row=C1XAnimGet(&owner.tree,i);
    CHECK(row&&!memcmp(server+i,&row->server,sizeof(server[i])));
    CHECK(!memcmp(client+i,&row->client,sizeof(client[i])));
    CHECK(!memcmp(flags+i,&row->flag,sizeof(flags[i])));
   }
   C1XAnimDestroy(&owner.tree);
  }
 }
 puts("PASS prone transitions, 1440 terrain transactions and 1440 late rollbacks");
 return 0;
}
"""


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--asan", action="store_true")
    args = parser.parse_args()
    source = (GAME / "gsc_host/g_cod1_actor_active_prone.inc").read_text(encoding="utf-8")
    index = source.index("static int ActorMapProneStage(")
    code = CHECK.replace("/* map stage */", source[index:source.index("\n}", index) + 2])
    with tempfile.TemporaryDirectory() as work:
        path = Path(work)
        (path / "target.c").write_text(code, encoding="utf-8")
        flags = ["/Od", "/fsanitize=address", "/Zi"] if args.asan else ["/O2", "/fp:precise"]
        subprocess.run(["cl", "/nologo", "/W3", "/MT", "/std:c11", *flags,
                        "/I" + str(ROOT / "tools/tests"), "/I" + str(GAME), "/I" + str(ROOT / "src/game"), "/I" + str(ROOT / "src/qcommon"),
                        "target.c", "/link", "/incremental:no"], check=True, cwd=path)
        subprocess.run([path / "target.exe"], check=True, cwd=path)


if __name__ == "__main__":
    main()
