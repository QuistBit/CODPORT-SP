"""Run a GAME binding through the real native SV, CL and CGAME query code."""
import argparse
from pathlib import Path
import subprocess
import tempfile

ROOT = Path(__file__).resolve().parents[2]
CAMPAIGN = ROOT / "tools/source-revisions/campaign/src"
SRC = ROOT / "src"

FIXTURE = r"""
#include <stdint.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <assert.h>
#include <locale.h>
#include "ui/keycodes.h"
#include "game/bg_cod1_keybinding.h"
typedef int qboolean;
enum {qtrue=1,qfalse=0,CG_COD1_KEYBINDING_QUERY=77,GT_SINGLE_PLAYER=2,
      CA_LOADING=3,CA_PRIMED=4,CA_ACTIVE=5,SS_GAME=6,CS_ACTIVE=7,
      RELOAD_SAVEGAME=1,NA_LOOPBACK=1,NA_BOT=2,ET_PLAYER=1,SVF_BOT=2,SVF_CASTAI=4,
      MAX_CLIENTS=128,MAX_COD1_LOCALIZED_STRINGS=3,CS_COD1_LOCALIZED_STRINGS=0};
typedef struct {int dllHandle,entryPoint;} vm_t;
typedef struct {int integer;} cvar_t;
static vm_t gv={1,1},cv={1,1},*currentVM=&gv,*gvm=&gv,*cgvm=&cv;
static cvar_t g_gametype={GT_SINGLE_PLAYER},*sv_gametype=&g_gametype;
static cvar_t reload,*sv_reloading=&reload,mc={1},*sv_maxclients=&mc;
static struct {int serverId;} cl;
static struct {int cgameStarted,state;} cls;
static struct {int demoplaying;} clc;
static struct {int time,mapRestart;} cg;
static struct {int gametype;} cgs;
static cvar_t language,*cl_language=&language;
#define MAX_KEYS 256
static int loading,ads,mode,calls,reads,serial;
static struct {const char *binding;} keys[256];
static int Cvar_VariableIntegerValue(const char *k){return !strcmp(k,"savegame_loading")?loading:ads;}
static const char *Key_GetBinding(int port){assert(port>=0&&port<256);reads++;return keys[port].binding;}
static int VM_Call(vm_t*,int,int,int);
#define Com_Printf(...) ((void)0)
#define G_Printf(...) ((void)0)
#define Q_stricmp _stricmp
#include "client/cl_cod1_keybinding.inc"
#define trap_Cod1KeyBindingContext CL_Cod1KeyBindingContext
static int scans;
static int trap_Cod1KeyBindingScan(int n,char *buffer,int cap){
 int ok;
 scans++;
 if(mode==11&&n==255)return 0;
 ok=CL_Cod1KeyBindingScan(n,buffer,cap);
 if(mode==12&&n==255)memset(buffer,'x',cap);
 if(mode==13&&n==255)CL_Cod1KeyBindingStart();
 return ok;
}
#include "cgame/cg_cod1_keybinding.inc"

typedef struct {int type,port;} netadr_t;
typedef struct {struct {int number,eType;} s;struct {int linked,svFlags;} r;} sharedEntity_t;
typedef struct {int clientNum;} playerState_t;
typedef struct {
 int state,challenge,lastConnectTime;
 struct {netadr_t remoteAddress;} netchan;
 sharedEntity_t *gentity;
} client_t;
typedef int cod1LocalizedStartup_t;
static client_t client;
static sharedEntity_t entity;
static playerState_t player;
static struct {client_t *clients;int time;} svs={&client};
static struct {
 int state,restarting,serverId,restartedServerId,gentitySize,num_entities,gameClientSize;
 sharedEntity_t *gentities;
 playerState_t *gameClients;
 const char *configstrings[MAX_COD1_LOCALIZED_STRINGS];
} sv;
static sharedEntity_t *SV_GentityNum(int i){assert(!i);return &entity;}
static playerState_t *SV_GameClientNum(int i){assert(!i);return &player;}
@LOCALIZED@
/* The engine file system is stubbed only at its write boundary. */
#define Com_sprintf snprintf
typedef int fileHandle_t;
static int opens,writes,closes,writeMode;
static char saved[1536];
static fileHandle_t FS_FOpenFileWrite(const char *name){
 assert(!strcmp(name,"campaign-error.log"));opens++;
 return writeMode==1?0:77;
}
static int FS_Write(const void *p,int n,fileHandle_t f){
 assert(f==77&&n>0&&n<(int)sizeof(saved));
 writes++;memcpy(saved,p,n);saved[n]=0;return writeMode==2?n-1:n;
}
static void FS_FCloseFile(fileHandle_t f){assert(f==77);closes++;}
@SERVER@
typedef cod1KeyBindingQuery_t GscKeyBindingRequest;
static int trap_Cod1KeyBindingQuery(GscKeyBindingRequest *q){
 uint64_t raw=(uint64_t)(uintptr_t)q;
 return SV_Cod1KeyBindingQuery((int)(uint32_t)raw,(int)(uint32_t)(raw>>32));
}
typedef int GscSession;
typedef struct {uint64_t session_id;char error[2];int state,logical_ms;} GscSessionSnapshot;
enum {GSC_SESSION_RUNNING=2};
static GscSession gs,*gscTestSession=&gs;
static uint64_t gscTestId=10,gscTestMapEpoch=77,completion;
static int gscTestEntityMode=43,gscTestStopRequested,gscTestCompleted;
static struct {int time,restarted;} level;
static int G_Cod1MapEntities(void){return 1;}
static uint64_t G_Cod1EntityMapEpoch(void){return 77;}
static uint64_t G_Cod1BindingPauseCompletion(uint64_t e){assert(e==77);return completion;}
static int gsc_session_snapshot(GscSession *s,GscSessionSnapshot *v){
 assert(s==&gs);memset(v,0,sizeof(*v));v->session_id=10;v->state=GSC_SESSION_RUNNING;return 1;
}
static int GscTestModuleReadCurrent(void){return !loading;}
static void GscTestError(char *s,size_t n,const char *detail){snprintf(s,n,"%s",detail);}
#include "game/cod1_gsc/gsc_keybinding_payload.inc"
#include "game/gsc_host/g_cod1_keybinding_host.inc"
static int VM_Call(vm_t *vm,int op,int low,int high){
 int ok;
 assert(vm==cgvm&&currentVM==gvm&&op==CG_COD1_KEYBINDING_QUERY);
 currentVM=vm;calls++;
 ok=CG_Cod1KeyBindingQueryNative(low,high);
 currentVM=gvm;
 if(mode==1)client.challenge++;
 if(mode==2)sv.serverId++;
 if(mode==3)cl.serverId++;
 if(mode==4)cls.state=CA_ACTIVE;
 if(mode==5)completion++;
 if(mode==6)cg.time++;
 if(mode==7)level.time++;
 if(mode==8&&calls==2)client.lastConnectTime++;
 if(mode==9)reload.integer=1;
 if(mode==10)CL_Cod1KeyBindingStop();
 return ok;
}
static void setup_id(int state,int scoped,int paused,int id){
 int i;
 mode=calls=reads=scans=loading=ads=0;level.time=950;
 completion=paused?100:0;reload.integer=paused;
 memset(keys,0,sizeof(keys));keys['f'].binding="+activate";
 sv.state=SS_GAME;sv.restarting=0;sv.serverId=sv.restartedServerId=id;
 /* SV publishes sv_serverid with %i. CL_ParseGamestate consumes that text with atoi. */
 {char text[32];sprintf(text,"%i",id);cl.serverId=atoi(text);assert(cl.serverId==id);}
 cls.state=state;cls.cgameStarted=1;clc.demoplaying=0;
 cgs.gametype=GT_SINGLE_PLAYER;cg.time=cg.mapRestart=0;
 CL_Cod1KeyBindingStart();CG_Cod1KeyBindingReset(qtrue);
 memset(&c1LocalizedMap,0,sizeof(c1LocalizedMap));
 memset(&client,0,sizeof(client));memset(&entity,0,sizeof(entity));
 entity.s.eType=ET_PLAYER;entity.r.linked=1;
 sv.gentities=&entity;sv.gentitySize=sizeof(entity);sv.num_entities=1;
 sv.gameClients=&player;sv.gameClientSize=sizeof(player);
 for(i=0;i<MAX_COD1_LOCALIZED_STRINGS;i++)sv.configstrings[i]="";
 client.state=CS_ACTIVE;client.gentity=&entity;
 client.netchan.remoteAddress.type=NA_LOOPBACK;
 c1LocalizedMap.valid=c1LocalizedMap.held=c1LocalizedMap.module=1;
 c1LocalizedMap.startup.armed=c1LocalizedMap.startup.used=1;c1LocalizedMap.startup.active=scoped;
 c1LocalizedMap.startup.server_id=sv.serverId;c1LocalizedMap.startup.maxclients=1;
 c1LocalizedMap.startup.client=&client;c1LocalizedMap.startup.address=client.netchan.remoteAddress;
 c1LocalizedMap.startup.entity=&entity;c1LocalizedMap.startup.player=&player;
}
static void setup(int state,int scoped,int paused){setup_id(state,scoped,paused,++serial);}
static unsigned operations;
static int request(const char *cmd,int count,const char *a,const char *b){
 char error[256]={0};GscKeyBindingRequest q={0},before;int ok;
 q.abi=COD1_KEYBINDING_WIRE_ABI;q.phase=COD1_KEYBINDING_PHASE_QUERY;
 q.operation_id=++operations;q.cg_time=q.count=-1;strcpy(q.command,cmd);before=q;
 ok=GscTestKeyBindingQuery(NULL,10,0,&q,error,sizeof(error));
 assert(!gscTestKeyBindingBusy&&!cl_bindingPause.serverId&&currentVM==gvm);
 if(!ok){assert(error[0]&&!memcmp(&before,&q,sizeof(q)));return 0;}
 assert(!error[0]&&q.cg_time==cg.time&&q.cgame_generation==cl_cod1KeyBindingGeneration);
 assert(keybinding_reply_valid(&before,&q)&&q.count==count&&!strcmp(q.key1,a)&&!strcmp(q.key2,b));
 return 1;
}
#define BEACON() request("+activate",1,"F","")
/* Evaluate the original 42 independent ascending scans on the same CL
 * mapping, then compare every row, including empty and duplicate keys. */
static void compare_rows(void){
 int h,n,k,i,count,pair[2];char binding[COD1_KEYBINDING_BINDING_CAP];
 for(h=0;h<12;h++){
  setup(CA_ACTIVE,0,0);
  ads=h&1;
  for(k=0;k<256;k++){
   i=(k*17+h*7)%55;
   keys[k].binding=i<42?cg_cod1KeyBindingCommands[i]:
     i==42?"+cod1ads":i==43?"+attack2":i==44?"+ACTIVATE":i==45?"exec custom":NULL;
  }
  currentVM=cgvm;
  assert(CG_Cod1KeyBindingRefresh(cg.time)&&scans<=256);
  for(n=0;n<42;n++){
   assert(CG_Cod1KeyBindingCommand(cg_cod1KeyBindingCommands[n])==n);
   count=0;pair[0]=pair[1]=-1;
   for(k=0;k<256;k++){
    assert(CL_Cod1KeyBindingScan(k,binding,sizeof(binding)));
    if(!CG_Cod1KeyBindingEqual(binding,cg_cod1KeyBindingCommands[n]))continue;
    pair[count++]=k;if(count==2)break;
   }
   assert(cg_cod1KeyBindingCounts[n]==count&&!memcmp(cg_cod1KeyBindingPairs[n],pair,sizeof(pair)));
  }
  currentVM=gvm;
 }
}
static void signed_server_ids(void){
 /* Signed com_frameTime values are identities, including the phone's
  * first query before CA_ACTIVE. Neither the sign nor the magnitude
  * establishes that the same server still owns the query. */
 static const int ids[]={-1966583677,-1966357119,INT32_MIN,-1,INT32_MAX,1};
 int i,scope;
 for(scope=0;scope<3;scope++)for(i=0;i<(int)(sizeof(ids)/sizeof(ids[0]));i++){
  int id=ids[i];
  setup_id(scope==2?CA_ACTIVE:CA_PRIMED,scope==1,scope==0,id);
  assert(BEACON()&&calls==2&&scans==256&&reads==229);
  assert(cl_cod1KeyBindingServerId==id&&cl_cod1KeyBindingLastServerId==id);
  CL_Cod1KeyBindingStart();assert(!BEACON());
 }
 for(scope=0;scope<2;scope++){
  setup_id(CA_PRIMED,!scope,scope,0);assert(!BEACON());
  setup_id(CA_PRIMED,!scope,scope,-1966583677);sv.restartedServerId=1966583677;assert(!BEACON());
  setup_id(CA_PRIMED,!scope,scope,-2147483647);cl.serverId=1;assert(!BEACON());
  setup_id(CA_PRIMED,!scope,scope,-1966583677);loading=1;assert(!BEACON());
  setup_id(CA_PRIMED,!scope,scope,1);assert(BEACON());
  setup_id(CA_PRIMED,!scope,scope,-1966583677);mode=2;assert(!BEACON());
  setup_id(CA_PRIMED,!scope,scope,-1);mode=3;assert(!BEACON());
 }
}
static void refusal(const char *cause,unsigned abi) {
 GscKeyBindingRequest q={0},before;
 q.abi=abi;q.phase=COD1_KEYBINDING_PHASE_QUERY;
 q.operation_id=133;q.cg_time=q.count=-1;strcpy(q.command,"+activate");before=q;
 assert(!trap_Cod1KeyBindingQuery(&q)&&!memcmp(&q,&before,sizeof(q)));
 assert(sv_bindingFailure.reason[0]&&strstr(sv_bindingFailure.reason,cause));
}
static void campaign_errors(void){
 char detail[1024];
 const char *failure="Campaign GSC startup failed at 950 - line 1119: getkeybinding query host refused: client query during fresh pause";
 const char *other="Campaign GSC failed at 4010 - line 3992: unrelated";
 const char *unrelated="GAME message";
 const char *report;
 vm_t replacement={1,1};
 int i;
 svs.time=950;
 setup_id(CA_PRIMED,0,1,-1966357119);
 assert(BEACON()&&!sv_bindingFailure.reason[0]);
 assert(SV_Cod1CampaignError(unrelated,detail,sizeof(detail))==unrelated&&!opens);
 refusal("SV startup ABI",1);
 report=SV_Cod1CampaignError(failure,detail,sizeof(detail));
 assert(report==detail&&strstr(report,failure)==report&&strstr(report,"[E0743 SV startup ABI (abi=1 phase=1)]"));
 assert(opens==1&&writes==1&&closes==1&&strstr(saved,report)&&strstr(saved,"server=-1966357119 restart=-1966357119"));
 assert(!strstr(saved,"+activate")&&!sv_bindingFailure.reason[0]);
 sv.restartedServerId++;
 refusal("SV restart id",2);sv.restartedServerId--;
 reload.integer=3;refusal("SV reload state",2);reload.integer=1;
 loading=1;refusal("SV savegame_loading",2);loading=0;
 sv.serverId=sv.restartedServerId=0;refusal("SV zero server id",2);
 sv.serverId=sv.restartedServerId=-1966357119;
 sv.restarting=1;refusal("SV GAME owner",2);sv.restarting=0;
 assert(!SV_Cod1KeyBindingQuery(0,0)&&strstr(sv_bindingFailure.reason,"request pointer"));
 reload.integer=0;refusal("SV ordinary ABI",2);reload.integer=1;
 cl.serverId++;refusal("CL startup scope",2);cl.serverId--;
 cls.state=CA_LOADING;refusal("CL connection state",2);cls.state=CA_PRIMED;
 assert(SV_Cod1CampaignError(failure,detail,sizeof(detail))==detail&&strstr(saved,"E0743 CL connection state"));
 assert(BEACON()&&!sv_bindingFailure.reason[0]);
 refusal("SV startup ABI",1);assert(BEACON()&&!sv_bindingFailure.reason[0]);
 assert(SV_Cod1CampaignError(failure,detail,sizeof(detail))==failure&&!strstr(saved,"startup ABI"));
 for(i=0;i<6;i++) {
  refusal("SV startup ABI",1);
  switch(i){
  case 0:svs.time++;break;
  case 1:sv.serverId++;break;
  case 2:currentVM=cgvm;break;
  case 3:currentVM=gvm=&replacement;break;
  case 4:SV_Cod1BindingClearFailure();break;
  case 5:break;
  }
  report=i==5?other:failure;
  assert(SV_Cod1CampaignError(report,detail,sizeof(detail))==report&&strstr(saved,report)&&!strstr(saved,"startup ABI"));
  svs.time=950;sv.serverId=-1966357119;currentVM=gvm=&gv;
 }
 refusal("SV startup ABI",1);
 assert(SV_Cod1CampaignError(failure,detail,8)==failure&&!strstr(saved,"startup ABI"));
 writeMode=1;refusal("SV startup ABI",1);
 assert(SV_Cod1CampaignError(failure,detail,sizeof(detail))==detail&&strstr(detail,"startup ABI"));
 assert(opens==writes+1&&writes==closes);
 writeMode=2;refusal("SV startup ABI",1);
 assert(SV_Cod1CampaignError(failure,detail,sizeof(detail))==detail&&strstr(detail,"startup ABI"));
 assert(opens==writes+1&&writes==closes);
 writeMode=0;
}
int main(void){
 int i,j,h,cached;
 signed_server_ids();
 campaign_errors();
 for(i=0;i<2;++i)for(j=0;j<2;++j)for(h=0;h<3;++h){
  setup(i?CA_PRIMED:CA_ACTIVE,1,j);
  cl_language->integer=h==1;
  if(h==2)keys[K_F13].binding="screenshot";
  assert(BEACON()&&calls==2&&scans==256&&reads==229);
 }
 setup(CA_ACTIVE,0,0);
 keys['f'].binding="+ACTIVATE";keys[K_JOY1].binding="+activate";
 keys[K_MOUSE1].binding="+activate";keys[K_POWER].binding="+activate";
 assert(request("+activate",2,"F","KEY_MOUSE1"));
 cached=reads;keys['f'].binding=NULL;
 assert(request("+activate",2,"F","KEY_MOUSE1")&&reads==cached&&scans==256);
 cg.time++;
 assert(request("+activate",2,"KEY_MOUSE1","KEY_JOY1")&&reads>cached&&scans==512);
 keys[K_MOUSE1].binding=keys[K_JOY1].binding=NULL;cg.time++;
 assert(request("+activate",0,"KEY_UNBOUND",""));
 keys[K_MOUSE2].binding="+cod1ads";cg.time++;
 assert(request("+speed",1,"KEY_MOUSE2",""));
 ads=1;cg.time++;
 assert(request("toggle cl_run",1,"KEY_MOUSE2",""));
 keys['m'].binding="+cod1mode";keys['q'].binding="WeApAlT";cg.time++;
 assert(request("weapalt",2,"M","Q"));
 keys['q'].binding="exec weapalt";cg.time++;
 assert(request("weapalt",1,"M",""));
 setup(CA_LOADING,1,1);assert(!BEACON());
 setup(CA_PRIMED,0,0);assert(!BEACON());
 setup(CA_PRIMED,1,0);client.challenge++;assert(!BEACON());
 setup(CA_PRIMED,1,0);entity.r.linked=0;assert(!BEACON());
 setup(CA_PRIMED,1,0);sv.configstrings[0]="changed";assert(!BEACON());
 setup(CA_PRIMED,1,0);client.netchan.remoteAddress.type=c1LocalizedMap.startup.address.type=4;assert(!BEACON());
 setup(CA_PRIMED,1,0);sv.restartedServerId++;assert(!BEACON());
 setup(CA_PRIMED,1,1);sv.restartedServerId++;assert(!BEACON());
 setup(CA_PRIMED,1,1);completion=0;assert(!BEACON());
 setup(CA_ACTIVE,1,1);reload.integer=0;assert(!BEACON());
 setup(CA_ACTIVE,0,0);sv.restarting=1;assert(!BEACON());
 setup(CA_ACTIVE,1,1);loading=1;assert(!BEACON());
 setup(CA_ACTIVE,1,1);cg.mapRestart=1;assert(!BEACON());
 setup(CA_ACTIVE,1,1);clc.demoplaying=1;assert(!BEACON());
 setup(CA_ACTIVE,1,1);cl.serverId++;assert(!BEACON());
 setup(CA_ACTIVE,1,1);CL_Cod1KeyBindingStart();assert(!BEACON());
 setup(CA_ACTIVE,1,1);CG_Cod1KeyBindingReset(qfalse);assert(!BEACON());
 setup(CA_ACTIVE,1,1);level.restarted=1;assert(!BEACON());level.restarted=0;
 for(i=1;i<=10;i++){
  setup(CA_PRIMED,1,i==5);mode=i;assert(!BEACON());
 }
 for(i=11;i<=12;i++){
  setup(CA_PRIMED,1,1);mode=i;keys['a'].binding=keys['b'].binding="+scores";
  assert(!BEACON()&&scans==256&&cg_cod1KeyBindingCachedTime==-1);
  assert(cg_cod1KeyBindingCounts[0]==2&&cg_cod1KeyBindingCounts[1]==0);
  mode=0;assert(BEACON()&&scans==512);
 }
 setup(CA_PRIMED,1,0);mode=13;assert(!BEACON()&&scans==256);
 compare_rows();
 assert(setlocale(LC_CTYPE,".1251"));
 setup(CA_PRIMED,1,1);keys['f'].binding="+ACTIVATE";assert(BEACON()&&scans==256);
 compare_rows();
 assert(setlocale(LC_CTYPE,"C"));
 printf("PASS %u GAME/SV/CL/CGAME queries, 10752 to 256 scans, 1008 matching rows, signed server IDs, scoped refusal diagnostics, locales and lost owners\n",operations);
 return 0;
}
"""
def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--asan", action="store_true")
    args = parser.parse_args()
    flags = ["/Od", "/Zi", "/fsanitize=address"] if args.asan else ["/O2"]
    sv = (CAMPAIGN / "server/sv_game.c").read_text(encoding="utf-8")
    loc = (SRC / "server/sv_cod1_localized_map.inc").read_text(encoding="utf-8")
    code = FIXTURE.replace("@SERVER@", sv[sv.index("static qboolean SV_Cod1BindingOwner("):
                                       sv.index('#include "../game/botlib.h"')])
    fields = loc[loc.index("static struct {"):loc.index("static uint64_t c1LocalizedSerial;")]
    records = loc[loc.index("static int C1LocalizedCurrent("):loc.index("static int C1LocalizedLoading(")]
    current = loc[loc.index("static int C1LocalizedStartupCurrent("):loc.index("static int C1LocalizedPublishing(")]
    code = code.replace("@LOCALIZED@", fields + records + current)
    with tempfile.TemporaryDirectory() as output:
        path = Path(output)
        (path / "bindings.c").write_text(code, encoding="utf-8")
        subprocess.run(["cl", "/nologo", "/std:c11", "/MT", "/W3", *flags,
                        "/D_CRT_SECURE_NO_WARNINGS", "/I"+str(CAMPAIGN), "/I"+str(SRC),
                        "bindings.c", "/link", "/incremental:no"], check=True, cwd=path)
        subprocess.run([path / "bindings.exe"], check=True, cwd=path)


if __name__ == "__main__":
    main()
