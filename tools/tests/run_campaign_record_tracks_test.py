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
enum { C1GA_COUNT=12, MAIN=2, FACE=5, OTHER=6, GROUP=3, EYES=4 };
typedef struct {unsigned token,clientType,descendant;int cursor;} Flag;
typedef struct {struct {uint64_t epoch;} entity;} Lease;
typedef struct {
 uint64_t serial,generation[C1GA_COUNT],pending[C1GA_COUNT];
 unsigned nameCount,pendingTick[C1GA_COUNT];
 Flag flags[C1GA_COUNT];
} Notes;
typedef struct {float goalWeight,rate;} Node;
typedef struct {Notes*notify;char (*names)[64];Node*nodes;Lease lease;} C1GARecord;
typedef struct {uint64_t generation,registrationGeneration;Node server;Flag flag;unsigned ordinal;} c1XAnimRow_t;
typedef struct {c1XAnimRow_t leaf,*rows;unsigned high,capacity,count;} c1XAnimTree_t;
static c1XAnimRow_t rows[4];
static c1XAnimTree_t live;
static const c1XAnimTree_t*ActorMapTreeForLease(const Lease*l){return l->entity.epoch==13?&live:NULL;}
static const c1XAnimRow_t*C1XAnimGet(const c1XAnimTree_t*t,unsigned n){
 if(!t)return NULL;
 if(n==MAIN)return &t->leaf;
 return t->rows&&n==t->rows[1].ordinal?t->rows+1:NULL;
}
static struct {unsigned children,parent;} cod1GenericDefinitions[C1GA_COUNT];
static struct {char name[32];} cod1GenericNames[C1GA_COUNT];
static struct {const int*byOrdinal[C1GA_COUNT];} mapClips;
typedef struct {unsigned frames,notes,frequencyBits,flags;} C1MapClipRead;
static int ActorMapClipRead(unsigned n,uint64_t epoch,C1MapClipRead*item){
 if(epoch!=13||!mapClips.byOrdinal[n])return 0;
 *item=(C1MapClipRead){51,4,30,n==OTHER};return 1;
}
static void face_tree(C1GARecord*r,unsigned n){
 r->lease.entity.epoch=13;
 memset(rows,0,sizeof(rows));memset(&live,0,sizeof(live));
 live.rows=rows;live.high=1;live.capacity=3;live.count=C1GA_COUNT;
 rows[1].ordinal=n;rows[1].generation=8;
 rows[1].registrationGeneration=r->notify->generation[n];
 rows[1].flag=r->notify->flags[n];
 rows[1].server=r->nodes[n];
 cod1GenericDefinitions[n].parent=n==OTHER?EYES:GROUP;
 cod1GenericDefinitions[EYES].parent=GROUP;cod1GenericDefinitions[EYES].children=1;
 strcpy(cod1GenericNames[EYES].name,"eyes_straight");
 strcpy(cod1GenericNames[GROUP].name,"facial");
}
static const char*ActorGenericName(const C1GARecord*r,unsigned n){return r->names[n];}
@ACTUAL@
static void before_body(void){
 int resource=1;
 for(unsigned slot=FACE;slot<=OTHER;slot++)for(uint64_t id=1;id<=64;id++){
  Notes v={0};char names[C1GA_COUNT][64]={{0}};Node nodes[C1GA_COUNT]={{0}};
  C1GARecord r={&v,names,nodes};c1XAnimRow_t*p=rows+1;
  uint64_t reg=(id<<32)+slot;
  assert(ActorMapBeforeBody(&r)&&!ActorMapBeforeBody(NULL));
  v.serial=reg;assert(!ActorMapBeforeBody(&r));
  v.nameCount=1;v.generation[slot]=reg;v.flags[slot].token=slot+1;
  strcpy(names[slot],"animscript faceanim");mapClips.byOrdinal[slot]=&resource;
  nodes[slot].goalWeight=nodes[slot].rate=1;face_tree(&r,slot);
  assert(ActorMapBeforeBody(&r));
#define WRONG(field) do{ ++field;assert(!ActorMapBeforeBody(&r));--field; }while(0)
  WRONG(v.generation[slot]);WRONG(v.pending[slot]);WRONG(v.pendingTick[slot]);
  WRONG(v.flags[slot].token);WRONG(v.nameCount);WRONG(r.lease.entity.epoch);
  WRONG(cod1GenericDefinitions[slot].children);WRONG(p->registrationGeneration);
  WRONG(p->flag.token);WRONG(p->server.rate);WRONG(nodes[slot].goalWeight);
  v.serial--;assert(!ActorMapBeforeBody(&r));v.serial++;
  p->generation=0;assert(!ActorMapBeforeBody(&r));p->generation=id;
  mapClips.byOrdinal[slot]=NULL;assert(!ActorMapBeforeBody(&r));mapClips.byOrdinal[slot]=&resource;
  memset(names[slot],'x',64);assert(!ActorMapBeforeBody(&r));
  strcpy(names[slot],"animdone");assert(!ActorMapBeforeBody(&r));
  strcpy(names[slot],"animscript faceanim");
  strcpy(cod1GenericNames[GROUP].name,"other");assert(!ActorMapBeforeBody(&r));
  strcpy(cod1GenericNames[GROUP].name,"facial");
  rows[2]=rows[1];live.high=2;assert(!ActorMapBeforeBody(&r));live.high=1;
  assert(ActorMapBeforeBody(&r));
  v.generation[MAIN]=++v.serial;v.flags[MAIN].token=MAIN+1;v.nameCount++;
  strcpy(names[MAIN],"single anim");
  assert(!ActorMapBeforeBody(&r)&&ActorMapRecordTracks(&r,MAIN,reg+1,1));
  names[MAIN][0]=0;v.flags[MAIN].token=0;v.generation[MAIN]=0;v.nameCount--;
  assert(ActorMapRecordTracks(&r,MAIN,reg+1,0)&&v.generation[slot]==reg);
  mapClips.byOrdinal[slot]=NULL;
#undef WRONG
 }
 puts("PASS 128 earlier dialogue faces, independent named body registration and finish");
}
int main(void){
 before_body();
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
   strcpy(names[slot],"animscript faceanim");mapClips.byOrdinal[slot]=&node;face_tree(&r,slot);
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
   row->flag=v.flags[MAIN];row->flag.cursor=v.flags[MAIN].cursor=-1;
   row->registrationGeneration=0;nodes[MAIN].goalWeight=row->server.goalWeight=1;
#define DISARM ActorMapDisarmedLeaf(&r,&tree,MAIN,73,serial)
   assert(DISARM==!playing);
   assert(!ActorMapDisarmedLeaf(&r,NULL,MAIN,73,serial));
   assert(!ActorMapDisarmedLeaf(&r,&tree,MAIN,74,serial));
   assert(!ActorMapDisarmedLeaf(&r,&tree,MAIN,73,serial+2));
   row->registrationGeneration=serial;assert(!DISARM);row->registrationGeneration=0;
   row->flag.cursor=v.flags[MAIN].cursor=0;assert(!DISARM);
   row->flag.cursor=v.flags[MAIN].cursor=-1;
   row->flag.descendant=v.flags[MAIN].descendant=1;assert(!DISARM);
   row->flag.descendant=v.flags[MAIN].descendant=0;
   row->server.rate=nodes[MAIN].rate=0;assert(!DISARM);
   row->server.rate=nodes[MAIN].rate=1;
   nodes[MAIN].goalWeight=0;assert(!DISARM);
   row->server.goalWeight=0;assert(!DISARM);
   v.flags[MAIN].cursor=0;
#undef DISARM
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
   mapClips.byOrdinal[slot]=NULL;EXPECT(0);mapClips.byOrdinal[slot]=&node;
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
        start = re.search(r"^static (?:void|int) " + name + r"\([^;]*\)\s*\{", text, re.M).start()
        return text[start:text.index("\n}", start) + 2]

    update = (HOST / "g_cod1_actor_map_update.inc").read_text(encoding="utf-8")
    queued = (HOST / "g_cod1_actor_map_queued.inc").read_text(encoding="utf-8")
    route = (HOST / "g_cod1_actor_map_route.inc").read_text(encoding="utf-8")
    actual = [function(route, "ActorMapFacialGroup"), function(route, "ActorMapFacialLeaf"),
              function(update, "ActorMapFaceRegistration"), function(update, "ActorMapFaceTrack"), function(update, "ActorMapBeforeBody"),
              function(update, "ActorMapRecordTracks"), function(update, "ActorMapRegisteredLeaf"),
              function(queued, "ActorMapDisarmedLeaf")]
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
