"""Link and execute independent vehicle and turret precache calls on x86.

The real Session, VM, VEHICLEFILE reader, alias bank, CW definitions,
descriptors and item registration run together. Only the server VFS,
model lookup and configstring boundaries are controlled by the test.
"""
import argparse
from pathlib import Path
import subprocess
import tempfile

from run_campaign_vehicle_event_test import ROOT, CAMPAIGN, stage

GAME = ROOT / "src/game"
LANE = CAMPAIGN / "src/game"

CHECK = r"""
#include <assert.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <stdint.h>
#include "gsc_session.h"
#include "q_shared.h"
#include "bg_public.h"
#define Q_stricmp _stricmp
#define Q_stricmpn _strnicmp
#define COD1_WEAPONDEF_IMPLEMENTATION
#include "bg_cod1_item_precache.h"
#include "bg_cod1_vehicle_resources14.h"

void __cdecl G_Printf(const char*fmt,...){(void)fmt;}
static GscSession *gscTestSession;
static uint64_t gscTestId,gscVehicleBankEpoch,gscSoundEpoch;
static int gscVehicleBusy,gscTestStopRequested,gscTestCompleted;
static struct {int time,spawning,restarted;}level;
static C1VR14Bank gscVehicleBank,scratch;
static char gscSoundIndices[256][128];
static int scenario,models,writes,reads,releases,lookups,attempts;
static cod1ItemState_t state;
static char primary[192];
static uint64_t G_Cod1EntityMapEpoch(void){return 44;}
static int GscVehiclePrivate(const void*p,size_t n){
 return C1V14_Overlap(p,n,&gscVehicleBank,sizeof(gscVehicleBank))||
  C1V14_Overlap(p,n,gscSoundIndices,sizeof(gscSoundIndices));
}
static void GscTestError(char*error,size_t n,const char*reason){
 if(n)snprintf(error,n,"%s",reason);
}
#define G_DPrintf(...) ((void)0)
@SCENE@
static int GscTestItemTime(const GscTestItemScene*lease,int now){
 GscSessionSnapshot view;
 return GscTestItemIdentity(lease)&&gscTestItemInitialization&&
    gsc_session_snapshot(gscTestSession,&view)&&view.state==GSC_SESSION_RUNNING&&
    view.session_id==gscTestId&&view.logical_ms==now;
}
static int GscTestItemMarker(const GscTestItemScene*lease,int now,int running){
 GscSessionTiming t;
 return running?GscTestItemTime(lease,now):GscTestItemIdentity(lease)&&
    gsc_session_timing(gscTestSession,&t)&&t.state==GSC_SESSION_PREPARED&&!t.busy;
}
static int gscVehicleFramesSelected=1,gscVehicleCancelled;
typedef struct {
 int present,committed,freeing,firstThink,weaponItem;
 unsigned weaponRevision,weaponHash;
 uint64_t weaponEpoch,weaponIncarnation,program;
 GscEntityRef owner;
 C1V14Record record;
} GscVehicleRow;
static GscVehicleRow gscVehicles[C1V14_CAPACITY];
static int GscVehiclePrepared(GscVehicleRow*r){return r->present&&!r->freeing&&r->owner.epoch==44;}
@TRANSACTION@
static int GscTestItemModel(const GscTestItemTransaction*t,const char*name){
 if(!*name)return GscTestItemTransactionCurrent(t);
 assert(!strncmp(name,"xmodel/",7)&&GscTestItemTransactionCurrent(t));
 ++models;
 if(scenario==22)gscVehicles[0].owner.generation++;
 if(scenario==23)gscVehicleBank.definitions[0].turretWeapon[1]='x';
 if(scenario==24)gscVehicleCancelled=1;
 if(scenario==25)gscTestItem.incarnation++;
 if(scenario==26)CW_RegistryChanged();
 if(scenario==6)gscVehicleBank.definitions[0].turretWeapon[0]='X';
 if(scenario==7)gscSoundIndices[1][0]='X';
 if(scenario==8)gscVehicleBankEpoch++;
 return scenario!=9;
}
static void trap_SetConfigstring(int index,const char*value){
 assert(index==CS_COD1_ITEM_PRECACHE&&CI_DecodeState(value,&state));
 ++writes;if(scenario==10)CW_RegistryChanged();
}
@PUBLISH@
#include "gsc_host/g_cod1_turret_precache.inc"
#include "gsc_host/g_cod1_vehicle_weapon.inc"

static int list(void*u,char*out,size_t cap){
 const char names[]="Heavy\0Wing\0";
 assert(cap>=sizeof(names));memcpy(out,names,sizeof(names));return 2;
}
static int readfile(void*u,const char*path,char**out,size_t*n){
 static char heavy[]="VEHICLEFILE\\type\\tank\\turretWeapon\\Big_Gun\\lowIdleSnd\\motor\\turretSpinSnd\\spin";
 static char wing[]="VEHICLEFILE\\type\\plane\\lowIdleSnd\\Motor";
 if(!strcmp(path,"vehicles/Heavy"))*out=heavy;
 else {assert(!strcmp(path,"vehicles/Wing"));*out=wing;}
 *n=strlen(*out);++lookups;return 1;
}
static int live(void*u){return 1;}
static void drop(void*u,char*p){assert(p);++releases;}
static void weapon(const char*name,const char*model){
 char t[512];
 int n=snprintf(t,sizeof(t),"WEAPONFILE\\weaponType\\bullet\\worldModel\\%s\\damage\\120",model);
 int i=cwCount++;assert(CW_Parse(cwDefs+i,name,t,n)>=0);cwFamilyRoot[i]=i;
}
static void prepare(void){
 C1VR14Files files={NULL,live,list,readfile,drop};
 memset(&gscTestItem,0,sizeof(gscTestItem));memset(gscSoundIndices,0,sizeof(gscSoundIndices));
 models=writes=reads=releases=lookups=attempts=0;
 strcpy(gscSoundIndices[1],"MOTOR");
 gscVehicleBankEpoch=gscSoundEpoch=44;level.time=1234;
 assert(C1VR14_Load(&files,gscSoundIndices,&scratch,&gscVehicleBank));
 assert(lookups==2&&releases==2&&gscVehicleBank.count==2);
 memcpy(gscSoundIndices,gscVehicleBank.aliases,sizeof(gscSoundIndices));
 strcpy(gscSoundIndices[3],"unrelated");
 assert(C1VR14_Definition(&gscVehicleBank,gscSoundIndices,"HEAVY")==0);
 assert(C1VR14_Definition(&gscVehicleBank,gscSoundIndices,"Wing")==1);
 assert(gscVehicleBank.definitions[0].soundIndexes[0]==1);
 assert(gscVehicleBank.definitions[0].soundIndexes[4]==2);
 assert(gscVehicleBank.definitions[1].soundIndexes[0]==1);
 CW_ResetRegistry();
 weapon("big_gun","primary");weapon("mounted","secondary");weapon("gear","gear");
 gscTestItem.epoch=UINT64_C(0x100000008);gscTestItem.incarnation=1;gscTestItem.map_epoch=44;
 gscTestItem.module_ready=1;gscTestItem.module_id=1;gscTestItem.owned=1;
 gscTestItem.fingerprint=CI_Fingerprint();gscTestItem.registry_revision=CW_RegistryRevision();
 memset(gscVehicles,0,sizeof(gscVehicles));
 gscTestItem.marker_ready=1;gscVehicleCancelled=0;
 gscTestItemInitialization=1;gscVehicleBusy=0;GscTurretPrecacheReset();
 if(scenario==1)gscVehicleBankEpoch++;
 if(scenario==2)gscSoundIndices[1][0]='X';
 if(scenario==3)gscVehicleBank.count=33;
 if(scenario==4)strcpy(gscVehicleBank.definitions[0].turretWeapon,"absent");
 if(scenario==5)gscVehicleBusy=1;
}
static int lookup(void*u,const char*a,const char*b,GscEntityRef*e,int*f,char*m,size_t n){abort();return 0;}
static int origin(void*u,const GscEntityRef*e,const float*p,char*m,size_t n){abort();return 0;}
static int valid(void*u,const GscEntityRef*e){
 assert(scenario>=20);
 return e->slot==84&&e->generation==127&&e->epoch==44;
}
static uint64_t expected_program;
static int constructed,committed,cancelled;
static int spawn(void*u,const GscVehicleSpawnRequest*q,GscVehicleSpawnTicket*out,
                 char*err,size_t n,int(*current)(void*),void*c){
 assert(current(c)&&q->program==expected_program&&!strcmp(q->definition,"heavy"));
 assert(q->precache_operation==3&&q->now_ms==0&&gscTestItem.operation_id==2);
 assert(!gsc_session_vehicle_item(gscTestSession,gscTestId,expected_program));
 out->entity=(GscEntityRef){44,84,127};out->program=q->program;out->operation=27;
 ++constructed;
 GscVehicleRow *r=gscVehicles+1;
 r->owner=out->entity;r->present=1;r->program=q->program;
 gscVehicleBusy=1;
 assert(GscVehicleRegisterWeapon(r,q,err,n)&&GscVehicleWeaponReady(r));
 gscVehicleBusy=0;
 assert(r->weaponItem==1&&gscTestItem.operation_id==3&&writes==2);
 if(scenario==21)((GscVehicleSpawnRequest*)q)->precache_operation++;
 return 1;
}
static int finish(void*u,const GscVehicleSpawnTicket*t,int commit,
                  char*err,size_t n,int(*current)(void*),void*c){
 assert(t->operation==27&&t->program==expected_program&&valid(NULL,&t->entity));
 if(commit){assert(current(c));committed++;}else cancelled++;
 return 1;
}
static int player(void*u,const GscPlayerNativeRequest*q,GscPlayerNativeResult*r,char*err,size_t n,int(*f)(void*),void*c){abort();return 0;}
static int gate(void*u,uint64_t id,int t,int kind,int phase,int*on,char*e,size_t n){*on=0;return 1;}
static int output(void*u,uint64_t id,int t,const GscConsoleEvent*v,char*e,size_t n){abort();return 0;}
static int fog(void*u,uint64_t id,int now,const GscFogEvent*e){abort();return 0;}
static int script(void*u,const char*path,GscSessionSource*src,char*err,size_t n){
 const char*text=NULL;
 if(!strcmp(path,"maps/driver.gsc"))text=primary;
 if(!strcmp(path,"maps/equipment.gsc"))text=
  "prepare(name){precacheVehicle(name);precacheTurret(\"mounted\");"
  "precacheItem(\"gear\");a=precacheVehicle(\"wing\");if(isdefined(a))precacheVehicle(\"bad\");"
  "precacheVehicle(\"HEAVY\");}";
 if(!text){fprintf(stderr,"unexpected file %s\n",path);return 0;}
 src->data=text;src->size=strlen(text);src->token=NULL;++reads;return 1;
}
static void release(void*u,const GscSessionSource*s){++releases;}
static int watch(void*u,const GscVehiclePrecacheRequest*q,char*err,size_t n,int(*f)(void*),void*c){
 const GscVehiclePrecacheHost*h=GscVehiclePrecacheProvider();
 if(!scenario){
  assert(q->operation==(attempts==0?1:attempts==1?4:5)&&q->now_ms==0&&q->program);
  assert(f(c));
 }
 ++attempts;
 return h->invoke(h->user,q,err,n,f,c);
}
static void verify(int stack,int bad){
 char error[512]={0};
 GscSessionHost source={1,NULL,script,release,fog};
 GscEntityHost entities={NULL,lookup,origin,valid};
 GscEntityAccessHost access={0};
 GscEntityControlHost controls={0};
 GscSessionConsoleHost console={NULL,gate,output,output};
 GscPlayerNativeHost p={NULL,player};
 GscSessionPrecacheItemHost items={NULL,GscTestItemPublish};
 GscVehiclePrecacheHost vh={NULL,watch};
 GscVehicleSpawnHost factory={NULL,spawn,finish};
 GscSession *s;
 int ok;
 scenario=bad;prepare();
 strcpy(primary,"main(){maps\\equipment::prepare(\"Heavy\");}");
 if(bad==4)strcpy(primary,"main(){precacheVehicle(\"Heavy\");precacheTurret(\"mounted\");}");
 if(bad==11)strcpy(primary,"main(){precacheVehicle(\"unknown\");}");
 if(bad==12)strcpy(primary,"main(){wait .05;precacheVehicle(\"Heavy\");}");
 if(bad==13)strcpy(primary,"main(){precacheVehicle(123);}");
 if(bad==14)strcpy(primary,"main(){precacheVehicle();}");
 if(bad==15)strcpy(primary,"main(){precacheVehicle(\"Heavy\",precacheTurret(\"mounted\"));}");
 if(bad==16)strcpy(primary,"main(){a=\"Wing\";precacheVehicle(a);}");
 if(bad==17)strcpy(primary,"main(){precacheVehicle(\"Wing\");}precacheVehicle(a){precacheTurret(\"mounted\");}");
 if(bad==18)strcpy(primary,"main(){a=42;precacheVehicle(a);}");
 if(bad>=20)strcpy(primary,"main(){precacheTurret(\"mounted\");"
   "v=spawnVehicle(\"model\",\"name\",\"heavy\",(1,2,3),(4,5,6));precacheItem(\"gear\");wait .05;}");
 controls.setorigin=origin;
 s=gscTestSession=gsc_session_create_with_dynamic_randomfloat(&source,&entities,&access,&controls,
   NULL,NULL,NULL,NULL,NULL,NULL,&console,NULL,NULL,NULL,NULL,NULL,NULL,NULL,NULL,NULL,NULL,&items,
   NULL,NULL,NULL,NULL,NULL,NULL,NULL,NULL,NULL,error,sizeof(error));
 #define MUST(call) do{if(!(call)){fprintf(stderr,"%s stack=%d scenario=%d %s\n",#call,stack,bad,error);abort();}}while(0)
 MUST(s&&gsc_session_select_r198_execution(s,&p,error,sizeof(error)));
 MUST(gsc_session_select_turret_precache(s,GscTurretPrecacheProvider(),error,sizeof(error)));
 if(bad==19)MUST(gsc_session_select_map_game_array(s,error,sizeof(error)));
 if(bad>=20)MUST(gsc_session_select_vehicle_spawn(s,&factory,error,sizeof(error)));
 if(bad!=16){
  MUST(gsc_session_select_vehicle_precache(s,&vh,error,sizeof(error)));
  assert(!gsc_session_select_vehicle_precache(s,&vh,error,sizeof(error)));
 }
 ok=gsc_session_load(s,"maps/driver.gsc",1,&gscTestId,error,sizeof(error));
 assert(reads&&reads+2==releases);
 if(bad==13||bad==14||bad==16){
  assert(!ok&&!models&&!attempts&&!writes&&error[0]);
 }else{
  MUST(ok);
  gscTestItem.session=s;gscTestItem.id=gscTestId;
  if(stack)MUST(gsc_session_select_stack_vm(s,gscTestId,error,sizeof(error)));
  if(bad==19){
   const unsigned char root[]={'G','S','G',1,1,0,0,0};
   gscTestItem.mode=43;
   MUST(!GscTestItemCarry(0,error,sizeof(error)));
   MUST(gsc_session_game_unpack(s,gscTestId,root,sizeof(root)));
   MUST(!gsc_session_game_item(s,gscTestId+1));
   MUST(GscTestItemCarry(0,error,sizeof(error)));
   MUST(GscTestItemCarry(0,error,sizeof(error)));
   MUST(gscTestItem.operation_id==1&&state.operation_id==1&&models==1&&writes==1);
  }
  expected_program=gsc_session_prepared_program_identity(s,gscTestId);
  if(bad>=20){
   GscVehicleRow *r=gscVehicles;
   r->program=expected_program;r->present=r->committed=r->firstThink=1;
   r->owner=(GscEntityRef){44,13,71};
   gscTestItem.mode=43;constructed=committed=cancelled=0;
   MUST(expected_program&&!gsc_session_game_item(s,gscTestId));
   MUST(!gsc_session_vehicle_item(s,gscTestId+1,expected_program));
   MUST(!gsc_session_vehicle_item(s,gscTestId,expected_program+1));
   if(bad>=22){
    MUST(!GscVehicleWeaponsBegin(error,sizeof(error))&&!r->weaponItem&&!gscVehicleBusy);
    MUST(gsc_session_destroy(s,error,sizeof(error)));gscTestSession=NULL;return;
   }
   MUST(GscVehicleWeaponsBegin(error,sizeof(error))&&GscVehicleWeaponReady(r));
   MUST(r->weaponItem==1&&state.operation_id==1&&writes==1);
   MUST(!GscVehicleWeaponsBegin(error,sizeof(error)));
   error[0]=0;
  }else MUST(!gsc_session_vehicle_item(s,gscTestId,expected_program));
  ok=gsc_session_start(s,gscTestId,level.time,error,sizeof(error));
  MUST(!gsc_session_vehicle_item(s,gscTestId,expected_program));
  if(!bad){
   MUST(ok);
   assert(reads==2&&attempts==3&&lookups==2&&models==3&&writes==3);
   assert(gscTestItem.operation_id==5&&state.operation_id==3&&state.fingerprint==CI_Fingerprint());
   for(int i=1;i<=3;i++)assert(gscTestItem.complete[i]&&state.registered[i]);
  }else if(bad>=20){
   MUST(constructed==1&&committed==(bad==20)&&cancelled==(bad==21));
   if(bad==20){
    MUST(ok&&models==3&&writes==3&&state.operation_id==4&&gscTestItem.operation_id==4);
    for(int i=1;i<=3;i++)MUST(gscTestItem.complete[i]&&state.registered[i]);
    GscVehicleSpawnRequest late={0};
    GscVehicleRow fresh=gscVehicles[0];
    fresh.weaponItem=0;fresh.weaponRevision=fresh.weaponHash=0;
    fresh.weaponEpoch=fresh.weaponIncarnation=0;
    gscVehicleBusy=1;gscTestItemInitialization=0;
    gscTestItem.complete[1]=0;
    MUST(!GscVehicleRegisterWeapon(&fresh,&late,error,sizeof(error)));
    MUST(!GscVehicleWeaponReady(gscVehicles));
    gscTestItem.complete[1]=1;
    MUST(GscVehicleRegisterWeapon(&fresh,&late,error,sizeof(error))&&GscVehicleWeaponReady(&fresh));
    MUST(writes==3&&gscTestItem.operation_id==4);
    gscTestItem.incarnation++;MUST(!GscVehicleWeaponReady(&fresh));gscTestItem.incarnation--;
    gscTestItem.epoch++;MUST(!GscVehicleWeaponReady(&fresh));gscTestItem.epoch--;
    gscVehicles[0].weaponHash++;MUST(!GscVehicleWeaponReady(gscVehicles));
    CW_RegistryChanged();MUST(!GscVehicleWeaponReady(&fresh));gscVehicleBusy=0;
   }else MUST(!ok&&error[0]&&gscTestItem.operation_id==3);
  }else if(bad==19){
   MUST(ok&&attempts==3&&models==3&&writes==3);
   MUST(gscTestItem.operation_id==6&&state.operation_id==4);
   MUST(!gsc_session_game_item(s,gscTestId)&&!GscTestItemCarry(1,error,sizeof(error)));
   for(int i=1;i<=3;i++)MUST(gscTestItem.complete[i]&&state.registered[i]);
  }else if(bad==4){
   MUST(ok);
   assert(attempts==1&&writes==1&&models==1&&state.operation_id==2);
   assert(!state.registered[1]&&state.registered[2]);
  }else if(bad==15){
   MUST(ok);
   assert(attempts==1&&writes==2&&models==2&&state.operation_id==2);
   assert(state.registered[1]&&state.registered[2]);
  }else if(bad==17){
   MUST(ok);assert(!attempts&&models==1&&state.registered[2]);
  }else if(bad==12){
   MUST(ok);
   assert(!gsc_session_advance(s,gscTestId,level.time+100,error,sizeof(error)));
   assert(!attempts&&!models&&strstr(error,"before any wait"));
  }else{
   if(ok)fprintf(stderr,"unexpected success %d\n",bad);
   assert(!ok&&error[0]&&attempts==(bad==18?0:1));
   if(bad<6||bad>10)assert(!models&&!writes);
   if(bad==9)assert(models==1&&!writes&&gscTestItem.failed);
  }
 }
 MUST(gsc_session_destroy(s,error,sizeof(error)));
 gscTestSession=NULL;
 #undef MUST
}
int main(void){
 for(int stack=0;stack<=1;stack++){
  for(int bad=0;bad<=26;bad++)verify(stack,bad);
  printf("PASS mode=%d carried and placed weapon, spawnVehicle token, linked vehicle, built-in weapon, added turret, item, plane, duplicate, shadow, extra, weapon miss and registration fences\n",stack);
 }
 return 0;
}
"""


def driver():
    item = (LANE / "gsc_host/g_cod1_item_precache_host.inc").read_text(encoding="utf-8")
    a = item.index("typedef struct {")
    b = item.index("static int GscTestItemCurrentClockChecked", a)
    scene = item[a:item.index("\n}", item.index("static int GscTestItemIdentity(", a))+2]
    c = item.index("} GscTestItemTransaction;", b)
    transaction = item[item.rindex("typedef struct {", b, c):item.index("static int GscTestItemModel(", c)]
    a = item.index("static int GscTestItemPublishPhase(")
    pub = item[a:item.index("\n}", item.index("static int GscTestItemCarry(", a))+2]
    return CHECK.replace("@SCENE@", scene).replace("@TRANSACTION@", transaction).replace("@PUBLISH@", pub)


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--asan", action="store_true")
    args = parser.parse_args()
    with tempfile.TemporaryDirectory() as temp:
        path = Path(temp)
        stage(path)
        # Quoted includes in the base resource loader must see the active vehicle type.
        for src in (GAME / "bg_cod1_vehicle_resources14.h", LANE / "bg_cod1_vehicle14.h"):
            (path / src.name).write_bytes(src.read_bytes())
        (path / "precache.c").write_text(driver(), encoding="utf-8")
        flags = ["/Od", "/Zi", "/fsanitize=address"] if args.asan else ["/O2"]
        subprocess.run(["cl", "/nologo", "/W3", "/std:c11", "/MT", "/Gy", "/Gw", *flags,
                        "/D_CRT_SECURE_NO_WARNINGS", "/Isrc/game", "/Isrc/game/cod1_gsc",
                        "/I", LANE, "/I", GAME, "/I", GAME.parent / "qcommon",
                        "precache.c", "src/game/cod1_gsc/gsc_fixture.c",
                        "src/game/cod1_gsc/gsc_native_imports.c", "src/game/cod1_gsc/gsc_session.c",
                        "/link", "/opt:ref", "/incremental:no"], cwd=path, check=True)
        subprocess.run([path / "precache.exe"], cwd=path, check=True)


if __name__ == "__main__":
    main()
