"""Check campaign inline-handle ownership across GSC collision changes."""
import argparse
from pathlib import Path
import subprocess
import tempfile

ROOT = Path(__file__).resolve().parents[2]
GAME = ROOT / "tools/source-revisions/campaign/src/game"

CHECK = r"""
#include <assert.h>
#include <math.h>
#include <stdio.h>
#include <stdint.h>
#include <stdlib.h>
#include <string.h>
#define COD1_GSC_TEST_WIP 1
#include "g_local.h"
#include "gsc_fixture.h"
#include "g_cod1_entity_host.h"
#include "g_cod1_r200_collision.h"

level_locals_t level;
gentity_t g_entities[MAX_GENTITIES];
vmCvar_t g_gametype,g_debugMove;
static GscEntityRef ref={29,166,1};
static int links,unlinks,fault,calls;
static int cod1EntityActive=1;
static uint64_t cod1EntityEpoch=29,cod1ActorSerial;
static uint32_t cod1EntityGeneration[MAX_GENTITIES];
static unsigned char cod1EntityRetired[MAX_GENTITIES],cod1ActorByEntity[MAX_GENTITIES],cod1SentientByEntity[MAX_GENTITIES];
@SAME@
qboolean G_Cod1MapEntities(void){return qtrue;}
int VectorCompare(const vec3_t a,const vec3_t b){return !memcmp(a,b,sizeof(vec3_t));}
void QDECL G_Printf(const char*fmt,...){abort();}
void trap_UnlinkEntity(gentity_t *e){
 assert(e==g_entities+ref.slot&&e->r.linked);e->r.linked=qfalse;unlinks++;
}
void trap_LinkEntity(gentity_t *e){
 assert(e==g_entities+ref.slot&&e->r.bmodel);
 e->s.solid=SOLID_BMODEL;e->r.linked=qtrue;e->r.linkcount++;links++;
 if(fault==3)e->s.modelindex&=255;
 if(fault==4)e->r.currentAngles[2]++;
 if(fault==5)cod1EntityGeneration[ref.slot]++;
}
static int Current(void *ctx){
 assert(ctx==&ref);calls++;
 if(fault==1&&calls==2)cod1EntityGeneration[ref.slot]++;
 if(fault==2&&calls==2)level.time++;
 return 1;
}
enum { C1_OWNER_CONNECT=2 };
static int AmmoCandidateOwned(const GscEntityRef*q){return 0;}
@AVAILABLE@
@ALLOWED@
@INLINE@
@THREAD@
@LINK@
#include "gsc_host/g_cod1_r200_collision_owner.inc"
#include <math.h>
@SETORIGIN@
@BRUSHORIGIN@
#define EntityValidate(ctx,r) G_Cod1EntitySameAllocation(r)
#define EntityError(dst,n,msg) snprintf(dst,n,"%s",msg)
#define EntityDiagnosticsEnabled() 0
#define G_Cod1ItemLifecycleOwns(q) 0
#define G_Cod1ItemLifecycleSetAngles(...) (abort(),0)
#define EntityPlayerAngles(...) (abort(),0)
#define G_Cod1ScriptHealthOwner(q) 0
#define G_Cod1ScriptHealthPose(...) (abort(),0)
#define G_Cod1TurretFactoryOwns(q) 0
#define G_Cod1TurretFactoryMovable(q) 0
#define G_Cod1TurretFactoryMove(...) (abort(),0)
#define cod1CarbineSpawn 0
#define cod1CarbineSpawnEpoch 0
#define G_Cod1GscTestCarbineSpawnAllowed(...) (abort(),0)
#define C1SM_ScriptHull(...) (abort(),0)
@SETANGLES@
#define ANGLES(q,a) EntitySetAngles(NULL,q,a,error,sizeof(error))
#include "g_cod1_r200_collision.inc"
static gentity_t* Init(int index,char *path){
 gentity_t *e=g_entities+ref.slot;
 memset(e,0,sizeof(*e));ref.generation++;level.time+=50;
 cod1EntityGeneration[ref.slot]=ref.generation;
 e->s.number=(int)ref.slot;e->inuse=qtrue;e->classname="script_brushmodel";
 e->s.eType=ET_MOVER;e->model=path;e->r.bmodel=e->r.linked=qtrue;
 e->s.modelindex=index;e->s.solid=SOLID_BMODEL;e->r.contents=CONTENTS_SOLID;
 e->s.eFlags=EF_NODRAW;e->r.currentOrigin[0]=1;e->r.currentAngles[2]=30;
 links=unlinks=calls=fault=0;
 return e;
}
int main(void){
 static const int ids[]={1,14,255,256,378,509,0,-1,510,511,512,65537};
 char path[40],error[192];
 g_gametype.integer=GT_SINGLE_PLAYER;level.num_entities=(int)ref.slot+1;
 for(unsigned i=0;i<sizeof(ids)/sizeof(*ids);++i){
  int id=ids[i],valid=i<6;
  snprintf(path,sizeof(path),"*%d",id);
  gentity_t *e=Init(id,path);
  assert(R200BrushShape(e)==valid&&EntityControlInlineModel(e)==valid);
  G_Cod1EntityLinkBrushBorn(&ref);
  assert(EntityLinkOwner(&ref)==valid);
  if(valid)assert(cod1EntityLinks[ref.slot].brushIndex==id&&EntityLinkBrushCurrent(&ref,e));
  assert(ScriptBrushThreadCurrent(&ref,ref.generation)==valid);
  assert(!G_Cod1ScriptBrushNonsolidOwned(&ref));
  assert(G_Cod1ScriptBrushNotSolid(&ref,level.time,error,sizeof(error),Current,&ref)==valid);
  if(!valid){
   assert(!G_Cod1ScriptBrushSolid(&ref,level.time,error,sizeof(error),Current,&ref));
   assert(!links&&!unlinks&&e->r.contents==CONTENTS_SOLID&&e->s.eFlags==EF_NODRAW);
   continue;
  }
  assert(links==1&&unlinks==1&&e->r.linked&&!e->r.contents&&e->s.solid==SOLID_BMODEL);
  assert(e->s.modelindex==id&&e->s.eFlags==(EF_NODRAW|EF_NONSOLID_BMODEL));
  assert(G_Cod1ScriptBrushNonsolidOwned(&ref)&&EntityLinkBrushCurrent(&ref,e));
  unsigned keep=cod1EntityGeneration[ref.slot];cod1EntityGeneration[ref.slot]++;
  assert(!G_Cod1ScriptBrushNonsolidOwned(&ref)&&!EntityLinkBrushCurrent(&ref,e));
  cod1EntityGeneration[ref.slot]=keep;
  cod1ActorByEntity[ref.slot]=1;
  assert(!EntityLinkBrushCurrent(&ref,e));
  cod1ActorByEntity[ref.slot]=0;
  assert(G_Cod1ScriptBrushNotSolid(&ref,level.time,error,sizeof(error),Current,&ref));
  assert(links==1&&unlinks==1);
  vec3_t pos={81,-72,23};
  e->s.pos.trType=TR_LINEAR;
  assert(EntityBrushOrigin(&ref,pos)&&links==2&&e->s.pos.trType==TR_STATIONARY);
  assert(e->r.currentAngles[2]==30&&G_Cod1ScriptBrushNonsolidOwned(&ref));
  pos[1]=INFINITY;assert(!EntityBrushOrigin(&ref,pos)&&links==2);pos[1]=0;
  cod1EntityLinks[ref.slot].parent.epoch=1;
  assert(!EntityBrushOrigin(&ref,pos)&&links==2);cod1EntityLinks[ref.slot].parent.epoch=0;
  GscEntityRef stale=ref;stale.generation++;
  assert(!G_Cod1ScriptBrushNonsolidOwned(&stale)&&!ScriptBrushThreadCurrent(&ref,stale.generation));
  e->s.modelindex=id>255?id&255:id+1;
  assert(!G_Cod1ScriptBrushNonsolidOwned(&ref)&&!EntityLinkBrushCurrent(&ref,e));
  e->s.modelindex=id;
  assert(G_Cod1ScriptBrushSolid(&ref,level.time,error,sizeof(error),Current,&ref));
  assert(links==3&&unlinks==1&&e->r.contents==CONTENTS_SOLID&&e->s.eFlags==EF_NODRAW);
  assert(!EntityBrushOrigin(&stale,pos)&&EntityBrushOrigin(&ref,pos)&&links==4);
  assert(e->r.contents==CONTENTS_SOLID&&e->s.eFlags==EF_NODRAW&&e->s.modelindex==id);
  assert(!G_Cod1ScriptBrushNonsolidOwned(&ref)&&EntityLinkBrushCurrent(&ref,e));
  vec3_t angles={-14.5f,304.75f,-7.125f};
  e->s.apos.trType=TR_LINEAR_STOP;e->s.apos.trTime=78;e->s.apos.trDuration=100;
  e->s.apos.trDelta[1]=80;
  e->s.pos.trType=TR_LINEAR;e->s.pos.trDelta[2]=30;
  trajectory_t moving=e->s.pos;
  assert(ANGLES(&ref,angles)&&links==5&&e->s.apos.trType==TR_STATIONARY);
  assert(!e->s.apos.trTime&&!e->s.apos.trDuration&&!e->s.apos.trDelta[1]);
  assert(VectorCompare(angles,e->s.apos.trBase)&&VectorCompare(angles,e->s.angles)&&
         VectorCompare(angles,e->r.currentAngles)&&!memcmp(&moving,&e->s.pos,sizeof(moving)));
  assert(VectorCompare(pos,e->r.currentOrigin)&&e->s.modelindex==id&&
         e->s.eFlags==EF_NODRAW&&e->r.contents==CONTENTS_SOLID);
  assert(!ANGLES(&stale,angles)&&!ANGLES(&ref,NULL));
  angles[2]=NAN;assert(!ANGLES(&ref,angles));angles[2]=17;
  cod1EntityLinks[ref.slot].parent.epoch=1;assert(!ANGLES(&ref,angles));
  cod1EntityLinks[ref.slot].parent.epoch=0;
  e->r.linked=qfalse;assert(!ANGLES(&ref,angles));e->r.linked=qtrue;
  e->s.modelindex++;assert(!ANGLES(&ref,angles));e->s.modelindex--;
  assert(links==5&&e->r.currentAngles[2]==-7.125f);
  assert(G_Cod1ScriptBrushNotSolid(&ref,level.time,error,sizeof(error),Current,&ref));
  assert(ANGLES(&ref,angles)&&links==7&&!e->r.contents&&G_Cod1ScriptBrushNonsolidOwned(&ref));
  assert(VectorCompare(angles,e->r.currentAngles)&&!memcmp(&moving,&e->s.pos,sizeof(moving)));
  fault=i&1?4:5;
  assert(!ANGLES(&ref,angles)&&links==8);
 }
 for(int n=1;n<=3;n++){
  gentity_t *e=Init(378,"*378");fault=n;
  assert(!G_Cod1ScriptBrushNotSolid(&ref,level.time,error,sizeof(error),Current,&ref));
  assert(!G_Cod1ScriptBrushNonsolidOwned(&ref));
  if(n<3)assert(!links&&!unlinks&&e->s.modelindex==378);
  else assert(links==1&&unlinks==1&&e->s.modelindex==122&&!ScriptBrushThreadCurrent(&ref,ref.generation));
 }
 puts("PASS 6 script brush ownership round trips, 6 rejected handles and 3 changed owner/time/link refusals");
 return 0;
}
"""


def extract(name, function, prefix="static int "):
    text = (GAME / "gsc_host" / name).read_text(encoding="utf-8")
    start = text.index(prefix + function + "(")
    return text[start:text.index("\n}", start) + 2]


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--asan", action="store_true")
    args = parser.parse_args()
    code = CHECK.replace("@INLINE@", extract("g_cod1_entity_host.c", "EntityControlInlineModel"))
    code = code.replace("@THREAD@", extract("g_cod1_script_thread_authority.inc", "ScriptBrushThreadCurrent"))
    code = code.replace("@SAME@", extract("g_cod1_entity_host.c", "G_Cod1EntitySameAllocation", "int "))
    registry = "g_cod1_actor_registry.inc"
    code = code.replace("@AVAILABLE@", extract(registry, "ActorMapAvailable"))
    code = code.replace("@ALLOWED@", extract(registry, "ActorOwnerAllowed"))
    filename = "g_cod1_entity_links.inc"
    links = (GAME / "gsc_host" / filename).read_text(encoding="utf-8")
    fields = [line for line in links.splitlines() if line.endswith("} C1EntityLink;")]
    assert len(fields) == 1
    fields += ["static C1EntityLink cod1EntityLinks[MAX_GENTITIES];",
               links[links.index("static int EntityLinkSame("):links.index("static int ScriptMotionParent(")],
               extract(filename, "G_Cod1EntityLinkBrushBorn", "void "),
               extract(filename, "EntityLinkBrushCurrent")]
    fields.append(next(line for line in links.splitlines() if line.startswith("static int ScriptMotionParent(")))
    code = code.replace("@LINK@", "\n".join(fields))
    source = (GAME / "g_utils.c").read_text(encoding="utf-8")
    a = source.index("void G_SetOrigin(")
    code = code.replace("@SETORIGIN@", source[a:source.index("\n}",a)+2])
    a = source.index("void G_SetAngle(")
    code = code.replace("@BRUSHORIGIN@", "\n".join([
        source[a:source.index("\n}", a)+2], extract(filename, "EntityBrushPose"),
        extract(filename, "EntityBrushOrigin")]))
    code = code.replace("@SETANGLES@", extract("g_cod1_entity_host.c", "EntitySetAngles"))
    with tempfile.TemporaryDirectory() as work:
        path = Path(work)
        (path / "target.c").write_text(code, encoding="utf-8")
        flags = ["/Od", "/fsanitize=address", "/Zi"] if args.asan else ["/O2", "/fp:precise"]
        subprocess.run(["cl", "/nologo", "/W3", "/MT", "/std:c11", *flags,
                        "/I" + str(GAME / "cod1_gsc"), "/I" + str(GAME),
                        "/I" + str(ROOT / "src/game/cod1_gsc"), "/I" + str(ROOT / "src/game"),
                        "/I" + str(ROOT / "src/qcommon"), "target.c", "/link",
                        "/incremental:no"], check=True, cwd=path)
        subprocess.run([path / "target.exe"], check=True, cwd=path)


if __name__ == "__main__":
    main()
