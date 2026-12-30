"""Synthetic server/CM/GAME admission, including a normal spmap after a probe."""
import argparse
from zlib import crc32
from run_render_material_common import ROOT, run_probe

PREFIX = r"""
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <assert.h>
#ifdef _WIN32
#include <direct.h>
#define MKDIR(p) _mkdir(p)
#else
#include <sys/stat.h>
#define MKDIR(p) mkdir(p,0700)
#endif
#define MAX_QPATH 64
#define MAX_INLINE_MODELS 510
#define MAX_OSPATH 256
#define CVAR_SERVERINFO 1
#define CVAR_USERINFO 2
#define CVAR_LATCH 4
#define RELOAD_NEXTMAP 2
#define GT_SINGLE_PLAYER 2
#define GT_FFA 0
#define qtrue 1
#define qfalse 0
#define YAW 1
#define VectorClear(a) memset(a,0,sizeof(a))
#define Com_sprintf snprintf
#define Q_strncpyz(d,s,n) snprintf(d,n,"%s",s)
#define Q_stricmp strcmp
#define Q_stricmpn strncmp
#define Com_Printf(...) ((void)0)
#define Cvar_Get(...) ((void)0)
#define Cvar_SetValue(...) ((void)0)
#define Cvar_SetLatched(...) ((void)0)
#define SV_MapAvailable(name) 1
#define SV_FinishFrameSlice() ((void)0)
static int saveReads;
/* No real save file is opened. Even a failed read counts as a probe. */
#define FS_ReadFile(path,ptr) (*(ptr)=NULL,++saveReads,-1)
#define Q_strncmp strncmp
#define Q_strcat(d,n,s) strcat(d,s)
#define va(fmt,s) (s)
#define SV_RestartAccepted(...) abort()
#define Cbuf_ExecuteText(...) abort()
static int com_frameTime=1;
static struct { int serverId,restartTime; } sv;
#define Hunk_FreeTempMemory(ptr) ((void)0)
#define SV_ReadSaveGameHeader(name,buf,size,map,time) ((void)(time),0)
#define SV_CopyCurrentSave(...) 0
typedef unsigned char byte;
typedef int qboolean;
typedef float vec3_t[3];
typedef struct { char string[128]; int integer; } cvar_t;
static cvar_t map={"",0},owner,crc,models,game={"",GT_SINGLE_PLAYER},off,server;
static cvar_t *sv_mapname=&map,*sv_gametype=&game,*sv_reloading=&off;
static cvar_t *com_dedicated=&off,*com_sv_running=&server;
static struct { int time,initialized; } svs;
static cvar_t g_gametype={"",GT_SINGLE_PLAYER};
static struct { int numSpawnVars; char *spawnVars[8][2]; } level;
static int launches,privates,fromPak=1,selected=1;
static const char *args[]={"sprtmap","testmap","@CRC@"};

static int Cmd_Argc(void) { return 3; }
static const char *Cmd_Argv(int i) { return args[i]; }
static const char *Cvar_VariableString(const char *k) {
    if (!strcmp(k,"fs_homepath")) return "home";
    if (!strcmp(k,"fs_basepath")) return "base";
    if (!strcmp(k,"fs_cdpath")) return "retail";
    if (!strcmp(k,"mapname")) return map.string;
    if (!strcmp(k,"sv_rtMap")) return owner.string;
    if (!strcmp(k,"sv_rtCrc")) return crc.string;
    if (!strcmp(k,"sv_rtCount")) return models.string;
    return "";
}
static int Cvar_VariableIntegerValue(const char *k) {
    if (!strcmp(k,"rt_batch") || !strcmp(k,"rt_exit") || !strcmp(k,"rt_trace")) return selected;
    return atoi(Cvar_VariableString(k));
}
#define trap_Cvar_VariableIntegerValue Cvar_VariableIntegerValue
#define trap_Cvar_VariableStringBuffer(k,s,n) Q_strncpyz(s,Cvar_VariableString(k),n)
static void Cvar_Set(const char *k,const char *v) {
    assert(strncmp(k,"g_cod1",6)!=0);
    if (!strcmp(k,"sv_rtMap")) strcpy(owner.string,v);
    if (!strcmp(k,"sv_rtCrc")) strcpy(crc.string,v);
    if (!strcmp(k,"sv_rtCount")) strcpy(models.string,v);
}
static int FS_FileIsInPAK(const char *p,int *unused) {
    (void)unused; return fromPak && !strcmp(p,"maps/testmap.bsp");
}
static void G_SpawnString(const char *name,const char *def,char **out) {
    int i;
    *out=(char*)def;
    for (i=0;i<level.numSpawnVars;i++) if (!strcmp(name,level.spawnVars[i][0])) *out=level.spawnVars[i][1];
}

static void SV_SpawnServer(char *name,qboolean killBots);
"""

MAIN = r"""
static void SV_SpawnServer(char *name,qboolean killBots) {
    byte bytes[272]="123456789";
    assert(killBots);
    strcpy(map.string,name);
    ++launches;
    if (!strcmp(args[0],"sprtmap")) {
        assert(SV_RenderBspActive());
        assert(CM_RenderBspMatch("maps/testmap.bsp",bytes,272));
        assert(!CM_RenderBspMatch("maps/other.bsp",bytes,272));
        bytes[33]=1;
        assert(!CM_RenderBspMatch("maps/testmap.bsp",bytes,272));
        Cvar_Set("sv_rtCount","5");
        assert(!G_RenderBspStart(1));
        assert(G_RenderBspStart(0) && rtBsp.active);
        level.numSpawnVars=1;
        level.spawnVars[0][0]="classname";
        level.spawnVars[0][1]="actor_soldier";
        assert(RT_BspRecord()==0);
        level.spawnVars[0][1]="info_player_start";
        level.numSpawnVars=3;
        level.spawnVars[1][0]="origin"; level.spawnVars[1][1]="15 13 43";
        level.spawnVars[2][0]="angle"; level.spawnVars[2][1]="123";
        assert(RT_BspRecord()==1);
        assert(rtBsp.start.source==2 && rtBsp.start.origin[0]==15 && rtBsp.start.angles[1]==123);
        assert(RT_BspRecord()<0);
        level.spawnVars[0][1]="script_brushmodel";
        level.numSpawnVars=4;
        level.spawnVars[3][0]="model"; level.spawnVars[3][1]="*4";
        assert(RT_BspRecord()==0 && rtBsp.brush[4].source==4);
        assert(G_RenderBspIndex("*4")==4 && !G_RenderBspIndex("*5") && !G_RenderBspIndex("*04"));
        assert(!G_RenderBspIndex("*-1") && !G_RenderBspIndex("*0") && !G_RenderBspIndex("*4x"));
        assert(RT_BspRecord()==0 && rtBsp.brush[4].source<0);
        ++privates;
    } else {
        assert(!SV_RenderBspActive());
        assert(!*owner.string && !*crc.string && !atoi(models.string));
        assert(G_RenderBspStart(0) && !rtBsp.active && !rtBsp.start.source);
    }
    svs.initialized=1;
    server.integer=1;
}

int main(void) {
    FILE *f;
    sv_rtMap=&owner;
    SV_Map_f();
    assert(!launches);
    assert(!MKDIR("home") && !MKDIR("home/main"));
    f=fopen("home/main/render_test.bspcase","wb"); assert(f);
    fputs("#render_test_bsp_v1\nmaps/testmap.bsp @CRC@\n",f); fclose(f);
    selected=0; SV_Map_f(); selected=1;
    fromPak=0; SV_Map_f(); fromPak=1;
    args[2]="f00dcafe"; SV_Map_f(); args[2]="@CRC@";
    assert(!launches);
    SV_Map_f();
    assert(launches==1 && privates==1);
    SV_Map_f();
    assert(launches==1);
    args[0]="spmap";
    args[1]="save/checkpoint.svg";
    SV_LoadGame_f(); SV_Map_f();
    assert(!saveReads && launches==1);
    args[1]="testmap";
    SV_Map_f();
    args[1]="pathfinder";
    SV_Map_f();
    assert(launches==3 && privates==1);
    args[1]="save/checkpoint.svg";
    SV_LoadGame_f(); SV_Map_f();
    assert(saveReads==2); /* a real map with batch cvars is still a real map */
    strcpy(map.string,"render_test");
    SV_LoadGame_f(); SV_Map_f();
    assert(saveReads==2);
    selected=0;
    SV_LoadGame_f(); SV_Map_f();
    assert(saveReads==4); /* interactive spmap can load a user's saved campaign */
    puts("PASS");
    return 0;
}
"""


def source():
    def read(name):
        return (ROOT / name).read_text("utf-8")
    commands = read("src/server/sv_ccmds.c")
    begin = commands.index("static void SV_Map_f( void ) {")
    end = commands.index("\n}", begin) + 2
    game = "tools/source-revisions/campaign/src/game/"
    load = commands.index("SV_LoadGame_f( void ) {")
    load = commands.rindex("\n", 0, load) + 1
    load_end = commands.index("\n}", load) + 2
    parts = [PREFIX, read("src/server/sv_cod1_render_bsp.inc"), read("src/qcommon/cm_cod1_render_bsp.inc"),
             read(game+"g_cod1_render_bsp_spawn.inc"), commands[begin:end], commands[load:load_end], MAIN]
    return "\n".join(parts).replace("@CRC@", f"{crc32(b'123456789' + bytes(263)):08x}")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--asan", action="store_true")
    assert run_probe(source(), "game", parser.parse_args().asan) == ["PASS"]
    print("Private BSP admission and repeated ordinary spmap OK")
