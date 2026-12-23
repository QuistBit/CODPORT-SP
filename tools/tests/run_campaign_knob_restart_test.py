"""Exercise ordinary path knob restarts against the sparse XAnim tree."""
import argparse
from pathlib import Path
import subprocess
import tempfile

ROOT = Path(__file__).resolve().parents[2]
GAME = ROOT / "tools/source-revisions/campaign/src/game"
CHECK = r"""
#include "gsc_fixture.h"
#define ActorGenericBinding(a,b) 0
static int command(const GscActorAnimationRequest*q,int mapped,c1XAnimCommand_t*out){
 c1XAnimCommand_t cmd={0};
 unsigned n=q->animation[0].ordinal,stop=0,token=0;
 int named;
 float f[3];
 const char *end;
@DECODE@
 *out=cmd;return 1;
}
int main(void){
 for(unsigned rev=0;rev<2;++rev)for(unsigned node=6;node<=7;++node){
  c1XAnimTree_t tree={0}; c1XAnimTxn_t tx;
  GscActorAnimationRequest q={0};c1XAnimCommand_t cmd={0};
  float f[]={1,.1f,0};const c1XAnimRow_t*row;
  resources(rev);CHECK(C1XAnimInit(&tree,defs,&topology));
  q.method=GSC_ACTOR_ANIMATION_KNOB;
  q.animation[0].ordinal=node;memcpy(q.scalar_bits,f,12);
  CHECK(command(&q,1,&cmd)&&cmd.kind==C1XANIM_KNOB&&!cmd.restart&&!cmd.token);
  cmd.blend=0;CHECK(apply(&tree,cmd));cmd.blend=f[1];
  CHECK(C1XAnimStart(&tx,&tree));C1XAnimEdit(&tx,node)->server.phase=.625f;
  C1XAnimEdit(&tx,node)->server.oldPhase=.5f;CHECK(C1XAnimCommit(&tx));
  CHECK(apply(&tree,cmd));CHECK(C1XAnimGet(&tree,node)->server.phase==.625f);
  q.method=GSC_ACTOR_ANIMATION_KNOB_RESTART;
  CHECK(!command(&q,0,&cmd));q.notify[0]='x';CHECK(!command(&q,1,&cmd));q.notify[0]=0;
  CHECK(command(&q,1,&cmd)&&cmd.kind==C1XANIM_KNOB&&cmd.restart&&!cmd.token);
  CHECK(cmd.blend==.1f&&cmd.weight==1&&cmd.rate==0&&apply(&tree,cmd));
  row=C1XAnimGet(&tree,node);
  CHECK(row&&row->server.phase==0&&row->server.rate==0&&!row->flag.token);
  /* A named ordinary setter must leave phase and siblings alone.
   * Only the restart form rewinds the selected leaf. */
  strcpy(q.notify,"done");q.method=GSC_ACTOR_ANIMATION_FLAGGED_SET;
  CHECK(!command(&q,0,&cmd)&&command(&q,1,&cmd));
  CHECK(cmd.kind==C1XANIM_SET&&!cmd.restart&&cmd.token==node+1);
  CHECK(C1XAnimStart(&tx,&tree));C1XAnimEdit(&tx,node)->server.phase=.5f;
  CHECK(C1XAnimCommit(&tx)&&apply(&tree,cmd));
  row=C1XAnimGet(&tree,node);
  CHECK(row&&row->server.phase==.5f&&row->flag.token==node+1);
  q.method=GSC_ACTOR_ANIMATION_FLAGGED_SET_RESTART;
  CHECK(!command(&q,0,&cmd)&&command(&q,1,&cmd));
  CHECK(cmd.kind==C1XANIM_SET&&cmd.restart&&cmd.token==node+1&&apply(&tree,cmd));
  row=C1XAnimGet(&tree,node);
  CHECK(row&&!row->server.phase&&row->flag.token==node+1);
  C1XAnimDestroy(&tree);
 }
 puts("PASS mapped restart at rate zero and named SetAnim with or without restart");
 return 0;
}
"""


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--asan", action="store_true")
    args = parser.parse_args()
    base = (ROOT / "tools/tests/xanim_commands_test.c").read_text(encoding="utf-8")
    source = (GAME / "gsc_host/g_cod1_actor_locomotion_resources.inc").read_text(encoding="utf-8")
    a = source.index(" memcpy(f,q->scalar_bits,12);", source.index("static int ActorLocomotionStage("))
    code = base[:base.index("int main(")] + CHECK.replace("@DECODE@", source[a:source.index(" if(edit){", a)])
    with tempfile.TemporaryDirectory() as work:
        path = Path(work)
        (path / "target.c").write_text(code, encoding="utf-8")
        flags = ["/Od", "/fsanitize=address", "/Zi"] if args.asan else ["/O2", "/fp:precise"]
        subprocess.run(["cl", "/nologo", "/W3", "/D_CRT_SECURE_NO_WARNINGS", "/MT", "/std:c11", *flags,
                        "/I" + str(GAME / "cod1_gsc"), "/I" + str(GAME),
                        "/I" + str(ROOT / "src/game/cod1_gsc"), "/I" + str(ROOT / "src/game"), "/I" + str(ROOT / "src/qcommon"),
                        "target.c", "/link", "/incremental:no", "/STACK:8388608"], check=True, cwd=path)
        subprocess.run([path / "target.exe"], check=True, cwd=path)


if __name__ == "__main__":
    main()
