"""Exercise static ammo and linked weapons through GAME navigation and contact reads."""
import argparse
from pathlib import Path
import subprocess
import tempfile

ROOT = Path(__file__).resolve().parents[2]
GAME = ROOT / "tools/source-revisions/campaign/src/game"
SRC = ROOT / "src/game"


def source():
    def read(name):
        path = GAME / name
        return (path if path.exists() else SRC / name).read_text(encoding="utf-8")

    def part(text, start, end):
        pos = text.index(start)
        return text[pos:text.index(end, pos)]

    def routine(text, start):
        return part(text, start, "\n}") + "\n}\n"

    owner = read("gsc_host/g_cod1_entity_host.c")
    frame = read("g_main.c")
    pickup = read("g_items.c")
    life = read("gsc_host/g_cod1_item_lifecycle.inc")
    links = read("gsc_host/g_cod1_entity_links.inc")
    item = read("gsc_host/g_cod1_contact_item.inc")
    delete = read("gsc_host/g_cod1_entity_delete_item.inc")
    nav = read("g_cod1_navigation_world.inc")
    area = read("g_cod1_contact_world.inc")
    compiled = read("bg_cod1_item_precache.h")
    inventory = read("gsc_host/g_cod1_ammo_inventory.inc")
    registry = read("bg_cod1_ammo_registry.h")
    header = read("g_cod1_entity_host.h")
    pieces = {
        "TREE": part(header, "typedef struct {\n    cod1SpatialActorKey_t key;", "} GscTreeModel;") + "} GscTreeModel;",
        "TAG": part(links, "typedef struct {\n    GscTreeModel model;", "static C1LinkTag cod1LinkTags"),
        "MODEL": routine(links, "static int EntityLinkModelCurrent("),
        "ATTACHED": routine(links, "static int ScriptItemAttached("),
        "CAR": (routine(registry, "static int CAR_Overlap(") +
                routine(registry, "static int CAR_StorageProtected(") +
                routine(registry, "static int CAR_Output(")),
        "BUFFERS": (part(inventory, "static int AmmoInventoryRange(", "/* A pool identifies") +
                    part(life, "int G_Cod1ItemLifecycleStorageProtected(", "static void LiveItemError(") +
                    part(links, "static int EntityLinkPrivate(", "static int EntityLinkSame(")),
        "DESCRIPTORS": part(compiled, "typedef struct {", "} cod1ItemDescriptor_t;") + "} cod1ItemDescriptor_t;",
        "LIFETIME": routine(owner, "int G_Cod1EntitySameAllocation( const") +
                    routine(owner, "int G_Cod1EntityCapture( const"),
        "LINK": part(links, "typedef struct {GscEntityRef owner,parent;", "/* Owned by the same edge"),
        "LINKFUN": part(links, "static int EntityLinkSame(", "static int ScriptMotionParent("),
        "RECORD": part(life, "typedef struct {", "} Cod1LiveItem;") + "} Cod1LiveItem;",
        "BODY": routine(life, "static int LiveItemFinite(") +
                part(life, "static int LiveItemRefEqual(", "static int LiveItemOriginalOwner(") +
                part(life, "int G_Cod1ItemLifecycleOwns(", "static int LiveItemBodyWithCurrentRegistry(") +
                routine(life, "static int LiveItemBodyWithCurrentRegistry(") +
                routine(life, "static int ScriptItemBodyChecked(") +
                routine(life, "static int ScriptItemBody(") +
                routine(life, "static int LiveItemClass(") +
                routine(life, "static void LiveItemPose(") +
                routine(life, "static int LiveItemInstall(") +
                routine(life, "int G_Cod1ItemLifecycleSpawn("),
        "READER": item[item.index('#include "../g_cod1_contact_world.h"'):].split("\n", 1)[1],
        "DELETE": part(delete, "typedef struct {", "static int DeleteItemBefore("),
        "VISIBILITY": (routine(owner, "static int ScriptItemVisibilityCurrent(") +
                       routine(owner, "static int ScriptItemSetVisible(const GscEntityRef *ref,") +
                       routine(owner, "int G_Cod1ScriptItemHiddenPickup(") +
                       routine(owner, "static int EntitySetVisible(") +
                       routine(life, "static int LiveItemLinkUnchanged(") +
                       routine(life, "static int LiveItemSetPose(") +
                       part(frame, "static void G_RunFrameEntity(", "// RF, if this entity is attached") + "}\n"),
        "AIM": (part(pickup, "static int G_Cod1PickupFiniteBounds(", "\n#endif") +
                routine(pickup, "static gentity_t *G_Cod1AimedPickupItem(") +
                routine(pickup, "qboolean G_Cod1ApplyAimedPickupCandidate(")),
        "AMMO": (part(nav, "typedef struct {uint64_t selection,registry;GscEntityRef ref;unsigned nextSlot;}", "static struct {uint64_t serial,receipt,epoch;") +
                 "static struct {int busy,cancelled,count,now;uint64_t epoch;C1NWAmmoRead ammo;} cod1NavigationWorld;\n" +
                 routine(nav, "static uint64_t C1NW_AmmoNext(") +
                 routine(nav, "static unsigned C1NW_AmmoTarget(") +
                 routine(nav, "int G_Cod1NavigationAmmoClaim(") +
                 routine(nav, "int G_Cod1NavigationFirstItemClaim(")),
        "NAV": part(nav, " else if(e->s.eType==ET_ITEM && !e->cod1DroppedAmmo", " else if(G_Cod1ActorPathRead("),
        "CONTACT": part(area, "static int Cod1ContactRow(", " if(r->present&&r->birth==3"),
    }
    text = FIXTURE
    for name, value in pieces.items():
        text = text.replace("@" + name + "@", value)
    return text


FIXTURE = r"""
#include <assert.h>
#include <stdint.h>
#include <stdio.h>
#include <string.h>
#include "g_local.h"
#include "cod1_precache.h"
#include "cod1_spatial.h"
#include "bg_cod1_weapondef.h"
#include "bg_cod1_entity_link_math.h"
typedef struct {uint64_t epoch;unsigned slot,generation;} GscEntityRef;
typedef struct {int unused;} cod1ActorLease_t;
#include "g_cod1_contact_world.h"
#define COD1_ITEM_COUNT 70
#define COD1_AMMO_REGISTRY_BINDINGS 2
#define SLOT 513
@DESCRIPTORS@
typedef struct {int itemIndex,weaponIndex,clipOnly;} cod1AmmoRegistryBinding_t;
typedef struct {
 int weaponCount;unsigned registryRevision;
 cod1AmmoRegistryBinding_t bindings[2];
 struct {int familyRoot;struct {int clipOnly;}pickup;}weapons[49];
}cod1AmmoRegistryReceipt_t;
typedef struct {int dummy;}cod1ItemLifecycleServices_t;
@RECORD@
@TREE@
@TAG@
typedef struct {GscEntityRef owner;GscTreeModel tree;int loading,releasing,editing;} ScriptModelThreadOwner;
static ScriptModelThreadOwner scriptModelThreads[MAX_GENTITIES];
static C1LinkTag cod1LinkTags[MAX_GENTITIES];
static unsigned cod1EntityGeneration[MAX_GENTITIES],cod1EntityRetired[MAX_GENTITIES],cod1EntityLinkHeads[MAX_GENTITIES];
static GscEntityRef cod1EntityLinkParents[MAX_GENTITIES];
static int cod1EntityActive=1,cod1EntityLinkBusy,cod1ActorByEntity[MAX_GENTITIES],cod1SentientByEntity[MAX_GENTITIES];
static uint64_t cod1EntityEpoch=1,cod1LiveItemSerial=2;
static int registryCurrent=1,links,checks,reentered;
static struct {int selected;uint64_t epoch,serial;cod1AmmoRegistryReceipt_t registry;
 cod1ItemLifecycleServices_t services;Cod1LiveItem rows[MAX_GENTITIES];} cod1LiveItems;
static struct {int active,hasItem,count;const char *sourceClass;size_t sourceClassBytes;char sourceClassCopy[64];
 const float *sourceVector;vec3_t sourceVectorCopy;
 const GscEntityRef *sourceItem;
 struct {void *user;int (*script_register)(void*,int,int,uintptr_t,int);
 int (*floor_trace)(void*,int,const float*,const float*,const float*,float*,int*);}services;}cod1LiveItemGuard;
level_locals_t level;
gentity_t g_entities[MAX_GENTITIES];
gitem_t bg_itemlist[MAX_ITEMS];
int bg_numItems=32;
vec3_t vec3_origin;
@LIFETIME@
@LINK@
static C1EntityLink cod1EntityLinks[MAX_GENTITIES];
@LINKFUN@
static int CI_Descriptor(int i,cod1ItemDescriptor_t*d){
 if(i==43){
  memset(d,0,sizeof(*d));d->index=i;d->type=d->dynamic=1;d->weapon_index=42;
  strcpy(d->classname,"weapon_stielhandgranate");return 1;
 }
 if(i<65||i>66)return 0;
 const cod1ItemStatic_t*x=cod1ItemCompiled+i;
 memset(d,0,sizeof(*d));d->index=i;d->type=x->type;d->weapon_index=-1;d->quantity=x->quantity;
 strcpy(d->classname,x->classname);strcpy(d->models[0],x->model0);d->model_present[0]=1;return 1;
}
/* Use actual inventory and alias checks. Stand-ins for unrelated owners
 * below only provide address ranges. The native table and DObj APIs are
 * observed here, so no asset loading or external callbacks are required. */
static gclient_t client;
static int tableCount=48,missing=-1,tableReads,registryReads,rangeReads,scriptReads,vehicleReads;
static int scriptOk=1,vehicleOk=1;
static cwDef_t defs[CW_MAX_DEFS];
static GscTreeModel vehicleModel;
static const C1CWItem empty;
int CW_Count(void){return tableCount;}
const cwDef_t *CW_Get(int i){
 ++tableReads;assert(i>=0&&i<CW_MAX_DEFS);
 return i==missing?NULL:&defs[i];
}
static unsigned cwRevision=2;
unsigned CW_RegistryRevision(void){return cwRevision;}
static int carCurrentCache,cod1PreparedItems,cod1PreparedBegin,cod1PreparedItemSerial;
static int cod1AmmoInventoryGuard,cod1AmmoInventorySerial,cod1PlayerFreezeOwners[1];
static int cod1PlayerNativeBusy,cod1PlayerNativeCancelled,cod1EntityLinkCancelled;
static int cod1PlayerBinding[1],entityVisits[1];
typedef int GscPlayerNativeHost;
typedef int GscEntityLinkHost;
static GscPlayerNativeHost playerHost;
static GscEntityLinkHost linkHost;
#define G_Cod1PlayerNativeHost() (&playerHost)
#define G_Cod1EntityLinkHost() (&linkHost)
@CAR@
#define ActorOverlap CAR_Overlap
static int G_Cod1EntityStorageProtected(const void *p,size_t n){
 ++rangeReads;
 return CAR_Overlap(p,n,g_entities,sizeof(g_entities));
}
@BUFFERS@
static int G_Cod1ScriptTreeCurrent(const GscEntityRef *q,const GscTreeModel *tree){
 ++scriptReads;
 return scriptOk&&tree==&scriptModelThreads[q->slot].tree&&EntityLinkSame(q,&scriptModelThreads[q->slot].owner);
}
#define G_Cod1VehicleBodyTag(...) 0
static int G_Cod1VehicleScriptTree(const GscEntityRef *q,GscTreeModel *tree){
 ++vehicleReads;
 if(!vehicleOk||q->slot!=vehicleModel.key.slot||q->generation!=vehicleModel.key.generation)return 0;
 *tree=vehicleModel;return 1;
}
@MODEL@
#define CAR_Current(r) (++registryReads,registryCurrent)
#define CW_WeaponRoot(w) ((w)==WP_GRENADE_LAUNCHER?42:-1)
#define LiveItemMap() 1
#define AmmoCandidateOwned(ref) 0
#define ItemPreparedMutation() 1
#define ScriptItemService() 1
#define ScriptItemClass(...) (-1)
/* Only static ammunition is requested here. A health resource query
 * or a commit on this path would indicate cross-class dispatch. */
#define ScriptHealthClass(n,r) (strncmp(n,"item_health",11)?-1:(abort(),0))
#define LiveItemModelResource(...) (abort(),0)
#define G_Cod1ScriptHealthInstall(...) (abort(),0)
#define G_Cod1ScriptHealthBody(...) (abort(),0)
#define LiveItemCurrent(p) ((p)->active)
#define LiveItemBegin(a,b) (cod1LiveItemGuard.active=1)
#define LiveItemEnd() (cod1LiveItemGuard.active=0)
#define LiveItemError(...) ((void)0)
#define LiveItemResourceCurrent(r) 1
#define ItemPreparedInstall(...) 1
#define ItemPreparedInstalledCurrent(r) 1
#define ActorOwnerAllowed(...) 1
@ATTACHED@
static int ScriptItemLinkBorn(const GscEntityRef*r){abort();return 0;}
static int touches;
void G_Cod1ItemLifecycleTouch(gentity_t*a,gentity_t*b,trace_t*c){
 assert(a==g_entities+SLOT&&b==g_entities&&c&&b->client==&client);
 assert(client.pers.autoActivate==PICKUP_FORCE);
 ++touches; /* Only observe which callback the real selector dispatched. */
}
void G_Cod1ItemLifecycleUse(gentity_t*a,gentity_t*b,gentity_t*c){abort();}
qboolean G_EntitiesFree(void){return qtrue;}
char *G_NewString(const char*s){static char name[64];strcpy(name,s);return name;}
void G_FreeEntity(gentity_t*e){e->inuse=qfalse;}
gentity_t *G_Spawn(void){
 gentity_t*e=g_entities+SLOT;
 assert(!e->inuse);memset(e,0,sizeof(*e));e->s.number=SLOT;e->inuse=qtrue;
 ++cod1EntityGeneration[SLOT];return e;
}
int G_Cod1ContactItemRead(const GscEntityRef*,C1CWItem*);
void trap_LinkEntity(gentity_t*e){
 GscEntityRef now;C1CWItem receipt;
 assert(G_Cod1EntityCapture(e,&now)&&cod1LiveItems.rows[SLOT].entity.generation==now.generation);
 e->r.linked=qtrue;links++;
 assert(!G_Cod1ContactItemRead(&now,&receipt));
 receipt=G_Cod1ContactItemValue(now);assert(!memcmp(&receipt,&empty,sizeof(receipt)));reentered++;
}
static int LiveItemResource(Cod1LiveItem*r){
 r->itemIndex=28;r->itemRow=(uintptr_t)(bg_itemlist+28);r->modelSlot=2;
 r->resource.version=COD1_MODEL_RESOURCE_REFERENCE_VERSION;r->resource.bytes=sizeof(r->resource);
 r->resource.operation=COD1_MODEL_RESOURCE_VALIDATE;r->resource.scene=23;r->resource.slot=8;
 strcpy(r->resource.name,r->descriptor.models[0]);return 1;
}
static int floorTrace(void*p,int i,const float*o,const float*mins,const float*maxs,float*out,int*g){
 assert(i==SLOT&&mins[2]==0&&maxs[2]==2);memcpy(out,o,12);*g=ENTITYNUM_WORLD;return 1;
}
@BODY@
@READER@
@DELETE@
#define COD1_GSC_TEST_WIP 1
#define EntityValidate(u,r) G_Cod1EntitySameAllocation(r)
#define EntityVisibilityEligible(e) (abort(),0)
#define EntityVisibilityPlaced(r) (abort(),0)
#define EntityVisibilityActor(r) (abort(),0)
#define GscEntityExecutionCertificate int
#define G_Cod1VehicleThreadRead(r,c) (abort(),0)
#define G_Cod1VehicleBodyPublished(r) (abort(),0)
#define EntityError(...) ((void)0)
@VISIBILITY@
#undef GscEntityExecutionCertificate
/* A single isolated, on-axis candidate. Leave geometry, capacity and trace
 * as independent inputs to the actual selection and application routines. */
vmCvar_t g_gametype;
static int blocked,capacity=1;
static void aimTrace(trace_t *t){
 memset(t,0,sizeof(*t));t->fraction=blocked?0.f:1.f;
 t->entityNum=blocked?ENTITYNUM_WORLD:ENTITYNUM_NONE;
}
#define G_Cod1UseSelectionReady(p) 1
#define G_Cod1UseSelectionStable(p) 1
#define G_Cod1GscTestUseSelectionActive() 1
#define G_Cod1UseSelectionReject() abort()
#define AngleVectors(v,f,r,u) VectorSet(f,1,0,0)
#define CalcMuzzlePointForActivate(p,f,r,u,eye) VectorClear(eye)
#define trap_EntitiesInBox(a,b,indices,n) ((indices)[0]=SLOT,1)
#define trap_Trace(t,...) aimTrace(t)
#define CW_WeaponDef(w) ((w)==WP_GRENADE_LAUNCHER)
#define CW_PickupSlot(...) 1
#define G_Cod1NativeHealthItem(...) (abort(),0)
#define BG_CanItemBeGrabbed(...) capacity
#define COM_BitCheck(...) 0
#define VectorNormalize(d) ((d)[0]==32.f?((d)[0]=1.f,32.f):(abort(),0.f))
@AIM@

typedef struct {GscEntityRef entity;int present,birth;}C1PathEntityRecord;
static C1PathEntityRecord cod1PathEntities[MAX_GENTITIES];
typedef struct {GscEntityRef ref;int kind,active;unsigned nativeContents;uint64_t itemSelection,itemSerial;
 entityShared_t shape;entityState_t state;}C1NWRow;
enum {C1NW_SCRIPT_ITEM=21,C1CW_IMMEDIATE_ITEM=14};
#define G_Cod1ContactDropRead(...) 0
@CONTACT@
 return 0;
}
@AMMO@
static int navigationRun(unsigned slot,unsigned mask,C1NWRow*out,C1NWAmmoRead*walk){
 C1NWAmmoRead ammo={0};
 C1PathEntityRecord*r=cod1PathEntities+slot;gentity_t*e=g_entities+slot;C1NWRow v={0};
 if(walk)ammo=*walk;
 if(!G_Cod1EntityCapture(e,&v.ref))return 0;
 if(!v.ref.generation)return 0;
@NAV@
 else return 0;
 *out=v;if(walk)*walk=ammo;return 1;
}
static int navigation(unsigned slot,unsigned mask,C1NWRow*out){
 return navigationRun(slot,mask,out,NULL);
}
static void deny(GscEntityRef ref){
 C1CWItem item,old;
 memset(&item,0x55,sizeof(item));old=item;
 assert(!G_Cod1ContactItemRead(&ref,&item)&&!memcmp(&old,&item,sizeof(item)));
 item=G_Cod1ContactItemValue(ref);assert(!memcmp(&item,&empty,sizeof(item)));checks++;
}
/* The public API keeps the complete alias fence. The local observation
 * has no inbound or outbound pointer, but still walks every definition. */
static C1CWItem agree(GscEntityRef ref){
 C1CWItem item,value;
 int before=registryReads;
 tableReads=rangeReads=0;
 assert(G_Cod1ContactItemRead(&ref,&item));
 assert(item.selection&&item.serial&&registryReads==before+1);
 assert(tableReads==3*tableCount&&rangeReads==3);
 tableReads=rangeReads=0;
 value=G_Cod1ContactItemValue(ref);
 assert(!memcmp(&item,&value,sizeof(item))&&registryReads==before+2);
 assert(tableReads==tableCount&&!rangeReads);
 return value;
}
/* Both slot owners still authorize every read. Only the complete CW
 * registry walk can be shared inside one uninterrupted sweep. */
static void staticRun(GscEntityRef ref){
 C1NWRow row;C1NWAmmoRead run,valid;
 enum { END=SLOT+3 };
 const int oldCount=level.num_entities;
 const uint64_t oldSerial=cod1LiveItemSerial;
 unsigned m,i;
 level.num_entities=END+1;
 cod1NavigationWorld.epoch=ref.epoch;cod1NavigationWorld.busy=1;
 cod1NavigationWorld.now=level.time;cod1NavigationWorld.count=level.num_entities;
 for(i=SLOT+1;i<=END;i++){
  Cod1LiveItem*r=cod1LiveItems.rows+i;
  *r=cod1LiveItems.rows[SLOT];r->entity.slot=i;r->serial=++cod1LiveItemSerial;
  cod1EntityGeneration[i]=ref.generation;
  g_entities[i]=g_entities[SLOT];g_entities[i].s.number=i;
 }
 for(m=0;m<2;m++){
  const unsigned mask=m?0x2820011:0x820011;
  for(unsigned pass=0;pass<3;pass++){
   int before=registryReads;
   run=(C1NWAmmoRead){0};tableReads=0;
   for(i=SLOT;i<=END;i++){
    assert(navigationRun(i,mask,&row,&run)&&row.itemSerial==cod1LiveItems.rows[i].serial);
    assert(registryReads==before+1&&tableReads==(int)(i-SLOT+1)*tableCount);
    assert(!cod1NavigationWorld.ammo.selection);
   }
   assert(navigation(SLOT,mask,&row)&&registryReads==before+2);
  }
  run=(C1NWAmmoRead){0};
  assert(navigationRun(SLOT,mask,&row,&run)&&run.selection);valid=run;
  /* A fresh sweep revalidates the registry even with identical counters.
   * A different owner or publication cannot redeem the preceding run. */
  registryCurrent=0;
  assert(!navigation(SLOT,mask,&row));
  run.selection++;
  assert(!navigationRun(SLOT+1,mask,&row,&run)&&!cod1NavigationWorld.ammo.selection);
  run=valid;run.registry++;
  assert(!navigationRun(SLOT+1,mask,&row,&run)&&!cod1NavigationWorld.ammo.selection);
  run=valid;++cwRevision;
  assert(!navigationRun(SLOT+1,mask,&row,&run)&&!cod1NavigationWorld.ammo.selection);
  --cwRevision;--tableCount;
  assert(!navigationRun(SLOT+1,mask,&row,&run)&&!cod1NavigationWorld.ammo.selection);
  ++tableCount;
  run=valid;cod1NavigationWorld.cancelled=1;
  assert(!navigationRun(SLOT+1,mask,&row,&run));
  cod1NavigationWorld.cancelled=0;cod1NavigationWorld.busy=0;
  assert(!navigationRun(SLOT+1,mask,&row,&run));cod1NavigationWorld.busy=1;
  ++cod1NavigationWorld.epoch;assert(!navigationRun(SLOT+1,mask,&row,&run));--cod1NavigationWorld.epoch;
  ++cod1NavigationWorld.now;assert(!navigationRun(SLOT+1,mask,&row,&run));--cod1NavigationWorld.now;
  ++cod1NavigationWorld.count;assert(!navigationRun(SLOT+1,mask,&row,&run));--cod1NavigationWorld.count;
  run=valid;++run.ref.epoch;assert(!navigationRun(SLOT+1,mask,&row,&run));
  run=valid;++run.ref.generation;assert(!navigationRun(SLOT+1,mask,&row,&run));
  run=valid;assert(!navigationRun(SLOT,mask,&row,&run));
  for(i=0;i<5;i++){
   gentity_t e=g_entities[SLOT];
   C1PathEntityRecord p={0};
   run=valid;
   if(!i)e.s.eType=ET_GENERAL;
   if(i==1)e.neverFree=1;
   if(i==2)e.cod1DroppedAmmo=1;
   if(i==3)e.r.contents=0;
   GscEntityRef next=ref;++next.slot;
   if(i==4){p.present=1;p.entity=next;}
   assert(!C1NW_AmmoNext(&run,&e,&p,&next)&&!run.selection);
   assert(!navigationRun(SLOT+1,mask,&row,&run));
  }
  /* An alternative terminal handler consumes the preceding eligibility
   * even when it never dispatches the contact reader. */
  {
   GscEntityRef next=ref;C1PathEntityRecord p={0};
   ++next.slot;run=valid;
   assert(C1NW_AmmoNext(&run,g_entities+next.slot,&p,&next)&&!run.selection);
   assert(!navigationRun(SLOT+2,mask,&row,&run));
  }
  registryCurrent=1;
  run=valid;missing=tableCount-1;assert(!navigationRun(SLOT+1,mask,&row,&run));
  missing=-1;assert(!cod1NavigationWorld.ammo.selection);
  ++g_entities[SLOT+1].count;
  assert(!navigationRun(SLOT+1,mask,&row,&run));--g_entities[SLOT+1].count;
  ++cod1EntityGeneration[SLOT+1];
  assert(!navigationRun(SLOT+1,mask,&row,&run));--cod1EntityGeneration[SLOT+1];
  ++cod1LiveItems.rows[SLOT+1].descriptor.index;
  assert(!navigationRun(SLOT+1,mask,&row,&run));--cod1LiveItems.rows[SLOT+1].descriptor.index;
  cod1EntityLinkHeads[SLOT+1]=1;
  assert(!navigationRun(SLOT+1,mask,&row,&run));cod1EntityLinkHeads[SLOT+1]=0;
  cod1LiveItemGuard.active=1;
  assert(!navigationRun(SLOT+1,mask,&row,&run));cod1LiveItemGuard.active=0;
  assert(!cod1NavigationWorld.ammo.selection);
  /* An immediate weapon can never redeem a static ammunition proof. */
  {
   Cod1LiveItem*r=cod1LiveItems.rows+SLOT+1;
   gentity_t*e=g_entities+SLOT+1;
   const Cod1LiveItem saved=*r;
   const int before=registryReads;
   assert(CI_Descriptor(43,&r->descriptor));e->classname=r->descriptor.classname;
   e->r.mins[2]=-1;e->r.maxs[2]=1;r->immediate=1;
   cod1EntityLinks[SLOT+1].owner=r->entity;
   run=valid;registryCurrent=0;
   assert(!navigationRun(SLOT+1,mask,&row,&run)&&registryReads==before+1);
   registryCurrent=1;
   assert(navigationRun(SLOT+1,mask,&row,&run)&&registryReads==before+2&&!run.selection);
   assert(navigationRun(SLOT+2,mask,&row,&run)&&registryReads==before+3&&run.selection);
   *r=saved;*e=g_entities[SLOT];e->s.number=SLOT+1;
   memset(cod1EntityLinks+SLOT+1,0,sizeof(C1EntityLink));
  }
  /* A proof belongs to exactly one addressable allocation. */
  valid.ref=ref;
  cod1NavigationWorld.ammo=valid;
  ++ref.generation;
  assert(!G_Cod1NavigationAmmoClaim(&ref,valid.selection,valid.registry));
  --ref.generation;
  assert(!G_Cod1NavigationAmmoClaim(&ref,valid.selection,valid.registry));
  cod1NavigationWorld.ammo=valid;
  assert(G_Cod1NavigationAmmoClaim(&ref,valid.selection,valid.registry));
  assert(!G_Cod1NavigationAmmoClaim(&ref,valid.selection,valid.registry));
 }
 for(i=SLOT+1;i<=END;i++){
  memset(cod1LiveItems.rows+i,0,sizeof(cod1LiveItems.rows[i]));
  memset(g_entities+i,0,sizeof(g_entities[i]));cod1EntityGeneration[i]=0;
 }
 level.num_entities=oldCount;cod1LiveItemSerial=oldSerial;
 cod1NavigationWorld.busy=0;
 puts("PASS four static items, two masks, fresh registry per sweep, one-shot offer and stale owners");
}
static void named(GscEntityRef ref){
 enum { PARENT=SLOT-2, SIBLING=SLOT-1 };
 C1EntityLink *edge=cod1EntityLinks+SLOT,*other=cod1EntityLinks+SIBLING;
 C1LinkTag *tag=cod1LinkTags+SLOT;
 ScriptModelThreadOwner *thread=scriptModelThreads+PARENT;
 GscEntityRef parent={1,PARENT,8},sibling={1,SIBLING,7},bad;
 C1CWItem expected,item;
 int i,before;
 C1NWRow row;
 gentity_t *e=g_entities+SLOT;
 before=registryReads;
 assert(!G_Cod1ContactItemRead(NULL,&item)&&!G_Cod1ContactItemRead(&ref,NULL));
 item=empty;item.parent=ref;
 assert(!G_Cod1ContactItemRead(&item.parent,&item)&&EntityLinkSame(&item.parent,&ref));
 assert(!G_Cod1ContactItemRead(&cod1LiveItems.rows[SLOT].entity,&item));
 assert(!G_Cod1ContactItemRead(&ref,(C1CWItem*)defs));
 assert(!G_Cod1ContactItemRead(&ref,(C1CWItem*)cod1LinkTags));
 assert(!G_Cod1ContactItemRead(&ref,(C1CWItem*)g_entities));
 level.clients=NULL;deny(ref);level.clients=&client;
 level.maxclients=0;deny(ref);level.maxclients=MAX_CLIENTS+1;deny(ref);level.maxclients=1;
 missing=47;deny(ref);missing=-1;
 tableCount=CW_MAX_DEFS+1;deny(ref);tableCount=-1;deny(ref);tableCount=48;
 bad=ref;bad.slot=MAX_CLIENTS-1;deny(bad);bad.slot=ENTITYNUM_MAX_NORMAL;deny(bad);
 bad.slot=UINT32_MAX;deny(bad);bad=ref;bad.epoch++;deny(bad);
 assert(before==registryReads);
 g_entities[PARENT].s.number=PARENT;g_entities[PARENT].inuse=qtrue;cod1EntityGeneration[PARENT]=8;
 g_entities[SIBLING].s.number=SIBLING;g_entities[SIBLING].inuse=qtrue;cod1EntityGeneration[SIBLING]=7;
 edge->parent=other->parent=cod1EntityLinkParents[PARENT]=parent;
 edge->next=SIBLING+1;other->owner=sibling;
 cod1EntityLinkHeads[PARENT]=SLOT+1;
 edge->local[0]=edge->local[4]=edge->local[8]=1;
 edge->local[9]=32;edge->local[10]=-2;edge->local[11]=0.5f;
 e->s.pos.trType=e->s.apos.trType=TR_INTERPOLATE;
 expected=agree(ref);
 assert(!expected.named&&expected.first==SLOT+1&&expected.next==SIBLING+1);
 assert(!memcmp(expected.local,edge->local,sizeof(expected.local))&&EntityLinkSame(&expected.parent,&parent));
 tag->model.key.slot=PARENT;tag->model.key.generation=8;tag->model.key.epoch=1;
 tag->model.key.lease=33;tag->model.revision=87;tag->model.topology=9;
 tag->index=14;strcpy(tag->name,"tag_test");edge->named=1;
 thread->owner=parent;thread->tree=tag->model;
 expected=agree(ref);
 assert(expected.named&&expected.model==33&&expected.revision==87&&expected.tag==14);
 assert(!memcmp(expected.name,tag->name,sizeof(expected.name))&&scriptReads==2&&!vehicleReads);
 assert(navigation(SLOT,0x2820011u,&row)&&row.itemSelection==expected.selection&&row.itemSerial==expected.serial);
 assert(scriptReads==3);
 before=registryReads;
 assert(!navigation(SLOT,CONTENTS_ITEM,&row)&&!navigation(SLOT,0x40000u,&row));
 assert(before==registryReads&&scriptReads==3);
#define REFUSE(field,value) do {int oldValue=(field);(field)=(value);deny(ref);(field)=oldValue;}while(0)
 REFUSE(cod1EntityRetired[PARENT],1);REFUSE(cod1EntityRetired[SIBLING],1);
 REFUSE(cod1EntityGeneration[PARENT],9);REFUSE(cod1EntityGeneration[SIBLING],8);
 REFUSE(edge->parent.generation,9);REFUSE(cod1EntityLinkParents[PARENT].generation,7);
 REFUSE(other->parent.generation,7);REFUSE(other->owner.slot,SLOT);
 REFUSE(cod1EntityLinkHeads[PARENT],SIBLING+1);REFUSE(edge->next,MAX_GENTITIES+1);
 REFUSE(other->next,SLOT+1);REFUSE(edge->named,2);REFUSE(edge->brushIndex,1);
 REFUSE(tag->index,-1);REFUSE(tag->name[0],0);
 for(i=0;i<12;++i){float oldValue=edge->local[i];edge->local[i]=NAN;deny(ref);edge->local[i]=oldValue;}
 memset(tag->name,'a',sizeof(tag->name));deny(ref);memcpy(tag->name,expected.name,sizeof(tag->name));
 assert(scriptReads==3);
 REFUSE(scriptOk,0);assert(scriptReads==5);
 REFUSE(thread->owner.generation,7);REFUSE(thread->tree.revision,88);REFUSE(tag->model.key.lease,35);
 assert(scriptReads==11);
 thread->tree.revision=tag->model.revision=88;
 item=agree(ref);assert(item.revision==88&&expected.revision==87);
 tag->vehicle=1;vehicleModel=tag->model;
 item=agree(ref);assert(vehicleReads==2&&scriptReads==13&&item.revision==88);
 REFUSE(vehicleOk,0);REFUSE(vehicleModel.topology,44);assert(vehicleReads==6&&scriptReads==13);
 REFUSE(cod1LiveItems.rows[SLOT].serial,0);REFUSE(cod1LiveItems.serial,0);
 REFUSE(cod1EntityLinkBusy,1);REFUSE(cod1LiveItemGuard.active,1);
 assert(vehicleReads==6);
 assert(navigation(SLOT,0x2820011u,&row)&&vehicleReads==7);
#undef REFUSE
}
static void rejectVisibility(GscEntityRef q){
 gentity_t *e=g_entities+SLOT,before=*e;
 Cod1LiveItem saved=cod1LiveItems.rows[SLOT];
 assert(!EntitySetVisible(NULL,&q,1,NULL,0));
 assert(!EntitySetVisible(NULL,&q,0,NULL,0));
 assert(!memcmp(&before,e,sizeof(before))&&!memcmp(&saved,cod1LiveItems.rows+SLOT,sizeof(saved)));
}
static void scriptVisibility(GscEntityRef ref,GscEntityRef old){
 gentity_t *e=g_entities+SLOT,*p=g_entities,expected=*e;
 Cod1LiveItem *r=cod1LiveItems.rows+SLOT;
 Cod1DeleteItem snap;
 C1NWRow nav;
 vec3_t point={32,0,0};
 int previousLinks=links;
 rejectVisibility(old);
 assert(!EntitySetVisible(NULL,&ref,2,NULL,0));
 e->flags|=FL_NODRAW;rejectVisibility(ref);deny(ref);e->flags&=~FL_NODRAW;
 e->s.eFlags|=EF_NODRAW;rejectVisibility(ref);deny(ref);e->s.eFlags&=~EF_NODRAW;
 assert(!memcmp(e,&expected,sizeof(expected)));
 assert(EntitySetVisible(NULL,&ref,0,NULL,0)&&EntitySetVisible(NULL,&ref,0,NULL,0));
 expected.flags|=FL_NODRAW;
 assert(!memcmp(e,&expected,sizeof(expected))&&links==previousLinks&&!touches);
 assert(r->scriptHidden&&!r->snapshotHidden&&G_Cod1ScriptItemHiddenPickup(e));
 assert(LiveItemSetPose(&ref,point,0,NULL,0)&&links==previousLinks+1);
 assert(!memcmp(e->r.currentOrigin,point,sizeof(point))&&ScriptItemBody(&ref));
 named(ref); /* Current script parent, then vehicle model and named tag. */
 assert(DeleteItemCapture(&ref,&snap)&&snap.link.named);
 G_RunFrameEntity(SLOT,e);
 assert((e->s.eFlags&EF_NODRAW)&&r->snapshotHidden&&ScriptItemBody(&ref));
 assert(DeleteItemCapture(&ref,&snap)&&navigation(SLOT,0x2820011u,&nav));
 p->s.number=0;p->inuse=qtrue;p->client=&client;p->health=100;cod1EntityGeneration[0]=1;
 g_gametype.integer=GT_SINGLE_PLAYER;client.pers.autoActivate=PICKUP_ACTIVATE;
 VectorCopy(point,e->r.absmin);VectorCopy(point,e->r.absmax);
 assert(G_Cod1AimedPickupItem(p,0,NULL)==e&&G_Cod1ApplyAimedPickupCandidate(p,e,qtrue));
 assert(client.ps.serverCursorHint==HINT_WEAPON&&!touches);
 blocked=1;assert(!G_Cod1AimedPickupItem(p,0,NULL));blocked=0;
 capacity=0;assert(!G_Cod1AimedPickupItem(p,0,NULL)&&!G_Cod1ApplyAimedPickupCandidate(p,e,qfalse));capacity=1;
#define REJECT_USE(cell,value) do {int save=(cell);(cell)=(value);rejectVisibility(ref); \
 assert(!G_Cod1ScriptItemHiddenPickup(e)&&!G_Cod1AimedPickupItem(p,0,NULL)); \
 assert(!G_Cod1ApplyAimedPickupCandidate(p,e,qfalse)&&!touches);(cell)=save;}while(0)
 REJECT_USE(cod1LiveItemGuard.active,1);REJECT_USE(cod1EntityLinkBusy,1);
 REJECT_USE(cod1EntityGeneration[SLOT],ref.generation+1);REJECT_USE(registryCurrent,0);
 REJECT_USE(e->r.contents,0);REJECT_USE(e->r.linked,0);REJECT_USE(e->r.svFlags,e->r.svFlags|SVF_NOCLIENT);
 REJECT_USE(e->cod1DroppedAmmo,1);REJECT_USE(e->flags,e->flags|FL_DROPPED_ITEM);
 REJECT_USE(e->s.eFlags,e->s.eFlags&~EF_NODRAW);REJECT_USE(e->s.modelindex2,0);
 REJECT_USE(r->consumed,1);REJECT_USE(r->immediate,0);REJECT_USE(r->descriptor.dynamic,0);
 REJECT_USE(r->scriptHidden,0);REJECT_USE(r->snapshotHidden,0);REJECT_USE(vehicleOk,0);
 REJECT_USE(cod1EntityGeneration[snap.link.parent.slot],snap.link.parent.generation+1);
#undef REJECT_USE
 assert(G_Cod1ApplyAimedPickupCandidate(p,e,qfalse)&&touches==1);
 assert(client.pers.autoActivate==PICKUP_ACTIVATE);
 assert(EntitySetVisible(NULL,&ref,1,NULL,0)&&EntitySetVisible(NULL,&ref,1,NULL,0));
 assert(!(e->flags&FL_NODRAW)&&(e->s.eFlags&EF_NODRAW)&&ScriptItemBody(&ref));
 assert(!G_Cod1ScriptItemHiddenPickup(e)&&DeleteItemCapture(&ref,&snap));
 assert(EntitySetVisible(NULL,&ref,0,NULL,0)&&EntitySetVisible(NULL,&ref,1,NULL,0));
 G_RunFrameEntity(SLOT,e);
 assert(!r->snapshotHidden&&!(e->s.eFlags&EF_NODRAW)&&ScriptItemBody(&ref));
 assert(links==previousLinks+1&&touches==1&&e->r.contents==(CONTENTS_TRIGGER|CONTENTS_ITEM));
}
int main(void){
 GscEntityRef old={1,SLOT,1},now,again;
 gentity_t*e=g_entities+SLOT;
 Cod1LiveItem*r=cod1LiveItems.rows+SLOT;
 C1NWRow row,first;C1CWItem snap,read;Cod1DeleteItem deletion;
 char open[64]="item_ammo_stielhandgranate_open",closed[64]="item_ammo_stielhandgranate_closed";
 vec3_t pos={-1917,-17347,41};
 level.clients=&client;level.maxclients=1;
 level.num_entities=SLOT+1;cod1EntityGeneration[SLOT]=1;
 cod1PathEntities[SLOT].entity=old;cod1PathEntities[SLOT].present=1;cod1PathEntities[SLOT].birth=3;
 cod1LiveItems.selected=1;cod1LiveItems.serial=1;cod1LiveItems.epoch=1;
 cod1LiveItems.registry.registryRevision=2;cod1LiveItems.registry.weaponCount=48;
 cod1LiveItems.registry.bindings[0]=(cod1AmmoRegistryBinding_t){65,43,1};
 cod1LiveItems.registry.bindings[1]=(cod1AmmoRegistryBinding_t){66,43,1};
 cod1LiveItems.registry.weapons[43].familyRoot=42;cod1LiveItems.registry.weapons[43].pickup.clipOnly=1;
 cod1LiveItemGuard.services.floor_trace=floorTrace;
 bg_itemlist[28].classname="grenade";bg_itemlist[28].giType=IT_WEAPON;bg_itemlist[28].giTag=WP_GRENADE_LAUNCHER;
 assert(G_Cod1ItemLifecycleSpawn(open,pos,1,&now,NULL,0));
 assert(now.generation==2&&r->serial==3&&e->count==10&&e->s.groundEntityNum==0&&!r->immediate);
 deny(old);
 agree(now);staticRun(now);
 assert(G_Cod1ContactItemRead(&now,&snap)&&snap.index==65&&snap.weapon==WP_GRENADE_LAUNCHER);
 assert(navigation(SLOT,0x2820011u,&first)&&first.itemSerial==3&&first.nativeContents==0x407c0108u);
 assert(!navigation(SLOT,0x40000u,&row)&&!navigation(SLOT,CONTENTS_ITEM,&row));
 assert(Cod1ContactRow(SLOT,0x840000u,&row,&read,NULL)&&!memcmp(&read,&snap,sizeof(read)));
 assert(!DeleteItemCapture(&now,&deletion)&&e->count==10&&!r->consumed);
 rejectVisibility(now);assert(!G_Cod1ScriptItemHiddenPickup(e));
#define BAD(cell,value) do {int save=(cell);(cell)=(value);deny(now);(cell)=save;}while(0)
 BAD(registryCurrent,0);BAD(cod1LiveItems.registry.bindings[0].weaponIndex,42);BAD(r->descriptor.type,1);
 BAD(r->descriptor.index,66);BAD(r->descriptor.dynamic,1);BAD(r->consumed,1);BAD(r->cap,42);
 BAD(r->wp,1);BAD(r->count,7);BAD(r->immediate,1);BAD(e->s.modelindex,17);BAD(r->modelSlot,4);
 BAD(e->r.linked,0);BAD(e->r.contents,0);BAD(e->cod1DroppedAmmo,1);BAD(e->s.pos.trType,TR_INTERPOLATE);
 BAD(bg_itemlist[28].giTag,1);BAD(cod1EntityLinkHeads[SLOT],2);BAD(cod1EntityLinkBusy,1);
 BAD(cod1LiveItemGuard.active,1);BAD(cod1EntityRetired[SLOT],1);BAD(r->resource.reserved,1);
 cod1EntityLinks[SLOT].owner=old;deny(now);memset(cod1EntityLinks+SLOT,0,sizeof(C1EntityLink));
 cod1EntityLinkParents[SLOT]=old;deny(now);memset(cod1EntityLinkParents+SLOT,0,sizeof(old));
 scriptModelThreads[SLOT].owner=now;deny(now);scriptModelThreads[SLOT].owner=old;
 scriptModelThreads[SLOT].tree.key.lease=4;deny(now);scriptModelThreads[SLOT].tree.key.lease=0;
 r->serial=1;deny(now);r->serial=3;
 assert(G_Cod1ContactItemRead(&now,&read)&&!memcmp(&snap,&read,sizeof(read)));
 cod1PathEntities[SLOT].entity=now;
 assert(!navigation(SLOT,0x2820011u,&row)&&!Cod1ContactRow(SLOT,0x840000u,&row,&read,NULL));
 cod1PathEntities[SLOT].entity=old;
 G_FreeEntity(e);deny(now);
 assert(G_Cod1ItemLifecycleSpawn(closed,pos,0,&again,NULL,0)&&again.generation==3);
 agree(again);staticRun(again);
 deny(now);assert(e->s.groundEntityNum==ENTITYNUM_WORLD&&e->count==10);
 assert(navigation(SLOT,0x2820011u,&row)&&row.itemSerial!=first.itemSerial);
 assert(Cod1ContactRow(SLOT,0x840000u,&row,&read,NULL)&&read.index==66&&memcmp(&snap,&read,sizeof(read)));
 assert(!DeleteItemCapture(&again,&deletion)&&links==2&&reentered==2);
 /* Reload the exact same source, model and position into the same slot.
  * The former contact and its navigation proof cannot authorize this life. */
 {
  GscEntityRef prior=again;
  C1CWItem expected=read,received;
  C1NWRow oldContact=row;
  int before;
  G_FreeEntity(e);deny(prior);
  assert(G_Cod1ItemLifecycleSpawn(closed,pos,0,&again,NULL,0));
  assert(again.epoch==prior.epoch&&again.slot==prior.slot&&again.generation==prior.generation+1);
  assert(links==3&&reentered==3);
  deny(prior);
  received=agree(again);
  assert(received.serial>expected.serial);
  expected.serial=received.serial;
  assert(!memcmp(&expected,&received,sizeof(received)));
  assert(Cod1ContactRow(SLOT,0x840000u,&row,&read,NULL)&&!memcmp(&read,&received,sizeof(read)));
  assert(!memcmp(&oldContact.ref,&prior,sizeof(prior))&&!memcmp(&row.ref,&again,sizeof(again)));
  oldContact.ref=again;
  assert(!memcmp(&row,&oldContact,sizeof(row)));
  assert(navigation(SLOT,0x2820011u,&row)&&row.itemSerial==received.serial);
  assert(row.itemSelection==received.selection&&!memcmp(&row.ref,&again,sizeof(again)));
  cod1NavigationWorld.count=level.num_entities;cod1NavigationWorld.now=level.time;
  cod1NavigationWorld.epoch=again.epoch;cod1NavigationWorld.busy=1;
  cod1NavigationWorld.ammo.ref=prior;
  cod1NavigationWorld.ammo.selection=received.selection;
  cod1NavigationWorld.ammo.registry=received.registry;
  before=registryReads;
  read=G_Cod1ContactItemValue(again);
  assert(!memcmp(&read,&received,sizeof(read))&&registryReads==before+1);
  assert(!cod1NavigationWorld.ammo.selection);
  memset(&cod1NavigationWorld,0,sizeof(cod1NavigationWorld));
 }
 /* An independently authorized immediate weapon keeps its own DELETE path. */
 assert(CI_Descriptor(43,&r->descriptor));e->classname=r->descriptor.classname;
 e->r.mins[2]=-1;e->r.maxs[2]=1;r->immediate=1;
 deny(again);assert(!DeleteItemCapture(&again,&deletion));
 cod1EntityLinks[SLOT].owner=again;
 assert(G_Cod1ContactItemRead(&again,&read)&&read.index==43&&DeleteItemCapture(&again,&deletion));
 assert(navigation(SLOT,0x2820011u,&row)&&Cod1ContactRow(SLOT,0x840000u,&row,&read,NULL));
 agree(again);scriptVisibility(again,now);
 cod1EntityLinks[SLOT].owner=old;deny(again);assert(!DeleteItemCapture(&again,&deletion));
 printf("PASS static 65/66, script hide/visit/show, named script and vehicle parents, native USE, value/reader, navigation, contact, DELETE and %d refusals\n",checks);
 return 0;
}
"""


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--asan", action="store_true")
    flags = ["/Od", "/Zi", "/fsanitize=address"] if parser.parse_args().asan else ["/O2"]
    with tempfile.TemporaryDirectory() as work:
        path = Path(work)
        (path / "ammo.c").write_text(source(), encoding="utf-8")
        subprocess.run(["cl", "/nologo", "/W3", "/MT", "/std:c11", *flags,
                        "/D_CRT_SECURE_NO_WARNINGS", "/I"+str(GAME), "/I"+str(SRC),
                        "/I"+str(ROOT/"src/qcommon"), "ammo.c", "/link",
                        "/incremental:no"], check=True, cwd=path)
        subprocess.run([path / "ammo.exe"], check=True, cwd=path)


if __name__ == "__main__":
    main()
