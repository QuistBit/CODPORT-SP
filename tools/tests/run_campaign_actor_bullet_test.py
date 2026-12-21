"""Check the SP bullet width, knockback and the internal damage reply."""
import argparse
from pathlib import Path
import subprocess
import tempfile

ROOT = Path(__file__).resolve().parents[2]
GAME = ROOT / "tools/source-revisions/campaign/src/game"
CHECK = r"""
#include <assert.h>
#include <stdio.h>
#include <stdlib.h>
#include <stdint.h>
#include <math.h>
#include <string.h>
#include "gsc_fixture.h"
#include "bg_cod1_actor_bullet14.h"
#include "gsc_actor_hit14.h"

int main(void){
 float line[3]={1,0,0},offset[3]={37,-8,50},v[3]={0,100,20},width;
 c1ab14Player_t result,before;
 GscActorLookReply reply;
 GscEntityRef actor={UINT64_C(0x110000010),123,77},player={actor.epoch,0,43},received;
 int amount;
 for(int i=-1000;i<=1000;i++){
  offset[1]=(float)i/100;
  assert(C1AB14_PlayerWidth(line,offset,&width)==(abs(i)<=800));
  assert(width==fabsf(offset[1]));
 }
 for(int stance=0;stance<3;stance++)for(int i=1;i<=2000;i++){
  int n=(int)(i*(double)(stance==1?.01f:stance==2?.025f:.05f));
  if(n>60)n=60;
  assert(C1AB14_Player(line,v,1000,0,stance,0,23,i,600,&result));
  assert(result.time==(n?(n<25?50:2*n):0)&&result.start==(n>0));
  assert(result.feedback==i+23&&result.remaining==600-i);
  assert(fabsf(result.velocity[0]-n*4)<.001f&&result.velocity[1]==100&&result.velocity[2]==20);
  assert(C1AB14_Player(line,v,1000,33,stance,1,0,i,600,&result));
  assert(!memcmp(v,result.velocity,sizeof(v))&&result.time==33&&!result.start);
 }
 assert(C1AB14_Player(line,v,1000,10,0,0,0,125,600,&result));
 assert(result.remaining==475&&result.time==10&&!result.start);
 before=result;
 assert(!C1AB14_Player(line,v,NAN,0,1,0,0,125,600,&result));
 assert(!C1AB14_Player(line,v,1,0,1,0,INT_MAX,125,600,&result));
 assert(!C1AB14_Player(line,v,1,0,1,0,0,125,0,&result));
 assert(!memcmp(&before,&result,sizeof(result)));
 GscActorHit14Write(&reply,&player,125,0);
 assert(GscActorHit14Read(&reply,&actor,&received,&amount));
 assert(amount==125&&!memcmp(&received,&player,sizeof(player)));
 assert(reply.kind==GSC_ACTOR_LOOK_RESULT_DAMAGE);
 GscActorHit14Write(&reply,&player,125,1);
 assert(reply.kind==GSC_ACTOR_LOOK_RESULT_LETHAL);
 assert(GscActorHit14Read(&reply,&actor,&received,&amount));
 assert(amount==125&&!memcmp(&received,&player,sizeof(player)));
 reply.kind++;assert(!GscActorHit14Read(&reply,&actor,&received,&amount));reply.kind--;
 reply.vector_bits[2]=1;assert(!GscActorHit14Read(&reply,&actor,&received,&amount));
 player.generation=0;GscActorHit14Write(&reply,&player,125,0);
 assert(!GscActorHit14Read(&reply,&actor,&received,&amount));
 player.generation=1;GscActorHit14Write(&reply,&player,0,0);
 assert(!GscActorHit14Read(&reply,&actor,&received,&amount));
 GscActorHit14Write(&reply,&actor,125,0);assert(!GscActorHit14Read(&reply,&actor,&received,&amount));
 puts("PASS 2001 width, 12000 stance and timer cases, damage and lethal receipts and rejections");
 return 0;
}
"""


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--asan", action="store_true")
    args = parser.parse_args()
    code = CHECK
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
