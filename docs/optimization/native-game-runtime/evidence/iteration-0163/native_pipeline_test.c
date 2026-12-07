/* Actual CNO/choice/Fresh/native C owner/CL idle-root frame checks and actual
 * OpenAL/EAL output. GAME responses, VFS/PCM loader, timer and panning leaf are
 * authored; actual SV namespace/root dispatch is tested independently. */
#include "snd_al_lab.h"
#include "q_shared.h"
static vec3_t listener_axis[3]={{1,0,0},{0,1,0},{0,0,1}};
static int nativeLong;
#define ALab_Active Test_ALab_Active
#define ALab_LoadedReady Test_ALab_LoadedReady
#define ALab_LoadedPlaying Test_ALab_LoadedPlaying
#define ALab_LoadedStatus Test_ALab_LoadedStatus
#define ALab_LoadedPrepare Test_ALab_LoadedPrepare
#define ALab_LoadedCommit Test_ALab_LoadedCommit
#define ALab_LoadedPrepareOneShot Test_ALab_LoadedPrepareOneShot
#define ALab_LoadedUpdate Test_ALab_LoadedUpdate
#define ALab_LoadedAbort Test_ALab_LoadedAbort
#define ALab_LoadedRelease Test_ALab_LoadedRelease
#include "finite_prior.inc"
#include "cl_cod1_native_voice.inc"
static int frameFault,frameReads,callbackCalls;
static c1neReceipt_t currentOwner;
extern void NativeBridgeFault(int);
extern double NativeBridgeCursor(int);
extern void NativeBridgeLegacy(void);
int SV_Cod1NativeVoiceSource(const c1neReceipt_t*owner,const char*marker,c1nfSource_t*out){vmInvocation_t empty={0};vm_t*previous=currentVM;uint64_t id;int args[3]={C1NE_CURRENT_COMMAND,0,0};
 assert(owner&&marker&&out&&!vmCurrentInvocation.invocation);frameReads++;if(frameFault==1)return 0;
 currentVM=&bindGame;id=VM_Cod1InvocationEnter(&bindGame,args);memset(out,0,sizeof(*out));out->kind=C1NF_NATIVE;out->publication_revision=1;out->owner=currentOwner;out->owner.time=cl.snap.serverTime;out->state=cg_entities[MAX_CLIENTS].currentState;
 if(frameFault==2)out->owner.generation++;
 if(frameFault==3){vmInvocation_t parent=vmCurrentInvocation;uint64_t nested=VM_Cod1InvocationEnter(cgvm,args);VM_Cod1InvocationLeave(&parent,nested);}
 VM_Cod1InvocationLeave(&empty,id);currentVM=previous;return 1;
}
void NativeBridgeReentry(int mode){callbackCalls++;
 if(mode==1){assert(snvBusy&&snvPending.active);S_Cod1NativeVoiceClear();assert(S_Cod1NativeVoiceUses(snvPending.sfx)&&!S_Cod1LoadedInvalidate(snvPending.sfx));}
 else if(mode==4){assert(snvBusy&&S_Cod1NativeVoiceUses(NULL));S_Cod1NativeVoiceClear();}
 else if(mode==5){assert(snvBusy&&snvPendingPCM&&snvAbortCookie);VM_Cod1InvocationAbort();assert(!snvPendingPCM&&!snvAbortCookie&&!snvBusy&&!voice_count());}
 else if(mode==2){cl.snap.messageNum++;}
 else if(mode==3){vmInvocation_t empty={0};int args[2]={12345,0};uint64_t id=VM_Cod1InvocationEnter(cgvm,args);VM_Cod1InvocationLeave(&empty,id);}
}
static void idle(void){vmInvocation_t empty={0};assert(vmCurrentInvocation.invocation);VM_Cod1InvocationLeave(&empty,vmCurrentInvocation.invocation);assert(!vmCurrentInvocation.invocation);}
static void pipeline_world(void){frameFault=frameReads=callbackCalls=0;nativeLong=1;voice_world(1);assert(invoke_operation(C1NO_EVENT,0)==C1NO_SELECTED&&voice_count()==1);currentOwner=snvRows[0].owner;idle();}
static int changed(const int*p,int n){int i;for(i=0;i<n;i++)if(p[i]>512||p[i]<-512)return 1;return 0;}
static void sentinel(int*p,int n){int i;for(i=0;i<n;i++)p[i]=0x123456;}
int main(void){int groups=0,i,n;int output[512];uint64_t cookie;double cursor;SNVRow row;c1neReceipt_t stale;
 assert(ALab_Init(22050,0,NULL));assert(!RetainedFiniteMain());
 pipeline_world();cookie=snvRows[0].serial;assert(ALab_NativePlaying(0,cookie,snvRows[0].fresh.resource));sentinel(output,256);
 assert(S_Cod1NativeVoiceALOutput(output,64)&&changed(output,128)&&frameReads>=4&&voice_count()==1);++groups;
 // Owner time may progress while exact allocation identity remains live.
 cl.snap.serverTime=cl.snapshots[5].serverTime=150;assert(S_Cod1NativeVoiceALOutput(output,8)&&voice_count()==1);++groups;
 pipeline_world();row=snvRows[0];stale=row.owner;stale.generation++;S_Cod1NativeVoiceRetire(&stale);assert(voice_count()==1&&ALab_NativePlaying(0,row.serial,row.fresh.resource));
 stale=row.owner;stale.time++;S_Cod1NativeVoiceRetire(&stale);assert(!voice_count()&&ALab_NativeStatus(0,row.serial,row.fresh.resource)==ALAB_NATIVE_ABSENT);++groups;
 for(i=1;i<=3;i++){pipeline_world();frameFault=i;sentinel(output,256);assert(!S_Cod1NativeVoiceALOutput(output,64)&&!voice_count());for(n=0;n<128;n++)assert(output[n]==0x123456);++groups;}
 pipeline_world();cl.snap.numEntities=cl.snapshots[5].numEntities=0;sentinel(output,256);assert(!S_Cod1NativeVoiceALOutput(output,32)&&!voice_count());++groups;
 pipeline_world();n=draws;cursor=NativeBridgeCursor(0);freshPause.integer=1;freshTick+=10;assert(S_Cod1NativeClockFrame()&&S_Cod1NativeVoiceALOutput(output,64));
 assert(ALab_NativeStatus(0,snvRows[0].serial,snvRows[0].fresh.resource)==ALAB_NATIVE_PAUSED&&NativeBridgeCursor(0)==cursor&&draws==n);++groups;
 freshPause.integer=0;freshScale.value=.5f;freshTick+=100;assert(S_Cod1NativeClockFrame()&&S_Cod1NativeVoiceALOutput(output,64));
 assert(ALab_NativePlaying(0,snvRows[0].serial,snvRows[0].fresh.resource)&&NativeBridgeCursor(0)==cursor+32&&draws==n);++groups;
 pipeline_world();row=snvRows[0];for(i=0;i<5;i++)assert(S_Cod1NativeVoiceALOutput(output,256));assert(!voice_count()&&ALab_NativeStatus(0,row.serial,row.fresh.resource)==ALAB_NATIVE_ABSENT&&!S_Cod1NativeVoiceUses(row.sfx));++groups;
 for(i=1;i<=3;i++){pipeline_world();NativeBridgeFault(i);sentinel(output,256);assert(!S_Cod1NativeVoiceALOutput(output,32)&&callbackCalls==1&&!voice_count());for(n=0;n<64;n++)assert(output[n]==0x123456);++groups;}
 // Actual renderSamples runs first, then a callback revokes the owner. The
 // candidate block must never overwrite base PCM after that lost permission.
 pipeline_world();NativeBridgeFault(4);sentinel(output,256);assert(!S_Cod1NativeVoiceALOutput(output,32)&&callbackCalls==1&&!voice_count());for(n=0;n<64;n++)assert(output[n]==0x123456);++groups;
 pipeline_world();NativeBridgeFault(6);sentinel(output,256);assert(!S_Cod1NativeVoiceALOutput(output,32)&&callbackCalls==1&&!voice_count());for(n=0;n<64;n++)assert(output[n]==0x123456);++groups;
 // Allocation polls real EOF before ranking, even when the previous output
 // block has completed but its logical record has not yet been retired.
 pipeline_world();row=snvRows[0];for(i=0;i<4;i++)assert(S_Cod1NativeVoiceALOutput(output,256));assert(voice_count()==1&&ALab_NativeStatus(0,row.serial,row.fresh.resource)==ALAB_NATIVE_COMPLETE);
 currentVM=cgvm;VM_Cod1InvocationEnter(cgvm,arguments);assert(invoke_operation(C1NO_EVENT,0)==C1NO_SELECTED&&voice_count()==1&&snvRows[0].serial>row.serial);idle();++groups;
 pipeline_world();row=snvRows[0];S_Cod1NativeClockRetire();assert(!voice_count()&&ALab_NativeStatus(0,row.serial,row.fresh.resource)==ALAB_NATIVE_ABSENT);++groups;
 pipeline_world();assert(!S_Cod1NativeVoiceALOutput(output,PAINTBUFFER_SIZE+1));S_Cod1NativeAliasClear();assert(!bindingAllocations);
 NativeBridgeLegacy();n=frameReads;assert(S_Cod1NativeVoiceALOutput(output,64)&&changed(output,128)&&frameReads==n);++groups;
 voice_world(1);NativeBridgeFault(5);assert(!invoke_operation(C1NO_EVENT,0)&&callbackCalls==1&&!snvPendingPCM&&!snvAbortCookie&&!voice_count()&&!snvBusy&&!vmInvocationAbort.cookie);++groups;
 S_Cod1NativeAliasClear();ALab_Shutdown();voice_world(1);assert(invoke_operation(C1NO_EVENT,0)==C1NO_SELECTED&&!voice_count()&&draws==4);idle();assert(ALab_Init(22050,0,NULL)&&S_Cod1NativeVoiceALOutput(output,32)&&!voice_count());++groups;
 S_Cod1NativeAliasClear();assert(!bindingAllocations);ALab_Shutdown();
 assert(groups==20);printf("NATIVE_PIPELINE groups=%d passed; actual CNO/CL idle-frame/PCM/pause-rate/EOF/abort, authored GAME/VFS/timer/panning leaves\n",groups);return 0;
}
