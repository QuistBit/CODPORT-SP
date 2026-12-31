"""Verify the paired campaign export with recording VM boundaries."""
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

enum { SS_LOADING=1,SS_GAME };
static struct { int state,restarting,serverId; } sv;
static struct { int dllHandle,entryPoint; } gameA={1,1},gameB={1,1},*gvm=&gameA;
static struct { int integer; const char *string; } type={GT_SINGLE_PLAYER},reload={RELOAD_NEXTMAP},map={0,"after"};
#define sv_gametype (&type)
#define sv_reloading (&reload)
#define sv_mapname (&map)
static int com_errorEntered,saved,old,pass,refuse,drop,takes,arrivals;
static int Cvar_VariableIntegerValue(const char *s){assert(!strcmp(s,"savegame_loading"));return saved;}
static int VM_Call(void*,int,...);
void QDECL Com_Error(int n,const char*fmt,...){assert(n==ERR_DROP);drop++;}
int Q_stricmp(const char*a,const char*b){return _stricmp(a,b);}
void Q_strncpyz(char*d,const char*s,int n){assert(strlen(s)<(size_t)n);strcpy(d,s);}
#include "sv_cod1_campaign_transfer.inc"

static int VM_Call(void *vm,int cmd,...){
 va_list ap;int action,size,version;
 uint64_t address;
 cod1CampaignTransfer_t *p;
 va_start(ap,cmd);
 assert(vm==gvm&&gvm);
 if(cmd==GAME_COD1_STATE_ABI){
  assert(va_arg(ap,int)==COD1_CAMPAIGN_TRANSFER_API);
  assert(va_arg(ap,int)==sizeof(*p));va_end(ap);
  return old?-1:COD1_CAMPAIGN_TRANSFER_API;
 }
 assert(cmd==GAME_COD1_CAMPAIGN_TRANSFER&&!old);
 action=va_arg(ap,int);address=(uint32_t)va_arg(ap,int);
 address|=(uint64_t)(uint32_t)va_arg(ap,int)<<32;
 size=va_arg(ap,int);version=va_arg(ap,int);va_end(ap);
 p=(cod1CampaignTransfer_t *)(uintptr_t)address;
 assert(sizeof(*p)==size&&p->bytes==size&&p->version==version);
 if(action==COD1_CAMPAIGN_TAKE){
  assert(vm==&gameA&&sv.state==SS_GAME&&!strcmp(p->target,"after"));
  takes++;
  if(!pass)return 0;
  p->id=491;p->player.bytes=117;strcpy((char*)p->player.body,"after");
  p->graphBytes=8;memcpy(p->graph,"GSG\1\1\0\0\0",8);
  if(pass==3)p->graphBytes=sizeof(p->graph)+1;
  return pass==2?-1:1;
 }
 assert(vm==&gameB&&sv.state==SS_LOADING&&action==COD1_CAMPAIGN_ARRIVE);
 assert(p->id==491&&p->graphBytes==8&&!svCampaign.pending);
 arrivals++;return !refuse;
}
static void reset(void){
 type.integer=GT_SINGLE_PLAYER;reload.integer=RELOAD_NEXTMAP;map.string="after";
 sv.state=SS_GAME;sv.serverId=52;gvm=&gameA;pass=1;
 drop=old=refuse=saved=takes=arrivals=com_errorEntered=sv.restarting=0;
 SV_Cod1CampaignSupport();
}
static unsigned enter(void){
 unsigned token=SV_Cod1CampaignTake("after");
 assert(token&&takes==1&&!drop&&!svCampaign.entry);
 sv.state=SS_LOADING;sv.serverId++;gvm=&gameB;
 SV_Cod1CampaignSupport();
 SV_Cod1CampaignArrive("after",token);
 assert(!drop&&arrivals==1&&svCampaign.entry==token);
 sv.state=SS_GAME;reload.integer=0;
 return token;
}
static void restart(void){
 unsigned token,previous;
 reset();
 assert(!SV_Cod1CampaignRetake("after")&&!drop&&!takes);
 previous=enter();
 for(int i=0;i<64;i++){
  token=SV_Cod1CampaignRetake("after");
  assert(token>previous&&token==svCampaign.pending&&!svCampaign.entry&&!drop);
  sv.state=SS_LOADING;sv.serverId++;
  SV_Cod1CampaignSupport();
  SV_Cod1CampaignArrive("after",token);
  assert(!drop&&takes==1&&arrivals==i+2&&svCampaign.entry==token);
  sv.state=SS_GAME;previous=token;
 }
 assert(!SV_Cod1CampaignTake("after")&&!svCampaign.entry);
 assert(!SV_Cod1CampaignRetake("after")&&!drop&&!svCampaign.pending);
 for(int i=0;i<12;i++){
  reset();enter();
  switch(i){
   case 0:sv.serverId++;break;
   case 1:sv.state=SS_LOADING;break;
   case 2:sv.restarting=1;break;
   case 3:map.string="other";break;
   case 4:saved=1;break;
   case 5:type.integer=GT_FFA;break;
   case 6:gvm=NULL;break;
   case 7:com_errorEntered=1;break;
   case 8:svCampaign.data.player.bytes=3;break;
   case 9:svCampaign.data.graph[0]=0;break;
   case 10:svCampaign.serial++;break;
  }
  assert(!SV_Cod1CampaignRetake(i==11?"other":"after")&&drop==1);
  assert(!svCampaign.pending&&!svCampaign.entry&&takes==1&&arrivals==1);
  assert(!SV_Cod1CampaignRetake("after")&&drop==1);
 }
 puts("PASS 64 fresh restart receipts, ordinary load invalidation, 12 refused entry changes");
}
int main(void){
 int i;
 for(i=0;i<11;i++){
  reset();
  switch(i){
  case 0:old=1;SV_Cod1CampaignSupport();break;
  case 1:sv.state=SS_LOADING;break;
  case 2:sv.restarting=1;break;
  case 3:reload.integer=4;break;
  case 4:saved=1;break;
  case 5:type.integer=GT_FFA;break;
  case 6:gvm=NULL;break;
  case 7:com_errorEntered=1;break;
  case 8:pass=0;break;
  case 9:pass=2;break;
  case 10:pass=3;break;
  }
  assert(!SV_Cod1CampaignTake("after")&&!svCampaign.pending);
  assert(takes==(i>=8)&&drop==(i>=9));
  SV_Cod1CampaignArrive("after",0);assert(!arrivals);
 }
 for(i=0;i<12;i++){
  unsigned token;
  reset();
  token=SV_Cod1CampaignTake("after");assert(token&&takes==1&&!drop);
  sv.state=SS_LOADING;gvm=&gameB;
  if(i==1)old=1;
  SV_Cod1CampaignSupport();
  switch(i){
  case 2:token++;break;
  case 3:sv.state=SS_GAME;break;
  case 4:saved=1;break;
  case 5:sv.restarting=1;break;
  case 6:map.string="other";break;
  case 7:svCampaign.data.player.bytes=3;break;
  case 8:gvm=NULL;break;
  case 9:svCampaign.data.graph[0]=0;break;
  case 10:refuse=1;break;
  case 11:type.integer=GT_FFA;break;
  }
  SV_Cod1CampaignArrive("after",token);
  assert(!svCampaign.pending&&drop==(i!=0)&&arrivals==(i==0||i==10));
  SV_Cod1CampaignArrive("after",token);assert(drop==1+(i!=0)&&arrivals==(i==0||i==10));
 }
 reset();assert(SV_Cod1CampaignTake("after"));saved=1;
 assert(!SV_Cod1CampaignTake("after")&&!svCampaign.pending);
 puts("PASS paired VM negotiation, 11 departures, 12 arrivals, replay, abandonment");
 restart();
 return 0;
}
"""


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--asan", action="store_true")
    flags = ["/Od", "/Zi", "/fsanitize=address"] if parser.parse_args().asan else ["/O2"]
    init = (ROOT / "src/server/sv_init.c").read_text(encoding="utf-8").split("void SV_SpawnServer(")[1]
    assert (init.index("SV_Cod1CampaignTake(") < init.index("SV_ShutdownGameProgs(") <
            init.index("SV_InitGameProgs(") < init.index("SV_Cod1CampaignArrive(") < init.index("GAME_RUN_FRAME"))
    with tempfile.TemporaryDirectory() as work:
        path = Path(work)
        (path / "bridge.c").write_text(CHECK, encoding="utf-8")
        subprocess.run(["cl", "/nologo", "/W3", "/MT", "/std:c11", *flags,
                        "/D_CRT_SECURE_NO_WARNINGS", "/I", CAMPAIGN / "src/game",
                        "/I", ROOT / "src/game", "/I", ROOT / "src/server",
                        "/I", ROOT / "src/qcommon", "bridge.c"], cwd=path, check=True)
        subprocess.run([path / "bridge.exe"], cwd=path, check=True)


if __name__ == "__main__":
    main()
