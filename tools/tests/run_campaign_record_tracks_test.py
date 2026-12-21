"""Check the real scripted record and concurrent face registration guard."""
import argparse
from pathlib import Path
import subprocess
import tempfile

ROOT = Path(__file__).resolve().parents[2]
HOST = ROOT / "src/game/gsc_host"
FIXTURE = r"""
#include <assert.h>
#include <stdint.h>
#include <stdio.h>
#include <string.h>
enum { C1GA_COUNT=12, C1AFU14_NODES=4, MAIN=2, FACE=5, OTHER=6 };
typedef struct {
 uint64_t serial,generation[C1GA_COUNT],pending[C1GA_COUNT];
 unsigned nameCount,pendingTick[C1GA_COUNT];
 struct {unsigned token;} flags[C1GA_COUNT];
} Notes;
typedef struct {float goalWeight,rate;} Node;
typedef struct {Notes*notify;char (*names)[64];Node*nodes;} C1GARecord;
typedef struct {uint64_t generation,registrationGeneration;Node server;struct {unsigned token;} flag;} c1XAnimRow_t;
typedef struct {c1XAnimRow_t leaf;} c1XAnimTree_t;
static const c1XAnimRow_t*C1XAnimGet(const c1XAnimTree_t*t,unsigned n){return t&&n==MAIN?&t->leaf:NULL;}
static struct {unsigned children;} cod1GenericDefinitions[C1GA_COUNT];
static struct {unsigned ordinal;int leaf;} c1afu14Definitions[]={{2,1},{4,-1},{5,44},{6,45}};
static struct {const int*byOrdinal[C1GA_COUNT];} cod1FaceResources;
static const char*ActorGenericName(const C1GARecord*r,unsigned n){return r->names[n];}
@ACTUAL@
int main(void){
 int node=1,playing,withFace,earlier,checks=0;
 uint64_t serial;
 for(playing=0;playing<2;playing++)for(withFace=0;withFace<2;withFace++)
 for(earlier=0;earlier<2;earlier++)for(serial=2;serial<66;serial++){
  Notes v={0};char names[C1GA_COUNT][64]={{0}};
  unsigned slot=serial%2?FACE:OTHER;
  Node nodes[C1GA_COUNT]={{0}};
  C1GARecord r={&v,names,nodes};
  v.serial=serial+1;v.nameCount=playing+withFace;
  if(playing){
   v.generation[MAIN]=serial;v.flags[MAIN].token=MAIN+1;strcpy(names[MAIN],"animdone");
  }
  if(withFace){
   v.generation[slot]=earlier?serial-1:serial+1;v.flags[slot].token=slot+1;
   strcpy(names[slot],"animscript faceanim");cod1FaceResources.byOrdinal[slot]=&node;
  }
#define EXPECT(value) do{assert(ActorMapRecordTracks(&r,MAIN,serial,playing)==(value));checks++;}while(0)
#define BAD(field,value) do{Notes saved=v;v.field=(value);EXPECT(0);v=saved;}while(0)
  EXPECT(1);
  {
   c1XAnimTree_t tree={0};c1XAnimRow_t*row=&tree.leaf;
   row->generation=73;row->registrationGeneration=serial;row->flag.token=MAIN+1;
   row->server.goalWeight=1;row->server.rate=1;nodes[MAIN]=row->server;
#define TRACK ActorMapRegisteredLeaf(&r,&tree,MAIN,73,serial)
   assert(TRACK==playing);
   assert(!ActorMapRegisteredLeaf(&r,NULL,MAIN,73,serial));
   assert(!ActorMapRegisteredLeaf(&r,&tree,MAIN,74,serial));
   assert(!ActorMapRegisteredLeaf(&r,&tree,MAIN,73,serial+1));
   row->registrationGeneration++;assert(!TRACK);row->registrationGeneration--;
   row->flag.token=0;assert(!TRACK);row->flag.token=MAIN+1;
   row->server.rate=0;assert(!TRACK);row->server.rate=1;
   nodes[MAIN].goalWeight=row->server.goalWeight=0;assert(!TRACK);
#undef TRACK
  }
  assert(!ActorMapRecordTracks(&r,MAIN,serial,!playing));
  assert(!ActorMapRecordTracks(&r,MAIN,0,playing));
  assert(!ActorMapRecordTracks(&r,C1GA_COUNT,serial,playing));
  BAD(serial,serial-1);BAD(generation[MAIN],serial+1);BAD(flags[MAIN].token,99);
  BAD(pending[MAIN],1);BAD(pendingTick[MAIN],100);BAD(nameCount,playing+2);
  if(withFace){
   BAD(generation[slot],0);BAD(generation[slot],serial);BAD(generation[slot],serial+2);
   BAD(flags[slot].token,MAIN+1);BAD(pending[slot],1);BAD(pendingTick[slot],100);
   cod1GenericDefinitions[slot].children=1;EXPECT(0);cod1GenericDefinitions[slot].children=0;
   cod1FaceResources.byOrdinal[slot]=NULL;EXPECT(0);cod1FaceResources.byOrdinal[slot]=&node;
   strcpy(names[slot],"animdone");EXPECT(0);memset(names[slot],'x',64);EXPECT(0);
   memset(names[slot],0,64);v.flags[slot].token=0;v.generation[slot]=0;v.nameCount--;
   EXPECT(1);
  }
  if(playing){
   v.generation[MAIN]=0;v.flags[MAIN].token=0;names[MAIN][0]=0;v.nameCount--;
   assert(ActorMapRecordTracks(&r,MAIN,serial,0));
   assert(!ActorMapRecordTracks(&r,MAIN,serial,1));
  }
 }
 printf("PASS %d script and face checks, 512 registered leaf cases\n",checks);
 return 0;
}
"""

def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--asan", action="store_true")
    args = parser.parse_args()
    flags = ["/Od", "/Zi", "/fsanitize=address"] if args.asan else ["/O2"]
    def function(text, name):
        import re
        start = re.search(r"^static (?:void|int) " + name + r"\([^;\n]*\)\s*\{", text, re.M).start()
        return text[start:text.index("\n}", start) + 2]

    update = (HOST / "g_cod1_actor_map_update.inc").read_text(encoding="utf-8")
    actual = [function(update, "ActorMapRecordTracks"), function(update, "ActorMapRegisteredLeaf")]
    code = FIXTURE.replace("@ACTUAL@", "\n".join(actual))
    with tempfile.TemporaryDirectory() as temp:
        path = Path(temp)
        (path / "work.c").write_text(code, encoding="utf-8")
        subprocess.run(["cl", "/nologo", "/std:c11", "/MT", "/W2", "/fp:precise",
                        "/I" + str(ROOT / "tools/source-revisions/campaign/src/game"),
                        "/I" + str(ROOT / "src/game"), *flags, "work.c",
                        "/link", "/incremental:no"], cwd=path, check=True)
        subprocess.run([path / "work.exe"], cwd=path, check=True)


if __name__ == "__main__":
    main()
