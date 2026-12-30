/* Genuine CG->CL/SV source->ENGINE state->OpenAL EAX3/native output pipeline.
 * Private GAME proof, VM outer scheduling, inputs, VFS and PCM are retained
 * authored leaves; actual GAME private lifetime is separately qualified. */
#include "wet_source_retained.inc"
extern void ShockWetTraceStart(int),ShockWetActual(int,int);
extern int ShockWetTraceCount(int);
static int wetReentries;
void ShockWetReentry(int mode){wetReentries++;if(mode==1)CG_Cod1ShockSoundReset();else if(mode==2)source_replace();else if(mode==3)S_Cod1NativeVoiceClear();else{ALab_Shutdown();assert(ALab_Init(22050,0,NULL));}}
static void wet_command(float target,int duration,const char*room){c1sxRequest_t q;SXCG_Request(&q,&sxExpected,C1SX_WET);q.wet=target;q.wet_duration=duration;Q_strncpyz(q.room,room,sizeof(q.room));assert(trap_Cod1ShockCommand(&q));}
/* New registry lifetime: published original #1 and an unfinished #2 must
 * be retired by the actual production cache-reset boundary. */
static void CanonicalResetCase(void){
 byte input[4]={1,2,3,4};C1PCMSource source={1,2,22050,16,1,2,4};uint64_t token;
 S_Cod1LoadedCacheReset();
 strcpy(s_knownSfx[1].soundName,"reset_one.wav");token=S_Cod1OriginalBegin(s_knownSfx+1);assert(token);
 assert(C1OriginalBuild(s_knownSfx+1,token,&source,input)&&C1OriginalPublish(s_knownSfx+1,token));S_Cod1OriginalEnd(s_knownSfx+1,token);
 strcpy(s_knownSfx[2].soundName,"reset_pending.wav");token=S_Cod1OriginalBegin(s_knownSfx+2);assert(token&&C1OriginalBuild(s_knownSfx+2,token,&source,input));
 assert(s_knownSfx[1].cod1Original&&c1OriginalOperation.data);S_Cod1LoadedCacheReset();
 assert(!s_knownSfx[1].cod1Original&&!s_knownSfx[2].cod1Original&&!s_knownSfx[1].cod1OriginalWriter&&!s_knownSfx[2].cod1OriginalWriter&&!c1OriginalOperation.busy&&!c1OriginalOperation.data);
 puts("CANONICAL_RESET groups=1 passed actual published/staged registry cleanup");
}
int main(void){int groups=0,output[512],level,i;float state[3],gain;uint64_t revision;SNMSource old;unsigned source;
 {uint32_t header[2]={1,476};assert(!CL_Cod1ShockCommand((const c1sxRequest_t*)header));header[0]=C1SX_VERSION;assert(!CL_Cod1ShockCommand((const c1sxRequest_t*)header));header[0]=1;header[1]=500;assert(!CL_Cod1ShockCommand((const c1sxRequest_t*)header));}
 CanonicalResetCase();assert(!RetainedSourceMain());
 source_world();ShockWetTraceStart(0);source_apply();assert(sxCGWetOwned&&snwBlocked&&snwSource.game_instance&&snwState[0]==0&&snwState[1]==.5f&&snwState[2]==.5f&&ShockWetTraceCount(0)==1);
 assert(invoke_operation(C1NO_EVENT,0)==C1NO_SELECTED&&voice_count()==1);idle();class_step(0);ShockWetTraceStart(0);assert(S_Cod1NativeVoiceALOutput(output,32));ShockWetActual(0,-10000);assert(ShockWetTraceCount(2)==1&&ShockWetTraceCount(3)==1&&!ShockWetTraceCount(1));++groups;
 class_step(2);assert(snwState[0]==.5f&&snwState[2]==0);assert(C1RW_Level(.5f,&level));assert(S_Cod1NativeVoiceALOutput(output,32));ShockWetActual(0,level);source=NativeLoopSource(0);gain=NativeSpatialGain(0);class_enter();wet_command(.25f,0,"underwater");assert(snwState[0]==.5f&&snwState[1]==.25f&&snwState[2]==-.25f);idle();class_step(2);assert(S_Cod1NativeVoiceALOutput(output,32)&&NativeLoopSource(0)==source&&NativeSpatialGain(0)==gain);assert(C1RW_Level(.25f,&level));ShockWetActual(0,level);++groups;
 class_enter();wet_command(.75f,100,"underwater");idle();memcpy(state,snwState,sizeof(state));revision=snwRevision;freshPause.integer=1;class_step(50);assert(!memcmp(state,snwState,sizeof(state))&&revision==snwRevision);assert(S_Cod1NativeVoiceALOutput(output,32));ShockWetActual(0,level);freshPause.integer=0;class_step(10);assert(C1RW_Step(state,10)&&!memcmp(state,snwState,sizeof(state)));assert(S_Cod1NativeVoiceALOutput(output,32));++groups;
 class_enter();memcpy(state,snwState,sizeof(state));ShockWetTraceStart(0);wet_command(0,0,"UNDERWATER");assert(!snwBlocked&&!memcmp(state,snwState,sizeof(state))&&!ShockWetTraceCount(0)&&snwRelease);idle();assert(S_Cod1NativeVoiceALOutput(output,32)&&ShockWetTraceCount(1)>0);ShockWetActual(0,0);++groups;
 source_world();source_apply();assert(invoke_operation(C1NO_EVENT,0)==C1NO_SELECTED);idle();class_step(2);assert(S_Cod1NativeVoiceALOutput(output,32));class_enter();assert(invoke_operation(C1NO_EVENT,0)==C1NO_SELECTED&&voice_count()==2);ShockWetActual(1,0);idle();class_step(50);ShockWetTraceStart(0);assert(S_Cod1NativeVoiceALOutput(output,32));ShockWetActual(1,0);assert(!ShockWetTraceCount(2)&&!ShockWetTraceCount(3));++groups;
 source_world();source_apply();old=snwSource;revision=snwRevision;source_replace();assert(!S_Cod1NativeWetInvalidate(&old,revision)&&snwSource.source.record[18]=='2');memcpy(state,snwState,sizeof(state));CG_Cod1ShockSoundReset();assert(!sxCGOwned&&!sxCGWetOwned&&!snwSource.game_instance&&!snmSource.game_instance&&!snwBlocked&&!memcmp(state,snwState,sizeof(state)));idle();++groups;
 source_world();source_apply();ShockWetTraceStart(1);wetReentries=0;CG_Cod1ShockSoundFrame();assert(wetReentries==1&&!sxCGOwned&&!sxCGWetOwned&&!snwSource.game_instance&&!snmSource.game_instance&&!snwBlocked);idle();++groups;
 source_world();source_apply();ShockWetTraceStart(2);wetReentries=0;CG_Cod1ShockSoundFrame();assert(wetReentries==1&&sxCGOwned&&sxCGWetOwned&&sxCGSource.record[18]=='2'&&snwSource.source.record[18]=='2'&&snmSource.source.record[18]=='2');idle();++groups;
 source_world();source_apply();assert(invoke_operation(C1NO_EVENT,0)==C1NO_SELECTED);idle();class_step(2);ShockWetTraceStart(3);wetReentries=0;assert(!S_Cod1NativeVoiceALOutput(output,32)&&wetReentries==1&&!voice_count()&&ShockWetTraceCount(2)==1&&!ShockWetTraceCount(3));++groups;
 source_world();source_apply();assert(invoke_operation(C1NO_EVENT,0)==C1NO_SELECTED);idle();class_step(2);ShockWetTraceStart(4);wetReentries=0;assert(!S_Cod1NativeVoiceALOutput(output,32)&&wetReentries==1&&ShockWetTraceCount(2)==1&&!ShockWetTraceCount(3));++groups;
 source_world();assert(invoke_operation(C1NO_EVENT,0)==C1NO_SELECTED);NativeWetAssert(0,-2300,0,0);source_apply();listener_origin[2]=100;idle();class_step(2);assert(C1RW_Level(.5f,&level)&&S_Cod1NativeVoiceALOutput(output,32));NativeWetAssert(0,-2300,0,level);class_enter();wet_command(0,0,"999999999999999");assert(!snwBlocked);idle();assert(S_Cod1NativeVoiceALOutput(output,32));NativeWetAssert(0,0,0,0);++groups;
 source_world();mapIoMode=0;source_apply();idle();class_step(2);class_enter();assert(invoke_operation(C1NO_EVENT,0)==C1NO_SELECTED&&voice_count()==1);assert(C1RW_Level(.5f,&level));ShockWetActual(0,level);idle();assert(S_Cod1NativeVoiceALOutput(output,32));ShockWetActual(0,level);++groups;
 source_world();source_apply();assert(invoke_operation(C1NO_EVENT,0)==C1NO_SELECTED);idle();class_step(2);assert(C1RW_Level(.5f,&level)&&S_Cod1NativeVoiceALOutput(output,32));class_enter();wet_command(.0002f,0,"underwater");idle();class_step(2);{int rejected;assert(C1RW_Level(snwState[0],&rejected)&&rejected< -10000);}assert(S_Cod1NativeVoiceALOutput(output,32)&&ALab_Active());ShockWetActual(0,level);++groups;
 source_world();mapIoMode=0;source_apply();wet_command(.0002f,0,"underwater");idle();class_step(2);class_enter();assert(invoke_operation(C1NO_EVENT,0)==C1NO_SELECTED&&voice_count()==1&&ALab_Active());ShockWetActual(0,0);idle();assert(S_Cod1NativeVoiceALOutput(output,32)&&ALab_Active());ShockWetActual(0,0);++groups;
 for(i=1;i<=3;i++){source_world();source_apply();assert(invoke_operation(C1NO_EVENT,0)==C1NO_SELECTED);idle();class_step(2);ShockWetTraceStart(0);frameFault=i;sentinel(output,512);assert(!S_Cod1NativeVoiceALOutput(output,32)&&!voice_count()&&snwSource.game_instance&&!ShockWetTraceCount(2)&&!ShockWetTraceCount(3));untouched(output,512);}++groups;
 if(vmCurrentInvocation.invocation)idle();CG_Cod1ShockSoundReset();CG_Cod1ShockResourceReset();S_Cod1NativeAliasClear();ALab_Shutdown();S_AL_MapReset();S_Cod1NativeClockRetire();assert(!bindingAllocations);printf("SHOCK_WET groups=%d passed; real selected CG/CL source, independent wet state, native EAX3 and PCM leases; authored private GAME/platform inputs\n",groups);return 0;
}
