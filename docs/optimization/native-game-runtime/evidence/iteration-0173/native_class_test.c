/* Actual class setter/clock/voice and CG->CL syscall bodies; outer VM, GAME,
 * VFS, timer, PCM inputs and EAL geometry retain the authored component leaves.
 * Dynamic .shock targets/room/loops and whole-game audio remain unaccepted. */
static void class_reentry(void);
#include "class_prior.inc"
#include "cl_cod1_native_sound_class.inc"
static int classCalls;
static int class_dispatch(int operation,...){va_list ap;const c1nvRequest_t*q;assert(operation==C1NV_SYSCALL);++classCalls;va_start(ap,operation);q=va_arg(ap,const c1nvRequest_t*);va_end(ap);return CL_Cod1NativeSoundClass(q);}
#define syscall class_dispatch
#include "class_trap.inc"
#undef syscall
#include "cg_cod1_native_sound_class.inc"
static cvar_t cg_debugAnim;
static void class_printf(const char*format,...){(void)format;}
#define CG_Printf class_printf
#include "class_shock.inc"
#undef CG_Printf
_Static_assert(sizeof(c1nvRequest_t)==108,"class request ABI");
_Static_assert(offsetof(c1nvRequest_t,targets)==68,"class target alignment");
static void class_enter(void){assert(!vmCurrentInvocation.invocation);currentVM=cgvm;VM_Cod1InvocationEnter(cgvm,arguments);}
static c1nvRequest_t class_request(float target,int duration){c1nvRequest_t q;int i;memset(&q,0,sizeof(q));q.version=C1NV_VERSION;q.bytes=sizeof(q);q.duration=duration;strcpy(q.marker,CG_ConfigString(CS_SOUNDS));for(i=0;i<10;i++)q.targets[i]=target;return q;}
static int class_submit(float target,int duration){c1nvRequest_t q=class_request(target,duration);int ok;class_enter();ok=trap_Cod1NativeSoundClass(&q);idle();return ok;}
static void class_step(unsigned delta){freshTick+=delta;assert(S_Cod1NativeClockFrame());}
static int class_alive(void*p){(void)p;return 1;}
static void class_reentry(void){c1nvRequest_t q=class_request(.75f,1);assert(S_Cod1NativeClassSet(&q,class_alive,NULL));}
void NativePositionCallback(int mode){if(mode==5)class_reentry();else RetainedNativePositionCallback(mode);}
static int classMutation,classChecks;
static int class_current(void*p){c1nvRequest_t*q=p;int mode=classMutation;++classChecks;classMutation=0;if(mode==1)q->targets[0]=.75f;if(mode==2){c1nvRequest_t nested=class_request(.75f,1);assert(S_Cod1NativeClassSet(&nested,class_alive,NULL));}if(mode==3)S_Cod1NativeClockRetire();return 1;}
static void class_shock_record(const char*s){config(CS_COD1_PLAYER_SHOCK,s);cgState=cl.gameState;}
int main(void){int groups=0,i,draw,output[512],control[512];float rows[30],gain;uint64_t revision,instance,serial;unsigned source;double cursor;c1nvRequest_t q;
 assert(!Gain2DMain());
 /* The actual new CG trap and neutral builder run inside the actual VM frame. */
 gain2d_start(0,gain2dTable);classCalls=0;class_enter();assert(CG_Cod1NativeClassNeutral()&&classCalls==1);idle();for(i=0;i<10;i++)assert(snmClasses[i*3]==1&&snmClasses[i*3+1]==1&&snmClasses[i*3+2]==0);++groups;
 /* Duration-zero submits a difference; it does not immediately overwrite current. */
 assert(class_submit(.5f,0));for(i=0;i<10;i++)assert(snmClasses[i*3]==1&&snmClasses[i*3+1]==.5f&&snmClasses[i*3+2]==-.5f);class_step(1);assert(snmClasses[0]==.5f&&snmClasses[2]==-.5f);class_step(1);assert(snmClasses[0]==.5f&&snmClasses[2]==0);++groups;
 /* Real loaded2D output consumes the live class without Fresh/restarting source. */
 source=NativeLoopSource(45);serial=snvRows[45].serial;draw=nativeFreshCalls;S_AL_RenderBlock((portable_samplepair_t*)output,64);assert(NativeSpatialGain(45)==.4f&&NativeLoopSource(45)==source&&snvRows[45].serial==serial&&nativeFreshCalls==draw);++groups;
 class_enter();assert(CG_Cod1NativeClassNeutral());idle();assert(snmClasses[0]==.5f&&snmClasses[1]==1&&snmClasses[2]==.5f);class_step(1);S_AL_RenderBlock((portable_samplepair_t*)output,64);assert(snmClasses[0]==1&&NativeSpatialGain(45)==.8f&&NativeLoopSource(45)==source);++groups;
 /* Per-channel separation; original native3D gain helper receives the class. */
 position_world(0);wet_start(0);q=class_request(1,0);q.targets[snvRows[0].fresh.native_channel]=.25f;class_enter();assert(trap_Cod1NativeSoundClass(&q));idle();class_step(2);S_AL_RenderBlock((portable_samplepair_t*)output,64);assert(SNV_Gain(snvRows,0,&gain)&&NativeSpatialGain(0)==gain&&gain>0&&gain<.25f);for(i=0;i<10;i++)assert(snmClasses[i*3]==(i==(int)snvRows[0].fresh.native_channel?.25f:1));++groups;
 /* Raw audio delta is shared, advances classes during pause and ignores scale. */
 gain2d_start(1,"name,file,channel,loop,type\nloop,a.wav,body,looping,loaded\n");assert(class_submit(0,100));freshPause.integer=1;freshScale.value=.25f;cursor=NativeBridgeCursor(45);class_step(25);assert(snmClasses[0]==.75f&&sncClock.delta==25&&sncClock.paused);assert(S_Cod1NativeVoiceALOutput(output,64)&&NativeBridgeCursor(45)==cursor);++groups;
 /* Base PCM class factor is checked in the existing fixed-volume stage. */
 base_world(0);s_volume->value=.5f;zero(control,64);assert(S_Cod1NativeVoiceBaseOutput(control,32));base_world(0);assert(class_submit(.5f,0));class_step(2);zero(output,64);assert(S_Cod1NativeVoiceBaseOutput(output,32)&&!memcmp(control,output,64*sizeof(int)));++groups;
 /* Whole-vector validation cannot partially commit any malformed command. */
 gain2d_start(0,gain2dTable);q=class_request(.5f,5);memcpy(rows,snmClasses,sizeof(rows));revision=snmRevision;class_enter();q.bytes--;assert(!trap_Cod1NativeSoundClass(&q));q.bytes++;q.padding[0]=1;assert(!trap_Cod1NativeSoundClass(&q));q.padding[0]=0;q.duration=-1;assert(!trap_Cod1NativeSoundClass(&q));q.duration=5;q.targets[9]=NAN;assert(!trap_Cod1NativeSoundClass(&q));q.targets[9]=INFINITY;assert(!trap_Cod1NativeSoundClass(&q));q.targets[9]=-.1f;assert(!trap_Cod1NativeSoundClass(&q));idle();assert(snmRevision==revision&&!memcmp(rows,snmClasses,sizeof(rows)));++groups;
 q=class_request(.5f,1);class_enter();q.marker[0]='X';assert(!trap_Cod1NativeSoundClass(&q));q=class_request(.5f,1);cl.serverId++;assert(!trap_Cod1NativeSoundClass(&q));cl.serverId--;idle();assert(!CL_Cod1NativeSoundClass(&q));class_enter();currentVM=&bindGame;assert(!trap_Cod1NativeSoundClass(&q));currentVM=cgvm;idle();assert(snmRevision==revision&&!memcmp(rows,snmClasses,sizeof(rows)));++groups;
 /* ENGINE current callback seals borrowed input and nested class revision. */
 q=class_request(.25f,1);classMutation=1;classChecks=0;assert(!S_Cod1NativeClassSet(&q,class_current,&q)&&classChecks==1&&!memcmp(rows,snmClasses,sizeof(rows)));q=class_request(.25f,1);classMutation=2;assert(!S_Cod1NativeClassSet(&q,class_current,&q)&&snmClasses[0]==1&&snmClasses[1]==.75f);++groups;
 /* Audio-global classes survive alias/bank clear; clock lifetime owns reset. */
 assert(class_submit(.5f,0));class_step(2);instance=snmInstance;S_Cod1NativeAliasClear();assert(snmInstance==instance&&snmClasses[0]==.5f);S_Cod1NativeClockRetire();assert(!snmInstance&&!SNM_Gain(0,instance,&gain));assert(S_Cod1NativeClockBegin()&&snmInstance!=instance&&snmClasses[0]==1&&snmClasses[1]==1&&!snmClasses[2]);++groups;
 q=class_request(.25f,1);classMutation=3;assert(!S_Cod1NativeClassSet(&q,class_current,&q)&&!snmInstance);assert(S_Cod1NativeClockBegin());assert(!SNM_Gain(10,snmInstance,&gain));++groups;
 /* Genuine existing shock transition: no inactive-frame spam, one expiry. */
 gain2d_start(0,gain2dTable);cg.time=100;bindSnapshot.ps.clientNum=0;classCalls=0;class_shock_record("0 3 1 100 20");class_enter();CG_Cod1PlayerShock();assert(!classCalls);cg.time=119;CG_Cod1PlayerShock();assert(!classCalls);cg.time=120;CG_Cod1PlayerShock();assert(classCalls==1);CG_Cod1PlayerShock();assert(classCalls==1);idle();++groups;
 /* Clearing an active record restores neutral through the same actual trap. */
 assert(class_submit(.25f,0));class_step(2);class_shock_record("0 3 1 120 200");class_enter();CG_Cod1PlayerShock();class_shock_record("");CG_Cod1PlayerShock();assert(snmClasses[0]==.25f&&snmClasses[1]==1&&snmClasses[2]==.75f);idle();class_step(2);assert(snmClasses[0]==1);++groups;
 /* The original strict-crossing clamp can keep an extreme target finite. */
 q=class_request(FLT_MAX,1);assert(S_Cod1NativeClassSet(&q,class_alive,NULL));class_step(2);assert(SNM_Valid(snmClasses)&&snmClasses[0]==FLT_MAX);++groups;
 /* Signed raw backwards timer is not silently converted to positive time. */
 assert(S_Cod1NativeClockBegin());q=class_request(0,1);assert(S_Cod1NativeClassSet(&q,class_alive,NULL));freshTick--;assert(S_Cod1NativeClockFrame()&&snmClasses[0]==2&&sncClock.delta==UINT32_MAX);++groups;
 /* A class change during actual AL imports invalidates both first and output leases. */
 position_world(0);NativePositionInject(5);assert(invoke_operation(C1NO_EVENT,0)==C1NO_SELECTED&&!voice_count()&&!snvPendingPCM&&!snvAbortCookie);idle();++groups;
 position_world(0);wet_start(0);NativePositionInject(5);sentinel(output,512);assert(!S_Cod1NativeVoiceALOutput(output,256)&&!voice_count()&&!snvPendingPCM);untouched(output,512);++groups;
 /* Reentry after the actual PCM kernel cannot publish a stale partial paint. */
 base_world(0);basePaintFault=5;sentinel(output,512);assert(!S_Cod1NativeVoiceBaseOutput(output,256)&&!voice_count());untouched(output,512);++groups;
 S_Cod1NativeAliasClear();ALab_Shutdown();S_AL_MapReset();S_Cod1NativeClockRetire();assert(groups==19&&!bindingAllocations&&!mapOwned&&!alMapData&&!alMapAbort&&!alMapBusy);printf("NATIVE_CLASS groups=%d passed; actual typed CG neutral/shock transition, CL/ENGINE borrowed/current seals, x87 class clock and 2D/3D/base consumers; dynamic shock targets and full-game audio pending\n",groups);return 0;
}
