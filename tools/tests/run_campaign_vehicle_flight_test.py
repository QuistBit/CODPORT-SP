"""Exercise vehicle and mounted rifle launches, entity turns and linear shell lifetimes."""
import argparse
from pathlib import Path
import subprocess
import tempfile

from run_campaign_vehicle_event_test import ROOT, CAMPAIGN, stage

GAME = ROOT / "src/game"
LANE = CAMPAIGN / "src/game"
CHECK = r"""
#include <assert.h>
#include <stdint.h>
#include <limits.h>
#include <math.h>
#include <stdio.h>
#include <string.h>
#define COD1_WEAPONDEF_IMPLEMENTATION
#include "g_local.h"
#include "gsc_fixture.h"
#include "bg_cod1_weapondef.h"
#include "g_cod1_native_grenade.h"
#include "g_cod1_world_shot.h"
#include "bg_cod1_material_impact.h"
#include "bg_cod1_grenade_terminal.h"
#include "bg_cod1_rocket.h"
#include "bg_cod1_vehicle_launch14.h"

level_locals_t level;
gentity_t g_entities[MAX_GENTITIES];
enum { G_FRAME_ENTITIES=3, LAUNCHER=628, SHOT=709, VICTIM=514, BYPASS=67, WATER=710 };
static int g_frameSliceStage,g_frameSliceTime,g_frameSliceEntity;
static int generation[MAX_GENTITIES];
static int hits,blasts,terminals,waters,points,brushes,contacts,probes,rays,freed,failed,nested,links;
static int problem,scene;
enum { MISS, WALL, DIRECT, SKY, EXPIRE, WET, RETRY, BOTH, STARTSOLID, EXIT_SOLID, SUBMERGED, NOMARKS, AIRBURST, TILTED };
static int valid(const GscEntityRef*r,int slot){
 return r&&r->epoch==72&&r->slot==(unsigned)slot&&g_entities[slot].inuse&&
        r->generation==generation[slot]&&generation[slot];
}
static int G_Cod1EntitySameAllocation(const GscEntityRef*r){return r&&r->slot<ENTITYNUM_WORLD&&valid(r,r->slot);}
static int G_Cod1EntityCapture(const gentity_t*e,GscEntityRef*out){
 int slot=(int)(e-g_entities);
 if(slot<0||slot>=ENTITYNUM_WORLD||!generation[slot]||!e->inuse)return 0;
 *out=(GscEntityRef){72,slot,generation[slot]};return 1;
}
@MATH@
@UTIL@
@TURNS@
@BYPASS@
@RAY@
@MOVE@
@TERMINAL@
#include "g_cod1_vehicle_projectile.inc"
#include "g_cod1_vehicle_flight.inc"
void G_RunMissile(gentity_t *entity){assert(VehicleProjectileFrame(entity));}
void QDECL G_Printf(const char*fmt,...){assert(strstr(fmt,"shell"));failed++;}
static gentity_t*allocate(int slot){
 gentity_t*e=g_entities+slot;
 assert(!e->inuse);
 memset(e,0,sizeof(*e));e->s.number=slot;e->inuse=qtrue;generation[slot]++;return e;
}
qboolean G_EntitiesFree(void){return qtrue;}
gentity_t*G_Spawn(void){return allocate(g_entities[SHOT].inuse?WATER:SHOT);}
void G_FreeEntity(gentity_t*e){
 assert(e->inuse&&e==g_entities+SHOT);
 e->inuse=e->r.linked=qfalse;freed++;
}
void trap_LinkEntity(gentity_t*e){
 assert(e->inuse);
 e->r.linked=qtrue;e->r.linkcount++;
 if(e==g_entities+WATER){
  cod1MaterialImpact_t splash;
  assert(CI_ReadMaterialImpact(&e->s,&splash)&&splash.material==20&&splash.source==SHOT);
  waters++;
  if(problem==12)generation[LAUNCHER]++;
  return;
 }
 assert(e==g_entities+SHOT);links++;
 if(e->s.eType==ET_GENERAL){assert(blasts==1);terminals++;}
 else assert(e->s.eType==ET_MISSILE);
 if(problem==13&&links==2)generation[VICTIM]++;
}
int trap_Cod1LocationPoint(const cod1LocationPointRequest_t*q,uint32_t*water){
 assert(q->version==COD1_LOCATION_POINT_VERSION&&q->bytes==sizeof(*q));
 *water=scene==SUBMERGED?CONTENTS_WATER:0;points++;return problem==10?-1:COD1_SPATIAL_OK;
}
int trap_Cod1SpatialBoxTrace(const cod1SpatialTraceQuery_t*q,trace_t*floor){
 assert(q->passEntity[0]==SHOT&&q->passEntity[1]==ENTITYNUM_NONE&&q->contentsMask==0x11);
 assert(q->start[2]-q->end[2]==16);
 floor->fraction=scene==AIRBURST?1.f:.5f;floor->plane.normal[2]=1;CI_TraceSurface(floor,4u<<20);probes++;
 if(problem==11)g_frameSliceTime++;
 return COD1_SPATIAL_OK;
}
int trap_Cod1LocationTrace(const cod1LocationTraceRequest_t*q,cod1LocationTraceResult_t*t){
 trace_t *tr=&t->trace;int wet=scene==WET||scene==BOTH;
 assert(q->owner==LAUNCHER&&q->version==COD1_LOCATION_TRACE_VERSION&&q->bytes==sizeof(*q));
 assert(!memcmp(q->priorities,cod1AreaHitPriorities,sizeof(q->priorities)));
 assert(q->mask==(COD1_GRENADE_TRACE_MASK|((!rays&&(wet||scene==TILTED))?CONTENTS_WATER:0)));
 t->version=COD1_LOCATION_TRACE_VERSION;t->bytes=sizeof(*t);
 tr->plane.normal[2]=1;tr->fraction=.5f;tr->entityNum=ENTITYNUM_WORLD;
 if(wet&&!rays)CI_TraceSurface(tr,20u<<20);
 else if((scene==RETRY||scene==BOTH)&&q->suppressedEntity==ENTITYNUM_NONE)tr->entityNum=BYPASS;
 else{
  if(scene==RETRY||scene==BOTH)assert(q->suppressedEntity==BYPASS&&!g_entities[BYPASS].r.contents);
  else assert(q->suppressedEntity==ENTITYNUM_NONE);
  CI_TraceSurface(tr,6u<<20);
  if(scene==MISS||scene==EXPIRE||scene==SUBMERGED||scene==AIRBURST||scene==TILTED){tr->fraction=1;tr->entityNum=ENTITYNUM_NONE;}
  if(scene==DIRECT||scene==WET||scene==BOTH)tr->entityNum=VICTIM;
  if(scene==SKY)tr->surfaceFlags=SURF_NOIMPACT;
  if(scene==NOMARKS)tr->surfaceFlags=SURF_NOMARKS;
  if(scene==STARTSOLID)tr->startsolid=qtrue,tr->fraction=1;
  if(scene==EXIT_SOLID){
   /* A target can contribute just startsolid to a clear world ray. */
   memset(tr,0,sizeof(*tr));
   tr->fraction=1;tr->startsolid=qtrue;tr->entityNum=ENTITYNUM_NONE;
   if(problem==18)tr->fraction=.5f;
   if(problem==19)tr->allsolid=qtrue;
   if(problem==20)tr->startsolid=qfalse,tr->fraction=0;
   if(problem==21)tr->contents=CONTENTS_SOLID;
   if(problem==22)CI_TraceSurface(tr,6u<<20);
  }
 }
 for(int i=0;i<3;i++)tr->endpos[i]=q->start[i]+(q->end[i]-q->start[i])*tr->fraction;
 rays++;
 if(problem==1)tr->fraction=NAN;
 if(problem==2)generation[LAUNCHER]++;
 if(problem==3)generation[SHOT]++;
 if(problem==4)g_entities[SHOT].damage++;
 if(problem==5)CW_RegistryChanged();
 if(problem==6)level.previousTime++;
 if(problem==7){G_RunMissileInEntityFrame(g_entities+SHOT);G_RunMissile(g_entities+SHOT);nested++;}
 return COD1_SPATIAL_OK;
}
int G_Cod1VehicleRoundTriggers(const GscEntityRef*s,const GscEntityRef*l,const float*a,const float*b){
 assert(valid(s,SHOT)&&!blasts&&g_entities[SHOT].s.eType==ET_MISSILE);
 if(!l){
  assert(VectorCompare(b,g_entities[SHOT].r.currentOrigin));brushes++;
  return problem!=8;
 }
 assert(valid(l,LAUNCHER)&&brushes&&!contacts&&VectorCompare(a,b));
 assert(hits==(scene==DIRECT||scene==WET||scene==BOTH));contacts++;return problem!=9;
}
int G_Cod1VehicleDirectImpact(const GscEntityRef*l,const GscEntityRef*s,const GscEntityRef*t,
                              const float*p,const float*d,int n){
 assert(valid(l,LAUNCHER)&&valid(s,SHOT)&&valid(t,VICTIM)&&brushes&&!contacts&&!hits&&!blasts);
 assert(VectorCompare(p,g_entities[SHOT].r.currentOrigin)&&d[0]==10000);
 assert(n==(cod1VehicleRounds[SHOT].item==2?300:1000));
 hits++;return problem!=14;
}
int G_Cod1VehicleExplosion(const GscEntityRef*l,const GscEntityRef*t,const float*p,
                           int radius,int inner,int outer,int(*current)(void*),void*user){
 gentity_t*e=g_entities+SHOT;entityState_t snapshot=e->s;
 int expiry=scene==EXPIRE||scene==SUBMERGED||scene==AIRBURST;
 int noMarks=expiry||scene==NOMARKS;
 assert(valid(l,LAUNCHER)&&current(user)&&!blasts&&e->freeAfterEvent&&!e->nextthink&&e->s.eType==ET_GENERAL);
 assert(snapshot.eventSequence==1&&snapshot.events[0]==(noMarks?EV_COD1_ROCKET_EXPLODE_NOMARKS:EV_COD1_ROCKET_EXPLODE));
 snapshot.eventParm=snapshot.eventParms[0];
 assert(CR_IsEvent(&snapshot)&&CR_NoMarks(&snapshot)==noMarks&&snapshot.frame==snapshot.eventParm);
 assert(snapshot.weapon==WP_NONE&&snapshot.otherEntityNum==LAUNCHER);
 assert(CR_Material(&snapshot)==(scene==EXPIRE?4:scene==SUBMERGED?20:scene==AIRBURST||scene==EXIT_SOLID?0:6));
 if(scene==EXIT_SOLID)assert(!t&&!hits&&fabsf(p[0]-500)<.001f&&p[1]==1&&p[2]==2);
 assert(VectorCompare(p,e->r.currentOrigin));
 if(cod1VehicleRounds[SHOT].item==2)assert(radius==100&&inner==80&&outer==25);
 else assert(radius==200&&inner==800&&outer==400);
 assert(hits?valid(t,VICTIM):!t);
 assert(contacts==!expiry);
 blasts++;
 if(problem==15)generation[LAUNCHER]++;
 if(problem==16)g_frameSliceEntity++;
 return current(user)&&problem!=17;
}
static int live(void*u){return u==&level;}
static int gate(uintptr_t token,const GscShotRequest*q,int action,GscEntityRef ref,
                int32_t take,GscDamageFence current,void*user){
 return current(user)&&action==SH_CHECK&&token==42&&q->program==97;
}
static void reset_scene(int mode,int fault){
 memset(g_entities,0,sizeof(g_entities));memset(&level,0,sizeof(level));
 hits=blasts=terminals=waters=points=brushes=contacts=probes=rays=freed=failed=nested=links=0;
 scene=mode;problem=fault;
 level.time=1000;level.previousTime=950;level.num_entities=900;level.framenum=20;
 g_frameSliceTime=level.time;g_frameSliceEntity=SHOT;g_frameSliceStage=G_FRAME_ENTITIES;
 allocate(VICTIM);allocate(BYPASS)->r.contents=77;
 GscEntityRef skip;
 assert(G_Cod1EntityCapture(g_entities+BYPASS,&skip)&&G_Cod1DisableGrenadeBounce(&skip));
}
static void setup(int mode,int fault){
 GscShotRequest q={0};
 cod1WorldShot_t shot={&q,gate,42,live,&level,NULL};
 C1VFire14Rocket a={{0,1,2},{10000,0,0},{0,0,0},950,31000};
 reset_scene(mode,fault);
 q.epoch=72;q.now_ms=1000;q.program=97;
 assert(G_Cod1EntityCapture(allocate(LAUNCHER),&q.vehicle));
 if(mode==WET||mode==BOTH)a.velocity[2]=100;
 assert(G_Cod1VehicleProjectile(&shot,1,&a));
 assert(links==1&&VehicleRoundBody(cod1VehicleRounds+SHOT));
 if(mode==EXPIRE||mode==SUBMERGED||mode==AIRBURST){g_frameSliceTime=level.time=31000;level.framenum++;}
}
static void run(void){
 G_RunMissileInEntityFrame(g_entities+SHOT);
 assert(!cod1NativeGrenadeTurn&&!cod1VehicleRounds[SHOT].busy);
}
static GscEntityRef shooter,mount;
static C1VFire14Rocket rifle;
static int checks;
static int mounted(int item);
static int seated(void*cookie){
 assert(cookie==&mount);
 checks++;
 if(problem==checks)return 0;
 if(checks==4)switch(problem){
  case 5:generation[0]++;break;
  case 6:generation[LAUNCHER]++;break;
  case 7:g_entities[0].r.ownerNum=ENTITYNUM_NONE;break;
  case 8:g_entities[LAUNCHER].r.ownerNum=ENTITYNUM_NONE;break;
  case 9:g_entities[0].client->ps.viewlocked_entNum=ENTITYNUM_NONE;break;
  case 10:rifle.origin[1]++;break;
  case 11:mount.generation++;break;
  case 12:shooter.generation++;break;
  case 13:assert(!mounted(2));break;
  case 14:generation[SHOT]++;break;
  case 15:CW_RegistryChanged();break;
  case 16:level.framenum++;break;
  case 17:level.time++;break;
 }
 return 1;
}
static int mounted(int item){
 return G_Cod1TurretPlayerProjectile(&shooter,&mount,item,&rifle,seated,&mount);
}
static void attach(int fault){
 static gclient_t client;
 C1VFire14Muzzle muzzle={0};
 uint32_t seed=123;
 reset_scene(MISS,fault);checks=0;
 gentity_t*player=allocate(0),*gun=allocate(LAUNCHER);
 player->client=&client;player->r.ownerNum=client.ps.viewlocked_entNum=LAUNCHER;
 gun->classname="misc_turret";gun->s.eType=ET_GENERAL;gun->r.linked=qtrue;gun->r.ownerNum=0;gun->damage=300;
 assert(G_Cod1EntityCapture(player,&shooter)&&G_Cod1EntityCapture(gun,&mount));
 muzzle.axis[0][0]=muzzle.axis[1][1]=muzzle.axis[2][2]=1;
 muzzle.origin[0]=10;muzzle.origin[1]=-5;muzzle.origin[2]=48;
 assert(C1VFire14_Launch(&muzzle,level.time,10000,&seed,&rifle));
}
static void test_mounted(void){
 const char text[]="WEAPONFILE\\weaponType\\projectile\\weaponClass\\turret\\stance\\prone"
  "\\damage\\300\\projImpactExplode\\1\\explosionRadius\\100\\explosionInnerDamage\\80"
  "\\explosionOuterDamage\\25\\projectileSpeed\\10000\\fireSound\\mounted_shot";
 GscShotRequest q={0};
 cod1WorldShot_t shot={&q,gate,42,live,&level,NULL};
 static const char *const invalid[][2]={
  {"weaponClass","rifle"},{"stance","stand"},{"weaponType","bullet"},
  {"projImpactExplode","0"},{"projectileSpeed","0"},{"fireSound",""}
 };
 cwCount=2;cwFamilyRoot[1]=1;
 for(unsigned i=0;i<sizeof(invalid)/sizeof(*invalid);i++){
  char other[sizeof(text)];
  const char*value=strstr(text,invalid[i][0])+strlen(invalid[i][0])+1;
  const char*next=strchr(value,'\\');
  snprintf(other,sizeof(other),"%.*s%s%s",(int)(value-text),text,invalid[i][1],next?next:"");
  assert(CW_Parse(cwDefs+1,"mounted",other,(int)strlen(other))>=0);
  attach(0);assert(!mounted(2)&&!checks&&!links);
 }
 assert(CW_Parse(cwDefs+1,"mounted",text,(int)strlen(text))>=0);
 attach(0);
 q.epoch=72;q.now_ms=level.time;q.program=97;q.vehicle=mount;
 assert(!G_Cod1VehicleProjectile(&shot,2,&rifle));
 assert(!G_Cod1TurretPlayerProjectile(&shooter,&mount,2,&rifle,NULL,&mount));
 assert(!G_Cod1TurretPlayerProjectile(&mount,&shooter,2,&rifle,seated,&mount));
 assert(!mounted(0)&&!mounted(1)&&!mounted(3)&&!checks&&!links);
 rifle.velocity[0]=9900;assert(!mounted(2)&&!checks&&!links);
 attach(0);g_entities[LAUNCHER].classname="script_model";assert(!mounted(2)&&!checks&&!links);
 attach(0);g_entities[LAUNCHER].damage++;assert(!mounted(2)&&!checks&&!links);
 attach(0);generation[0]++;assert(!mounted(2)&&!checks&&!links);
 attach(0);generation[LAUNCHER]++;assert(!mounted(2)&&!checks&&!links);
 for(int i=1;i<=17;i++){
  attach(i);assert(!mounted(2)&&!cod1VehicleLaunching);
  assert(checks==(i<=4?i:4)&&links==(i>=4)&&freed==(i>=3&&i!=14));
  assert(g_entities[SHOT].inuse==(i==14)&&!hits&&!rays&&!blasts);
 }
 attach(0);assert(mounted(2)&&checks==4&&VehicleRoundBody(cod1VehicleRounds+SHOT));
 assert(C1VO14_Item(g_entities[SHOT].s.time2,0)==2&&!rays&&!hits&&!blasts);
 /* Dismount immediately. No player or borrowed callback is needed in flight. */
 g_entities[0].r.ownerNum=g_entities[0].client->ps.viewlocked_entNum=ENTITYNUM_NONE;
 g_entities[LAUNCHER].r.ownerNum=ENTITYNUM_NONE;
 generation[0]++;memset(&rifle,0,sizeof(rifle));memset(&mount,0,sizeof(mount));
 for(int k=1;k<=8;k++){
  run();run();
  assert(!failed&&rays==k&&brushes==k&&checks==4&&!hits&&!blasts);
  assert(fabsf(g_entities[SHOT].r.currentOrigin[0]-(10+500*k))<.001f);
  level.previousTime=level.time;g_frameSliceTime=level.time+=50;level.framenum++;
 }
 scene=DIRECT;run();
 assert(!failed&&checks==4&&hits==1&&contacts==1&&blasts==1&&terminals==1);
 assert(fabsf(g_entities[SHOT].r.currentOrigin[0]-4260)<.001f);
 attach(0);
 C1VFire14Muzzle tilted={0};
 uint32_t seed=123;
 VectorSet(tilted.axis[0],.73f,-.27f,-.04f);
 assert(C1VFire14_Launch(&tilted,level.time,10000,&seed,&rifle)&&mounted(2));
 scene=TILTED;run();assert(points==1&&!waters);
 for(int i=0;i<3;i++)
  assert(fabsf(g_entities[SHOT].r.currentOrigin[i]-.05f*rifle.velocity[i])<.001f);
 level.previousTime=level.time;g_frameSliceTime=level.time+=50;level.framenum++;
 generation[LAUNCHER]++;run();
 assert(freed==1&&rays==1&&!hits&&!blasts&&!failed);
 puts("PASS mounted projectile, seat and launch guards, 17 interruptions, dismount, travel, direct damage and splash exclusion");
}
int main(void){
 const char*text="WEAPONFILE\\weaponType\\projectile\\damage\\1000\\projExplosionType\\rocket"
  "\\projImpactExplode\\1\\explosionRadius\\200\\explosionInnerDamage\\800\\explosionOuterDamage\\400";
 CW_ResetRegistry();assert(CW_Parse(cwDefs,"cannon",text,(int)strlen(text))>=0);cwCount=1;cwFamilyRoot[0]=0;
 for(int k=0;k<=AIRBURST;k++){
  setup(k,0);run();
  assert(rays==1+(k==WET||k==BOTH)+(k==RETRY||k==BOTH)&&!failed&&brushes==1);
  assert(g_entities[BYPASS].r.contents==77&&waters==(k==WET||k==BOTH));
  assert(hits==(k==DIRECT||k==WET||k==BOTH)&&probes==(k==EXPIRE||k==SUBMERGED||k==AIRBURST));
  assert(freed==(k==SKY)&&terminals==(k!=MISS&&k!=SKY)&&blasts==terminals&&links==2+terminals);
  assert(points==probes+waters);
 }
 for(int i=18;i<=22;i++){
  setup(EXIT_SOLID,i);run();
  assert(rays==1&&failed==1&&freed==1&&!hits&&!contacts&&!blasts&&!terminals);
 }
 puts("PASS full startsolid exit without a direct target and five rejected trace variants");
 setup(MISS,0);run();run();
 assert(rays==1&&brushes==1&&fabsf(g_entities[SHOT].r.currentOrigin[0]-500)<.001f);
 for(int k=1;k<=600;k++){
  level.previousTime=level.time;g_frameSliceTime=level.time+=50;level.framenum++;
  if(k==600)scene=EXPIRE;
  run();assert(!failed&&rays==k+1&&blasts==(k==600));
 }
 assert(probes==1&&terminals==1&&brushes==601);
 setup(DIRECT,0);g_frameSliceEntity++;run();assert(!rays&&!failed);
 g_frameSliceEntity=SHOT;run();assert(rays==1&&hits==1&&blasts==1);
 setup(DIRECT,0);generation[LAUNCHER]++;run();assert(!failed&&freed==1&&!rays);
 setup(DIRECT,0);generation[SHOT]++;run();assert(!failed&&!freed&&!rays);
 g_entities[SHOT].s.time2=0;assert(!VehicleProjectileFrame(g_entities+SHOT));
 setup(DIRECT,0);g_entities[SHOT].s.pos.trDelta[0]=7;run();assert(failed==1&&freed&&!rays);
 for(int i=1;i<=17;i++){
  setup(i==10||i==11?EXPIRE:i==12?WET:DIRECT,i);run();
  if(i==7){assert(!failed&&nested==1&&rays==1&&blasts==1&&hits==1);continue;}
  assert(failed==1&&!terminals&&blasts==(i>=15));
  assert(hits==(i==9||i>=14)&&freed==(i!=3&&i!=10&&i!=11&&i<15));
  if(i==3)assert(g_entities[SHOT].inuse);
  if(i>=15)assert(g_entities[SHOT].freeAfterEvent);
 }
 test_mounted();
 puts("PASS linear flight, 601 turns, floor, water, retry, sky, direct hit, rocket material/marks, airburst and once-only blast");
 puts("PASS frame ownership, missing launcher, replacement, reentry and 16 interrupted turns");
 return 0;
}
"""


def source():
    def read(name):
        return next((p / name).read_text(encoding="utf-8") for p in (LANE, GAME) if (p / name).is_file())

    def span(text, begin, end):
        a = text.index(begin)
        return text[a:text.index(end, a)]

    def function(text, sig):
        return span(text, sig, "\n}") + "\n}\n"

    maths = read("q_math.c")
    defs = span(maths, "vec3_t bytedirs[", "};") + "};\n"
    for name in ("int DirToByte(", "int VectorCompare(", "vec_t VectorLength(", "vec_t VectorNormalize(", "vec_t VectorNormalize2("):
        defs += function(maths, name)
    utils = read("g_utils.c")
    defs += function(read("g_cod1_native_grenade.inc"), "static int NativeGrenadeInt(")
    defs += span(read("g_cod1_native_grenade.inc"), "enum { COD1_GRENADE_TRACE_MASK", "};") + "};\n"
    code = CHECK.replace("@MATH@", defs)
    code = code.replace("@UTIL@", function(utils, "void G_AddEvent(") + function(utils, "void G_SetOrigin("))
    code = code.replace("@TURNS@", span(read("g_main.c"), "struct cod1NativeGrenadeTurn {", "\n#endif"))
    missile = read("g_missile.c")
    assert missile.index("if (VehicleProjectileFrame(ent))") < missile.index("if (G_Cod1NativeGrenadeFrameRef(ent")
    code = code.replace("@BYPASS@", span(missile, "static GscEntityRef noGrenadeBounce", "/* GAME 24B98"))
    code = code.replace("@RAY@", read("g_cod1_native_grenade_ray.inc").split("int G_Cod1NativeGrenadeFlightRay(")[0])
    code = code.replace("@MOVE@", read("g_cod1_native_grenade_move.inc").split("int G_Cod1NativeGrenadePublishWater(")[0])
    term = read("g_cod1_native_grenade_terminal.inc")
    shared = span(term, "typedef struct {", "static int NativeGrenadeLauncherCurrent(")
    shared += span(term, "static int NativeGrenadeTerminalMaterial(", "static int NativeGrenadeTerminalLink(")
    shared += function(term, "static int NativeProjectileExpireEvent(")
    return code.replace("@TERMINAL@", shared)


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--asan", action="store_true")
    flags = ["/Od", "/Zi", "/fsanitize=address"] if parser.parse_args().asan else ["/O2"]
    with tempfile.TemporaryDirectory() as work:
        path = Path(work)
        stage(path)
        (path / "flight.c").write_text(source(), encoding="utf-8")
        subprocess.run(["cl", "/nologo", "/W3", "/MT", "/std:c11", "/Gy", "/Gw", *flags,
                        "/D_CRT_SECURE_NO_WARNINGS", "/Isrc/game", "/Isrc/game/cod1_gsc",
                        "/I", LANE, "/I", GAME, "/I", GAME.parent / "qcommon",
                        "flight.c", "/link", "/opt:ref", "/incremental:no"], cwd=path, check=True)
        subprocess.run([path / "flight.exe"], cwd=path, check=True)


if __name__ == "__main__":
    main()
