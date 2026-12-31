"""Use the original menu handlers and the same campaign descriptors as the server."""
import argparse
from pathlib import Path
import subprocess
import tempfile

ROOT = Path(__file__).resolve().parents[2]

CHECK = r"""
#include <assert.h>
#include <stdarg.h>
#include <stdio.h>
#include <string.h>
#include "gsc_host/g_cod1_campaign_entry47.h"
typedef int qboolean;
enum {qfalse,qtrue,WINDOW_VISIBLE=4,RELOAD_SAVEGAME=1,GT_SINGLE_PLAYER=2,EXEC_APPEND=2,MAX_QPATH=64};
typedef struct {struct {int flags;} window;} menuDef_t;
typedef struct {menuDef_t*parent;} itemDef_t;
static menuDef_t death,mainMenu;
static itemDef_t item={&death};
static int running,mode,reload,paused,mainOpen,prompt,closed,saveQueries,commands;
static int entry,shown;
static const char*map;
static char executed[160],backdrop[MAX_QPATH];
#define Q_stricmp _stricmp
static const char*va(const char*fmt,...){
 static char b[160];va_list a;va_start(a,fmt);vsnprintf(b,sizeof(b),fmt,a);va_end(a);return b;
}
static float value(const char*k){
 if(!strcmp(k,"sv_running"))return (float)running;
 if(!strcmp(k,"sv_missionEntry"))return (float)entry;
 if(!strcmp(k,"g_gametype"))return (float)mode;
 if(!strcmp(k,"g_reloading"))return (float)reload;
 assert(0);return -1;
}
static void get(const char*k,char*out,int size){
 const char*text=!strcmp(k,"mapname")?map:!strcmp(k,"g_lastSaveGame")?"legacy":backdrop;
 assert(strlen(text)<(size_t)size);strcpy_s(out,size,text);
}
static void set(const char*k,const char*text){
 assert(!strcmp(k,"cg_victoryscreen_backdrop"));strcpy_s(backdrop,sizeof(backdrop),text);
}
static void pause(int on){paused=on;}
static int exists(const char*f){++saveQueries;return !strcmp(f,"legacy");}
static void execute(int when,const char*what){
 assert(when==EXEC_APPEND);++commands;strcpy_s(executed,sizeof(executed),what);
}
static void run(char**script){assert(!strcmp(*script,"closeingame"));++closed;}
static struct {
 float(*getCVarValue)(const char*);
 void(*getCVarString)(const char*,char*,int);
 void(*setCVar)(const char*,const char*);
 void(*Pause)(int);
 int(*savegameExists)(const char*);
 void(*executeText)(int,const char*);
 void(*runScript)(char**);
}dc={value,get,set,pause,exists,execute,run};
#define DC (&dc)
static menuDef_t*Menus_FindByName(const char*n){assert(!strcmp(n,"deadscreen"));return &death;}
static void Menus_CloseByName(const char*n){assert(!strcmp(n,"deadscreen"));death.window.flags=0;paused=0;}
static void Menus_OpenByName(const char*n){
 if(!strcmp(n,"main")){assert(!death.window.flags&&paused&&!mainOpen);mainOpen=1;}
 else{assert(!strcmp(n,"restart_popmenu")&&mainOpen);++prompt;}
}
static int String_Parse(char**args,const char**v){*v=*args;return 1;}
static void Menu_ShowItemByName(menuDef_t*m,const char*name,int show){
 assert(m==&mainMenu&&!strcmp(name,"resume"));shown=show;
}
#define trap_Cvar_VariableStringBuffer get
#define trap_Cvar_Set set
static void COM_StripExtension(const char*s,char*out){
 size_t len=strcspn(s,".");assert(len<MAX_QPATH);memcpy(out,s,len);out[len]=0;
}
@UI@
static void reset(const char*name){
 map=name;running=1;mode=GT_SINGLE_PLAYER;reload=RELOAD_SAVEGAME;
 item.parent=&death;death.window.flags=WINDOW_VISIBLE;
 paused=1;mainOpen=prompt=closed=commands=saveQueries=0;executed[0]=0;
}
static void action(char*name){Script_Exec(&item,&name);}
static void testMenus(void){
 int n=0;
 for(unsigned i=0;i<sizeof(c1cp47Routes)/sizeof(c1cp47Routes[0]);i++){
  reset(c1cp47Routes[i].map);
  action("loadgame_continue");
  assert(mainOpen&&paused&&prompt==1&&!commands&&!closed&&!saveQueries&&!death.window.flags);
  item.parent=&mainMenu;action("loadgame_restart");
  assert(commands==1&&closed==1&&!strcmp(executed,"map_restart 0\n"));
  reset(map);
  char*name="main";
  Script_Open(&item,&name);
  assert(mainOpen&&paused&&!prompt&&!commands&&!saveQueries&&!death.window.flags);
  reset(map);action("loadgame_restart");
  assert(commands==1&&closed==1&&!strcmp(executed,"map_restart 0\n"));
  ++n;
 }
 for(int fault=0;fault<9;fault++){
  reset("pathfinder");
  switch(fault){
   case 0:running=0;break;
   case 1:mode++;break;
   case 2:reload=0;break;
   case 3:reload=4;break;
   case 4:death.window.flags=0;break;
   case 5:item.parent=&mainMenu;break;
   case 6:map="pathfinder_extra";break;
   case 7:map="actor_benchmark";break;
   case 8:map="";break;
  }
  action("loadgame_continue");
  assert(!mainOpen&&!prompt&&commands==1&&!closed&&saveQueries==1&&!strcmp(executed,"loadgame legacy\n"));
 }
 for(int i=0;i<4;i++){
  char*name="resume";
  reset("pathfinder");item.parent=&mainMenu;entry=i&1;running=i>>1;shown=0;
  Script_Cod1SaveHide(&item,&name);assert(shown);
  action("loadgame_continue");
  assert(commands==1&&!strcmp(executed,i==1?"spresume\n":"loadgame legacy\n"));
  assert(saveQueries==(i==1?0:2));
 }
 entry=1;reset("pathfinder");action("loadgame_continue");
 assert(mainOpen&&prompt==1&&!commands);
 printf("PASS %d registered death menus, direct restart, mission entry, prompt and nine exclusions\n",n);
}
static void testArt(void){
 const char*names[]={"american","british","russian"};
 for(unsigned i=0;i<3;i++){
  char expected[MAX_QPATH];
  sprintf_s(expected,sizeof(expected),"levelshots/victoryscreen/victory_%s",names[i]);
  sprintf_s(backdrop,sizeof(backdrop),"%s.jpg",expected);
  UI_Cod1VictoryBackdrop();assert(!strcmp(expected,backdrop));
  UI_Cod1VictoryBackdrop();assert(!strcmp(expected,backdrop));
 }
 backdrop[0]=0;UI_Cod1VictoryBackdrop();assert(!strcmp(backdrop,"levelshots/victoryscreen/victory_american"));
 puts("PASS three victory backgrounds, image suffix, repeated open and default");
}
int main(void){testMenus();testArt();return 0;}
"""


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--asan", action="store_true")
    args = parser.parse_args()
    shared = (ROOT / "src/ui/ui_shared.c").read_text(encoding="utf-8")
    main_ui = (ROOT / "src/ui/ui_main.c").read_text(encoding="utf-8")
    code = []
    for src, name in [(shared, "static qboolean CoD_LocalCampaignMenu("),
                      (shared, "static qboolean CoD_MissionEntryAvailable("),
                      (shared, "static void Script_Cod1SaveHide("),
                      (shared, "static qboolean CoD_OpenFailedCampaignMain("),
                      (shared, "void Script_Open("), (shared, "void Script_Exec("),
                      (main_ui, "static void UI_Cod1VictoryBackdrop(")]:
        start = src.index(name)
        code.append(src[start:src.index("\n}", start) + 2])
    flags = ["/Od", "/Zi", "/fsanitize=address"] if args.asan else ["/O2"]
    with tempfile.TemporaryDirectory() as temp:
        path = Path(temp)
        (path / "menus.c").write_text(CHECK.replace("@UI@", "\n".join(code)), encoding="utf-8")
        subprocess.run(["cl", "/nologo", "/std:c11", "/MT", "/W3",
                        "/I" + str(ROOT / "tools/source-revisions/campaign/src/game"), *flags,
                        "menus.c", "/link", "/incremental:no"], cwd=path, check=True)
        subprocess.run([path / "menus.exe"], cwd=path, check=True)


if __name__ == "__main__":
    main()
