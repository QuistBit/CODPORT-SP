#include "q_shared.h"
#include "snd_cod1_native_voice.h"
static int voiceFault,pendingPinObserved;
#include "operation_prior.inc"
static void voice_callback(void){if(!voiceFault||!snvBusy||!snvPending.active||draws<4)return;
 voiceFault=0;S_Cod1NativeVoiceClear();assert(S_Cod1NativeVoiceUses(snvPending.sfx)&&!S_Cod1LoadedInvalidate(snvPending.sfx));pendingPinObserved++;
}
static int voice_count(void){int i,n=0;for(i=0;i<77;i++)n+=!!snvRows[i].active;return n;}
static int voice_first(void){int i;for(i=0;i<77;i++)if(snvRows[i].active)return i;return -1;}
static void voice_world(int spatial){voiceFault=pendingPinObserved=0;operation_world(C1NO_EVENT);S_Cod1LoadedClear(1);if(!spatial)table="name,sequence,file,channel,loop,type,probability\nshot,1,a.wav,body,nonlooping,loaded,1\nshot,2,b.wav,body,nonlooping,loaded,1\nshot,3,c.wav,body,nonlooping,loaded,1\n";assert(!voice_count()&&!S_Cod1NativeVoiceUses(NULL));}
int main(void){int groups=0,i,n,slot;uint64_t serial;c1neReceipt_t owner,wrong;SNVRow before;
 assert(!OperationMain());
 voice_world(1);assert(invoke_operation(C1NO_EVENT,0)==C1NO_SELECTED&&voice_count()==1&&voice_first()==0&&draws==4&&!sldScene.incarnation);before=snvRows[0];assert(before.active&&before.serial&&before.owner.module_revision==99&&before.owner.epoch==77&&before.owner.entity==MAX_CLIENTS&&before.fresh.variant<3&&before.fresh.native_channel==C1SC_WEAPON&&!before.fresh.loop&&SNV_Resource(&before));++groups;
 assert(S_Cod1LoadedUsesSfx(before.sfx)&&!S_Cod1LoadedInvalidate(before.sfx)&&S_Cod1NativeVoiceUses(NULL));++groups;
 owner=before.owner;wrong=owner;wrong.generation++;S_Cod1NativeVoiceRetire(&wrong);assert(voice_count()==1&&S_Cod1LoadedUsesSfx(before.sfx));++groups;
 owner.time++;S_Cod1NativeVoiceRetire(&owner);assert(!voice_count()&&!S_Cod1NativeVoiceUses(before.sfx)&&S_Cod1LoadedInvalidate(before.sfx));++groups;
 voice_world(0);assert(invoke_operation(C1NO_EVENT,0)==C1NO_SELECTED&&voice_count()==1&&voice_first()==45&&snvRows[45].fresh.native_channel==C1SC_BODY&&draws==4);++groups;
 voice_world(1);for(i=0;i<32;i++)assert(invoke_operation(C1NO_EVENT,0)==C1NO_SELECTED);assert(voice_count()==32);for(i=32;i<77;i++)assert(!snvRows[i].active);serial=snvRows[0].serial;assert(invoke_operation(C1NO_EVENT,0)==C1NO_SELECTED&&voice_count()==32&&snvRows[0].serial>serial);++groups;
 for(i=0;i<3;i++)snaRows[2]->plan.variants[i].native_channel=C1SC_AUTO;n=draws;serial=snvSerial;assert(invoke_operation(C1NO_EVENT,0)==C1NO_SELECTED&&draws==n+4&&snvSerial==serial&&voice_count()==32&&!snvPending.active&&!snvBusy);++groups;
 voice_world(1);voiceFault=1;assert(invoke_operation(C1NO_EVENT,0)==C1NO_SELECTED&&draws==4&&pendingPinObserved==1&&!voice_count()&&!snvPending.active&&!snvBusy&&!S_Cod1NativeVoiceUses(NULL));++groups;
 voice_world(1);bindFault=1;assert(!invoke_operation(C1NO_EVENT,0)&&!voice_count()&&!draws);++groups;
 voice_world(1);assert(invoke_operation(C1NO_EVENT,0)==C1NO_SELECTED);before=snvRows[0];S_Cod1NativeAliasClear();assert(!voice_count()&&!S_Cod1NativeVoiceUses(NULL)&&S_Cod1LoadedInvalidate(before.sfx));++groups;
 voice_world(1);assert(invoke_operation(C1NO_EVENT,0)==C1NO_SELECTED);before=snvRows[0];S_Cod1NativeClockRetire();assert(!voice_count()&&!S_Cod1NativeVoiceUses(NULL));++groups;
 voice_world(1);assert(invoke_operation(C1NO_EVENT,0)==C1NO_SELECTED);S_Cod1LoadedClear(1);assert(!voice_count()&&!S_Cod1NativeVoiceUses(NULL));++groups;
 voice_world(1);snd.s_soundMute=1;assert(invoke_operation(C1NO_EVENT,0)==C1NO_SELECTED&&!voice_count()&&draws==2);snd.s_soundMute=0;++groups;
 operation_world(C1NO_LOOP);assert(invoke_operation(C1NO_LOOP,0)==C1NO_SELECTED&&!voice_count()&&draws==2);++groups;
 voice_world(1);serial=snvSerial;assert(invoke_operation(C1NO_EVENT,0)==C1NO_SELECTED&&snvSerial>serial);S_Cod1NativeVoiceClear();serial=snvSerial;assert(invoke_operation(C1NO_EVENT,0)==C1NO_SELECTED&&snvSerial>serial&&voice_count()==1);++groups;
 voice_world(1);serial=snvSerial;snvSerial=UINT64_MAX;assert(invoke_operation(C1NO_EVENT,0)==C1NO_SELECTED&&!voice_count()&&draws==2);snvSerial=serial;++groups;
 S_Cod1NativeAliasClear();assert(!bindingAllocations&&groups==16&&!voice_count());printf("FINITE_VOICE groups=%d passed bytes=%u backend=not_attached\n",groups,(unsigned)sizeof(snvRows));return 0;
}
