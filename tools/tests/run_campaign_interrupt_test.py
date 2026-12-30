"""Exercise ordinary combat interruptions and the retained movement path."""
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
#include "bg_cod1_path_follow.h"
/* interrupt helpers */
int main(void){
 int n=0,r=0;
 unsigned char path[C1PF_BYTES],orig[C1PF_BYTES],saved[C1PF_BYTES];
 for(int enemy=0;enemy<2;enemy++)for(int top=0;top<=5;top++)
 for(int count=0;count<=32;count++)for(int hit=0;hit<2;hit++)
 for(int timeout=999;timeout<=1001;timeout++)for(int left=0;left<=10;left++)
 for(int last=999;last<=1001;last++){
  int action=ActorInterruptAction(enemy,top,count,hit,1000,timeout,left,last);
  if(!enemy||top)assert(action==C1CI_SKIP);
  else if(!count&&(hit||timeout>1000))assert(action==C1CI_CLEAR);
  else if(!left&&last>1000)assert(action==C1CI_SKIP);
  else assert(action==C1CI_ATTEMPT);
  ++n;
 }
 for(int total=-1;total<=33;total++)for(int count=-1;count<=33;count++)
 for(int remain=0;remain<=1;remain++){
  memset(path,0xCC,sizeof(path));memset(saved,0x71,sizeof(saved));
  C1PFSetShort(saved,0x382,total);C1PFSetShort(saved,0x380,count);
  C1PFSetShort(path,0x380,remain);
  memcpy(orig,path,sizeof(orig));
  const int valid=total>=0&&total<=32&&count>=0&&count<=total;
  assert(ActorInterruptRestore(path,saved)==valid);
  for(unsigned j=0;j<C1PF_BYTES;j++){
   int restore=valid&&!remain&&((int)j<total*28||j>=0x380);
   assert(path[j]==(restore?saved[j]:orig[j]));
  }
  ++r;
 }
 printf("PASS interrupt decisions=%d path restores and rejections=%d\n",n,r);
 return 0;
}
"""


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--asan", action="store_true")
    args = parser.parse_args()
    source = (ROOT / "src/game/gsc_host/g_cod1_actor_map_route.inc").read_text(encoding="utf-8")
    index = source.index("enum { C1CI_SKIP")
    code = CHECK.replace("/* interrupt helpers */", source[index:source.index("/* Only a failed cover", index)])
    with tempfile.TemporaryDirectory() as work:
        path = Path(work)
        (path / "target.c").write_text(code, encoding="utf-8")
        flags = ["/Od", "/fsanitize=address", "/Zi"] if args.asan else ["/O2", "/fp:precise"]
        subprocess.run(["cl", "/nologo", "/W3", "/MT", "/std:c11", *flags,
                        "/I" + str(GAME), "/I" + str(ROOT / "src/game"), "/I" + str(ROOT / "src/qcommon"),
                        "target.c", "/link", "/incremental:no"], check=True, cwd=path)
        subprocess.run([path / "target.exe"], check=True, cwd=path)


if __name__ == "__main__":
    main()
