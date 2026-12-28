"""Replay static contact against 48 local SP WeaponDefs and a complete reload.

Uses the same isolated GAME world as run_campaign_static_ammo_contact_test.
No archive is modified or copied. Supply --main or --manifest.
"""
import argparse
from pathlib import Path
import subprocess
import tempfile

import run_campaign_static_ammo_contact_test as contact
import run_campaign_weapon_image_test as image
import run_campaign_weapon_pickup_test as pickup


def source():
    def replace(src, begin, end, value):
        start = src.index(begin)
        return src[:start] + value + src[src.index(end, start):]

    shared = (contact.SRC / "q_shared.c").read_text(encoding="utf-8")
    support = "\n".join(image.function(shared, name) for name in ("Q_islower", "Q_stricmpn"))
    src = contact.source()
    src = src[:src.index("static void deny(")]
    src = src.replace('#include "g_local.h"', '#define COD1_WEAPONDEF_IMPLEMENTATION\n#include "g_local.h"')
    src = replace(src, "#define COD1_ITEM_COUNT 70", "typedef struct {int dummy;}cod1ItemLifecycleServices_t;",
                  support + '\n#include "bg_cod1_ammo_registry.h"\n#define SLOT 513\n')
    inventory = (contact.SRC / "bg_cod1_inventory.h").read_text(encoding="utf-8")
    root = inventory[inventory.index("static int CW_WeaponRoot("):inventory.index("static int CW_BoltBit(")]
    src = replace(src, "static int CI_Descriptor(", "static gclient_t client;", root)
    src = replace(src, "static int tableCount=", "static GscTreeModel vehicleModel;",
                  "static int scriptReads,vehicleReads,registryReads,rangeReads;\n"
                  "static int scriptOk=1,vehicleOk=1;\n")
    src = replace(src, "int CW_Count(void){", "cod1PreparedItems,cod1PreparedBegin,", "static int ")
    src = replace(src, "static int CAR_Overlap(", "#define ActorOverlap CAR_Overlap", "")
    src = replace(src, "#define CAR_Current(r)", "#define LiveItemMap()", """
static int observed(const cod1AmmoRegistryReceipt_t*registry){
 ++registryReads;
 return CAR_Current(registry);
}
#define CAR_Current(r) observed(r)
""")
    # Take the entire active navigation sweep. Keep asset callbacks for
    # unrelated classes out of this isolated host, as in the weapon suite.
    nav = (contact.GAME / "g_cod1_navigation_world.inc").read_text(encoding="utf-8")
    use = pickup.PREAMBLE
    use = use[use.index("#define G_Cod1ActorPathRead"):use.index("#define Cod1NavigationWorldRow")]
    use = replace(use, "#define G_Cod1ContactItemRead", "#define G_Cod1MapBodyPhysical", "")
    use = use.replace("#define G_Cod1LoopFxNavigation(...) 0", "#define G_Cod1LoopFxNavigation(ref) loop_probe(ref)")
    world = HOST + use + "\n"
    world += nav[nav.index("typedef struct {int active,kind;"):nav.index("/* Keep the original constructor receipt.")]
    world += nav[nav.index("enum { C1NW_TRIGGER="):].split(";", 1)[0] + ";\n"
    world += nav[nav.index("static int Cod1NavigationObserveRun("):nav.index('#include "g_cod1_contact_world.inc"')]
    # Only the complete production sweep has a paired lifetime. The single
    # row helper below retains the original no-cursor build.
    world += "\n#undef C1WM_NAVIGATION_READ\n"
    src = replace(src, "typedef struct {GscEntityRef entity;int present,birth;}", "static int navigationRun(", world)
    return src + "\n#define CHECK(x) assert(x)\n" + image.READER + DRIVER


HOST = r"""
typedef struct {GscEntityRef entity;int present,birth,kind,projected;unsigned nativeContents;}C1PathEntityRecord;
static C1PathEntityRecord cod1PathEntities[MAX_GENTITIES];
typedef struct {GscEntityRef entity;uint64_t completion,activity;int32_t spawn_count,completed_time;}cod1PlayerLifetime_t;
typedef struct {int linked;unsigned contents,flags;}cod1ActorPathView_t;
static int cod1PathWorldPhase,g_cod1MapEntities=1;
static int refuses,useProof,allowReader=1;
#define C1WM_NAVIGATION_READ 1
#define G_Cod1ModelReadsActive() useProof
int G_Cod1NavigationDefinitionReadersReady(void){return allowReader;}
/* No BSP weapon in this fixture. That path is covered in weapon_navigation. */
#define C1NW_WeaponCandidate(...) 0
#define G_Cod1WeaponItemReadersIdle(...) ((void)abort(),0)
#define Cod1PathEntityOverlap(...) ((void)abort(),0)
#define Cod1PathFlagsCurrent(...) ((void)abort(),0)
#define Cod1PathEntityReadRun(...) ((void)abort(),0)
static uint64_t loop_probe(const GscEntityRef*);
gclient_t g_clients[MAX_CLIENTS];
#define G_Cod1EntityMapEpoch() cod1EntityEpoch
#define G_Cod1PathEntityRead(...) ((void)abort(),0)
#define Cod1PathWorldOverlap CAR_Overlap
#define G_Printf(...) (++refuses)
#define CHECK(x) assert(x)
"""

DRIVER = r"""
static unsigned foreign;
static uint64_t nested;
static uint64_t loop_probe(const GscEntityRef*ref){
 const int before=registryReads;
 CHECK(!cod1NavigationWorld.ammo.selection&&!cod1NavigationWorld.first.phase&&!cod1NavigationWorld.first.armed);
 if(foreign==4){
  CHECK(ref->slot==SLOT+3);
  cwDefs[47].text[CW_TEXT_SIZE-1]^=1;
  return 92;
 }
 if(foreign==3){
  CHECK(ref->slot==514||ref->slot==828);
  return 92;
 }
 CHECK(ref->slot==SLOT+1);
 C1CWItem snapshot=G_Cod1ContactItemValue(cod1LiveItems.rows[SLOT+2].entity);
 CHECK(snapshot.serial&&registryReads==before+1);
 if(foreign==1)cwDefs[47].text[CW_TEXT_SIZE-1]^=1;
 if(foreign==2)CHECK(nested&&!G_Cod1NavigationWorldCurrent(nested)&&cod1NavigationWorld.cancelled);
 return 91;
}
static int current_table(void*user){return 1;}
static void install(void){
 cwTableHost_t host={NULL,current_table,WRList,WRRead};
 CHECK(CW_LoadOriginalTable(&host)==48&&CW_Count()==48);
}
static void reject(unsigned slot){
 GscEntityRef ref=cod1LiveItems.rows[slot].entity;
 C1NWRow row;
 C1CWItem snapshot={0},value;
 CHECK(!navigation(slot,0x2820011u,&row));
 CHECK(!G_Cod1ContactItemRead(&ref,&snapshot)&&!memcmp(&snapshot,&empty,sizeof(snapshot)));
 value=G_Cod1ContactItemValue(ref);
 CHECK(!memcmp(&value,&empty,sizeof(value)));
}
static void agree(unsigned mask){
 C1NWAmmoRead walk={0};
 C1NWRow row;
 int start=registryReads;
 unsigned i;
 for(i=SLOT;i<=SLOT+3;i++){
  CHECK(navigationRun(i,mask,&row,&walk)&&row.itemSelection==cod1LiveItems.serial&&
        row.itemSerial==cod1LiveItems.rows[i].serial&&walk.registry==CW_RegistryRevision());
  CHECK(registryReads==start+1&&!cod1NavigationWorld.ammo.selection);
 }
 for(i=SLOT;i<=SLOT+3;i++){
  C1CWItem item,value;
  GscEntityRef ref=cod1LiveItems.rows[i].entity;
  CHECK(G_Cod1ContactItemRead(&ref,&item));
  value=G_Cod1ContactItemValue(ref);
  CHECK(item.registry==CW_RegistryRevision()&&item.index==66-(int)((i-SLOT)%2)&&
        !memcmp(&item,&value,sizeof(item)));
 }
 CHECK(registryReads==start+9);
}
static void duplicate(unsigned dest,unsigned source,char*name){
 gentity_t*e=g_entities+dest;
 Cod1LiveItem*r=cod1LiveItems.rows+dest;
 *r=cod1LiveItems.rows[source];r->entity.slot=dest;r->serial=++cod1LiveItemSerial;
 cod1EntityGeneration[dest]=r->entity.generation;
 *e=g_entities[source];e->s.number=dest;e->classname=name;
}
static void offerTest(GscEntityRef ref){
 C1CWItem proof=G_Cod1ContactItemValue(ref);
 C1NWFirstRead *f=&cod1NavigationWorld.first;
 int i;
 CHECK(proof.serial&&proof.selection&&proof.registry&&proof.index==66);
 CHECK(cod1NavigationWorld.busy&&cod1NavigationWorld.serial&&!cod1NavigationWorld.receipt);
 cod1NavigationWorld.receipt=cod1NavigationWorld.serial;
 for(i=0;i<11;i++){
  GscEntityRef actual=ref;
  *f=(C1NWFirstRead){0};f->phase=C1NW_CURRENT;f->armed=1;
  f->itemRef=ref;f->serial=proof.serial;f->selection=proof.selection;
  f->registry=proof.registry;f->index=proof.index;
  if(i==1)actual.generation++;
  if(i==2)actual.slot++;
  if(i==3)actual.epoch++;
  if(i==4)f->serial++;
  if(i==5)f->selection++;
  if(i==6)f->registry++;
  if(i==7)f->index++;
  if(i==8)f->phase=C1NW_CAPTURE;
  if(i==9)cod1NavigationWorld.cancelled=1;
  CHECK(G_Cod1NavigationFirstItemClaim(&actual,proof.selection,proof.serial,proof.registry,proof.index,i==10)==!i);
  cod1NavigationWorld.cancelled=0;
  CHECK(!f->armed&&!G_Cod1NavigationFirstItemClaim(&ref,proof.selection,proof.serial,proof.registry,proof.index,0));
 }
 *f=(C1NWFirstRead){0};cod1NavigationWorld.receipt=0;
}
int main(void){
 GscEntityRef now,again;
 C1NWRow row;
 C1NWAmmoRead run,valid;
 unsigned i,old;
 char open[64]="item_ammo_stielhandgranate_open",closed[64]="item_ammo_stielhandgranate_closed";
 vec3_t pos={-1917,-17347,41};
 level.clients=&client;level.maxclients=1;level.num_entities=SLOT+4;
 cod1EntityGeneration[SLOT]=1;
 cod1LiveItems.selected=1;cod1LiveItems.serial=1;cod1LiveItems.epoch=1;
 cod1LiveItemGuard.services.floor_trace=floorTrace;
 bg_itemlist[28].classname="grenade";bg_itemlist[28].giType=IT_WEAPON;bg_itemlist[28].giTag=WP_GRENADE_LAUNCHER;
 load();install();
 CHECK(CAR_Build(&cod1LiveItems.registry)&&CAR_Current(&cod1LiveItems.registry));
 CHECK(G_Cod1ItemLifecycleSpawn(open,pos,1,&now,NULL,0));
 duplicate(SLOT+1,SLOT,open);duplicate(SLOT+3,SLOT,open);
 G_FreeEntity(g_entities+SLOT);
 CHECK(G_Cod1ItemLifecycleSpawn(closed,pos,0,&again,NULL,0));
 duplicate(SLOT+2,SLOT,closed);
 CHECK(now.generation+1==again.generation&&now.slot==again.slot);
 cod1NavigationWorld.epoch=again.epoch;cod1NavigationWorld.busy=1;
 cod1NavigationWorld.now=level.time;cod1NavigationWorld.count=level.num_entities;
 agree(0x2820011u);agree(0x820011u);
 /* Even a corresponding immediate weapon is an independent check.
  * Its current binding uses the actual CW ordinal of the loaded family. */
 {
  const unsigned pos=SLOT+1;
  Cod1LiveItem*r=cod1LiveItems.rows+pos;
  gentity_t*e=g_entities+pos;
  const Cod1LiveItem saved=*r;
  const gentity_t body=*e;
  int before;
  CHECK(r->cap==CW_WeaponRoot(WP_GRENADE_LAUNCHER)+1&&r->cap<=CW_Count());
  CHECK(CI_Descriptor(r->cap,&r->descriptor)&&r->descriptor.type==1&&r->descriptor.dynamic);
  e->classname=r->descriptor.classname;e->r.mins[2]=-1;e->r.maxs[2]=1;
  r->immediate=1;cod1EntityLinks[pos].owner=r->entity;
  run=(C1NWAmmoRead){0};
  before=registryReads;
  CHECK(navigationRun(SLOT,0x820011u,&row,&run)&&run.selection&&registryReads==before+1);
  CHECK(navigationRun(pos,0x820011u,&row,&run)&&!run.selection&&registryReads==before+2);
  CHECK(navigationRun(SLOT+2,0x820011u,&row,&run)&&run.selection&&registryReads==before+3);
  CHECK(navigationRun(SLOT+3,0x820011u,&row,&run)&&run.selection&&registryReads==before+3);
  printf("PASS immediate ordinal=%d split=1,1,1,0\n",r->cap);
  /* One immediate item before the static run. Both original bodies and
   * the first row of the unrelated second run must still be checked. */
  {
   uint64_t id;
   useProof=1;g_entities[SLOT].inuse=0;cod1NavigationWorld.busy=0;
   before=registryReads;
   CHECK(G_Cod1NavigationWorldBegin(0x820011u,&id)&&id&&registryReads==before+3);
   CHECK(!cod1NavigationWorld.first.phase&&!cod1NavigationWorld.first.armed);
   CHECK(G_Cod1NavigationWorldCurrent(id)&&registryReads==before+5);
   ++r->serial;
   CHECK(!G_Cod1NavigationWorldCurrent(id)&&!cod1NavigationWorld.receipt);
   --r->serial;
   before=registryReads;
   CHECK(G_Cod1NavigationWorldBegin(0x820011u,&id)&&id&&registryReads==before+3);
   cwDefs[47].text[CW_TEXT_SIZE-1]^=1;
   CHECK(!G_Cod1NavigationWorldCurrent(id)&&registryReads==before+4&&!cod1NavigationWorld.receipt);
   cwDefs[47].text[CW_TEXT_SIZE-1]^=1;
   g_entities[SLOT].inuse=1;cod1NavigationWorld.busy=1;cod1NavigationWorld.epoch=again.epoch;
   offerTest(again);useProof=0;
  }
  *r=saved;*e=body;memset(cod1EntityLinks+pos,0,sizeof(C1EntityLink));
 }
 /* Compare against complete Begin/capture/Current passes, not just
  * the isolated contact branch. A failed replay must retire the world. */
 for(i=0;i<2;i++){
  unsigned mask=i?0x820011u:0x2820011u;
  uint64_t id=0;
  int before;
  cod1NavigationWorld.busy=0;useProof=1;
  before=registryReads;
  CHECK(G_Cod1NavigationWorldBegin(mask,&id)&&id&&registryReads==before+1);
  CHECK(!cod1NavigationWorld.first.phase&&!cod1NavigationWorld.first.serial);
  CHECK(G_Cod1NavigationWorldCurrent(id)&&registryReads==before+2);
  G_Cod1NavigationWorldEnd(id);
  allowReader=0;
  before=registryReads;
  CHECK(G_Cod1NavigationWorldBegin(mask,&id)&&id&&registryReads==before+2);
  G_Cod1NavigationWorldEnd(id);allowReader=1;
  {
   /* A mutation after the last item cannot be hidden by a shared proof
    * when the engine returns from a foreign scene callback. */
   gentity_t*e=g_entities+SLOT+3;
   char*saved=e->classname;
   e->classname="cod1_loop_fx";foreign=4;id=912;
   before=registryReads;
   CHECK(!G_Cod1NavigationWorldBegin(mask,&id)&&id==912&&registryReads==before+2);
   CHECK(!cod1NavigationWorld.first.phase&&!cod1NavigationWorld.receipt&&!cod1NavigationWorld.busy);
   cwDefs[47].text[CW_TEXT_SIZE-1]^=1;
   e->classname=saved;foreign=0;
  }
  useProof=0;
  before=registryReads;
  CHECK(G_Cod1NavigationWorldBegin(mask,&id)&&id&&registryReads==before+2);
  CHECK(G_Cod1NavigationWorldCurrent(id)&&registryReads==before+3);
  cwDefs[47].text[CW_TEXT_SIZE-1]^=1;
  CHECK(!G_Cod1NavigationWorldCurrent(id)&&!cod1NavigationWorld.receipt&&!cod1NavigationWorld.busy);
  cwDefs[47].text[CW_TEXT_SIZE-1]^=1;
  CHECK(!G_Cod1NavigationWorldCurrent(id));
  before=registryReads;
  CHECK(G_Cod1NavigationWorldBegin(mask,&id)&&id&&registryReads==before+2);
  g_entities[SLOT+3].count++;
  CHECK(!G_Cod1NavigationWorldCurrent(id)&&!cod1NavigationWorld.receipt&&registryReads==before+3);
  g_entities[SLOT+3].count--;
  before=registryReads;
  g_entities[SLOT+1].inuse=0;
  CHECK(G_Cod1NavigationWorldBegin(mask,&id)&&id&&registryReads==before+2);
  CHECK(G_Cod1NavigationWorldCurrent(id)&&registryReads==before+3);
  G_Cod1NavigationWorldEnd(id);
  CHECK(!cod1NavigationWorld.receipt);
  g_entities[SLOT+1].inuse=1;
  {
   gentity_t*e=g_entities+SLOT+1;
   gentity_t body=*e;
   useProof=1;e->s.eType=ET_ITEM;e->classname="cod1_loop_fx";
   before=registryReads;
   CHECK(G_Cod1NavigationWorldBegin(mask,&id)&&id&&registryReads==before+6);
   foreign=1;
   CHECK(!G_Cod1NavigationWorldCurrent(id)&&!cod1NavigationWorld.receipt&&registryReads==before+9);
   cwDefs[47].text[CW_TEXT_SIZE-1]^=1;foreign=0;
   CHECK(G_Cod1NavigationWorldBegin(mask,&id)&&id);
   nested=id;foreign=2;
   CHECK(!G_Cod1NavigationWorldCurrent(id)&&!cod1NavigationWorld.receipt&&!cod1NavigationWorld.busy);
   useProof=0;foreign=0;*e=body;
   CHECK(G_Cod1NavigationWorldBegin(mask,&id)&&id);
   G_Cod1NavigationWorldEnd(id);
  }
  cod1NavigationWorld.epoch=again.epoch;
  cod1NavigationWorld.busy=1;
 }
 puts("PASS foreign row direct nested read, unchanged-revision failure and reentry cancellation");
 puts("PASS actual Begin/Current and repeated exact comparison, empty slot, same-revision mutation, row change, receipt retirement");
 old=CW_RegistryRevision();
 for(i=0;i<48;i++){
  /* Local changes at an unchanged revision must fail at the start of
   * a new walk and on both independent public reads. */
  cwDefs[i].text[CW_TEXT_SIZE-1]^=1;
  CHECK(CW_RegistryRevision()==old);reject(SLOT+i%4);
  cwDefs[i].text[CW_TEXT_SIZE-1]^=1;
  CHECK(CAR_Current(&cod1LiveItems.registry));
 }
 ++cod1LiveItems.registry.metadataFingerprint;
 reject(SLOT+2);
 --cod1LiveItems.registry.metadataFingerprint;
 CHECK(CAR_Current(&cod1LiveItems.registry));
 run=(C1NWAmmoRead){0};
 CHECK(navigationRun(SLOT,0x820011u,&row,&run)&&run.selection);valid=run;
 install();
 CHECK(CW_RegistryRevision()!=old&&cod1LiveItems.registry.registryRevision==old);
 CHECK(!navigationRun(SLOT+1,0x820011u,&row,&run)&&!cod1NavigationWorld.ammo.selection);
 reject(SLOT+1);
 CHECK(CAR_Build(&cod1LiveItems.registry));
 run=valid;i=registryReads;
 CHECK(navigationRun(SLOT+1,0x820011u,&row,&run)&&registryReads==i+1);
 agree(0x820011u);agree(0x2820011u);
 /* Reproduce the observed spacing with the two live gaps injected
  * by this test host. No assumption about subsequent mission roles. */
 {
  uint64_t id;
  int before;
  cod1NavigationWorld.busy=0;level.num_entities=830;foreign=3;
  duplicate(518,SLOT+1,open);duplicate(519,SLOT+1,open);duplicate(829,SLOT+1,open);
  duplicate(828,SLOT+1,"cod1_loop_fx");
  duplicate(SLOT,518,open);
  g_entities[514].inuse=g_entities[515].inuse=g_entities[516].inuse=0;
  before=registryReads;
  CHECK(G_Cod1NavigationWorldBegin(0x2820011u,&id)&&registryReads==before+4);
  CHECK(G_Cod1NavigationWorldCurrent(id)&&registryReads==before+6);
  G_Cod1NavigationWorldEnd(id);
  duplicate(514,518,"cod1_loop_fx");
  before=registryReads;
  CHECK(G_Cod1NavigationWorldBegin(0x2820011u,&id)&&registryReads==before+6);
  CHECK(G_Cod1NavigationWorldCurrent(id)&&registryReads==before+9);
  G_Cod1NavigationWorldEnd(id);
  puts("PASS sparse 513,518,519,829 with synthetic barriers at 828 and 514,828: 2 and 3 registry reads per sweep");
 }
 printf("PASS loads=2 records=%d size=%u revision=%u->%u static=66,65,66,65 same-revision changes=48 masks=2\n",
        CW_Count(),(unsigned)sizeof(cwDef_t),old,CW_RegistryRevision());
 return 0;
}
"""


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    source_args = parser.add_mutually_exclusive_group(required=True)
    source_args.add_argument("--main", type=Path)
    source_args.add_argument("--manifest", type=Path)
    parser.add_argument("--asan", action="store_true")
    args = parser.parse_args()
    data = image.payload(image.archive_paths(args))
    if not data:
        parser.error("A complete local SP weapon table is required")
    with tempfile.TemporaryDirectory() as work:
        path = Path(work)
        (path / "table.c").write_text(source(), encoding="utf-8")
        flags = ["/Od", "/Zi", "/fsanitize=address"] if args.asan else ["/O2"]
        subprocess.run(["cl", "/nologo", "/W3", "/MT", "/std:c11", *flags,
                        "/D_CRT_SECURE_NO_WARNINGS", "/I"+str(contact.GAME), "/I"+str(contact.SRC),
                        "/I"+str(contact.ROOT/"src/qcommon"), "table.c", "/link",
                        "/incremental:no"], check=True, cwd=path)
        subprocess.run([path / "table.exe"], input=data, check=True, cwd=path)


if __name__ == "__main__":
    main()
