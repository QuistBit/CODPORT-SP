/* Real GAME query and engine/client paths. Only module dispatch, live
 * state, requested bindings, operation allocation and session are controlled. */
#include <assert.h>
#include <stdio.h>
#include <stdlib.h>
#include <stdarg.h>
#include <string.h>
#include <stdint.h>
#include "q_shared.h"
#include "bg_public.h"
#include "ui/keycodes.h"
#include "gsc_session.h"
#include "gsc_keybinding_payload.inc"
static unsigned startup,nested,calls,scans,reads,phases,validations,queries;
static int fault,active;
enum {MAX_KEYS=256,SS_GAME=2,CG_COD1_KEYBINDING_QUERY=701};
typedef struct {int dllHandle,entryPoint;} vm_t;
static vm_t gv={1,1},cv={1,1},foreign={1,1};
static vm_t *gvm=&gv,*cgvm=&cv,*currentVM=&gv;
static struct {int state,restarting,serverId,restartedServerId;}sv;
static struct {int state,cgameStarted;}cls;
static struct {int serverId;}cl;
static struct {int demoplaying;}clc;
static struct {int time,mapRestart;}cg;
static struct {int gametype;}cgs;
static struct {const char*binding;}keys[MAX_KEYS];
static vmCvar_t lang,sv_game,loading,g_gametype;
static vmCvar_t *cl_language=&lang,*sv_gametype=&sv_game,*sv_reloading=&loading;
static struct {int time,restarted,reloadDelayTime,reloadPauseTime;}level;
static uint64_t gscTestId=47,gscTestMapEpoch=97;
static int gscTestEntityMode,gscTestStopRequested,gscTestCompleted;
static char storage;
static GscSession *gscTestSession=(GscSession*)&storage;
static GscSessionSnapshot view;
/* The save pause and player selection are compiled from the real functions.
 * Stand-ins govern only external services, lifetime receipts and map state. */
typedef struct {struct {int connected;}pers;struct {int pm_type;}ps;} fakeClient;
typedef struct gameEntity_s {
    struct {int number;}s;
    fakeClient*client;
    int health,nextthink;
    void(*think)(struct gameEntity_s*);
} gentity_t;
typedef struct {int totalPlayTime,lastLoadTime,attempts;}cast_state_t;
#include "g_cod1_player_lifetime.h"
static gentity_t g_entities[3];
static fakeClient testClient;
static cast_state_t castStub;
static cod1PlayerLifetime_t playerLife;
static int saveGamePending,restore,native,mixed,doneSpawn,disconnected;
static int resetStats,loadedSave,loadedPersistent,queued,fade,rock,update;
static vmCvar_t g_reloading;
enum {CON_CONNECTED=2};
static int G_Cod1GscNativeCampaignActive(void){return native;}
static int G_Cod1EntityCapture(const gentity_t*e,GscEntityRef*ref){
    if(e!=g_entities||disconnected)return 0;
    *ref=playerLife.entity;return 1;
}
int G_Cod1PlayerLifetimeRead(const GscEntityRef*r,cod1PlayerLifetime_t*out){
    if(disconnected||!doneSpawn||r->epoch!=playerLife.entity.epoch||r->slot||
       r->generation!=playerLife.entity.generation)return 0;
    *out=playerLife;return 1;
}
gentity_t*G_Cod1CompletedLocalPlayer(void){return doneSpawn&&!disconnected?g_entities:NULL;}
static int AICast_HasMapCharacters(void){return mixed;}
static int AICast_AllCharactersSpawned(void){return doneSpawn;}
static gentity_t*AICast_FindEntityForName(const char*s){assert(!strcmp(s,"player"));return g_entities;}
static cast_state_t*AICast_GetCastState(int i){(void)i;return &castStub;}
static void AICast_CastScriptThink(void){update++;}
static void trap_Cvar_Set(const char*k,const char*v){
    if(!strcmp(k,"g_reloading"))loading.integer=atoi(v);
    else if(!strcmp(k,"savegame_loading"))restore=atoi(v);
    else assert(!strcmp(k,"cg_norender")||!strcmp(k,"g_totalPlayTime")||!strcmp(k,"g_attempts"));
}
static void trap_Cvar_VariableStringBuffer(const char*k,char*t,int n){
    assert(!strcmp(k,"savegame_loading")&&n==4);snprintf(t,n,"%d",restore);
}
static void trap_SetConfigstring(int i,const char*v){assert(i==CS_SCREENFADE&&v);fade++;}
static void trap_SendServerCommand(int slot,const char*s){assert(slot==-1);if(!strcmp(s,"rockandroll\n"))rock++;else assert(!strncmp(s,"snd_fade",8));}
static void G_LoadGame(void*unused){assert(!unused);loadedSave++;}
static void G_LoadPersistant(void){playerLife.activity++;loadedPersistent++;}
static gentity_t*G_Spawn(void){queued++;return g_entities+2;}
static void G_PlayerRunStatsReset(void){resetStats++;}
static void G_EnableRenderingAfterLoad(gentity_t*e){(void)e;}
static char*fixtureVa(const char*fmt,...){
    static char msg[256];va_list ap;va_start(ap,fmt);vsnprintf(msg,sizeof(msg),fmt,ap);va_end(ap);return msg;
}
#define va fixtureVa
#include "startup.inc"
#undef va
static void preparePlayer(void){
    g_entities->health=100;g_entities->client=&testClient;
    testClient.pers.connected=CON_CONNECTED;testClient.ps.pm_type=PM_NORMAL;
    saveGamePending=restore=mixed=disconnected=g_reloading.integer=0;native=doneSpawn=1;
    level.reloadDelayTime=level.reloadPauseTime=0;
    resetStats=loadedSave=loadedPersistent=queued=fade=rock=update=0;
    playerLife=(cod1PlayerLifetime_t){{97,0,3},53,100,1,level.time};
    Cod1BindingPauseReset();
}
static void pending(int mode){
    restore=mode;saveGamePending=1;
    G_CheckPendingSaveGame();
    /* G_UpdateCvars follows pending-save processing each frame. */
    g_reloading.integer=loading.integer;
}

int gsc_session_snapshot(const GscSession*s,GscSessionSnapshot*out){
    assert(s==gscTestSession);*out=view;return 1;
}
static uint64_t G_Cod1EntityMapEpoch(void){return 97;}
static int G_Cod1MapEntities(void){return 1;}
static int GscTestModuleReadCurrent(void){reads++;if(fault==158&&reads==2)level.reloadPauseTime++;return fault!=24;}
static void GscTestError(char*out,size_t n,const char*err){assert(out&&n>strlen(err));strcpy(out,err);}
int Q_stricmp(const char*a,const char*b){return _stricmp(a,b);}
static int Cvar_VariableIntegerValue(const char*name){if(!strcmp(name,"savegame_loading"))return restore;assert(!strcmp(name,"cl_cod1AdsToggle"));return 0;}
static const char* Key_GetBinding(int p){assert(p>=0&&p<MAX_KEYS);return keys[p].binding;}
static int VM_Call(vm_t*,int,int,int);
#include "client/cl_cod1_keybinding.inc"
static qboolean trap_Cod1KeyBindingContext(cod1KeyBindingQuery_t*q){
    assert(currentVM==cgvm);calls++;
    if(fault==25&&calls==2)cg.time++;
    if(fault==26&&calls==2)cl.serverId++;
    if(fault==156)q->operation_id++;
    if(fault==157)cl_bindingPause.phase++;
    return CL_Cod1KeyBindingContext(q);
}
static qboolean trap_Cod1KeyBindingScan(int retail,char*buf,int size){
    assert(currentVM==cgvm);scans++;
    if(fault==27&&scans==31)return qfalse;
    return CL_Cod1KeyBindingScan(retail,buf,size);
}
#include "cgame/cg_cod1_keybinding.inc"
static int VM_Call(vm_t*owner,int op,int low,int high){
    assert(owner==cgvm&&currentVM==gvm&&op==CG_COD1_KEYBINDING_QUERY);
    if(cl_bindingPause.serverId){
        cod1KeyBindingQuery_t copy=*(cod1KeyBindingQuery_t*)(uintptr_t)(uint32_t)low;
        assert(!high&&copy.abi==COD1_KEYBINDING_WIRE_ABI&&copy.operation_id==cl_bindingPause.operation);
        assert(!CL_Cod1KeyBindingStartupQuery(&copy,cl.serverId)&&!CL_Cod1KeyBindingQuery(&copy));nested++;
    }
    currentVM=cgvm;
    int accepted=CG_Cod1KeyBindingQueryNative(low,high);
    if(fault==145)sv.serverId++;
    if(fault==146)sv.restartedServerId++;
    if(fault==147)sv.restarting=1;
    if(fault==148)restore=2;
    if(fault==149)loading.integer=0;
    if(fault==150)cls.state=cls.state==CA_ACTIVE?CA_PRIMED:CA_ACTIVE;
    if(fault==151)cl.serverId++;
    if(fault==152)CL_Cod1KeyBindingStart();
    if(fault==28)cgvm=&foreign;
    currentVM=gvm;return accepted;
}
#include "server.inc"
static int trap_Cod1KeyBindingQuery(cod1KeyBindingQuery_t*q);
#include "gsc_host/g_cod1_keybinding_host.inc"
static int trap_Cod1KeyBindingQuery(cod1KeyBindingQuery_t*q){
    uint64_t v=(uint64_t)(uintptr_t)q;
    assert(gscTestKeyBindingBusy&&!active);
    active=1;phases++;if(q->abi==COD1_KEYBINDING_STARTUP_ABI)startup++;else assert(q->abi==COD1_KEYBINDING_WIRE_ABI);
    if(q->phase==COD1_KEYBINDING_PHASE_QUERY)queries++;
    else {assert(q->phase==COD1_KEYBINDING_PHASE_VALIDATE);validations++;}
    int ok=SV_Cod1KeyBindingQuery((int)(uint32_t)v,(int)(uint32_t)(v>>32));
    if(fault==153)playerLife.completion++;
    if(fault==154)saveGamePending=1;
    if(fault==155)q->abi++;
    if(fault==29&&phases==1)level.time++;
    if(fault==30&&phases==1)q->operation_id++;
    if(fault==31&&phases==1)q->count=-1;
    if(fault==32&&phases==2)q->key2[0]='Z';
    if(fault==33&&phases==1)cg.time++;
    if(fault==34&&phases==1){
        char err[256]={0};GscKeyBindingRequest copy=*q;
        assert(!GscTestKeyBindingQuery(NULL,47,0,&copy,err,sizeof(err))&&strstr(err,"reentry"));
    }
    active=0;return ok;
}
static void reset(int id,int state){
    level.time=10150;level.restarted=0;
    gscTestEntityMode=43;gscTestStopRequested=gscTestCompleted=0;
    g_gametype.integer=sv_game.integer=cgs.gametype=GT_SINGLE_PLAYER;
    sv.state=SS_GAME;sv.restarting=loading.integer=0;clc.demoplaying=0;
    cls.state=state;cls.cgameStarted=1;cg.time=0;cg.mapRestart=0;
    cl_language=&lang;lang.integer=0;
    sv.serverId=sv.restartedServerId=cl.serverId=id;preparePlayer();
    cgvm=&cv;gvm=currentVM=&gv;cv.entryPoint=cv.dllHandle=gv.entryPoint=gv.dllHandle=1;
    CG_Cod1KeyBindingReset(qtrue);CL_Cod1KeyBindingStart();
    assert(cl_cod1KeyBindingReady&&cl_cod1KeyBindingGeneration);
    memset(&view,0,sizeof(view));view.session_id=47;view.state=GSC_SESSION_RUNNING;
    memset(keys,0,sizeof(keys));keys['f'].binding="+activate";
    calls=scans=reads=phases=validations=queries=fault=0;
    startup=0;
}
static GscKeyBindingRequest request(unsigned serial,const char*name){
    GscKeyBindingRequest q={0};q.abi=COD1_KEYBINDING_WIRE_ABI;
    q.phase=COD1_KEYBINDING_PHASE_QUERY;q.operation_id=serial;q.cg_time=q.count=-1;
    strcpy(q.command,name);return q;
}
static unsigned succeeded,missed,logHash=2166136261u;
static void fold(const void*bytes,size_t n){
    for(size_t i=0;i<n;i++)logHash=(logHash^((const unsigned char*)bytes)[i])*16777619u;
}
static int issue(GscKeyBindingRequest*q,int expected){
    char err[256]={0};GscKeyBindingRequest before=*q;
    int ok=GscTestKeyBindingQuery(NULL,47,0,q,err,sizeof(err));
    if(ok!=expected)printf("id=%d state=%d fault=%d wanted=%d actual=%d error=%s\n",cl.serverId,cls.state,fault,expected,ok,err);
    assert(ok==expected&&!gscTestKeyBindingBusy&&!active);
    if(ok){
        assert(!err[0]&&q->cgame_generation==cl_cod1KeyBindingGeneration&&q->cg_time==cg.time);
        assert(keybinding_reply_valid(&before,q));succeeded++;
    }else{
        assert(err[0]&&!memcmp(q,&before,sizeof(before)));missed++;
    }
    assert(!cl_bindingPause.serverId&&!cl_bindingPause.owner);
    fold(q,sizeof(*q));fold(&ok,sizeof(ok));fold(&scans,sizeof(scans));fold(&calls,sizeof(calls));fold(&phases,sizeof(phases));
    return ok;
}
static void full(const char*name,int count,const char*k1,const char*k2){
    unsigned before=phases,scan=scans,one=queries;
    GscKeyBindingRequest q=request(1+succeeded,name);
    issue(&q,1);
    assert(q.count==count&&!strcmp(q.key1,k1)&&!strcmp(q.key2,k2)&&q.cg_time==cg.time);
    q.phase=COD1_KEYBINDING_PHASE_VALIDATE;
    GscKeyBindingRequest beforeValidate=q;
    unsigned current=scans;
    issue(&q,1);assert(!memcmp(&q,&beforeValidate,sizeof(q)));
    assert(phases==before+4&&scans==current&&scans>=scan&&queries==one+1);
}
static void stability(void){
    reset(101,CA_ACTIVE);
    full("+activate",1,"F","");
    unsigned count=scans;assert(count&&calls==8&&queries==1&&validations==3);
    keys['f'].binding=NULL;keys[K_ENTER].binding="+activate";keys[K_MOUSE1].binding="+AcTiVaTe";
    full("+ACTIVATE",1,"F","");assert(scans==count);
    cg.time=50;full("+activate",2,"KEY_ENTER","KEY_MOUSE1");assert(scans>count);count=scans;
    keys[K_TAB].binding="+activate";cg.time=100;full("+activate",2,"KEY_TAB","KEY_ENTER");
    assert(scans>count);count=scans;
    full("+unknown",0,"KEY_UNBOUND","");assert(scans==count);
    memset(keys,0,sizeof(keys));cg.time=150;full("+activate",0,"KEY_UNBOUND","");
    assert(scans>count&&validations==18&&queries==6);
    printf("active requests=%u confirmation=%u scans=%u\n",queries,validations,scans);
}
static void negative(int k){
    reset(200+k,CA_ACTIVE);
    GscKeyBindingRequest q=request(k,"+activate");fault=k;
    switch(k){
    case 1:cls.state=CA_PRIMED;break;
    case 2:cls.state=CA_LOADING;break;
    case 3:cls.state=CA_DISCONNECTED;break;
    case 4:cls.cgameStarted=0;break;
    case 5:clc.demoplaying=1;break;
    case 6:cl.serverId=0;break;
    case 7:cl.serverId=423;break;
    case 8:lang.integer=2;break;
    case 9:cl_language=NULL;break;
    case 10:cgvm=&foreign;break;
    case 11:cg.mapRestart=1;break;
    case 12:cg.time=-1;break;
    case 13:CG_Cod1KeyBindingReset(qfalse);break;
    case 14:keys[255].binding="test";assert(CL_Cod1KeyBindingRetailForPort(255)<0);break;
    case 15:CL_Cod1KeyBindingStop();break;
    case 16:sv.state=0;break;
    case 17:sv.restarting=1;break;
    case 18:loading.integer=1;break;
    case 19:currentVM=&foreign;break;
    case 20:q.abi++;break;
    case 21:view.session_id++;break;
    case 22:view.logical_ms++;break;
    case 23:gscTestStopRequested=1;break;
    case 35:q.operation_id=0;break;
    case 36:CL_Cod1KeyBindingStart();break;
    case 37:cv.entryPoint=0;break;
    case 38:cv.dllHandle=0;break;
    case 39:sv_game.integer=GT_FFA;break;
    case 40:cgs.gametype=GT_FFA;break;
    case 41:view.error[0]='!';break;
    case 42:gscTestEntityMode=33;break;
    case 43:level.restarted=1;break;
    case 44:CL_Cod1KeyBindingStop();cgvm=NULL;break;
    }
    issue(&q,0);
    if(k==1||k==2||k==3){
        assert(!scans&&!calls&&queries==1&&!validations);
    }
    if(k==1)printf("primed visits=%u reads=%u scans=%u cached=%d\n",phases,reads,scans,cg_cod1KeyBindingCachedTime);
    if(k==26||k==29||k==33||k==34)assert(scans&&cg_cod1KeyBindingCachedTime==0);
}
static void fresh(void){
    reset(500,CA_PRIMED);
    pending(0);
    assert(!saveGamePending&&G_Cod1BindingPauseCompletion(97)==53&&g_reloading.integer==1&&level.reloadPauseTime==level.time+1100);
    assert(rock==1&&resetStats==1&&loadedPersistent==1&&!loadedSave&&!queued&&!fade&&update==1);
    assert(!G_Cod1BindingPauseCompletion(98)&&G_Cod1BindingPauseCompletion(97)==53);
    full("+activate",1,"F","");
    unsigned count=scans;assert(count&&calls==8&&queries==1&&validations==3&&startup==4);
    keys['f'].binding=NULL;keys[K_ENTER].binding="+activate";keys[K_MOUSE1].binding="+AcTiVaTe";
    level.time+=50;playerLife.activity++;
    full("+ACTIVATE",1,"F","");assert(scans==count);
    cg.time=50;full("+activate",2,"KEY_ENTER","KEY_MOUSE1");assert(scans>count);count=scans;
    cls.state=CA_ACTIVE;
    keys[K_TAB].binding="+activate";cg.time=100;full("+activate",2,"KEY_TAB","KEY_ENTER");
    assert(scans>count);count=scans;
    level.time=level.reloadPauseTime;
    full("+unknown",0,"KEY_UNBOUND","");assert(scans==count&&G_Cod1BindingPauseCompletion(97)==53);
    memset(keys,0,sizeof(keys));cg.time=150;full("+activate",0,"KEY_UNBOUND","");
    assert(scans>count&&validations==18&&queries==6&&startup==24&&scans==42711);
    printf("startup requests=%u confirmation=%u scans=%u pause=%d wire2=%u\n",queries,validations,scans,level.reloadPauseTime-cod1BindingPause.start,startup);
    level.time+=50;level.reloadPauseTime=g_reloading.integer=loading.integer=0;
    full("+activate",0,"KEY_UNBOUND","");assert(startup==24&&!G_Cod1BindingPauseCompletion(97)&&!cod1BindingPause.until);
    reset(501,CA_PRIMED);
    doneSpawn=0;pending(0);assert(saveGamePending&&!G_Cod1BindingPauseCompletion(97)&&!loadedPersistent&&!rock&&!update);
    doneSpawn=1;level.time+=50;pending(0);
    assert(!saveGamePending&&G_Cod1BindingPauseCompletion(97)==53&&loadedPersistent==1&&rock==1&&update==1);
    full("+activate",1,"F","");
    assert(startup==4);
}
static void pausedFail(int k,int which){
    reset(600+k+(which==CA_ACTIVE?100:0),which);
    GscKeyBindingRequest q=request(k,"+activate");
    switch(k){
    case 1:native=0;break;
    case 2:mixed=1;break;
    case 3:doneSpawn=0;break;
    case 4:level.reloadDelayTime=1;break;
    case 5:level.reloadPauseTime=1;break;
    case 6:playerLife.completion=0;break;
    }
    pending(k==7?1:k==8?2:0);
    if(k<=8){
        assert(!G_Cod1BindingPauseCompletion(97));
        if(k>=7)assert(loadedSave==1&&!loadedPersistent&&!saveGamePending&&queued==1&&fade==2&&!rock&&update==1);
    }else assert(G_Cod1BindingPauseCompletion(97)==53);
    fault=k+100;
    switch(k){
    case 9:saveGamePending=1;break;
    case 10:level.restarted=1;break;
    case 11:level.reloadDelayTime=1;break;
    case 12:level.reloadPauseTime++;break;
    case 13:level.time--;break;
    case 14:level.time=level.reloadPauseTime+1;break;
    case 15:g_reloading.integer=2;break;
    case 16:native=0;break;
    case 17:disconnected=1;break;
    case 18:playerLife.entity.epoch++;break;
    case 19:playerLife.entity.generation++;break;
    case 20:playerLife.completion++;break;
    case 21:playerLife.spawn_count++;break;
    case 22:playerLife.completed_time++;break;
    case 23:g_entities->client=NULL;break;
    case 24:g_entities->client->ps.pm_type=PM_DEAD;break;
    case 25:g_entities->health=0;break;
    case 26:sv.state=0;break;
    case 27:sv.restarting=1;break;
    case 28:sv.serverId++;break;
    case 29:sv.restartedServerId++;break;
    case 30:restore=1;break;
    case 31:case 32:case 33:case 34:loading.integer=2<<(k-31);break;
    case 35:loading.integer=0;break;
    case 36:cls.state=CA_LOADING;break;
    case 37:cl.serverId++;break;
    case 38:clc.demoplaying=1;break;
    case 39:cl_language=NULL;break;
    case 40:cls.cgameStarted=0;break;
    case 41:cgvm=NULL;break;
    case 42:cg.mapRestart=1;break;
    case 43:pending(1);assert(!G_Cod1BindingPauseCompletion(97)&&loadedSave==1);break;
    case 44:sv.serverId=sv.restartedServerId=0;break;
    }
    issue(&q,0);
    if(k<=44)assert(!scans);
    if(k>=9&&k<=25)assert(!G_Cod1BindingPauseCompletion(97)&&!cod1BindingPause.until);
    if(k>=45&&k<=55)assert(scans);
    if(k>=56&&k<=57)assert(!scans);
    if(k==58)assert(scans&&phases==1&&reads==2&&!validations);
}
int main(void){
    _set_error_mode(_OUT_TO_STDERR);setbuf(stdout,NULL);
    stability();
    for(int k=1;k<=44;k++)negative(k);
    assert(succeeded==12&&missed==44);
    printf("PASS accepted=%u refused=%u trace=%08x\n",succeeded,missed,logHash);
    assert(logHash==0xd3c8d4d8u);
    fresh();
    for(int k=1;k<=58;k++){pausedFail(k,CA_PRIMED);pausedFail(k,CA_ACTIVE);}
    assert(succeeded==28&&missed==160);
    printf("PASS fresh accepted=16 denied=116 nested=%u states=2\n",nested);
    return 0;
}
