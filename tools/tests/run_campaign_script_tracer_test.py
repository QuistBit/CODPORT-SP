"""Pass two module calls through the scene host, GAME event and CGAME consumer."""
import argparse
from pathlib import Path
import subprocess
import tempfile

from run_campaign_vehicle_event_test import ROOT, CAMPAIGN, stage

CHECK = r"""
#include <assert.h>
#include <stdio.h>
#include <math.h>
#include "g_local.h"
#include "gsc_fixture.h"
#include "gsc_session.h"
void __cdecl G_Printf(const char*fmt,...){(void)fmt;}
static int fault,live,attempts,links,dropped,retired;
static int cert(uint64_t n){return n==41&&live;}
static GscSession *gscTestSession;
static uint64_t gscTestId;
static int gscTestBusy=1,gscTestEntityMode=43,gscTestStopRequested,gscTestCompleted;
level_locals_t level;
gentity_t g_entities[MAX_GENTITIES];
static uint64_t G_Cod1EntityMapEpoch(void){return 41;}
static int GscTestModuleReadCurrent(void){return fault!=7;}
static int G_Cod1EntitySameAllocation(const GscEntityRef*r){
 return r->epoch==41&&r->slot==420&&r->generation==15&&!retired;
}
static gentity_t *TurretShotAllocate(const float point[3],GscEntityRef *out){
 gentity_t *e=g_entities+420;
 attempts++;
 if(fault==3)return NULL;
 *out=(GscEntityRef){41,420,15};
 memset(e,0,sizeof(*e));e->s.number=420;e->r.svFlags=SVF_NOCLIENT;
 VectorCopy(point,e->s.pos.trBase);
 if(fault==4)live=0;
 return e;
}
static void TurretShotDrop(const GscEntityRef *r){if(G_Cod1EntitySameAllocation(r))dropped++;}
void trap_LinkEntity(gentity_t *e){
 assert(e==g_entities+420&&!(e->r.svFlags&SVF_NOCLIENT));
 assert(e->s.eType==ET_EVENTS+EV_BULLET&&e->s.otherEntityNum==ENTITYNUM_WORLD);
 assert(e->s.pos.trBase[0]==0.125f&&e->s.pos.trBase[1]==12&&e->s.pos.trBase[2]==-8);
 assert(e->s.origin2[0]==820.125f&&e->s.origin2[1]==12&&e->s.origin2[2]==-8);
 if(fault==5)retired=1;
 if(fault==6)level.framenum++;
 links++;
}
#include "gsc_host/g_cod1_script_tracer.inc"
@DISPATCH@

enum {LE_MOVING_TRACER=90};
typedef struct {int leType,startTime,endTime;trajectory_t pos;} localEntity_t;
static localEntity_t visual;
static int draws,draw,spawned;
static int next(void){return draws++?9:draw;}
static localEntity_t *CG_AllocLocalEntity(void){spawned++;return &visual;}
static struct {int cod1MapEntities;}cgs={1};
static struct {int time,frametime;}cg={1000,20};
static struct {float value;}cg_tracerChance={0.5f},cg_tracerLength={300},cg_tracerSpeed={5200};
@NORMALIZE@
#define rand next
@CLIENT@
#undef rand
static void present(void){
 entityState_t e=g_entities[420].s;
 spawned=draws=0;draw=16384;
 CG_Cod1ScriptTracer(&e);assert(!spawned&&draws==1);
 draws=0;draw=16383;CG_Cod1ScriptTracer(&e);
 assert(spawned==1&&draws==2&&visual.leType==LE_MOVING_TRACER);
 assert(visual.startTime==996&&visual.endTime==1096&&visual.pos.trTime==996&&visual.pos.trType==TR_LINEAR);
 assert(!memcmp(e.pos.trBase,visual.pos.trBase,12)&&visual.pos.trDelta[0]==5200&&!visual.pos.trDelta[1]&&!visual.pos.trDelta[2]);
 /* A shorter segment is still an explicit tracer. No distance cutoff or muzzle relocation. */
 e.origin2[0]=40.125f;cg.frametime=0;draws=0;
 CG_Cod1ScriptTracer(&e);
 assert(spawned==2&&draws==1&&visual.startTime==1000&&visual.endTime==1050);
 draws=0;cg_tracerChance.value=0;draw=0;CG_Cod1ScriptTracer(&e);assert(draws==1&&spawned==2);
 cg_tracerChance.value=.5f;cg.frametime=20;
 e.otherEntityNum=1;CG_Cod1ScriptTracer(&e);
 e.otherEntityNum=ENTITYNUM_WORLD;e.eType=ET_PLAYER;CG_Cod1ScriptTracer(&e);
 e.eType=ET_EVENTS+EV_BULLET;cgs.cod1MapEntities=0;CG_Cod1ScriptTracer(&e);
 cgs.cod1MapEntities=1;e.origin2[0]=NAN;CG_Cod1ScriptTracer(&e);
 assert(draws==1&&spawned==2);
}
static int lookup(void*u,const char*a,const char*b,GscEntityRef*e,int*f,char*m,size_t n){abort();return 0;}
static int entity_write(void*u,const GscEntityRef*e,const float*p,char*m,size_t n){abort();return 0;}
static int valid(void*u,const GscEntityRef*e){abort();return 0;}
static int player(void*u,const GscPlayerNativeRequest*q,GscPlayerNativeResult*r,char*err,size_t n,int(*f)(void*),void*c){abort();return 0;}
static int gate(void*u,uint64_t id,int t,int kind,int phase,int*on,char*e,size_t n){*on=0;return 1;}
static int console_emit_test(void*u,uint64_t id,int t,const GscConsoleEvent*v,char*e,size_t n){abort();return 0;}
static int fog(void*u,uint64_t id,int now,const GscFogEvent*e){abort();return 0;}
static int script(void*u,const char*path,GscSessionSource*src,char*err,size_t n){
 const char*text=NULL;
 if(!strcmp(path,"maps/tracer.gsc")){
  text="main(){maps\\shared::show((0.125,12,-8));wait .05;maps\\shared::show((0.125,12,-8));}";
  if(fault==1)text="main(){bulletTracer(1,(2,3,4));}";
  if(fault==2)text="main(){bulletTracer((1,2,3),undefined);}";
  if(fault==8)text="main(){bulletTracer(1,2);} bulletTracer(a,b){return;}";
  if(fault==9)text="main(){bulletTracer((1,2,3));}";
  if(fault==10)text="main(){x=bulletTracer((0,0,0),(2,3,4));}";
 }
 if(!strcmp(path,"maps/shared.gsc"))text="show(from){bulletTracer(from,(820.125,12,-8),33);}";
 if(!text)return 0;
 src->data=text;src->size=strlen(text);src->token=NULL;return 1;
}
static void release(void*u,const GscSessionSource*s){}
static void trial(int stack,int bad){
 char error[512]={0};
 GscSessionHost source={1,NULL,script,release,fog};
 GscEntityHost entities={NULL,lookup,entity_write,valid};
 GscEntityAccessHost access={0};
 GscEntityControlHost controls={0};
 GscSessionConsoleHost console={NULL,gate,console_emit_test,console_emit_test};
 GscPlayerNativeHost p={NULL,player};
 GscMapExecutionCertificate map={41,cert};
 GscSession*s;
 int ok;
 fault=bad;attempts=links=dropped=retired=0;live=1;level.time=700;level.framenum=20;
 controls.setorigin=entity_write;
 s=gscTestSession=gsc_session_create_with_dynamic_randomfloat(&source,&entities,&access,&controls,
   NULL,NULL,NULL,NULL,NULL,NULL,&console,NULL,NULL,NULL,NULL,NULL,NULL,NULL,NULL,NULL,NULL,NULL,
   NULL,NULL,NULL,NULL,NULL,NULL,NULL,NULL,NULL,error,sizeof(error));
 #define MUST(call) do{if(!(call)){fprintf(stderr,"%s stack=%d case=%d %s\n",#call,stack,bad,error);abort();}}while(0)
 MUST(s&&gsc_session_select_r198_execution(s,&p,error,sizeof(error)));
 MUST(!gsc_session_select_scene_commands(s,&gscSceneHost,error,sizeof(error)));
 MUST(gsc_session_select_root_map(s,&map,error,sizeof(error)));
 if(fault!=11)MUST(gsc_session_select_scene_commands(s,&gscSceneHost,error,sizeof(error)));
 ok=gsc_session_load(s,"maps/tracer.gsc",1,&gscTestId,error,sizeof(error));
 if(bad>=9)MUST(!ok&&!attempts&&error[0]);
 else{
  MUST(ok);
  if(stack)MUST(gsc_session_select_stack_vm(s,gscTestId,error,sizeof(error)));
  ok=gsc_session_start(s,gscTestId,level.time,error,sizeof(error));
  if(!bad){
   MUST(ok&&attempts==1&&links==1);
   level.time+=50;level.framenum++;
   MUST(gsc_session_advance(s,gscTestId,level.time,error,sizeof(error))&&attempts==2&&links==2);
   present();
  }else if(bad==8)MUST(ok&&!attempts);
  else{
   MUST(!ok&&attempts==(bad>=3&&bad<=6)&&links==(bad==5||bad==6)&&error[0]);
   MUST(dropped==(bad==4||bad==6));
  }
 }
 MUST(gsc_session_destroy(s,error,sizeof(error)));
 #undef MUST
}
int main(void){
 for(int stack=0;stack<=1;stack++){
  for(int bad=0;bad<=11;bad++)trial(stack,bad);
  printf("PASS mode=%d linked tracer, snapshot fields, chance, motion, shadow, 10 refusals\n",stack);
 }
 return 0;
}
"""


def source():
    game = CAMPAIGN / "src/game"
    host = (game / "gsc_host/g_cod1_gsc_test.c").read_text(encoding="utf-8")
    a = host.rindex("typedef struct {", 0, host.index("} GscSceneCall;"))
    code = CHECK.replace("@DISPATCH@", host[a:host.index("static int GscTestBadplace(", a)])
    event = (game.parent / "cgame/cg_event.c").read_text(encoding="utf-8")
    assert "CG_Cod1ScriptTracer(es);" in event
    a = event.index("static void CG_Cod1ScriptTracer(")
    code = code.replace("@CLIENT@", event[a:event.index("\n}", a) + 2])
    math = (ROOT / "src/game/q_math.c").read_text(encoding="utf-8")
    a = math.index("vec_t VectorNormalize( vec3_t v ) {")
    return code.replace("@NORMALIZE@", math[a:math.index("\n}", a) + 2])


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--asan", action="store_true")
    flags = ["/Od", "/Zi", "/fsanitize=address"] if parser.parse_args().asan else ["/O2"]
    with tempfile.TemporaryDirectory() as work:
        path = Path(work)
        stage(path)
        (path / "tracer.c").write_text(source(), encoding="utf-8")
        subprocess.run(["cl", "/nologo", "/W3", "/MT", "/std:c11", "/Gy", "/Gw", *flags,
                        "/D_CRT_SECURE_NO_WARNINGS", "/Isrc/game", "/Isrc/game/cod1_gsc",
                        "/I", CAMPAIGN / "src/game", "/I", ROOT / "src/game", "/I", ROOT / "src/qcommon",
                        "tracer.c", "src/game/cod1_gsc/gsc_fixture.c", "src/game/cod1_gsc/gsc_session.c",
                        "src/game/cod1_gsc/gsc_native_imports.c",
                        "/link", "/opt:ref", "/incremental:no", "/stack:8388608"], cwd=path, check=True)
        subprocess.run([path / "tracer.exe"], cwd=path, check=True)


if __name__ == "__main__":
    main()
