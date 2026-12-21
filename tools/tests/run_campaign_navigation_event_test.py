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
#include "bg_cod1_grenade_terminal.h"
level_locals_t level;
typedef struct {uint64_t epoch;uint32_t slot,generation;} GscEntityRef;
static GscEntityRef registered;
static int G_Cod1NativeGrenadeFrameRef(const gentity_t*e,GscEntityRef*out){
 if(!registered.epoch||e->s.eType!=ET_MISSILE)return 0;
 *out=registered;return 1;
}
/* event predicate */
static int classify(gentity_t *e){
 struct { int kind;GscEntityRef ref; } v={0};
 v.ref=(GscEntityRef){9,543,12};
 /* classify event */
 return v.kind;
}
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
  if(!Cod1NavigationEvent(&v)){assert(!classify(&v));continue;}
  assert(classify(&v)==C1NW_EVENT&&classify(&v)!=C1CW_IMMEDIATE_ITEM);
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
 {
  int invalid=0;
  memset(&v,0,sizeof(v));
  v.s.eType=ET_MISSILE;v.s.number=543;v.classname="grenade";v.clipmask=0x0280e091;
  assert(!classify(&v));
  registered=(GscEntityRef){9,543,12};
  assert(classify(&v)==C1NW_GRENADE);
  v.r.linked=qtrue;assert(classify(&v)==C1NW_GRENADE);
  assert(C1NW_GRENADE!=C1NW_EVENT&&C1NW_GRENADE!=C1CW_IMMEDIATE_ITEM);
  registered.generation++;assert(!classify(&v));registered.generation--;
  registered.epoch++;assert(!classify(&v));registered.epoch--;
  registered.slot++;assert(!classify(&v));registered.slot--;
#define BAD(field,value) do{e=v;e.field=value;assert(!classify(&e));invalid++;}while(0)
  BAD(s.eType,ET_GENERAL);BAD(s.number,544);
  BAD(freeAfterEvent,qtrue);BAD(unlinkAfterEvent,qtrue);BAD(touch,reject);
  BAD(classname,NULL);BAD(classname,"rocket");BAD(use,rejectUse);
  BAD(client,(gclient_t*)&v);BAD(takedamage,qtrue);BAD(r.bmodel,qtrue);
  BAD(r.contents,CONTENTS_BODY);BAD(r.contents,CONTENTS_SOLID);BAD(r.contents,CONTENTS_TRIGGER);
#undef BAD
  assert(invalid==14);
  puts("PASS registered flight before/after link and 18 shape or ownership refusals");
 }
 {
  cod1GrenadeTerminalEvent_t event={0};
  memset(&v,0,sizeof(v));v.s.eType=ET_GENERAL;v.s.number=543;
  v.classname="grenade";v.freeAfterEvent=v.r.linked=qtrue;v.eventTime=v.r.eventTime=1000;
  event.normal=4;event.direction=7;event.material=21;
  for(int seq=1;seq<=3*MAX_EVENTS;seq++)for(int k=0;k<4;k++){
   int last=(seq-1)&(MAX_EVENTS-1);
   event.effect=v.cod1ExplosionType=k;assert(CGT_PackTerminal(&v.s,&event));
   v.s.eventSequence=seq;v.s.events[last]=EV_COD1_GRENADE_TERMINAL;
   v.s.eventParms[last]=event.normal;v.s.eventParm=-1;
   assert(classify(&v)==C1NW_EVENT&&v.s.eventParm==-1);
#define EXCLUDE(field,value) do{e=v;e.field=value;assert(!classify(&e));}while(0)
   EXCLUDE(s.eventSequence,0);EXCLUDE(s.events[last],EV_FIRE_WEAPON);
   EXCLUDE(s.eventParms[last],NUMVERTEXNORMALS);EXCLUDE(s.frame,-1);
   EXCLUDE(cod1ExplosionType,k^1);EXCLUDE(s.time2,0);EXCLUDE(nextthink,1);
   EXCLUDE(freeAfterEvent,qfalse);EXCLUDE(unlinkAfterEvent,qtrue);
   EXCLUDE(classname,"tempEntity");EXCLUDE(r.contents,CONTENTS_BODY);
   EXCLUDE(takedamage,qtrue);EXCLUDE(r.eventTime,1001);EXCLUDE(r.linked,qfalse);
#undef EXCLUDE
  }
  printf("PASS %d terminal events and %d rejections\n",12*MAX_EVENTS,168*MAX_EVENTS);
 }
 printf("PASS %d event types, %d invalid shapes or lifetimes\n",EV_MAX_EVENTS-1,count);
 return 0;
}
"""


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--asan", action="store_true")
    args = parser.parse_args()
    world = (GAME / "g_cod1_navigation_world.inc").read_text(encoding="utf-8")
    a = world.index("enum { C1NW_TRIGGER")
    code = CHECK.replace("/* event predicate */", world[a:world.index("\n}", a) + 2])
    a = world.index("static int Cod1NavigationGrenade(")
    code = code.replace("static int classify(", world[a:world.index("\n}", a) + 2] + "\nstatic int classify(")
    start = world.index("if(Cod1NavigationEvent(e))")
    code = code.replace("/* classify event */", world[start:world.index("v.kind=C1NW_GRENADE;", start) +
                        len("v.kind=C1NW_GRENADE;")])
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
