/* Actual resource/CG/CL/SV/VM metadata/class/voice output path. Private GAME
 * Session/allocation source grant is an authored leaf, tested separately. */
#include "source_retained.inc"
static vm_t*gvm=&bindGame;
static struct {char*configstrings[MAX_CONFIGSTRINGS];int serverId,restarting,state,num_entities,gentitySize;void*gentities;}sv;
static struct {int time;}svs;
static struct {uint64_t instance;}c1nsModule;
static uint64_t c1nsRevision=1;
enum {SS_GAME=2};
static c1sxSource_t sxExpected;static int sxAlive=1,sxFault,sxCalls,sxCommands,sxResetReentry;
static void source_replace(void);
static int C1NE_Bank(uint64_t epoch){return epoch==77&&sxAlive&&gvm->invocationIdentity==c1nsModule.instance;}
static const char*C1NS_String(int index){return CNR_String(&cl.gameState,CS_SOUNDS+index);}
intptr_t QDECL VM_Call(vm_t*vm,int command,...){va_list ap;c1sxSource_t*q;unsigned bytes;vmInvocation_t parent=vmCurrentInvocation;vm_t*previous=currentVM;uint64_t call;int a[3],result,mode=sxFault;sxFault=0;assert(vm==gvm&&command==C1SX_CURRENT_COMMAND);sxCalls++;
 va_start(ap,command);q=(void*)(intptr_t)va_arg(ap,int);bytes=(unsigned)va_arg(ap,int);va_end(ap);assert(bytes==sizeof(*q));a[0]=command;a[1]=(int)(intptr_t)q;a[2]=(int)bytes;currentVM=vm;call=VM_Cod1InvocationEnter(vm,a);
 result=sxAlive&&!memcmp(q,&sxExpected,sizeof(*q));
 if(mode==1)sxAlive=0;
 if(mode==2)VM_Cod1InvocationAssign(vm);
 if(mode==3){vmInvocation_t nested=vmCurrentInvocation;int b[2]={99,0};uint64_t serial=VM_Cod1InvocationEnter(cgvm,b);VM_Cod1InvocationLeave(&nested,serial);}
 if(mode==4)q->record[0]='X';
 if(mode==5)cl.snap.ps.persistant[PERS_SPAWN_COUNT]++;
 VM_Cod1InvocationLeave(&parent,call);currentVM=previous;return result;
}
#include "source_server.inc"
#include "cl_cod1_shock_source.inc"
static int source_dispatch(int command,...){va_list ap;const c1sxRequest_t*q;assert(command==C1SX_SYSCALL);sxCommands++;va_start(ap,command);q=va_arg(ap,const c1sxRequest_t*);va_end(ap);if(q->operation==C1SX_CLEAR&&sxResetReentry){sxResetReentry=0;source_replace();}return CL_Cod1ShockCommand(q);}
#define syscall source_dispatch
#include "source_trap.inc"
#undef syscall
#include "cg_cod1_shock_sound.inc"
static void source_replace(void){config(CS_COD1_PLAYER_SHOCK,"p1 0000000000000002 0 3 1 100 50");cgState=cl.gameState;sv.configstrings[CS_COD1_PLAYER_SHOCK]=(char*)CNR_String(&cl.gameState,CS_COD1_PLAYER_SHOCK);assert(SXCG_Source(&sxExpected));CG_Cod1ShockSoundFrame();assert(sxCGOwned);}
static void source_world(void){int i;resource_world();if(vmCurrentInvocation.invocation)idle();CG_Cod1ShockSoundReset();S_Cod1NativeClockRetire();assert(S_Cod1NativeClockBegin());sxAlive=1;sxFault=sxCalls=sxCommands=0;config(CS_COD1_SCRIPT_SHELLSHOCK,"c1s 1 0000000000000001000000000000004d0000000000000003");config(CS_COD1_PLAYER_SHOCK,"p1 0000000000000001 0 3 1 100 50");cgState=cl.gameState;cl.snap.ps.clientNum=bindSnapshot.ps.clientNum=0;cl.snap.ps.persistant[PERS_SPAWN_COUNT]=bindSnapshot.ps.persistant[PERS_SPAWN_COUNT]=1;cl.snap.serverTime=bindSnapshot.serverTime=100;
 cg.time=350;arguments[0]=CG_DRAW_ACTIVE_FRAME;arguments[1]=350;class_enter();assert(SXCG_Source(&sxExpected));c1nsModule.instance=gvm->invocationIdentity;sv.serverId=cl.serverId;sv.state=SS_GAME;sv.restarting=0;svs.time=100;for(i=0;i<MAX_CONFIGSTRINGS;i++)sv.configstrings[i]=(char*)CNR_String(&cl.gameState,i);}
static void source_apply(void){CG_Cod1ShockSoundFrame();assert(sxCGOwned&&snmSource.game_instance==gvm->invocationIdentity&&snmSource.cgame_instance==cgvm->invocationIdentity);}
int main(void){int groups=0,i,output[512];uint64_t revision,serial;SNMSource old,replacement;c1sxRequest_t q;c1sxRecord_t record;float mix;
 _Static_assert(sizeof(c1sxSource_t)==348,"source ABI");_Static_assert(sizeof(c1sxRequest_t)==476,"command ABI");assert(!RetainedResourceMain());
 source_world();source_apply();assert(shockReads==1&&sxCommands==1&&sxCalls>=3&&snmClasses[1]==.1f&&snmClasses[7]==.2f);idle();class_step(2);assert(snmClasses[0]==.1f);++groups;
 /* The real producer still submits nonunit targets after nominal end150. */
 class_enter();cg.time=600;arguments[1]=600;source_apply();assert(snmClasses[1]==.1f&&shockReads==1);idle();++groups;
 class_enter();cg.time=3400;arguments[1]=3400;source_apply();assert(snmClasses[1]>.1f&&snmClasses[1]<1);idle();class_enter();cg.time=5000;arguments[1]=5000;source_apply();assert(snmClasses[1]==1);idle();++groups;
 source_world();for(i=1;i<=5;i++){source_world();revision=snmRevision;sxFault=i;CG_Cod1ShockSoundFrame();assert(!sxCGOwned&&!snmSource.game_instance&&snmRevision==revision);if(vmCurrentInvocation.invocation)idle();}++groups;
 source_world();source_apply();old=snmSource;revision=snmRevision;idle();sxAlive=0;assert(SNM_OutputPrepare()&&!snmSource.game_instance&&snmRevision>revision);for(i=0;i<30;i++)assert(snmClasses[i]==(i%3==2?0:1));assert(!S_Cod1NativeShockInvalidate(&old,revision));++groups;
 source_world();source_apply();old=snmSource;idle();serial=CL_Cod1ShockSourceCurrent(&old,0);assert(serial&&CL_Cod1ShockSourceCurrent(&old,serial));assert(!CL_Cod1ShockSourceCurrent(&old,serial));++groups;
 source_world();source_apply();old=snmSource;revision=snmRevision;SXCG_Request(&q,&old.source,C1SX_APPLY);replacement=old;replacement.source.record[18]='2';q.source=replacement.source;assert(C1SX_Valid(&q));assert(S_Cod1NativeShockSet(&q,&replacement,class_alive,NULL));assert(!S_Cod1NativeShockInvalidate(&old,revision)&&!S_Cod1NativeShockClear(&old,class_alive,NULL));assert(!memcmp(&replacement,&snmSource,sizeof(replacement)));idle();++groups;
 source_world();source_apply();class_step(2);config(CS_COD1_PLAYER_SHOCK,"");cgState=cl.gameState;CG_Cod1ShockSoundFrame();assert(!sxCGOwned&&!snmSource.game_instance&&snmClasses[1]==1);idle();++groups;
 source_world();source_apply();cg.time=300;arguments[1]=300;CG_Cod1ShockSoundFrame();assert(!sxCGOwned&&!snmSource.game_instance);cg.time=400;arguments[1]=400;CG_Cod1ShockSoundFrame();assert(!sxCGOwned);idle();++groups;
 source_world();source_apply();CG_Cod1ShockSoundReset();assert(!sxCGOwned&&!snmSource.game_instance);idle();++groups;
 source_world();source_apply();sxResetReentry=1;cg.time=300;arguments[1]=300;CG_Cod1ShockSoundFrame();assert(sxCGOwned&&sxCGSource.record[18]=='2'&&!memcmp(&sxCGSource,&snmSource.source,sizeof(sxCGSource)));idle();++groups;
 source_world();source_apply();config(CS_COD1_PLAYER_SHOCK,"p1 0000000000000002 0 3 1 100 50");cgState=cl.gameState;sv.configstrings[CS_COD1_PLAYER_SHOCK]=(char*)CNR_String(&cl.gameState,CS_COD1_PLAYER_SHOCK);assert(SXCG_Source(&sxExpected));cg.time=300;arguments[1]=300;CG_Cod1ShockSoundFrame();assert(sxCGOwned&&sxCGSource.record[18]=='2');idle();++groups;
 source_world();assert(C1SX_Record(sxExpected.record,&record));q.source=sxExpected;q.source.spawn_count++;assert(!SXC_State(&q.source,&cl.gameState,&cl.snap));q.source=sxExpected;q.source.record[3]='g';assert(!C1SX_SourceValid(&q.source));idle();++groups;
 source_world();source_apply();assert(invoke_operation(C1NO_EVENT,0)==C1NO_SELECTED&&voice_count()==1);idle();class_step(2);memset(output,0,sizeof(output));assert(S_Cod1NativeVoiceALOutput(output,32));assert(SNM_Gain(2,sncClock.audio_instance,&mix)&&mix==.2f);sxAlive=0;assert(S_Cod1NativeVoiceALOutput(output,32)&&!snmSource.game_instance);assert(SNM_Gain(2,sncClock.audio_instance,&mix)&&mix==1);++groups;
 if(vmCurrentInvocation.invocation)idle();CG_Cod1ShockSoundReset();CG_Cod1ShockResourceReset();S_Cod1NativeAliasClear();ALab_Shutdown();S_AL_MapReset();S_Cod1NativeClockRetire();assert(groups==14&&!bindingAllocations);printf("SHOCK_SOURCE groups=%d passed; actual CG resource producer/CL/SV/VM metadata/class/PCM source leases; authored private GAME and outer platform leaves\n",groups);return 0;
}
