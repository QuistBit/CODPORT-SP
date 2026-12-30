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
static unsigned prints[4],sites[4],calls,scans,reads,phases,validations,queries;
static int fault,active;
static void diag(const char*fmt,...){
    char msg[512],who[32];unsigned n;
    va_list ap;va_start(ap,fmt);int size=vsnprintf(msg,sizeof(msg),fmt,ap);va_end(ap);
    assert(size>0&&size<sizeof(msg)&&sscanf(msg,"[E0582 %31[^]]] site=%u",who,&n)==2);
    unsigned i=!strcmp(who,"GAME")?0:!strcmp(who,"SV")?1:!strcmp(who,"CL")?2:!strcmp(who,"CG")?3:4;
    assert(i<4);prints[i]++;sites[i]=n;
}
#define Com_Printf diag
#define CG_Printf diag
#define G_Printf diag
enum {MAX_KEYS=256,SS_GAME=2,CG_COD1_KEYBINDING_QUERY=701};
typedef struct {int dllHandle,entryPoint;} vm_t;
static vm_t gv={1,1},cv={1,1},foreign={1,1};
static vm_t *gvm=&gv,*cgvm=&cv,*currentVM=&gv;
static struct {int state,restarting;}sv;
static struct {int state,cgameStarted;}cls;
static struct {int serverId;}cl;
static struct {int demoplaying;}clc;
static struct {int time,mapRestart;}cg;
static struct {int gametype;}cgs;
static struct {const char*binding;}keys[MAX_KEYS];
static vmCvar_t lang,sv_game,loading,g_gametype;
static vmCvar_t *cl_language=&lang,*sv_gametype=&sv_game,*sv_reloading=&loading;
static struct {int time,restarted;}level;
static uint64_t gscTestId=47,gscTestMapEpoch=97;
static int gscTestEntityMode,gscTestStopRequested,gscTestCompleted;
static char storage;
static GscSession *gscTestSession=(GscSession*)&storage;
static GscSessionSnapshot view;
int gsc_session_snapshot(const GscSession*s,GscSessionSnapshot*out){
    assert(s==gscTestSession);*out=view;return 1;
}
static uint64_t G_Cod1EntityMapEpoch(void){return 97;}
static int G_Cod1MapEntities(void){return 1;}
static int GscTestModuleReadCurrent(void){reads++;return fault!=24;}
static void GscTestError(char*out,size_t n,const char*err){assert(out&&n>strlen(err));strcpy(out,err);}
int Q_stricmp(const char*a,const char*b){return _stricmp(a,b);}
static int Cvar_VariableIntegerValue(const char*name){assert(!strcmp(name,"cl_cod1AdsToggle"));return 0;}
static const char* Key_GetBinding(int p){assert(p>=0&&p<MAX_KEYS);return keys[p].binding;}
static int VM_Call(vm_t*,int,int,int);
#include "client/cl_cod1_keybinding.inc"
static qboolean trap_Cod1KeyBindingContext(cod1KeyBindingQuery_t*q){
    assert(currentVM==cgvm);calls++;
    if(fault==25&&calls==2)cg.time++;
    if(fault==26&&calls==2)cl.serverId++;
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
    currentVM=cgvm;
    int accepted=CG_Cod1KeyBindingQueryNative(low,high);
    if(fault==28)cgvm=&foreign;
    currentVM=gvm;return accepted;
}
#include SERVER_QUERY
static int trap_Cod1KeyBindingQuery(cod1KeyBindingQuery_t*q);
#include "gsc_host/g_cod1_keybinding_host.inc"
static int trap_Cod1KeyBindingQuery(cod1KeyBindingQuery_t*q){
    uint64_t v=(uint64_t)(uintptr_t)q;
    assert(gscTestKeyBindingBusy&&!active);
    active=1;phases++;
    if(q->phase==COD1_KEYBINDING_PHASE_QUERY)queries++;
    else {assert(q->phase==COD1_KEYBINDING_PHASE_VALIDATE);validations++;}
    int ok=SV_Cod1KeyBindingQuery((int)(uint32_t)v,(int)(uint32_t)(v>>32));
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
    cl.serverId=id;
    cgvm=&cv;gvm=currentVM=&gv;cv.entryPoint=cv.dllHandle=gv.entryPoint=gv.dllHandle=1;
    CG_Cod1KeyBindingReset(qtrue);CL_Cod1KeyBindingStart();
    assert(cl_cod1KeyBindingReady&&cl_cod1KeyBindingGeneration);
    memset(&view,0,sizeof(view));view.session_id=47;view.state=GSC_SESSION_RUNNING;
    memset(keys,0,sizeof(keys));keys['f'].binding="+activate";
    calls=scans=reads=phases=validations=queries=fault=0;
    memset(prints,0,sizeof(prints));memset(sites,0,sizeof(sites));
}
static GscKeyBindingRequest request(unsigned serial,const char*name){
    GscKeyBindingRequest q={0};q.abi=COD1_KEYBINDING_WIRE_ABI;
    q.phase=COD1_KEYBINDING_PHASE_QUERY;q.operation_id=serial;q.cg_time=q.count=-1;
    strcpy(q.command,name);return q;
}
static unsigned succeeded,missed,aggregatePrint[4],logHash=2166136261u;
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
    for(unsigned i=0;i<4;i++){aggregatePrint[i]+=prints[i];if(!DIAGNOSTIC||ok)assert(!prints[i]);}
    if(!ok&&DIAGNOSTIC)assert(prints[0]==1);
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
        if(DIAGNOSTIC)assert(sites[0]==26&&sites[2]==268&&!prints[1]&&!prints[3]);
    }
    if(k==1)printf("primed visits=%u reads=%u scans=%u cached=%d\n",phases,reads,scans,cg_cod1KeyBindingCachedTime);
    if(k==26||k==29||k==33||k==34)assert(scans&&cg_cod1KeyBindingCachedTime==0);
}
int main(void){
    _set_error_mode(_OUT_TO_STDERR);setbuf(stdout,NULL);
    stability();
    for(int k=1;k<=44;k++)negative(k);
    assert(succeeded==12&&missed==44);
    printf("PASS accepted=%u refused=%u trace=%08x\n",succeeded,missed,logHash);
    printf("reports game=%u sv=%u cl=%u cg=%u\n",aggregatePrint[0],aggregatePrint[1],aggregatePrint[2],aggregatePrint[3]);
    return 0;
}
