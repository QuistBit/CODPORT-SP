"""Build the common GAME Session spatial proposal or its native observer."""
import importlib.util
from pathlib import Path
import runpy
import sys
import types

ROOT=Path.cwd()
DOCS=ROOT/"docs/optimization/native-game-runtime/evidence"
spec=importlib.util.spec_from_file_location("e0321_early",DOCS/"iteration-0319/observe_asb_early.py")
early=importlib.util.module_from_spec(spec)
spec.loader.exec_module(early)
HOST=early.parent.HOST
SCOPE=HOST+"g_cod1_game_spatial.inc"
TURRET=HOST+"g_cod1_training_turret_host.inc"
GAME=HOST+"g_cod1_gsc_test.c"
FRAME=HOST+"g_cod1_native_thread_frame.inc"
WORLD_PATH="scripts/gsc_tests/codport_spatial_probe.gsc"


def all_sources(observe=False):
    files=early.all_sources() if observe else early.parent.parent.all_sources()
    change=early.parent.parent.earlier.previous.change

    def replace(name,before,after):
        old=files.get(name)
        if old is None:
            old=(ROOT/name).read_text(encoding="utf-8")
        files[name]=change(old,before,after)

    turret=files[TURRET]
    start=turret.index('#include "../cod1_gsc/gsc_spatial_borrow.h"')
    end=turret.index("/* Actual Avery aitype",start)
    files[TURRET]=change(turret[:start]+turret[end:],";GscSpatialNativeHost realSpatial;",";")
    files[SCOPE]=Path(__file__).with_name("g_cod1_game_spatial.inc").read_text(encoding="utf-8")
    replace(GAME,"#define GSC_TEST_R232_SPATIAL_HOST (gscTestTurret.selected?GscTestTurretSpatialHost():G_Cod1SpatialNativeHost())\n","")
    replace(GAME,"#define GSC_TEST_R232_SPATIAL_HOST G_Cod1SpatialNativeHost()\n","")
    replace(GAME,"/* Explicit controlled dedicated diagnostic; normal course admission is unchanged. */",
        """#include "g_cod1_game_spatial.inc"
static const GscSpatialNativeHost *GscTestSessionSpatialHost(void){
#if defined(COD1_GSC_R216_GAMEPLAY_WIP) && COD1_GSC_R216_GAMEPLAY_WIP
 if(gscTestTurret.selected)
  return GscGameSpatialSelect(G_Cod1ActorSpatialNativeHost(),GscTestTurretCurrent,1);
#endif
 return GscGameSpatialSelect(G_Cod1SpatialNativeHost(),NULL,0);
}

/* Explicit controlled dedicated diagnostic; normal course admission is unchanged. */""")
    replace(GAME,"gsc_session_select_r198_spatial_natives(gscTestSession,GSC_TEST_R232_SPATIAL_HOST,error,sizeof(error))",
        "gsc_session_select_r198_spatial_natives(gscTestSession,GscTestSessionSpatialHost(),error,sizeof(error))")
    replace(GAME,"    gscTestId = 0; gscTestCompleted = 0; gscTestEntityMode = 0;gscTestMapEpoch=0;",
        """    memset(&gscGameSpatialBinding,0,sizeof(gscGameSpatialBinding));
    gscTestId = 0; gscTestCompleted = 0; gscTestEntityMode = 0;gscTestMapEpoch=0;""")
    frame=files.get(FRAME)
    if frame is None:
        frame=(ROOT/FRAME).read_text(encoding="utf-8")
    start=frame.index("int G_Cod1GscActorReadPhase(")
    end=frame.index("static int GscTestNativeFrameAdvance(",start)
    phase=frame[start:end]
    phase=change(phase,"GscSessionSnapshot s;","GscSessionTiming s;")
    phase=change(phase,"!gsc_session_snapshot(gscTestSession,&s)","!gsc_session_timing(gscTestSession,&s)")
    phase=change(phase,"!s.busy||s.error[0]","!s.busy||s.has_error")
    files[FRAME]=frame[:start]+phase+frame[end:]
    replace(early.VM+"gsc_vm_spatial_natives.inc",
        "    if(!r->executing_task||!r->executing_task->serial||r->spatial_next_dispatch==UINT64_MAX){",
        """    /* The first ordinary root has serial zero. The active task pointer,
     * exact serial and unique dispatch still identify this synchronous borrow. */
    if(!r->executing_task||r->spatial_next_dispatch==UINT64_MAX){""")
    if observe:
        replace(SCOPE," gscGameSpatialActive=NULL;\n return ok;",
            r''' if(ok&&physical.kind==GSC_SPATIAL_GET_EYE){
  static uint64_t epoch;
  static unsigned printed;
  if(epoch!=binding->epoch){epoch=binding->epoch;printed=0;}
  if(printed<24){
   ++printed;
   G_Printf("[E0323 BRIDGE] actor_backend=%d receiver=%u logical=%d host=%d frame=%d vm_open=%u controller=%d result=%u task=%llu\n",
    binding->actorPose,physical.receiver.slot,lease.receipt.vm.request.now_ms,physical.now_ms,
    lease.gameFrame,(unsigned)lease.receipt.vm.frame_open,lease.receipt.vm.controller.actor_serial!=0,out->kind,
    (unsigned long long)lease.receipt.vm.task_serial);
  }
 }
 gscGameSpatialActive=NULL;
 return ok;''')
        replace(GAME,"    /* gsc_session_load validates the entire canonical path first. Keep the",
            r'''    if(path&&trap_Cvar_VariableIntegerValue("g_cod1DiagPartialEye")==10&&
       !strcmp(path,"scripts/gsc_tests/codport_spatial_probe.gsc")&&GscTestModuleReadCurrent()){
        static const char probe[]=
            "main(){ players = getentarray(\"player\", \"classname\"); "
            "while (!players.size){ wait 0.05; players = getentarray(\"player\", \"classname\"); } "
            "player = players[0]; first = player geteye(); wait 0.05; second = player geteye(); }";
        bytes=COD1_GSC_VFS_CALLOC(sizeof(probe),1);
        if(!bytes)return 0;
        memcpy(bytes,probe,sizeof(probe));
        out->data=bytes;out->size=sizeof(probe)-1;out->token=bytes;
        return 1;
    }
    /* gsc_session_load validates the entire canonical path first. Keep the''')
    return files


if __name__=="__main__":
    observe="--observer" in sys.argv
    if observe:
        sys.argv.remove("--observer")
    selected=all_sources(observe)
    if len(sys.argv)>1 and sys.argv[1]=="build":
        del sys.argv[1]
        sys.modules["proposal_sources"]=types.SimpleNamespace(ROOT=ROOT,all_sources=lambda:selected)
        runpy.run_path(str(DOCS/"iteration-0308/build_candidate.py"),run_name="__main__")
    else:
        early.parent.parent.earlier.previous.previous.initial.prior.prior.prior.write_patch(Path(sys.argv[1]),selected)
