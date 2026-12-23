"""Check the read-only, path-bound sight owner and every callback boundary."""
import argparse
from pathlib import Path
import subprocess
import tempfile

ROOT = Path(__file__).resolve().parents[2]
HOST = ROOT / "src/game/gsc_host"
CHECK = r"""
#include <assert.h>
#include <stdio.h>
typedef struct {int interrupt,cover,firstInit,returned;} Path;
typedef struct {int owner;Path*path;} C1MapPerception;
typedef struct {struct {int open;} clock;int prior;} Pair;
typedef struct {
 int checking,cancelled,initial,observer;
 C1MapPerception*update;
 Pair*pair;
} C1ActorSight;
static C1ActorSight*cod1Sight;
static int cod1SpawnControllerScope;
static int ready,moving,snapshot,scans,reads,providers,behavior;
static int ActorSightCurrent(void*);
static int provider(void){
 ++providers;
 if(behavior==1)return 0;
 if(behavior==2)++moving;
 if(behavior==3)assert(!ActorSightCurrent(cod1Sight));
 return 1;
}
static int ActorTargetScanCurrent(int init,int*observer){return init&&observer&&provider();}
static int ActorSpawnControllerCurrent(int*scope){return scope&&provider();}
static int ActorControllerCurrent(int owner){return owner&&provider();}
static int ActorMapPerceptionSame(const C1MapPerception*p){
 ++scans;return (p->path?!p->owner:!!p->owner)&&ready;
}
static int ActorSightSame(const C1ActorSight*o){
 ++reads;
 return !o->cancelled&&ready&&moving==snapshot&&
  (o->initial?!o->update:!o->update||ActorMapPerceptionSame(o->update));
}
/* production */
int main(void){
 int count=0,controller=0;
 for(unsigned mask=0;mask<128;mask++)for(unsigned source=0;source<6;source++)
 for(int mutate=0;mutate<6;mutate++){
  Path path={mask&1,mask&2,mask&4,mask&8};
  Pair pair={{mask&16},mask&32};
  C1MapPerception p={source==1||source==5,source==1?NULL:&path};
  C1ActorSight o={0};
  int callback=source==1||source==2||source==3;
  o.initial=source==2||source==4;
  o.update=source==2||source==3?NULL:&p;
  o.pair=(mask&64)?&pair:NULL;cod1Sight=&o;
  behavior=mutate;ready=mutate!=4;moving=mutate==5;snapshot=0;reads=scans=providers=0;
  {int expected=source<=3&&ready&&!moving&&(!callback||!mutate);
   assert(ActorSightCurrent(&o)==expected);}
  assert(!o.checking);
  assert(providers==(source<=3&&mutate<4&&callback));
  if(!source&&mutate<4){
   assert(reads==2&&scans==3);
  }
  if(source==1&&mutate<4){
   assert(reads==(mutate==1?1:2)&&scans==(mutate?1:2));
   ++controller;
  }
  ++moving;
  assert(!ActorSightCurrent(&o)&&!o.checking);
  o.checking=1;assert(!ActorSightCurrent(&o)&&o.cancelled);o.checking=0;
  cod1Sight=NULL;assert(!ActorSightCurrent(&o)&&!ActorSightCurrent(NULL));++count;
 }
 printf("PASS %d path and provider cases, %d controller calls, post-callback mutations and reentry\n",count,controller);
 return 0;
}
"""


def function(text, name):
    start = text.index("static int " + name + "(")
    return text[start:text.index("\n}", start) + 2]


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--asan", action="store_true")
    args = parser.parse_args()
    sight = (HOST / "g_cod1_actor_spawn_sight.inc").read_text(encoding="utf-8")
    sense = (HOST / "g_cod1_actor_map_perception.inc").read_text(encoding="utf-8")
    assert "ActorMapPerceptionSame(o->update)" in function(sight, "ActorSightSame")
    code = function(sense, "ActorMapPerceptionCurrent") + "\n" + function(sight, "ActorSightCurrent")
    with tempfile.TemporaryDirectory() as work:
        path = Path(work)
        (path / "owner.c").write_text(CHECK.replace("/* production */", code), encoding="utf-8")
        flags = ["/Od", "/fsanitize=address", "/Zi"] if args.asan else ["/O2"]
        subprocess.run(["cl", "/nologo", "/W3", "/MT", "/std:c11", *flags,
                        "owner.c", "/link", "/incremental:no"], check=True, cwd=path)
        subprocess.run([path / "owner.exe"], check=True, cwd=path)


if __name__ == "__main__":
    main()
