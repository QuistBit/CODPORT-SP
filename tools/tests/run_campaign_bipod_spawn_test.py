"""Exercise actual placed gun intake, cached VFS definitions, shot state and allocation.

The map, VFS, entity and pose providers are local witnesses. No game or map is started.
"""
import argparse
from pathlib import Path
import subprocess
import tempfile

import run_campaign_bipod_test as common

HOST = common.ROOT / "tools/source-revisions/campaign/src/game/gsc_host"
SETUP = r"""
#include "bg_cod1_turret_pose.h"
#include "bg_cod1_turret_target.h"
#include "bg_cod1_turret_constructor14.h"
#define Q_stricmp _stricmp
enum {MAX_QPATH=64,MAX_MODELS=128,C1CP47_F_TURRET=1,ET_GENERAL=0,ENTITYNUM_NONE=1023,
      TR_STATIONARY=0,SVF_USE_CURRENT_ORIGIN=1,SVF_NOCLIENT=2,FL_NODRAW=4,EF_NODRAW=8,qfalse=0};
typedef struct {uint64_t epoch;int slot,generation;} GscEntityRef;
typedef struct {uint64_t serial;GscEntityRef owner;} Cod1ObservationTarget;
typedef struct {
 GscEntityRef ref;const char *classname;int flags,takedamage,client,think,touch,use,die,nextthink,scriptEvents,numScriptEvents;
 struct {int eFlags,eType,modelindex,groundEntityNum;float origin[3],angles[3];struct {int trType;} pos,apos;} s;
 struct {int svFlags,bmodel,linked,contents;} r;
 struct {int scriptEventIndex;} scriptStatus;
} gentity_t;
static struct {int spawning,time,restarted;} level={1,750};
static gentity_t pool[50];
static int cod1EntityActive=1,cod1TurretBusy;
static uint64_t cod1EntityEpoch=4,cod1TurretResourceEpoch=4;
static const char *input[10];static int reads[4],fail,links;
static int ActorRefEqual(const GscEntityRef *q,const GscEntityRef *r){return !memcmp(q,r,sizeof(*q));}
static int G_Cod1EntitySameAllocation(const GscEntityRef *q){
 return q->epoch==cod1EntityEpoch&&q->slot>=0&&q->slot<50&&ActorRefEqual(q,&pool[q->slot].ref);
}
static int G_Cod1EntityCapture(gentity_t *e,GscEntityRef *r){*r=e->ref;return G_Cod1EntitySameAllocation(r);}
static int G_SpawnString(const char *k,char *fallback,char **out){
 int i;
 for(i=0;i<8;i++)if(!strcmp(k,c1trOverride[i]))break;
 if(i==8&&strcmp(k,"weaponinfo")){assert(!strcmp(k,"model"));i++;}
 *out=input[i]?(char*)input[i]:fallback;return !!input[i];
}
static int G_ModelIndex(const char *alias){if(fail==3)pool[0].ref.generation++;return 11;}
static int G_Cod1GscFeature47(int id){return 1;}
static int available(void){return 1;}
#define G_Cod1MapEntities available
#define TurretResources available
#define TurretBankLoad available
#define TurretAnimationLoad available
#define TurretActorPublisherBegin available
#define ActorGenericLookLoad available
#define G_SetOrigin(e,v) ((void)0)
#define G_SetAngle(e,v) ((void)0)
#define COD1_TURRET_MODEL_ALIAS "gun"
#define TurretStoragePrivate(p,n) 0
#define G_Cod1EntityMapEpoch() cod1EntityEpoch
static void trap_LinkEntity(gentity_t *e){e->r.linked=1;links++;}
static int TurretBlob(const char *path,void *text,int capacity);
@RECORDS@
static int TurretPrepare(C1TRecord *r,int now){
 r->poseTick=now;
 if(fail==4){pool[r->owner.slot].ref.generation++;pool[r->owner.slot].s.modelindex=71;return 0;}
 return fail!=2;
}
@PLACED@
static struct {int present;} gscFactoryTurrets[C1TS14_CAPACITY];
@FACTORY@
"""
TEST = r"""
static int TurretBlob(const char *path,void *text,int capacity){
 int index;
 assert(!strncmp(path,"weapons/sp/",11));
 index=C1TR_BipodIndex(path+11);assert(index>=0&&index<4);
 reads[index]++;
 if(fail==1)return 0;
 return snprintf(text,capacity,"WEAPONFILE\\weaponClass\\turret\\weaponType\\bullet"
   "\\stance\\%s\\script\\%s\\animHorRotateInc\\%d\\damage\\%d\\fireTime\\0.050"
   "\\leftArc\\65\\rightArc\\66\\topArc\\%d\\bottomArc\\55\\horTurnSpeed\\%d"
   "\\vertTurnSpeed\\60\\convergenceTime\\1.5\\maxRange\\0\\accuracy\\0.5"
   "\\playerPositionDist\\%d"
   "\\loopFireSound\\loop\\stopFireSound\\stop\\worldFlashEffect\\fx/light.efx\\rifleBullet\\1",
   c1trBipod[index].stance,c1trBipod[index].script,index==3?0:15+index,30+index,40-index,20+index,42+index);
}
static gentity_t *entity(int i,int def,int turret){
 gentity_t *e=pool+i;
 int generation=e->ref.generation+1;
 memset(e,0,sizeof(*e));e->ref=(GscEntityRef){cod1EntityEpoch,i,generation};
 e->classname=turret?"misc_turret":"misc_mg42";e->scriptStatus.scriptEventIndex=-1;
 memset(input,0,sizeof(input));input[8]=c1trBipod[def].name;input[9]="xmodel/mg42_bipod";
 return e;
}
int main(void){
 int i,j;gentity_t *e;GscEntityRef old;char module[128];
 int order[]={1,0,1,0,2,1,1,1,1,3};
 assert(C1T_CAPACITY==32);
 for(fail=1;fail<=4;fail++){
  gentity_t before;
  e=entity(0,1,0);e->s.modelindex=24;before=*e;
  assert(!G_Cod1TurretSpawn(e)&&!links);
  if(fail<=2)assert(!memcmp(e,&before,sizeof(before)));
  if(fail==4)assert(e->ref.generation==before.ref.generation+1&&e->s.modelindex==71);
  assert(!cod1Turrets[0].used&&!cod1TurretShots[0].used&&!cod1TurretMasks[0].valid);
 }
 fail=0;
 e=entity(0,1,0);input[9]="xmodel/wrong";
 assert(!G_Cod1TurretSpawn(e)&&!links);
 e=entity(0,1,0);input[8]="mg42_unknown";
 assert(!G_Cod1TurretSpawn(e)&&!links);
 for(i=0;i<32;i++){
  j=i<10?order[i]:i%4;
  assert(GscTurretFactoryFirstFree()==i);
  e=entity(i,j,i&1);
  if(!i){input[0]="89";input[6]="200";input[7]=".25";}
  assert(G_Cod1TurretSpawn(e)&&links==i+1);
  assert(!G_Cod1TurretSpawn(e)&&links==i+1);
  assert(cod1TurretMasks[i].valid&&cod1TurretShots[i].used);
  assert(cod1TurretPlayer.distance[j]==42+j);
  assert(cod1Turrets[i].placed.index==j&&cod1Turrets[i].turretClass==(i&1));
  assert(cod1Turrets[i].config.minPitch==j-40&&cod1Turrets[i].config.yawRate==20+j);
  assert(cod1Turrets[i].config.maxYaw==(i?65:89));
  assert(cod1TurretShots[i].damage==(i?30+j:200)&&cod1TurretShots[i].accuracy==(i?.5f:.25f));
  assert(TurretRecordModule(cod1Turrets+i,module,sizeof(module))==(j!=3));
  if(j!=3)assert(!strcmp(module,j==2?"animscripts/mg42/prone":"animscripts/mg42/stand"));
  level.spawning=0;
  assert(G_Cod1TurretScriptModule(module,sizeof(module))==(i<4));
  level.spawning=1;
 }
 assert(reads[0]==1&&reads[1]==2&&reads[2]==1&&reads[3]==1);
 assert(GscTurretFactoryFirstFree()==-1&&!G_Cod1TurretSpawn(entity(32,0,0))&&links==32);
 old=pool[0].ref;e=entity(0,2,1);
 assert(!TurretFind(&old)&&GscTurretFactoryFirstFree()==0);
 gscFactoryTurrets[0].present=1;assert(GscTurretFactoryFirstFree()==-1);
 gscFactoryTurrets[0].present=0;
 assert(G_Cod1TurretSpawn(e)&&!TurretFind(&old)&&TurretFind(&e->ref)==cod1Turrets);
 assert(cod1TurretShots[0].damage==32&&cod1TurretShots[0].accuracy==.5f&&cod1Turrets[0].config.maxYaw==65);
 assert(TurretRecordModule(cod1Turrets,module,sizeof(module))&&!strcmp(module,"animscripts/mg42/prone"));
 puts("PASS 32 placed and factory slots, mixed scripts, alias classes, per-gun shot defaults, generation reuse and rollback");
 return 0;
}
"""


def intake():
    def part(text, begin, end):
        start = text.index(begin)
        return text[start:text.index(end, start)]

    gun = (HOST / "g_cod1_turret_host.inc").read_text(encoding="utf-8")
    shot = (HOST / "g_cod1_turret_shot_host.inc").read_text(encoding="utf-8")
    factory = (HOST / "g_cod1_turret_factory.inc").read_text(encoding="utf-8")
    records = part(gun, "#define C1T_CAPACITY", "static int TurretAnimationGunSamples")
    records += part(gun, "static C1TRecord cod1Turrets", "static c1mrResource_t")
    records += part(gun, "static C1TRPlaced cod1TurretDefs", "static c1aw14Skeleton_t")
    records += part(shot, "typedef struct {int used,damage", "static c1tsRandom_t")
    records += part(shot, "static uint64_t cod1TurretShotEpoch", "static int TurretShotPrivate")
    placed = part(gun, "static C1TRecord *TurretFind", "int G_Cod1TurretInitialMaskCurrent")
    placed += part(gun, "static int TurretBodyClass(const C1TRecord *r,", "static int TurretPrepare")
    placed += part(shot, "static int TurretShotSpawn", "static int TurretShotSentient")
    placed += part(gun, "int G_Cod1TurretSpawn", "int G_Cod1TurretReadFlash")
    free = part(factory, "static int GscTurretFactoryFirstFree", "static int GscTurretFactoryPrepare")
    return (common.CHECK[:common.CHECK.index("static int preset")] +
            SETUP.replace("@RECORDS@", records).replace("@PLACED@", placed).replace("@FACTORY@", free))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--asan", action="store_true")
    args = parser.parse_args()
    with tempfile.TemporaryDirectory() as work:
        subprocess.run([common.build(Path(work), args.asan, intake()+TEST)], check=True)
