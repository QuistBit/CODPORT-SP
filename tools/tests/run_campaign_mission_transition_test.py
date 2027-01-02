"""Exercise ordinary map completion and the RoQ hand-off without running a map."""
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
static GscSession *gscTestSession;
static uint64_t gscTestId;
static int scenario,gscTestStopRequested,gscTestCompleted,gscTestEntityMode=43;
static int valid_map,cheats,paused,numCommands,serverCommands,cvars;
static char queued[256],nextmap[MAX_STRING_CHARS],last[160];
static gclient_t client;
static struct {int native;} gscCampaignOwner47={1};
level_locals_t level;
vmCvar_t g_gametype,g_reloading;
gentity_t g_entities[MAX_GENTITIES];
static int cert(uint64_t n){return n==41&&valid_map;}
static int G_Cod1MapEntities(void){return valid_map;}
static uint64_t G_Cod1EntityMapEpoch(void){return valid_map?41:0;}
static int GscTestModuleReadCurrent(void){return valid_map;}
static int G_Cod1EntityCapture(gentity_t *p,GscEntityRef*r){
 assert(p==g_entities);*r=(GscEntityRef){41,0,3};return valid_map;
}
static int G_Cod1EntitySameAllocation(const GscEntityRef*r){return cert(r->epoch)&&!r->slot&&r->generation==3;}
static void GscTestError(char*e,size_t n,const char*m){if(n)snprintf(e,n,"%s",m);}
static void GscTestFailureCancel(void){}
int Q_stricmp(const char*a,const char*b){return _stricmp(a,b);}
char *QDECL va(char*fmt,...){
 static char buf[128];va_list ap;
 va_start(ap,fmt);vsnprintf(buf,sizeof(buf),fmt,ap);va_end(ap);return buf;
}
int trap_FS_FOpenFile(const char*s,fileHandle_t*f,fsMode_t mode){
 assert(mode==FS_READ&&!strcmp(s,"video/finale.roq"));
 if(scenario==10)return -1;
 *f=31;return 160;
}
void trap_FS_FCloseFile(fileHandle_t f){assert(f==31);}
int trap_Cvar_VariableIntegerValue(const char*k){
 if(!strcmp(k,"g_reloading"))return g_reloading.integer;
 if(!strcmp(k,"sv_cheats"))return cheats;
 assert(!strcmp(k,"cl_paused"));return paused;
}
void trap_Cvar_VariableStringBuffer(const char*k,char*out,int n){
 assert(!strcmp(k,"nextmap"));snprintf(out,n,"%s",nextmap);
}
void trap_Cvar_Set(const char*k,const char*v){
 if(!strcmp(k,"nextmap")){strcpy(nextmap,v);return;}
 assert(!strcmp(k,"g_reloading"));g_reloading.integer=atoi(v);
}
void trap_SendConsoleCommand(int when,const char*command){
 assert(when==EXEC_APPEND);++numCommands;strcpy(queued,command);
}
void trap_SendServerCommand(int slot,const char*s){
 assert(slot==-1);strcpy(last,s);++serverCommands;
 if(serverCommands==1)assert(!strcmp(s,"scr_fade 1 1000 750"));
 if(serverCommands==2)assert(!strcmp(s,"snd_fade 0 1000"));
 if(scenario==11&&serverCommands==1)valid_map=0;
}
@MISSION@
/* This diagnostic profile has no paired server. */
static int GscCarryCapture(const GscChangeLevel *p){assert(p->persistent&&scenario==8);return 0;}
static int fail(void*u,uint64_t id,int t,const GscMissionEvent*q,char*e,size_t n){abort();return 0;}
static int setvar(void*u,uint64_t id,int t,const GscCvarEvent*q,char*e,size_t n){
 assert(id==gscTestId&&t==50&&!strcmp(q->name,"nextmap"));
 assert(q->phase==(cvars?GSC_CVAR_SET:GSC_CVAR_REGISTER));
 if(++cvars==2)trap_Cvar_Set(q->name,q->value);
 return 1;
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
 if(!strcmp(path,"maps/finish.gsc"))text="main(){wait .05;maps\\end::finish();}";
 if(!strcmp(path,"maps/end.gsc")){
  text="finish(){setcvar(\"nextmap\",\"map titles\");cinematic(\"finale.roq\");}";
  if(scenario==1||scenario==12)text="finish(){missionSuccess(\"next_level\",false);}";
  if(scenario==2)text="finish(){changeLevel(\"next_level\",false);}";
  if(scenario==3)text="finish(){cinematic(\"../other.roq\");}";
  if(scenario==4)text="finish(){cinematic(123);}";
  if(scenario==5)text="finish(){cinematic(\"finale.roq\",1);}";
  if(scenario==6)text="finish(){cinematic(123);}";
  if(scenario==7)text="finish(){cinematic(123);}cinematic(x){return;}";
  if(scenario==8)text="finish(){missionSuccess(\"next_level\",true);}";
  if(scenario==9)text="finish(){setcvar(\"nextmap\",\"map a;b\");cinematic(\"finale.roq\");}";
  if(scenario==14)text="finish(){cinematic(\"bad name.roq\");}";
  if(scenario==15)text="finish(){x=cinematic(\"finale.roq\");}";
  if(scenario==16)text="finish(){missionSuccess(\"not a map\",false);}";
 }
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
 GscSessionMissionHost mission={NULL,GscTestMissionGate,GscTestMissionSuccess,fail};
 GscSessionCvarHost cvar={NULL,setvar};
 GscPlayerNativeHost p={NULL,player};
 GscMapExecutionCertificate map={41,cert};
 GscSession*s;
 int ok;
 scenario=bad;valid_map=1;numCommands=serverCommands=cvars=paused=0;nextmap[0]=0;
 level.clients=&client;level.time=700;level.framenum=20;
 client.pers.connected=CON_CONNECTED;g_entities[0].inuse=1;g_entities[0].client=&client;g_entities[0].health=100;
 g_gametype.integer=GT_SINGLE_PLAYER;g_reloading.integer=bad==6?4:0;
 controls.setorigin=entity_write;cheats=stack;
 s=gscTestSession=gsc_session_create_with_dynamic_randomfloat(&source,&entities,&access,&controls,
   NULL,NULL,NULL,NULL,NULL,NULL,&console,NULL,&mission,NULL,NULL,NULL,&cvar,NULL,NULL,NULL,NULL,NULL,
   NULL,NULL,NULL,NULL,NULL,NULL,NULL,NULL,NULL,error,sizeof(error));
 #define MUST(call) do{if(!(call)){fprintf(stderr,"%s mode=%d case=%d t=%d %s\n",#call,stack,bad,level.time,error);abort();}}while(0)
 MUST(s&&gsc_session_select_r198_execution(s,&p,error,sizeof(error)));
 MUST(gsc_session_select_root_map(s,&map,error,sizeof(error)));
 ok=gsc_session_load(s,"maps/finish.gsc",1,&gscTestId,error,sizeof(error));
 if(bad==5)MUST(!ok&&error[0]);
 else{
  MUST(ok);
  if(stack)MUST(gsc_session_select_stack_vm(s,gscTestId,error,sizeof(error)));
  GscTestMissionReset();MUST(GscTestMissionBegin());
  MUST(gsc_session_start(s,gscTestId,level.time,error,sizeof(error)));
  level.time+=50;level.framenum++;
  ok=gsc_session_advance(s,gscTestId,level.time,error,sizeof(error));
  MUST(!serverCommands&&!numCommands);
  if(bad==3||bad==4||bad==8||bad==14||bad==16)MUST(!ok&&error[0]&&!gscChangeLevel.phase);
  else if(bad==6||bad==7)MUST(ok&&!gscChangeLevel.phase);
  else{
   MUST(ok&&gscChangeLevel.phase==1&&gscTestMission.requested);
   if(bad==13)g_entities[0].health=0;
   ok=GscChangeFrame();
   if(bad==11)MUST(!ok&&serverCommands==1&&!numCommands);
   else if(bad==13)MUST(ok&&!gscChangeLevel.phase&&!serverCommands);
   else{
    MUST(ok&&serverCommands==2&&g_reloading.integer==4&&gscChangeLevel.phase==2);
    MUST(GscChangeFrame()&&serverCommands==2);
    level.time=1750;MUST(GscChangeFrame()&&!numCommands&&serverCommands==2);
    if(bad==12)GscChangeCancel();
    level.time=1800;ok=GscChangeFrame();
    if(bad==9||bad==10)MUST(!ok&&!numCommands&&g_reloading.integer==4);
    else if(bad==12)MUST(ok&&!numCommands&&!g_reloading.integer&&serverCommands==4);
    else{
     MUST(ok);
     if(bad==1){
      MUST(gscTestMission.success&&serverCommands==3&&!strcmp(last,"openvictoryscreen")&&!numCommands);
      level.time=1850;MUST(GscChangeFrame()&&!numCommands);
      paused=1;level.time=1900;MUST(GscChangeFrame()&&!numCommands);
      paused=0;MUST(GscChangeFrame()&&serverCommands==3);
     }
     MUST(numCommands==1&&GscChangeFrame()&&numCommands==1);
     if(bad==1||bad==2){
      MUST(g_reloading.integer==2&&!strcmp(queued,cheats?"spdevmap next_level\n":"spmap next_level\n"));
      MUST(gscTestMission.success==(bad==1));
     }else{
      MUST(!gscTestMission.success&&serverCommands==2&&!strcmp(queued,"cinematic finale.roq 0 force\n"));
      if(bad!=15)MUST(cvars==2&&!strcmp(nextmap,"spmap titles")&&g_reloading.integer==RELOAD_NEXTMAP);
      else MUST(!*nextmap&&g_reloading.integer==4);
     }
    }
   }
  }
  GscTestMissionReset();
 }
 MUST(gsc_session_destroy(s,error,sizeof(error)));gscTestSession=NULL;
 #undef MUST
}
int main(void){
 for(int stack=0;stack<=1;stack++){
  for(int bad=0;bad<=16;bad++)trial(stack,bad);
  printf("PASS mode=%d linked movie, setcvar, completion, paused victory, changelevel, cancel, shadow, refusals\n",stack);
 }
 return 0;
}
"""


def source():
    host = CAMPAIGN / "src/game/gsc_host"
    mission = (host / "g_cod1_mission_host.inc").read_text(encoding="utf-8")
    mission = mission[:mission.index("static int GscTestMissionFailed(")]
    mission = mission.replace('"../bg_cod1_mission_transition.h"', '"bg_cod1_mission_transition.h"')
    flow = (host / "g_cod1_changelevel_host.inc").read_text(encoding="utf-8")
    return CHECK.replace("@MISSION@", mission + flow)


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--asan", action="store_true")
    flags = ["/Od", "/Zi", "/fsanitize=address"] if parser.parse_args().asan else ["/O2"]
    with tempfile.TemporaryDirectory() as work:
        path = Path(work)
        stage(path)
        (path / "transition.c").write_text(source(), encoding="utf-8")
        subprocess.run(["cl", "/nologo", "/W3", "/MT", "/std:c11", "/Gy", "/Gw", *flags,
                        "/D_CRT_SECURE_NO_WARNINGS", "/Isrc/game", "/Isrc/game/cod1_gsc",
                        "/I", CAMPAIGN / "src/game", "/I", ROOT / "src/game", "/I", ROOT / "src/qcommon",
                        "transition.c", "src/game/cod1_gsc/gsc_fixture.c", "src/game/cod1_gsc/gsc_session.c",
                        "src/game/cod1_gsc/gsc_native_imports.c",
                        "/link", "/opt:ref", "/incremental:no", "/stack:8388608"], cwd=path, check=True)
        subprocess.run([path / "transition.exe"], cwd=path, check=True)


if __name__ == "__main__":
    main()
