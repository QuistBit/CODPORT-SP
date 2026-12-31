#!/usr/bin/env python3
"""Exercise original SP weapalt, +cod1mode, console dispatch and the PM fire-mode edge."""
import argparse
from pathlib import Path
import shutil
import subprocess
import tempfile
from run_render_material_efx_sampling import stage
from run_render_material_common import ROOT
from run_render_inventory_selection import definitions

def read(rel,overrides):
    if rel.startswith('client/') and Path(rel).name in overrides:
        return overrides[Path(rel).name]
    p=ROOT/'tools/source-revisions/campaign/src'/rel
    return (p if p.exists() else ROOT/'src'/rel).read_text("utf-8",errors="surrogateescape")

def fn(src,sig):
    i=src.index(sig)
    return src[i:src.index("\n}",i)+2]

def fixture(overrides):
    keys=read('client/cl_keys.c',overrides)
    inp=read('client/cl_input.c',overrides)
    cgame=read('client/cl_cgame.c',overrides)
    bind=read('client/cl_cod1_keybinding.inc',overrides)
    move=read('game/bg_pmove.c',overrides)
    first=move.index("int bits=pm->ps->stats[STAT_COD1_EDGES];",move.index("if(cod1Weapon && cod1Def) {"))
    edge=move[first:move.index("/* PATCH48: input intent",first)]
    switch=move[move.index("if(pm->ps->weaponstate==WEAPON_COD1_SWITCH)",first):]
    switch=switch[:switch.index("} else {\n",switch.index("if(cod1ModeEdge"))]
    private='#include "cl_cod1_mode.h"' if 'CL_Cod1ModeButton(' in keys else ''
    return "\n".join([BEGIN,private,
        fn(keys,"void Key_SetBinding("),fn(keys,"char *Key_GetBinding("),
        fn(keys,"void Key_Bind_f("),fn(keys,"void CL_KeyEvent("),fn(keys,"void Key_ClearStates("),
        fn(inp,"void IN_KeyDown("),fn(inp,"void IN_KeyUp("),
        '#include "cl_cod1_combat.h"',
        fn(cgame,"qboolean CL_GameCommand("),
        fn(bind,"static const char *CL_Cod1ScriptBinding("),
        fn(cgame,"void CL_ShutdownCGame("),
        next(x for x in read("game/bg_cod1_speed.h",overrides).splitlines() if x.startswith("#define COD1_LAND_SLOW ")),
        MID,edge,switch,"}",TEST])

BEGIN=r"""
#define COD1_WEAPONDEF_IMPLEMENTATION
#include "client.h"
#include "../game/bg_cod1_combat.h"
#include "../game/bg_cod1_friendly14.h"
#include "../game/bg_cod1_lean.h"
#include <fcntl.h>
#include <io.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#define CHECK(x) do { if(!(x)) { fprintf(stderr,"failure line %d: %s\n",__LINE__,#x); exit(2); } } while(0)
clientActive_t cl;
clientStatic_t cls;
clientConnection_t clc;
static int cgToken,uiToken;
vm_t *cgvm=(vm_t *)&cgToken,*uivm=(vm_t *)&uiToken;
static cvar_t running;
cvar_t *com_cl_running=&running,*com_sv_running;
int cvar_modifiedFlags;
qkey_t keys[MAX_KEYS];
qboolean anykeydown;
static int frame_msec=16;
static int v59,commands,events,modeErrors,checks,filesRead;
static char script[256];
static void failure(void) {CHECK(0);}
void QDECL Com_Printf(const char *msg,...) {}
void QDECL Com_Error(int severity,const char *msg,...) { fprintf(stderr,"engine error %s\n",msg);exit(3); }
static int loadConfig(const char *name,void **out) {
 CHECK(!strcmp(name,"selector.cfg"));*out=script;++filesRead;return (int)strlen(script);
}
static int callVM(vm_t *vm,int op) {
 if(vm==cgvm&&op==CG_CONSOLE_COMMAND){++commands;return 1;}
 return 0;
}
#define CM_HasV59() v59
#define VM_Call(v,op,...) callVM(v,op)
#define VM_Free(...) ((void)0)
#define FS_ReadFile loadConfig
#define FS_FreeFile(...) ((void)0)
#define FS_FOpenFileRead(...) 0
#define FS_FCloseFile(...) ((void)0)
#define Cvar_Command() 0
#define Cvar_Set(...) ((void)0)
#define Cvar_Get(...) (&running)
#define Cvar_VariableString(...) "weapalt"
#define Cvar_VariableIntegerValue(...) 0
#define SV_GameCommand() 0
#define UI_GameCommand() 0
#define CL_ForwardCommandToServer(...) failure()
#define Z_Malloc(n) calloc(1,n)
#define Z_Free free
#define CopyString _strdup
#define Com_Filter(...) 0
#define Com_Memcpy memcpy
#define Com_Memset memset
#include "../qcommon/cmd.c"
#define Console_Key(...) ((void)0)
#define Message_Key(...) ((void)0)
#define CL_Disconnect_f() failure()
#define S_StopAllSounds() failure()
#define CL_AddReliableCommand(...) ((void)0)
#define Con_ToggleConsole_f() ((void)0)
#define Key_StringToKeynum(s) ((unsigned char)tolower((s)[0]))
#define Key_KeynumToString(...) "test"
#define S_Cod1ReverbReset() ((void)0)
#define RE_Cod1SetCullDist(...) ((void)0)
#define CL_LocalClockClear() ((void)0)
#define CL_ResetSnapshotPartial() ((void)0)
#define CL_R241TraceMapReset() ((void)0)
#define CL_Cod1KeyBindingStop() ((void)0)
#define S_Cod1AmbientModuleReset() ((void)0)
#define S_Cod1VoiceModuleReset() ((void)0)
#define S_Cod1LoopModuleReset() ((void)0)
"""
MID=r"""
#define BG_AddPredictableEventToPlayerstate(e,p,ps) do{CHECK(e==EV_FILL_CLIP&&p==3);++events;}while(0)
static void step(pmove_t *pm,int ms) {
 int cod1AttackEdge=0,cod1ModeEdge=0,cod1MeleeEdge=0;
 const cwDef_t *cod1Def=CW_PSDef(pm->ps);
 struct {int msec;} pml={ms};
 CHECK(cod1Def);
"""
TEST=r"""
static char names[CW_MAX_DEFS][64],files[CW_MAX_DEFS][CW_TEXT_SIZE];
static int sizes[CW_MAX_DEFS],total;
static int word(void) { int n; CHECK(fread(&n,4,1,stdin)==1&&n>0);return n; }
static int fetch(const char *path,char *out,int cap) {
 for(int i=0;i<total;++i)if(!_stricmp(names[i],path+11)) {
  CHECK(sizes[i]<=cap);memcpy(out,files[i],sizes[i]);return sizes[i];
 }
 return -1;
}
static void load(void) {
 _setmode(_fileno(stdin),_O_BINARY);
 total=word();CHECK(total<=CW_MAX_DEFS);
 for(int i=0;i<total;++i) {
  int n=word();CHECK(n<64&&fread(names[i],1,n,stdin)==n);
  n=word();CHECK(n<CW_TEXT_SIZE&&fread(files[i],1,n,stdin)==n);sizes[i]=n;
 }
}
static void execute(const char *s) {
 Cbuf_AddText(s);Cbuf_AddText("\n");Cbuf_Execute();
}
static void game(int native,int gametype) {
 v59=native;
 cl.gameState.stringOffsets[CS_SERVERINFO]=1;
 sprintf(cl.gameState.stringData+1,"\\g_gametype\\%d",gametype);
}
static void start(void) {
 memset(&cl,0,sizeof(cl));memset(&cls,0,sizeof(cls));memset(&clc,0,sizeof(clc));
 cgvm=(vm_t *)&cgToken;cls.state=CA_ACTIVE;cls.cgameStarted=qtrue;
 game(1,GT_SINGLE_PLAYER);cl.snap.valid=qtrue;cl.serverId=-1966357119;
 cl.snap.ps.stats[STAT_HEALTH]=100;cl.snap.ps.pm_type=PM_NORMAL;cl.snap.serverTime=120;
 commands=events=0;
}
static unsigned now;
static void key(int k,int down) { CL_KeyEvent(k,down,++now); }
static int poll(void) {
 usercmd_t u={0};u.buttons=BUTTON_ATTACK;
 Cbuf_Execute();CL_Cod1CombatMove(&u);
 CHECK(u.buttons==BUTTON_ATTACK||u.buttons==(BUTTON_ATTACK|BUTTON_GESTURE));
 CHECK(!cod1ModeKey.wasPressed);
 return !!(u.buttons&BUTTON_GESTURE);
}
static void verify(int expected) {
 ++checks;if(poll()!=expected)++modeErrors;
}
static void push(int k) {key(k,1);verify(1);}
static void lift(int k) {key(k,0);verify(0);}
static void variants(void) {
 const char* roots[]={"thompson","mp44","ppsh","bar","fg42"};
 const int weapons[]={WP_THOMPSON,WP_MP44,WP_PPSH,WP_BAR,WP_FG42};
 int count=total==2?1:5;
 for(int i=0;i<count;i++) {
  pmove_t p={0};playerState_t ps={0};p.ps=&ps;
  int root=CW_AddFamily(fetch,roots[i]);CHECK(root>=0);
  p.cmd.weapon=ps.weapon=weapons[i];ps.weaponstate=WEAPON_READY;
  CHECK(CW_WeaponRoot(ps.weapon)==root&&CW_Get(root)->altIndex>=0);
  events=0;
  for(int turn=0;turn<2;turn++) {
   if(!turn)key('q',1);else execute("weapalt");
   for(int f=0;f<128;f++) {
    p.cmd.buttons=poll()?BUTTON_GESTURE:0;
    step(&p,20);
    if(!turn)key('q',1);
   }
   if(!turn)key('q',0);p.cmd.buttons=poll()?BUTTON_GESTURE:0;step(&p,20);
   ++checks;
   if(events!=turn+1||ps.weapon!=weapons[i]||ps.weaponstate!=WEAPON_READY||
      !!(ps.stats[STAT_COD1_MODE]&CW_ModeBit(weapons[i]))==turn)++modeErrors;
  }
 }
 printf("fire selector families=%d ",count);
}
int main(void) {
 int donors;
 load();running.integer=1;Cmd_Init();Cbuf_Init();
 Cmd_AddCommand("bind",Key_Bind_f);Cmd_AddCommand("weapalt",NULL);CL_Cod1CombatCommands();
 start();execute("bind m weapalt");verify(0);
 CHECK(!_stricmp(Key_GetBinding('m'),"+cod1mode"));
 execute("bind q \"WeApALt\";bind f +cod1mode");
 CHECK(!_stricmp(Key_GetBinding('q'),"weapalt"));
 if(strcmp(CL_Cod1ScriptBinding("+COD1MODE"),"weapalt"))++modeErrors;
 CHECK(!strcmp(CL_Cod1ScriptBinding("exec custom"),"exec custom"));
 for(int k=0;k<4;k++) {
  int id=k==0?'m':k==1?'q':k==2?K_MOUSE2:K_ALT;
  if(k>=2)Key_SetBinding(id,"weapalt");
  push(id);push(id);verify(1);lift(id);verify(0);
  key(id,1);key(id,0);verify(1);verify(0);
 }
 push('q');push('f');key('q',0);verify(1);lift('f');
 push('f');execute("weapalt");verify(1);verify(1);lift('f');
 push('q');execute("bind q +other");key('q',1);verify(1);lift('q');execute("bind q weapalt");
 push('q');Key_ClearStates();verify(0);
 strcpy(script,"bind x weapalt\nweapalt\n");execute("exec selector");CHECK(filesRead==1);
 verify(1);verify(0);push('x');lift('x');
 execute("vstr mode");verify(1);verify(0);
 execute("weapalt;wait;weapalt");verify(1);verify(0);
 Cmd_ExecuteString("WeApALt");verify(1);verify(0);
 execute("+cod1mode");verify(1);verify(1);execute("-cod1mode");verify(0);
 if(commands)++modeErrors;
 for(int k=0;k<4;k++) {
  int catcher=1<<k;
  start();push('q');cls.keyCatchers=catcher;
  verify(0);CHECK(!cod1ModeKey.wasPressed);
  cls.keyCatchers=0;verify(0);key('q',1);verify(0);lift('q');
  push('f');cls.keyCatchers=catcher;key('f',0);verify(0);cls.keyCatchers=0;verify(0);
  cls.keyCatchers=catcher;key('q',1);key('q',0);execute("weapalt");verify(0);
  cls.keyCatchers=0;verify(0);
 }
 for(int fault=0;fault<14;fault++) {
  for(int source=0;source<2;source++) {
   start();
   if(source)execute("weapalt");else push('q');
   switch(fault) {
    case 0:cl.serverId=-1966583677;break;
    case 1:cl.snap.ps.persistant[PERS_SPAWN_COUNT]++;break;
    case 2:--cl.snap.serverTime;break;
    case 3:cl.snap.valid=qfalse;break;
    case 4:cls.state=CA_PRIMED;break;
    case 5:clc.demoplaying=qtrue;break;
    case 6:cl.snap.ps.pm_flags=PMF_FOLLOW;break;
    case 7:cl.snap.ps.stats[STAT_HEALTH]=0;break;
    case 8:CL_ShutdownCGame();break;
    case 9:cl.snap.ps.aiChar=1;break;
    case 10:cl.snap.ps.eFlags=EF_MG42_ACTIVE;break;
    case 11:game(0,GT_SINGLE_PLAYER);break;
    case 12:game(1,GT_WOLF);break;
    case 13:cl.cameraMode=qtrue;break;
   }
   verify(0);start();verify(0);
   if(!source){key('q',1);verify(0);lift('q');}
  }
 }
 start();cl.serverId=INT_MIN;push('q');cl.snap.serverTime++;verify(1);lift('q');
 for(int k=0;k<2;k++) {
  start();game(k,k?GT_WOLF:GT_SINGLE_PLAYER);
  key('q',1);key('q',0);verify(0);execute("weapalt");verify(0);
  CHECK(commands==2);
  push('f');lift('f');
 }

 start();execute("bind q weapalt");
 /* Same physical down placed behind a pending command and executed only
  * after a map/reset. Never reinterpret it as input for the next map. */
 for(int k=0;k<9;++k) {
  start();
  execute("wait");key('q',1);verify(0);
  switch(k) {
   case 0:cl.serverId=-1966583677;break;
   case 1:cl.snap.ps.persistant[PERS_SPAWN_COUNT]++;break;
   case 2:--cl.snap.serverTime;break;
   case 3:CL_ShutdownCGame();start();break;
   case 4:game(0,GT_SINGLE_PLAYER);break;
   case 5:game(1,GT_WOLF);break;
   case 6:Key_ClearStates();break;
   case 7:cls.keyCatchers=KEYCATCH_UI;key('q',0);cls.keyCatchers=0;break;
   case 8:cls.keyCatchers=KEYCATCH_CONSOLE;break;
  }
  verify(0);key('q',0);verify(0);
 }
 start();execute("wait");key('q',1);verify(0);verify(1);lift('q');
 execute("wait");key('q',1);key('q',0);verify(0);verify(1);verify(0);
 start();execute("wait 2");key('q',1);
 cl.snap.serverTime+=25;verify(0);--cl.snap.serverTime;verify(0);verify(0);lift('q');
 start();variants();donors=commands;
 printf("checks=%d legacyDispatch=%d wrong=%d\n",checks,donors,modeErrors);
 return !!modeErrors;
}
"""

def payload(args):
    if args.main or args.manifest:
        return definitions(args)
    def packed(data):
        return len(data).to_bytes(4,"little")+data
    data=[(b"thompson",br"WEAPONFILE\altWeapon\test_mode\altSwitchTime\20"),
          (b"test_mode",br"WEAPONFILE\altWeapon\thompson\altSwitchTime\20")]
    return len(data).to_bytes(4,"little")+b"".join(packed(k)+packed(v) for k,v in data)

def run(args,overrides=None,directory=None,expected=0):
    overrides=overrides or {}
    with tempfile.TemporaryDirectory(prefix="team902mode_",dir=directory) as work:
        root=Path(work)
        stage(root)
        dst=root/"client";dst.mkdir()
        for src in (ROOT/"src/client",ROOT/"tools/source-revisions/campaign/src/client"):
            for p in src.glob("*.h"):
                shutil.copyfile(p,dst/p.name)
        for k,v in overrides.items():
            (dst/k).write_bytes(v.encode("utf-8",errors="surrogateescape"))
        (root/"qcommon/cmd.c").write_text(read("qcommon/cmd.c",overrides),encoding="utf-8")
        (dst/"test.c").write_bytes(fixture(overrides).encode("utf-8",errors="surrogateescape"))
        mode=["/Od","/Zi","/fsanitize=address"] if args.asan else ["/O2"]
        cmd=["cl","/nologo","/std:c11","/MT","/W3","/DWIN32","/D_WINDOWS",
             "/D_CRT_SECURE_NO_WARNINGS","/Gy","/Gw","/I.","/I../game","/I../qcommon",
             *mode,"test.c","../game/q_shared.c","../game/q_math.c","/link","/OPT:REF","/incremental:no"]
        subprocess.run(cmd,cwd=dst,check=True)
        result=subprocess.run([dst/"test.exe"],input=payload(args),cwd=dst)
        if result.returncode!=expected:
            raise RuntimeError(f"weapalt result {result.returncode} (expected {expected})")

if __name__=="__main__":
    parser=argparse.ArgumentParser(description=__doc__)
    source=parser.add_mutually_exclusive_group()
    source.add_argument("--main",type=Path)
    source.add_argument("--manifest",type=Path)
    parser.add_argument("--asan",action="store_true")
    run(parser.parse_args())
