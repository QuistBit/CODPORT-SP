"""Run the fixed turret's client pose, shot and loading paths in an x86 harness."""
import argparse
from pathlib import Path
import struct
import subprocess
import tempfile

ROOT = Path(__file__).resolve().parents[2]
CG = ROOT / "src/cgame"
CHECK = r"""
#define _CRT_SECURE_NO_WARNINGS
#include <assert.h>
#include <stdio.h>
#include <stdint.h>
#include <io.h>
#include <fcntl.h>
#include <math.h>
#define COD1_WEAPONDEF_IMPLEMENTATION
#include "game/bg_cod1_weapondef.h"
#include "qcommon/cod1_actor_world14.h"
#include "renderer/cod1_xmodel14.h"
#include "renderer/cod1_turret_actor_state.h"
#include "cgame/cg_cod1_efx_parse.h"
#define COD1_TURRET_RECOVERY 1
#define BG_COD1_IMPACT_H
#define CG_COD1_SCRIPT_FX_H
#define CI_IsEvent(s) 0
#define CG_Cod1BulletImpact(s) abort()
#define CG_Cod1ImpactPrepare() ((void)0)
#define CG_Printf(...) ((void)0)
#define VectorCopy(a,b) memcpy((b),(a),12)
#define VectorMA(a,b,c,d) abort()
#define VectorSet(a,b,c,d) abort()
#define AnglesToAxis(a,b) abort()
#define MatrixMultiply(a,b,c) abort()
#define trap_R_LerpTag(a,b,c,d) (-1)
#define trap_R_AddRefEntityToScene(g) abort()
#define trap_R_AddCod1TurretToScene(g) abort()
#define trap_R_Cod1TurretTagFlash(s,m) 0
typedef int qboolean,sfxHandle_t,fileHandle_t;
typedef float vec3_t[3];
enum {qtrue=1,qfalse=0,MAX_MODELS=8,MAX_QPATH=64,MAX_GENTITIES=32,MAX_CLIENTS=4,
 ENTITYNUM_MAX_NORMAL=30,MAX_ENTITIES_IN_SNAPSHOT=6,ET_GENERAL=1,ET_EVENTS=200,
 EV_COD1_TURRET_SHOT=5,EV_COD1_TURRET_IMPACT=6,TR_STATIONARY=0,TR_INTERPOLATE=1,
 EF_NODRAW=4,CHAN_AUTO=1,CHAN_WEAPON=2,CS_MODELS=10,FS_READ=0,RT_MODEL=1,
 COD1_TURRET_RENDER_VERSION=1};
typedef struct {int trType,trTime,trDuration;float trBase[3],trDelta[3];} trajectory_t;
typedef struct {
 int number,eType,eFlags,modelindex,weapon,time,time2,effect1Time,otherEntityNum,otherEntityNum2;
 int cod1TurretVersion,cod1TurretActorVersion,cod1TurretAnimated,cod1TurretTick,loopSound;
 int cod1TurretGeneration,cod1TurretEpochLo,cod1TurretEpochHi;
 vec3_t cod1TurretAngles,cod1TurretPhases,cod1TurretWeights,origin,origin2,angles2;
 struct {float phase,weight;} cod1TurretRecovery;
 trajectory_t pos,apos;
} entityState_t;
typedef struct {entityState_t currentState;} centity_t;
typedef struct {int serverTime,numEntities;entityState_t entities[6];struct {int clientNum;} ps;}snapshot_t;
typedef struct {vec3_t origin;}orientation_t;
typedef struct {int reType,hModel,entityNum;vec3_t origin,oldorigin,axis[3];}refEntity_t;
typedef struct {
 int version,size,hModel,ownerNum,epochLo,epochHi,generation,sampleTick,animated;
 vec3_t origin,baseAngles,controlAngles,phases,weights;
}cod1TurretRenderState_t;
#include "game/bg_cod1_turret_wire.h"
#include "game/bg_cod1_alias_slave.h"
static snapshot_t snap;
static struct {snapshot_t *snap;int loading,time,renderingThirdPerson;}cg={&snap,1,100};
static struct {int cod1MapEntities,gameModels[MAX_MODELS];char*mapname;}cgs={1,{0,12,13},"maps/test.bsp"};
static const char*CG_ConfigString(int index){return index==CS_MODELS+1?COD1_TURRET_PTRS_MODEL:COD1_TURRET_TANK_MODEL;}
static cod1TurretActorRenderState_t body;
static int draws,registrations,shots,plays,lastFX,loops,stops,withoutMG,resetDuringShot;
static int trap_R_RegisterCod1TurretActor(const cod1TurretActorResourceState_t*d){
 assert(d->partCount==1&&!strcmp(d->model[0],COD1_TURRET_PTRS_MODEL+7));++registrations;return 7;
}
static int trap_R_AddCod1TurretActorToScene(const cod1TurretActorRenderState_t*s){
 body=*s;++draws;return 1;
}
static struct {char path[128];char*data;unsigned size;} files[24];
static int fileCount;
static void load(void){
 _setmode(_fileno(stdin),_O_BINARY);
 assert(fread(&fileCount,4,1,stdin)==1&&fileCount>0&&fileCount<24);
 for(int i=1;i<=fileCount;i++){
  assert(fread(files[i].path,128,1,stdin)==1&&files[i].path[127]==0);
  assert(fread(&files[i].size,4,1,stdin)==1&&files[i].size<4*1024*1024);
  files[i].data=malloc(files[i].size);
  assert(files[i].data&&fread(files[i].data,1,files[i].size,stdin)==files[i].size);
 }
}
static int trap_FS_FOpenFile(const char*path,int*f,int mode){
 *f=0;
 if(withoutMG&&strstr(path,"mg42_bipod"))return -1;
 for(int i=1;i<=fileCount;i++)if(!_stricmp(files[i].path,path)){*f=i;return files[i].size;}
 return -1;
}
static void trap_FS_Read(void*out,int n,int f){assert(f&&n==files[f].size);memcpy(out,files[f].data,n);}
static void trap_FS_FCloseFile(int f){assert(f&&f<=fileCount);}
static int trap_Cod1FS_GetFileList(const char*p,const char*e,char*out,int cap){
 strcpy(out,"table.csv");return 1;
}
static int trap_S_RegisterSound(const char*path){int f;assert(trap_FS_FOpenFile(path,&f,0)>0);return f;}
static void trap_Cod1AliasSlave(const cod1AliasSlaveRequest*r){
 if(r->looping)++loops;else ++stops;
}
void CG_Cod1TurretShotReset(void);
static int trap_Cod1TryStartAliasSound(float*p,int owner,int channel,int handle,float gain,float pitch,float nearD,float farD){
 assert(p[0]==10&&p[1]==20&&p[2]==30&&owner==6&&channel==CHAN_WEAPON&&handle>0);
 assert(gain>=1.14f&&gain<=1.25f&&pitch>=.9f&&pitch<=1.05f&&nearD==7&&farD==4200);
 ++shots;
 if(resetDuringShot)CG_Cod1TurretShotReset();
 return 1;
}
static int(*resolver)(int,uint64_t,uint32_t,float*);
int CG_Cod1TurretFlashFrame(int,uint64_t,uint32_t,float*);
static void CG_Cod1EfxAttachedResolver(int(*r)(int,uint64_t,uint32_t,float*)){resolver=r;}
static void CG_Cod1EfxAttachedRetire(void){}
static uint64_t CG_Cod1EfxGeneration(void){return 9;}
static int CG_Cod1EfxAttachedRegister(const char*path,int(*valid)(void*),void*user){
 static ceDefinition def;char why[256];int f;
 assert(valid(user)&&trap_FS_FOpenFile(path,&f,0)>0);
 if(!ceParseMode(files[f].data,files[f].size,&def,why,7)){fprintf(stderr,"%s: %s\n",path,why);abort();}
 return f;
}
static int CG_Cod1EfxAttachedPlay(int id,int owner,uint64_t epoch,uint32_t generation,int(*valid)(void*),void*user){
 float frame[16];
 assert(valid(user)&&resolver(owner,epoch,generation,frame));
 assert(frame[12]==10&&frame[13]==20&&frame[14]==30&&frame[15]==1);
 assert(frame[1]==1&&frame[6]==1&&frame[8]==1);
 lastFX=id;++plays;return 1;
}
#include "cgame/cg_cod1_turret_shot.inc"
#include "cgame/cg_cod1_turret.inc"
@BODY@
static unsigned bone(const char*name){
 for(unsigned i=0;i<cgPTRS.body->source.boneCount;i++)
  if(!strcmp(cgPTRS.body->source.boneName[i],name))return i;
 abort();
}
static void poseChecks(entityState_t*gun){
 centity_t cent={*gun};
 cod1TurretActorRenderState_t base;
 entityState_t*s=&cent.currentState;
 unsigned aim,pivot,flash;
 assert(CG_Cod1TurretEntity(&cent)&&draws==1&&registrations==1);
 base=body;
 assert(body.ownerNum==6&&body.version==COD1_TURRET_ACTOR_RENDER_GENERIC_VERSION&&body.hModel==7);
 assert(body.generation==4&&body.epochLo==2&&body.epochHi==1&&body.sampleTick==100);
 assert(body.origin[0]==9&&body.baseAngles[1]==45);
 aim=bone("tag_aim");pivot=bone("tag_pivot");flash=bone("tag_flash");
 s->cod1TurretAngles[1]=90;
 assert(CG_Cod1TurretEntity(&cent)&&draws==2&&registrations==1);
 assert(!memcmp(body.p[aim],base.p[aim],12)&&!memcmp(body.q[pivot],base.q[pivot],16));
 assert(fabs((body.p[flash][1]-body.p[aim][1])-(base.p[flash][0]-base.p[aim][0]))<.001);
 s->cod1TurretAngles[0]=20;
 assert(CG_Cod1TurretEntity(&cent)&&draws==3&&body.p[flash][2]<base.p[flash][2]-1);
 assert(!memcmp(body.p[pivot],base.p[pivot],12)&&!memcmp(body.q[pivot],base.q[pivot],16));
 s->cod1TurretAngles[2]=1;assert(CG_Cod1TurretEntity(&cent));s->cod1TurretAngles[2]=0;
 s->loopSound=1;assert(CG_Cod1TurretEntity(&cent));s->loopSound=0;
 s->cod1TurretAnimated=1;s->cod1TurretWeights[0]=1;assert(CG_Cod1TurretEntity(&cent));
 *s=*gun;s->eFlags=EF_NODRAW;assert(CG_Cod1TurretEntity(&cent));
 *s=*gun;++s->cod1TurretTick;assert(CG_Cod1TurretEntity(&cent));
 *s=*gun;s->cod1TurretAngles[0]=NAN;assert(CG_Cod1TurretEntity(&cent)&&draws==3);
 CG_PTRSReset();*s=*gun;assert(CG_Cod1TurretEntity(&cent)&&draws==4&&registrations==2);
 CG_PTRSReset();
}
int main(void){
 entityState_t*g=snap.entities,p={0};
 float frame[16];uint64_t epoch=((uint64_t)1<<32)|2;
 load();
 snap.serverTime=100;snap.numEntities=1;snap.ps.clientNum=1;
 g->number=6;g->eType=ET_GENERAL;g->modelindex=1;g->cod1TurretVersion=COD1_TURRET_WIRE_VERSION;
 g->cod1TurretTick=100;g->cod1TurretEpochLo=2;g->cod1TurretEpochHi=1;g->cod1TurretGeneration=4;
 g->pos.trBase[0]=9;g->apos.trBase[1]=45;
 poseChecks(g);
 CG_Cod1TurretShotInit();
 assert(cgTurretShot.ready&&cgTurretShot.rifle.fire.count==1&&cgTurretShot.rifle.view&&
        cgTurretShot.rifle.world&&cgTurretShot.rifle.view!=cgTurretShot.rifle.world);
 cg.loading=0;
 p.eType=ET_EVENTS+EV_COD1_TURRET_SHOT;p.otherEntityNum=6;p.otherEntityNum2=1;
 p.time2=C1TS_WIRE_MAGIC|C1TS_EVENT_SHOT;p.time=100;p.effect1Time=1;
 p.cod1TurretEpochLo=2;p.cod1TurretEpochHi=1;p.cod1TurretGeneration=4;
 p.origin[0]=10;p.origin[1]=20;p.origin[2]=30;p.origin2[1]=p.angles2[0]=1;
 assert(CG_Cod1TurretShotEvent(&p)&&plays==1&&shots==1&&lastFX==cgTurretShot.rifle.view);
 CG_Cod1TurretShotLoop(g);
 assert(!loops&&resolver(6,epoch,4,frame));
 assert(CG_Cod1TurretShotEvent(&p)&&plays==1&&shots==1);
 p.effect1Time=2;
 p.otherEntityNum2=MAX_CLIENTS;assert(CG_Cod1TurretShotEvent(&p));p.otherEntityNum2=1;
 p.time2=C1TS_WIRE_MAGIC|C1TS_EVENT_STOP;assert(CG_Cod1TurretShotEvent(&p)&&!stops);
 p.time2=C1TS_WIRE_MAGIC|C1TS_EVENT_SHOT;
 ++g->cod1TurretGeneration;assert(CG_Cod1TurretShotEvent(&p)&&!resolver(6,epoch,4,frame));--g->cod1TurretGeneration;
 snap.entities[1]=*g;snap.numEntities=2;assert(CG_Cod1TurretShotEvent(&p));snap.numEntities=1;
 p.origin2[1]=0;assert(CG_Cod1TurretShotEvent(&p));p.origin2[1]=1;
 g->loopSound=1;CG_Cod1TurretShotLoop(g);assert(CG_Cod1TurretShotEvent(&p)&&!loops);g->loopSound=0;
 assert(shots==1&&plays==1);
 cg.renderingThirdPerson=1;
 assert(CG_Cod1TurretShotEvent(&p)&&plays==2&&shots==2&&lastFX==cgTurretShot.rifle.world);
 cg.renderingThirdPerson=0;p.otherEntityNum2=2;p.effect1Time=3;
 assert(CG_Cod1TurretShotEvent(&p)&&plays==3&&shots==3&&lastFX==cgTurretShot.rifle.world);
 g->modelindex=2;g->loopSound=1;++g->cod1TurretGeneration;++p.cod1TurretGeneration;
 p.effect1Time=1;assert(CG_Cod1TurretShotEvent(&p)&&plays==4&&shots==3);
 CG_Cod1TurretShotLoop(g);assert(loops==1);
 p.time2=C1TS_WIRE_MAGIC|C1TS_EVENT_STOP;
 assert(CG_Cod1TurretShotEvent(&p)&&stops==1&&shots==3);
 g->modelindex=1;g->loopSound=0;p.time2=C1TS_WIRE_MAGIC|C1TS_EVENT_SHOT;
 withoutMG=1;cg.loading=1;CG_Cod1TurretShotInit();cg.loading=0;
 assert(!cgTurretShot.ready&&CG_Cod1TurretShotEvent(&p)&&shots==4&&plays==5);
 resetDuringShot=1;++p.effect1Time;
 assert(CG_Cod1TurretShotEvent(&p)&&shots==5&&plays==5&&!resolver(6,epoch,5,frame));
 for(int i=1;i<=fileCount;i++)free(files[i].data);
 puts("PASS stationary and aimed rifle, fixed mount, five single shots, both flashes, stale events, MG loop and stop");
 return 0;
}
"""


def media():
    bounds = struct.pack("<6f", -1, -1, -1, 1, 1, 1)
    model = (struct.pack("<H", 14) + bounds + struct.pack("<f", 1000) + b"rig\0" +
             bytes(18) + struct.pack("<H", 1) + b"test\0")
    parts = struct.pack("<HHH", 14, 4, 1)
    for parent, x, z in [(0, 0, 9), (0, 0, 2), (1, 4, 0), (3, 5, 0)]:
        parts += struct.pack("<B3f3h", parent, x, 0, z, 0, 0, 0)
    for bone in ("root", "tag_aim", "tag_pivot", "barrel", "tag_flash"):
        parts += bone.encode() + b"\0" + bounds
    wav = b"RIFF\0\0\0\0WAVE"
    fx = b"Light\n{\nlife 40\n}\n"
    return {
        "xmodel/weapon_antitankrifle": model,
        "xmodelparts/rig": parts,
        "weapons/sp/ptrs41_antitank_rifle": (
            rb"WEAPONFILE\weaponClass\turret\weaponType\projectile\fireSound\single"
            rb"\worldFlashEffect\fx/world.efx\viewFlashEffect\fx/view.efx"),
        "weapons/sp/mg42_bipod_stand": (
            rb"WEAPONFILE\weaponType\bullet\rifleBullet\1\loopFireSound\loop"
            rb"\stopFireSound\stop\worldFlashEffect\fx/loop.efx"),
        "soundaliases/table.csv": (
            b"name,file,vol_min,vol_max,pitch_min,pitch_max,dist_min,dist_max,channel,masterslave\n"
            b"single,rifle.wav,1.14,1.25,0.9,1.05,7,4200,weapon\n"
            b"loop,loop.wav,1,1,1,1,0,500,weapon,0.7\n"
            b"stop,stop.wav,1,1,1,1,0,500,auto,0.7\n"),
        "sound/rifle.wav": wav, "sound/loop.wav": wav, "sound/stop.wav": wav,
        "fx/world.efx": fx, "fx/view.efx": fx, "fx/loop.efx": fx,
    }


def run(files, asan):
    actor = (CG / "cg_cod1_turret_actor.inc").read_text(encoding="utf-8")
    wire = (ROOT / "src/game/bg_cod1_turret_actor_wire.h").read_text(encoding="utf-8")
    body = "\n".join([
        next(line for line in wire.splitlines() if line.startswith("static int C1TAW_Name(")),
        actor[actor.index("static void*CGTA_Read("):actor.index("static int CGTA_LoadClips(")],
        actor[actor.index("static int CGTA_BodyState("):actor.index("static int CG_Cod1TurretActorEntity(")],
    ])
    data = struct.pack("<I", len(files))
    for name, value in files.items():
        data += struct.pack("<128sI", name.encode(), len(value)) + value
    with tempfile.TemporaryDirectory() as work:
        path = Path(work)
        (path / "cases.c").write_text(CHECK.replace("@BODY@", body), encoding="utf-8")
        flags = ["/Od", "/fsanitize=address"] if asan else ["/O2"]
        subprocess.run(["cl", "/nologo", "/W3", "/MT", "/std:c11", "/I", ROOT / "src",
                        "/I", CG, *flags, "cases.c", "/link", "/incremental:no"],
                       check=True, cwd=path)
        subprocess.run([path / "cases.exe"], check=True, input=data, cwd=path)


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--asan", action="store_true")
    run(media(), parser.parse_args().asan)
