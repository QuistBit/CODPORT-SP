#!/usr/bin/env python3
"""Exercise BSP weapon receipts through pickup, contact and navigation in x86 GAME.
Pass --manifest or --main for the locally supplied campaign BSPs and WeaponDefs.
"""
from pathlib import Path
import argparse
import struct
import subprocess
import tempfile

import run_campaign_health_model_test as health
import run_render_inventory_selection as registry
from campaign_bsp_census import campaign_index, entity_rows
from run_render_material_efx_sampling import stage

def pack(data):
    return struct.pack("<I", len(data)) + data


def inputs(args):
    rows = []
    if args.main or args.manifest:
        definitions = registry.definitions(args)
        maps, lookup = campaign_index(registry.archive_paths(args))
        for name in maps:
            for _, row in entity_rows(lookup, name):
                key = row.get(b"classname", b"")
                if not key.startswith(b"weapon_"):
                    continue
                assert not any(row.get(x) for x in (b"wait", b"random", b"target"))
                rows.append(pack(name.encode("ascii")) + pack(row.get(b"targetname") or b"\0") +
                            pack(key) + pack(row[b"model"]) + struct.pack(
                    "<iiii", name == "training", bool(row.get(b"targetname")),
                    int(row.get(b"spawnflags", 0)), int(row.get(b"count", 0))))
        if len(rows) < 58:
            raise ValueError("Incomplete inCampaign BSP inventory")
    else:
        definition = (br"WEAPONFILE\radiantName\weapon_m1garand\worldModel\test_ground"
                      br"\weaponSlot\primary\startAmmo\15\clipSize\8\maxAmmo\80")
        definitions = struct.pack("<I", 1) + pack(b"m1garand") + pack(definition)
        for training, named in ((0, 0), (0, 1), (1, 0), (1, 1)):
            rows.append(pack(b"training" if training else b"pathfinder") +
                        pack(b"named test" if named else b"\0") +
                        pack(b"weapon_m1garand") + pack(b"xmodel/test_ground") +
                        struct.pack("<iiii", training, named, named, 0))
    return definitions + struct.pack("<I", len(rows)) + b"".join(rows)


def fixture(overrides=None):
    overrides = overrides or {}
    f = health.function
    items = overrides.get("g_items.c") or health.source("g_items.c")
    mask = overrides.get("g_cod1_health_mask.inc") or health.source("g_cod1_health_mask.inc")
    path = health.source("g_cod1_path_entity_registry.inc")
    nav = health.source("g_cod1_navigation_world.inc")
    contact = health.source("g_cod1_contact_world.inc")
    host = health.source("gsc_host/g_cod1_entity_host.c")
    base = health.FIXTURE.split("#define Cod1WeaponMaskCurrent")[0]
    base = base.replace("gitem_t bg_itemlist[4];", "").replace("int bg_numItems=4;", "")
    # Use the same allocation and definition-table constructors as the other GAME fixtures.
    parts = [base, PREAMBLE,
             f(host, "int G_Cod1EntitySameAllocation( const"),
             f(host, "int G_Cod1EntityCapture( const"),
             f(host, "int G_Cod1ScriptBlastNonActor("),
             path[path.index("typedef struct {"):path.index("static int Cod1PathProjectionActive(")],
             f(path, "static void Cod1PathEntityMapBirth("),
             f(path, "static void Cod1PathEntityDispatch("),
             f(path, "static int Cod1PathEntityOverlap("),
             f(health.source("g_cod1_mapspawn.h"), "static gitem_t *G_Cod1MapWeaponItem("),
             mask[mask.index("typedef struct {"):mask.index("/* Read existing exact initial ownership")],
             f(path, "static int Cod1PathRecordOwns("),
             f(path, "static int Cod1PathFlagsCurrent("),
             f(path, "static int Cod1PathEntityReadRun("),
             f(path, "int G_Cod1PathEntityRead("),
             nav[nav.index("typedef struct {"):nav.index("/* Keep the original constructor receipt.")],
             next(x for x in nav.splitlines() if x.startswith("enum { C1NW_TRIGGER")),
             f(nav, "static int Cod1NavigationObserveRun("),
             f(nav, "static int Cod1NavigationObserve("),
             f(nav, "static int Cod1NavigationInspect("),
             f(contact, "static int Cod1ContactRow("),
             ITEMS,
             f(host, "int G_Cod1EntityFree( const"),
             f(health.source("g_utils.c"), "void G_FreeEntity("),
             f(health.source("g_utils.c"), "void G_UseTargets("),
             CALLBACKS,
             items[items.index("#define RESPAWN_SP"):items.index("qboolean G_Cod1NativeHealthItem(")],
             f(items, "qboolean G_Cod1NativeHealthItem("),
             f(items, "void Fill_Clip("), f(items, "void Add_Ammo("),
             f(items, "static void G_AddPickupAmmo("),
             f(items, "static int G_Cod1PickupWeapon("), f(items, "int Pickup_Weapon("),
             LEGACY, f(items, "static qboolean G_Cod1BlockLegacyLaunch("),
             f(items, "gentity_t *LaunchItem("), f(items, "gentity_t *Drop_Item("),
             f(health.source("g_combat.c"), "void TossClientItems("), LEGACY_END,
             f(items, "qboolean G_Cod1ApplyAimedPickupCandidate("),
             f(items, "qboolean G_ItemAutoTouchAllowed("),
             f(items, "void Touch_Item("), f(items, "void Touch_Item_Auto("),
             registry.TEST[registry.TEST.index("static int word("):registry.TEST.index("cg.snap=&snap;")] + "\n}",
             TEST]
    return "\n".join(parts)


LEGACY = r"""
static int launches,chairs;
static gentity_t donor;
#define G_Spawn() (++launches,&donor)
#define G_SetOrigin(e,p) VectorCopy(p,(e)->r.currentOrigin)
#define Team_DroppedFlagThink NULL
#define G_ThrowChair(...) (++chairs)
"""
LEGACY_END = r"""
#undef G_Spawn
#undef G_SetOrigin
#undef Team_DroppedFlagThink
#undef G_ThrowChair
"""

PREAMBLE = r"""
#include <fcntl.h>
#include <io.h>
#include <stddef.h>
#define COD1_GSC_R216_GAMEPLAY_WIP 1
#define COD1_WEAPONDEF_IMPLEMENTATION
#include "g_cod1_weapon_mask.inc"
#include "bg_cod1_pickup_clip.h"
#include "g_cod1_contact_world.h"
#include "g_cod1_player_lifetime.h"
#include "gsc_host/g_cod1_campaign_features47.h"
#define CHECK(x) do { if(!(x)) { fprintf(stderr,"failure line %d: %s\n",__LINE__,#x); exit(2); } } while(0)
vmCvar_t g_gametype,g_gameskill,g_weaponRespawn,g_weaponTeamRespawn,g_dmflags;
gclient_t g_clients[MAX_CLIENTS];
static int g_cod1MapWeaponAliases;
static char model[MAX_QPATH],classname[MAX_QPATH];
static int selected,inCampaign,ownedLifecycle;
void QDECL Com_Printf(const char *msg,...) {}
void QDECL Com_Error(int severity,const char *msg,...) { fprintf(stderr,"unexpected: %s\n",msg); exit(3); }
void FinishSpawningItem(gentity_t *e){}
void Use_Item(gentity_t *e,gentity_t *other,gentity_t *activator){}
void trap_GetConfigstring(int id,char *out,int size) {
 CHECK(id==CS_MODELS+7 && size>MAX_QPATH);
 strcpy(out,model);
}
#define G_Cod1ItemLifecycleOwns(r) ownedLifecycle
/* This fixture supplies placed items and drops, never a script allocation. */
#define G_Cod1ScriptItemHiddenPickup(e) 0
#define G_Cod1ItemLifecycleMaskCurrent(...) 0
#define G_Cod1ActorPresenceRead(r,a,err,n) (*(a)=0,1)
#define G_Cod1ActorPathRead(...) 0
#define Cod1PathVehicle(...) 0
#define Cod1PathProjectionActive(...) 0
#define Cod1PathProjectionRecord(...) 0
#define Cod1PathEntityTurretCurrent(...) 0
#define Cod1PathEntitySpawnerCurrent(...) 0
#define Cod1PathEntityModelCurrent(...) 0
#define Cod1InfoPointCurrent(...) 0
#define G_Cod1PathTriggerMultipleCurrent(...) 0
#define G_Cod1PathTriggerHurtCurrent(...) 0
#define G_Cod1SpawnPointCurrent(...) 0
#define Cod1DoorCurrent(...) 0
#define G_Cod1BodyReserveCurrent(...) 0
#define G_Cod1ScriptHelperCurrent(...) 0
#define G_Cod1TeleportEffectCurrent(...) 0
#define G_Cod1LoopFxNavigation(...) 0
#define Cod1NavigationEvent(...) 0
#define Cod1NavigationGrenade(...) 0
/* The shared navigation dispatcher can see rockets, but this fixture
 * owns only BSP weapon items and their released slots. */
static int G_Cod1RocketNavigation(const GscEntityRef*ref){
    fprintf(stderr,"unexpected rocket navigation for pickup slot %u\n",ref->slot);
    exit(2);
}
#define G_Cod1MapDroppedWeapon(...) 0
#define G_Cod1ContactItemRead(...) 0
#define G_Cod1ContactItemValue(ref) ((C1CWItem){0})
#define G_Cod1ContactDropRead(...) 0
#define G_Cod1MapBodyPhysical(...) 0
#define G_Cod1PlayerLifetimeValue(ref) ((cod1PlayerLifetime_t){0})
#define G_Cod1PlayerLifetimeSameCompleted(...) 0
#define G_Cod1DeadPlayer(...) 0
#define G_Cod1TurretNavigationMask(...) 0
#define G_Cod1TurretFactoryNavigation(...) (abort(),0)
#define Cod1NavigationTriggerMask(...) 0
#define Cod1NavigationModelMask(...) 0
#define G_Cod1ScriptBrushNonsolidOwned(...) 0
#define G_Cod1RuntimeScriptContents(...) (-1)
#define G_Cod1TriggerMultipleContents(...) 0
#define Cod1NavigationWorldRow(...) 0
"""

ITEMS = r"""
#define G_Cod1MapEntities() g_cod1MapEntities
#define G_Cod1UseSelectionReady(player) 1
#define G_Cod1UseSelectionStable(player) 1
#define G_Cod1GscTestUseSelectionActive() inCampaign
#define G_Cod1PlayerLifetimeRetire(e) ((void)0)
#define DeleteTransactionFreeGuard(r) 1
#define G_Cod1TurretFactoryBeforeFree(r) 1
#define G_Cod1VehicleBeforeFree(r) 1
#define G_Cod1EntityLinksBeforeFree(r) 1
#define ActorDObjFreeOwner(r) 1
#define AmmoDObjFreeOwner(...) 1
#define BodyAllocationRetire(r) 1
#define ActorMotionStopOwner(r) ((void)0)
#define ActorRetireEntity(r) ((void)0)
#define TurretPlayerRetire(r) ((void)0)
#define AmmoCandidateRetire(r) ((void)0)
#define NativeStaticDetachAndRetire(r) ((void)0)
#define G_Cod1ItemLifecyclePreparedFreeGuard(r) 1
#define G_Cod1VehicleFreePhase(r,phase) 1
#define G_Cod1LoopSoundBeforeFree(r) 1
#define G_Cod1LoopFxBeforeFree(r) 1
#define G_Cod1ScriptTreeBeforeClear(r) 1
#define G_Cod1BodyBeforeClear(r) 1
#define G_Cod1NativeGrenadeBeforeFree(r) ((void)0)
#define G_Cod1NativeGrenadeRetire(r) ((void)0)
#define G_Cod1LoopFxAfterFree(r) ((void)0)
#define AddRemap(...) abort()
#define trap_SetConfigstring(...) abort()
#define G_Find(...) NULL
#define G_TryDoor(...) abort()
#define G_Printf(...) abort()
static int events,kind,uses,freed,relinked,reuse;
void trap_UnlinkEntity(gentity_t *e) {
 CHECK(e==g_entities+SLOT&&uses==1&&freed==0&&e->r.linked&&G_Cod1EntitySameAllocation(&ref));
 ++freed; e->r.linked=qfalse;
}
"""
CALLBACKS = r"""
static void use(gentity_t *e,gentity_t *other) {
 CHECK(e==g_entities+SLOT&&e->inuse&&uses==0&&events==1&&!freed);
 ++uses;
 G_UseTargets(e,other);
 if(reuse) { ++cod1EntityGeneration[SLOT]; e->r.contents=0x4567; e->s.eType=ET_GENERAL; e->item=NULL; }
}
#define G_Cod1GscTestCarbineActive() selected
static c1cp47Profile mapProfile;
static c1cp47Profile profileForMap(const char *map) {
#define PROFILE_ROW(id,name,startup) if(!strcmp(map,#name))return C1CP47_PROFILE_##id;
 C1CP47_CAMPAIGN_ENTRIES(PROFILE_ROW)
#undef PROFILE_ROW
 return C1CP47_PROFILE_NONE;
}
static int mapFeature(c1cp47Feature feature) {
 int value; CHECK(C1CP47_ExpectedFeature(mapProfile,feature,&value)); return value;
}
#define G_Cod1GscFeature47(f) mapFeature(f)
#define G_Cod1GscNativeCampaignActive() inCampaign
#define G_Cod1GscTestCarbineSpawnAllowed(...) 0
#define G_Cod1DroppedItemPickupBegin(...) 0
#define G_Cod1DroppedItemPickupEnd(...) ((void)0)
#define G_Cod1DroppedItemPickupPlayerAlive(...) 1
#define G_Cod1DroppedItemPickupOwner(...) 0
#define G_Cod1DroppedItemPickupCurrent(...) 0
#define G_Cod1DroppedItemPickupCommit(...) 0
#define G_Cod1DropInventoryWeapon(...) (abort(),NULL)
#define G_UseTargets use
#define G_LogPrintf(...) ((void)0)
#define trap_SendServerCommand(...) ((void)0)
#define G_AddEvent(p,t,i) (kind=(t),++events)
#define G_AddPredictableEvent G_AddEvent
#define G_TempEntity(o,t) (abort(),g_entities+SLOT)
#define trap_LinkEntity(e) (++relinked)
#define RespawnItem NULL
#define Pickup_Ammo(e,p) 0
#define Pickup_Armor(e,p) 0
#define Pickup_Health(e,p) 0
#define Pickup_Powerup(e,p) 0
#define Pickup_Team(e,p) 0
#define Pickup_Holdable(e,p) 0
#define Pickup_Key(e,p) 0
#define Pickup_Treasure(e,p) 0
#define Pickup_Clipboard(e,p) 0
"""

TEST = r"""
static int field(void) { int n; CHECK(fread(&n,4,1,stdin)==1); return n; }
static void stringfield(char *out) {
 int n=word(); CHECK(n<MAX_QPATH && fread(out,1,n,stdin)==n); out[n]=0;
}
static int training,named,flags,count;
static char mapName[MAX_QPATH],targetName[MAX_QPATH];
#define player g_entities[0]
static gitem_t *setup(void) {
 gentity_t *e=g_entities+SLOT;
 gitem_t *row=G_Cod1MapWeaponItem(classname);
 if(!row) {
  for(row=bg_itemlist+1;row->classname;row++)
   if(!strcmp(classname,row->classname))break;
 }
 CHECK(row->classname&&row->giType==IT_WEAPON&&CW_WeaponDef(row->giTag));
 level.time=5000;level.num_entities=SLOT+1;level.spawning=1;
 cod1EntityEpoch=19;cod1EntityGeneration[SLOT]+=3;
 events=kind=uses=freed=relinked=reuse=ownedLifecycle=0;
 mapProfile=profileForMap(mapName);CHECK(mapProfile!=C1CP47_PROFILE_NONE);
 selected=training;inCampaign=1;
 memset(e,0,sizeof(*e));e->s.number=SLOT;e->inuse=1;e->classname="noclass";
 Cod1PathEntityMapBirth(e);
 e->classname=classname;e->model=model;e->targetname=named?targetName:NULL;
 e->scriptStatus.scriptEventIndex=-1;e->spawnflags=flags;e->count=count;
 Cod1PathEntityDispatch(e);
 CHECK(G_Cod1PathHealthStart(e,row,&ref));
 e->item=row;e->s.modelindex2=7;e->think=FinishSpawningItem;e->nextthink=level.time+2*FRAMETIME;
 G_Cod1PathHealthPending(e,&ref);level.spawning=0;
 CHECK(cod1HealthMasks[SLOT].phase==2);
 level.time=e->nextthink;e->nextthink=0;e->scriptStatusCurrent=e->scriptStatus;
 CHECK(G_Cod1PathHealthFinishStart(e,&ref)==1);
 e->s.eType=ET_ITEM;e->s.modelindex=(int)(row-bg_itemlist);
 e->r.contents=CONTENTS_TRIGGER|CONTENTS_ITEM;e->r.linked=1;
 e->touch=Touch_Item_Auto;e->use=Use_Item;
 G_Cod1PathHealthFinished(e,&ref);
 CHECK(cod1HealthMasks[SLOT].phase==4);
 memset(g_clients,0,sizeof(gclient_t));
 memset(&player,0,sizeof(player));
 player.inuse=qtrue;cod1EntityGeneration[0]=1;
 player.client=g_clients;player.health=100;
 player.client->ps.stats[STAT_HEALTH]=100;
 player.client->pers.autoActivate=PICKUP_TOUCH;
 return row;
}
static int contacts(void) {
 C1NWRow row; C1CWItem item;
 if(!g_entities[SLOT].r.linked)return 1;
 /* Cod1ContactAreas adds the actor team's trigger channel to the
  * common mask. Team 4 only uses the common channel. */
 for(unsigned team=1;team<=4;++team) {
  unsigned mask=0x800000u|(team==4?0u:(0x40000u<<(team-1)));
  if(!Cod1ContactRow(SLOT,mask,&row,&item,NULL)||!row.active||row.kind!=29)return 0;
 }
 return 1;
}
static int navigation(void) {
 C1NWRow row;
 /* The only masks admitted by G_Cod1NavigationWorldBegin. */
 const unsigned masks[]={0x820011u,0x2820011u};
 for(int i=0;i<2;++i) {
  if(!Cod1NavigationInspect(SLOT,masks[i],&row,NULL)||
     (!g_entities[SLOT].inuse ? !!row.active : !row.active||row.kind!=10)||
     !Cod1NavigationInspect(SLOT,masks[i],NULL,&row))return 0;
 }
 return 1;
}
int main(void) {
 int i,n,wp,actual=0,held=0,missing=0,badContact=0,badNav=0,replaced=0,controls=0,namedWorld=0;
 gentity_t *e=g_entities+SLOT;
 load();g_gametype.integer=GT_SINGLE_PLAYER;
 n=word();
 for(i=0;i<n;++i) {
  stringfield(mapName);stringfield(targetName);
  stringfield(classname);stringfield(model);
  training=field();named=field();flags=field();count=field();
  wp=setup()->giTag;
  {
   gentity_t before;
   memcpy(&before,e,sizeof(before));
   CHECK(G_Cod1PathWeaponPickupCurrent(&ref)&&!G_Cod1PathWeaponUnlinked(&ref,&before));
   e->r.linked=qfalse;
   CHECK(!G_Cod1PathWeaponPickupCurrent(&ref)&&G_Cod1PathWeaponUnlinked(&ref,&before));
   ++cod1EntityGeneration[SLOT];CHECK(!G_Cod1PathWeaponUnlinked(&ref,&before));--cod1EntityGeneration[SLOT];
   ++cod1WeaponMaskBindings[SLOT].revision;
   CHECK(!G_Cod1PathWeaponUnlinked(&ref,&before));
   --cod1WeaponMaskBindings[SLOT].revision;
   ownedLifecycle=1;CHECK(!G_Cod1PathWeaponUnlinked(&ref,&before));ownedLifecycle=0;
   ++e->r.linkcount;CHECK(!G_Cod1PathWeaponUnlinked(&ref,&before));--e->r.linkcount;
   ++before.s.modelindex;CHECK(!G_Cod1PathWeaponUnlinked(&ref,&before));--before.s.modelindex;
   before.r.linked=qfalse;CHECK(!G_Cod1PathWeaponUnlinked(&ref,&before));before.r.linked=qtrue;
   CHECK(G_Cod1PathWeaponUnlinked(&ref,&before));
   e->r.linked=qtrue;CHECK(G_Cod1PathWeaponPickupCurrent(&ref)&&!memcmp(&before,e,sizeof(before)));
  }
  {
   int next;
   gitem_t lost=*e->item;
   gitem_t *known=e->item;
   playerState_t saved=player.client->ps;
   launches=chairs=0;
   srand(2003);next=rand();srand(2003);
   TossClientItems(&player);
   CHECK(!Drop_Item(&player,known,0,qfalse));
   CHECK(!LaunchItem(known,vec3_origin,vec3_origin));
   player.client->ps.aiChar=1;
   CHECK(!Pickup_Weapon(e,&player));
   player.client->ps.aiChar=0;
   lost.giTag=WP_NONE;e->item=&lost;
   CHECK(!CW_WeaponDef(WP_NONE)&&!Pickup_Weapon(e,&player));
   e->item=known;
   CHECK(!launches&&!chairs&&!relinked&&rand()==next&&!memcmp(&saved,&player.client->ps,sizeof(saved)));
   g_cod1MapEntities=0;
   CHECK(Drop_Item(&player,known,0,qtrue)==&donor&&launches==1&&relinked==1);
   CHECK(donor.nextthink==level.time+30000&&(donor.s.eFlags&EF_BOUNCE_HALF));
   TossClientItems(&player);CHECK(chairs==1);
   lost.giTag=WP_GARAND;e->item=&lost;e->count=1;player.client->ps.aiChar=1;
   CHECK(Pickup_Weapon(e,&player)&&COM_BitCheck(player.client->ps.weapons,WP_SNOOPERSCOPE));
   player.client->ps=saved;e->item=known;
   g_cod1MapEntities=1;g_gametype.integer=GT_TEAM;
   CHECK(LaunchItem(known,vec3_origin,vec3_origin)==&donor&&launches==2);
   TossClientItems(&player);CHECK(chairs==2);
   g_gametype.integer=GT_SINGLE_PLAYER;
   CHECK(!Drop_Item(&player,NULL,0,qfalse));
   CHECK(!LaunchItem(NULL,vec3_origin,vec3_origin));
   gitem_t *health=bg_itemlist+1;
   while(health->classname&&health->giType!=IT_HEALTH)++health;
   CHECK(health->classname&&LaunchItem(health,vec3_origin,vec3_origin)==&donor&&launches==3);
   setup();
  }
  CHECK(contacts()&&navigation());
  Touch_Item_Auto(e,&player,NULL);
  CHECK(!uses&&!events&&!freed&&!relinked&&contacts()&&navigation());
  CHECK(G_Cod1ApplyAimedPickupCandidate(&player,e,qtrue));
  CHECK(player.client->ps.serverCursorHint==HINT_WEAPON&&!uses&&!events&&!freed);
  CHECK(G_Cod1ApplyAimedPickupCandidate(&player,e,qfalse));
  CHECK(events==1&&kind==EV_ITEM_PICKUP&&uses==1&&COM_BitCheck(player.client->ps.weapons,wp));
  CHECK(player.client->pers.autoActivate==PICKUP_TOUCH);
  if(training) {
   CHECK(freed==!named);
   ++controls;
   continue;
  }
  ++actual;
  if(named)++namedWorld;
  if(!freed) { CHECK(e->r.linked&&!e->r.contents&&(e->flags&FL_NODRAW)&&relinked==1); ++missing; }
  if(!contacts())++badContact;
  if(!navigation())++badNav;
  setup();
  COM_BitSet(player.client->ps.weapons,wp);
  CHECK(G_Cod1ApplyAimedPickupCandidate(&player,e,qtrue));
  CHECK(player.client->ps.serverCursorHint==HINT_AMMO&&!uses&&!events&&!freed);
  player.client->ps.stats[STAT_COD1_MODE]|=COD1_BLOCK_AUTO_PICKUP;
  Touch_Item_Auto(e,&player,NULL);
  CHECK(!uses&&!events&&!freed&&!relinked&&contacts()&&navigation());
  player.client->ps.stats[STAT_COD1_MODE]&=~COD1_BLOCK_AUTO_PICKUP;
  Touch_Item_Auto(e,&player,NULL);
  CHECK(events==1&&kind==EV_COD1_WEAPON_AMMO_PICKUP&&uses==1);
  ++held;
  if(!freed)++missing;
  if(!contacts())++badContact;
  if(!navigation())++badNav;
  setup();reuse=1;
  CHECK(G_Cod1ApplyAimedPickupCandidate(&player,e,qfalse));
  CHECK(!freed&&uses==1&&!e->item&&e->inuse);
  if(e->r.contents!=0x4567||relinked)++replaced;
  /* Missing or stale receipts never grant permission to retire an item.
   * Deliberately keep the donor fallback observable for excluded classes. */
  for(int fault=0;fault<(named?18:14);++fault) {
   setup();
   switch(fault) {
    case 0: inCampaign=0;break;
    case 1: e->target="relay";break;
    case 2: e->wait=4;break;
    case 3: e->random=1;break;
    case 4: e->flags|=FL_DROPPED_ITEM;break;
    case 5: ownedLifecycle=1;break;
    case 6: cod1PathEntities[SLOT].present=0;break;
    case 7: cod1HealthMasks[SLOT].phase=5;break;
    case 8: cod1HealthMasks[SLOT].phase=3;break;
    case 9: ++e->s.modelindex2;break;
    case 10: ++cod1EntityGeneration[SLOT];break;
    case 11: ++cod1WeaponMaskBindings[SLOT].revision;break;
    case 12: ++cod1HealthMasks[SLOT].item.quantity;break;
    case 13: e->cod1DroppedAmmo=1;break;
    case 14: e->targetname=cod1HealthMasks[SLOT].nameText;break;
    case 15: ++cod1HealthMasks[SLOT].nameText[0];break;
    case 16: mapProfile=C1CP47_PROFILE_TRAINING;selected=0;break;
    case 17: mapProfile=C1CP47_PROFILE_US_INTRO;break;
   }
   CHECK(G_Cod1ApplyAimedPickupCandidate(&player,e,qfalse));
   CHECK(uses==1&&events==1&&!freed&&relinked==1);
  }
 }
 printf("weapons=%d defs=%d world=%d named=%d held=%d controls=%d retained=%d contactRejected=%d navigationRejected=%d replacementWrites=%d\n",
        n,CW_Count(),actual,namedWorld,held,controls,missing,badContact,badNav,replaced);
 CHECK(actual>namedWorld&&namedWorld>0&&held==actual&&controls>0);
 return !!(missing||badContact||badNav||replaced);
}
"""


def run(args, overrides=None, directory=None, data=None, expected=0):
    data = inputs(args) if data is None else data
    with tempfile.TemporaryDirectory(prefix="cod1_placed_",dir=directory) as work:
        root = Path(work)
        stage(root)
        game = root / "game"
        (game/"bg_misc.c").write_text(health.source("bg_misc.c"),encoding="utf-8")
        (game/"test.c").write_text(fixture(overrides),encoding="utf-8")
        mode = ["/Od","/Zi","/fsanitize=address"] if args.asan else ["/O2"]
        includes = ["/I"+str(base / folder) for base in (health.GAME, health.SRC)
                    for folder in ("","gsc_host","cod1_gsc")]
        cmd = ["cl","/nologo","/std:c11","/MT","/W3","/DWIN32","/DGAMEDLL","/Gy","/Gw",
               "/I.","/I../qcommon",*includes,*mode,"test.c","bg_misc.c","q_math.c","q_shared.c",
               "/link","/OPT:REF","/incremental:no"]
        subprocess.run(cmd,cwd=game,check=True)
        result = subprocess.run([game/"test.exe"],input=data,cwd=game)
        if result.returncode != expected:
            raise RuntimeError(f"unexpected pickup result {result.returncode} (expected {expected})")


if __name__=="__main__":
    parser=argparse.ArgumentParser(description=__doc__)
    source=parser.add_mutually_exclusive_group()
    source.add_argument("--main",type=Path)
    source.add_argument("--manifest",type=Path)
    parser.add_argument("--asan",action="store_true")
    run(parser.parse_args())
