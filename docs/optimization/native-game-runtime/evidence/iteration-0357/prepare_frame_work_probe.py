"""Prepare the production ENGINE unit and adapt its existing frame-work fixture."""
from pathlib import Path
import json
import re
import subprocess

repo=Path.cwd()
base=Path(__file__).parent
stage=base/"candidate-src"
test=stage/"tools/tests"
test.mkdir(parents=True,exist_ok=True)
original=re.sub(r"\bfps\b","fixtureFps", (repo/"tools/tests/cod1_server_frame_work_test.c").read_text(encoding="utf-8"))
source=(stage/"src/server/sv_main.c").read_text(encoding="utf-8")

def change(old,new):
    global original
    assert original.count(old)==1,old
    original=original.replace(old,new,1)

change("#include <stdint.h>",'''#include <stdint.h>
#include "../../src/server/sv_cod1_dobj_frame_work.h"

typedef struct { int dllHandle, entryPoint; } vm_t;
static vm_t nativeVm={1,1}, foreignVm={1,1};
static vm_t *gvm=&nativeVm, *currentVM;
static unsigned workEntries, deniedEntries;
static uint64_t expectedGeneration;
static int expectWork=1, retireInCallback, hasV59=1;
static int CM_HasV59(void) {return hasV59;}
void SV_ResetFrameSlices(void);''')
change("static int gvm, nestBarrier","static int nestBarrier")
change("static int svXAnimNeedsPublish,","static int svC1Supported, svXAnimPublish, svXAnimNeedsPublish,")
change("static struct {int state,restarting,restartTime,timeResidual;} sv;",
       "static struct {int state,restarting,restartTime,timeResidual,serverId;} sv;")
change("static void Com_Error(",'''static cvar_t *sv_frameSmoothing=&yes;
static void SV_C1SP_Reset(void) {}
static void SV_TickReset(void) {}
static void Com_Printf(const char *fmt,...) {(void)fmt;}
static void Com_Error(''')
change('''    assert(!logicalOpen);
    publications+=advanced;''','''    assert(!logicalOpen);
    assert(!SV_Cod1DObjFrameWorkCurrent().generation);
    publications+=advanced;''')
change('''static int VM_Call(int vm,int cmd,int time,...) {
    va_list args;int result=1;
    (void)vm;''','''static int VM_Call(vm_t *vm,int cmd,int time,...) {
    va_list args;int result=1;
    vm_t *oldVM=currentVM;
    svCod1DObjFrameWork_t receipt;
    currentVM=vm;
    receipt=SV_Cod1DObjFrameWorkCurrent();
    if(cmd==GAME_OPEN_FRAME || !expectWork){
        assert(!receipt.generation);
        ++deniedEntries;
    }else{
        assert(receipt.generation==++expectedGeneration);
        assert(receipt.serverId==sv.serverId && receipt.gameTime==time && receipt.command==cmd);
        ++workEntries;
        currentVM=&foreignVm;
        assert(!SV_Cod1DObjFrameWorkCurrent().generation);
        currentVM=vm;
        gvm=&foreignVm;
        assert(!SV_Cod1DObjFrameWorkCurrent().generation);
        gvm=vm;
        ++sv.serverId;
        assert(!SV_Cod1DObjFrameWorkCurrent().generation);
        --sv.serverId;
        sv.restarting=1;
        assert(!SV_Cod1DObjFrameWorkCurrent().generation);
        sv.restarting=0;
        assert(SV_Cod1DObjFrameWorkCurrent().generation==receipt.generation);
    }''')
change('''    if(nestBarrier)SV_FinishFrameSlice();
    return result;''','''    if(nestBarrier)SV_FinishFrameSlice();
    if(retireInCallback){
        SV_ResetFrameSlices();
        assert(!SV_Cod1DObjFrameWorkCurrent().generation);
    }
    currentVM=oldVM;
    return result;''')
change("    SV_SetFrameSliceSupport(qtrue);",
       "    sv.serverId=17;\\n    SV_SetFrameSliceSupport(qtrue);".replace("\\n","\n"))
change('''    puts("outer deadline (10/20/49/50), repeated visits, one clock, full publication, pause, catch-up, rate limit and barriers passed");
    return 0;''','''    puts("outer deadline (10/20/49/50), repeated visits, one clock, full publication, pause, catch-up, rate limit and barriers passed");
    assert(!SV_Cod1DObjFrameWorkCurrent().generation);
    assert(expectedGeneration==workEntries && workEntries>=10);
    /* Actual reset retires the in-flight context. Legacy and unusable
     * generation controls still make the original gameplay VM call. */
    retireInCallback=1; SV_RunDueFrame(); retireInCallback=0;
    assert(!SV_Cod1DObjFrameWorkCurrent().generation);
    expectWork=0;
    nativeVm.dllHandle=0; SV_RunDueFrame(); nativeVm.dllHandle=1;
    hasV59=0; SV_RunDueFrame(); hasV59=1;
    single.integer=13; SV_RunDueFrame(); single.integer=GT_SINGLE_PLAYER;
    sv.restarting=1; SV_RunDueFrame(); sv.restarting=0;
    svDObjWorkGeneration=UINT64_MAX; SV_RunDueFrame();
    assert(!SV_Cod1DObjFrameWorkCurrent().generation);
    assert(expectedGeneration==workEntries && dispatches==(int)(workEntries+deniedEntries));
    printf("DObj frame receipts=%u nonreceipts=%u dispatches=%d; foreign VM, scene, reset, legacy and exhaustion fenced\\n",
           workEntries,deniedEntries,dispatches);
    return 0;''')
(test/"dobj_frame_work_probe.c").write_bytes(original.encode("utf-8"))

rst=source.index("void SV_ResetFrameSlices")
quantum=source.index("static int SV_FrameQuantum(",rst)
frame=source.index("void SV_FrameWithBudget(",quantum)
body=source[rst:source.index("static void SV_PublishFrame(",quantum)]+source[frame:source.index("\n//====",frame)]
(test/"server_frame_body.inc").write_bytes(body.encode("utf-8"))

config=json.loads((repo/"tools/windows-x86.json").read_text())
target="src/server/sv_main.c"
group=next(g for g in config["wolf"]["compile"] if target in g["sources"])
assert "headers" not in group
flags=[("/Icandidate-src/"+arg[2:]) if arg.startswith("/I") else arg for arg in group["flags"]]
flags.extend(["/sourceDependencies","ENGINE_DEPENDENCIES.json","candidate-src/"+target])
(base/"ENGINE_COMPILE.rsp").write_bytes(b"\xff\xfe"+subprocess.list2cmdline(flags).encode("utf-16-le"))
