/* Actual common CNO/CG helper/CL current-source/native sampled owner and whole
 * OpenAL/EAL. Authored GAME/VFS/PCM loader/timer/panning remain explicit. */
static unsigned nativeFreshCalls;
void S_ClearLoopingSounds(void);
#include "pipeline_prior.inc"
#include "clear_looping_sound.inc"
int S_Cod1NativeAliasFresh(const SNAScope*s,unsigned variant,uint32_t offset,float fraction,SNAFresh*out,int(*current)(void*),void*context){++nativeFreshCalls;return NativeActualFresh(s,variant,offset,fraction,out,current,context);}
extern unsigned NativeLoopSource(int);
extern unsigned NativeLoopBuffer(int);
extern int NativeLoopFlag(int);
extern void NativeLoopStop(int);
extern int NativePhysicalLoops(void);
static const char loopTable[]="name,sequence,file,channel,loop,type,probability,vol_min,vol_max,pitch_min,pitch_max\nloop,1,a.wav,weapon,looping,loaded,1,.1,.6,.5,.5\nloop,2,b.wav,weapon,looping,loaded,1,.4,.9,1.25,1.25\nloop,3,c.wav,weapon,looping,loaded,1,.8,1.2,2,2\nshot,1,c.wav,voice,nonlooping,loaded,1,1,1,1,1\n";
static void loop_world(void){frameFault=frameReads=callbackCalls=0;nativeLong=1;operation_world(C1NO_LOOP);table=loopTable;nativeFreshCalls=0;assert(invoke_operation(C1NO_LOOP,0)==C1NO_SELECTED&&voice_count()==1&&voice_first()==0&&snvRows[0].fresh.loop&&nativeFreshCalls==1);currentOwner=snvRows[0].owner;idle();}
static void next_clear(unsigned delta){freshTick+=delta;assert(S_Cod1NativeClockFrame());currentVM=cgvm;VM_Cod1InvocationEnter(cgvm,arguments);S_ClearLoopingSounds();}
static void set_loop(int alias){cg_entities[MAX_CLIENTS].currentState.loopSound=alias;cl.parseEntities[9].loopSound=alias;bindSnapshot.entities[0].loopSound=alias;}
int main(void){int groups=0,i,n;int output[512];SNVRow old;unsigned source,buffer,fresh;double cursor;uint32_t mark;
 assert(!PipelineMain());assert(ALab_Init(22050,0,NULL));
 loop_world();source=NativeLoopSource(0);assert(source&&NativeLoopFlag(0)&&S_Cod1NativeVoiceALOutput(output,256)&&changed(output,512));
 for(i=0;i<8;i++)assert(S_Cod1NativeVoiceALOutput(output,256));assert(voice_count()==1&&ALab_NativePlaying(0,snvRows[0].serial,snvRows[0].fresh.resource));++groups;
 // New selected variant/class is not the refresh key. Actual old sample,
 // pitch/serial/cursor survive while current selected minimum updates gain.
 loop_world();old=snvRows[0];source=NativeLoopSource(0);buffer=NativeLoopBuffer(0);assert(S_Cod1NativeVoiceALOutput(output,64));cursor=NativeBridgeCursor(0);fresh=nativeFreshCalls;
 next_clear(50);assert(invoke_operation(C1NO_LOOP,0)==C1NO_SELECTED&&nativeFreshCalls==fresh);n=(int)snaRows[1]->selected_variant;
 assert(snvRows[0].serial==old.serial&&snvRows[0].handle==old.handle&&snvRows[0].fresh.variant==old.fresh.variant&&snvRows[0].fresh.pitch==old.fresh.pitch&&snvRows[0].fresh.end_stamp==old.fresh.end_stamp&&snvRows[0].fresh.gain==(float)((double)snaRows[1]->plan.variants[n].volume_min*(double).8f)&&NativeLoopSource(0)==source&&NativeLoopBuffer(0)==buffer&&NativeBridgeCursor(0)==cursor&&snvRows[0].loop_stamp==snvLoopStamp);idle();++groups;
 // All later selections can change class, while an existing alias group loop
 // keeps its originally allocated class/handle. Incoming minimum still wins.
 {int slot,changedClass=0;operation_world(C1NO_LOOP);table="name,sequence,file,channel,loop,type,probability\nloop,1,a.wav,weapon,looping,loaded,1\nloop,2,b.wav,body,looping,loaded,1\nloop,3,c.wav,local,looping,loaded,1\n";nativeFreshCalls=0;assert(invoke_operation(C1NO_LOOP,0)==C1NO_SELECTED);slot=voice_first();assert(slot==0||slot==45);old=snvRows[slot];source=NativeLoopSource(slot);fresh=nativeFreshCalls;currentOwner=old.owner;idle();
 for(i=0;i<16;i++){next_clear(50);assert(invoke_operation(C1NO_LOOP,0)==C1NO_SELECTED&&nativeFreshCalls==fresh&&voice_count()==1&&voice_first()==slot&&snvRows[slot].fresh.native_channel==old.fresh.native_channel&&NativeLoopSource(slot)==source);changedClass|=snaRows[1]->plan.variants[snaRows[1]->selected_variant].native_channel!=old.fresh.native_channel;idle();}assert(changedClass);}++groups;
 loop_world();old=snvRows[0];next_clear(50);set_loop(0);n=operationCalls;fresh=nativeFreshCalls;assert(CG_Cod1NativeSoundLoop(cg_entities+MAX_CLIENTS)==1&&operationCalls==n&&nativeFreshCalls==fresh&&voice_count()==1);idle();
 assert(S_Cod1NativeVoiceALOutput(output,64)&&voice_count()==1);next_clear(50);assert(!voice_count()&&ALab_NativeStatus(0,old.serial,old.fresh.resource)==ALAB_NATIVE_ABSENT);idle();++groups;
 loop_world();mark=snvLoopStamp;next_clear(0);idle();next_clear(0);assert(voice_count()==1&&snvLoopStamp==mark);idle();++groups;
 // Stale-loop cleanup preserves an independent finite effect of this owner.
 loop_world();next_clear(50);assert(invoke_operation(C1NO_EVENT,0)==C1NO_SELECTED&&voice_count()==2&&!snvRows[1].fresh.loop);idle();next_clear(50);assert(voice_count()==1&&!snvRows[1].fresh.loop&&!snvRows[0].active);idle();++groups;
 loop_world();next_clear(50);assert(invoke_operation(C1NO_EVENT,0)==C1NO_SELECTED);idle();S_Cod1NativeVoiceLoopFrame(1);assert(voice_count()==1&&!snvRows[1].fresh.loop);++groups;
 loop_world();old=snvRows[0];fresh=nativeFreshCalls;cursor=NativeBridgeCursor(0);mark=snvLoopStamp;freshPause.integer=1;next_clear(200);assert(snvLoopStamp==mark&&voice_count()==1);idle();assert(S_Cod1NativeVoiceALOutput(output,256)&&NativeBridgeCursor(0)==cursor&&nativeFreshCalls==fresh);next_clear(200);idle();assert(S_Cod1NativeVoiceALOutput(output,256)&&NativeBridgeCursor(0)==cursor);++groups;
 freshPause.integer=0;next_clear(50);assert(voice_count()==1);assert(invoke_operation(C1NO_LOOP,0)==C1NO_SELECTED&&nativeFreshCalls==fresh&&snvRows[0].serial==old.serial);idle();assert(S_Cod1NativeVoiceALOutput(output,64)&&NativeBridgeCursor(0)!=cursor);++groups;
 loop_world();old=snvRows[0];fresh=nativeFreshCalls;NativeLoopStop(0);assert(ALab_NativeStatus(0,old.serial,old.fresh.resource)==ALAB_NATIVE_ERROR);next_clear(50);assert(invoke_operation(C1NO_LOOP,0)==C1NO_SELECTED&&nativeFreshCalls==fresh+1&&snvRows[0].serial>old.serial&&NativeLoopFlag(0));idle();++groups;
 // Common play callers derive lifetime from registered alias metadata.
 loop_world();fresh=nativeFreshCalls;next_clear(50);cg_entities[MAX_CLIENTS].currentState.eventParms[0]=cl.parseEntities[9].eventParms[0]=bindSnapshot.entities[0].eventParms[0]=1;assert(invoke_operation(C1NO_EVENT,0)==C1NO_SELECTED&&nativeFreshCalls==fresh&&voice_count()==1&&NativeLoopFlag(0));idle();++groups;
 frameFault=0;nativeLong=1;operation_world(C1NO_LOOP);table="name,file,channel,loop,type\nloop,a.wav,weapon,nonlooping,loaded\n";nativeFreshCalls=0;assert(invoke_operation(C1NO_LOOP,0)==C1NO_SELECTED&&!snvRows[0].fresh.loop&&!NativeLoopFlag(0));assert(invoke_operation(C1NO_LOOP,0)==C1NO_SELECTED&&voice_count()==2&&nativeFreshCalls==2);idle();++groups;
 // Refused refresh keeps the original valid minimum-gain store prefix but
 // cannot renew the stale mark or restart/re-upload the sample.
 loop_world();old=snvRows[0];fresh=nativeFreshCalls;source=NativeLoopSource(0);next_clear(50);NativeBridgeFault(7);assert(!invoke_operation(C1NO_LOOP,0)&&callbackCalls==1&&nativeFreshCalls==fresh&&voice_count()==1&&snvRows[0].loop_stamp==old.loop_stamp&&NativeLoopSource(0)==source);n=(int)snaRows[1]->selected_variant;assert(snvRows[0].fresh.gain==(float)((double)snaRows[1]->plan.variants[n].volume_min*(double).8f));idle();next_clear(50);assert(!voice_count());idle();++groups;
 loop_world();fresh=nativeFreshCalls;source=NativeLoopSource(0);next_clear(50);NativeBridgeFault(8);assert(invoke_operation(C1NO_LOOP,0)==C1NO_SELECTED&&callbackCalls==1&&nativeFreshCalls==fresh&&voice_count()==1&&NativeLoopSource(0)==source&&snvRows[0].loop_stamp==snvLoopStamp);idle();++groups;
 loop_world();next_clear(50);NativeBridgeFault(9);assert(invoke_operation(C1NO_LOOP,0)==C1NO_SELECTED&&callbackCalls==1&&!voice_count()&&!snvPending.active&&!snvBusy);idle();++groups;
 loop_world();S_Cod1NativeAliasClear();assert(!voice_count()&&!bindingAllocations&&NativePhysicalLoops()==64);++groups;
 ALab_Shutdown();assert(groups==16);printf("NATIVE_LOOPS groups=%d passed; actual common CNO/loop refresh/clear phase/PCM, authored GAME/VFS/timer/panning leaves\n",groups);return 0;
}
