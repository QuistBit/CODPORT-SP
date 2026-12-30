"""Check campaign connection health and signed network stat limits on x86."""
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
#include <math.h>
#include <string.h>
#include "q_shared.h"
#include "bg_public.h"
typedef struct {playerState_t ps;struct {int maxHealth;} pers;} gclient_t;
/* connect health */
static void check(float value,int expected){
 gclient_t sample={0};
 sample.ps.stats[STAT_MAX_HEALTH]=171;
 sample.ps.stats[STAT_HEALTH]=5;
 sample.pers.maxHealth=172;
 assert(Cod1ConnectHealth(&sample,value)==(expected>0));
 assert(sample.ps.stats[STAT_MAX_HEALTH]==(expected?expected:171));
 assert(sample.pers.maxHealth==(expected?expected:172));
 assert(sample.ps.stats[STAT_HEALTH]==5);
}
int main(void){
 for(int i=1;i<=32767;i++){
  check((float)i,i);check((float)i-0.5f,i);check((float)i+.49f,i);
 }
 check(0,0);check(-1,0);check(.49f,0);check(32767.5f,0);
 check(32768,0);check(INFINITY,0);check(-INFINITY,0);check(NAN,0);
 puts("PASS connect health 98301 integer and half-step cases, 8 refusals, current health untouched");
 return 0;
}
"""


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--asan", action="store_true")
    args = parser.parse_args()
    body = (GAME / "g_client.c").read_text(encoding="utf-8")
    a = body.index("static int Cod1ConnectHealth(")
    code = CHECK.replace("/* connect health */", body[a:body.index("#endif", a)])
    with tempfile.TemporaryDirectory() as work:
        path = Path(work)
        (path / "target.c").write_text(code, encoding="utf-8")
        flags = ["/Od", "/fsanitize=address", "/Zi"] if args.asan else ["/O2", "/fp:precise"]
        subprocess.run(["cl", "/nologo", "/W3", "/MT", "/std:c11", *flags,
                        "/I" + str(GAME), "/I" + str(GAME.parent / "qcommon"), "/I" + str(ROOT / "src/game"), "/I" + str(ROOT / "src/qcommon"),
                        "target.c", "/link", "/incremental:no"], check=True, cwd=path)
        subprocess.run([path / "target.exe"], check=True, cwd=path)


if __name__ == "__main__":
    main()
