"""Player fire events must enter the registered GAME missile path once."""
import argparse
from pathlib import Path
import subprocess
import tempfile

ROOT = Path(__file__).resolve().parents[2]
FIXTURE = r"""
#include <assert.h>
#include <math.h>
#include <stdint.h>
#include <stdio.h>
#include <string.h>
#define VectorCopy(a,b) memcpy(b,a,sizeof(vec3_t))
#define VectorScale(a,k,b) do {for(int i=0;i<3;i++)(b)[i]=(a)[i]*(k);}while(0)
#define VectorMA(a,k,c,b) do {for(int i=0;i<3;i++)(b)[i]=(a)[i]+(k)*(c)[i];}while(0)
#define DotProduct(a,b) ((a)[0]*(b)[0]+(a)[1]*(b)[1]+(a)[2]*(b)[2])
#define Q_stricmp strcmp
#define G_Printf printf
#define BG_COD1_INVENTORY_H
typedef float vec3_t[3];
typedef int qboolean;
typedef struct {uint64_t epoch;unsigned slot,generation;} GscEntityRef;
typedef struct {int unused;} cod1LocationTraceResult_t;
typedef struct {vec3_t endpos;} trace_t;
typedef struct {char *name;unsigned hash;char *type;} cwDef_t;
typedef struct {int aiChar,weapon,grenadeTimeLeft,persistant[1],powerups[1];vec3_t velocity;} playerState_t;
typedef struct {playerState_t ps;} gclient_t;
typedef struct {
 gclient_t *client;struct {int number,weapon;struct {int trTime;vec3_t trDelta;}pos;}s;
 struct {int svFlags;}r;
 int damage,splashDamage,cod1ExplosionOuterDamage,cod1ExplosionType,cod1ImpactExplode,active,nextthink;
 float splashRadius;
} gentity_t;
enum {qtrue=1,qfalse=0,WP_NONE=0,WP_PANZERFAUST=7,WP_NUM_WEAPONS=50,WP_GRENADE_PINEAPPLE=14,
 CW_MAX_DEFS=60,EV_EVENT_BITS=0x300,EV_FIRE_WEAPON=15,EV_FIRE_WEAPON_LASTSHOT=16,
 SVF_CASTAI=2,MASK_MISSILESHOT=7,PERS_HWEAPON_USE=0,PW_QUAD=0,GT_SINGLE_PLAYER=2};
#include "g_cod1_native_grenade.h"
static struct {int time,restarted;} level={25900,0};
static struct {int integer;float value;} g_gametype,g_quadfactor,g_debugMove;
static gentity_t g_entities[4];
static gclient_t client,other;
static GscEntityRef player={81,0,9},published;
static cwDef_t defs[]={{"carbine",22,"bullet"},{"frag",89,"grenade"},{"alt",90,"grenade"},{"rocket",73,"projectile"}};
static int mapped=1,errors,legacy,created,links,rockets,mutate,captured=1;
static double fuse=4000;
static float s_quadFactor;
static vec3_t muzzleTrace={-288,903,-2},forward={1,0,0};
static cod1NativeGrenadeRequest_t got;
static void VectorNormalize(vec3_t a){float length=sqrtf(DotProduct(a,a));assert(length>0);VectorScale(a,1/length,a);}
static const cwDef_t*CW_Get(int id){return (unsigned)id<4?defs+id:NULL;}
static int CW_Find(const char*name){for(int i=0;i<4;i++)if(!strcmp(name,defs[i].name))return i;return -1;}
static int CW_FamilyRoot(int i){return i==2?1:i;}
static int CW_WeaponRoot(int w){return w==14?1:w==36?0:w==WP_PANZERFAUST?3:-1;}
static const cwDef_t*CW_WeaponDef(int w){return CW_Get(CW_WeaponRoot(w));}
static const cwDef_t*CW_PSDef(const playerState_t*p){return CW_WeaponDef(p->weapon);}
static unsigned CW_RegistryRevision(void){return 21;}
static const char*CW_String(const cwDef_t*d,const char*k){return !strcmp(k,"weaponType")?d->type:"";}
static double CW_Number(const cwDef_t*d,const char*k){
 if(!strcmp(k,"projectileSpeed"))return d==defs+2?900:940;
 if(!strcmp(k,"projectileSpeedUp"))return 120;
 return !strcmp(k,"fuseTime")?fuse:0;
}
#include "bg_cod1_fire_event.h"
static int G_Cod1MapEntities(void){return mapped;}
static int G_Cod1EntityCapture(const gentity_t*e,GscEntityRef*q){*q=player;return captured&&e==g_entities;}
static int G_Cod1EntitySameAllocation(const GscEntityRef*q){return !memcmp(q,&player,sizeof(player));}
static void G_Error(const char*text){assert(text);errors++;}
static void CalcMuzzlePoints(gentity_t *p,int w){assert(w==14||w==WP_PANZERFAUST);}
static void AICast_RecordWeaponFire(gentity_t*p){}
static void Bullet_Fire(gentity_t*p,float x,int y){assert(0);}
static void trap_Trace(trace_t*t,float*a,void*b,void*c,float*end,int e,int m){VectorCopy(end,t->endpos);}
static void trap_LinkEntity(gentity_t*m){links++;}
static gentity_t*fire_grenade(gentity_t*p,vec3_t a,vec3_t v,int w){legacy++;return g_entities+2;}
static gentity_t*fire_rocket(gentity_t*p,vec3_t a,vec3_t v){rockets++;return g_entities+3;}
static int rocketBorn;
void G_Cod1PlayerRocketBorn(const GscEntityRef*owner,gentity_t*e,int def){
 assert(e==g_entities+3&&e->s.weapon==WP_PANZERFAUST&&def==3);
 assert(G_Cod1EntitySameAllocation(owner)&&!links);
 ++rocketBorn;
}
int G_Cod1NativeGrenadeCreate(const cod1NativeGrenadeRequest_t*q,GscEntityRef*out,
                            int (*current)(void*),void*ctx){
 assert(current(ctx)&&!memcmp(&q->owner,&player,sizeof(player))&&q->revision==21);
 created++;got=*q;
 if(mutate==1)player.generation++;
 if(mutate==2)level.time+=50;
 if(mutate==3)g_entities[0].client=&other;
 if(mutate==4)defs[q->definition].hash++;
 if(mutate==5)level.restarted=1;
 if(mutate==6)client.ps.aiChar=1;
 if(mutate==7)g_entities[0].r.svFlags=SVF_CASTAI;
 if(mutate){assert(!current(ctx));return 0;}
 client.ps.grenadeTimeLeft=0;
 assert(current(ctx));*out=published=(GscEntityRef){81,1,71};
 return 1;
}
/* player implementation */
int main(void){
 gentity_t *p=g_entities;
 p->client=&client;client.ps.weapon=36;client.ps.grenadeTimeLeft=4000;
 assert(G_Cod1FireWeaponEvent(p,EV_FIRE_WEAPON_LASTSHOT|256,2));
 assert(created==1&&!legacy&&!links&&!errors&&published.generation==71);
 assert(got.definition==1&&got.resourceHash==89&&got.fuseMsec==4000&&!client.ps.grenadeTimeLeft);
 assert(!memcmp(got.origin,muzzleTrace,12)&&got.velocity[0]==940&&got.velocity[2]==120);
 client.ps.weapon=14;client.ps.velocity[0]=100;
 assert(G_Cod1FireWeaponEvent(p,EV_FIRE_WEAPON,3));
 assert(got.definition==2&&got.resourceHash==90&&got.velocity[0]>998&&got.velocity[2]>133);
 assert(!G_Cod1FireWeaponEvent(p,EV_FIRE_WEAPON,0)&&!G_Cod1FireWeaponEvent(p,EV_FIRE_WEAPON,1));
 for(mutate=1;mutate<=7;mutate++){
  assert(G_Cod1FireWeaponEvent(p,EV_FIRE_WEAPON,2));
  assert(errors==mutate&&created==2+mutate&&!legacy);
  p->client=&client;client.ps.aiChar=p->r.svFlags=level.restarted=0;defs[1].hash=89;
 }
 mutate=0;captured=0;assert(G_Cod1FireWeaponEvent(p,EV_FIRE_WEAPON,2));
 captured=1;fuse=NAN;assert(G_Cod1FireWeaponEvent(p,EV_FIRE_WEAPON,2));fuse=4000;
 assert(created==9&&errors==9&&!legacy);
 assert(G_Cod1FireWeaponEvent(p,EV_FIRE_WEAPON,4)&&rockets==1&&links==1&&rocketBorn==1);
 mapped=0;assert(G_Cod1FireWeaponEvent(p,EV_FIRE_WEAPON,2));
 assert(created==9&&legacy==1&&links==2);
 puts("PASS player grenade event, switched weapon, exact definition, velocity, nine refusals, rocket and legacy controls");
 return 0;
}
"""


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--asan", action="store_true")
    args = parser.parse_args()
    flags = ["/Od", "/Zi", "/fsanitize=address"] if args.asan else ["/O2"]
    src = (ROOT / "src/game/g_weapon.c").read_text(encoding="utf-8")
    a = src.find("/* A fire event survives")
    if a < 0:
        a = src.index("static qboolean G_Cod1FireWeapon(")
    else:
        a = src.rindex("#ifdef G_COD1_NATIVE_GRENADE_H", 0, a)
    z = src.index("\n}", src.index("qboolean G_Cod1FireWeaponEvent(")) + 2
    code = FIXTURE.replace("/* player implementation */", src[a:z])
    with tempfile.TemporaryDirectory() as temp:
        path = Path(temp)
        (path / "work.c").write_text(code, encoding="utf-8")
        subprocess.run(["cl", "/nologo", "/std:c11", "/MT", "/W2", "/fp:precise",
                        "/I" + str(ROOT / "tools/source-revisions/campaign/src/game"),
                        "/I" + str(ROOT / "src/game"), *flags, "work.c",
                        "/link", "/incremental:no"], cwd=path, check=True)
        subprocess.run([path / "work.exe"], cwd=path, check=True)


if __name__ == "__main__":
    main()
