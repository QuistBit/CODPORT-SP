"""Exercise linked rotation scripts and the actual GAME trajectory transitions."""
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
void QDECL Com_Error(int code,const char*error,...){abort();}
void __cdecl G_Printf(const char*fmt,...){(void)fmt;}
static GscSession *session;
static uint64_t id,cod1EntityEpoch=51;
static int scenario,links,calls,rotations,moves,writes,valid=1,parented;
static GscEntityRef owner={51,17,6};
level_locals_t level;
gentity_t g_entities[MAX_GENTITIES];
vmCvar_t g_debugMove;
static int cert(uint64_t n){return n==51&&valid;}
static int YawMap(void){return cert(cod1EntityEpoch);}
static int ActorRefEqual(const GscEntityRef*a,const GscEntityRef*b){
 return a->epoch==b->epoch&&a->slot==b->slot&&a->generation==b->generation;
}
static int G_Cod1EntitySameAllocation(const GscEntityRef*r){return valid&&ActorRefEqual(&owner,r);}
static int ActorOwnerAllowed(const GscEntityRef*r,int unused){return G_Cod1EntitySameAllocation(r);}
static int G_Cod1EntityCapture(gentity_t*e,GscEntityRef*r){assert(e==g_entities+17);*r=owner;return valid;}
static int ScriptMotionParent(const GscEntityRef*e){return parented;}
void trap_LinkEntity(gentity_t*e){assert(e==g_entities+17);links++;}
static int G_Cod1GscTestEntityEvent(gentity_t*e,const char*name){
 char err[512]={0};int w=0;
 assert(e==g_entities+17);
 if(!strcmp(name,"rotatedone"))rotations++;
 else {assert(scenario>=18&&!strcmp(name,"movedone"));moves++;}
 assert(gsc_session_notify_entity(session,id,&owner,name,&w,err,sizeof(err))&&w==1);
 return 1;
}
@GAME@
static int invoke(void*u,const GscYawMotionRequest*q,char*err,size_t n,int(*current)(void*),void*c){
 int ok;
 assert(ActorRefEqual(&owner,&q->entity)&&current(c));
 cod1YawGuard.active=1;
 if(q->method==COD1_ROTATE_VELOCITY||q->method==COD1_ROTATE_PITCH)ok=ScriptRotationInvoke(q,current,c);
 else ok=ScriptMotionInvoke(q,current,c);
 cod1YawGuard.active=0;
 calls++;
 return ok;
}
static int lookup(void*u,const char*a,const char*b,GscEntityRef*e,int*f,char*m,size_t n){*e=owner;*f=1;return 1;}
static int entity_write(void*u,const GscEntityRef*e,const float*p,char*m,size_t n){
 assert(ActorRefEqual(&owner,e)&&!writes&&p[2]==4);
 if(scenario==18)assert(calls==5&&rotations==2&&moves==3);
 else if(scenario==19)assert(calls==2&&moves==1&&!rotations);
 else assert(calls==2&&rotations==2&&!moves);
 ++writes;return 1;
}
static int current_entity(void*u,const GscEntityRef*e){return G_Cod1EntitySameAllocation(e);}
static int player(void*u,const GscPlayerNativeRequest*q,GscPlayerNativeResult*r,char*err,size_t n,int(*f)(void*),void*c){abort();return 0;}
static int gate(void*u,uint64_t id,int t,int kind,int phase,int*on,char*e,size_t n){*on=0;return 1;}
static int console_emit_test(void*u,uint64_t id,int t,const GscConsoleEvent*v,char*e,size_t n){abort();return 0;}
static int fog(void*u,uint64_t id,int now,const GscFogEvent*e){abort();return 0;}
static int script(void*u,const char*path,GscSessionSource*src,char*err,size_t n){
 const char*text=NULL;
 static char buf[480];
 if(!strcmp(path,"maps/velocity.gsc"))text="main(){e=getent(\"leaf\",\"targetname\");e maps\\turn::run();}";
 if(!strcmp(path,"maps/turn.gsc")){
  const char*args[]={"(0,120,0),1,0.25,0.25","(0,120,0),1,0,0","(0,120,0),1,0.5",
     "(0,120,0),1,0,0.5","(0,120,0),1,0.5,0.5","(0,120,0),1,0,0,\"unused\"",
     "(0,120,0),1,0,1","(0,120,0),1,1","(0,120,0),1,0.25,0.25",
     "(0,120,0),1,-1","(0,120,0),1,0,-1","(0,120,0),1,0.75,0.5","(0,120,0),0",
     "(0,120,0),1,\"a\"","(0,120,0),1,0,\"a\"","0,1","(0,120,0)","0,0"};
  if(scenario==18)text="run(){self moveX(30,0.5,0.25);self rotatePitch(-60,0.25);"
    "self waittill(\"rotatedone\");self waittill(\"movedone\");"
    "self moveY(-12,0.25,0,0.25);self waittill(\"movedone\");"
    "self moveZ(16,0.5,0.25,0.25);self waittill(\"movedone\");"
    "self rotatePitch(15,0.25,0,0,\"unused\");self waittill(\"rotatedone\");self setorigin((2,3,4));}";
  else if(scenario==19)text="run(){self moveX(120,1);wait 0.25;self moveZ(20,0.25);"
    "self waittill(\"movedone\");self setorigin((2,3,4));}";
  else if(scenario>=20){
   const char*bad[]={"moveX((1,2,3),1)","moveZ(1,0)","moveY(2,1,-1)",
       "rotatePitch(0,1,1,1)","rotatePitch(\"a\",1)","moveZ(2,1,0,\"bad\")","moveX(1)"};
   snprintf(buf,sizeof(buf),"run(){self %s;}",bad[scenario-20]);text=buf;
  }else{
  snprintf(buf,sizeof(buf),"run(){self rotateVelocity(%s);self waittill(\"rotatedone\");"
    "self rotateVelocity((0,-80,0),0.25);self waittill(\"rotatedone\");self setorigin((2,3,4));}",args[scenario]);
  text=buf;
  }
 }
 if(!text)return 0;
 src->data=text;src->size=strlen(text);src->token=NULL;return 1;
}
static void release(void*u,const GscSessionSource*s){}
static void trial(int stack,int bad){
 char error[512]={0};
 GscSessionHost source={1,NULL,script,release,fog};
 GscEntityHost entities={NULL,lookup,entity_write,current_entity};
 GscEntityAccessHost access={0};
 GscEntityControlHost controls={0};
 GscSessionConsoleHost console={NULL,gate,console_emit_test,console_emit_test};
 GscPlayerNativeHost p={NULL,player};
 GscYawMotionHost h={NULL,invoke};
 GscMapExecutionCertificate map={51,cert};
 GscSession*s;
 gentity_t*e=g_entities+17;
 int ok,t;
 scenario=bad;calls=links=writes=rotations=moves=0;parented=(bad==17);
 controls.setorigin=entity_write;
 memset(e,0,sizeof(*e));memset(scriptMotion,0,sizeof(scriptMotion));
 e->s.number=17;e->classname="script_brushmodel";e->r.currentAngles[YAW]=10;
 if(bad>=18){
  e->r.currentAngles[PITCH]=15;
  VectorSet(e->r.currentOrigin,10,-5,7);
  e->classname=bad==18?"script_model":"script_origin";
 }
 level.time=500;level.num_entities=18;
 if(bad==8){
  e->s.apos.trType=TR_LINEAR_STOP;e->s.apos.trTime=0;e->s.apos.trDuration=1000;
  e->s.apos.trDelta[YAW]=80;
 }
 session=s=gsc_session_create_with_dynamic_randomfloat(&source,&entities,&access,&controls,
   NULL,NULL,NULL,NULL,NULL,NULL,&console,NULL,NULL,NULL,NULL,NULL,NULL,NULL,NULL,NULL,NULL,NULL,
   NULL,NULL,NULL,NULL,NULL,NULL,NULL,NULL,NULL,error,sizeof(error));
 #define MUST(call) do{if(!(call)){fprintf(stderr,"%s mode=%d case=%d t=%d %s\n",#call,stack,bad,level.time,error);abort();}}while(0)
 MUST(s&&gsc_session_select_r198_execution(s,&p,error,sizeof(error)));
 MUST(gsc_session_select_root_map(s,&map,error,sizeof(error)));
 MUST(gsc_session_select_r216_yaw(s,&h,error,sizeof(error)));
 MUST(gsc_session_select_map_moveto(s,error,sizeof(error)));
 ok=gsc_session_load(s,"maps/velocity.gsc",1,&id,error,sizeof(error));
 if(bad==16||bad==26)MUST(!ok&&!calls&&error[0]);
 else{
  MUST(ok);
  if(stack)MUST(gsc_session_select_stack_vm(s,id,error,sizeof(error)));
  ok=gsc_session_start(s,id,level.time,error,sizeof(error));
  if(bad==18||bad==19){
   int length=bad==18?1500:500;
   MUST(ok);
   for(t=50;t<=length;t+=50){
    level.previousTime=level.time;level.time+=50;
    MUST(G_Cod1ScriptMotionFrame(e)==1);
    if(bad==18){
     MUST(moves==(t>=500)+(t>=750)+(t>=1250));
     MUST(rotations==(t>=250)+(t>=1500));
     if(t==250)MUST(fabsf(e->r.currentOrigin[0]-20)<0.001f);
     if(t>=500)MUST(e->r.currentOrigin[0]==40);
     if(t>=750)MUST(e->r.currentOrigin[1]==-17);
     if(t==1000)MUST(fabsf(e->r.currentOrigin[2]-15)<0.001f);
     if(t>=1250)MUST(e->r.currentOrigin[2]==23);
     if(t>=250&&t<=1250)MUST(fabsf(e->r.currentAngles[PITCH]+45)<0.01f);
     if(t==1500)MUST(fabsf(e->r.currentAngles[PITCH]+30)<0.012f);
    }else{
     MUST(!rotations&&moves==(t==500));
     if(t>=250)MUST(fabsf(e->r.currentOrigin[0]-40)<0.001f);
     if(t==500)MUST(e->r.currentOrigin[1]==-5&&e->r.currentOrigin[2]==27);
    }
    MUST(gsc_session_advance(s,id,level.time,error,sizeof(error)));
    MUST(writes==(t==length));
   }
   MUST(!G_Cod1ScriptMotionFrame(e)&&e->s.pos.trType==TR_STATIONARY&&e->s.apos.trType==TR_STATIONARY);
  }else if(bad==17)MUST(ok&&calls==1&&!links&&!rotations);
  else if(bad>=9)MUST(!ok&&calls==1&&!links&&!rotations&&!moves&&error[0]&&e->s.apos.trType==TR_STATIONARY&&e->s.pos.trType==TR_STATIONARY);
  else{
   int ramp[]={250,0,500,0,500,0,0,1000,250};
   int brake[]={250,0,0,500,500,0,1000,0,250};
   float a=ramp[bad],b=brake[bad],base=bad==8?40.0f:10.0f;
   MUST(ok&&calls==1&&links==1&&e->r.currentAngles[YAW]==base);
   for(t=50;t<=1250;t+=50){
    float angle=base;
    if(t<a)angle+=0.12f*t*t/(2*a);
    else if(t<1000-b)angle+=0.12f*(t-a/2);
    else if(t<1000)angle+=0.12f*(1000-(a+b)/2-(1000-t)*(1000-t)/(2*b));
    else angle+=0.12f*(1000-(a+b)/2)-0.08f*(t-1000);
    level.previousTime=level.time;level.time+=50;
    MUST(G_Cod1ScriptMotionFrame(e)==1);
    MUST(fabsf(e->r.currentAngles[YAW]-angle)<0.012f);
    MUST(rotations==(t<1000?0:t<1250?1:2));
    MUST(gsc_session_advance(s,id,level.time,error,sizeof(error)));
    MUST(calls==(t<1000?1:2)&&writes==(t==1250));
   }
   MUST(!G_Cod1ScriptMotionFrame(e)&&e->s.apos.trType==TR_STATIONARY);
  }
 }
 MUST(gsc_session_destroy(s,error,sizeof(error)));
 #undef MUST
}
int main(void){
 for(int stack=0;stack<=1;stack++){
  for(int bad=0;bad<=26;bad++)trial(stack,bad);
  printf("PASS mode=%d 9 rotations, simultaneous pitch and XYZ, 265 frames, interrupted, parented, 15 refusals\n",stack);
 }
 return 0;
}
"""


def source():
    def function(text, start):
        a = text.index(start)
        return text[a:text.index("\n}", a) + 2] + "\n"

    game = ROOT / "src/game"
    math = (game / "q_math.c").read_text(encoding="utf-8")
    bg = (CAMPAIGN / "src/game/bg_misc.c").read_text(encoding="utf-8")
    host = game / "gsc_host"
    yaw = (host / "g_cod1_yaw_motion.inc").read_text(encoding="utf-8")
    motion = (host / "g_cod1_roll_motion.inc").read_text(encoding="utf-8")
    code = function(math, "vec_t VectorNormalize2(") + function(math, "vec_t VectorLength(")
    code += function(bg, "static int BG_Cod1YawSample(")
    code += function(bg, "void BG_EvaluateTrajectory(")
    code += yaw[yaw.index("static struct {int active,cancelled;"):yaw.index("/* GAME 39E40")]
    code += yaw[yaw.index("typedef struct {\n    GscEntityRef owner;"):yaw.index("static int ScriptMotionParent(")]
    for name in ("ScriptMoveToPlan", "ScriptMoveToInvoke", "ScriptMotionInvoke"):
        code += function(yaw, "static int " + name + "(")
    code += motion + function(yaw, "int G_Cod1ScriptMotionFrame(")
    assert "request.method==COD1_ROTATE_PITCH" in yaw
    assert "request.method==COD1_ROTATE_VELOCITY)?ScriptRotationInvoke" in yaw
    return CHECK.replace("@GAME@", code)


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--asan", action="store_true")
    flags = ["/Od", "/Zi", "/fsanitize=address"] if parser.parse_args().asan else ["/O2"]
    with tempfile.TemporaryDirectory() as work:
        path = Path(work)
        stage(path)
        (path / "velocity.c").write_text(source(), encoding="utf-8")
        subprocess.run(["cl", "/nologo", "/W3", "/MT", "/std:c11", "/Gy", "/Gw", *flags,
                        "/D_CRT_SECURE_NO_WARNINGS", "/Isrc/game", "/Isrc/game/cod1_gsc",
                        "/I", CAMPAIGN / "src/game", "/I", ROOT / "src/game", "/I", ROOT / "src/qcommon",
                        "velocity.c", "src/game/cod1_gsc/gsc_fixture.c", "src/game/cod1_gsc/gsc_session.c",
                        "src/game/cod1_gsc/gsc_native_imports.c",
                        "/link", "/opt:ref", "/incremental:no", "/stack:8388608"], cwd=path, check=True)
        subprocess.run([path / "velocity.exe"], cwd=path, check=True)


if __name__ == "__main__":
    main()
