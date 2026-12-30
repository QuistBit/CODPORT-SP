/* Actual CNO/current CL owner/native rows and real PCM kernels. Outer GAME,
 * VFS/PCM loader/platform timer and retained panning leaf remain authored. */
static int basePaintFault;
#include "loop_prior.inc"
int S_Cod1NativePaint(int*p,const sfx_t*s,int n,double*c,double step,int loop,int l,int r){
 int ok=NativeActualPaint(p,s,n,c,step,loop,l,r),mode=basePaintFault;basePaintFault=0;
 if(mode==1)frameFault=2;
 if(mode==2){assert(snvBusy&&snvPending.active);S_Cod1NativeVoiceClear();assert(S_Cod1NativeVoiceUses(snvPending.sfx)&&!S_Cod1LoadedInvalidate(snvPending.sfx));}
 if(mode==3){vmInvocation_t empty={0};int args[2]={12345,0};uint64_t id=VM_Cod1InvocationEnter(cgvm,args);VM_Cod1InvocationLeave(&empty,id);}
 if(mode==4)assert(ALab_Init(22050,0,NULL));
 return ok;
}
static const char baseTable[]="name,file,channel,loop,type,vol_min,vol_max,pitch_min,pitch_max\nloop,a.wav,weapon,looping,loaded,1,1,.5,.5\nshot,b.wav,weapon,nonlooping,loaded,1,1,.5,.5\n";
static void base_world(int loop){
 ALab_Shutdown();basePaintFault=frameFault=frameReads=callbackCalls=0;nativeLong=1;operation_world(loop?C1NO_LOOP:C1NO_EVENT);S_Cod1LoadedClear(1);table=baseTable;
 s_volume->value=1;s_mute->integer=0;snd.volCurrent=1;
 assert(invoke_operation(loop?C1NO_LOOP:C1NO_EVENT,0)==C1NO_SELECTED&&voice_count()==1&&snvRows[0].backend==SNV_BASE&&snvRows[0].cursor==0&&!snvPendingPCM&&!snvAbortCookie&&!ALab_Active());currentOwner=snvRows[0].owner;idle();
}
static void zero(int*p,int n){memset(p,0,(size_t)n*sizeof(*p));}
static void untouched(const int*p,int n){int i;for(i=0;i<n;i++)assert(p[i]==0x123456);}
int main(void){int groups=0,i,n,draw;int output[512],whole[512],split[512];SNVRow old;double cursor;C1NFMath math;
 assert(!LoopMain());
 base_world(0);draw=draws;for(i=0;i<20;i++)output[i]=1000;
 assert(S_Cod1NativeVoiceBaseOutput(output,10)&&snvRows[0].cursor==5&&draws==draw&&frameReads>=4);
 for(i=0;i<10;i++)assert(output[2*i]==1000+(6000+i*100)*102&&output[2*i+1]==output[2*i]);++groups;
 base_world(0);zero(whole,22);assert(S_Cod1NativeVoiceBaseOutput(whole,11));cursor=snvRows[0].cursor;
 base_world(0);zero(split,22);assert(S_Cod1NativeVoiceBaseOutput(split,1)&&S_Cod1NativeVoiceBaseOutput(split+2,3)&&S_Cod1NativeVoiceBaseOutput(split+8,7)&&!memcmp(whole,split,22*sizeof(int))&&snvRows[0].cursor==cursor);++groups;
 base_world(0);zero(output,32);assert(S_Cod1NativeVoiceBaseOutput(output,3));cursor=snvRows[0].cursor;draw=draws;freshScale.value=.5f;freshTick+=50;assert(S_Cod1NativeClockFrame());
 assert(C1NF_Derive(&snvRows[0].fresh.source,1,0,.5f,snvRows[0].fresh.pitch,freshTick,0,0,&math));assert(S_Cod1NativeVoiceBaseOutput(output,4)&&snvRows[0].cursor==cursor+4*(double)math.rate/22050&&draws==draw);++groups;
 base_world(1);zero(output,32);assert(S_Cod1NativeVoiceBaseOutput(output,3));cursor=snvRows[0].cursor;freshPause.integer=1;next_clear(100);idle();sentinel(output,32);assert(S_Cod1NativeVoiceBaseOutput(output,16)&&snvRows[0].cursor==cursor);untouched(output,32);
 freshPause.integer=0;freshTick+=50;assert(S_Cod1NativeClockFrame()&&S_Cod1NativeVoiceBaseOutput(output,3)&&snvRows[0].cursor==cursor+1.5);++groups;
 base_world(0);old=snvRows[0];snvRows[0].cursor=old.length-.5;zero(output,8);assert(S_Cod1NativeVoiceBaseOutput(output,4)&&snvRows[0].cursor==old.length&&output[0]==6600*102&&output[1]==output[0]);for(i=2;i<8;i++)assert(!output[i]);
 assert(S_Cod1NativeVoiceBaseOutput(output,4)&&!voice_count()&&!S_Cod1NativeVoiceUses(old.sfx));++groups;
 base_world(1);snvRows[0].cursor=snvRows[0].length-.5;zero(output,4);assert(S_Cod1NativeVoiceBaseOutput(output,2)&&snvRows[0].cursor==.5&&output[0]==6300*102&&output[2]==6000*102);++groups;
 base_world(1);next_clear(50);set_loop(0);assert(CG_Cod1NativeSoundLoop(cg_entities+MAX_CLIENTS)==1&&voice_count()==1);idle();zero(output,8);assert(S_Cod1NativeVoiceBaseOutput(output,4)&&voice_count()==1);next_clear(50);assert(!voice_count());idle();++groups;
 base_world(1);zero(output,8);assert(S_Cod1NativeVoiceBaseOutput(output,3));old=snvRows[0];draw=nativeFreshCalls;next_clear(50);assert(invoke_operation(C1NO_LOOP,0)==C1NO_SELECTED&&nativeFreshCalls==draw&&snvRows[0].serial==old.serial&&snvRows[0].cursor==old.cursor&&snvRows[0].fresh.pitch==old.fresh.pitch&&snvRows[0].handle==old.handle);idle();++groups;
 base_world(0);currentVM=cgvm;VM_Cod1InvocationEnter(cgvm,arguments);for(i=1;i<32;i++)assert(invoke_operation(C1NO_EVENT,0)==C1NO_SELECTED);assert(voice_count()==32);idle();zero(output,32);assert(S_Cod1NativeVoiceBaseOutput(output,16)&&output[0]==6000*102*32);for(i=0;i<32;i++)assert(snvRows[i].cursor==8&&snvRows[i].backend==SNV_BASE);++groups;
 for(i=1;i<=3;i++){base_world(0);frameFault=i;sentinel(output,32);assert(!S_Cod1NativeVoiceBaseOutput(output,16)&&!voice_count());untouched(output,32);}++groups;
 base_world(0);basePaintFault=1;sentinel(output,32);assert(!S_Cod1NativeVoiceBaseOutput(output,16)&&!voice_count());untouched(output,32);++groups;
 base_world(0);basePaintFault=2;sentinel(output,32);assert(!S_Cod1NativeVoiceBaseOutput(output,16)&&!voice_count()&&!snvPending.active&&!snvBusy);untouched(output,32);++groups;
 base_world(0);basePaintFault=3;sentinel(output,32);assert(!S_Cod1NativeVoiceBaseOutput(output,16)&&!voice_count());untouched(output,32);++groups;
 base_world(0);basePaintFault=4;sentinel(output,32);assert(!S_Cod1NativeVoiceBaseOutput(output,16)&&!voice_count());untouched(output,32);
 pipeline_world();ALab_Shutdown();sentinel(output,32);assert(!S_Cod1NativeVoiceBaseOutput(output,16)&&!voice_count());untouched(output,32);++groups;
 base_world(1);next_clear(50);assert(invoke_operation(C1NO_EVENT,0)==C1NO_SELECTED&&voice_count()==2);idle();S_Cod1NativeVoiceLoopFrame(1);assert(voice_count()==1&&!snvRows[1].fresh.loop&&snvRows[1].backend==SNV_BASE);zero(output,32);assert(S_Cod1NativeVoiceBaseOutput(output,16)&&snvRows[1].cursor==8);++groups;
 {sfx_t s;double p=SND_CHUNK_SIZE-.5;memset(&s,0,sizeof(s));s.soundData=pcm+1;s.soundLength=SND_CHUNK_SIZE+1;pcm[1].next=NULL;zero(output,4);assert(!NativeActualPaint(output,&s,2,&p,.5,1,256,256)&&p==SND_CHUNK_SIZE-.5);}++groups;
 base_world(0);cursor=snvRows[0].cursor;zero(output,8);assert(!NativeActualPaint(output,snvRows[0].sfx,4,&cursor,NAN,0,256,256)&&cursor==0);output[0]=INT_MAX;assert(!NativeActualPaint(output,snvRows[0].sfx,4,&cursor,.5,0,256,256)&&cursor==0&&output[0]==INT_MAX);base_world(0);s_volume->value=8;zero(output,8);assert(S_Cod1NativeVoiceBaseOutput(output,4)&&output[0]==6000*102*8);++groups;
 base_world(1);{channel_t ch;memset(&ch,0,sizeof(ch));ch.leftvol=2;ch.rightvol=3;ch.cod1Pitch=1.25f;snd_vol=256;zero((int*)paintbuffer,16);S_PaintChannelFrom16Cod1Loop(&ch,snvRows[0].sfx,8,1,0);for(i=0;i<8;i++){int value=6250+i*250;assert(paintbuffer[i].left==value*2&&paintbuffer[i].right==value*3);}}
 S_Cod1NativeAliasClear();n=frameReads;sentinel(output,32);assert(S_Cod1NativeVoiceBaseOutput(output,16)&&frameReads==n);untouched(output,32);++groups;
 assert(groups==18&&!voice_count()&&!bindingAllocations&&!ALab_Active());printf("NATIVE_BASE groups=%d passed bytes=%u; actual common CNO/current owner/base PCM/fractional cursor/rate/pause/EOF/wrap/sealed output, no AL handoff\n",groups,(unsigned)sizeof(snvRows));return 0;
}
