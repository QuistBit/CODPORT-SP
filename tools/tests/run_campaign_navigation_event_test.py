"""Exercise the lifetime and collision checks for free-standing snapshot events on Windows x86."""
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
#include "g_local.h"
level_locals_t level;
/* event predicate */
static void reject(gentity_t *self,gentity_t *other,trace_t *trace){}
static void rejectUse(gentity_t *self,gentity_t *other,gentity_t *activator){}
int main(void){
 int count=0;
 gentity_t v={0},e;
 level.time=1100;
 v.s.eType=ET_EVENTS+EV_FIRE_WEAPON;
 v.freeAfterEvent=v.r.linked=qtrue;v.classname="tempEntity";
 v.eventTime=v.r.eventTime=1000;
 for(int k=-1;k<=EV_MAX_EVENTS+1;k++){
  v.s.eType=ET_EVENTS+k;
  assert(Cod1NavigationEvent(&v)==(k>0&&k<EV_MAX_EVENTS));
  if(!Cod1NavigationEvent(&v))continue;
#define REJECT(field,value) do{e=v;e.field=value;assert(!Cod1NavigationEvent(&e));count++;}while(0)
  REJECT(freeAfterEvent,qfalse);REJECT(unlinkAfterEvent,qtrue);
  e=v;e.eventTime=e.r.eventTime=1101;assert(!Cod1NavigationEvent(&e));count++;
  e=v;e.eventTime=e.r.eventTime=0;assert(!Cod1NavigationEvent(&e));count++;
  REJECT(r.eventTime,999);
  REJECT(r.linked,qfalse);REJECT(r.contents,CONTENTS_TRIGGER);REJECT(r.contents,CONTENTS_SOLID);
  REJECT(r.contents,CONTENTS_BODY);REJECT(r.bmodel,qtrue);REJECT(takedamage,qtrue);
  REJECT(classname,NULL);REJECT(classname,"script_model");REJECT(touch,reject);
  REJECT(client,(gclient_t*)&v);REJECT(use,rejectUse);
#undef REJECT
 }
 assert(count==16*(EV_MAX_EVENTS-1));
 printf("PASS %d event types, %d invalid shapes or lifetimes\n",EV_MAX_EVENTS-1,count);
 return 0;
}
"""


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--asan", action="store_true")
    args = parser.parse_args()
    world = (GAME / "g_cod1_navigation_world.inc").read_text(encoding="utf-8")
    a = world.index("static int Cod1NavigationEvent(")
    code = CHECK.replace("/* event predicate */", world[a:world.index("\n}", a) + 2])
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
