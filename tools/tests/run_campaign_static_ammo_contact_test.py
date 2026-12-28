"""Exercise static grenade ammo through the actual spawn, navigation and contact branches."""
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
    life = read("gsc_host/g_cod1_item_lifecycle.inc")
    links = read("gsc_host/g_cod1_entity_links.inc")
    item = read("gsc_host/g_cod1_contact_item.inc")
    delete = read("gsc_host/g_cod1_entity_delete_item.inc")
    nav = read("g_cod1_navigation_world.inc")
    area = read("g_cod1_contact_world.inc")
    compiled = read("bg_cod1_item_precache.h")
    pieces = {
        "DESCRIPTORS": part(compiled, "typedef struct {", "} cod1ItemDescriptor_t;") + "} cod1ItemDescriptor_t;",
        "LIFETIME": routine(owner, "int G_Cod1EntitySameAllocation( const") +
                    routine(owner, "int G_Cod1EntityCapture( const"),
        "LINK": part(links, "typedef struct {GscEntityRef owner,parent;", "/* Owned by the same edge"),
        "LINKFUN": part(links, "static int EntityLinkSame(", "static int ScriptMotionParent("),
        "RECORD": part(life, "typedef struct {", "} Cod1LiveItem;") + "} Cod1LiveItem;",
        "BODY": routine(life, "static int LiveItemFinite(") +
                part(life, "static int LiveItemRefEqual(", "static int LiveItemOriginalOwner(") +
                part(life, "int G_Cod1ItemLifecycleOwns(", "static int LiveItemBodyWithCurrentRegistry(") +
                routine(life, "static int ScriptItemBody(") +
                routine(life, "static int LiveItemClass(") +
                routine(life, "static void LiveItemPose(") +
                routine(life, "static int LiveItemInstall(") +
                routine(life, "int G_Cod1ItemLifecycleSpawn("),
        "READER": item[item.index('#include "../g_cod1_contact_world.h"'):].split("\n", 1)[1],
        "DELETE": part(delete, "typedef struct {", "static int DeleteItemBefore("),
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
 struct {int familyRoot;struct {int clipOnly;}pickup;}weapons[44];
}cod1AmmoRegistryReceipt_t;
typedef struct {int dummy;}cod1ItemLifecycleServices_t;
@RECORD@
typedef struct {struct {struct {uint64_t lease;}key;uint64_t revision;}model;int index;char name[128];} C1LinkTag;
typedef struct {GscEntityRef owner;struct {struct {uint64_t lease;}key;} tree;int loading,releasing,editing;} ScriptModelThreadOwner;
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
#define CAR_Current(r) (registryCurrent)
#define CW_WeaponRoot(w) ((w)==WP_GRENADE_LAUNCHER?42:-1)
#define LiveItemMap() 1
#define AmmoCandidateOwned(ref) 0
#define ItemPreparedMutation() 1
#define LiveItemBuffers(...) 1
#define EntityLinkPrivate(...) 0
#define C1EL_Finite(...) 0
#define EntityLinkModelCurrent(...) 0
#define CAR_Overlap(...) 0
#define ScriptItemService() 1
#define ScriptItemClass(...) (-1)
#define LiveItemCurrent(p) ((p)->active)
#define LiveItemBegin(a,b) (cod1LiveItemGuard.active=1)
#define LiveItemEnd() (cod1LiveItemGuard.active=0)
#define LiveItemError(...) ((void)0)
#define LiveItemResourceCurrent(r) 1
#define ItemPreparedInstall(...) 1
#define ItemPreparedInstalledCurrent(r) 1
#define ActorOwnerAllowed(...) 1
static int ScriptItemAttached(const GscEntityRef*r){return 0;}
static int ScriptItemLinkBorn(const GscEntityRef*r){abort();return 0;}
void G_Cod1ItemLifecycleTouch(gentity_t*a,gentity_t*b,trace_t*c){abort();}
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
 assert(!G_Cod1ContactItemRead(&now,&receipt));reentered++;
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
typedef struct {GscEntityRef entity;int present,birth;}C1PathEntityRecord;
static C1PathEntityRecord cod1PathEntities[MAX_GENTITIES];
typedef struct {GscEntityRef ref;int kind,active;unsigned nativeContents;uint64_t itemSelection,itemSerial;
 entityShared_t shape;entityState_t state;}C1NWRow;
enum {C1NW_SCRIPT_ITEM=21,C1CW_IMMEDIATE_ITEM=14};
#define G_Cod1ContactDropRead(...) 0
@CONTACT@
 return 0;
}
static int navigation(unsigned slot,unsigned mask,C1NWRow*out){
 C1PathEntityRecord*r=cod1PathEntities+slot;gentity_t*e=g_entities+slot;C1NWRow v={0};
 if(!G_Cod1EntityCapture(e,&v.ref))return 0;
@NAV@
 else return 0;
 *out=v;return 1;
}
static void deny(GscEntityRef ref){
 C1CWItem item,old;
 memset(&item,0x55,sizeof(item));old=item;
 assert(!G_Cod1ContactItemRead(&ref,&item)&&!memcmp(&old,&item,sizeof(item)));checks++;
}
int main(void){
 GscEntityRef old={1,SLOT,1},now,again;
 gentity_t*e=g_entities+SLOT;
 Cod1LiveItem*r=cod1LiveItems.rows+SLOT;
 C1NWRow row,first;C1CWItem snap,read;Cod1DeleteItem deletion;
 char open[64]="item_ammo_stielhandgranate_open",closed[64]="item_ammo_stielhandgranate_closed";
 vec3_t pos={-1917,-17347,41};
 level.num_entities=SLOT+1;cod1EntityGeneration[SLOT]=1;
 cod1PathEntities[SLOT].entity=old;cod1PathEntities[SLOT].present=1;cod1PathEntities[SLOT].birth=3;
 cod1LiveItems.selected=1;cod1LiveItems.serial=1;cod1LiveItems.epoch=1;
 cod1LiveItems.registry.registryRevision=2;cod1LiveItems.registry.weaponCount=43;
 cod1LiveItems.registry.bindings[0]=(cod1AmmoRegistryBinding_t){65,43,1};
 cod1LiveItems.registry.bindings[1]=(cod1AmmoRegistryBinding_t){66,43,1};
 cod1LiveItems.registry.weapons[43].familyRoot=42;cod1LiveItems.registry.weapons[43].pickup.clipOnly=1;
 cod1LiveItemGuard.services.floor_trace=floorTrace;
 bg_itemlist[28].classname="grenade";bg_itemlist[28].giType=IT_WEAPON;bg_itemlist[28].giTag=WP_GRENADE_LAUNCHER;
 assert(G_Cod1ItemLifecycleSpawn(open,pos,1,&now,NULL,0));
 assert(now.generation==2&&r->serial==3&&e->count==10&&e->s.groundEntityNum==0&&!r->immediate);
 deny(old);
 assert(G_Cod1ContactItemRead(&now,&snap)&&snap.index==65&&snap.weapon==WP_GRENADE_LAUNCHER);
 assert(navigation(SLOT,0x2820011u,&first)&&first.itemSerial==3&&first.nativeContents==0x407c0108u);
 assert(!navigation(SLOT,0x40000u,&row)&&!navigation(SLOT,CONTENTS_ITEM,&row));
 assert(Cod1ContactRow(SLOT,0x840000u,&row,&read)&&!memcmp(&read,&snap,sizeof(read)));
 assert(!DeleteItemCapture(&now,&deletion)&&e->count==10&&!r->consumed);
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
 assert(!navigation(SLOT,0x2820011u,&row)&&!Cod1ContactRow(SLOT,0x840000u,&row,&read));
 cod1PathEntities[SLOT].entity=old;
 G_FreeEntity(e);deny(now);
 assert(G_Cod1ItemLifecycleSpawn(closed,pos,0,&again,NULL,0)&&again.generation==3);
 deny(now);assert(e->s.groundEntityNum==ENTITYNUM_WORLD&&e->count==10);
 assert(navigation(SLOT,0x2820011u,&row)&&row.itemSerial!=first.itemSerial);
 assert(Cod1ContactRow(SLOT,0x840000u,&row,&read)&&read.index==66&&memcmp(&snap,&read,sizeof(read)));
 assert(!DeleteItemCapture(&again,&deletion)&&links==2&&reentered==2);
 /* An independently authorized immediate weapon keeps its own DELETE path. */
 assert(CI_Descriptor(43,&r->descriptor));e->classname=r->descriptor.classname;
 e->r.mins[2]=-1;e->r.maxs[2]=1;r->immediate=1;
 deny(again);assert(!DeleteItemCapture(&again,&deletion));
 cod1EntityLinks[SLOT].owner=again;
 assert(G_Cod1ContactItemRead(&again,&read)&&read.index==43&&DeleteItemCapture(&again,&deletion));
 assert(navigation(SLOT,0x2820011u,&row)&&Cod1ContactRow(SLOT,0x840000u,&row,&read));
 cod1EntityLinks[SLOT].owner=old;deny(again);assert(!DeleteItemCapture(&again,&deletion));
 printf("PASS static ammo 65/66, reused slot, navigation, contact, DELETE and %d refusals\n",checks);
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
