/* Actual command handlers and actual header validator. FS/VM are observed. */
#include <assert.h>
#include <stdarg.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>

typedef int qboolean;
typedef unsigned char byte;
typedef int fileHandle_t;
enum { qfalse=0, qtrue=1, MAX_QPATH=64, MAX_OSPATH=256, SAVE_VERSION=18, SAVE_INFOSTRING_LENGTH=1024,
       SS_GAME=1, SS_LOADING, GT_SINGLE_PLAYER, GT_FFA, RELOAD_NEXTMAP,
       CVAR_SERVERINFO=1, CVAR_USERINFO=2, CVAR_LATCH=4, SNAPFLAG_SERVERCOUNT=1,
       CS_WARMUP, CS_CONNECTED, CS_ACTIVE, NA_BOT, GAME_RUN_FRAME, GAME_CLIENT_CONNECT, EXEC_APPEND };
typedef struct { int integer, modified; char string[MAX_QPATH]; } cvar_t;
typedef struct { int state,lastUsercmd; struct {struct {int type;} remoteAddress;} netchan; } client_t;
static struct {int restartTime,serverId,restartedServerId,state,restarting;} sv;
static struct {int time,snapFlagServerBit,initialized;client_t *clients;} svs;
static cvar_t reloading, running, gametype, maxclients, mapCvar;
static cvar_t *sv_reloading=&reloading, *com_sv_running=&running, *sv_gametype=&gametype,
              *sv_maxclients=&maxclients, *sv_mapname=&mapCvar;
static int com_frameTime,gvm;
static int held,drains,mutations,freed,owned,spawns,restarts,writeCount,failCopy;
static int bsp,loading,cheats,spawnTime,killBotsSeen;
static byte save[320], current[320];
static char args[2][MAX_QPATH], recordedSave[MAX_QPATH], spawned[MAX_QPATH], queued[170];
static cvar_t dedicated,*com_dedicated=&dedicated;
static int buildMode, requestedGame, benchExit;
static int entryAvailable,entrySkill,entryUserSkill,entryToken;
static char extraBsp[MAX_QPATH];

static void Q_strncpyz(char *to,const char *from,int size) {snprintf(to,size,"%s",from);}
#define Q_strcmp strcmp
#define Q_strncmp strncmp
#ifdef _WIN32
#define Q_stricmp _stricmp
#define Q_stricmpn _strnicmp
#else
#include <strings.h>
#define Q_stricmp strcasecmp
#define Q_stricmpn strncasecmp
#endif
static void Q_strcat(char *to,int size,const char *text){strncat(to,text,(size_t)(size-1-strlen(to)));}
#define Com_sprintf snprintf
static void Com_Printf(const char *fmt,...){(void)fmt;}
static char *va(const char *fmt,...) {
    static char out[512]; va_list ap;
    va_start(ap,fmt);vsnprintf(out,sizeof(out),fmt,ap);va_end(ap);return out;
}
static char *Cmd_Argv(int i){return args[i];}
static int Cmd_Argc(void){return args[1][0]?2:1;}
static int Cvar_VariableIntegerValue(const char *name) {
    if(!strcmp(name,"com_buildScript"))return buildMode;
    if(!strcmp(name,"savegame_loading"))return loading;
    if(!strcmp(name,"sv_cheats")) return cheats;
    if(!strcmp(name,"ab_exit")) return benchExit;
    return 0;
}
#define Cvar_VariableValue Cvar_VariableIntegerValue
static char *Cvar_VariableString(const char *name){assert(!strcmp(name,"mapname"));return mapCvar.string;}
static void Cvar_Set(const char *name,const char *value) {
    assert(!held);++mutations;
    if(!strcmp(name,"g_gametype"))requestedGame=atoi(value);
    if(!strcmp(name,"g_gameskill"))entrySkill=atoi(value);
    if(!strcmp(name,"g_spSkill"))entryUserSkill=atoi(value);
    if(!strcmp(name,"savegame_loading"))loading=atoi(value);
    if(!strcmp(name,"g_reloading"))reloading.integer=atoi(value);
    if(!strcmp(name,"savegame_filename"))Q_strncpyz(recordedSave,value,sizeof(recordedSave));
    if(!strcmp(name,"sv_cheats"))cheats=atoi(value);
}
static void Cvar_SetValue(const char *n,int v){Cvar_Set(n,va("%d",v));}
#define Cvar_SetLatched Cvar_Set
static void Cvar_Get(const char *n,const char *v,int flags){(void)n;(void)v;(void)flags;}
static void Cbuf_ExecuteText(int mode,const char *line){assert(mode==EXEC_APPEND);Q_strncpyz(queued,line,sizeof(queued));}

static int FS_FileIsInPAK(const char *file,void *checksum){
    (void)file;(void)checksum;assert(0 && "unexpected private map path");return 0;
}
static int FS_ReadFile(const char *file,void **out) {
    const byte *image;
    if(strstr(file,"maps/")==file) {
        assert(!out);
        return bsp && (!strcmp(file,"maps/training.bsp")||!strcmp(file,"maps/us_intro.bsp")||!strcmp(file,extraBsp)) ? 100 : -1;
    }
    if(!strcmp(file,"save/current.svg")) image=current;
    else if(!strcmp(file,"save/slot.svg"))image=save;
    else return -1;
    if(out){*out=malloc(sizeof(save));assert(*out);memcpy(*out,image,sizeof(save));++owned;}
    return sizeof(save);
}
static int FS_FOpenFileWrite(const char *file){assert(!strcmp(file,"save/current.svg"));return !failCopy;}
static int FS_Write(const void *bytes,int size,int fd) {
    assert(fd==1 && !held && size==sizeof(current));memcpy(current,bytes,size);++writeCount;return size;
}
static void FS_FCloseFile(int fd){assert(fd==1);}
static void Hunk_FreeTempMemory(void *p){assert(p && owned>0);free(p);--owned;++freed;}
static void SV_FinishFrameSlice(void) {
    assert(held && svs.time==1950 && sv.state==SS_GAME && !sv.restarting && !mutations && !writeCount);
    ++drains;held=0;
    strcpy(args[0],"unrelated");strcpy(args[1],"different");
}
static void SV_SpawnServer(const char *map,int killBots) {
    assert(!held&&!owned);++spawns;spawnTime=svs.time;killBotsSeen=killBots;
    Q_strncpyz(spawned,map,sizeof(spawned));
}
#ifdef SV_COD1_CAMPAIGN_HANDOFF
static void SV_Cod1CampaignRestart(char *map) {
    SV_SpawnServer(map,qtrue);
}
static unsigned SV_Cod1MissionSelect(char *map) {
    if(!entryAvailable)return 0;
    strcpy(map,"training");return 26;
}
static int SV_Cod1MissionStage(const char *map,unsigned sequence,unsigned *token,int *skill) {
    assert(!held&&!mutations&&!strcmp(map,"training")&&sequence==26);
    if(entryAvailable<0)return 0;
    *token=entryAvailable==1?0:38;*skill=3;return 1;
}
static void SV_Cod1MissionLaunch(char *map,unsigned token) {
    assert(token==38);entryToken=token;SV_SpawnServer(map,qtrue);
}
#endif
static void SV_RestartGameProgs(void) {
    assert(!held&&!owned&&sv.restarting&&sv.state==SS_LOADING);++restarts;spawnTime=svs.time;
}
static int VM_Call(int vm,int cmd,...){(void)vm;(void)cmd;return 0;}
static void *VM_ExplicitArgPtr(int vm,int result){(void)vm;(void)result;return NULL;}
static void SV_SetConfigstring(int index,const char *text){assert(index==CS_WARMUP&&text);}
static void SV_AddServerCommand(client_t *c,const char *s){(void)c;(void)s;}
static void SV_DropClient(client_t *c,const char *s){(void)c;(void)s;}
static int clockSettleCount;
static void SV_LocalClockSettle(void) { ++clockSettleCount; svs.time += 100; }
static void SV_ClientEnterWorld(client_t *c,int *last){(void)c;(void)last;}
#include "server_load_functions.inc"

static void init(const char *command,const char *arg) {
    clockSettleCount=0;
    int version=SAVE_VERSION, savedTime=900, sentinel=-1;
    memset(save,0,sizeof(save));memcpy(save,&version,sizeof(version));strcpy((char*)save+4,"training");
    memcpy(save+4+MAX_QPATH,&savedTime,sizeof(savedTime));memcpy(save+sizeof(save)-4,&sentinel,4);
    memcpy(current,save,sizeof(save));memset(&sv,0,sizeof(sv));sv.state=SS_GAME;sv.serverId=42;
    svs.time=1950;svs.snapFlagServerBit=0;com_frameTime=45;
    strcpy(args[0],command);strcpy(args[1],arg);strcpy(mapCvar.string,"training");
    running.integer=1;maxclients.integer=maxclients.modified=0;gametype.integer=GT_SINGLE_PLAYER;
    bsp=held=1;drains=mutations=spawns=restarts=owned=freed=writeCount=failCopy=loading=cheats=0;
    *spawned=*recordedSave=*queued=*extraBsp=0;
    dedicated.integer=buildMode=requestedGame=benchExit=reloading.integer=0;
    entryAvailable=entrySkill=entryUserSkill=entryToken=0;
}
static void unchanged(void) {
    assert(!clockSettleCount && held && svs.time==1950 && sv.state==SS_GAME && !sv.restarting && !sv.restartTime);
    assert(!mutations && !owned && !drains && !spawns && !restarts && !writeCount && !*queued);
}
int main(void) {
    init("spdevmap","slot.svg");save[0]^=1;SV_Map_f();unchanged();
    init("spdevmap","slot.svg");bsp=0;loading=7;SV_Map_f();unchanged();assert(loading==7);
    init("map","unknown");SV_Map_f();unchanged();
    init("loadgame","slot");bsp=0;SV_LoadGame_f();unchanged();
    init("loadgame","slot");save[sizeof(save)-1]=0;SV_LoadGame_f();unchanged();
    init("map_restart","0");loading=2;current[0]^=1;SV_MapRestart_f();unchanged();assert(loading==2);
    init("map_restart","0");loading=2;strcpy((char*)current+4,"us_intro");SV_MapRestart_f();unchanged();
    init("map_restart","0");bsp=0;SV_MapRestart_f();unchanged();
    init("spdevmap","slot.svg");SV_Map_f();
    assert(drains==1&&spawns==1&&spawnTime==900&&!strcmp(spawned,"training")&&killBotsSeen);
    assert(freed==1&&writeCount==1&&loading==1&&!strcmp(recordedSave,"save/slot.svg")&&cheats);
#ifdef SV_COD1_CAMPAIGN_HANDOFF
    {
        static const char *commands[]={"map","devmap","spmap","spdevmap"};
        unsigned i,j,pass,checks=0;
        init("spresume","");SV_Map_f();unchanged();
        init("spresume","ignored");entryAvailable=1;SV_Map_f();unchanged();
        init("spresume","");entryAvailable=1;bsp=0;SV_Map_f();unchanged();
        init("spresume","");entryAvailable=-1;SV_Map_f();
        assert(drains==1&&!mutations&&!spawns&&!entryToken);
        for(i=1;i<=2;i++){
            init("spresume","");entryAvailable=i;
            SV_Map_f();
            assert(drains==1&&spawns==1&&killBotsSeen&&!strcmp(spawned,"training"));
            assert(requestedGame==GT_SINGLE_PLAYER&&!cheats&&!loading&&!writeCount);
            assert(entrySkill==3&&entryUserSkill==4&&entryToken==(i==2?38:0));
        }
        assert(sizeof(c1cp47Routes)/sizeof(c1cp47Routes[0])==33);
        assert(C1CP47_FindMap("actor_benchmark")==&c1cp47Benchmark);
        assert(C1CP47_FindProfile(c1cp47Benchmark.profile)==&c1cp47Benchmark);
        assert(C1CP47_IsRoot(c1cp47Benchmark.id, "maps/actor_benchmark.gsc"));
        assert(!C1CP47_FindMap("actor_benchmark_extra"));
        init("spmap","Actor_Benchmark");
        strcpy(extraBsp,"maps/actor_benchmark.bsp");SV_Map_f();
        assert(spawns==1 && drains==1 && !strcmp(spawned,"actor_benchmark"));
        assert(requestedGame==GT_SINGLE_PLAYER && !cheats && !writeCount && !owned);
        init("loadgame","slot");strcpy(mapCvar.string,"actor_benchmark");benchExit=1;
        SV_LoadGame_f();unchanged();
        init("loadgame","slot");strcpy((char*)save+4,"AcTor_Benchmark");strcpy(extraBsp,"maps/AcTor_Benchmark.bsp");
        SV_LoadGame_f();unchanged();
        init("spmap","slot.svg");strcpy((char*)save+4,"actor_benchmark");strcpy(extraBsp,"maps/actor_benchmark.bsp");
        SV_Map_f();unchanged();
        init("map_restart","0");strcpy(mapCvar.string,"actor_benchmark");strcpy(extraBsp,"maps/actor_benchmark.bsp");
        SV_MapRestart_f();unchanged();
        for(i=0;i<33;i++)for(j=0;j<4;j++)for(pass=0;pass<2;pass++){
            const char *name=c1cp47Routes[i].map;
            init(commands[j],name);
            if(pass)args[1][0]=(char)(args[1][0]-'a'+'A');
            snprintf(extraBsp,sizeof(extraBsp),"maps/%s.bsp",name);
            gametype.integer=GT_FFA;
            SV_Map_f();
            assert(spawns==1 && drains==1 && !strcmp(spawned,name));
            assert(killBotsSeen && requestedGame==GT_SINGLE_PLAYER && cheats==(int)(j&1));
            assert(!loading && !writeCount && !owned);
            ++checks;
        }
        init("map","us_intro");dedicated.integer=1;SV_Map_f();
        assert(spawns==1&&!killBotsSeen&&!cheats&&requestedGame==GT_FFA);
        init("map","us_intro");buildMode=1;SV_Map_f();
        assert(spawns==1&&!killBotsSeen&&!cheats&&requestedGame==GT_FFA);
        init("map","slot.svg");SV_Map_f();
        assert(spawns==1 && loading && !killBotsSeen && !cheats && requestedGame==GT_FFA);
        init("map","custom/training");strcpy(extraBsp,"maps/custom/training.bsp");SV_Map_f();
        assert(spawns==1&&!killBotsSeen&&!cheats&&requestedGame==GT_FFA);
        init("devmap","mp_burnville");strcpy(extraBsp,"maps/mp_burnville.bsp");SV_Map_f();
        assert(spawns==1&&killBotsSeen&&cheats&&requestedGame==GT_FFA);
        init("map","Burnville");bsp=0;SV_Map_f();unchanged();
        printf("PASS MAP_COMMANDS routes=33 commands=4 case_variants=2 dispatches=%u\n",checks);
    }
#else
    init("map","us_intro");SV_Map_f();assert(spawns==1&&!strcmp(spawned,"us_intro")&&!killBotsSeen&&!cheats);
    assert(requestedGame==GT_FFA);
#endif
    init("loadgame","slot");SV_LoadGame_f();
    assert(clockSettleCount==1&&drains==1&&restarts==1&&spawnTime==900&&writeCount==1&&loading==2&&!strcmp(recordedSave,"save/slot.svg"));
    init("loadgame","slot");failCopy=1;SV_LoadGame_f();
    assert(!mutations&&!owned&&!spawns&&!restarts&&!writeCount&&svs.time==1950);
    init("map_restart","0");loading=2;SV_MapRestart_f();assert(restarts==1&&spawnTime==900&&!owned);
#ifdef SV_COD1_CAMPAIGN_HANDOFF
    for(unsigned i=0;i<33;i++)for(int dev=0;dev<2;dev++){
        const char *name=c1cp47Routes[i].map;
        init("map_restart","0");strcpy(mapCvar.string,name);
        snprintf(extraBsp,sizeof(extraBsp),"maps/%s.bsp",name);
        cheats=dev;reloading.integer=dev?1:4;strcpy(recordedSave,"old");
        SV_MapRestart_f();
        assert(spawns==1&&drains==1&&!restarts&&spawnTime==1950&&killBotsSeen);
        assert(!strcmp(spawned,name)&&cheats==dev&&!loading&&!writeCount&&!owned);
        assert(!reloading.integer&&!*recordedSave);
    }
    init("map_restart","0");dedicated.integer=1;SV_MapRestart_f();assert(restarts==1&&!spawns);
    init("map_restart","0");gametype.integer=GT_FFA;SV_MapRestart_f();assert(restarts==1&&!spawns);
    init("map_restart","0");buildMode=1;SV_MapRestart_f();assert(restarts==1&&!spawns);
    init("map_restart","0");strcpy(mapCvar.string,"custom/training");
    strcpy(extraBsp,"maps/custom/training.bsp");SV_MapRestart_f();assert(restarts==1&&!spawns);
    puts("PASS fresh campaign restarts across 33 maps, both cheat settings and fast restart exclusions");
#else
    init("map_restart","0");SV_MapRestart_f();assert(restarts==1&&spawnTime==1950);
#endif
    init("map_restart","0");maxclients.modified=1;SV_MapRestart_f();
    assert(spawns==1&&!strcmp(spawned,"training")&&spawnTime==1950&&!restarts);
    init("loadgame","slot");strcpy((char*)save+4,"us_intro");SV_LoadGame_f();
    assert(!owned&&!mutations&&!drains&&!spawns&&!restarts&&!strcmp(queued,"spmap save/slot.svg\n"));
    puts("save/header/BSP rejection, accepted fast and slow loads, reentrant argv, current-save copy and restart: passed");
    return 0;
}
