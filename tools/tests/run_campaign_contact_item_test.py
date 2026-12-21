"""Exercise authored health and weapon ownership during a masked Actor contact."""
import argparse
from pathlib import Path
import subprocess
import tempfile

ROOT = Path(__file__).resolve().parents[2]
HOST = ROOT / "src/game/gsc_host"
FIXTURE = r"""
/* Keep the query and callback boundaries from the actual contact sweep. */
#include <assert.h>
#include <stdint.h>
#include <stdio.h>
#include <string.h>
enum { ET_ITEM=2, C1CW_IMMEDIATE_ITEM=14, MAX_GENTITIES=32,
 CONTENTS_TRIGGER=0x40000000, CONTENTS_ITEM=0x100 };
typedef struct {uint64_t epoch;unsigned slot,generation;} GscEntityRef;
typedef struct {int number,eType;} State;
typedef struct {int linked,contents;} Shared;
typedef struct {Shared r;State s;int inuse,cod1DroppedAmmo;const int*item;const char*classname;} gentity_t;
typedef struct {unsigned kind,birth,nativeContents;int present;GscEntityRef entity;} C1PathEntityRecord;
typedef struct {int present;} C1CWItem;
typedef struct {int active,kind;GscEntityRef ref;unsigned flags,nativeContents;Shared shape;State state;} C1NWRow;
typedef struct {int used,count;C1NWRow rows[MAX_GENTITIES];} C1CWWorld;
static gentity_t g_entities[MAX_GENTITIES];
static C1PathEntityRecord cod1PathEntities[MAX_GENTITIES];
static int ok,reads,other;
static int G_Cod1EntityCapture(gentity_t*e,GscEntityRef*r){r->epoch=49;r->generation=3;r->slot=e->s.number;return 1;}
static int G_Cod1PathEntityRead(const GscEntityRef*r,unsigned*f){reads++;*f=32;return ok;}
static int G_Cod1ContactDropRead(const GscEntityRef*r,C1CWItem*i){other++;return 0;}
static int G_Cod1ContactItemRead(const GscEntityRef*r,C1CWItem*i){other++;return 0;}
static int Cod1PathProjectionRecord(const GscEntityRef*r){return 0;}
static int Cod1NavigationWorldRow(unsigned s,unsigned m,C1NWRow*v){return 0;}
@ACTUAL@
int main(void){
 int count=0,kind,team,mask;
 const unsigned native=0x407c0108u;
 int item=1,slot=3,dup[2]={3,3};
 C1PathEntityRecord*p=cod1PathEntities+slot;
 gentity_t*e=g_entities+slot;
 C1CWWorld w={0};
 C1NWRow*v=w.rows;
 C1CWItem aux;
 w.used=1;w.count=8;
 assert(Cod1ContactPickup(14)&&!Cod1ContactPickup(15)&&!Cod1ContactPickup(25));
 for(kind=8;kind<=9;kind++)for(team=1;team<=4;team++)for(mask=0;mask<128;mask++){
  unsigned channel=team==4?0:0x40000u<<(team-1);
  e->s.number=slot;e->s.eType=(mask&1)?3:ET_ITEM;
  e->r.linked=e->inuse=1;e->r.contents=CONTENTS_TRIGGER|((mask&2)?0:CONTENTS_ITEM);
  e->item=(mask&4)?NULL:&item;
  p->nativeContents=native^(unsigned)((mask&8)!=0);
  p->kind=kind;p->birth=(mask&16)?2:3;p->present=1;
  G_Cod1EntityCapture(e,&p->entity);if(mask&32)p->entity.generation++;
  ok=!(mask&64);other=reads=0;
  assert(Cod1ContactRow(slot,channel|0x800000u,v,&aux)==!mask);
  if(!mask){
   assert(reads==1&&!other&&v->flags==32&&v->nativeContents==native);
   assert(v->kind==20+kind&&Cod1ContactPickup(v->kind)&&v->state.eType==ET_ITEM);
   assert(Cod1ContactListed(&w,1,&slot,0)&&!Cod1ContactListed(&w,0,&slot,0));
   assert(!Cod1ContactListed(&w,2,dup,0));
   if(channel){
    assert(native&channel);
    assert(Cod1ContactListed(&w,0,&slot,channel)&&!Cod1ContactListed(&w,1,&slot,channel));
   }
   assert(Cod1ContactListed(&w,0,&slot,0x800000));
  }
  ++count;
 }
 printf("PASS %d registered item checks, four teams and physical area lists\n",count);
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

    update = (HOST.parent / "g_cod1_contact_world.inc").read_text(encoding="utf-8")
    actual = [function(update, name) for name in ("Cod1ContactPickup", "Cod1ContactRow", "Cod1ContactListed")]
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
