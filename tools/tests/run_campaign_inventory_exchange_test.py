"""Exercise the GAME inventory swap and its independent stationary item lifetime."""
import argparse
from pathlib import Path
import subprocess
import tempfile

ROOT = Path(__file__).resolve().parents[2]
HOST = ROOT / "tools/source-revisions/campaign/src/game/gsc_host"
FIXTURE = r"""
#define _CRT_SECURE_NO_WARNINGS
#include <assert.h>
#include <limits.h>
#include <stdint.h>
#include <stdio.h>
#include <string.h>
#include <stdlib.h>
#include <math.h>
#define COD1_GSC_R216_GAMEPLAY_WIP 1
#define COD1_GSC_TEST_WIP 1
enum {MAX_CLIENTS=2,MAX_GENTITIES=32,ENTITYNUM_MAX_NORMAL=30,ENTITYNUM_NONE=31,
 MAX_ITEMS=5,MAX_MODELS=8,MAX_STRING_CHARS=128,CS_MODELS=64,WP_NUM_WEAPONS=64,
 ET_ITEM=2,IT_WEAPON=1,CONTENTS_TRIGGER=1,CONTENTS_ITEM=2,TR_STATIONARY=0,TR_GRAVITY=4,
 FL_DROPPED_ITEM=4,FL_NODRAW=8,EF_NODRAW=16,EF_BOUNCE_HALF=32,EF_SPINNING=64,
 SVF_USE_CURRENT_ORIGIN=32,GT_SINGLE_PLAYER=2,GT_TEAM=3,qtrue=1,qfalse=0,
 PICKUP_FORCE=2,CW_SLOT_COUNT=6,WP_NONE=0,WEAPON_READY=1,PERS_SPAWN_COUNT=1,
 STAT_COD1_RELOAD=0,STAT_COD1_SWITCH_TARGET,STAT_COD1_ADS,STAT_COD1_ADS_REMAINDER,
 RESPAWN_SP=-1};
typedef struct {uint64_t epoch;unsigned slot,generation;} GscEntityRef;
typedef struct {int unused;} cod1ActorLease_t;
#include "g_cod1_contact_world.h"
#include "bg_cod1_drop_frame.h"
typedef struct {int giType,giTag;const char*classname;} gitem_t;
typedef struct {unsigned hash;const char*world,*radiant;} cwDef_t;
typedef float vec3_t[3];
typedef struct {
 int weapon,weaponstate,weaponTime,weaponDelay,grenadeTimeLeft,weapAnimTimer,aiChar;
 int ammo[64],ammoclip[64],stats[16],persistant[4],weapons[64],cod1Slots[6];
} playerState_t;
typedef struct {playerState_t ps;struct {int autoActivate;} pers;} gclient_t;
typedef struct {int trType;vec3_t trBase;} trajectory_t;
typedef struct {
 struct {int number,modelindex,modelindex2,eFlags,eType,groundEntityNum,otherEntityNum2;
         trajectory_t pos,apos;vec3_t origin,angles;} s;
 struct {int bmodel,linked,contents,svFlags,ownerNum;vec3_t mins,maxs,currentOrigin,currentAngles;} r;
 int flags,use,cod1DroppedAmmo,cod1DropClip,cod1DropReserve,cod1DropOwner,cod1DropOwnerUntil,nextthink;
 int inuse,active,count,neverFree,physicsObject,freeAfterEvent,wait,random,spawnflags,target,targetname;
 gclient_t*client;gitem_t*item;const char*classname;
 void (*think)(void*),(*touch)(void);
} gentity_t;
typedef struct {
 GscEntityRef ref;
 int touching,itemIndex,modelSlot,cwIndex,wp,clip,reserve,broken,evictionDue;
 unsigned definitionHash;
 struct {uint64_t scene;int serverId;char name[128];} model;
 c1dfState state;char classname[64];
} C1DroppedRow;
static struct {int time,previousTime,num_entities,maxclients;gclient_t*clients;} level;
static struct {int integer;} g_debugMove,g_gametype,g_weaponTeamRespawn,g_weaponRespawn;
static struct {int busy;c1dfState state;} cod1DropCall;
static struct {uint64_t key,serial,epoch;C1DroppedRow rows[32];GscEntityRef queue[32];} cod1Drops;
static gentity_t g_entities[32];
static gclient_t clients[2];
static gitem_t bg_itemlist[MAX_ITEMS];
static int bg_numItems=MAX_ITEMS,cod1ActorByEntity[32];
static vec3_t vec3_origin;
static cwDef_t defs[2]={{633,"m1carbine_world","weapon_m1carbine"},{721,"kar98k_world","weapon_kar98k"}};
static unsigned generations[32],revision;
static int launches,links,frees,map,missing,mutation,live[32];
static gentity_t initialLink;
static const cwDef_t*CW_WeaponDef(int id){return id==36||id==37?defs+id-36:NULL;}
static const char*CW_String(const cwDef_t*d,const char*k){
 if(!d)return "";
 if(!strcmp(k,"radiantName"))return d->radiant;
 assert(!strcmp(k,"worldModel"));return d->world;
}
static int CW_Number(const cwDef_t*d,const char*k){assert(d && !strcmp(k,"clipOnly"));return 0;}
static unsigned CW_RegistryRevision(void){return revision;}
static int DropMap(void){return !!cod1Drops.key;}
static int DropActorBusy(void){return 0;}
static int movingCurrent;
static int DropBody(const C1DroppedRow*x){return movingCurrent&&x==cod1Drops.rows+3;}
/* This fixture controls the moving-row verdict. The real family lookup
 * and live moving rows are exercised in the Actor pickup fixture. */
typedef struct {unsigned seen[1];} C1DropRoots;
static int DropBodyRead(const C1DroppedRow*row,C1DropRoots*roots){
 assert(roots&&roots->seen[0]==0);return DropBody(row);
}
static void Touch_Item_Auto(void){}
static void G_FreeEntity(void*p){
 gentity_t*d=p;int i=(int)(d-g_entities);assert(i>=MAX_CLIENTS&&live[i]);frees++;d->inuse=live[i]=0;generations[i]++;
}
static int DropBuffers(const void*i,size_t a,void*out,size_t b,char*s,size_t n){return i!=out;}
static int LiveItemRefEqual(const GscEntityRef*a,const GscEntityRef*b){return !memcmp(a,b,sizeof(*b));}
static int G_Cod1EntityCapture(gentity_t*e,GscEntityRef*r){
 r->epoch=7;r->slot=(unsigned)(e-g_entities);r->generation=generations[r->slot];return live[r->slot];
}
static int G_Cod1EntitySameAllocation(const GscEntityRef*r){
 return r->epoch==7&&r->slot<32&&live[r->slot]&&r->generation==generations[r->slot];
}
static int G_Cod1MapEntities(void){return map;}
static void trap_GetConfigstring(int index,char*out,int n){
 const char*name="";
 if(mutation==1)generations[3]++;
 if(mutation==2)clients[0].ps.persistant[PERS_SPAWN_COUNT]++;
 if(mutation==3)revision++;
 if(!missing&&index==CS_MODELS+5)name=mutation==8&&links?"rebound":defs[0].world;
 if(index==CS_MODELS+6)name=defs[1].world;
 assert(index>=CS_MODELS&&index<CS_MODELS+MAX_MODELS&&(int)strlen(name)<n);strcpy(out,name);
}
static int G_EntitiesFree(void){return 0;}
static gentity_t*G_Spawn(void){
 int n=level.num_entities++;gentity_t*e=g_entities+n;
 assert(n<ENTITYNUM_MAX_NORMAL);memset(e,0,sizeof(*e));e->s.number=n;e->inuse=live[n]=1;
 if(mutation==4)generations[0]++;
 return e;
}
static void trap_LinkEntity(gentity_t*e){
 if(!links++)initialLink=*e;
 e->r.linked=1;
 if(mutation==5)e->cod1DropClip++;
 if(mutation==6)generations[e->s.number]++;
 if(mutation==7)e->s.modelindex2++;
 if(mutation==9)g_entities[3].r.currentAngles[0]++;
 if(mutation==10)e->classname=e->item->classname;
}
static void G_SetOrigin(gentity_t*e,vec3_t p){
 e->s.pos.trType=TR_STATIONARY;memcpy(e->r.currentOrigin,p,12);memcpy(e->s.pos.trBase,p,12);
}
static void G_SetAngle(gentity_t*e,vec3_t a){
 e->s.apos.trType=TR_STATIONARY;memcpy(e->r.currentAngles,a,12);memcpy(e->s.apos.trBase,a,12);
}
static gentity_t*LaunchItem(gitem_t*item,vec3_t origin,vec3_t velocity){
 gentity_t*d=G_Spawn();launches++;
 d->s.eType=ET_ITEM;d->s.modelindex=(int)(item-bg_itemlist);d->s.otherEntityNum2=1;
 d->classname=item->classname;d->item=item;d->r.contents=CONTENTS_TRIGGER|CONTENTS_ITEM;
 d->touch=Touch_Item_Auto;G_SetOrigin(d,origin);d->s.pos.trType=TR_GRAVITY;
 d->s.eFlags|=EF_BOUNCE_HALF;d->think=G_FreeEntity;d->nextthink=level.time+30000;
 d->flags=FL_DROPPED_ITEM;trap_LinkEntity(d);return d;
}
static void G_Printf(const char*fmt,...){}
static gitem_t*BG_FindItemForWeapon(int w){return w==36||w==37?bg_itemlist+(w-34):NULL;}
static int BG_FindClipForWeapon(int w){return w;}
static int BG_PlayerAmmoIndex(const playerState_t*ps,int w){return w;}
static void CW_SyncSlots(playerState_t*ps){}
static int CW_PickupSlot(const playerState_t*ps,int w,int force){return force?1:0;}
static int CW_SlotStackable(int w){return 0;}
static void G_AddPickupAmmo(gentity_t*e,int w,int count,int fill){e->client->ps.ammo[w]+=count;}
#define COM_BitCheck(a,n) ((a)[n])
#define COM_BitClear(a,n) ((a)[n]=0)
#define COM_BitSet(a,n) ((a)[n]=1)
#define VectorCopy(a,b) memcpy(b,a,12)
static int DropBegin(const GscEntityRef*ref){abort();}
static int DropModelCurrent(const C1DroppedRow*r){abort();}
static int DropFence(void*u){abort();}
static void DropEnd(void){abort();}
static void DropQuarantine(C1DroppedRow*r){abort();}
static void DropApply(C1DroppedRow*r,c1dfState*s){abort();}
#define DropTrace NULL
#define DropLink NULL
#define DropContents NULL
#define DropRemove NULL
#define DropThink NULL
#define DropRandom NULL
@ACTUAL@
static void seed(void){
 int i;gentity_t*player=g_entities,*p=g_entities+3;gclient_t*c=clients;
 memset(g_entities,0,sizeof(g_entities));memset(clients,0,sizeof(clients));memset(&cod1Drops,0,sizeof(cod1Drops));
 memset(cod1Exchanges,0,sizeof(cod1Exchanges));memset(&cod1DropPickup,0,sizeof(cod1DropPickup));
 launches=links=frees=missing=mutation=0;map=1;revision=19;
 for(i=0;i<32;i++){live[i]=(i==0||i==3);generations[i]=11;}
 level.time=19500;level.num_entities=8;level.maxclients=1;level.clients=clients;
 bg_itemlist[2]=(gitem_t){IT_WEAPON,36,"legacy_slot"};
 bg_itemlist[3]=(gitem_t){IT_WEAPON,37,"weapon_kar98k"};
 g_gametype.integer=GT_SINGLE_PLAYER;g_weaponTeamRespawn.integer=30;
 player->inuse=p->inuse=1;movingCurrent=0;
 player->client=c;c->pers.autoActivate=PICKUP_FORCE;
 c->ps.weapon=c->ps.cod1Slots[1]=36;c->ps.weapons[36]=1;c->ps.ammoclip[36]=15;c->ps.ammo[36]=300;
 p->s.number=3;p->s.modelindex=3;p->s.modelindex2=6;p->s.otherEntityNum2=1;p->s.eType=ET_ITEM;
 p->s.groundEntityNum=-1;p->item=bg_itemlist+3;p->classname=p->item->classname;
 p->r.currentOrigin[1]=88;p->r.currentAngles[2]=75;p->r.mins[1]=-1;p->r.maxs[1]=1;
 p->cod1DroppedAmmo=1;p->cod1DropClip=3;p->cod1DropReserve=21;p->cod1DropOwner=ENTITYNUM_NONE;
}
int main(void){
 gentity_t*player=g_entities,*p=g_entities+3,*d=g_entities+8;
 playerState_t*ps=&clients[0].ps;GscEntityRef w,b,o;
 C1CWItem first,again;int i;
 seed();
 /* A loose weapon with no matching drop or exchange allocation must
  * not reach the map-weapon path, even after the slot is recycled. */
 for(int marker=1;marker<=3;marker++){
  p->cod1DroppedAmmo=marker&1;p->flags=(marker&2)?FL_DROPPED_ITEM:0;
  for(int valid=0;valid<=1;valid++){
   live[3]=valid;
   assert(G_Cod1DroppedItemPickupBegin(p,player,&b)==-1&&G_Cod1DroppedItemPickupOwner(p,&o)==-1);
   assert(!cod1DropPickup.active&&!links&&!launches&&!frees);
   map=0;assert(!G_Cod1DroppedItemPickupBegin(p,player,&b)&&!G_Cod1DroppedItemPickupOwner(p,&o));map=1;
   g_gametype.integer=GT_TEAM;
   assert(!G_Cod1DroppedItemPickupBegin(p,player,&b)&&!G_Cod1DroppedItemPickupOwner(p,&o));
   g_gametype.integer=GT_SINGLE_PLAYER;
  }
 }
 p->item->giType=2;
 assert(!G_Cod1DroppedItemPickupBegin(p,player,&b)&&!G_Cod1DroppedItemPickupOwner(p,&o));
 p->item->giType=IT_WEAPON;
 p->flags=p->cod1DroppedAmmo=0;
 assert(!G_Cod1DroppedItemPickupBegin(p,player,&b)&&!G_Cod1DroppedItemPickupOwner(p,&o));
 seed();assert(G_Cod1PickupWeapon(p,player)==RESPAWN_SP);
 printf("GAME swap launches=%d links=%d lifetime=%d model=%d\n",launches,links,d->nextthink,d->s.modelindex2);fflush(stdout);
 assert(!launches&&links==1&&!d->think&&!d->nextthink&&!d->s.otherEntityNum2);
 assert(initialLink.s.pos.trType==TR_STATIONARY&&initialLink.s.modelindex2==5&&
     initialLink.cod1DropClip==15&&initialLink.cod1DropReserve==300&&initialLink.cod1DroppedAmmo);
 assert(!memcmp(p->r.currentOrigin,d->s.pos.trBase,12)&&!memcmp(p->r.currentAngles,d->s.apos.trBase,12));
 assert(!memcmp(p->r.mins,d->r.mins,12)&&!memcmp(p->r.maxs,d->r.maxs,12));
 assert(ps->weapons[37]&&!ps->weapons[36]&&ps->weapon==WP_NONE&&ps->cod1Slots[1]==37);
 assert(!ps->ammo[36]&&!ps->ammoclip[36]&&ps->ammo[37]==21&&ps->ammoclip[37]==3);
 assert(G_Cod1EntityCapture(d,&w)&&!G_Cod1InventoryExchangeBind(player,d));
 assert(G_Cod1MapDroppedWeapon(&w)&&G_Cod1ContactDropRead(&w,&first));
 assert(!first.drop.queue&&first.index==2&&first.weapon==36&&first.drop.owner==0);
 assert(first.drop.clip==15&&first.drop.reserve==300&&first.drop.until==20000);
 /* A later moving drop opens its own queue. An exchange never consumes a cell. */
 cod1Drops.epoch=7;cod1Drops.key=44;cod1Drops.serial=13;
 /* The taken item still has its moving owner before the pickup commits.
  * The next Actor DropWeapon must accept both current registrations. */
 assert(!DropActorQueueCovered(NULL));
 assert(G_Cod1EntityCapture(p,&cod1Drops.rows[3].ref));
 cod1Drops.queue[0]=cod1Drops.rows[3].ref;
 assert(!DropActorQueueCovered(NULL));
 int covered=0;
 movingCurrent=1;assert(DropActorQueueCovered(&covered)&&covered);
 {
  C1DroppedRow*r=cod1Drops.rows+3,old=*r;
  GscEntityRef ref=r->ref;
  C1CWItem hit;
  gentity_t before=*p;
  int now=level.time;
  r->itemIndex=3;r->modelSlot=6;r->wp=37;r->model.scene=9;
  p->r.linked=1;
  assert(G_Cod1ContactDropRead(&ref,&hit)&&hit.drop.queue==1&&!hit.drop.evictionDue);
  cod1Drops.queue[0]=(GscEntityRef){7,12,11};
  p->think=G_FreeEntity;p->nextthink=now+1;
  assert(!G_Cod1ContactDropRead(&ref,&hit));
  r->evictionDue=now+1;
  assert(G_Cod1ContactDropRead(&ref,&hit)&&!hit.drop.queue&&hit.drop.evictionDue==now+1);
  level.time=now+50;level.previousTime=now;
  assert(G_Cod1ContactDropRead(&ref,&hit)&&hit.index==3&&hit.weapon==37);
  cod1Drops.queue[1]=ref;assert(!G_Cod1ContactDropRead(&ref,&hit));
  cod1Drops.queue[1].generation++;assert(!G_Cod1ContactDropRead(&ref,&hit));
  memset(cod1Drops.queue+1,0,sizeof(ref));
  level.previousTime=now+1;assert(!G_Cod1ContactDropRead(&ref,&hit));
  level.previousTime=0;level.time=now-1;assert(!G_Cod1ContactDropRead(&ref,&hit));
  level.time=now;++p->nextthink;assert(!G_Cod1ContactDropRead(&ref,&hit));--p->nextthink;
  p->think=NULL;assert(!G_Cod1ContactDropRead(&ref,&hit));p->think=G_FreeEntity;
  ref.generation++;assert(!G_Cod1ContactDropRead(&ref,&hit));ref.generation--;
  movingCurrent=0;assert(!G_Cod1ContactDropRead(&ref,&hit));movingCurrent=1;
  *p=before;*r=old;cod1Drops.queue[0]=ref;
  puts("PASS deferred weapon free in same tick and next visit, stale queue, timer, owner and body");
 }
 cod1Drops.rows[8].ref=w;assert(!DropActorQueueCovered(&covered)&&!covered);
 memset(&cod1Drops.rows[8].ref,0,sizeof(w));
 cod1Drops.queue[1]=w;assert(!DropActorQueueCovered(NULL));
 --cod1Drops.queue[1].generation;assert(DropActorQueueCovered(NULL));
 ++generations[8];assert(!DropActorQueueCovered(NULL));--generations[8];
 ++d->cod1DropClip;assert(!DropActorQueueCovered(NULL));--d->cod1DropClip;
 ++d->s.modelindex2;assert(!DropActorQueueCovered(NULL));--d->s.modelindex2;
 d->cod1DroppedAmmo=0;assert(!DropActorQueueCovered(NULL));d->cod1DroppedAmmo=1;
 p->inuse=live[3]=0;assert(DropActorQueueCovered(NULL));
 level.time+=499;assert(!G_Cod1PickupWeapon(d,player)&&links==1);
 level.time+=30002;assert(G_Cod1DroppedItemFrame(d)&&!frees);
 assert(G_Cod1ContactDropRead(&w,&again)&&!memcmp(&first,&again,sizeof(first)));
 #define REJECT(field) do{(field)++;assert(!G_Cod1MapDroppedWeapon(&w)&&!G_Cod1ContactDropRead(&w,&again));(field)--;}while(0)
 REJECT(w.epoch);REJECT(w.generation);REJECT(generations[8]);REJECT(w.slot);
 REJECT(d->cod1DropOwner);REJECT(d->cod1DropOwnerUntil);REJECT(d->cod1DropClip);
 REJECT(d->cod1DropReserve);REJECT(d->nextthink);REJECT(d->s.modelindex);REJECT(d->r.contents);
 REJECT(d->item->giTag);REJECT(d->s.eType);REJECT(defs[0].hash);REJECT(d->s.modelindex2);
 REJECT(d->s.pos.trType);REJECT(d->s.apos.trType);REJECT(d->freeAfterEvent);
 assert(!memcmp(&first,&again,sizeof(first)));
 ps->weapon=37;
 ++generations[8];
 assert(G_Cod1DroppedItemPickupBegin(d,player,&b)==-1&&G_Cod1DroppedItemPickupOwner(d,&o)==-1);
 assert(!cod1DropPickup.active);
 --generations[8];
 assert(G_Cod1DroppedItemPickupOwner(d,&o)==-1);
 assert(G_Cod1DroppedItemPickupBegin(d,player,&b)==1&&LiveItemRefEqual(&b,&w));
 assert(G_Cod1DroppedItemPickupOwner(d,&o)==1&&G_Cod1DroppedItemPickupCurrent(&b));
 assert(!DropActorQueueCovered(NULL));
 ps->ammoclip[37]++;assert(!G_Cod1DroppedItemPickupCurrent(&b));ps->ammoclip[37]--;
 assert(G_Cod1PickupWeapon(d,player)==RESPAWN_SP&&links==2);
 assert(G_Cod1DroppedItemPickupCommit(&b,RESPAWN_SP)==1&&frees==1);
 assert(G_Cod1DroppedItemPickupPlayerAlive(&b,player));
 G_Cod1DroppedItemPickupEnd(&b);
 assert(DropActorQueueCovered(NULL));
 assert(!live[8]&&live[9]&&ps->ammo[36]==300&&ps->ammoclip[36]==15&&ps->cod1Slots[1]==36);
 assert(g_entities[9].cod1DropClip==3&&g_entities[9].cod1DropReserve==21&&g_entities[9].s.modelindex2==6);
 assert(!G_Cod1MapDroppedWeapon(&w)&&!G_Cod1ContactDropRead(&w,&again));
 live[8]=1;assert(G_Cod1EntityCapture(d,&w)&&!G_Cod1MapDroppedWeapon(&w)&&!G_Cod1ContactDropRead(&w,&again));
 seed();missing=1;ps->ammoclip[36]=ps->ammo[36]=0;
 assert(G_Cod1PickupWeapon(p,player)==RESPAWN_SP&&d->s.modelindex2==0);
 assert(G_Cod1EntityCapture(d,&w)&&G_Cod1ContactDropRead(&w,&again)&&!again.drop.clip&&!again.drop.reserve&&!again.drop.queue);
 assert(G_Cod1DroppedItemPickupBegin(d,player,&b)==1);
 assert(G_Cod1DroppedItemPickupBegin(d,player,&o)==-1&&!G_Cod1DroppedItemPickupCurrent(&b));
 G_Cod1DroppedItemPickupEnd(&b);
 assert(G_Cod1DroppedItemPickupBegin(d,player,&b)==1);
 generations[8]++;
 assert(G_Cod1DroppedItemPickupCommit(&b,RESPAWN_SP)==1&&!frees&&live[8]);
 G_Cod1DroppedItemPickupEnd(&b);
 for(i=1;i<=10;i++){
  seed();mutation=i;assert(!G_Cod1PickupWeapon(p,player));
  assert(ps->weapons[36]&&!ps->weapons[37]&&ps->ammoclip[36]==15&&ps->ammo[36]==300);
  if(i==6)assert(!frees&&live[8]);else assert(!live[8]);
 }
 {
  /* Eight independent SP item slots have unlike engine and editor names.
   * Keep the same network slot here to make name-only errors observable. */
  static const char *classes[][2]={
   {"weapon_grenadelauncher","weapon_stielhandgranate"},
   {"NOT_weapon_garandRifle","weapon_m1garand"},
   {"weapon_grenadepineapple","weapon_fraggrenade"},
   {"weapon_mosin_nagant","weapon_mosinnagant"},
   {"weapon_kar98k_sniper","weapon_kar98k_scoped"},
   {"weapon_mosin_nagant_sniper","weapon_mosinnagantsniper"},
   {"weapon_rgd-33russianfrag","weapon_russiangrenade"},
   {"weapon_stalingrad_ammo","ammo"}
  };
  const char *previous=defs[0].radiant;
  int wrong=0;
  for(i=0;i<8;i++){
   seed();bg_itemlist[2].classname=classes[i][0];defs[0].radiant=classes[i][1];
   assert(G_Cod1PickupWeapon(p,player)==RESPAWN_SP&&links==1&&!launches);
   if(initialLink.classname!=defs[0].radiant||d->classname!=defs[0].radiant)++wrong;
   assert(G_Cod1EntityCapture(d,&w)&&G_Cod1ContactDropRead(&w,&again));
   d->classname=d->item->classname;
   if(G_Cod1MapDroppedWeapon(&w)||G_Cod1ContactDropRead(&w,&again))++wrong;
  }
  printf("inventory SP class mismatches=%d\n",wrong);
  assert(!wrong);
  seed();defs[0].radiant="";
  assert(!G_Cod1PickupWeapon(p,player)&&!links&&!launches&&ps->weapons[36]);
  seed();defs[0].radiant="0123456789abcdef0123456789abcdef0123456789abcdef0123456789abcdef";
  assert(!G_Cod1PickupWeapon(p,player)&&!links&&!launches&&ps->weapons[36]);
  defs[0].radiant=previous;
  seed();ps->aiChar=1;
  assert(!G_Cod1DropInventoryWeapon(player,p,36)&&!links&&!launches&&ps->weapons[36]);
  ps->aiChar=0;
  assert(!G_Cod1DropInventoryWeapon(player,p,WP_NONE)&&!links&&!launches);
  assert(!G_Cod1DropInventoryWeapon(player,p,WP_NUM_WEAPONS)&&!links&&!launches);
 }
 seed();level.time=INT_MAX-499;assert(!G_Cod1PickupWeapon(p,player)&&!links);
 seed();g_gametype.integer=GT_TEAM;map=0;
 assert(G_Cod1PickupWeapon(p,player)==30&&launches==1&&d->nextthink==level.time+30000);
 puts("PASS inventory exchange, physical placement, ownership, empty magazines, contact, navigation, pickup commit, Actor drop coverage and slot reuse");
 return 0;
}
"""

def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--asan", action="store_true")
    args = parser.parse_args()
    drops = (HOST / "g_cod1_dropped_item.inc").read_text(encoding="utf-8")
    fields = drops[drops.index("/* An inventory swap"):drops.index("static int cod1DropsStopping")]
    body = drops[drops.index("static int ExchangeBody("):]
    read = body[:body.index("\n}", body.index("int G_Cod1ContactDropRead(")) + 2]
    frame = drops[drops.index("int G_Cod1DroppedItemFrame("):drops.index("/* Direct ownership check")]
    nav = drops[drops.index("int G_Cod1MapDroppedWeapon("):]
    pickup = drops[drops.index("static int DropUnownedPickup("):drops.index('#include "g_cod1_actor_drop_factory.inc"')]
    items = (HOST.parent / "g_items.c").read_text(encoding="utf-8")
    begin = items.rindex("//====", 0, items.index("/* A dropped CoD weapon"))
    inventory = items[begin:items.index("#if defined(COD1_GSC_TEST_WIP)",items.index("static int G_Cod1PickupWeapon("))]
    shared = (ROOT / "src/game/bg_cod1_inventory.h").read_text(encoding="utf-8")
    start = shared.index("static int CW_OwnsAmmoPair(")
    inventory = shared[start:shared.index("\n}",start)+2] + "\n" + inventory
    factory = (HOST / "g_cod1_actor_drop_factory.inc").read_text(encoding="utf-8")
    coverage = factory[factory.index("static int DropActorQueueCovered("):factory.index("static int DropActorLease(")]
    code = FIXTURE.replace("@ACTUAL@", "\n".join([fields, read, frame, nav[:nav.index("\n}") + 2], pickup, inventory, coverage]))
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
