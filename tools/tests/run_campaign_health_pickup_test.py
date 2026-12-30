"""Exercise single-use aid kit retirement on the current GAME types with isolated world callbacks."""
import argparse
from pathlib import Path
import subprocess
import tempfile

ROOT = Path(__file__).resolve().parents[2]
GAME = ROOT / "tools/source-revisions/campaign/src/game"
CHECK = r"""
#include <assert.h>
#include <stdio.h>
#include <stdlib.h>
#include <stdint.h>
#include <math.h>
#include <string.h>
#define COD1_GSC_TEST_WIP 1
#include "g_local.h"
#include "gsc_fixture.h"
#define COD1_GSC_R216_GAMEPLAY_WIP 1

level_locals_t level;
vmCvar_t g_gametype,g_gameskill;
static gentity_t kit,player;
static gclient_t client;
static gitem_t item;
static int allowed,selected,generation,replace,events,uses,linked,freed;
static int campaign,placed;
static int capture(gentity_t *e,GscEntityRef *out){
 assert(e==&kit&&e->inuse);
 out->slot=e->s.number;out->epoch=13;out->generation=generation;return 1;
}
static void use(gentity_t *e,gentity_t *p){
 assert(e==&kit&&p==&player&&events==1&&e->inuse&&!freed);
 ++uses;
 if(replace){++generation;kit.r.contents=0x4567;kit.s.eType=ET_GENERAL;kit.item=NULL;}
}
static void retire(gentity_t *e){
 assert(e==&kit&&uses==1&&generation==7&&e->r.linked&&e->inuse);
 ++freed;e->inuse=qfalse;e->r.linked=qfalse;
}
static void unexpected(void){assert(0);}
#define G_Cod1MapEntities() 1
#define G_Cod1GscTestCarbineActive() selected
#define G_Cod1GscFeature47(f) 0 /* No named world weapon in the health fixture. */
#define G_Cod1GscNativeCampaignActive() campaign
#define G_Cod1BspHealthStatus(r) 0 /* This fixture has no suspended BSP constructor. */
#define G_Cod1BspHealthPickup(...) (abort(),0)
#define G_Cod1PathHealthDataCurrent(r) (placed&&G_Cod1EntitySameAllocation(r))
#define G_Cod1PathWeaponPickupCurrent(r) 0 /* No BSP weapon receipt in the kit fixture. */
#define G_Cod1GscTestCarbineSpawnAllowed(name) 0
#define G_Cod1EntityCapture capture
#define G_Cod1EntitySameAllocation(r) ((r)->epoch==13&&(r)->generation==generation&&(r)->slot==kit.s.number)
#define G_Cod1DroppedItemPickupOwner(e,r) ((void)(r),0)
#define G_Cod1DroppedItemPickupCurrent(r) 0
#define G_Cod1DroppedItemPickupCommit(r,respawn) 0
#define G_FreeEntity retire
#define G_UseTargets use
#define G_LogPrintf(...) ((void)0)
#define Q_stricmp _stricmp
#define BG_CanItemBeGrabbed(e,p) allowed
#define CW_WeaponDef(t) ((t)==23)
#define COM_BitCheck(w,t) 0
#define trap_SendServerCommand(...) ((void)0)
#define G_AddEvent(p,t,i) (++events)
#define G_AddPredictableEvent(p,t,i) (++events)
#define G_TempEntity(o,t) (unexpected(),&kit)
#define trap_LinkEntity(e) (++linked)
#define RespawnItem NULL
#define Pickup_Weapon(e,p) RESPAWN_SP
#define Pickup_Ammo(e,p) 0
#define Pickup_Armor(e,p) 0
#define Pickup_Powerup(e,p) 0
#define Pickup_Team(e,p) 0
#define Pickup_Holdable(e,p) 0
#define Pickup_Key(e,p) 0
#define Pickup_Treasure(e,p) 0
#define Pickup_Clipboard(e,p) 0

@ACTUAL@
static void setup(char *name){
 memset(&kit,0,sizeof(kit));memset(&item,0,sizeof(item));
 player.client=&client;player.health=50;
 client.ps.stats[STAT_HEALTH]=50;client.ps.stats[STAT_MAX_HEALTH]=200;
 g_gametype.integer=GT_SINGLE_PLAYER;
 kit.r.linked=kit.active=kit.inuse=qtrue;kit.s.number=38;
 kit.s.eType=ET_ITEM;kit.r.contents=CONTENTS_TRIGGER|CONTENTS_ITEM;
 kit.item=&item;item.classname=name;item.giType=IT_HEALTH;
 generation=7;allowed=selected=1;campaign=placed=0;replace=uses=events=freed=linked=0;
}
static void pickup(void){Touch_Item(&kit,&player,NULL);}
int main(void){
 int i;
 char *names[]={"item_health_small","item_health","item_health_large"};
 int expected[]={70,100,150};
 for(i=0;i<3;i++){
  setup(names[i]);pickup();
  assert(client.ps.stats[STAT_HEALTH]==expected[i]&&player.health==expected[i]);
  assert(uses==1&&events==1&&freed==1&&!linked&&!kit.inuse&&!kit.r.linked);
 }
 setup(names[1]);replace=1;pickup();
 assert(kit.inuse&&kit.r.contents==0x4567&&generation==8&&!freed&&!linked);
 setup(names[1]);allowed=0;pickup();
 assert(!freed&&!uses&&!events&&!linked&&player.health==50);
 setup(names[1]);kit.count=20;pickup();assert(freed&&player.health==90);
 setup(names[1]);player.health=client.ps.stats[STAT_HEALTH]=195;pickup();
 assert(freed&&player.health==200&&client.ps.stats[STAT_HEALTH]==200);
 setup(names[1]);kit.wait=5;pickup();assert(!freed&&linked&&kit.nextthink==5000);
 setup(names[1]);kit.target="later";pickup();assert(!freed&&linked);
 setup(names[1]);kit.targetname="later";pickup();assert(!freed&&linked);
 setup(names[1]);kit.flags=FL_DROPPED_ITEM;pickup();assert(!freed&&kit.freeAfterEvent);
 setup(names[1]);selected=0;pickup();assert(!freed&&linked);
 for(i=0;i<3;i++){
  setup(names[i]);campaign=placed=1;selected=0;pickup();
  assert(client.ps.stats[STAT_HEALTH]==expected[i]&&player.health==expected[i]);
  assert(uses==1&&events==1&&freed==1&&!linked&&!kit.inuse&&!kit.r.linked);
 }
 setup(names[1]);campaign=placed=1;selected=0;
 player.health=client.ps.stats[STAT_HEALTH]=350;client.ps.stats[STAT_MAX_HEALTH]=600;
 pickup();assert(freed&&!linked&&player.health==500&&client.ps.stats[STAT_HEALTH]==500);
 setup(names[1]);campaign=placed=replace=1;selected=0;pickup();
 assert(!freed&&!linked&&kit.inuse&&generation==8&&kit.r.contents==0x4567);
 setup(names[1]);campaign=1;pickup();assert(!freed&&linked);
 setup(names[1]);campaign=placed=1;selected=0;kit.targetname="named";pickup();assert(!freed&&linked);
 setup(names[1]);campaign=placed=1;selected=0;kit.target="later";pickup();assert(!freed&&linked);
 setup(names[1]);campaign=placed=1;selected=0;kit.wait=5;pickup();assert(!freed&&linked&&kit.nextthink==5000);
 setup(names[1]);campaign=placed=1;selected=0;kit.random=1;pickup();assert(!freed&&linked);
 setup(names[1]);campaign=placed=1;selected=0;kit.flags=FL_DROPPED_ITEM;pickup();assert(!freed&&kit.freeAfterEvent);
 setup(names[1]);campaign=placed=1;selected=0;
 player.health=client.ps.stats[STAT_HEALTH]=200;pickup();assert(!freed&&linked);
 setup("weapon");campaign=placed=1;selected=0;item.giType=IT_WEAPON;item.giTag=23;pickup();assert(!freed&&linked);
 puts("PASS placed campaign health 350 to 500, changed allocation, stale owner, named, delayed, dropped, full and weapon");
 setup("food");kit.count=3;pickup();assert(!freed&&linked&&player.health==53);
 setup("weapon");item.giType=IT_WEAPON;item.giTag=23;pickup();assert(freed&&!linked);
 puts("PASS native aid kit pickup: 3 sizes, count, reused slot, denied, respawn, targets, drop, inactive, food, weapon");
 return 0;
}
"""


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--asan", action="store_true")
    args = parser.parse_args()
    source = (GAME / "g_items.c").read_text(encoding="utf-8")
    parts = [source[source.index("#define RESPAWN_SP"):source.index("qboolean G_Cod1NativeHealthItem(")]]
    for signature in ("qboolean G_Cod1NativeHealthItem(", "int Pickup_Health(", "void Touch_Item("):
        start = source.index(signature)
        parts.append(source[start:source.index("\n}", start) + 2])
    code = CHECK.replace("@ACTUAL@", "\n".join(parts))
    with tempfile.TemporaryDirectory() as work:
        path = Path(work)
        (path / "target.c").write_text(code, encoding="utf-8")
        flags = ["/Od", "/fsanitize=address", "/Zi"] if args.asan else ["/O2", "/fp:precise"]
        subprocess.run(["cl", "/nologo", "/W3", "/MT", "/std:c11", *flags,
                        "/I" + str(GAME / "cod1_gsc"), "/I" + str(GAME),
                        "/I" + str(ROOT / "src/game/cod1_gsc"), "/I" + str(ROOT / "src/game"), "/I" + str(ROOT / "src/qcommon"),
                        "target.c", "/link", "/incremental:no"], check=True, cwd=path)
        subprocess.run([path / "target.exe"], check=True, cwd=path)


if __name__ == "__main__":
    main()
