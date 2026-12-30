"""Check map gun ownership through BSP intake and the shared weapon constructor."""
import argparse
from pathlib import Path
import subprocess
import tempfile
import zipfile

import run_campaign_bipod_test as common

HOST = common.ROOT / "tools/source-revisions/campaign/src/game/gsc_host"
SETUP = r"""
#include "bg_cod1_turret_spawn_resources14.h"
#define Q_stricmp _stricmp
enum { ET_GENERAL=0, ENTITYNUM_NONE=2047, SVF_USE_CURRENT_ORIGIN=4, SVF_NOCLIENT=8 };
typedef struct {uint64_t epoch;unsigned slot,generation;}GscEntityRef;
typedef struct {
 const char*classname,*model;int health,client,think,use,touch,die,nextthink,aiCharacter,takedamage;
 struct {int eType,groundEntityNum,modelindex;float origin[3],angles[3];}s;
 struct {int bmodel,linked,contents,svFlags;float currentOrigin[3],currentAngles[3];}r;
} gentity_t;
static struct {int spawning,restarted;}level;
static gentity_t g_entities[4];
static int gscOrdinaryBspSelected=1,gscVehicleFramesSelected=1,gscTestSession=1,gscTestStopRequested,gscTestCompleted;
static uint64_t gscTestId=31,program=80;
static unsigned generation=6,managed,active,placed;
static char *weapon,*arc;
static int G_SpawnString(const char*field,const char*def,char**out){
 *out=!strcmp(field,"weaponinfo")?weapon:!strcmp(field,"rightarc")?arc:NULL;
 return *out!=NULL;
}
static uint64_t gsc_session_prepared_program_identity(int session,uint64_t id){
 return session==1&&id==31?program:0;
}
static int G_Cod1EntityCapture(gentity_t*e,GscEntityRef*ref){
 assert(e==g_entities+2);*ref=(GscEntityRef){1,2,generation};return 1;
}
static int G_Cod1EntitySameAllocation(const GscEntityRef*r){
 return r->epoch==1&&r->slot==2&&r->generation==generation;
}
static int G_Cod1TurretPlacedOwner(const GscEntityRef*r){return placed;}
static int G_Cod1TurretFactoryOwns(const GscEntityRef*r){return managed;}
static uint64_t G_Cod1TurretFactoryNavigation(const GscEntityRef*r){return active;}
static int GscVehicleRef(const GscEntityRef*a,const GscEntityRef*b){return !memcmp(a,b,sizeof(*b));}
static void G_SetOrigin(gentity_t*e,const float*x){memcpy(e->r.currentOrigin,x,12);}
static void G_SetAngle(gentity_t*e,const float*x){memcpy(e->r.currentAngles,x,12);}
static void trap_LinkEntity(gentity_t*e){e->r.linked=1;}
"""
TEST = r"""
#define EXPIRE(field) do{++(field);assert(!G_Cod1BspTurretMaskCurrent(&id));--(field);}while(0)
static void intake(int rifle){
 GscEntityRef id={1,2,6};
 gentity_t*e=g_entities+2;
 memset(e,0,sizeof(*e));level.spawning=1;gscBspTurretCount=0;
 weapon="mg42_bipod_stand";e->classname="misc_turret";e->model="xmodel/mg42_bipod";
 assert(G_Cod1TurretStageMap(e)<0&&!e->r.linked);
 weapon=rifle?"ptrs41_antitank_rifle":"mg42_panzerIV_tank";
 assert(!G_Cod1TurretStageMap(e)&&!e->r.linked);
 e->model=rifle?"xmodel/weapon_antitankrifle":"xmodel/vehicle_tank_panzeriv_machinegun";
 e->s.origin[1]=100;e->s.angles[1]=315;
 arc="181";assert(!G_Cod1TurretStageMap(e));
 arc="20bad";assert(!G_Cod1TurretStageMap(e));
 arc=rifle?"50":NULL;
 assert(G_Cod1TurretStageMap(e)==1&&e->r.linked&&gscBspTurretCount==1);
 assert(!G_Cod1TurretStageMap(e));
 assert(gscBspTurrets[0].rifle==rifle&&gscBspTurrets[0].overrides==(rifle?2:0));
 if(rifle)assert(gscBspTurrets[0].arc[1]==50);
 level.spawning=0;
 assert(G_Cod1BspTurretMaskCurrent(&id));
 EXPIRE(generation);EXPIRE(gscTestId);EXPIRE(program);EXPIRE(level.restarted);
 EXPIRE(placed);EXPIRE(e->r.currentOrigin[1]);EXPIRE(e->r.currentAngles[0]);
 EXPIRE(e->r.contents);EXPIRE(e->client);EXPIRE(e->think);EXPIRE(e->s.modelindex);
 managed=1;assert(!G_Cod1BspTurretMaskCurrent(&id));
 active=1;assert(G_Cod1BspTurretMaskCurrent(&id));EXPIRE(generation);
 managed=active=0;
}
static void original(const char*path,int rifle){
 char text[CW_TEXT_SIZE];cwDef_t d;
 C1TS14Weapon w;C1TS14EntityProjection p;C1TS14Record r;
 GscBspTurret*b=gscBspTurrets;
 FILE*f=fopen(path,"rb");assert(f);
 size_t n=fread(text,1,sizeof(text),f);fclose(f);
 assert(n>0&&n<sizeof(text)&&CW_Parse(&d,b->weapon,text,(int)n)>0);
 unsigned loop=rifle?0:4,stop=rifle?0:5;
 assert(!C1TSR14_Read(&d,2,loop,stop,!rifle,&w));
 assert(!C1TSR14_Read(&d,2,!loop,stop,rifle,&w));
 assert(C1TSR14_Read(&d,2,loop,stop,rifle,&w));
 assert(w.stance==(rifle?2:0)&&w.damage==(rifle?300:30));
 if(rifle)w.rightArc=b->arc[1];
 assert(C1TS14_Construct(&w,&b->initial,&r,&p));
 assert(p.contents==0x200004&&p.health==100&&p.handler==13&&p.origin[1]==100&&p.angles[1]==315);
 assert(r.yawMin==(rifle?-50:-40)&&r.stance==w.stance&&r.loopSound==loop&&r.stopSound==stop);
}
int main(int argc,char**argv){
 for(int i=0;i<2;i++){intake(i);if(argc==3)original(argv[i+1],i);}
 puts("PASS map turret birth, graph ownership, arc overrides, retirement and model pairing");
 return 0;
}
"""


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--main", type=Path, help="Local game Main folder for original WeaponDef checks")
    parser.add_argument("--asan", action="store_true")
    args = parser.parse_args()
    guns = (HOST / "g_cod1_bsp_turret.inc").read_text(encoding="utf-8")
    source = (common.CHECK.split("static int preset", 1)[0] + SETUP +
              guns[:guns.index("static int GscBspTurretCurrent(")] + TEST)
    with tempfile.TemporaryDirectory() as work:
        folder = Path(work)
        command = [common.build(folder, args.asan, source)]
        if args.main:
            names = ("mg42_panzeriv_tank", "ptrs41_antitank_rifle")
            for pak in sorted(args.main.glob("*.pk3")):
                with zipfile.ZipFile(pak) as archive:
                    for member in archive.namelist():
                        path = member.lower().replace("\\", "/")
                        if path in ("weapons/sp/" + name for name in names):
                            (folder / path.split("/")[-1]).write_bytes(archive.read(member))
            command.extend(folder / name for name in names)
        subprocess.run(command, cwd=folder, check=True)


if __name__ == "__main__":
    main()
