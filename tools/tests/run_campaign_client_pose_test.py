"""Client commands can read the last completed collision pose only while executing."""
import argparse
from pathlib import Path
import subprocess
import tempfile

ROOT = Path(__file__).resolve().parents[2]
FIXTURE = r"""
#include <assert.h>
#include <stdint.h>
#include <stdio.h>
#include <string.h>
typedef int qboolean;
typedef struct { int dllHandle,entryPoint; } vm_t;
enum { SS_GAME=3, GT_SINGLE_PLAYER=2, GAME_CLIENT_THINK=6, GAME_RUN_FRAME=11,
       GAME_RUN_FRAME_SLICE=12, COD1_FRAME_DONE=1, ERR_DROP=1 };
static struct { int serverId,state,restarting; } sv={17,SS_GAME,0};
static struct { int time; } svs={550};
static struct { int integer; } game={GT_SINGLE_PLAYER},*sv_gametype=&game;
static vm_t vm={1,1},second={1,1},*gvm=&vm,*currentVM;
static int world=1,transfers,done=1,clients,nesting,reenter,allowed,reset,errors,fail;
static uint64_t latest;
static int CM_HasV59(void){return world;}
static int VM_Call(vm_t*,int,int,...);
static int SV_Cod1TransferEntityTrees(void){transfers++;return !fail;}
static void Com_Error(int err,const char*fmt,int tick){errors++;}
/* production */
static int VM_Call(vm_t *owner,int command,int arg,...){
 vm_t *old=currentVM;
 svCod1DObjFrameWork_t p;
 currentVM=owner;
 p=SV_Cod1DObjPoseWorkCurrent();
 assert(SV_AliasReadInvocation()==(command==GAME_CLIENT_THINK?0:p.generation));
 if(command==GAME_CLIENT_THINK){
  clients++;
  assert((p.generation!=0)==(allowed&&!nesting));
  if(!svFrameSlice.running)assert(!SV_Cod1DObjFrameWorkCurrent().generation);
  if(p.generation){
   assert(p.generation>latest&&p.command==command&&arg==0&&p.gameTime==svs.time&&p.serverId==sv.serverId);
   latest=p.generation;
   svs.time++;assert(!SV_Cod1DObjPoseWorkCurrent().generation);svs.time--;
   sv.serverId++;assert(!SV_Cod1DObjPoseWorkCurrent().generation);sv.serverId--;
   currentVM=&second;assert(!SV_Cod1DObjPoseWorkCurrent().generation);currentVM=owner;
   sv.restarting=1;assert(!SV_Cod1DObjPoseWorkCurrent().generation);sv.restarting=0;
   assert(SV_Cod1DObjPoseWorkCurrent().generation==latest);
   if(reenter){
    nesting=1;SV_Cod1GameClientThink(0);nesting=0;
    assert(!SV_Cod1DObjPoseWorkCurrent().generation);
   }
   if(reset){SV_ClearDObjFrameWork();assert(!SV_Cod1DObjPoseWorkCurrent().generation);}
  }
 }else{
  assert(p.generation>latest&&p.command==command&&p.gameTime==arg);
  assert(SV_Cod1DObjFrameWorkCurrent().generation==p.generation);
  latest=p.generation;
  if(reenter){nesting=1;SV_Cod1GameClientThink(0);nesting=0;
   assert(SV_Cod1DObjPoseWorkCurrent().generation==p.generation);}
 }
 currentVM=old;
 return done;
}
static void client(int slot,int success){
 int pre=clients,old=transfers;
 allowed=success;
 SV_Cod1GameClientThink(slot);
 assert(clients==pre+1+(success&&reenter)&&transfers==old);
 assert(!SV_Cod1DObjPoseWorkCurrent().generation&&!SV_Cod1DObjFrameWorkCurrent().generation);
}
static void frame(int command,int complete){
 int pre=transfers;
 svFrameSlice.running=1;done=complete;
 assert(SV_CallDObjFrameWork(command,svs.time,10)==complete);
 svFrameSlice.running=0;
 assert(transfers==pre+complete);
 assert(!SV_Cod1DObjPoseWorkCurrent().generation);
 assert(!SV_AliasReadInvocation());
}
int main(void){
 int i;
 client(0,0);
 frame(GAME_RUN_FRAME_SLICE,0);client(0,0);
 frame(GAME_RUN_FRAME,1);client(1,0);client(0,1);
 for(i=0;i<2048;i++)client(0,1);
 svFrameSlice.step=50;client(0,0);svFrameSlice.step=0;
 svs.time++;client(0,0);svs.time--;
 sv.serverId++;client(0,0);sv.serverId--;
 sv.state=0;client(0,0);sv.state=SS_GAME;
 sv.restarting=1;client(0,0);sv.restarting=0;
 world=0;client(0,0);world=1;
 vm.dllHandle=0;client(0,0);vm.dllHandle=1;
 vm.entryPoint=0;client(0,0);vm.entryPoint=1;
 game.integer=0;client(0,0);game.integer=GT_SINGLE_PLAYER;
 gvm=&second;client(0,0);gvm=&vm;
 reenter=1;client(0,1);frame(GAME_RUN_FRAME_SLICE,1);reenter=0;
 reset=1;client(0,1);reset=0;client(0,0);
 fail=1;frame(GAME_RUN_FRAME,1);fail=0;assert(errors==1);client(0,0);
 frame(GAME_RUN_FRAME,1);frame(GAME_RUN_FRAME_SLICE,0);client(0,0);
 frame(GAME_RUN_FRAME_SLICE,1);client(0,1);
 svDObjWorkGeneration=UINT64_MAX;client(0,0);
 printf("PASS physical pose during %d commands, %d transfers, nested reads and expiration\n",clients,transfers);
 return 0;
}
"""


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--asan", action="store_true")
    args = parser.parse_args()
    flags = ["/Od", "/Zi", "/fsanitize=address"] if args.asan else ["/O2"]
    source = (ROOT / "tools/source-revisions/campaign/src/server/sv_cod1_frame_work.inc").read_text(encoding="utf-8")
    server = (ROOT / "tools/source-revisions/campaign/src/server/sv_game.c").read_text(encoding="utf-8")
    alias = server[server.index("static uint64_t SV_AliasReadInvocation("):server.index("int SV_GameSystemCalls(")]
    code = FIXTURE.replace("/* production */", source[:source.index("int SV_FrameSliceDrainMsec(")] + alias)
    with tempfile.TemporaryDirectory() as temp:
        path = Path(temp)
        (path / "work.c").write_text(code, encoding="utf-8")
        subprocess.run(["cl", "/nologo", "/std:c11", "/MT", "/W2", "/fp:precise",
                        "/I" + str(ROOT / "src/server"), *flags, "work.c",
                        "/link", "/incremental:no"], cwd=path, check=True)
        subprocess.run([path / "work.exe"], cwd=path, check=True)


if __name__ == "__main__":
    main()
