"""Static campaign fixture for independent native vehicle and handheld rockets.
No map, archive, world or session is loaded. Uses the vehicle flight test services,
the real navigation row and receipt, typed path fallback and real linked bodies.
Stubbed script/actor/turret/item ownership is absent on a freshly allocated missile.
"""
from pathlib import Path
import sys
import argparse
import tempfile
import subprocess
from run_campaign_vehicle_flight_test import GAME, LANE, source as flight_source, stage

NAV = r"""
#include <stddef.h>
#include "bg_cod1_inventory.h"
#define G_Cod1MapEntities() 1
void G_ExplodeMissile(gentity_t *ent);
static uint64_t passenger;
static GscEntityRef carrier;
static int hullProbes,hullContact;
static uint64_t passengerLink(const GscEntityRef*r,GscEntityRef*out){
 if(!passenger||(!valid(r,0)&&!valid(r,VICTIM))||!valid(&carrier,LAUNCHER))return 0;
 *out=carrier;return passenger;
}
static void passengerTrace(trace_t*t,const vec3_t start,const vec3_t mins,const vec3_t maxs,
                           const vec3_t end,int skip,int mask){
 assert(skip==g_entities[SHOT].r.ownerNum&&mask==g_entities[SHOT].clipmask);
 memset(t,0,sizeof(*t));++hullProbes;
 if(VectorCompare(start,end)){
  assert(g_entities[LAUNCHER].r.contents==CONTENTS_SOLID);
  t->entityNum=hullContact;t->startsolid=t->allsolid=qtrue;
 }else{
  assert(!g_entities[LAUNCHER].r.contents);
  t->entityNum=ENTITYNUM_WORLD;t->fraction=0.5f;
 }
}
#define G_Cod1PassengerVehicleLink passengerLink
#define trap_Trace passengerTrace
@ROCKETNAV@
#undef trap_Trace
#undef G_Cod1PassengerVehicleLink
#include "cod1_exact_bytes_r242.h"
typedef struct {int linked;unsigned contents,flags;} cod1ActorPathView_t;
typedef struct {int completion;} cod1PlayerLifetime_t;
typedef struct {GscEntityRef entity;int present,kind,projected;unsigned nativeContents,flags;entityShared_t shape;} C1PathEntityRecord;
typedef struct {uint64_t selection,serial,registry;int index;} C1CWItem;
static C1PathEntityRecord cod1PathEntities[MAX_GENTITIES];
gclient_t g_clients[MAX_CLIENTS];
#define Cod1PathVehicle(ref) 0
#define Cod1PathEntityTurretCurrent(ref) 0
#define Cod1PathEntitySpawnerCurrent(ref) 0
#define Cod1DoorCurrent(ref) 0
#define G_Cod1PathTriggerMultipleCurrent(ref) 0
#define G_Cod1PathTriggerHurtCurrent(ref) 0
#define G_Cod1SpawnPointCurrent(ref) 0
#define Cod1InfoPointCurrent(ref) 0
#define Cod1PathEntityModelCurrent(ref) 0
#define Cod1HealthCurrent(ref) 0
#define Cod1PathProjectionRecord(ref) 0
#define Cod1PathProjectionActive(ref,mask) 0
#define Cod1PathEntityOverlap(out,bytes) 0
#define G_Cod1ActorPathRead(ref,view) 0
#define G_Cod1BodyReserveCurrent(ref) ((ref)->slot!=SHOT&&G_Cod1EntitySameAllocation(ref))
#define G_Cod1ScriptHelperCurrent(ref) 0
#define G_Cod1TeleportEffectCurrent(ref) 0
#define G_Cod1LoopFxNavigation(ref) 0
#define G_Cod1MapDroppedWeapon(ref) 0
#define G_Cod1ContactItemValue(ref) ((C1CWItem){0})
#define G_Cod1MapBodyPhysical(ref) 0
#define G_Cod1PlayerLifetimeValue(ref) ((cod1PlayerLifetime_t){0})
#define G_Cod1PlayerLifetimeSameCompleted(player) 0
#define G_Cod1DeadPlayer(e) 0
#define G_Cod1TurretNavigationMask(ref,p) 0
#define G_Cod1TurretFactoryNavigation(ref) (abort(),0)
#define Cod1NavigationTriggerMask(ref,m,p) 0
#define Cod1NavigationModelMask(ref,m,p) 0
#define G_Cod1ScriptBrushNonsolidOwned(ref) 0
#define G_Cod1RuntimeScriptContents(ref) (-1)
#define G_Cod1TriggerMultipleContents(flags) 0
#define G_Cod1EntityStorageProtected(p,size) 0
#define Cod1PathWorldOverlap(out,n,w,m) 0
#define G_Cod1EntityMapEpoch() 72
#define g_cod1MapEntities 1
#define cod1PathWorldPhase 0
#define NativeGrenadeRegistered(ref) 0
#define G_Printf(...) ((void)0)
@FORECAST@
@PATH@
@NAV@
#undef G_Printf
"""

PLAYER = r"""
#define G_Cod1RadiusDamage(...) (++blasts, qfalse)
#define G_RadiusDamage(...) (abort(), qfalse)
#define Q_stricmp _stricmp
#define BG_EvaluateTrajectory(tr,t,out) VectorMA((tr)->trBase,((t)-(tr)->trTime)*0.001f,(tr)->trDelta,out)
@EXPLODE@
#define G_GetWeaponDamage(w) 1
vmCvar_t g_gametype;
@ROCKET@
#define SnapVectorTowards(v,to) ((void)0)
static void playerImpact(int marked){
 gentity_t *ent=g_entities+SHOT,*other=allocate(VICTIM);
 trace_t t={0},*trace=&t;
 int hitClient=0,etype;
 trace->plane.normal[2]=1;
 trace->endpos[0]=23;trace->endpos[2]=14;
 CI_TraceSurface(trace,6u<<20);
 if(!marked)trace->surfaceFlags|=SURF_NOMARKS;
 @IMPACT@
}
static char inputProfile[16384];
static void player(void){
 const char *profile="WEAPONFILE\\weaponType\\projectile\\projectileSpeed\\2800\\damage\\1000"
 "\\projExplosionType\\rocket\\projImpactExplode\\1\\explosionRadius\\256"
 "\\explosionInnerDamage\\800\\explosionOuterDamage\\10";
 int shotWeapon=WP_PANZERFAUST,grenade=0;
 const cwDef_t *d;
 vec3_t start={16,0,20},forward={1,0,0},velocity;
 gentity_t *m,*ent;
 memset(g_entities,0,sizeof(g_entities));memset(&level,0,sizeof(level));
 links=blasts=terminals=problem=0;level.time=1000;level.num_entities=900;
 g_gametype.integer=GT_SINGLE_PLAYER;
 ent=allocate(0);ent->client=level.clients=g_clients;
 if(passenger){
  gentity_t*h=allocate(LAUNCHER);
  assert(G_Cod1EntityCapture(h,&carrier));
  h->r.linked=qtrue;h->r.contents=CONTENTS_SOLID;
 }
 g_clients->pers.connected=CON_CONNECTED;
 if(inputProfile[0])profile=inputProfile;
 CW_ResetRegistry();assert(CW_Parse(cwDefs,"panzerfaust",profile,(int)strlen(profile))>=0);
 cwCount=1;cwFamilyRoot[0]=0;d=CW_Get(0);
 @SPEED@
 @SPAWN@
 assert(m==g_entities+SHOT&&m->damage==1000&&m->splashDamage==800&&m->splashRadius==256);
 assert(m->cod1ImpactExplode&&m->cod1ExplosionType==1&&m->s.pos.trDelta[0]==2800);
 assert(m->nextthink==level.time+20000&&m->s.pos.trTime==level.time-50);
 assert(m->r.linked&&m->s.weapon==WP_PANZERFAUST&&m->parent==ent&&m->r.ownerNum==0);
}
"""
DRIVER = r"""
static int negatives,stale;
static void nopTouch(gentity_t *self,gentity_t *other,trace_t *trace){}
static void nopUse(gentity_t *self,gentity_t *other,gentity_t *activator){}
static void refuses(gentity_t *e){
 C1NWRow row;
 assert(e==g_entities+SHOT);
 assert(!Cod1NavigationWorldRow(SHOT,0x820011u,&row));
 ++negatives;
}
static void negativeControls(gentity_t *e){
 gentity_t v=*e;
 int owner=e->r.ownerNum;
 int flight=e->s.eType==ET_MISSILE;
 int last=((unsigned)e->s.eventSequence-1)&(MAX_EVENTS-1);
 #define REJECT(field,value) do{e->field=(value);refuses(e);*e=v;}while(0)
 REJECT(s.number,SHOT+1);
 REJECT(s.eType,ET_ITEM);
 REJECT(classname,NULL);
 REJECT(classname,"grenade");
 REJECT(classname,"script_model");
 REJECT(r.linked,qfalse);
 REJECT(r.bmodel,qtrue);
 REJECT(r.contents,CONTENTS_TRIGGER);
 REJECT(r.contents,CONTENTS_SOLID);
 REJECT(r.contents,CONTENTS_BODY);
 REJECT(takedamage,qtrue);
 REJECT(client,g_clients);
 REJECT(touch,nopTouch);
 REJECT(use,nopUse);
 REJECT(neverFree,qtrue);
 REJECT(freeAfterEvent,!v.freeAfterEvent);
 REJECT(unlinkAfterEvent,qtrue);
 REJECT(s.eFlags,EF_BOUNCE);
 REJECT(s.weapon,WP_GRENADE_PINEAPPLE);
 REJECT(s.weapon,v.s.weapon==WP_NONE?WP_PANZERFAUST:WP_NONE);
 REJECT(methodOfDeath,MOD_GRENADE);
 REJECT(splashMethodOfDeath,MOD_GRENADE_SPLASH);
 REJECT(cod1ExplosionType,0);
 REJECT(cod1ImpactExplode,qfalse);
 REJECT(damage,v.damage+1);
 REJECT(splashDamage,v.splashDamage+1);
 REJECT(cod1ExplosionOuterDamage,v.cod1ExplosionOuterDamage+1);
 REJECT(splashRadius,v.splashRadius+1);
 REJECT(clipmask,v.clipmask^1);
 REJECT(nextthink,v.nextthink+1);
 REJECT(parent,g_entities+VICTIM);
 REJECT(r.ownerNum,VICTIM);
 REJECT(s.pos.trBase[0],v.s.pos.trBase[0]+1);
 REJECT(s.pos.trDelta[0],v.s.pos.trDelta[0]+1);
 REJECT(r.svFlags,SVF_NOCLIENT);
 if(flight){
  REJECT(s.eventSequence,1);
  REJECT(s.pos.trType,TR_GRAVITY);
  REJECT(s.pos.trTime,v.s.pos.trTime+1);
  REJECT(eventTime,level.time);
 }else{
  REJECT(s.eventSequence,0);
  REJECT(s.events[last],EV_COD1_GRENADE_TERMINAL);
  REJECT(s.eventParms[last],v.s.eventParms[last]+1);
  REJECT(s.frame,v.s.frame+1);
  REJECT(s.eventParm,v.s.eventParm+1);
  REJECT(s.time2,v.s.time2^CI_NOMARKS);
  REJECT(s.time2,v.s.time2^0x10000);
  REJECT(eventTime,0);
  REJECT(r.eventTime,v.r.eventTime-1);
  REJECT(s.pos.trType,TR_LINEAR);
 }
 #undef REJECT
 generation[owner]++;refuses(e);generation[owner]--;
 generation[SHOT]++;refuses(e);generation[SHOT]--;
 if(!owner){
  ++g_clients->ps.persistant[PERS_SPAWN_COUNT];refuses(e);--g_clients->ps.persistant[PERS_SPAWN_COUNT];
 }
 cwDefs[0].hash^=2;refuses(e);cwDefs[0].hash^=2;
}
static int checks,rows,worlds;
static void check(const char *label,int expected){
 gentity_t *e=g_entities+SHOT;
 C1NWRow row={0};
 int flight=e->s.eType==ET_MISSILE;
 assert(e->inuse&&e->r.linked&&!e->r.contents&&!e->r.bmodel&&!e->client);
 assert(e->classname&&!strcmp(e->classname,"rocket"));
 assert(flight||(e->s.eType==ET_GENERAL&&e->freeAfterEvent&&CR_IsEvent(&e->s)));
 for(int i=0;i<2;++i){
  unsigned mask=i?0x2820011:0x820011;
  uint64_t receipt=0;
  int ok=Cod1NavigationWorldRow(SHOT,mask,&row);
  int result=Cod1NavigationObserve(SHOT,mask,NULL,NULL,C1NW_CAPTURE);
  int valid=result?Cod1NavigationObserve(SHOT,mask,NULL,NULL,C1NW_CURRENT):0;
  assert(ok==result&&valid==result);
  /* Unrelated synthetic actors and the bypass brush are represented by
   * valid inert reservations only during the complete-world capture. */
  int reserved[MAX_GENTITIES]={0};
  for(int n=0;n<level.num_entities;n++)if(n!=SHOT&&g_entities[n].inuse){
   reserved[n]=g_entities[n].neverFree;g_entities[n].neverFree=qtrue;
  }
  int begin=G_Cod1NavigationWorldBegin(mask,&receipt);
  assert(begin==ok);
  if(begin){
   assert(receipt&&G_Cod1NavigationWorldCurrent(receipt));
   assert(!row.nativeContents);
   if(i)generation[SHOT]++;else generation[e->r.ownerNum]++;
   assert(!G_Cod1NavigationWorldCurrent(receipt));
   if(i)generation[SHOT]--;else generation[e->r.ownerNum]--;
   assert(!G_Cod1NavigationWorldCurrent(receipt));++stale;
   G_Cod1NavigationWorldEnd(receipt);
  }
  for(int n=0;n<level.num_entities;n++)if(n!=SHOT&&g_entities[n].inuse)g_entities[n].neverFree=reserved[n];
  ++checks;rows+=ok;worlds+=begin;
  if(!i)printf("%-15s wp=%d kind=%d event=%d due=%d row=%d receipt=%d\n",label,e->s.weapon,
   e->s.eType,e->s.eventSequence?e->s.events[(e->s.eventSequence-1)&(MAX_EVENTS-1)]:0,e->nextthink,ok,begin);
  if(ok!=expected){fprintf(stderr,"unexpected row %s\n",label);exit(7);}
  if(!i&&ok)negativeControls(e);
 }
}
int main(int argc,char **argv){
 if(argc==2){
  size_t n=fread(inputProfile,1,sizeof(inputProfile),stdin);
  assert(n>0&&n<sizeof(inputProfile));inputProfile[n]=0;
 }
 @CANNON@
 setup(MISS,0);check("vehicle spawn",@VEHICLE@);
 run();check("vehicle flight",@VEHICLE@);
 setup(DIRECT,0);run();check("vehicle direct",@VEHICLE@);
 setup(WALL,0);run();check("vehicle wall",@VEHICLE@);
 setup(NOMARKS,0);run();check("vehicle nomarks",@VEHICLE@);
 setup(EXPIRE,0);run();check("vehicle timeout",@VEHICLE@);
 setup(AIRBURST,0);run();check("vehicle air",@VEHICLE@);
 setup(SUBMERGED,0);run();check("vehicle wet",@VEHICLE@);
 player();check("player spawn",@PLAYER@);
 level.time=g_entities[SHOT].nextthink;g_entities[SHOT].nextthink=0;
 g_entities[SHOT].think(g_entities+SHOT);check("player timeout",@PLAYER@);
 player();playerImpact(1);check("player marked",@PLAYER@);
 player();playerImpact(0);check("player nomarks",@PLAYER@);
 {
  gentity_t *e=g_entities+SHOT;
  trace_t hit={0};
  vec3_t end={296,0,20};
  hit.startsolid=qtrue;hit.fraction=1;hit.entityNum=ENTITYNUM_NONE;
  player();PassengerRocketRetrace(e,end,&hit);
  assert(!hullProbes&&hit.startsolid);
  passenger=19;player();hullContact=LAUNCHER;
  ++passenger;PassengerRocketRetrace(e,end,&hit);--passenger;
  ++generation[LAUNCHER];PassengerRocketRetrace(e,end,&hit);--generation[LAUNCHER];
  e->r.currentOrigin[0]+=1;PassengerRocketRetrace(e,end,&hit);e->r.currentOrigin[0]-=1;
  assert(!hullProbes&&hit.startsolid);
  hullContact=VICTIM;PassengerRocketRetrace(e,end,&hit);
  assert(hullProbes==1&&hit.startsolid&&hit.entityNum==ENTITYNUM_NONE);
  hullContact=LAUNCHER;PassengerRocketRetrace(e,end,&hit);
  assert(hullProbes==3&&!hit.startsolid&&hit.entityNum==ENTITYNUM_WORLD&&hit.fraction==0.5f);
  assert(g_entities[LAUNCHER].r.contents==CONTENTS_SOLID);
  GscEntityRef shooter,rocket={0};
  const vec3_t start={40,50,60},dir={0,3,4};
  G_FreeEntity(e);
  assert(G_Cod1EntityCapture(allocate(VICTIM),&shooter));
  assert(G_Cod1ActorRocketLaunch(&shooter,0,start,dir,&rocket)&&valid(&rocket,SHOT));
  hit.startsolid=qtrue;hit.entityNum=LAUNCHER;
  ++passenger;PassengerRocketRetrace(e,end,&hit);--passenger;
  ++generation[VICTIM];PassengerRocketRetrace(e,end,&hit);--generation[VICTIM];
  assert(hullProbes==3&&hit.startsolid);
  PassengerRocketRetrace(e,end,&hit);
  assert(hullProbes==5&&!hit.startsolid&&hit.entityNum==ENTITYNUM_WORLD);
  assert(g_entities[LAUNCHER].r.contents==CONTENTS_SOLID&&e->r.ownerNum==VICTIM);
  passenger=0;
 }
 {
  GscEntityRef shooter,rocket={0};
  gentity_t *e=g_entities+SHOT;
  const vec3_t start={40,50,60},dir={0,3,4},zero={0};
  player();G_FreeEntity(e);
  assert(G_Cod1EntityCapture(allocate(LAUNCHER),&shooter));
  assert(!G_Cod1ActorRocketLaunch(&shooter,0,start,zero,&rocket)&&!e->inuse);
  ++generation[LAUNCHER];assert(!G_Cod1ActorRocketLaunch(&shooter,0,start,dir,&rocket));
  --generation[LAUNCHER];
  assert(G_Cod1ActorRocketLaunch(&shooter,0,start,dir,&rocket)&&valid(&rocket,SHOT));
  assert(e->parent==g_entities+LAUNCHER&&e->r.ownerNum==LAUNCHER&&e->s.weapon==WP_PANZERFAUST);
  assert(e->damage==1000&&e->splashDamage==800&&e->splashRadius==256);
  assert(e->s.pos.trDelta[0]==0&&fabsf(e->s.pos.trDelta[1]-1680)<.01f&&
         fabsf(e->s.pos.trDelta[2]-2240)<.01f&&VectorCompare(e->r.currentOrigin,start));
  assert(!ActorRocketRetired(e));check("actor spawn",1);
  playerImpact(1);check("actor impact",1);
  G_FreeEntity(e);
  assert(G_Cod1ActorRocketLaunch(&shooter,0,start,dir,&rocket));
  ++generation[LAUNCHER];assert(!G_Cod1RocketNavigation(&rocket));
  assert(ActorRocketRetired(e)&&!e->inuse);
 }
 printf("world checks=%d rows=%d receipts=%d stale=%d negatives=%d\n",checks,rows,worlds,stale,negatives);
 return 0;
}
"""

def read(name, overrides):
    if name in overrides:
        return overrides[name]
    return next((d / name).read_text(encoding="utf-8") for d in (LANE, GAME) if (d / name).is_file())


def block(code, first, last):
    i = code.index(first)
    return code[i:code.index(last, i)]



def profile(args):
    if not (args and (args.main or args.manifest)):
        return None
    import zipfile
    from run_render_material_common import archive_paths
    found = None
    for p in archive_paths(args):
        with zipfile.ZipFile(p) as z:
            for info in z.infolist():
                if info.filename.lower().replace("\\","/")=="weapons/sp/panzerfaust":
                    if not 0 < info.file_size < 16384:
                        raise ValueError("Invalid size for panzerfaust")
                    found = z.read(info)
    if not found or b"\0" in found:
        raise ValueError("Missing or invalid SP Panzerfaust")
    return found

def source(overrides=None, vehicle=1, player=1):
    overrides=overrides or {}
    missile = read("g_missile.c",overrides)
    weapon = read("g_weapon.c",overrides)
    world = read("g_cod1_navigation_world.inc",overrides)
    registry = read("g_cod1_path_entity_registry.inc",overrides)
    forecast = read("g_cod1_native_grenade_forecast.inc",overrides)
    body = flight_source()
    row = block(world, "typedef struct {int active,kind;", "/* Keep the original constructor receipt.")
    row += block(world, "enum { C1NW_TRIGGER=", '#include "g_cod1_contact_world.inc"')
    nav = NAV.replace("@FORECAST@",block(forecast,"int G_Cod1NativeGrenadeFrameRef(","\n}")+"\n}\n")
    owner=block(registry,"static int Cod1PathRecordOwns(","static int Cod1PathVehicle(")
    nav=nav.replace("@PATH@",owner+block(registry,"static int Cod1PathFlagsCurrent(",
                                         "cod1PathContact_t G_Cod1PathPhysicalContact("))
    navigation=""
    if '#include "g_cod1_rocket_navigation.inc"' in missile:
        navigation=block(missile,"#define MISSILE_PRESTEP_TIME","\n")+"\n"+read("g_cod1_rocket_navigation.inc",overrides)
    nav=nav.replace("@NAV@",row).replace("@ROCKETNAV@",navigation)
    rocket=block(missile,"#define MISSILE_PRESTEP_TIME","\n")+"\n"+block(missile,"gentity_t *fire_rocket(","\n}")+"\n}\n"
    expiry=block(missile,"void G_ExplodeMissile( gentity_t *ent ) {","\n\tif ( !zombiespit )")+"\n abort();\n}\n"
    cannon=block(body,'const char*text="WEAPONFILE','for(int k=0;k<=AIRBURST;k++)')
    ctor=PLAYER.replace("@ROCKET@",rocket).replace("@EXPLODE@",expiry)
    impact=block(missile,"if ( ent->cod1ExplosionType == 1 && ent->cod1ImpactExplode ) {","} else if ( other->takedamage && other->client ) {")+"}\n"
    section=missile[missile.index("if ( ent->cod1ExplosionType == 1 && ent->cod1ImpactExplode ) {"):]
    impact+=block(section,"ent->freeAfterEvent = qtrue;","/* CoD projectile explosions own")
    ctor=ctor.replace("@IMPACT@",impact)
    speed=block(weapon,'VectorScale( forward, (float)CW_Number( d, "projectileSpeed" )',';')+';'
    spawn=block(weapon,'m = fire_grenade( ent, start, velocity, WP_GRENADE_PINEAPPLE );',"trap_LinkEntity( m );").split("} else {",1)[1]
    spawn='GscEntityRef rocketOwner={0};\nif (!grenade){'+spawn+"trap_LinkEntity( m );"
    ctor=ctor.replace("@SPEED@",speed).replace("@SPAWN@",spawn)
    driver=DRIVER.replace("@CANNON@",cannon).replace("@VEHICLE@",str(vehicle)).replace("@PLAYER@",str(player))
    return body[:body.index("int main(void){")]+nav+ctor+driver


def run(asan=False, directory=None, overrides=None, vehicle=1, player=1, data=None):
    flags=["/Od","/Zi","/fsanitize=address"] if asan else ["/O2"]
    with tempfile.TemporaryDirectory(prefix="rocket_world_",dir=directory) as work:
        path=Path(work)
        stage(path)
        (path/"rocket.c").write_text(source(overrides,vehicle,player),encoding="utf-8")
        for key,text in (overrides or {}).items():
            if key.endswith((".inc",".h")):
                (path/key).write_text(text,encoding="utf-8")
        subprocess.run(["cl","/nologo","/W3","/MT","/std:c11","/Gy","/Gw",*flags,
                        "/D_CRT_SECURE_NO_WARNINGS","/Isrc/game","/Isrc/game/cod1_gsc",
                        "/I",LANE,"/I",GAME,"/I",GAME.parent/"qcommon",
                        "rocket.c","/link","/opt:ref","/incremental:no"],cwd=path,check=True)
        subprocess.run([path/"rocket.exe"]+(["-"] if data else []),input=data,cwd=path,check=True)

if __name__=="__main__":
    parser=argparse.ArgumentParser()
    parser.add_argument("--asan",action="store_true")
    parser.add_argument("--main", type=Path)
    parser.add_argument("--manifest", type=Path)
    args=parser.parse_args()
    run(args.asan,data=profile(args))
