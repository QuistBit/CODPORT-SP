"""Bind a real inventory replacement and validate it across actor queries."""
import argparse
from pathlib import Path
import subprocess
import tempfile

ROOT = Path(__file__).resolve().parents[2]
HOST = ROOT / "tools/source-revisions/campaign/src/game/gsc_host"
FIXTURE = r"""
#include <assert.h>
#include <limits.h>
#include <stdint.h>
#include <stdio.h>
#include <string.h>
enum {MAX_CLIENTS=2,MAX_GENTITIES=32,ENTITYNUM_MAX_NORMAL=30,MAX_ITEMS=4,MAX_MODELS=8,
 ET_ITEM=2,IT_WEAPON=1,CONTENTS_TRIGGER=1,CONTENTS_ITEM=2,TR_STATIONARY=0,
 FL_DROPPED_ITEM=4,FL_NODRAW=8,EF_NODRAW=16};
typedef struct {uint64_t epoch;unsigned slot,generation;} GscEntityRef;
typedef struct {int unused;} cod1ActorLease_t;
#include "g_cod1_contact_world.h"
typedef struct {int giType,giTag;const char*classname;} gitem_t;
typedef struct {unsigned hash;} cwDef_t;
typedef struct {
 struct {int modelindex,eFlags,eType;struct {int trType;} pos;} s;
 struct {int bmodel,linked,contents;} r;
 int flags,client,use,cod1DroppedAmmo,cod1DropClip,cod1DropReserve,cod1DropOwner,cod1DropOwnerUntil,nextthink;
 gitem_t*item;const char*classname;
 void (*think)(void),(*touch)(void);
} gentity_t;
typedef struct {
 GscEntityRef ref;
 int touching,itemIndex,modelSlot,cwIndex,wp,clip,reserve;
 unsigned definitionHash;
 struct {uint64_t scene;int serverId;char name[128];} model;
} C1DroppedRow;
static struct {int time;} level;
static struct {int busy;} cod1DropCall;
static struct {int active;} cod1DropPickup;
static struct {uint64_t key,serial,epoch;C1DroppedRow rows[32];GscEntityRef queue[32];} cod1Drops;
static gentity_t g_entities[32];
static gitem_t bg_itemlist[MAX_ITEMS];
static int bg_numItems=MAX_ITEMS;
static cwDef_t def={633};
static const cwDef_t*CW_WeaponDef(int id){return id==36?&def:NULL;}
static int DropMap(void){return !!cod1Drops.key;}
static int DropBody(const C1DroppedRow*x){return 0;}
static void Touch_Item_Auto(void){}
static void G_FreeEntity(void){}
static int DropBuffers(const void*i,size_t a,void*out,size_t b,char*s,size_t n){return i!=out;}
static unsigned generation=11;
static int LiveItemRefEqual(const GscEntityRef*a,const GscEntityRef*b){return !memcmp(a,b,sizeof(*b));}
static int G_Cod1EntityCapture(gentity_t*e,GscEntityRef*r){
 r->epoch=7;r->slot=(unsigned)(e-g_entities);r->generation=generation;return 1;
}
static int G_Cod1EntitySameAllocation(const GscEntityRef*r){return r->epoch==7&&r->generation==generation;}
@ACTUAL@
int main(void){
 gentity_t*player=g_entities,*d=g_entities+8;
 GscEntityRef w;
 C1CWItem first,again;
 level.time=19500;player->client=1;
 d->s.eType=ET_ITEM;d->s.modelindex=2;
 d->item=bg_itemlist+2;d->item->giType=IT_WEAPON;d->item->giTag=36;
 d->classname=d->item->classname="weapon_m1carbine";
 d->touch=Touch_Item_Auto;d->think=G_FreeEntity;d->nextthink=level.time+30000;
 d->r.linked=d->cod1DroppedAmmo=1;d->flags=FL_DROPPED_ITEM;
 d->r.contents=CONTENTS_TRIGGER|CONTENTS_ITEM;d->cod1DropOwnerUntil=level.time+500;
 d->cod1DropClip=15;d->cod1DropReserve=300;
 assert(G_Cod1EntityCapture(d,&w));
 assert(!G_Cod1ContactDropRead(&w,&again)&&!G_Cod1MapDroppedWeapon(&w));
 assert(G_Cod1InventoryExchangeBind(player,d)&&!G_Cod1InventoryExchangeBind(player,d));
 assert(G_Cod1MapDroppedWeapon(&w)&&G_Cod1ContactDropRead(&w,&first));
 assert(!first.drop.queue&&first.index==2&&first.weapon==36&&first.drop.owner==0);
 assert(first.drop.clip==15&&first.drop.reserve==300&&first.drop.until==20000);
 /* A later moving drop opens its own queue. An exchange never consumes a cell. */
 cod1Drops.epoch=7;cod1Drops.key=44;cod1Drops.serial=13;
 level.time+=800;
 assert(G_Cod1ContactDropRead(&w,&again)&&!memcmp(&first,&again,sizeof(first)));
 #define REJECT(field) do{(field)++;assert(!G_Cod1MapDroppedWeapon(&w)&&!G_Cod1ContactDropRead(&w,&again));(field)--;}while(0)
 REJECT(w.epoch);REJECT(w.generation);REJECT(generation);REJECT(w.slot);
 REJECT(d->cod1DropOwner);REJECT(d->cod1DropOwnerUntil);REJECT(d->cod1DropClip);
 REJECT(d->cod1DropReserve);REJECT(d->nextthink);REJECT(d->s.modelindex);REJECT(d->r.contents);
 REJECT(d->item->giTag);REJECT(d->s.eType);REJECT(def.hash);
 assert(!memcmp(&first,&again,sizeof(first)));
 generation++;assert(G_Cod1EntityCapture(d,&w));
 assert(!G_Cod1MapDroppedWeapon(&w)&&!G_Cod1ContactDropRead(&w,&again));
 d->cod1DropClip=d->cod1DropReserve=0;
 d->cod1DropOwnerUntil=level.time+500;d->nextthink=level.time+30000;
 assert(G_Cod1InventoryExchangeBind(player,d)&&G_Cod1ContactDropRead(&w,&again));
 assert(!again.drop.clip&&!again.drop.reserve&&!again.drop.queue);
 puts("PASS inventory exchange, empty magazines, contact and navigation, queue independence and slot reuse");
 return 0;
}
"""

def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--asan", action="store_true")
    args = parser.parse_args()
    drops = (HOST / "g_cod1_dropped_item.inc").read_text(encoding="utf-8")
    fields = drops[drops.index("/* An inventory swap"):drops.index("/* A pickup owns")]
    body = drops[drops.index("static int ExchangeBody("):]
    read = body[:body.index("\n}", body.index("int G_Cod1ContactDropRead(")) + 2]
    nav = drops[drops.index("int G_Cod1MapDroppedWeapon("):]
    code = FIXTURE.replace("@ACTUAL@", fields + read + "\n" + nav[:nav.index("\n}") + 2])
    with tempfile.TemporaryDirectory() as work:
        path = Path(work)
        (path / "exchange.c").write_text(code, encoding="utf-8")
        flags = ["/Od", "/fsanitize=address", "/Zi"] if args.asan else ["/O2"]
        subprocess.run(["cl", "/nologo", "/W3", "/MT", "/std:c11", *flags,
                        "/I" + str(ROOT / "src/game"), "exchange.c",
                        "/link", "/incremental:no"], check=True, cwd=path)
        subprocess.run([path / "exchange.exe"], check=True, cwd=path)


if __name__ == "__main__":
    main()
