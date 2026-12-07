#include "gain2d_prior.inc"
static const char gain2dTable[]="name,file,channel,loop,type,vol_min,vol_max,pitch_min,pitch_max,dist_min,dist_max\nshot,b.wav,body,nonlooping,loaded,1,1,.5,.5,100,300\n";
static void gain2d_start(int loop,const char*input){map_world(loop);table=input;VectorClear(listener_origin);spatial_position(1000000);assert(invoke_operation(loop?C1NO_LOOP:C1NO_EVENT,0)==C1NO_SELECTED&&voice_count()==1&&voice_first()==45);currentOwner=snvRows[45].owner;idle();}
int main(void){int groups=0,output[512],fresh,draw;unsigned source;uint64_t serial;float out=123,expected;
 assert(!PositionMain());
 gain2d_start(0,gain2dTable);assert(NativeSpatialGain(45)==.8f);NativePositionAssert(45,0,0,0);NativeWetAssert(45,0,0,-10000);++groups;
 source=NativeLoopSource(45);draw=draws;s_volume->value=.5f;snd.volCurrent=.25f;S_AL_RenderBlock((portable_samplepair_t*)output,64);assert(NativeSpatialGain(45)==.1f&&NativeLoopSource(45)==source&&draws==draw);++groups;
 gain2d_start(1,"name,file,channel,loop,type,vol_min,vol_max,pitch_min,pitch_max\nloop,a.wav,body,looping,loaded,.4,1,.5,.5\n");source=NativeLoopSource(45);serial=snvRows[45].serial;fresh=nativeFreshCalls;next_clear(50);assert(invoke_operation(C1NO_LOOP,0)==C1NO_SELECTED&&nativeFreshCalls==fresh&&snvRows[45].serial==serial&&NativeLoopSource(45)==source&&NativeSpatialGain(45)==(float)((double).4f*(double).8f));idle();++groups;
 gain2d_start(0,"name,file,channel,loop,type,vol_min,vol_max,pitch_min,pitch_max\nshot,b.wav,body,nonlooping,loaded,.1234567,.1234567,.5,.5\n");s_volume->value=.3f;S_AL_RenderBlock((portable_samplepair_t*)output,64);assert(C1N2_Source(snvRows[45].fresh.gain,1,.3f,0,&expected)&&NativeSpatialGain(45)==expected);++groups;
 gain2d_start(0,gain2dTable);source=NativeLoopSource(45);s_mute->integer=1;S_AL_RenderBlock((portable_samplepair_t*)output,64);assert(NativeSpatialGain(45)==0&&NativeLoopSource(45)==source&&ALab_NativePlaying(45,snvRows[45].serial,snvRows[45].fresh.resource));++groups;
 assert(!C1N2_Source(1,1,1,2,&out)&&out==123);assert(!C1N2_Source(1,-1,1,0,&out)&&out==123);gain2d_start(0,gain2dTable);s_volume->value=8;S_AL_RenderBlock((portable_samplepair_t*)output,64);assert(NativeSpatialGain(45)==4);++groups;
 S_Cod1NativeAliasClear();ALab_Shutdown();S_AL_MapReset();assert(groups==6&&!bindingAllocations&&!mapOwned&&!alMapData&&!alMapAbort&&!alMapBusy);printf("NATIVE_2D_GAIN groups=%d passed; actual loaded2D raw source gain/pan-center Fresh/refresh/output, native3D/base/ducking/provider PCM separate\n",groups);return 0;
}
