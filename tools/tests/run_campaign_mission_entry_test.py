"""Exercise the mission files, local reader, two-slot rotation and live hand-off."""
import argparse
from pathlib import Path
import subprocess
import tempfile

from run_campaign_vehicle_event_test import ROOT, CAMPAIGN

CHECK = r"""
#include <assert.h>
#include <stdint.h>
#include <stdio.h>
#include <stdarg.h>
#include <string.h>
#include <stdlib.h>
#include "q_shared.h"
#include "bg_public.h"
#include "g_public.h"

enum { SS_DEAD,SS_LOADING,SS_GAME };
static struct { int state,restarting,serverId; } sv;
static struct { int dllHandle,entryPoint; } game={1,1},*gvm=&game;
static struct { int integer; const char *string; } type={GT_SINGLE_PLAYER},reload,levelName,dedicated;
#define sv_gametype (&type)
#define sv_reloading (&reload)
#define sv_mapname (&levelName)
#define com_dedicated (&dedicated)
static int com_errorEntered,saved,dev,build,running,hint,difficulty,writes,fault;
static int fs_searchpaths=1;
static struct {const char*string;} home={"."},*fs_homepath=&home;
static const char *fs_gamedir="main";
static FILE *pending;
static const char *FS_BuildOSPath(const char *root,const char *dir,const char *file){
 assert(!strcmp(root,".")&&!strcmp(dir,"main"));return file;
}
@HOME@
static int Cvar_VariableIntegerValue(const char *s){
 if(!strcmp(s,"savegame_loading"))return saved;
 if(!strcmp(s,"sv_running"))return running;
 if(!strcmp(s,"com_buildScript"))return build;
 if(!strcmp(s,"sv_cheats"))return dev;
 assert(!strcmp(s,"g_gameskill"));return difficulty;
}
static void Cvar_Get(const char *key,const char *v,int flags){
 assert(!strcmp(key,"sv_missionEntry")&&!strcmp(v,"0")&&flags==CVAR_ROM);
}
static void Cvar_Set(const char *key,const char *v){
 assert(!strcmp(key,"sv_missionEntry")&&(!strcmp(v,"0")||!strcmp(v,"1")));hint=atoi(v);
}
static int VM_Call(void*,int,...);
void QDECL Com_Printf(const char*fmt,...){(void)fmt;}
void QDECL Com_Error(int n,const char*fmt,...){assert(0);}
int Q_stricmp(const char*a,const char*b){return _stricmp(a,b);}
void Q_strncpyz(char*d,const char*s,int n){assert(strlen(s)<(size_t)n);strcpy(d,s);}
static fileHandle_t FS_FOpenFileWrite(const char *name){
 assert(!pending);++writes;
 if(fault==1)return 0;
 pending=fopen(name,"wb");assert(pending);return 1;
}
static int FS_Write(const void *p,int n,fileHandle_t f){
 assert(pending&&f==1);
 if(fault==2)n/=2;
 size_t result=fwrite(p,1,n,pending);
 if(fault==3)fputc(1,pending);
 if(fault==4){rewind(pending);fputc('X',pending);}
 return (int)result;
}
static void FS_FCloseFile(fileHandle_t f){assert(f==1&&pending&&!fclose(pending));pending=NULL;}
/* Verify which bytes the production code covers, independent of the
 * engine checksum implementation. */
static unsigned Com_BlockChecksum(const void *p,int n){
 const unsigned char *b=p;
 unsigned h=1;
 while(n--)h=h*31u+*b++;
 return h;
}
#include "sv_cod1_campaign_transfer.inc"
#include "sv_cod1_mission_entry.inc"
static int arrived;
static int VM_Call(void *vm,int op,...){
 va_list ap;uint64_t address;
 assert(vm==gvm);va_start(ap,op);
 if(op==GAME_COD1_STATE_ABI){va_end(ap);return COD1_CAMPAIGN_TRANSFER_API;}
 assert(op==GAME_COD1_CAMPAIGN_TRANSFER&&va_arg(ap,int)==COD1_CAMPAIGN_ARRIVE);
 address=(uint32_t)va_arg(ap,int);address|=(uint64_t)(uint32_t)va_arg(ap,int)<<32;
 assert((void*)(uintptr_t)address==&svCampaign.data);
 assert(va_arg(ap,int)==sizeof(svCampaign.data)&&va_arg(ap,int)==COD1_CAMPAIGN_TRANSFER_API);
 va_end(ap);arrived++;
 return 1;
}
static cod1CampaignTransfer_t source;
static unsigned char copy[C1ME_LIMIT+1];
static void payload(const char *name){
 cod1CampaignTransfer_t *p=&source;
 memset(p,0,sizeof(*p));
 p->version=COD1_CAMPAIGN_TRANSFER_API;p->bytes=sizeof(*p);p->id=391;
 strcpy(p->target,name);strcpy((char*)p->player.body,name);
 SV_MissionPut(p->player.body+64,p->id);SV_MissionPut(p->player.body+68,420);
 SV_MissionPut(p->player.body+76,420);SV_MissionPut(p->player.body+84,600);
 p->player.bytes=117;p->graphBytes=8;memcpy(p->graph,"GSG\1\1\0\0\0",8);
}
static void codec(void){
 c1MissionEntry_t h={0};
 int count=0,i,n;
 for(i=0;i<sizeof(c1cp47Routes)/sizeof(*c1cp47Routes);i++){
  const char *target=c1cp47Routes[i].map;
  int wanted=c1cp47Startups[c1cp47Routes[i].profile]!=C1CP47_BRIEFING&&strcmp(target,"credits");
  assert(SV_MissionTarget(target)==wanted);
  for(int skill=0;skill<4;skill++){
   n=SV_MissionEncode(copy,sizeof(copy),1,target,skill,NULL);
   assert(n==(wanted?96:0));
   if(!wanted)continue;
   assert(SV_MissionInspect(copy,n,&h)&&h.skill==skill&&!strcmp(h.map,target));
   payload(target);
   n=SV_MissionEncode(copy,sizeof(copy),7,target,skill,&source);
   assert(n==221&&SV_MissionInspect(copy,n,&h)&&h.id==391&&h.sequence==7);
   assert(!SV_MissionEncode(copy,n-1,7,target,skill,&source));
   count++;
  }
 }
 assert(!SV_MissionTarget("actor_benchmark")&&!SV_MissionTarget("Training")&&!SV_MissionTarget(NULL));
 assert(!SV_MissionEncode(copy,sizeof(copy),0,"training",1,NULL));
 assert(!SV_MissionEncode(copy,sizeof(copy),1,"training",4,NULL));
 assert(!SV_MissionEncode(copy,sizeof(copy),1,"training",-1,NULL));
 payload("burnville");
 n=SV_MissionEncode(copy,sizeof(copy),8,"burnville",2,&source);
 assert(n==221);
 for(i=0;i<n;i++){
  assert(!SV_MissionInspect(copy,i,&h));
  copy[i]^=1;assert(!SV_MissionInspect(copy,n,&h));copy[i]^=1;
 }
 assert(!SV_MissionInspect(copy,n+1,&h)&&!SV_MissionInspect(copy,-1,&h));
 unsigned bad[]={0,4,8,36,72,76,80,84,88,92,156,160,164,172,176,180,209,213,215};
 for(i=0;i<sizeof(bad)/sizeof(*bad);i++){
  int at=bad[i];unsigned prior=SV_MissionGet(copy+at);
  SV_MissionPut(copy+at,(at==4||at==213)?0:0xffffffffu);
  SV_MissionPut(copy+n-4,Com_BlockChecksum(copy,n-4));
  assert(!SV_MissionInspect(copy,n,&h));
  SV_MissionPut(copy+at,prior);
 }
 source.player.bytes=sizeof(source.player.body);source.graphBytes=sizeof(source.graph);
 source.graph[6]=1;
 assert(SV_MissionEncode(copy,sizeof(copy),1,"burnville",1,&source)==C1ME_LIMIT);
 assert(SV_MissionInspect(copy,C1ME_LIMIT,&h)&&!SV_MissionInspect(copy,C1ME_LIMIT+1,&h));
 assert(!SV_MissionEncode(copy,sizeof(copy),1,"training",1,&source));
 printf("PASS %d mission and skill pairs, %d truncations and byte changes, maximum size and malformed headers\n",count,n);
}
static void slots(void){
 c1MissionEntry_t h;
 int skill;unsigned token,seq;
 char target[MAX_QPATH];
 assert(FS_ReadHomeFile("../anything",copy,sizeof(copy))<0);
 assert(FS_ReadHomeFile("save/a",copy,0)<0&&FS_ReadHomeFile("save/a",NULL,sizeof(copy))<0);
 hint=1;SV_Cod1MissionInit();assert(!hint&&!SV_Cod1MissionSelect(target));
 sv.state=SS_GAME;sv.serverId=10;levelName.string="training";difficulty=2;
 SV_Cod1CampaignSupport();
 for(int n=0;n<11;n++){
  switch(n){
  case 0:svCampaign.supported=0;break;
  case 1:dedicated.integer=1;break;
  case 2:sv.state=SS_LOADING;break;
  case 3:dev=1;break;
  case 4:build=1;break;
  case 5:sv.restarting=1;break;
  case 6:saved=1;break;
  case 7:levelName.string="us_intro";break;
  case 8:levelName.string="credits";break;
  case 9:levelName.string="actor_benchmark";break;
  case 10:svCampaign.pending=7;break;
  }
  SV_Cod1MissionRemember();assert(!writes&&!hint);
  dedicated.integer=dev=build=sv.restarting=saved=svCampaign.pending=0;
  sv.state=SS_GAME;levelName.string="training";SV_Cod1CampaignSupport();
 }
 SV_Cod1MissionRemember();assert(writes==1&&hint&&SV_MissionLatest(&h)==0&&h.sequence==1);
 SV_Cod1MissionRemember();assert(writes==1&&!SV_Cod1MissionSelect(target));
 assert(FS_ReadHomeFile(svMissionPath[0],copy,95)<0&&FS_ReadHomeFile(svMissionPath[0],copy,96)==96);
 sv.state=SS_DEAD;hint=0;SV_Cod1MissionInit();assert(hint);
 seq=SV_Cod1MissionSelect(target);assert(seq==1&&!strcmp(target,"training"));
 running=1;assert(!SV_Cod1MissionSelect(target)&&!SV_Cod1MissionStage(target,seq,&token,&skill));running=0;
 assert(SV_Cod1MissionStage(target,seq,&token,&skill)&&!token&&skill==2);
 for(fault=1;fault<=4;fault++){
  assert(!SV_MissionWrite("pathfinder",1,NULL));
  assert(SV_MissionLatest(&h)==0&&h.sequence==1&&!strcmp(h.map,"training"));
 }
 fault=0;payload("burnville");
 sv.state=SS_GAME;levelName.string="burnville";difficulty=3;
 svCampaign.data=source;svCampaign.entry=svCampaign.serial=21;svCampaign.serverId=10;
 ++sv.serverId;SV_Cod1MissionRemember();assert(SV_MissionLatest(&h)==0);
 --sv.serverId;SV_Cod1MissionRemember();assert(SV_MissionLatest(&h)==1&&h.sequence==2&&h.id==391);
 int before=writes;SV_Cod1MissionRemember();assert(writes==before);
 memset(&svCampaign,0,sizeof(svCampaign));sv.state=SS_DEAD;
 assert(!SV_Cod1MissionStage(target,seq,&token,&skill)&&!svCampaign.pending);
 seq=SV_Cod1MissionSelect(target);assert(seq==2&&!strcmp(target,"burnville"));
 assert(!SV_Cod1MissionStage("training",seq,&token,&skill)&&!svCampaign.pending);
 assert(SV_Cod1MissionStage(target,seq,&token,&skill)&&skill==3&&token==1);
 assert(!memcmp(&source,&svCampaign.data,sizeof(source)));
 sv.state=SS_LOADING;sv.serverId=11;SV_Cod1CampaignSupport();
 SV_Cod1CampaignArrive(target,token);assert(arrived==1&&svCampaign.entry==token);
 sv.state=SS_GAME;SV_Cod1MissionRemember();assert(writes==before);
 token=SV_Cod1CampaignRetake(target);assert(token==2);
 sv.state=SS_LOADING;sv.serverId++;SV_Cod1CampaignSupport();
 SV_Cod1CampaignArrive(target,token);assert(arrived==2&&svCampaign.entry==token);
 assert(!memcmp(&source,&svCampaign.data,sizeof(source)));
 assert(SV_MissionWrite("brecourt",0,NULL)&&SV_MissionLatest(&h)==0&&h.sequence==3);
 FILE *f=fopen(svMissionPath[0],"wb");assert(f);fputs("bad",f);fclose(f);
 assert(SV_MissionLatest(&h)==1&&h.sequence==2&&!strcmp(h.map,"burnville"));
 int n=SV_MissionEncode(copy,sizeof(copy),UINT32_MAX,"sewer",1,NULL);
 f=fopen(svMissionPath[1],"wb");assert(f&&n==96&&fwrite(copy,1,n,f)==n);fclose(f);
 assert(SV_MissionWrite("pavlov",3,NULL)&&SV_MissionLatest(&h)==0&&h.sequence==1&&!strcmp(h.map,"pavlov"));
 puts("PASS cold launch, carry and restart, 11 exclusions, stale selection, 4 I/O faults, fallback and sequence wrap");
}
int main(void){codec();slots();return 0;}
"""


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--asan", action="store_true")
    args = parser.parse_args()
    source = (ROOT / "src/qcommon/files.c").read_text(encoding="utf-8")
    start = source.index("int FS_ReadHomeFile(")
    home = source[start:source.index("\n}", start) + 2]
    flags = ["/Od", "/Zi", "/fsanitize=address"] if args.asan else ["/O2"]
    with tempfile.TemporaryDirectory() as work:
        path = Path(work)
        (path / "save").mkdir()
        (path / "entry.c").write_text(CHECK.replace("@HOME@", home), encoding="utf-8")
        subprocess.run(["cl", "/nologo", "/W3", "/MT", "/std:c11", *flags,
                        "/D_CRT_SECURE_NO_WARNINGS", "/I", CAMPAIGN / "src/game",
                        "/I", CAMPAIGN / "src/server", "/I", ROOT / "src/game",
                        "/I", ROOT / "src/server", "/I", ROOT / "src/qcommon",
                        "entry.c"], cwd=path, check=True)
        subprocess.run([path / "entry.exe"], cwd=path, check=True)


if __name__ == "__main__":
    main()
