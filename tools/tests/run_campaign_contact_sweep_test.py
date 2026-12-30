"""Check complete actor contact rows and bounds before and after each area query."""
import argparse
from pathlib import Path
import subprocess
import tempfile

ROOT = Path(__file__).resolve().parents[2]
GAME = ROOT / "src/game"
OVERLAY = ROOT / "tools/source-revisions/campaign/src/game"
CHECK = r"""
#define COD1_GSC_TEST_WIP 1
#include "g_local.h"
#include "g_cod1_player_lifetime.h"
#include "g_cod1_actor.h"
#include "g_cod1_contact_world.h"
#include "../qcommon/cod1_exact_bytes_r242.h"
#include <assert.h>
#include <math.h>
#include <stddef.h>
#include <stdio.h>
gentity_t g_entities[MAX_GENTITIES];
level_locals_t level;
vmCvar_t g_gametype,g_debugMove;
static int g_cod1MapEntities=1,cod1PathWorldPhase;
static struct {int sealed;uint64_t revision,epoch;} cod1ContactMap={1,17,15};
#define G_Cod1EntityMapEpoch() 15
#define G_Printf(...) ((void)0)
/* row types */
static unsigned seen;
static unsigned direct;
static int Cod1ContactRow(unsigned slot,unsigned mask,C1NWRow*out,C1CWItem*item,const C1NWRow*expected){
 const gentity_t*e=g_entities+slot;
 ++seen;
 assert(mask==0x840000);
 memset(out,0,sizeof(*out));
 out->active=1;out->ref=cod1ContactWorld.lease.entity;out->ref.slot=slot;
 out->shape=e->r;out->state=e->s;
 if(slot==1){
  out->actor.linked=1;out->actor.lease=cod1ContactWorld.lease;out->kind=4;
  if(expected){
   ++direct;
   int same=!memcmp(out,expected,sizeof(*out));
   memset(out,0xd3,sizeof(*out)); /* the replay caller must read the verified row */
   return same?2:0;
  }
 }else{
  memset(item,0,sizeof(*item));item->selection=slot+123;item->serial=15;
  out->kind=C1CW_IMMEDIATE_ITEM;
 }
 return 1;
}
/* production */
static float number(uint32_t bits){
 float f;
 memcpy(&f,&bits,sizeof(f));return f;
}
int main(void){
 static const uint32_t values[]={
  0,0x80000000u,1,0x80000001u,0x007fffffu,0x807fffffu,0x00800000u,0x80800000u,
  0x421fffffu,0x42200000u,0x42200001u,0xc21fffffu,0xc2200000u,0xc2200001u,
  0x7f7fffffu,0xff7fffffu,0x7f800000u,0xff800000u,0x7fc00000u,0xffc00001u,0x7f800001u,0xff800001u
 };
 C1CWWorld*w=&cod1ContactWorld;
 const int count=sizeof(values)/sizeof(values[0]);
 unsigned cases=0;
 w->busy=1;w->epoch=15;w->revision=17;w->teamMask=0x40000;
 w->lease.entity.slot=1;w->lease.entity.generation=3;w->lease.entity.epoch=15;
 w->lease.kind=COD1_ACTOR_LEASE_ACTOR;w->lease.serial=39;
 g_gametype.integer=GT_SINGLE_PLAYER;level.num_entities=w->count=2;
 for(int k=0;k<3;k++){w->box.mins[k]=-40;w->box.maxs[k]=40;}
 for(int k=0;k<2;k++){
  g_entities[k].s.number=k;g_entities[k].inuse=g_entities[k].r.linked=1;
 }
 for(int axis=0;axis<3;axis++)for(int x=0;x<count;x++)for(int y=0;y<count;y++)
 for(int linked=0;linked<2;linked++)for(int remote=0;remote<2;remote++){
  float lo=number(values[x]),hi=number(values[y]);
  int valid=!linked||(isfinite(lo)&&isfinite(hi)&&lo<=hi);
  int touches=linked&&valid&&!remote&&lo<=40&&hi>=-40;
  entityShared_t*r=&g_entities[0].r;
  memset(r,0,sizeof(*r));r->linked=linked;
  if(remote){r->absmin[(axis+1)%3]=60;r->absmax[(axis+1)%3]=64;}
  r->absmin[axis]=lo;r->absmax[axis]=hi;
  seen=0;
  assert(Cod1ContactSweep(w,1)==valid);
  if(valid){
   assert(w->used==1+touches);
   for(int pass=0;pass<3;pass++)assert(Cod1ContactSweep(w,0));
   assert(seen==4u*(1u+touches));
  }else assert(!seen);
  ++cases;
 }
 memset(&g_entities[0].r,0,sizeof(g_entities[0].r));
 g_entities[0].r.linked=1;
 assert(Cod1ContactSweep(w,1)&&w->used==2);
 direct=0;assert(Cod1ContactSweep(w,0)&&direct==1);
 g_debugMove.integer=2;assert(Cod1ContactSweep(w,0)&&direct==1);g_debugMove.integer=0;
 for(size_t j=0;j<sizeof(w->rows[1]);++j){
  unsigned char*b=(unsigned char*)&w->rows[1];
  b[j]^=1;assert(!Cod1ContactSweep(w,0));b[j]^=1;
 }
 assert(Cod1ContactSweep(w,0));
 for(int item=0;item<2;item++){
  size_t n=item?sizeof(w->items[0]):sizeof(w->rows[0]);
  unsigned char*p=item?(unsigned char*)&w->items[0]:(unsigned char*)&w->rows[0];
  for(size_t j=0;j<n;j++){p[j]^=1;assert(!Cod1ContactSweep(w,0));p[j]^=1;}
 }
 assert(Cod1ContactSweep(w,0));
 g_entities[0].r.linked=0;assert(!Cod1ContactSweep(w,0));
 g_entities[0].r.linked=1;assert(Cod1ContactSweep(w,0));
 ++level.framenum;assert(!Cod1ContactSweep(w,0));
 --level.framenum;w->cancelled=1;assert(!Cod1ContactSweep(w,0));
 printf("PASS %u box cases and all %u row and item bytes\n",cases,(unsigned)(sizeof(C1NWRow)+sizeof(C1CWItem)));
 return 0;
}
"""


def run(world, nav, asan):
    def structure(source, name):
        end = source.index("} " + name + ";") + len(name) + 3
        return source[source.rindex("typedef struct", 0, end):end]

    types = "\n".join((structure(nav, "C1NWRow"),
                       next(s for s in nav.splitlines() if s.startswith("enum { C1NW_TRIGGER=")),
                       structure(world, "C1CWWorld"), "static C1CWWorld cod1ContactWorld;"))
    sweep = world[world.index("static int Cod1ContactWorldSame("):world.index("static int Cod1ContactListed(")]
    source = CHECK.replace("/* row types */", types).replace("/* production */", sweep)
    with tempfile.TemporaryDirectory() as work:
        path = Path(work)
        (path / "sweep.c").write_text(source, encoding="utf-8")
        flags = ["/Od", "/fsanitize=address", "/Zi"] if asan else ["/O2"]
        includes = ["/I" + str(p) for p in (OVERLAY, GAME, OVERLAY / "cod1_gsc", GAME / "cod1_gsc")]
        subprocess.run(["cl", "/nologo", "/W2", "/MT", "/std:c11", "/fp:precise",
                        *flags, *includes, "sweep.c", "/link", "/incremental:no"], check=True, cwd=path)
        subprocess.run([path / "sweep.exe"], check=True, cwd=path)


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--asan", action="store_true")
    args = parser.parse_args()
    run((GAME / "g_cod1_contact_world.inc").read_text(encoding="utf-8"),
        (OVERLAY / "g_cod1_navigation_world.inc").read_text(encoding="utf-8"), args.asan)
