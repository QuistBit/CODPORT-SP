#include <windows.h>
#include <assert.h>
#include <stdint.h>
#include <stdio.h>
#include <stdlib.h>
#include <stdarg.h>
#include <setjmp.h>
#include "server.h"
#undef assert
#define assert(x) ((x)?(void)0:(fprintf(stderr,"FAIL %s line %d\n",#x,__LINE__),ExitProcess(3)))
server_t sv;serverStatic_t svs;
static cvar_t maxcv,gamecv;cvar_t *sv_maxclients=&maxcv,*sv_gametype=&gamecv;
static client_t clients[2];static sharedEntity_t entities[2];
static unsigned checks,commands,queue_calls,clear_calls;static int queue_ok=1,publishing=1,reenter;
static char last_command[2048];static jmp_buf error_jmp;
void QDECL Com_Error(int code,const char*fmt,...){(void)code;(void)fmt;longjmp(error_jmp,1);}
void Com_Memset(void*p,const int v,const size_t n){memset(p,v,n);}
void QDECL Com_sprintf(char*out,int size,const char*fmt,...){va_list ap;va_start(ap,fmt);vsnprintf(out,size,fmt,ap);va_end(ap);}
void SV_Cod1LocalizedClearMap(void){clear_calls++;}
static int C1LocalizedPublishing(void){return publishing;}
void SV_ClearServer(void);
qboolean SV_Cod1TryBroadcastLocalized(int index,const char*value){assert(index>=0&&value);queue_calls++;if(reenter){reenter=0;SV_ClearServer();}return queue_ok?qtrue:qfalse;}
qboolean SV_Cod1TrySendServerCommand(int index,const char*value){assert(index==0&&value);queue_calls++;if(reenter){reenter=0;SV_ClearServer();}return queue_ok?qtrue:qfalse;}
void QDECL SV_SendServerCommand(client_t*client,const char*fmt,...){va_list ap;assert(client);commands++;va_start(ap,fmt);vsnprintf(last_command,sizeof(last_command),fmt,ap);va_end(ap);}
#include "sv_cod1_config_owner.inc"
/* GENERATED_ACTUAL_FUNCTIONS */
static void check_views(void){int i;for(i=0;i<MAX_CONFIGSTRINGS;i++)assert(C1ConfigCurrent(i));checks++;}
int main(void){
    uint16_t old;unsigned allocations,units,calls,i;char out[8],marker[23];c1ConfigStage_t stage;
    assert(MAX_CONFIGSTRINGS==2560);maxcv.integer=2;gamecv.integer=GT_SINGLE_PLAYER;svs.clients=clients;
    C1ConfigInit();check_views();assert(c1ConfigPool.allocations==1&&C1NS_Word(&c1ConfigPool,c1ConfigIDs[0],0)==2559);checks++;
    SV_SetConfigstring(2559,"shared");SV_SetConfigstring(0,"shared");assert(c1ConfigIDs[0]==c1ConfigIDs[2559]&&C1NS_Word(&c1ConfigPool,c1ConfigIDs[0],0)==1);checks++;
    allocations=c1ConfigPool.allocations;old=c1ConfigIDs[2559];SV_SetConfigstring(2559,"shared");assert(old==c1ConfigIDs[2559]&&allocations==c1ConfigPool.allocations&&!commands);checks++;
    SV_SetConfigstring(0,"release");assert(!strcmp(sv.configstrings[2559],"shared"));SV_GetConfigstring(2559,out,4);assert(!strcmp(out,"sha"));checks++;
    SV_SetConfigstring(7,"alpha");SV_SetConfigstring(7,sv.configstrings[7]+1);assert(!strcmp(sv.configstrings[7],"lpha"));checks++;
    SV_SetConfigstring(8,sv.configstrings[7]);assert(c1ConfigIDs[8]==c1ConfigIDs[7]);SV_SetConfigstring(7,NULL);assert(!*sv.configstrings[7]&&!strcmp(sv.configstrings[8],"lpha"));checks++;
    for(i=0;i<3;i++){if(!setjmp(error_jmp)){if(i<2)SV_SetConfigstring(i?2560:-1,"bad");else SV_GetConfigstring(0,out,0);assert(0);}checks++;}
    clients[0].state=CS_ACTIVE;clients[1].state=CS_ACTIVE;clients[1].gentity=&entities[1];entities[1].r.svFlags=SVF_CASTAI;sv.state=SS_GAME;
    calls=commands;SV_SetConfigstring(12,"network");assert(commands==calls+1&&strstr(last_command,"network"));checks++;
    {char big[2201];memset(big,'z',sizeof(big)-1);big[sizeof(big)-1]=0;calls=commands;SV_SetConfigstring(13,big);assert(commands==calls+3&&strstr(last_command,"bcs2"));checks++;}
    assert(C1ConfigPrepare(10,"pending",&stage));old=stage.id;SV_ClearServer();C1ConfigInit();assert(!C1ConfigCommit(10,&stage)&&!strcmp(C1NS_Text(&c1ConfigPool,old),"pending"));C1ConfigDiscard(&stage);assert(c1ConfigPool.allocations==1);checks++;
    SV_SetConfigstring(5,"one");assert(C1ConfigPrepare(5,"two",&stage));SV_SetConfigstring(5,"three");SV_SetConfigstring(5,"one");assert(!C1ConfigCommit(5,&stage));C1ConfigDiscard(&stage);assert(!strcmp(sv.configstrings[5],"one"));checks++;
    sv.state=SS_GAME;maxcv.integer=1;clients[0].state=CS_ACTIVE;clients[0].gentity=NULL;
    allocations=c1ConfigPool.allocations;units=c1ConfigPool.units;old=c1ConfigIDs[CS_COD1_LOCALIZED_STRINGS];queue_ok=0;
    assert(!C1LocalizedCommit(CS_COD1_LOCALIZED_STRINGS,"localized"));assert(c1ConfigIDs[CS_COD1_LOCALIZED_STRINGS]==old&&c1ConfigPool.allocations==allocations&&c1ConfigPool.units==units);checks++;
    queue_ok=1;assert(C1LocalizedCommit(CS_COD1_LOCALIZED_STRINGS,"localized"));assert(!strcmp(sv.configstrings[CS_COD1_LOCALIZED_STRINGS],"localized"));checks++;
    assert(CH_Marker(marker,sizeof(marker),1));old=c1ConfigIDs[CS_COD1_SCRIPT_HUD];allocations=c1ConfigPool.allocations;queue_ok=0;
    assert(!SV_Cod1TrySetHudMarker(marker,""));assert(old==c1ConfigIDs[CS_COD1_SCRIPT_HUD]&&allocations==c1ConfigPool.allocations);checks++;
    queue_ok=1;assert(SV_Cod1TrySetHudMarker(marker,""));assert(!strcmp(sv.configstrings[CS_COD1_SCRIPT_HUD],marker));checks++;
    assert(!SV_Cod1TrySetHudMarker("bad",marker));checks++;
    reenter=1;assert(!C1LocalizedCommit(CS_COD1_LOCALIZED_STRINGS,"stale"));assert(!c1ConfigPool.allocations);C1ConfigInit();checks++;
    {static uint16_t raw[65536];unsigned n=0;while((raw[n]=C1NS_Alloc(&c1ConfigPool,8))!=0)n++;assert(c1ConfigPool.units==65535);old=c1ConfigIDs[20];assert(!C1ConfigPrepare(20,"out-of-space",&stage));assert(c1ConfigIDs[20]==old&&!stage.id);while(n)C1NS_Free(&c1ConfigPool,raw[--n],8);checks++;}
    SV_ClearServer();for(i=0;i<MAX_CONFIGSTRINGS;i++)assert(!sv.configstrings[i]&&!c1ConfigIDs[i]);assert(!c1ConfigPool.allocations&&!c1ConfigPool.units);checks++;
    printf("PASS CONNECTED_SERVER groups=%u slots=2560 native_ID_authority=1 ordinary_localized_HUD=1 alias_reentry_refusal_cleanup=1 authored_transport=1\n",checks);return 0;
}
