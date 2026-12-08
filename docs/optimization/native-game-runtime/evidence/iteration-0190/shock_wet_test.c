#include <assert.h>
#include <string.h>
/* Genuine CG->CL/SV source->ENGINE state->OpenAL EAX3/native output pipeline.
 * Private GAME proof, VM outer scheduling, inputs, VFS and PCM are retained
 * authored leaves; actual GAME private lifetime is separately qualified. */
static int nativeOdd;static void software_query(void);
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
static void CanonicalKernelBounds(void){
 unsigned bits,n,r,o,frames,loop,groups=0;unsigned lengths[]={1,2,3,1023,1024,1025},rates[]={11025,12345,22050,33075,44100},outputs[]={22050,44100},counts[]={1,3,64,127,256};
 for(bits=8;bits<=16;bits+=8)for(n=0;n<6;n++)for(r=0;r<5;r++)for(o=0;o<2;o++)for(frames=0;frames<5;frames++)for(loop=0;loop<2;loop++){
  unsigned bytes=lengths[n]*(bits/8),i;C1PCMOriginal*s=malloc(sizeof(*s)+bytes);C1PCMNativeCursor c={0};int out[520];assert(s);memset(s,0,sizeof(*s)+bytes);s->serial=1;s->source=(C1PCMSource){1,lengths[n],22050,bits,1,bits/8,bytes};s->bytes=bytes;
  for(i=0;i<bytes;i++)s->data[i]=(unsigned char)(i*71+13);for(i=0;i<520;i++)out[i]=0x123456;
  assert(C1PCMNativeMix(out+4,s,counts[frames],&c,rates[r],outputs[o],loop,2048,2048)&&c.position<=lengths[n]&&c.fraction<=65535);
  for(i=0;i<4;i++)assert(out[i]==0x123456&&out[4+2*counts[frames]+i]==0x123456);
  free(s);groups++;
 }
 printf("CANONICAL_BOUNDS groups=%u passed mono8/16 short/chunk/finite/loop/source/output-rate/block bounds; no original loop-service claim\n",groups);
}
static void CanonicalBaseCase(void){
 int output[512],i;C1PCMNativeCursor before;uint64_t serial;SNVRow row;
 ALab_Shutdown();nativeOdd=1;nativeLong=1;operation_world(C1NO_EVENT);S_Cod1LoadedClear(1);table="name,file,channel,loop,type,vol_min,vol_max,pitch_min,pitch_max\nloop,a.wav,local,looping,loaded,1,1,.5,.5\nshot,b.wav,local,nonlooping,loaded,1,1,.5,.5\n";
 s_volume->value=1;s_mute->integer=0;snd.volCurrent=1;
 assert(invoke_operation(C1NO_EVENT,0)==C1NO_SELECTED&&voice_count()==1&&snvRows[45].original&&snvRows[45].backend==SNV_BASE);currentOwner=snvRows[45].owner;idle();row=snvRows[45];
 /* Poison the legacy device cache only after canonical ownership/admission. */
 for(i=0;i<row.length;i++)row.data->sndChunk[i]=-20000;
 memset(output,0,sizeof(output));assert(S_Cod1NativeVoiceBaseOutput(output,4));
 assert(!output[0]&&output[2]==((3000*1147)>>3)&&output[4]==((6001*1147)>>3)&&output[6]==((6100*1147)>>3));
 assert(snvRows[45].original_cursor.position==2&&snvRows[45].original_cursor.fraction==0);
 class_enter();assert(invoke_operation(C1NO_EVENT,0)==C1NO_SELECTED&&voice_count()==2);idle();memset(output,0,sizeof(output));assert(S_Cod1NativeVoiceBaseOutput(output,4));
 assert(output[0]==((6200*1147)>>3)&&output[4]==((12400*1147)>>3));
 /* At the third frame, summing shifted per-voice values loses one Q8 unit. */
 assert(output[4]!=((6399*1147)>>3)+((6001*1147)>>3));
 before=snvRows[45].original_cursor;freshPause.integer=1;freshTick+=50;assert(S_Cod1NativeClockFrame());sentinel(output,32);assert(S_Cod1NativeVoiceBaseOutput(output,16)&&!memcmp(&before,&snvRows[45].original_cursor,sizeof(before)));untouched(output,32);freshPause.integer=0;freshTick+=50;assert(S_Cod1NativeClockFrame());
 serial=row.original->serial;((C1PCMOriginal*)row.original)->serial++;sentinel(output,32);assert(!S_Cod1NativeVoiceBaseOutput(output,16)&&!voice_count());untouched(output,32);((C1PCMOriginal*)row.original)->serial=serial;
 puts("NATIVE_DRY_BUS groups=1 passed real native BASE2D/current-source/owned-original dry Q11, poisoned device cache, pause and serial retirement; shared wet DSP not accepted");
}


static int softwareFault,softwareQueries;static uint64_t softwareNewToken;
static void software_query(void){SNCReceipt clock;int mode=softwareFault;if(!mode||!swsPending.bus)return;softwareFault=0;softwareQueries++;S_Cod1SoftwareRetire();if(mode==2){S_Cod1SoftwareAbort();assert(S_Cod1NativeClockRead(&clock)&&SWS_Ready(&clock));softwareNewToken=SWS_Begin(&clock,64);assert(softwareNewToken);}}
static void SoftwareWetReentry(void){int mode,output[128];
 for(mode=1;mode<=2;mode++){
  source_world();ALab_Shutdown();S_Cod1LoadedClear(1);table="name,file,channel,loop,type\nshot,b.wav,local,nonlooping,loaded\n";source_apply();assert(invoke_operation(C1NO_EVENT,0)==C1NO_SELECTED&&snvRows[45].original);currentOwner=snvRows[45].owner;idle();class_step(2);
  softwareFault=mode;softwareNewToken=0;sentinel(output,128);assert(!S_Cod1NativeVoiceBaseOutput(output,64)&&!softwareFault&&!voice_count());untouched(output,128);
  if(mode==1)assert(!swsRoot&&!swsPending.bus);else{assert(softwareNewToken&&SWS_Current(softwareNewToken));SWS_End(softwareNewToken);assert(!swsPending.bus);}
  CG_Cod1ShockSoundReset();CG_Cod1ShockResourceReset();S_Cod1NativeAliasClear();ALab_Shutdown();S_AL_MapReset();S_Cod1NativeClockRetire();VectorClear(listener_origin);AxisClear(listener_axis);assert(!bindingAllocations);
 }
 assert(softwareQueries==2);puts("SOFTWARE_WET_REENTRY groups=2 passed actual output current-query reset, refused PCM and exact preservation of nested new driver stage");
}


static void FiniteReadyConnected(void){int output[128],i;
 ALab_Shutdown();nativeLong=1;nativeOdd=1;operation_world(C1NO_EVENT);S_Cod1LoadedClear(1);
 table="name,file,channel,loop,type,vol_min,vol_max,pitch_min,pitch_max\nshot,b.wav,local,nonlooping,loaded,1,1,.5598639455782313,.5598639455782313\n";
 s_volume->value=1;s_mute->integer=0;snd.volCurrent=1;assert(invoke_operation(C1NO_EVENT,0)==C1NO_SELECTED&&snvRows[45].original&&snvRows[45].fresh.effective_rate==12345);currentOwner=snvRows[45].owner;idle();
 for(i=0;i<snvRows[45].length;i++)snvRows[45].data->sndChunk[i]=-20000;
 memset(output,0,sizeof(output));assert(S_Cod1NativeVoiceBaseOutput(output,64)&&output[126]>0&&output[127]>0);
 s_mute->integer=1;memset(output,0,sizeof(output));assert(S_Cod1NativeVoiceBaseOutput(output,64)&&!snvRows[45].original_cursor.fraction&&!snvRows[45].original_cursor.history);for(i=0;i<128;i++)assert(!output[i]);
 s_mute->integer=0;memset(output,0,sizeof(output));assert(S_Cod1NativeVoiceBaseOutput(output,64)&&output[126]>0);
 S_Cod1NativeAliasClear();S_Cod1NativeClockRetire();assert(!bindingAllocations);nativeLong=nativeOdd=0;
 puts("FINITE_READY_CONNECTED groups=2 passed actual canonical BASE2D fractional quantum suffix and mute/resume phase reset with poisoned device cache");
}

static void SoftwareWetConnected(void){
 int output[512],nonzero=0,i,j;SWSBus*root;C1SWCore snapshot;float*history;SNCReceipt clock;uint64_t token,newToken;
 nativeLong=1;nativeOdd=1;source_world();ALab_Shutdown();S_Cod1LoadedClear(1);
 table="name,file,channel,loop,type,vol_min,vol_max,pitch_min,pitch_max\nloop,a.wav,local,looping,loaded,1,1,1,1\nshot,b.wav,local,nonlooping,loaded,1,1,1,1\n";
 source_apply();assert(sxCGWetOwned&&!snwBlocked&&swsRoot&&swsRoom==22);idle();class_step(2);class_enter();assert(invoke_operation(C1NO_EVENT,0)==C1NO_SELECTED&&voice_count()==1&&snvRows[45].original&&snvRows[45].backend==SNV_BASE);idle();
 for(i=0;i<20;i++){memset(output,0,sizeof(output));assert(S_Cod1NativeVoiceBaseOutput(output,64));}
 assert(!voice_count()&&swsRoot->core[swsRoot->bank].active);root=swsRoot;S_Cod1LoadedCacheReset();assert(swsRoot==root);
 for(i=0;i<20;i++){memset(output,0,sizeof(output));assert(S_Cod1NativeVoiceBaseOutput(output,64));for(j=0;j<128;j++)nonzero+=output[j]!=0;}
 assert(nonzero);snapshot=root->core[root->bank];history=malloc(snapshot.total*sizeof(float));assert(history);memcpy(history,snapshot.data,snapshot.total*sizeof(float));
 freshPause.integer=1;class_step(50);sentinel(output,128);assert(S_Cod1NativeVoiceBaseOutput(output,64));untouched(output,128);
 {C1SWCore current=root->core[root->bank];current.data=snapshot.data;assert(!memcmp(&current,&snapshot,sizeof(current))&&!memcmp(history,root->core[root->bank].data,snapshot.total*sizeof(float)));}free(history);freshPause.integer=0;class_step(0);
 /* The driver context has no actor dependency; it still rejects another map. */
 assert(S_Cod1NativeClockRead(&clock));token=SWS_Begin(&clock,64);assert(token&&SWS_Current(token));cl.serverId++;assert(!SWS_Current(token)&&!SWS_Commit(token));cl.serverId--;SWS_End(token);
 token=SWS_Begin(&clock,64);assert(token);S_Cod1SoftwareRetire();assert(!SWS_Current(token));S_Cod1SoftwareAbort();assert(!swsPending.bus);
 assert(SWS_Ready(&clock));newToken=SWS_Begin(&clock,64);assert(newToken&&newToken!=token);SWS_End(token);assert(SWS_Current(newToken)&&SWS_Commit(newToken));SWS_End(newToken);assert(!swsPending.bus);
 /* Driver retirement, not actor/cache deletion, releases histories. */
 S_Cod1NativeClockRetire();assert(!swsRoot&&!swsPending.bus);CG_Cod1ShockSoundReset();CG_Cod1ShockResourceReset();S_Cod1NativeAliasClear();ALab_Shutdown();S_AL_MapReset();assert(!bindingAllocations);VectorClear(listener_origin);AxisClear(listener_axis);nativeLong=nativeOdd=0;
 puts("SOFTWARE_WET_CONNECTED groups=6 passed real CG/CL source, native BASE2D send/DSP/PCM, source-free tail/cache clear, paused histories, map seal, retired/new stage exact cleanup");
}

int main(void){_set_abort_behavior(0,_WRITE_ABORT_MSG|_CALL_REPORTFAULT);setvbuf(stdout,NULL,_IONBF,0);int groups=0,output[512],level,i;float state[3],gain;uint64_t revision;SNMSource old;unsigned source;
 {uint32_t header[2]={1,476};assert(!CL_Cod1ShockCommand((const c1sxRequest_t*)header));header[0]=C1SX_VERSION;assert(!CL_Cod1ShockCommand((const c1sxRequest_t*)header));header[0]=1;header[1]=500;assert(!CL_Cod1ShockCommand((const c1sxRequest_t*)header));}
 CanonicalResetCase();CanonicalKernelBounds();CanonicalBaseCase();FiniteReadyConnected();SoftwareWetConnected();SoftwareWetReentry();nativeOdd=0;nativeLong=0;assert(!RetainedSourceMain());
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
