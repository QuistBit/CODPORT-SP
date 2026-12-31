"""Campaign errors must cross the GAME slice before the next entity visit."""
import argparse
from pathlib import Path
import subprocess
import tempfile

ROOT = Path(__file__).resolve().parents[2]
GAME = ROOT / "tools/source-revisions/campaign/src/game"
FIXTURE = r"""
#include <assert.h>
#include <stdio.h>
#include <string.h>
#include <stdarg.h>
#include <stdint.h>
#define COD1_GSC_TEST_WIP 1
#define C1MC_CAPACITY 4
#define GSC_SESSION_ERROR_CAP 1024
#define Com_sprintf snprintf
typedef struct {
 struct { unsigned generation; } q;
 unsigned count,controller;
 struct { struct {struct { unsigned slot; } entity; } lease; } owners[C1MC_CAPACITY];
} C1MCCursor;
typedef unsigned c1fp35Token;
enum {G_FRAME_SCRIPT=1,GSC_FRAME_BEGIN=0,GSC_FRAME_NATIVE,GSC_FRAME_POST,GSC_FRAME_ACTORS};
static struct {
 C1MCCursor mapClock;
 int stage,sessionId,profile,nextRunner;
 unsigned profileElapsed;
} gscFrameCursor;
static struct { int moody; } gscTestCarbine;
static struct { int selected; } gscTestTurret;
static int gscOrdinaryBspSelected,gscTestEntityMode,g_scriptSliceEntered;
static int g_frameSliceStage=G_FRAME_SCRIPT,g_frameSliceTime=243800;
static int gscTestCompleted,gscTestStopRequested,gscTestId=23;
static int fault,drop,leave,entered,reported,boundary,done,suspended;
static char message[800];
static int g_renderTestActive,links;
static struct { int phase,last; } gscChangeLevel;
static int changeCurrent,loopCalls;
static int GscChangeOwned(const void *p){assert(p==&gscChangeLevel);return changeCurrent;}
static void G_Cod1GscLoopSoundFrame(void){++loopCalls;}
static void G_RenderTestLinkScript(void){
 assert(g_renderTestActive&&g_scriptSliceEntered&&!reported&&!drop&&!boundary);
 ++links;
}
static int (*gscFrameDeadline)(void);
#define C1FP35_Begin(now) 0
#define C1FP35_End(a,b,c) ((void)0)
#define trap_Milliseconds() 100
#define trap_Cvar_VariableIntegerValue(x) 0
#define G_Printf(...) ((void)0)
static int G_Cod1ScriptFrameEntered(void){return g_scriptSliceEntered;}
static int G_ReserveBoundary(void){assert(!g_scriptSliceEntered);++boundary;return 1;}
static void G_Error(const char*fmt,...){
 va_list args;
 assert(!g_scriptSliceEntered&&!entered&&leave&&drop==(fault!=16)&&!boundary);
 assert(!strcmp(fmt,"%s"));
 va_start(args,fmt);vsnprintf(message,sizeof(message),fmt,args);va_end(args);
 ++reported;
}
static void GscTestDrop(void){
 assert(entered&&g_scriptSliceEntered);
 ++drop;gscOrdinaryBspSelected=0;gscTestEntityMode=0;
 memset(&gscFrameCursor,0,sizeof(gscFrameCursor));
}
static void GscTestLeave(void){assert(entered);entered=0;leave++;}
static int GscTestEnter(void){assert(!entered);entered=1;return 1;}
static int GscTestBeginFrame(int now,char*e){
 C1MCCursor*c=&gscFrameCursor.mapClock;
 assert(!e[0]&&now==g_frameSliceTime);
 if(fault==16){GscTestEnter();GscTestLeave();return 0;}
 if(fault==13||fault==14||fault==15){
  GscTestEnter();
  if(fault==13)snprintf(e,GSC_SESSION_ERROR_CAP,"line 1119, getkeybinding 100%% [test::beacon]");
  if(fault==15)snprintf(e,GSC_SESSION_ERROR_CAP,"sound completion lost its owner");
  GscTestDrop();GscTestLeave();return fault==15?-2:-1;
 }
 c->count=3;c->controller=fault==9?3:2;c->q.generation=11;
 c->owners[2].lease.entity.slot=107;
 return GscTestEnter();
}
static int GscTestResumeFrame(int now){return entered&&now==g_frameSliceTime;}
static int GscTestFrameExpired(void){return gscFrameDeadline();}
static int GscTestPauseFrame(void){GscTestLeave();return 0;}
static int GscTestNativeFrameAdvance(int now,int*advanced,int(*expiry)(void),char*error,size_t n){
 if(expiry&&expiry())return 2;
 if(fault==1){snprintf(error,n,"line 127, 80%% remaining");return 0;}
 if(fault==8){memset(error,'X',n-1);error[n-1]=0;return 0;}
 if(fault==7)*advanced=0;
 return 1;
}
static int GscTestBlastEventsFlush(char*e,size_t n){return fault!=2;}
static int GscTestSaveFlush(char*e,size_t n){return fault!=3;}
static int GscChangeFrame(void){return fault!=4;}
static void GscTestCheckCompleted(void){if(fault==10)gscTestCompleted=1;}
static int GscTestMoodyFrame(int now,char*e,size_t n){return 1;}
static struct { int published;uint64_t receipt; } gscTestGraph;
static int checks;
static void *gscTestSession=&checks;
static int G_Cod1NodeBadplaceFrame(void*s,uint64_t id,uint64_t receipt,int now){
 assert(s==&checks&&id==23&&receipt==41&&now==g_frameSliceTime&&entered&&!done&&!checks);
 ++checks;return fault!=11;
}
static int GscMapControllerFrames(int now,int(*expiry)(void),char*e,size_t n){
 assert(!gscTestGraph.published||checks==1);
 if(fault==5||fault==9)return 0;
 ++done;return 1;
}
static int GscTestTurretFrame(int now,int*cursor,int(*expiry)(void),char*e,size_t n){return 1;}
static int GscTestLoopFxFrame(void){return fault!=6;}
@FINISH@
@SLICE@
@DISPATCH@
static int budget(void){return suspended&&!--suspended;}
enum {G_FRAME_CLOSED=0,G_FRAME_HANDOFF=2,G_FRAME_ENTITIES,COD1_FRAME_MORE,COD1_FRAME_TAIL,COD1_FRAME_DONE};
#define G_FrameSliceExpired budget
static int advance(int levelTime,int g_frameSliceBudget){
 c1fp35Token profilePart;
 @FRAME@
 assert(g_frameSliceStage==G_FRAME_ENTITIES);return -10;
}
static void start(int kind){
 checks=0;gscTestGraph.published=kind!=12;gscTestGraph.receipt=41;
 fault=kind;drop=leave=reported=boundary=done=suspended=0;message[0]=0;
 assert(!g_scriptSliceEntered&&!entered);
 gscOrdinaryBspSelected=1;gscTestEntityMode=43;gscTestCompleted=0;
 memset(&gscFrameCursor,0,sizeof(gscFrameCursor));
}
int main(void){
 static const char*stages[]={"","GSC","combat delivery","save request","changelevel",
   "Actor controller","loop FX","","GSC","Actor controller","","badplace",""};
 int i,resume;
 for(resume=0;resume<=1;resume++)for(i=0;i<13;i++){
  int fatal=(i>=1&&i<=6)||i==8||i==9||i==11;
  start(i);
  if(resume){
   suspended=1;
   assert(!G_RunScriptSlice(g_frameSliceTime,budget)&&!drop&&!boundary&&!reported&&leave==1);
  }
  assert(G_RunScriptSlice(g_frameSliceTime,budget)==!fatal);
  assert(leave==1+resume&&drop==fatal&&reported==fatal&&boundary==!fatal&&!g_scriptSliceEntered);
  if(fatal)assert(strstr(message,stages[i])&&strstr(message,"243800"));
  if(i==1)assert(strstr(message,"80% remaining"));
  if(i==5)assert(strstr(message,"entity 107"));
  if(i==8)assert(strlen(message)>600&&strlen(message)<768);
  if(i==9)assert(!strstr(message,"entity"));
  if(i==11)assert(checks==1&&!done&&strstr(message,"zone expiry"));
  if(i==12)assert(!checks&&done==1);
  if(i==0||i==6)assert(done==1);
  if(i==7||i==10)assert(!done);
 }
 /* Yield between graph expiry and the first actor, then resume at ACTORS. */
 start(0);suspended=3;
 assert(!G_RunScriptSlice(g_frameSliceTime,budget)&&checks==1&&!done&&leave==1&&!entered);
 assert(G_RunScriptSlice(g_frameSliceTime,budget)&&checks==1&&done==1&&leave==2&&boundary==1);
 start(13);
 assert(!G_RunScriptSlice(g_frameSliceTime,budget)&&reported==1&&!boundary&&leave==1&&drop==1);
 assert(!strcmp(message,"Campaign GSC startup failed at 243800 - line 1119, getkeybinding 100% [test::beacon]"));
 start(14);
 assert(!G_RunScriptSlice(g_frameSliceTime,NULL)&&reported==1&&!boundary&&leave==1&&drop==1);
 assert(strstr(message,"startup owner retired"));
 start(15);
 assert(!G_RunScriptSlice(g_frameSliceTime,NULL)&&reported==1&&!boundary&&leave==1&&drop==1);
 assert(!strcmp(message,"Campaign GSC frame failed at 243800 - sound completion lost its owner"));
 start(13);gscTestEntityMode=20;
 assert(G_RunScriptSlice(g_frameSliceTime,NULL)&&!reported&&boundary==1&&leave==1&&drop==1);
 start(1);gscOrdinaryBspSelected=0;
 assert(G_RunScriptSlice(g_frameSliceTime,NULL)&&drop==1&&leave==1&&boundary==1&&!reported);
 start(1);gscTestEntityMode=20;
 assert(G_RunScriptSlice(g_frameSliceTime,NULL)&&drop==1&&leave==1&&boundary==1&&!reported);
 start(1);g_scriptSliceEntered=1;
 assert(G_Cod1GscTestRunFrameSlice(g_frameSliceTime,NULL)==1&&drop==1&&leave==1&&!reported);
 g_scriptSliceEntered=0;
 assert(!links);
 g_renderTestActive=1;
 start(0);suspended=3;
 assert(!G_RunScriptSlice(g_frameSliceTime,budget)&&!links&&!boundary);
 assert(G_RunScriptSlice(g_frameSliceTime,budget)&&links==1&&boundary==1);
 start(5);
 assert(!G_RunScriptSlice(g_frameSliceTime,budget)&&links==1&&!boundary&&reported==1);
 start(13);
 assert(!G_RunScriptSlice(g_frameSliceTime,NULL)&&links==1&&!boundary&&reported==1);
 puts("PASS render-test link dispatch after completion only, including pause and both failures");
 puts("PASS 29 campaign slice outcomes, 4 fixture calls, synchronous startup refusal, graph expiry, actor resume, primary error, owner and cleanup order");
 g_renderTestActive=0;
 for(int sliced=0;sliced<=1;sliced++)for(int phase=0;phase<=4;phase++){
  g_frameSliceStage=G_FRAME_SCRIPT;
  start(16);loopCalls=0;changeCurrent=1;
  gscChangeLevel.phase=phase;gscChangeLevel.last=g_frameSliceTime;
  int result=advance(g_frameSliceTime,sliced);
  if(phase==3){
   if(sliced){
    assert(result==COD1_FRAME_TAIL&&g_frameSliceStage==G_FRAME_HANDOFF);
    assert(advance(g_frameSliceTime,1)==COD1_FRAME_TAIL&&boundary==1);
    result=advance(g_frameSliceTime,0);
   }
   assert(result==COD1_FRAME_DONE&&g_frameSliceStage==G_FRAME_CLOSED&&boundary==2);
  }else assert(result==-10&&boundary==1);
  assert(loopCalls==1&&leave==1&&!reported&&!drop);
 }
 for(int i=0;i<2;i++){
  g_frameSliceStage=G_FRAME_SCRIPT;start(16);loopCalls=0;changeCurrent=i;
  gscChangeLevel.phase=3;gscChangeLevel.last=g_frameSliceTime+i;
  assert(advance(g_frameSliceTime,1)==COD1_FRAME_MORE&&reported==1&&!loopCalls&&!boundary);
  assert(strstr(message,"lost the queued changelevel"));
 }
 puts("PASS synchronous and budgeted departure, live fade and victory phases, retired and future targets");
 return 0;
}
"""


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--asan", action="store_true")
    args = parser.parse_args()
    flags = ["/Od", "/Zi", "/fsanitize=address"] if args.asan else ["/O2"]
    script = (GAME / "gsc_host/g_cod1_gsc_test.c").read_text(encoding="utf-8")
    main_c = (GAME / "g_main.c").read_text(encoding="utf-8")
    code = FIXTURE.replace("@FINISH@", script[script.index("static int GscTestFinishFrame(void){"):
                                              script.index("static int (*gscFrameDeadline)")])
    code = code.replace("@SLICE@", script[script.index("static int GscTestAbortMapFrame("):
                                          script.index("void G_Cod1GscTestRunFrame(int levelTime){")])
    code = code.replace("@DISPATCH@", main_c[main_c.index("static int G_RunScriptSlice("):
                                               main_c.index("static int G_FrameSliceExpired(void){")])
    start = main_c.index("    if (g_frameSliceStage == G_FRAME_SCRIPT) {",
                         main_c.index("static int G_RunFrameSliceImpl("))
    code = code.replace("@FRAME@", main_c[start:main_c.index("    if (g_frameSliceStage == G_FRAME_ENTITIES) {", start)])
    with tempfile.TemporaryDirectory() as output:
        path = Path(output)
        (path / "slice.c").write_text(code, encoding="utf-8")
        subprocess.run(["cl", "/nologo", "/std:c11", "/MT", "/W3", *flags,
                        "slice.c", "/link", "/incremental:no"], check=True, cwd=path)
        subprocess.run([path / "slice.exe"], check=True, cwd=path)


if __name__ == "__main__":
    main()
