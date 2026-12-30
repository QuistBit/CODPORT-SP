"""Run the CGAME vehicle path with real v14 readers and a recording scene API."""
import argparse
from pathlib import Path
import struct
import subprocess
import tempfile

ROOT = Path(__file__).resolve().parents[2]


def fixture():
    bounds = bytes(24)
    model = struct.pack("<H", 14) + bounds + bytes(4) + b"test\0" + bytes(10)
    model += bytes(8) + struct.pack("<H", 1) + b"skin\0"
    parts = struct.pack("<HHH", 14, 7, 1)
    parts += struct.pack("<Bfffhhh", 0, 0, 0, 5, 0, 0, 0)
    parts += struct.pack("<Bfffhhh", 1, 8, 0, 0, 0, 0, 0)
    parts += struct.pack("<Bfffhhh", 0, 3, 4, 0, 0, 0, 0)
    parts += struct.pack("<Bfffhhh", 0, 0, 0, 2, 0, 0, 0)
    parts += struct.pack("<Bfffhhh", 4, 3, 0, 0, 0, 0, 0)
    parts += struct.pack("<Bfffhhh", 5, 0, 0, 0, 0, 0, 0)
    parts += struct.pack("<Bfffhhh", 6, 15, 0, 0, 0, 0, 0)
    for name in (b"root", b"tag_body", b"tag_player", b"tag_wheel_front_left",
                 b"tag_turret", b"axle", b"tag_barrel", b"tag_flash"):
        parts += name + b"\0" + bounds
    return model, parts


TEST = r"""
#include <assert.h>
#include <stdio.h>
#include <stdlib.h>
#include <math.h>
#include <string.h>
#include "qcommon/cod1_actor_world14.h"
#include "renderer/cod1_xmodel14.h"
#include "renderer/cod1_turret_actor_state.h"
#include "game/bg_cod1_script_entity.h"
@NAME@
enum {MAX_MODELS=128,CS_MODELS=10,ET_GENERAL=1};
typedef int qhandle_t;
typedef struct {int number,modelindex,density,eType,effect1Time,effect2Time,effect3Time;
                float origin2[3],angles2[3],cod1TurretAngles[3];} entityState_t;
typedef struct {entityState_t currentState,nextState;int interpolate;
                float lerpAngles[3],lerpOrigin[3];} centity_t;
static struct {int cod1MapEntities;}cgs={1};
typedef struct {int serverTime;} snapshot_t;
static snapshot_t first={100},second={150};
static struct {snapshot_t *snap,*nextSnap;float frameInterpolation;} cg={&first,&second,.5f};
static char cfg[128]="xmodel/test";
static int registered,submitted,loads,refuse,warnings;
static cod1TurretActorRenderState_t latest;
static const char*CG_ConfigString(int k){assert(k==CS_MODELS+4);return cfg;}
static void CG_Printf(const char*fmt,...){warnings++;}
static void *CGTA_Read(const char*path,int*n){
 FILE*f;void*p;
 f=fopen(path,"rb");loads++;
 if(!f)return NULL;
 fseek(f,0,SEEK_END);*n=(int)ftell(f);rewind(f);
 assert(*n>0&&*n<=16*1024*1024);p=malloc(*n);assert(p);
 assert(fread(p,1,*n,f)==(unsigned)*n);fclose(f);return p;
}
static int trap_R_RegisterCod1TurretActor(const cod1TurretActorResourceState_t*def){
 assert(def->version==1&&def->size==sizeof(*def)&&def->partCount==1&&!strcmp(def->model[0],cfg+7));
 registered++;return 13;
}
static int trap_R_AddCod1TurretActorToScene(const cod1TurretActorRenderState_t*state){
 assert(state->version==COD1_TURRET_ACTOR_RENDER_GENERIC_VERSION&&state->size==sizeof(*state));
 assert(state->sampleTick==first.serverTime&&state->hModel==13&&state->boneCount>0&&state->boneCount<128);
 assert(state->generation==17&&state->epochHi==93&&state->epochLo==401);
 for(int i=0;i<state->boneCount;i++){
  double norm=0;
  for(int j=0;j<4;j++)norm+=(double)state->q[i][j]*state->q[i][j];
  assert(fabs(norm-1)<.000001);
  for(int j=0;j<3;j++)assert(isfinite(state->p[i][j]));
 }
 latest=*state;submitted++;return !refuse;
}
#define Q_stricmp _stricmp
#define VectorCopy(a,b) memcpy(b,a,12)
static int cgScriptTraceSerial,observed;
static void CG_ScriptTrace(const centity_t*c,const char*route,int sent,int handle,const void*pose){
 assert(cgScriptTraceSerial==7&&c->currentState.number==76);
 assert(!strcmp(route,"vehicle-body")&&sent==1&&handle==13&&!pose&&!refuse);
 assert(submitted==observed+1);observed++;
}
#include "cgame/cg_cod1_vehicle_body.inc"
static centity_t car(void){
 centity_t c={0};
 entityState_t *s=&c.currentState;
 s->number=76;s->modelindex=4;s->eType=ET_GENERAL;s->density=COD1_VEHICLE_NET_MARKER;
 s->effect1Time=93;s->effect2Time=17;s->effect3Time=401;
 s->angles2[0]=s->angles2[1]=s->angles2[2]=1;
 c.nextState=*s;c.interpolate=1;c.lerpAngles[1]=23;c.lerpOrigin[2]=-91;
 return c;
}
static void synthetic(void){
 centity_t c=car(),copy;
 float angles[3],gun[3];int count;
 assert(!CG_VehicleBody(&c)&&!registered&&!submitted&&loads==2);
 cgScriptTraceSerial=7;
 c.nextState.origin2[0]=20;
 assert(CG_VehicleBody(&c)&&registered==1&&submitted==1&&loads==2);
 assert(latest.ownerNum==76&&latest.boneCount==8&&latest.baseAngles[1]==23&&latest.origin[2]==-91);
 assert(latest.p[1][2]==5&&fabs(latest.p[2][2]-(5-8*sin(10*.017453292519943295)))<1.e-6);
 assert(latest.p[3][0]==3&&latest.p[3][1]==4&&latest.p[3][2]==0);
 c.currentState.origin2[2]=170;c.nextState.origin2[2]=-170;
 assert(CG_VehicleAngles(&c,angles,gun)&&angles[0]==10&&angles[2]==180);
 c.currentState.origin2[2]=-170;c.nextState.origin2[2]=170;
 assert(CG_VehicleAngles(&c,angles,gun)&&angles[2]==-180);
 c.currentState.origin2[0]=8;
 c.currentState.cod1TurretAngles[0]=12;c.nextState.cod1TurretAngles[0]=24;
 c.currentState.cod1TurretAngles[1]=170;c.nextState.cod1TurretAngles[1]=-170;
 assert(CG_VehicleAngles(&c,angles,gun)&&gun[0]==18&&gun[1]==180&&gun[2]==0);
 copy=c;
 for(int k=0;k<8;k++){
  c=copy;
  if(k==0)c.nextState.number++;
  if(k==1)c.nextState.modelindex++;
  if(k==2)c.nextState.effect1Time++;
  if(k==3)c.nextState.effect2Time++;
  if(k==4)c.nextState.effect3Time++;
  if(k==5)c.nextState.density++;
  if(k==6)c.nextState.eType++;
  if(k==7)c.interpolate=0;
  assert(CG_VehicleAngles(&c,angles,gun)&&angles[0]==8&&angles[2]==-170&&gun[1]==170&&gun[0]==12);
 }
 c=copy;cg.nextSnap=NULL;
 assert(CG_VehicleAngles(&c,angles,gun)&&angles[0]==8);
 cg.nextSnap=&second;
 for(int i=0;i<=100;i++){
  cg.frameInterpolation=(float)(i/100.);
  assert(CG_VehicleBody(&c));
  assert(fabs(latest.q[1][1])<=1&&latest.ownerNum==76);
  double pitch=(12+12.*cg.frameInterpolation)*.017453292519943295;
  double yaw=(170+20.*cg.frameInterpolation)*.017453292519943295;
  double h=3+15*cos(pitch);
  assert(fabs(latest.p[7][0]-h*cos(yaw))<.00001);
  assert(fabs(latest.p[7][1]-h*sin(yaw))<.00001);
  assert(fabs(latest.p[7][2]-(2-15*sin(pitch)))<.00001);
 }
 assert(loads==2&&registered==1&&submitted==102&&observed==102);
 cg.frameInterpolation=.5f;count=submitted;
 c=copy;c.currentState.cod1TurretAngles[2]=1;assert(!CG_VehicleBody(&c));
 c=copy;c.nextState.cod1TurretAngles[1]=NAN;assert(!CG_VehicleBody(&c));
 c=copy;c.currentState.angles2[1]=2;assert(!CG_VehicleBody(&c));
 c=copy;c.currentState.effect2Time=0;assert(!CG_VehicleBody(&c));
 c=copy;c.nextState.origin2[0]=NAN;assert(!CG_VehicleBody(&c));
 c=copy;c.currentState.origin2[1]=3;assert(!CG_VehicleBody(&c));
 assert(count==submitted);
 c=copy;refuse=1;assert(!CG_VehicleBody(&c)&&warnings==1);refuse=0;
 assert(observed==102);
 cgScriptTraceSerial=0;
 assert(CG_VehicleBody(&c)&&registered==1&&observed==102);
 strcpy(cfg,"xmodel/absent");assert(!CG_VehicleBody(&c)&&warnings==2);
 assert(!CG_VehicleBody(&c)&&loads==3&&!cgVehicleBodies[4].skeleton);
 strcpy(cfg,"xmodel/test");assert(CG_VehicleBody(&c)&&loads==5&&registered==2);
 CG_VehicleBodiesReset();
 assert(!cgVehicleBodies[4].skeleton&&!cgVehicleBodies[4].handle);
 printf("PASS vehicle snapshot interpolation, pose submission, eight fences, resource reset and cancellation\n");
}
int main(int argc,char**argv){
 unsigned withBody=0,withGun=0,rows=0;
 synthetic();
 for(int i=1;i<argc;i++){
  centity_t c=car();
  c.currentState.origin2[0]=6;c.nextState.origin2[2]=8;
  c.currentState.cod1TurretAngles[1]=27;c.nextState.cod1TurretAngles[0]=-12;
  assert(strlen(argv[i])<sizeof(cfg));strcpy(cfg,argv[i]);
  int ok=CG_VehicleBody(&c);
  const cgVehicleBody_t*v=cgVehicleBodies+4;
  assert(v->skeleton&&!v->reported);
  if(v->body<0&&v->turret<0&&v->barrel<0)assert(!ok);
  else{
   assert(ok&&latest.boneCount==(int)v->skeleton->source.boneCount);
   withBody+=v->body>=0;withGun+=v->turret>=0&&v->barrel>=0;rows+=latest.boneCount;
  }
 }
 CG_VehicleBodiesReset();
 if(argc>1)printf("PASS %d v14 models, %u bodies, %u guns, %u submitted rows\n",argc-1,withBody,withGun,rows);
 return 0;
}
"""


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--asan", action="store_true")
    parser.add_argument("--models", type=Path)
    args = parser.parse_args()
    flags = ["/Od", "/Zi", "/fsanitize=address"] if args.asan else ["/O2"]
    with tempfile.TemporaryDirectory() as work:
        path = Path(work)
        for directory in ("xmodel", "xmodelparts"):
            (path / directory).mkdir()
        names = []
        if args.models:
            for directory in ("xmodel", "xmodelparts"):
                for src in (args.models / directory).iterdir():
                    if src.is_file() and src.name != "test":
                        (path / directory / src.name).write_bytes(src.read_bytes())
                        if directory == "xmodel":
                            names.append("xmodel/" + src.name)
            if not names:
                parser.error("no model inputs")
        model, parts = fixture()
        (path / "xmodel/test").write_bytes(model)
        (path / "xmodelparts/test").write_bytes(parts)
        wire = (ROOT / "src/game/bg_cod1_turret_actor_wire.h").read_text(encoding="utf-8")
        check = next(line for line in wire.splitlines() if line.startswith("static int C1TAW_Name("))
        (path / "test.c").write_text(TEST.replace("@NAME@", check), encoding="utf-8")
        subprocess.run(["cl", "/nologo", "/W3", "/std:c11", "/MT", "/fp:precise", *flags,
                        "/D_CRT_SECURE_NO_WARNINGS", "/I", ROOT / "src", "test.c",
                        "/link", "/incremental:no", "/stack:8388608"], cwd=path, check=True)
        subprocess.run([path / "test.exe", *sorted(names)], cwd=path, check=True)


if __name__ == "__main__":
    main()
