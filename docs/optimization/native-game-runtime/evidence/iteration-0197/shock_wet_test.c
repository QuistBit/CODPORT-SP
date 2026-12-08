static int monoMissingResource;
static void mono_format_query(void);
#include <assert.h>
#include <string.h>
/* Genuine CG->CL/SV source->ENGINE state->OpenAL EAX3/native output pipeline.
 * Private GAME proof, VM outer scheduling, inputs, VFS and PCM are retained
 * authored leaves; actual GAME private lifetime is separately qualified. */
static void loop_refresh_query(void);static int nativeOdd,nativeShort;static void software_query(void);static void mixed_handoff_case(void);static void mixed_query(void);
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
static void software_query(void){mixed_query();SNCReceipt clock;int mode=softwareFault;if(!mode||!swsPending.bus)return;softwareFault=0;softwareQueries++;S_Cod1SoftwareRetire();if(mode==2){S_Cod1SoftwareAbort();assert(S_Cod1NativeClockRead(&clock)&&SWS_Ready(&clock));softwareNewToken=SWS_Begin(&clock,64);assert(softwareNewToken);}}
static void SoftwareWetReentry(void){int mode,output[128];softwareQueries=0;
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

static int RetainedWetAllMain(void){_set_abort_behavior(0,_WRITE_ABORT_MSG|_CALL_REPORTFAULT);setvbuf(stdout,NULL,_IONBF,0);int groups=0,output[512],level,i;float state[3],gain;uint64_t revision;SNMSource old;unsigned source;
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

extern void MixedRenderFault(int);extern void MixedReleaseAbortFault(void);
static int mixedFaults;static uint64_t mixedNewToken;
void MixedReleaseAbortReentry(void){assert(snvBusy&&snvPending.active&&snvAbortCookie&&!snvPendingPCM);VM_Cod1InvocationAbort();assert(!snvBusy&&!snvPending.active&&!snvAbortCookie&&!voice_count());}
void MixedRenderReentry(int mode){SNCReceipt clock;mixedFaults++;if(mode==1){ALab_Shutdown();assert(ALab_Init(22050,0,NULL));}else{S_Cod1SoftwareRetire();S_Cod1SoftwareAbort();if(mode==3){assert(S_Cod1NativeClockRead(&clock)&&SWS_Ready(&clock));mixedNewToken=SWS_Begin(&clock,64);assert(mixedNewToken);}}}
static void mixed_cleanup(void){if(vmCurrentInvocation.invocation)idle();CG_Cod1ShockSoundReset();CG_Cod1ShockResourceReset();S_Cod1NativeAliasClear();ALab_Shutdown();S_AL_MapReset();S_Cod1NativeClockRetire();VectorClear(listener_origin);AxisClear(listener_axis);nativeLong=nativeOdd=0;assert(!bindingAllocations&&!swsPending.bus);}
static void mixed_start(int al){mixed_cleanup();nativeLong=nativeOdd=1;operation_world(C1NO_EVENT);S_Cod1LoadedClear(1);mapIoMode=0;strcpy(mapCvar,"training");
 table="name,file,channel,loop,type,vol_min,vol_max,pitch_min,pitch_max\nloop,a.wav,local,looping,loaded,1,1,.5,.5\nshot,b.wav,local,nonlooping,loaded,1,1,.5,.5\n";s_volume->value=1;s_mute->integer=0;snd.volCurrent=1;
 if(al)assert(ALab_Init(22050,0,NULL));assert(invoke_operation(C1NO_EVENT,0)==C1NO_SELECTED&&voice_count()==1&&snvRows[45].original&&snvRows[45].backend==(al?SNV_SOFTWARE:SNV_BASE));currentOwner=snvRows[45].owner;idle();}
static void mixed_handoff_case(void){C1PCMNativeCursor before;int output[8];mixed_start(1);assert(S_Cod1NativeVoiceALOutput(output,3));before=snvRows[45].original_cursor;assert(before.position==1&&before.fraction==32768&&S_Cod1NativeVoiceToBase()&&snvRows[45].backend==SNV_SOFTWARE&&!memcmp(&before,&snvRows[45].original_cursor,sizeof(before)));memset(output,0,sizeof(output));assert(S_Cod1NativeVoiceBaseOutput(output,4)&&snvRows[45].original_cursor.position>before.position);mixed_cleanup();assert(S_Cod1NativeClockBegin());}
static void mixed_pcm(void){int dry[512],physical[512],mixed[512],i;C1PCMNativeCursor before;uint64_t serial;
 mixed_start(1);memset(mixed,0,sizeof(mixed));S_AL_RenderBlock((portable_samplepair_t*)mixed,64);assert(snvRows[45].original_cursor.position&&changed(mixed,128)&&!NativeLoopSource(45));
 mixed_start(1);serial=snvRows[45].serial;assert(!NativeLoopSource(45)&&ALab_NativeStatus(45,serial,snvRows[45].fresh.resource)==ALAB_NATIVE_ABSENT);for(i=0;i<snvRows[45].length;i++)snvRows[45].data->sndChunk[i]=-20000;
 memset(mixed,0,sizeof(mixed));assert(S_Cod1NativeVoiceALOutput(mixed,4));assert(abs(mixed[0])<=256&&abs(mixed[2]-((3000*1147)>>3))<=256&&abs(mixed[4]-((6001*1147)>>3))<=256&&abs(mixed[6]-((6100*1147)>>3))<=256);assert(snvRows[45].original_cursor.position==2&&!NativeLoopSource(45));
 before=snvRows[45].original_cursor;freshPause.integer=1;class_step(50);sentinel(mixed,128);assert(S_Cod1NativeVoiceALOutput(mixed,64)&&!memcmp(&before,&snvRows[45].original_cursor,sizeof(before)));for(i=0;i<128;i++)assert(abs(mixed[i])<=256);freshPause.integer=0;class_step(0);before=snvRows[45].original_cursor;freshScale.value=.5f;class_step(50);assert(S_Cod1NativeVoiceALOutput(mixed,64)&&snvRows[45].serial==serial&&snvRows[45].original_cursor.position>before.position&&snvRows[45].original_cursor.position-before.position<24&&!NativeLoopSource(45));
 mixed_start(0);memset(dry,0,sizeof(dry));assert(S_Cod1NativeVoiceBaseOutput(dry,64));
 mixed_start(1);S_Cod1NativeVoiceClear();NativeBridgeLegacy();assert(S_Cod1NativeVoiceALOutput(physical,64));
 mixed_start(1);NativeBridgeLegacy();assert(S_Cod1NativeVoiceALOutput(mixed,64));for(i=0;i<128;i++)assert(abs(mixed[i]-dry[i]-physical[i])<=512);
 /* The controlled healthy transition retains exact original-domain phase,
  * never asks an absent AL source for a fabricated canonical cursor. */
 before=snvRows[45].original_cursor;assert(S_Cod1NativeVoiceToBase()&&!ALab_Active()&&snvRows[45].backend==SNV_SOFTWARE&&!memcmp(&before,&snvRows[45].original_cursor,sizeof(before)));memset(mixed,0,sizeof(mixed));assert(S_Cod1NativeVoiceBaseOutput(mixed,64)&&snvRows[45].original_cursor.position>before.position);
 mixed_start(1);for(i=0;i<9;i++)assert(S_Cod1NativeVoiceALOutput(mixed,256));assert(!voice_count()&&!NativeLoopSource(45));mixed_cleanup();puts("MIXED_PCM groups=5 passed actual finite intake/no physical duplicate/canonical source/pause/additive physical output/healthy original phase handoff/EOF");
}


static void mixed_tail(void){int output[128],i,j,nonzero=0;mixed_cleanup();nativeLong=1;source_world();mapIoMode=0;S_Cod1LoadedClear(1);table="name,file,channel,loop,type\nshot,b.wav,local,nonlooping,loaded\n";source_apply();idle();class_step(2);class_enter();assert(invoke_operation(C1NO_EVENT,0)==C1NO_SELECTED&&snvRows[45].backend==SNV_SOFTWARE);currentOwner=snvRows[45].owner;idle();for(i=0;i<16;i++)assert(S_Cod1NativeVoiceALOutput(output,64));S_Cod1NativeVoiceClear();S_Cod1LoadedCacheReset();sxAlive=0;assert(!voice_count()&&swsRoot&&SWS_Tail());for(i=0;i<20;i++){memset(output,0,sizeof(output));assert(S_Cod1NativeVoiceALOutput(output,64));for(j=0;j<128;j++)nonzero+=abs(output[j])>512;}assert(nonzero&&!snmSource.game_instance&&!snwSource.game_instance);mixed_cleanup();puts("MIXED_TAIL groups=1 passed actual AL output with no voice rows/cache or live selected GAME source, shared driver decay retained");}

static void mixed_pool(void){int i,fresh;SNVRow old;
 mixed_start(1);S_Cod1NativeVoiceClear();class_enter();assert(invoke_operation(C1NO_LOOP,0)==C1NO_SELECTED&&voice_count()==1&&snvRows[45].backend==SNV_SOFTWARE&&!NativeLoopSource(45));old=snvRows[45];
 for(i=0;i<31;i++)assert(invoke_operation(C1NO_EVENT,0)==C1NO_SELECTED);assert(voice_count()==32);assert(invoke_operation(C1NO_EVENT,0)==C1NO_SELECTED&&voice_count()==32&&snvRows[45].serial!=old.serial&&!snvRows[45].fresh.loop);for(i=45;i<77;i++)assert(snvRows[i].backend==SNV_SOFTWARE&&!NativeLoopSource(i));idle();mixed_cleanup();
 mixed_start(1);old=snvRows[45];class_enter();for(i=1;i<32;i++)assert(invoke_operation(C1NO_EVENT,0)==C1NO_SELECTED);assert(voice_count()==32&&invoke_operation(C1NO_LOOP,0)==C1NO_SELECTED&&voice_count()==32&&snvRows[45].fresh.loop&&snvRows[45].serial!=old.serial);old=snvRows[45];fresh=nativeFreshCalls;idle();next_clear(50);assert(invoke_operation(C1NO_LOOP,0)==C1NO_SELECTED&&nativeFreshCalls==fresh&&voice_count()==32&&snvRows[45].serial==old.serial);idle();mixed_cleanup();
 puts("MIXED_POOL groups=2 passed disjoint software2D loop/finite pool, exact replacement both directions and full-pool refresh without Fresh/physical duplicate");
}


static int mixedQueryCountdown,mixedQueryCalls,mixedQueryMode;
static void mixed_query(void){mono_format_query();if(!mixedQueryCountdown||!swsPending.bus)return;if(--mixedQueryCountdown)return;mixedQueryCalls++;MixedRenderReentry(mixedQueryMode);}
static void mixed_query_abort(void){int mode,output[128];for(mode=2;mode<=3;mode++){mixed_start(1);mixedQueryCountdown=2;mixedQueryMode=mode;mixedQueryCalls=mixedFaults=0;mixedNewToken=0;sentinel(output,128);assert(!S_Cod1NativeVoiceALOutput(output,64)&&mixedQueryCalls==1&&mixedFaults==1&&!voice_count());untouched(output,128);if(mode==3){assert(mixedNewToken&&SWS_Current(mixedNewToken));SWS_End(mixedNewToken);}else assert(!swsPending.bus);mixedQueryCountdown=0;mixed_cleanup();}puts("MIXED_QUERY_ABORT groups=2 passed actual second source-current callback frees old stage before shared helper core acquisition, newer stage preserved");}

static void mixed_reentry(void){int mode,output[128];for(mode=1;mode<=3;mode++){mixed_start(1);mixedFaults=0;mixedNewToken=0;MixedRenderFault(mode);sentinel(output,128);assert(!S_Cod1NativeVoiceALOutput(output,64)&&mixedFaults==1&&!voice_count());untouched(output,128);if(mode==3){assert(mixedNewToken&&SWS_Current(mixedNewToken));SWS_End(mixedNewToken);}else assert(!swsPending.bus);mixed_cleanup();}puts("MIXED_REENTRY groups=3 passed actual post-render AL incarnation, resident abort and newer-stage preservation");}

/* Exercise the actual canonical BASE loop consumer; the original DLL fixture
 * separately proves its source/DSP arithmetic. No device cache supplies PCM. */
static void loop_base_start(int samples,const char*pitch){static char aliases[512];
 mixed_cleanup();nativeShort=samples;nativeLong=nativeOdd=1;operation_world(C1NO_LOOP);ALab_Shutdown();S_Cod1LoadedClear(1);
 snprintf(aliases,sizeof(aliases),"name,file,channel,loop,type,vol_min,vol_max,pitch_min,pitch_max\nloop,a.wav,local,looping,loaded,1,1,%s,%s\n",pitch,pitch);table=aliases;
 s_volume->value=1;s_mute->integer=0;snd.volCurrent=1;
 assert(invoke_operation(C1NO_LOOP,0)==C1NO_SELECTED&&voice_count()==1&&snvRows[45].original&&snvRows[45].backend==SNV_BASE&&snvRows[45].fresh.loop&&snvRows[45].fresh.source.samples==(unsigned)samples&&!NativeLoopSource(45));currentOwner=snvRows[45].owner;idle();
}
static void LoopBaseConnected(void){int profile,output[256],dry[256],block,i;SNVRow old;C1PCMNativeCursor expected,before;unsigned fresh;uint32_t mark;
 for(profile=0;profile<2;profile++){
  loop_base_start(profile?5:1,profile?".5598639455782313":"2");old=snvRows[45];memset(&expected,0,sizeof(expected));for(i=0;i<old.length;i++)old.data->sndChunk[i]=-20000;
  for(block=0;block<40;block++){
   memset(dry,0,sizeof(dry));memset(output,0,sizeof(output));assert(C1PCMNativeService(dry,NULL,old.original,127,&expected,old.fresh.effective_rate,22050,1,1147,1147,0));
   assert(S_Cod1NativeVoiceBaseOutput(output,127)&&voice_count()==1&&snvRows[45].serial==old.serial&&!memcmp(&expected,&snvRows[45].original_cursor,sizeof(expected))&&SNV_Status(45,snvRows+45)==ALAB_NATIVE_PLAYING);
   for(i=0;i<254;i++)assert(output[i]==(dry[i]>>3));
  }
  before=snvRows[45].original_cursor;freshPause.integer=1;class_step(50);sentinel(output,256);assert(S_Cod1NativeVoiceBaseOutput(output,127)&&!memcmp(&before,&snvRows[45].original_cursor,sizeof(before)));untouched(output,256);freshPause.integer=0;class_step(0);
  s_mute->integer=1;memset(output,0,sizeof(output));assert(S_Cod1NativeVoiceBaseOutput(output,127)&&!snvRows[45].original_cursor.fraction&&!snvRows[45].original_cursor.history);for(i=0;i<254;i++)assert(!output[i]);s_mute->integer=0;
  freshScale.value=.25f;class_step(50);before=snvRows[45].original_cursor;memset(dry,0,sizeof(dry));expected=before;assert(C1PCMNativeService(dry,NULL,old.original,127,&expected,old.fresh.effective_rate/4,22050,1,1147,1147,0));memset(output,0,sizeof(output));assert(S_Cod1NativeVoiceBaseOutput(output,127)&&!memcmp(&expected,&snvRows[45].original_cursor,sizeof(expected)));for(i=0;i<254;i++)assert(output[i]==(dry[i]>>3));freshScale.value=1;class_step(0);
  before=snvRows[45].original_cursor;fresh=nativeFreshCalls;next_clear(50);assert(invoke_operation(C1NO_LOOP,0)==C1NO_SELECTED&&nativeFreshCalls==fresh&&voice_count()==1&&snvRows[45].serial==old.serial&&snvRows[45].handle==old.handle&&snvRows[45].fresh.pitch==old.fresh.pitch&&!memcmp(&before,&snvRows[45].original_cursor,sizeof(before))&&snvRows[45].loop_stamp==snvLoopStamp);idle();
  mark=snvLoopStamp;freshPause.integer=1;next_clear(50);idle();assert(voice_count()==1&&snvLoopStamp==mark);freshPause.integer=0;next_clear(50);idle();assert(voice_count()==1);next_clear(50);idle();assert(!voice_count());
 }
 loop_base_start(5,"2");old=snvRows[45];S_Cod1NativeVoiceRetire(&old.owner);assert(!voice_count());loop_base_start(1,"2");old=snvRows[45];((C1PCMOriginal*)old.original)->serial++;sentinel(output,256);assert(!S_Cod1NativeVoiceBaseOutput(output,127)&&!voice_count());untouched(output,256);((C1PCMOriginal*)old.original)->serial--;
 mixed_cleanup();nativeShort=0;puts("LOOP_BASE_CONNECTED groups=6 passed actual short-loop PCM/status/pause/mute/scale/refresh without Fresh/clear-mark/owner and canonical serial retirement; source arithmetic qualified separately");
}


static void loop_al_start(int samples,const char*pitch,int variable){static char aliases[512];
 mixed_cleanup();nativeShort=samples;nativeLong=nativeOdd=1;operation_world(C1NO_LOOP);if(!ALab_Active())assert(ALab_Init(22050,0,NULL));S_Cod1LoadedClear(1);
 snprintf(aliases,sizeof(aliases),"name,file,channel,loop,type,vol_min,vol_max,pitch_min,pitch_max\nloop,a.wav,local,looping,loaded,%s,1,%s,%s\n",variable?".25":"1",pitch,pitch);table=aliases;s_volume->value=1;s_mute->integer=0;snd.volCurrent=1;
 assert(invoke_operation(C1NO_LOOP,0)==C1NO_SELECTED&&voice_count()==1&&snvRows[45].backend==SNV_SOFTWARE&&snvRows[45].original&&snvRows[45].fresh.loop&&snvRows[45].fresh.source.samples==(unsigned)samples&&!NativeLoopSource(45));currentOwner=snvRows[45].owner;idle();
}
static void LoopALConnected(void){int profile,output[256],dry[256],block,i;SNVRow old;C1PCMNativeCursor expected,before;unsigned fresh;uint32_t mark;
 for(profile=0;profile<2;profile++){
  loop_al_start(profile?5:1,profile?".5598639455782313":"2",0);old=snvRows[45];memset(&expected,0,sizeof(expected));for(i=0;i<old.length;i++)old.data->sndChunk[i]=-20000;
  for(block=0;block<40;block++){
   memset(dry,0,sizeof(dry));memset(output,0,sizeof(output));assert(C1PCMNativeService(dry,NULL,old.original,127,&expected,old.fresh.effective_rate,22050,1,1147,1147,0));
   if(!block)S_AL_RenderBlock((portable_samplepair_t*)output,127);else assert(S_Cod1NativeVoiceALOutput(output,127));
   assert(voice_count()==1&&snvRows[45].serial==old.serial&&!memcmp(&expected,&snvRows[45].original_cursor,sizeof(expected))&&SNV_Status(45,snvRows+45)==ALAB_NATIVE_PLAYING&&!NativeLoopSource(45));for(i=0;i<254;i++)assert(abs(output[i]-(dry[i]>>3))<=256);
  }
  if(!profile)assert(snvRows[45].original_cursor.position==1); /* true buffer EOF, still playing next service */
  before=snvRows[45].original_cursor;freshPause.integer=1;class_step(50);sentinel(output,256);assert(S_Cod1NativeVoiceALOutput(output,127)&&!memcmp(&before,&snvRows[45].original_cursor,sizeof(before)));for(i=0;i<254;i++)assert(abs(output[i])<=256);freshPause.integer=0;class_step(0);
  s_mute->integer=1;assert(S_Cod1NativeVoiceALOutput(output,127)&&!snvRows[45].original_cursor.fraction&&!snvRows[45].original_cursor.history);for(i=0;i<254;i++)assert(abs(output[i])<=256);s_mute->integer=0;
  freshScale.value=.25f;class_step(50);before=snvRows[45].original_cursor;expected=before;memset(dry,0,sizeof(dry));assert(C1PCMNativeService(dry,NULL,old.original,127,&expected,old.fresh.effective_rate/4,22050,1,1147,1147,0));assert(S_Cod1NativeVoiceALOutput(output,127)&&!memcmp(&expected,&snvRows[45].original_cursor,sizeof(expected)));for(i=0;i<254;i++)assert(abs(output[i]-(dry[i]>>3))<=256);freshScale.value=1;class_step(0);
  before=snvRows[45].original_cursor;fresh=nativeFreshCalls;next_clear(50);assert(invoke_operation(C1NO_LOOP,0)==C1NO_SELECTED&&nativeFreshCalls==fresh&&voice_count()==1&&snvRows[45].serial==old.serial&&snvRows[45].original==old.original&&snvRows[45].handle==old.handle&&snvRows[45].fresh.pitch==old.fresh.pitch&&!memcmp(&before,&snvRows[45].original_cursor,sizeof(before))&&snvRows[45].loop_stamp==snvLoopStamp&&!NativeLoopSource(45));idle();
  mark=snvLoopStamp;freshPause.integer=1;next_clear(50);idle();assert(voice_count()==1&&snvLoopStamp==mark);freshPause.integer=0;
  before=snvRows[45].original_cursor;assert(S_Cod1NativeVoiceToBase()&&!ALab_Active()&&snvRows[45].backend==SNV_SOFTWARE&&!memcmp(&before,&snvRows[45].original_cursor,sizeof(before)));next_clear(50);assert(invoke_operation(C1NO_LOOP,0)==C1NO_SELECTED&&nativeFreshCalls==fresh&&snvRows[45].serial==old.serial&&!memcmp(&before,&snvRows[45].original_cursor,sizeof(before)));idle();assert(S_Cod1NativeVoiceBaseOutput(output,127));
  next_clear(50);idle();assert(voice_count()==1);next_clear(50);idle();assert(!voice_count());
 }
 loop_al_start(1,"2",0);old=snvRows[45];S_Cod1NativeVoiceRetire(&old.owner);assert(!voice_count());loop_al_start(5,"2",0);old=snvRows[45];((C1PCMOriginal*)old.original)->serial++;sentinel(output,256);assert(!S_Cod1NativeVoiceALOutput(output,127)&&!voice_count());untouched(output,256);((C1PCMOriginal*)old.original)->serial--;
 mixed_cleanup();nativeShort=0;puts("LOOP_AL_CONNECTED groups=8 passed real outer/mixed PCM, short EOF still playing, canonical/no physical duplicate/pause/mute/scale/refresh/clear/healthy BASE phase/owner and resource retirement");
}
static int loopRefreshFault,loopRefreshCalls;static uint64_t loopRefreshSerial;static float loopRefreshOldGain;
static void loop_refresh_query(void){int mode=loopRefreshFault;if(!mode||!snvBusy||!snvPending.active||snvPending.serial!=loopRefreshSerial||snvRows[45].serial!=loopRefreshSerial||snvRows[45].fresh.gain==loopRefreshOldGain)return;loopRefreshFault=0;loopRefreshCalls++;if(mode==1){ALab_Shutdown();assert(ALab_Init(22050,0,NULL));}else if(mode==2)S_Cod1NativeVoiceRetire(&snvRows[45].owner);else VM_Cod1InvocationAbort();}
static void LoopALRefreshReentry(void){int mode,result,fresh;SNVRow old;for(mode=1;mode<=3;mode++){
 loop_al_start(5,".5598639455782313",1);old=snvRows[45];assert(old.fresh.gain!=(float)((double).25f*(double).8f));loopRefreshSerial=old.serial;loopRefreshOldGain=old.fresh.gain;loopRefreshFault=mode;loopRefreshCalls=0;fresh=nativeFreshCalls;next_clear(50);result=invoke_operation(C1NO_LOOP,0);assert(!loopRefreshFault&&loopRefreshCalls==1&&nativeFreshCalls==fresh&&!snvPending.active&&!snvBusy&&!NativeLoopSource(45));assert(result==(mode==3?0:C1NO_SELECTED));
 if(mode==2)assert(!voice_count());else assert(voice_count()==1&&snvRows[45].serial==old.serial&&snvRows[45].loop_stamp==old.loop_stamp&&snvRows[45].fresh.gain==(float)((double).25f*(double).8f)&&!memcmp(&old.original_cursor,&snvRows[45].original_cursor,sizeof(old.original_cursor)));
 if(vmCurrentInvocation.invocation)idle();mixed_cleanup();nativeShort=0;
 }puts("LOOP_AL_REFRESH_REENTRY groups=3 passed consumed minimum gain before refusal, old mark/phase, context ABA/owner retire/actual VM abort and no Fresh");}
static void LoopALOutputReentry(void){int mode,output[128];for(mode=1;mode<=3;mode++){loop_al_start(5,"2",0);mixedFaults=0;mixedNewToken=0;MixedRenderFault(mode);sentinel(output,128);assert(!S_Cod1NativeVoiceALOutput(output,64)&&mixedFaults==1&&!voice_count());untouched(output,128);if(mode==3){assert(mixedNewToken&&SWS_Current(mixedNewToken));SWS_End(mixedNewToken);}else assert(!swsPending.bus);mixed_cleanup();nativeShort=0;}puts("LOOP_AL_OUTPUT_REENTRY groups=3 passed actual post-render context/abort/newer-stage preservation for software loop output");}

static void loop_al_wet_tail(void){int output[128],i,j,nonzero=0;mixed_cleanup();nativeLong=1;nativeShort=5;source_world();mapIoMode=0;S_Cod1LoadedClear(1);table="name,file,channel,loop,type\nloop,a.wav,local,looping,loaded\n";source_apply();idle();class_step(2);class_enter();S_ClearLoopingSounds();assert(invoke_operation(C1NO_LOOP,0)==C1NO_SELECTED&&snvRows[45].backend==SNV_SOFTWARE&&snvRows[45].fresh.loop&&!NativeLoopSource(45));currentOwner=snvRows[45].owner;idle();for(i=0;i<16;i++)assert(S_Cod1NativeVoiceALOutput(output,64));S_Cod1NativeVoiceClear();S_Cod1LoadedCacheReset();sxAlive=0;assert(!voice_count()&&swsRoot&&SWS_Tail());for(i=0;i<20;i++){memset(output,0,sizeof(output));assert(S_Cod1NativeVoiceALOutput(output,64));for(j=0;j<128;j++)nonzero+=abs(output[j])>512;}assert(nonzero&&!snmSource.game_instance&&!snwSource.game_instance);mixed_cleanup();nativeShort=0;puts("LOOP_AL_WET_TAIL groups=1 passed real selected wet inheritance, infinite short-loop send/shared DSP, explicit voice/cache/source release and actor-free tail");}
static int monoFormatFault,monoFormatCalls;
static void mono_format_query(void){if(monoFormatFault&&swsPending.bus){monoFormatFault=0;monoFormatCalls++;C1SW_DigitalSelect(1);}}
static void MonoFormatConnected(void){int al,output[256];unsigned bank;C1SWCore committed;SWSBus*root;
 C1SW_DigitalSelect(0);assert(C1SW_DigitalChannels()==1);
 LoopBaseConnected();LoopALConnected();SoftwareWetConnected();SoftwareWetReentry();mixed_tail();loop_al_wet_tail();mixed_query_abort();mixed_reentry();
 for(al=0;al<2;al++){
  C1SW_DigitalSelect(0);if(al)loop_al_start(5,"2",0);else loop_base_start(5,"2");memset(output,0,sizeof(output));assert(al?S_Cod1NativeVoiceALOutput(output,127):S_Cod1NativeVoiceBaseOutput(output,127));assert(swsRoot&&swsRoot->channels==1&&swsRoot->core[swsRoot->bank].channels==1);root=swsRoot;bank=root->bank;committed=root->core[bank];
  monoFormatFault=1;monoFormatCalls=0;sentinel(output,256);assert(!(al?S_Cod1NativeVoiceALOutput(output,127):S_Cod1NativeVoiceBaseOutput(output,127))&&!monoFormatFault&&monoFormatCalls==1&&!voice_count());untouched(output,256);assert(swsRoot==root&&root->bank==bank&&!memcmp(&committed,&root->core[bank],sizeof(committed))&&!swsPending.bus&&C1SW_DigitalChannels()==2);
  mixed_cleanup();
 }
 for(al=0;al<2;al++){C1SW_DigitalSelect(0);if(al)loop_al_start(5,"2",0);else loop_base_start(5,"2");assert(!swsRoot&&!swsPending.bus);monoMissingResource=1;sentinel(output,256);assert(!(al?S_Cod1NativeVoiceALOutput(output,127):S_Cod1NativeVoiceBaseOutput(output,127))&&!voice_count());untouched(output,256);assert(!swsRoot&&!swsPending.bus);monoMissingResource=0;mixed_cleanup();}
 C1SW_DigitalSelect(1);nativeShort=0;puts("MONO_FORMAT passed actual AL/BASE filtered short-loop PCM/phase, pause/mute/refresh/handoff, shared wet/actor-free tail, reentry/abort/newer-stage preservation and selected-format refusal before PCM/history publication");
}
int main(void){_set_abort_behavior(0,_WRITE_ABORT_MSG|_CALL_REPORTFAULT);setvbuf(stdout,NULL,_IONBF,0);assert(!MapMain());LoopBaseConnected();LoopALConnected();LoopALRefreshReentry();LoopALOutputReentry();loop_al_wet_tail();FiniteReadyConnected();SoftwareWetConnected();SoftwareWetReentry();mixed_pcm();mixed_tail();mixed_pool();mixed_query_abort();mixed_reentry();MonoFormatConnected();mixed_cleanup();puts("MIXED_SOFTWARE passed; actual native caller/physical OpenAL plus canonical software PCM, authored GAME/VFS/timer leaves");return 0;}
