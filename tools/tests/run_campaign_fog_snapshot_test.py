"""Campaign AI fog snapshots across the first CGAME snapshot and queued fogswitch."""
from pathlib import Path
import argparse
import subprocess
import tempfile

ROOT = Path(__file__).resolve().parents[2]
CAMPAIGN = ROOT / "tools/source-revisions/campaign/src"


def function(source, signature):
    start = source.index(signature)
    return source[start:source.index("\n}", start) + 2] + "\n"


def source():
    game = (CAMPAIGN / "game/g_spawn.c").read_text(encoding="utf-8")
    host = (CAMPAIGN / "game/gsc_host/g_cod1_gsc_test.c").read_text(encoding="utf-8")
    commands = (ROOT / "src/game/g_cmds.c").read_text(encoding="utf-8")
    client = (ROOT / "src/cgame/cg_servercmds.c").read_text(encoding="utf-8")
    snapshot = (CAMPAIGN / "cgame/cg_snapshot.c").read_text(encoding="utf-8")
    initial = function(snapshot, "void CG_SetInitialSnapshot(")
    assert initial.index("CG_ExecuteNewServerCommands(") < initial.index("CG_Cod1DirectFogApplyRetained(")
    initial = initial[initial.index("#if defined(COD1_DIRECT_FOG_WIP)"):initial.index("// set our local weapon")]
    real = "".join(function(game, "qboolean G_Cod1DirectFog" + name + "(")
                   for name in ("Event", "Clear", "RetainedActive", "Visibility"))
    real += function(host, "static int GscTestFog(")
    real += function(commands, "void G_setfog(") + function(commands, "void Cmd_Fogswitch_f(")
    real += client[client.index("static void CG_Cod1DirectFogSwitchOff("):
                   client.index("static void CG_Cod1DirectFogCommand(")]
    real += function(client, "void CG_Cod1DirectFogApplyRetained(")
    real += function(client, "qboolean CG_Cod1DirectFogOwnsState(")
    return FIXTURE.replace("@REAL@", real).replace("@INITIAL@", initial)


FIXTURE = r"""
#include <assert.h>
#include <stdint.h>
#include "src/game/bg_cod1_direct_fog.h"
#define COD1_DIRECT_FOG_WIP 1
typedef int qboolean;
enum {qfalse,qtrue,CS_FOGVARS=29,FOG_CMD_SWITCHFOG,FOG_MAP,FOG_SERVER};
typedef struct {float near_dist,far_dist,density,red,green,blue; int transition_ms;} GscFogEvent;
static int gscTestEntityMode=10,gscTestStopRequested,g_cod1MapEntities=1;
static uint64_t gscTestId=17;
static int GscTestModuleReadCurrent(void){return 1;}
static int cgCod1DirectFogMap=1,cgCod1DirectFogSawLive;
static cod1FogCacheKind_t cgCod1DirectFogOwnership;
static char cgCod1DirectFogAppliedCache[COD1_DIRECT_FOG_WIRE_BYTES];
static char cache[COD1_DIRECT_FOG_WIRE_BYTES];
static int queued,sets,sends,renderer,missingTerminator,retireMap;
static char *ConcatArgs(int i){assert(i==1);return "0";}
static void Q_strncpyz(char *dst,const char *src,size_t cap){
 assert(strlen(src)<cap);strcpy(dst,src);
}
static void trap_SetConfigstring(int index,const char *s){
 assert(index==CS_FOGVARS);Q_strncpyz(cache,s,sizeof(cache));sets++;
}
static const char *CG_ConfigString(int index){assert(index==CS_FOGVARS);return cache;}
static void trap_GetConfigstring(int index,char *dst,size_t cap){
 if(missingTerminator)memset(dst,'0',cap);
 else Q_strncpyz(dst,CG_ConfigString(index),cap);
 if(retireMap)g_cod1MapEntities=0;
}
static void trap_SendServerCommand(int client,const char *s){
 assert(client==-1&&!strncmp(s,"fog ",4));sends++;
}
static void trap_SendClientCommand(const char *s){assert(!strcmp(s,"fogswitch 0"));queued++;}
static void trap_Cvar_VariableStringBuffer(const char *name,char *dst,size_t n){
 assert(!strcmp(name,"r_savegameFogColor")||!strcmp(name,"r_mapFogColor"));Q_strncpyz(dst,"0",n);
}
#define trap_Cvar_Set(name,value) ((void)0)
#define trap_R_SetFog(...) (++renderer)
#define G_Printf(...) ((void)0)
#define CG_Printf(...) ((void)0)
static const char *va(const char *fmt,const char *value){
 static char command[128];
 int n=snprintf(command,sizeof(command),fmt,value);
 assert(n>0&&n<(int)sizeof(command));return command;
}
#define Q_stricmp strcmp
@REAL@
static void firstSnapshot(void){
 char buf[64];
 cgCod1DirectFogOwnership=COD1_FOG_UNOWNED;
 cgCod1DirectFogAppliedCache[0]=0;
 queued=renderer=0;
@INITIAL@
}
static void rejected(const char *wire){
 cod1DirectFogVisibility_t out,before;
 memset(&out,0x55,sizeof(out));before=out;
 if(wire&&strlen(wire)<sizeof(cache)){
  strcpy(cache,wire);
  assert(!G_Cod1DirectFogVisibility(&out)&&!memcmp(&out,&before,sizeof(out)));
 }
 assert(!Cod1DirectFogVisibilityFromCache(wire,&out)&&!memcmp(&out,&before,sizeof(out)));
}
int main(void){
 static const char *const invalid[]={NULL,"00","0.0","-0","+0","0 "," 0","0\n","0\t","0 0",
  "0 15000 1 0 0 0 0","1","none","C1DFOG1","C1DFOG1bad","C1DFOG1 clear ",
  "C1DFOG1 0 15000 1 0 0 0 1","C1DFOG1 0 15000 1.000000 0 0 0 0"};
 const GscFogEvent maps[]={{0,15000,1,.1f,.1f,.13f,0},{0,16500,1,.7f,.85f,1,0}};
 cod1DirectFogVisibility_t empty,off,clear,before,after;
 char longWire[COD1_DIRECT_FOG_WIRE_BYTES+1];
 unsigned i;
 assert(G_Cod1DirectFogVisibility(&empty)&&!empty.retained[0]&&empty.squared==FLT_MAX);
 firstSnapshot();assert(queued==2&&!renderer&&!sets);
 Cmd_Fogswitch_f();Cmd_Fogswitch_f();
 assert(sets==2&&!sends&&!G_Cod1DirectFogRetainedActive()&&!strcmp(cache,"0"));
 assert(G_Cod1DirectFogVisibility(&off)&&off.distance==FLT_MAX&&off.squared==FLT_MAX);
 assert(!strcmp(off.retained,"0")&&memcmp(&empty,&off,sizeof(off)));
 assert(G_Cod1DirectFogVisibility(&after)&&!memcmp(&off,&after,sizeof(off)));
 for(i=0;i<2;++i){
  int writes;unsigned j;
  cache[0]=0;firstSnapshot();assert(queued==2);
  for(j=0;j<=i;++j)assert(GscTestFog(NULL,gscTestId,0,&maps[i]));
  assert(G_Cod1DirectFogVisibility(&before)&&before.squared<FLT_MAX);
  assert(before.distance>maps[i].far_dist*.82f&&before.distance<maps[i].far_dist*.84f);
  writes=sets;
  /* The first snapshot may already have queued both commands before GAME publishes fog. */
  Cmd_Fogswitch_f();Cmd_Fogswitch_f();assert(sets==writes);
  assert(G_Cod1DirectFogVisibility(&after)&&!memcmp(&before,&after,sizeof(before)));
  /* A retained target published before the snapshot suppresses both commands in CGAME. */
  firstSnapshot();assert(!queued&&renderer==2&&cgCod1DirectFogOwnership==COD1_FOG_SET);
 }
 assert(sends==3&&G_Cod1DirectFogClear(0));
 firstSnapshot();assert(!queued&&renderer==1&&cgCod1DirectFogOwnership==COD1_FOG_CLEAR);
 Cmd_Fogswitch_f();assert(G_Cod1DirectFogVisibility(&clear)&&clear.squared==FLT_MAX);
 assert(!strcmp(clear.retained,COD1_DIRECT_FOG_CLEAR_CACHE)&&memcmp(&clear,&off,sizeof(clear)));
 strcpy(cache,"C1DFOG1bad");firstSnapshot();assert(!queued&&!renderer);
 Cmd_Fogswitch_f();assert(!strcmp(cache,"C1DFOG1bad")&&!G_Cod1DirectFogVisibility(&after));
 for(i=0;i<sizeof(invalid)/sizeof(*invalid);++i)rejected(invalid[i]);
 memset(longWire,'0',sizeof(longWire)-1);longWire[sizeof(longWire)-1]=0;rejected(longWire);
 strcpy(cache,"0");after=clear;
 missingTerminator=1;assert(!G_Cod1DirectFogVisibility(&after));missingTerminator=0;
 retireMap=1;assert(!G_Cod1DirectFogVisibility(&after));retireMap=0;
 assert(!G_Cod1DirectFogVisibility(&after)&&!memcmp(&after,&clear,sizeof(after)));
 g_cod1MapEntities=1;assert(!G_Cod1DirectFogVisibility(NULL));
 puts("PASS initial and delayed fogswitch, script fog, no-fog wire identity and invalid states");
 return 0;
}
"""


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--asan", action="store_true")
    flags = ["/Od", "/Zi", "/fsanitize=address"] if parser.parse_args().asan else ["/O2"]
    with tempfile.TemporaryDirectory() as work:
        path = Path(work)
        (path / "fog.c").write_text(source(), encoding="utf-8")
        subprocess.run(["cl", "/nologo", "/std:c11", "/MT", "/W3", "/fp:precise",
                        "/D_CRT_SECURE_NO_WARNINGS", "/I", ROOT, *flags, "fog.c",
                        "/link", "/incremental:no"], cwd=path, check=True)
        subprocess.run([path / "fog.exe"], cwd=path, check=True)


if __name__ == "__main__":
    main()
