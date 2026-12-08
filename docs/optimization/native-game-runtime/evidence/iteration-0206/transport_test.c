/* Actual queue/codec/SV ownership composition; external VM/client/OS leaves
 * are recording observers. No original resources or simplified GAME here. */
#include <windows.h>
#include <assert.h>
#include <stdint.h>
#include <stdio.h>
#include <stdlib.h>
#include <stdarg.h>
#include <setjmp.h>
#include <limits.h>
#include "server.h"
#define MAXPRINTMSG 4096 /* common.c's private error-message buffer extent */
#undef assert
#define assert(x) ((x)?(void)0:(fprintf(stderr,"FAIL %s line %d\n",#x,__LINE__),ExitProcess(3)))
server_t sv;serverStatic_t svs;
static cvar_t maxcv,gamecv,runcv,clcv,dedcv;
cvar_t *sv_maxclients=&maxcv,*sv_gametype=&gamecv,*com_sv_running=&runcv,*com_cl_running=&clcv,*com_dedicated=&dedcv,*com_buildScript=NULL;
cvar_t *cl_shownet=NULL; /* Full msg.c links its unrelated entity-delta reader. */
qboolean com_errorEntered;char com_errorMessage[MAXPRINTMSG];jmp_buf abortframe;
static unsigned groups,drops,module_shutdowns,client_flushes,frame_slices,final_messages,sys_calls;
static int drop_action,drop_target=42,drop_write_target=42;static const char *drop_value="omega";
static void release_queues(void);
void QDECL Com_Printf(const char*fmt,...){(void)fmt;}
void QDECL Com_DPrintf(const char*fmt,...){(void)fmt;}
static void Com_FlushLog(void){sys_calls++;}
void Com_Memset(void*p,const int value,const size_t count){memset(p,value,count);}
void Com_Memcpy(void*p,const void*q,const size_t count){memcpy(p,q,count);}
void FS_PureServerSetLoadedPaks(const char*a,const char*b){assert(a&&b);sys_calls++;}
int Sys_Milliseconds(void){static int t=1000;t+=1000;return t;}
void QDECL Sys_Error(const char*fmt,...){fprintf(stderr,"unexpected Sys_Error %s\n",fmt);ExitProcess(70);}
void Cvar_Set(const char*name,const char*value){assert(name&&value);if(!strcmp(name,"sv_running"))runcv.integer=atoi(value);sys_calls++;}
void CL_Disconnect(qboolean show){(void)show;sys_calls++;}
void CL_FlushMemory(void){client_flushes++;}
void CL_EndgameMenu(void){sys_calls++;}
void CL_CDDialog(void){sys_calls++;}
void CL_Shutdown(void){sys_calls++;}
void Com_Shutdown(void){sys_calls++;}
void SV_FinishFrameSlice(void){frame_slices++;}
void SV_FinalMessage(char*message){assert(message);final_messages++;}
void SV_RemoveOperatorCommands(void){sys_calls++;}
void SV_MasterShutdown(void){sys_calls++;}
void SV_ShutdownGameProgs(void){module_shutdowns++;SV_Cod1LocalizedEndGameModule();release_queues();}
/* Real caller is SV_AddServerCommand -> SV_DropClient -> GAME_CLIENT_DISCONNECT.
 * This one opaque VM boundary deliberately mutates through real SV entry points. */
static void callback_leaf(void);
void SV_DropClient(client_t*c,const char*reason){assert(c&&reason);drops++;c->state=CS_ZOMBIE;callback_leaf();}
#include "sv_cod1_config_owner.inc"
/* ACTUAL_FUNCTIONS */
static void callback_leaf(void){int action=drop_action;drop_action=0;if(action==1)SV_SetConfigstring(drop_write_target,drop_value);else if(action==2)Com_Error(ERR_DROP,"authored VM callback failure");else if(action==3){SV_ClearServer();C1ConfigInit();sv.state=SS_LOADING;SV_SetConfigstring(drop_target,"newmap");sv.state=SS_GAME;}else if(action==4)SV_Shutdown("reentrant shutdown");}
static char *queue_bytes[3],*queue_commands[3][MAX_RELIABLE_COMMANDS];static int queue_lengths[3][MAX_RELIABLE_COMMANDS];
static void release_queues(void){unsigned i;for(i=0;i<3;i++){free(queue_bytes[i]);queue_bytes[i]=NULL;memset(queue_commands[i],0,sizeof(queue_commands[i]));memset(queue_lengths[i],0,sizeof(queue_lengths[i]));}}
static void setup(unsigned clients,unsigned bytes){unsigned i;assert(clients<=3);SV_ClearServer();release_queues();free(svs.clients);memset(&svs,0,sizeof(svs));svs.clients=calloc(clients,sizeof(client_t));assert(svs.clients);maxcv.integer=(int)clients;gamecv.integer=GT_SINGLE_PLAYER;runcv.integer=1;com_errorEntered=qfalse;C1ConfigInit();SV_Cod1LocalizedBeginGameModule();sv.state=SS_LOADING;for(i=0;i<clients;i++){client_t*c=&svs.clients[i];queue_bytes[i]=calloc(bytes,1);assert(queue_bytes[i]);c->state=CS_ACTIVE;c->netchan.remoteAddress.type=NA_LOOPBACK;c->reliableCommands.buf=queue_bytes[i];c->reliableCommands.bufSize=(int)bytes;c->reliableCommands.commands=queue_commands[i];c->reliableCommands.commandLengths=queue_lengths[i];c->reliableCommands.rover=queue_bytes[i];}}
typedef struct{int sequence;reliableCommands_t reliable;char bytes[8192];char*commands[MAX_RELIABLE_COMMANDS];int lengths[MAX_RELIABLE_COMMANDS];}snapshot_t;
static snapshot_t saved[3];
static void save_queue(unsigned i){client_t*c=&svs.clients[i];assert(c->reliableCommands.bufSize<=8192);saved[i].sequence=c->reliableSequence;saved[i].reliable=c->reliableCommands;memcpy(saved[i].bytes,c->reliableCommands.buf,c->reliableCommands.bufSize);memcpy(saved[i].commands,c->reliableCommands.commands,sizeof(saved[i].commands));memcpy(saved[i].lengths,c->reliableCommands.commandLengths,sizeof(saved[i].lengths));}
static void unchanged_queue(unsigned i){client_t*c=&svs.clients[i];assert(c->reliableSequence==saved[i].sequence&&!memcmp(&c->reliableCommands,&saved[i].reliable,sizeof(reliableCommands_t))&&!memcmp(c->reliableCommands.buf,saved[i].bytes,c->reliableCommands.bufSize)&&!memcmp(c->reliableCommands.commands,saved[i].commands,sizeof(saved[i].commands))&&!memcmp(c->reliableCommands.commandLengths,saved[i].lengths,sizeof(saved[i].lengths)));}
static void codec(unsigned i){byte bytes[MAX_MSGLEN+1024];msg_t m;int n;client_t*c=&svs.clients[i];extern int oldsize;int old=oldsize;MSG_Init(&m,bytes,MAX_MSGLEN);MSG_WriteLong(&m,c->lastClientCommand);for(n=c->reliableAcknowledge+1;n<=c->reliableSequence;n++){MSG_WriteByte(&m,svc_serverCommand);MSG_WriteLong(&m,n);MSG_WriteString(&m,SV_GetReliableCommand(c,n&(MAX_RELIABLE_COMMANDS-1)));}MSG_WriteByte(&m,svc_EOF);assert(!m.overflowed);MSG_BeginReading(&m);assert(MSG_ReadLong(&m)==c->lastClientCommand);for(n=c->reliableAcknowledge+1;n<=c->reliableSequence;n++){assert(MSG_ReadByte(&m)==svc_serverCommand&&MSG_ReadLong(&m)==n);assert(!strcmp(MSG_ReadString(&m),SV_GetReliableCommand(c,n&(MAX_RELIABLE_COMMANDS-1))));}assert(MSG_ReadByte(&m)==svc_EOF);oldsize=old;}
static void queue_tests(void){char owner[128],marker[23];uint16_t id;unsigned allocations,units;extern int oldsize;
 setup(2,8192);sv.restarting=qtrue;assert(SV_Cod1LocalizedAcquire(owner,sizeof(owner)));assert(svs.clients[0].reliableSequence==1&&svs.clients[1].reliableSequence==1);codec(0);codec(1);groups++;
 assert(SV_Cod1TrySetLocalizedConfigstring(CS_COD1_LOCALIZED_STRINGS+1,"CAMPAIGN_START","",owner));assert(!strcmp(sv.configstrings[CS_COD1_LOCALIZED_STRINGS+1],"CAMPAIGN_START"));codec(0);codec(1);groups++;
 save_queue(0);save_queue(1);id=c1ConfigIDs[CS_COD1_LOCALIZED_STRINGS+2];allocations=c1ConfigPool.allocations;units=c1ConfigPool.units;svs.clients[1].reliableCommands.bufSize=1;oldsize=123456;
 assert(!SV_Cod1TrySetLocalizedConfigstring(CS_COD1_LOCALIZED_STRINGS+2,"SECOND","",owner));svs.clients[1].reliableCommands.bufSize=8192;assert(oldsize==123456&&c1ConfigIDs[CS_COD1_LOCALIZED_STRINGS+2]==id&&c1ConfigPool.allocations==allocations&&c1ConfigPool.units==units&&!c1LocalizedMap.records[2][0]);unchanged_queue(0);unchanged_queue(1);groups++;
 svs.clients[1].reliableCommands.commands=svs.clients[0].reliableCommands.commands;assert(!SV_Cod1TrySetLocalizedConfigstring(CS_COD1_LOCALIZED_STRINGS+2,"SECOND","",owner));svs.clients[1].reliableCommands.commands=queue_commands[1];unchanged_queue(0);unchanged_queue(1);groups++;
 svs.clients[1].netchan.remoteAddress.type=NA_BOT;assert(SV_Cod1TrySetLocalizedConfigstring(CS_COD1_LOCALIZED_STRINGS+2,"SECOND","",owner));assert(svs.clients[1].reliableSequence==2);codec(0);groups++;
 setup(1,8192);sv.state=SS_GAME;assert(CH_Marker(marker,sizeof(marker),1));assert(SV_Cod1TrySetHudMarker(marker,""));assert(svs.clients[0].reliableSequence==1);codec(0);groups++;
 save_queue(0);id=c1ConfigIDs[CS_COD1_SCRIPT_HUD];allocations=c1ConfigPool.allocations;assert(CH_Marker(marker,sizeof(marker),2));svs.clients[0].reliableCommands.bufSize=1;assert(!SV_Cod1TrySetHudMarker(marker,"h1m 1 0000000000000001"));svs.clients[0].reliableCommands.bufSize=8192;assert(c1ConfigIDs[CS_COD1_SCRIPT_HUD]==id&&allocations==c1ConfigPool.allocations);unchanged_queue(0);groups++;
 setup(1,8192);sv.state=SS_GAME;SV_SetConfigstring(2559,"ordinary");assert(svs.clients[0].reliableSequence==1);codec(0);groups++;
}
static void callback_tests(void){unsigned before,slices,finals;
 setup(2,8192);sv.state=SS_GAME;svs.clients[0].reliableSequence=MAX_RELIABLE_COMMANDS;drop_action=1;before=drops;
 SV_SetConfigstring(drop_target,"alpha");assert(drops==before+1&&!strcmp(sv.configstrings[drop_target],"omega"));
 if(svs.clients[1].reliableSequence!=1){fprintf(stderr,"CONTROL stale parent broadcast: second_client_sequence=%d expected=1\n",svs.clients[1].reliableSequence);ExitProcess(12);}codec(1);groups++;
 setup(2,8192);sv.state=SS_GAME;svs.clients[0].reliableSequence=MAX_RELIABLE_COMMANDS;drop_write_target=44;drop_action=1;SV_SetConfigstring(drop_target,"alpha");assert(!strcmp(sv.configstrings[drop_target],"alpha")&&!strcmp(sv.configstrings[44],"omega")&&svs.clients[1].reliableSequence==2);codec(1);drop_write_target=42;groups++;
 setup(2,8192);sv.state=SS_GAME;svs.clients[0].reliableSequence=MAX_RELIABLE_COMMANDS;drop_action=3;SV_SetConfigstring(drop_target,"alpha");assert(!strcmp(sv.configstrings[drop_target],"newmap")&&!svs.clients[1].reliableSequence&&c1ConfigPool.allocations==2);groups++;
 setup(2,8192);sv.state=SS_GAME;svs.clients[0].reliableSequence=MAX_RELIABLE_COMMANDS;drop_action=4;SV_SetConfigstring(drop_target,"alpha");assert(!svs.clients&&!runcv.integer&&!c1ConfigPool.allocations&&!c1ConfigPool.units);groups++;
 setup(2,8192);sv.state=SS_GAME;svs.clients[0].reliableSequence=MAX_RELIABLE_COMMANDS;drop_action=2;before=module_shutdowns;slices=frame_slices;finals=final_messages;
 if(!setjmp(abortframe)){SV_SetConfigstring(43,"will-fail");assert(0);}
 assert(module_shutdowns==before+1&&!svs.clients&&!runcv.integer&&!com_errorEntered&&!c1ConfigPool.allocations&&!c1ConfigPool.units);assert(frame_slices==slices&&final_messages==finals);groups++;
}
static void failure_tests(void){unsigned n=0,index=100,before;char big[512],short_text[3];c1ConfigStage_t stage;
 setup(1,8192);SV_SetConfigstring(7,"alpha");for(;;){memset(big,'g',sizeof(big));snprintf(big,16,"large-%u",index);big[strlen(big)]='~';big[sizeof(big)-1]=0;if(!C1ConfigPrepare((int)index,big,&stage))break;assert(C1ConfigCommit((int)index,&stage));index++;}while(c1ConfigPool.units<65535){assert(index<2560&&n<256);short_text[0]=(char)('A'+n/64);short_text[1]=(char)('!'+n%64);short_text[2]=0;assert(C1ConfigPrepare((int)index,short_text,&stage)&&C1ConfigCommit((int)index,&stage));n++;index++;}assert(c1ConfigPool.units==65535);before=module_shutdowns;
 if(!setjmp(abortframe)){SV_SetConfigstring(7,"larger-than-one-small-allocation");assert(0);}
 assert(module_shutdowns==before+1&&!svs.clients&&!c1ConfigPool.allocations&&!c1ConfigPool.units);groups++;
 setup(1,8192);assert(C1ConfigPrepare(10,"oldmap",&stage));SV_ClearServer();C1ConfigInit();SV_SetConfigstring(10,"newmap");assert(!C1ConfigCommit(10,&stage));C1ConfigDiscard(&stage);assert(!strcmp(sv.configstrings[10],"newmap")&&c1ConfigPool.allocations==2);groups++;
 setup(1,8192);SV_Cod1LocalizedBeginGameModule();assert(C1ConfigCurrent(2559));SV_Shutdown("normal");assert(!svs.clients&&!c1ConfigPool.allocations&&!c1ConfigPool.units);groups++;
}
static void capacity_test(void){unsigned i,chars=1;char value[16];setup(1,8192);for(i=0;i<2560;i++){snprintf(value,sizeof(value),"v%04u",i);chars+=(unsigned)strlen(value)+1;SV_SetConfigstring((int)i,value);}assert(chars==15361&&chars<=MAX_GAMESTATE_CHARS&&c1ConfigPool.units==5120);printf("CAPACITY slots=2560 payload_bytes=%u arena_units=%u arena_physical_bytes=%u pool_struct_bytes=%u\n",chars,c1ConfigPool.units,c1ConfigPool.units*8,(unsigned)sizeof(c1ConfigPool));groups++;SV_Shutdown("capacity cleanup");assert(!c1ConfigPool.allocations&&!c1ConfigPool.units);}
int main(void){queue_tests();callback_tests();failure_tests();capacity_test();printf("PASS CONNECTED_TRANSPORT groups=%u actual_queue_codec_publication=1 actual_Com_Error_SV_Shutdown=1 opaque_VM_OS_FS_client_leaves=1\n",groups);return 0;}
