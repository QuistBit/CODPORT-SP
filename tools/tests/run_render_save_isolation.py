"""Test save isolation and restored normal startup using the active GAME code."""
import argparse
from run_render_material_common import ROOT, run_probe

PREFIX = r"""
#include <assert.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#define MAX_QPATH 64
#define COD1_GSC_TEST_WIP 1
#define qtrue 1
#define qfalse 0
#define CS_SCREENFADE 1
typedef int qboolean;
static qboolean g_actorBenchmarkActive;
typedef int fileHandle_t;
typedef int gclient_t;
typedef struct { int integer,modificationCount; char string[64]; } vmCvar_t;
typedef struct { vmCvar_t *vmCvar; int modificationCount,trackChange,teamShader; const char *cvarName; } cvarTable_t;
typedef struct { int totalPlayTime,attempts,lastLoadTime; } cast_state_t;
typedef struct { int cameraPortal; } client_t;
typedef struct gentity_s {
    struct { int number; } s;
    int nextthink,health;
    void (*think)(struct gentity_s *);
    client_t *client;
} gentity_t;
static client_t cl;
static gentity_t g_entities[1],delayed;
static vmCvar_t g_playerStart,g_reloading;
static cvarTable_t gameCvarTable[]={{&g_playerStart}};
static int gameCvarTableSize=1,saveGamePending;
static struct { int time,reloadPauseTime; } level;
static struct { int totalPlayTime,lastLoadTime; } playerRunStats;
static int hidden,working,automatic,manual,persistent,restore,loads,stats,events,blocked,mode;
#define trap_Cvar_Update(x) ((void)0)
#define Q_strncpyz(d,s,n) snprintf(d,n,"%s",s)
#define Q_strcat(d,n,s) strcat(d,s)
#define va(...) "time"
#define trap_SetConfigstring(...) ((void)0)
#define trap_SendServerCommand(...) ((void)0)
#define G_RemapTeamShaders() ((void)0)
#define G_PregamePlayer() g_entities
#define G_PendingSavePlayer(v) g_entities
#define G_Spawn() (&delayed)
#define G_EnableRenderingAfterLoad NULL
#define G_PlayerRunStatsReset() ((void)0)
#define Cod1BindingPauseReset() ((void)0)
#define Cod1BindingPauseCommit(p) ((void)0)
#define G_LoadGame(p) (++loads)
#define G_LoadPersistant() (++restore)
#define AICast_Active() 1
#define AICast_ScriptEvent(...) (++events)
#define AICast_CastScriptThink() ((void)0)
#define AICast_GetCastState(n) ((cast_state_t*)0)
#define G_Cod1GscTestBlocksRawSave() blocked
#define G_Cod1AuthorFogBlocksRawSave() 0
#define G_Printf(...) ((void)0)
static void trap_Cvar_Set(const char *k,const char *v) {
    if (!strcmp(k,"cg_norender")) hidden=atoi(v);
    if (!strcmp(k,"g_playerstart")) g_playerStart.integer=atoi(v);
    if (!strcmp(k,"g_totalPlayTime") || !strcmp(k,"g_attempts")) ++stats;
}
static void trap_Cvar_VariableStringBuffer(const char *k,char *s,int n) {
    if (!strcmp(k,"mapname")) snprintf(s,n,"demo");
    else snprintf(s,n,"%d",mode);
}
"""

MAIN = r"""
static void enter(int diagnostic) {
    g_renderTestActive=diagnostic;
    saveGamePending=1;
    g_playerStart.integer=1;
    g_playerStart.modificationCount++;
    level.time+=2000;
    G_CheckPendingSaveGame();
    assert(!saveGamePending && level.reloadPauseTime==level.time+1100);
    G_UpdateCvars();
    assert(!hidden && !g_playerStart.integer);
    G_PlayerRunAgePlayTime();
}
int main(void) {
    g_entities[0].client=&cl;
    enter(1); enter(1);
    assert(!G_SaveGame(NULL) && !G_SaveGame("manual") && !G_SavePersistant("next"));
    g_actorBenchmarkActive=1;
    enter(0);
    assert(!G_SaveGame(NULL) && !G_SaveGame("manual") && !G_SavePersistant("next"));
    assert(!working && !automatic && !manual && !persistent && !restore && !loads && !stats && !events);
    g_actorBenchmarkActive=0;
    enter(0);
    assert(working==1 && automatic==1 && restore==1 && stats==3 && events==1);
    assert(G_SaveGame("manual") && G_SavePersistant("next"));
    blocked=1;
    assert(!G_SaveGame("manual"));
    assert(manual==1 && persistent==1);
    mode=1; saveGamePending=1;
    G_CheckPendingSaveGame();
    assert(!saveGamePending && loads==1 && restore==1);
    puts("PASS");
    return 0;
}
"""


def source():
    game = ROOT / "tools/source-revisions/campaign/src/game"
    main = (game / "g_main.c").read_text("utf-8")
    save = (game / "g_save.c").read_text("utf-8")

    def function(text, start):
        i = text.index(start)
        return text[i:text.index("\n}", i) + 2]

    # End the real save functions at the first stateful operation. The
    # counters stand in for the existing filesystem and serialization.
    raw = function(save, "qboolean G_SaveGame( char *username )")
    raw = raw[:raw.index("{")+1] + raw[raw.index("\n", raw.index("int playtime, minutes;")):]
    raw = raw[:raw.index("//if (reloading)")] + r"""
    if (!username) working++;
    else if (!strcmp(username,"autosave\\demo")) automatic++;
    else manual++;
    return qtrue;
}
"""
    pers = function(save, "qboolean G_SavePersistant( char *nextmap )")
    pers = pers[:pers.index("{")+1] + pers[pers.index("\n", pers.index("int persid;")):]
    pers = pers[:pers.index("saveByteCount = 0;")] + "persistent++; return qtrue;\n}"
    return "\n".join([PREFIX, function(main, "static qboolean g_renderTestActive;"),
                      raw, pers, function(save, "void G_PlayerRunAgePlayTime( void ) {"),
                      function(save, "void G_CheckPendingSaveGame( void ) {"),
                      function(main, "void G_UpdateCvars( void ) {"), MAIN])


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--asan", action="store_true")
    assert run_probe(source(), "game", parser.parse_args().asan) == ["PASS"]
    print("Render test save isolation and normal startup OK")
