/* Actual controlled transition and console body; GAME/outer VM/world/VFS/
 * timer/panning are authored fixture leaves, no full GameSession acceptance. */
static int handoffAfterMode;
static void handoff_query(void);
#include "base_prior.inc"
#include "base_command.inc"
extern void HandoffReadFault(int),HandoffReleaseFault(int),HandoffMissingCursor(int),HandoffSeek(int,double);
extern int HandoffPhysicalCount(void),HandoffDisabled(void);
extern long long HandoffRendered(void);
static void handoff_query(void){if(handoffAfterMode&&!ALab_Active()&&ALab_MonotonicClock()){int mode=handoffAfterMode;handoffAfterMode=0;if(mode==1)frameFault=2;else{ALab_Shutdown();assert(ALab_Init(22050,0,NULL)&&ALab_NativeEnterBase(ALab_NativeInstance(dma.speed)));}}}
void HandoffReentry(int mode){
 if(mode==1||mode==8){assert(snvBusy&&snvPending.active);if(mode==8)assert(snvRows[0].backend==SNV_BASE);S_Cod1NativeVoiceClear();assert(S_Cod1NativeVoiceUses(snvPending.sfx)&&!S_Cod1LoadedInvalidate(snvPending.sfx));}
 else if(mode==2)frameFault=2;
 else if(mode==3){vmInvocation_t empty={0};int args[2]={12345,0};uint64_t id=VM_Cod1InvocationEnter(cgvm,args);VM_Cod1InvocationLeave(&empty,id);}
 else if(mode==7){uint64_t revision=snvRevision;assert(snvBusy&&snvPending.active&&!S_Cod1NativeVoiceToBase()&&snvRevision==revision&&S_Cod1NativeVoiceUses(snvPending.sfx));}
 else assert(0);
}
static void handoff_world(int loop,int body){
 S_Cod1NativeAliasClear();ALab_Shutdown();assert(ALab_Init(22050,0,NULL));handoffAfterMode=basePaintFault=frameFault=frameReads=callbackCalls=0;nativeLong=1;operation_world(loop?C1NO_LOOP:C1NO_EVENT);S_Cod1LoadedClear(1);table=baseTable;
 if(body)table="name,file,channel,loop,type,vol_min,vol_max,pitch_min,pitch_max\nloop,a.wav,body,looping,loaded,1,1,.5,.5\nshot,b.wav,body,nonlooping,loaded,1,1,.5,.5\n";
 s_volume->value=1;s_mute->integer=0;snd.volCurrent=1;
 assert(invoke_operation(loop?C1NO_LOOP:C1NO_EVENT,0)==C1NO_SELECTED&&voice_count()==1&&snvRows[body?45:0].backend==SNV_AL);currentOwner=snvRows[body?45:0].owner;idle();
}
int main(void){int groups=0,i,n,draw;int output[512];SNVRow old;SNCReceipt clock;double cursor=-1;uint64_t instance;long long rendered;
 assert(!BaseMain());
 handoff_world(0,0);assert(S_Cod1NativeVoiceALOutput(output,3));old=snvRows[0];draw=draws;assert(NativeBridgeCursor(0)==1.5&&S_Cod1NativeClockRead(&clock));S_AL_Base_f();
 assert(!ALab_Active()&&ALab_MonotonicClock()&&!HandoffPhysicalCount()&&voice_count()==1&&snvRows[0].backend==SNV_BASE&&snvRows[0].cursor==1.5&&snvRows[0].serial==old.serial&&snvRows[0].fresh.pitch==old.fresh.pitch&&snvRows[0].fresh.gain==old.fresh.gain&&draws==draw&&S_Cod1NativeClockCurrent(&clock));
 zero(output,8);assert(S_Cod1NativeVoiceBaseOutput(output,4)&&output[0]==6300*102&&snvRows[0].cursor==3.5&&S_Cod1NativeVoiceToBase()&&snvRows[0].cursor==3.5);++groups;
 handoff_world(0,0);assert(S_Cod1NativeVoiceALOutput(output,3));freshPause.integer=1;freshTick+=50;assert(S_Cod1NativeClockFrame()&&S_Cod1NativeVoiceALOutput(output,64));cursor=NativeBridgeCursor(0);
 assert(S_Cod1NativeVoiceToBase()&&snvRows[0].cursor==cursor);sentinel(output,32);assert(S_Cod1NativeVoiceBaseOutput(output,16)&&snvRows[0].cursor==cursor);untouched(output,32);
 freshPause.integer=0;freshScale.value=.5f;freshTick+=50;assert(S_Cod1NativeClockFrame()&&S_Cod1NativeVoiceBaseOutput(output,16)&&snvRows[0].cursor>cursor);++groups;
 handoff_world(0,0);old=snvRows[0];for(i=0;i<8;i++)assert(S_Cod1NativeVoiceALOutput(output,256));assert(ALab_NativeStatus(0,old.serial,old.fresh.resource)==ALAB_NATIVE_COMPLETE);
 assert(S_Cod1NativeVoiceToBase()&&snvRows[0].cursor==old.length);zero(output,32);assert(S_Cod1NativeVoiceBaseOutput(output,16)&&!voice_count()&&!S_Cod1NativeVoiceUses(old.sfx));for(i=0;i<32;i++)assert(!output[i]);++groups;
 handoff_world(1,0);HandoffSeek(0,snvRows[0].length-.5);old=snvRows[0];draw=nativeFreshCalls;assert(S_Cod1NativeVoiceToBase()&&snvRows[0].cursor==old.length-.5&&nativeFreshCalls==draw);zero(output,4);assert(S_Cod1NativeVoiceBaseOutput(output,2)&&snvRows[0].cursor==.5&&output[0]==6300*102&&output[2]==6000*102);++groups;
 handoff_world(1,0);currentVM=cgvm;VM_Cod1InvocationEnter(cgvm,arguments);assert(invoke_operation(C1NO_EVENT,0)==C1NO_SELECTED&&voice_count()==2);idle();assert(S_Cod1NativeVoiceALOutput(output,3));draw=draws;assert(S_Cod1NativeVoiceToBase()&&voice_count()==2&&draws==draw&&snvRows[0].cursor==1.5&&snvRows[1].cursor==1.5);zero(output,8);assert(S_Cod1NativeVoiceBaseOutput(output,4)&&output[0]==6300*102*2);++groups;
 handoff_world(0,1);assert(S_Cod1NativeVoiceALOutput(output,3)&&NativeBridgeCursor(45)==1.5&&S_Cod1NativeVoiceToBase()&&voice_count()==1&&snvRows[45].backend==SNV_BASE&&snvRows[45].cursor==1.5);zero(output,8);assert(S_Cod1NativeVoiceBaseOutput(output,4)&&output[0]==6300*102);++groups;
 S_Cod1NativeAliasClear();ALab_Shutdown();assert(ALab_Init(22050,0,NULL));NativeBridgeLegacy();ALab_Render(output,4);rendered=HandoffRendered();assert(S_Cod1NativeVoiceToBase()&&!ALab_Active()&&ALab_MonotonicClock());sentinel(output,32);ALab_Render(output,16);ALab_Skip(16);assert(HandoffRendered()==rendered&&S_Cod1NativeVoiceBaseOutput(output,16));untouched(output,32);++groups;
 handoff_world(0,0);HandoffMissingCursor(1);cursor=123.25;assert(ALab_NativeFreezeCursor(0,snvRows[0].serial,snvRows[0].fresh.resource,&cursor)==ALAB_NATIVE_ERROR&&cursor==123.25);assert(!S_Cod1NativeVoiceToBase()&&!voice_count()&&ALab_Active());HandoffMissingCursor(0);++groups;
 handoff_world(0,0);cursor=123.25;assert(ALab_NativeFreezeCursor(32,snvRows[0].serial,snvRows[0].fresh.resource,&cursor)==ALAB_NATIVE_ERROR&&cursor==123.25);assert(ALab_NativeFreezeCursor(0,snvRows[0].serial+1,snvRows[0].fresh.resource,&cursor)==ALAB_NATIVE_ERROR&&cursor==123.25&&voice_count()==1);assert(S_Cod1NativeVoiceToBase());++groups;
 handoff_world(1,0);NativeLoopStop(0);draw=draws;assert(!S_Cod1NativeVoiceToBase()&&!voice_count()&&draws==draw&&ALab_Active());++groups;
 handoff_world(0,0);ALab_Shutdown();draw=draws;assert(!S_Cod1NativeVoiceToBase()&&!voice_count()&&draws==draw);++groups;
 for(i=1;i<=3;i++){handoff_world(0,0);HandoffReadFault(i);assert(!S_Cod1NativeVoiceToBase()&&!voice_count()&&!snvBusy&&!snvPending.active);}++groups;
 for(i=4;i<=6;i+=2){handoff_world(0,0);HandoffReadFault(i);assert(!S_Cod1NativeVoiceToBase()&&!voice_count()&&!snvBusy&&!snvPending.active);}++groups;
 handoff_world(0,0);HandoffReadFault(5);assert(!S_Cod1NativeVoiceToBase()&&!voice_count()&&!HandoffPhysicalCount());++groups;
 for(i=2;i<=8;i+=6){handoff_world(0,0);HandoffReleaseFault(i);assert(!S_Cod1NativeVoiceToBase()&&!voice_count()&&!snvBusy&&!snvPending.active&&ALab_Active());}++groups;
 handoff_world(0,0);instance=ALab_NativeInstance(dma.speed);HandoffReleaseFault(9);assert(!S_Cod1NativeVoiceToBase()&&!voice_count()&&ALab_Active()&&ALab_NativeInstance(dma.speed)!=instance);++groups;
 for(i=1;i<=2;i++){handoff_world(0,0);handoffAfterMode=i;assert(!S_Cod1NativeVoiceToBase()&&!voice_count()&&!ALab_Active()&&ALab_MonotonicClock());}++groups;
 handoff_world(0,0);currentVM=cgvm;VM_Cod1InvocationEnter(cgvm,arguments);for(i=1;i<32;i++)assert(invoke_operation(C1NO_EVENT,0)==C1NO_SELECTED);idle();assert(S_Cod1NativeVoiceALOutput(output,3));draw=draws;assert(S_Cod1NativeVoiceToBase()&&voice_count()==32&&!HandoffPhysicalCount()&&draws==draw);for(i=0;i<32;i++)assert(snvRows[i].backend==SNV_BASE&&snvRows[i].cursor==1.5);zero(output,8);assert(S_Cod1NativeVoiceBaseOutput(output,4)&&output[0]==6300*102*32);++groups;
 handoff_world(1,0);assert(S_Cod1NativeVoiceToBase());old=snvRows[0];draw=nativeFreshCalls;next_clear(50);assert(invoke_operation(C1NO_LOOP,0)==C1NO_SELECTED&&nativeFreshCalls==draw&&snvRows[0].serial==old.serial&&snvRows[0].cursor==old.cursor);assert(invoke_operation(C1NO_EVENT,0)==C1NO_SELECTED&&voice_count()==2&&snvRows[1].backend==SNV_BASE);idle();++groups;
 handoff_world(0,0);instance=ALab_NativeInstance(dma.speed);assert(instance&&!ALab_NativeEnterBase(instance)&&ALab_Active()&&!ALab_NativeEnterBase(instance+1));HandoffReadFault(7);assert(S_Cod1NativeVoiceToBase()&&voice_count()==1&&snvRows[0].backend==SNV_BASE&&HandoffDisabled());++groups;
 S_Cod1NativeAliasClear();ALab_Shutdown();assert(!bindingAllocations&&groups==20);printf("NATIVE_HANDOFF groups=%d passed; actual freeze/cursor/status/current owner/physical release/base PCM/console/clock continuity, controlled healthy backend only\n",groups);return 0;
}
