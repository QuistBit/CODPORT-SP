"""Exercise the campaign model getter on named, registered BSP health pickups."""
import argparse
from pathlib import Path
import subprocess
import tempfile

ROOT = Path(__file__).resolve().parents[2]
GAME = ROOT / "tools/source-revisions/campaign/src/game"
SRC = ROOT / "src/game"

FIXTURE = r"""
#define _CRT_SECURE_NO_WARNINGS
#include <assert.h>
#include <stdio.h>
#include <limits.h>
#include <string.h>
#define COD1_GSC_TEST_WIP 1
#include "g_local.h"
#include "../qcommon/cod1_exact_bytes_r242.h"
#include <stddef.h>
#include "g_cod1_entity_host.h"
#include "bg_cod1_script_entity.h"
#include "g_cod1_path_entity_host.h"

level_locals_t level;
gentity_t g_entities[MAX_GENTITIES];
gitem_t bg_itemlist[4];
int bg_numItems=4;
static int g_cod1MapEntities=1,cod1EntityActive=1,cod1EntityReady=1;
static uint64_t cod1EntityEpoch;
static unsigned cod1EntityGeneration[MAX_GENTITIES],cod1EntityRetired[MAX_GENTITIES];
static unsigned cod1ScriptReservation[MAX_GENTITIES];
static unsigned char cod1ActorByEntity[MAX_GENTITIES],cod1SentientByEntity[MAX_GENTITIES];
static GscEntityHost entityHost;
static GscEntityFieldHost unused;
static struct {GscMapExecutionCertificate map_certificate;} cod1ActorPrefixHost;
static int fault,checks,queries,actors,expected;
static GscEntityRef ref;
#define SLOT (MAX_CLIENTS+3)
#define Q_stricmp _stricmp
#define G_Cod1VehicleBodyPublished(a) 0
#define G_Cod1EntityHost() (&entityHost)
#define Cod1WeaponMaskCurrent(slot) checkWeapon(slot)
static int weaponChecks,weaponLimit;
static int checkWeapon(unsigned slot){
 assert(slot==SLOT);
 return ++weaponChecks<=weaponLimit;
}
#define Cod1WeaponMaskCapture(ref,e,item) 0
void FinishSpawningItem(gentity_t *e){}
void Touch_Item_Auto(gentity_t *e,gentity_t *o,trace_t *t){}
void Use_Item(gentity_t *e,gentity_t *o,gentity_t *a){}
@BIRTH@
#define Cod1ActorPrefixPrivate(p,n) 0
#define Cod1AiPrivate(p,n) Cod1AiOverlap(p,n,g_entities,sizeof(g_entities))
#define G_Cod1EntityStorageProtected(p,n) 0
#define G_Cod1SpawnerIntakeIdentity(ref) 0
#define Cod1PathEntitySpawnerCurrent(ref) 0
#define G_Cod1PathTriggerMultipleCurrent(ref) 0
#define G_Cod1EntityReadModelField(a,b,c,d) 0
#define G_Cod1PlayerHealthFieldRead(...) 0
#define G_Cod1EntityReadClassnameField(...) 0
#define G_Cod1SpawnerCountRead(...) 0
#define Cod1CampaignVehicleField(...) 0
#define G_Cod1ActorReadMapModelField(...) (++actors,0)
#define G_Cod1ActorReadMapPoseField(...) 0
#define G_Cod1ActorReadRuntimeField(...) 0
#define G_Cod1ActorTrainingFieldHost() (&unused)
@FIELDS@

static int mapCurrent(uint64_t receipt){
 ++checks;
 if(fault==1&&checks==1)return 0;
 if(fault==2&&checks==2)++cod1EntityGeneration[SLOT];
 if(fault==3&&checks==2)++cod1ActorPrefixHost.map_certificate.receipt;
 return receipt==77;
}
void trap_GetConfigstring(int id,char *out,int n){
 gentity_t *e=g_entities+SLOT;
 C1HealthMask *h=cod1HealthMasks+SLOT;
 C1PathEntityRecord *r=cod1PathEntities+SLOT;
 GscStringCastValue value;
 ++queries;assert(id==CS_MODELS+expected&&n>MAX_QPATH);
 if(fault==4){memset(out,'x',n);return;}
 strcpy(out,fault==5?"xmodel/other":fault==6?"":e->model);
 switch(fault){
 case 7:++level.time;break;
 case 8:level.restarted=1;break;
 case 9:++cod1EntityEpoch;break;
 case 10:++ref.generation;break;
 case 11:e->inuse=0;break;
 case 12:e->s.modelindex2++;break;
 case 13:e->item->giType=IT_WEAPON;break;
 case 14:e->targetname="other";break;
 case 15:cod1SentientByEntity[SLOT]=1;break;
 case 16:r->present=0;break;
 case 17:++r->entity.generation;break;
 case 18:++r->entity.slot;break;
 case 19:h->phase=5;break;
 case 20:++h->modelIndex;break;
 case 21:++h->snapshot.spawnflags;break;
 case 22:assert(!Cod1CampaignFieldRead(NULL,&ref,"model",&value,NULL,0));break;
 case 23:cod1ScriptReservation[SLOT]=ref.generation+1;break;
 case 24:e->r.linked=0;break;
 }
}
/* Model rows 67..69 in iteration-0539. These are separate from the
 * engine registration number, and the port's own item descriptor. */
static char *names[]={"item_health_small","item_health","item_health_large"};
static char *paths[]={"xmodel/health_small","xmodel/health_medium","xmodel/health_large"};
static void setup(int size,int model,int linked){
 gentity_t *e=g_entities+SLOT;
 gitem_t *item=bg_itemlist+size+1;
 fault=queries=checks=actors=0;expected=model;
 level.time=5000;level.num_entities=SLOT+1;level.spawning=1;level.restarted=0;
 cod1EntityEpoch=19;cod1EntityGeneration[SLOT]+=3;cod1ScriptReservation[SLOT]=0;
 cod1ActorByEntity[SLOT]=cod1SentientByEntity[SLOT]=0;cod1EntityRetired[SLOT]=0;
 entityHost.validate=EntityValidate;
 cod1ActorPrefixHost.map_certificate=(GscMapExecutionCertificate){77,mapCurrent};
 memset(e,0,sizeof(*e));e->s.number=SLOT;e->inuse=1;e->classname="noclass";
 Cod1PathEntityMapBirth(e);
 e->classname=names[size];e->model=paths[size];e->targetname="auto1636";
 e->scriptStatus.scriptEventIndex=-1;
 item->classname=e->classname;item->giType=IT_HEALTH;
 Cod1PathEntityDispatch(e);
 assert(G_Cod1PathHealthStart(e,item,&ref));
 e->item=item;e->s.modelindex2=model;e->think=FinishSpawningItem;e->nextthink=level.time+2*FRAMETIME;
 G_Cod1PathHealthPending(e,&ref);level.spawning=0;
 assert(cod1HealthMasks[SLOT].phase==2);
 if(linked){
  level.time=e->nextthink;e->nextthink=0;e->scriptStatusCurrent=e->scriptStatus;
  assert(G_Cod1PathHealthFinishStart(e,&ref)==1);
  e->s.eType=ET_ITEM;e->s.modelindex=(int)(item-bg_itemlist);
  e->r.contents=CONTENTS_TRIGGER|CONTENTS_ITEM;e->r.linked=1;
  e->touch=Touch_Item_Auto;e->use=Use_Item;
  G_Cod1PathHealthFinished(e,&ref);
  assert(cod1HealthMasks[SLOT].phase==4);
 }
 assert(queries==(linked?3:1));queries=0;
}
static void readField(int accepted,int calls){
 GscStringCastValue v,before;
 memset(&v,0xa5,sizeof(v));before=v;queries=checks=actors=0;
 assert(Cod1CampaignFieldRead(NULL,&ref,"MoDeL",&v,NULL,0)==accepted);
 assert(!cod1MapModelReading&&!cod1HealthReadBusy&&queries==calls);
 if(accepted){
  assert(checks==2&&!actors&&v.type==1&&!strcmp(v.string,g_entities[SLOT].model));
 }else assert(!memcmp(&before,&v,sizeof(v)));
}
static void verifyShadows(void){
 C1HealthMask h={0};
 gentity_t image;
 /* Make the two accepted values differ in every lane. A one-byte
  * mutation must never be treated as a mixture of the two shadows. */
 memset(&h.snapshot,0xaa,sizeof(h.snapshot));
 memset(&h.snapshot.scriptStatus,0x55,sizeof(h.snapshot.scriptStatus));
 for(int copy=0;copy<2;++copy){
  memcpy(&image,&h.snapshot,sizeof(image));
  if(copy)image.scriptStatusCurrent=image.scriptStatus;
  assert(Cod1HealthSnapshotMatches(&image,&h));
  for(size_t i=0;i<sizeof(image);i++){
   ((unsigned char*)&image)[i]^=1;
   assert(!Cod1HealthSnapshotMatches(&image,&h));
   ((unsigned char*)&image)[i]^=1;
  }
 }
}
static void verifyRegistration(void){
 C1HealthMask*h=cod1HealthMasks+SLOT;
 gentity_t*e=g_entities+SLOT;
 for(int phase=1;phase<=4;++phase){
  int constructing=phase==1||phase==3;
  char out[MAX_QPATH]="untouched";
  setup(1,27,phase==4);
  /* Count the registry boundary separately from the real definition and
   * ownership checks exercised by run_campaign_weapon_pickup_test.py. */
  cod1PathEntities[SLOT].kind=9;
  e->item->giType=h->item.giType=IT_WEAPON;h->phase=phase;
  weaponChecks=0;weaponLimit=INT_MAX;
  assert(G_Cod1PathHealthDataCurrent(&ref)&&weaponChecks==constructing);
  weaponChecks=0;h->modelIndex=MAX_MODELS;
  assert(!Cod1HealthReadResource(&ref,out,sizeof(out))&&!weaponChecks&&!queries);
  h->modelIndex=27;
  weaponChecks=0;weaponLimit=0;
  assert(!Cod1HealthReadResource(&ref,out,sizeof(out))&&weaponChecks==1&&!queries);
  weaponChecks=0;weaponLimit=1;
  assert(!Cod1HealthReadResource(&ref,out,sizeof(out))&&weaponChecks==2&&queries==1);
  assert(!strcmp(out,"untouched"));
  weaponChecks=queries=0;weaponLimit=INT_MAX;
  assert(Cod1HealthReadResource(&ref,out,sizeof(out))&&weaponChecks==2&&queries==1);
  assert(!strcmp(out,e->model));
 }
}
int main(void){
 int i,j,k;
 gentity_t *e=g_entities+SLOT;
 C1PathEntityRecord *r=cod1PathEntities+SLOT;
 C1HealthMask *h=cod1HealthMasks+SLOT;
 GscStringCastValue flags;
 setup(1,27,1);
 assert(ActorScriptClassify(NULL,&ref,"model",NULL,0)==GSC_ENTITY_FIELD_VALUE);
 if(!Cod1CampaignFieldRead(NULL,&ref,"model",&flags,NULL,0)){
  assert(actors==1&&!queries);
  puts("OLD: named live item_health.model reaches the Actor reader without a configstring query");
  return 2;
 }
 for(i=0;i<3;i++)for(j=0;j<2;j++)for(k=0;k<3;k++){
  int indexes[]={1,27,MAX_MODELS-1};
  setup(i,indexes[k],j);
  assert(Cod1CampaignFieldRead(NULL,&ref,"spawnflags",&flags,NULL,0));
  assert(flags.type==5&&flags.integer==e->spawnflags&&!queries);
  readField(1,1);
 }
 for(i=1;i<=24;i++){setup(1,27,1);fault=i;readField(0,i==1?0:1);}
 setup(1,27,1);
 ++r->entity.generation;readField(0,0);--r->entity.generation;
 ++r->entity.slot;readField(0,0);--r->entity.slot;
 r->kind=9;readField(0,0);r->kind=8;
 r->birth=4;readField(0,0);r->birth=3;
 h->phase=3;readField(0,0);h->phase=4;
 ++h->modelIndex;readField(0,0);--h->modelIndex;
 e->s.modelindex2=0;readField(0,0);e->s.modelindex2=27;
 ++e->s.modelindex;readField(0,0);--e->s.modelindex;
 cod1ActorByEntity[SLOT]=1;readField(0,0);cod1ActorByEntity[SLOT]=0;
 cod1EntityRetired[SLOT]=1;readField(0,0);cod1EntityRetired[SLOT]=0;
 assert(!Cod1CampaignFieldRead(NULL,&ref,"model",(GscStringCastValue*)h,NULL,0));
 assert(!Cod1CampaignFieldRead(NULL,&ref,"model",(GscStringCastValue*)e->item,NULL,0));
 assert(!Cod1CampaignFieldRead(NULL,&ref,"model",(GscStringCastValue*)&ref,NULL,0));
 readField(1,1);
 puts("PASS 3 BSP health rows x 2 phases x 3 model indices, 24 callback failures, 13 invalid inputs");
 verifyShadows();verifyRegistration();
 printf("PASS %u shadow byte edits and all four registration phases\n",(unsigned)(2*sizeof(gentity_t)));
 return 0;
}
"""


def source(path):
    p = GAME / path
    return (p if p.exists() else SRC / path).read_text(encoding="utf-8")


def function(text, signature):
    start = text.index(signature)
    return text[start:text.index("\n}", start)+2]


def build():
    host = source("gsc_host/g_cod1_entity_host.c")
    fields = source("gsc_host/g_cod1_actor_bootstrap_host.inc")
    ai = source("gsc_host/g_cod1_ai_array_host.inc")
    path = source("g_cod1_path_entity_registry.inc")
    health = source("g_cod1_health_mask.inc")
    birth = [function(host, name) for name in (
        "static void EntityError( char *error", "int G_Cod1EntitySameAllocation( const",
        "int G_Cod1EntityCapture( const", "int G_Cod1ScriptBlastNonActor(",
        "static int EntityValidate( void *user")]
    birth.extend([path[path.index("typedef struct {"):path.index("static int Cod1PathProjectionActive(")],
                  function(path, "static void Cod1PathEntityMapBirth("),
                  function(path, "static void Cod1PathEntityDispatch("),
                  function(path, "static int Cod1PathEntityOverlap("),
                  health[health.index("typedef struct {"):health.index("void G_Cod1PathHealthHandoff(")]])
    handlers = [function(ai, "static int Cod1AiOverlap("), function(ai, "static int Cod1AiRefEqual("),
                function(source("gsc_host/g_cod1_actor_script_fields.inc"), "static int ActorScriptClassify("),
                fields[fields.index("static const char *Cod1CampaignPlayerHealthName("):
                       fields.index('#include "../g_cod1_vehicle.h"', fields.index("static int Cod1CampaignModelValue("))],
                function(fields, "static int Cod1CampaignFieldRead(")]
    return FIXTURE.replace("@BIRTH@", "\n".join(birth)).replace("@FIELDS@", "\n".join(handlers))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--asan", action="store_true")
    args = parser.parse_args()
    flags = ["/Od", "/Zi", "/fsanitize=address"] if args.asan else ["/O2"]
    includes = ["/I"+str(base / folder) for base in (GAME, SRC)
                for folder in ("", "gsc_host", "cod1_gsc")]
    with tempfile.TemporaryDirectory() as work:
        path = Path(work)
        (path / "health.c").write_text(build(), encoding="utf-8")
        subprocess.run(["cl", "/nologo", "/W3", "/MT", "/std:c11", *flags, *includes,
                        "health.c", "/link", "/incremental:no"], check=True, cwd=path)
        subprocess.run([path / "health.exe"], check=True, cwd=path)


if __name__ == "__main__":
    main()
