#include "position_prior.inc"
extern void NativePositionAssert(int,float,float,float),NativePositionInject(int),NativePositionCopied(int);
_Static_assert(sizeof(ALabNativePosition)==24,"private ENGINE position layout");
void NativePositionCallback(int mode){if(mode==1)S_Cod1NativeVoiceRetire(&snvPending.owner);else if(mode==2)listener_origin[0]+=1;else if(mode==3)listener_axis[1][1]+=1;else assert(0);}
static void position_world(int loop){wet_world(loop,0,-100);AxisClear(listener_axis);}
int main(void){int groups=0,i,draw,output[512];unsigned source;uint64_t serial;float out[3]={123,456,789},bad[9]={0};
 assert(!WetMain());
 position_world(0);wet_start(0);NativePositionAssert(0,0,200,-200);NativeWetAssert(0,-2300,0,0);++groups;
 source=NativeLoopSource(0);draw=draws;listener_origin[0]=25;listener_origin[1]=-50;listener_origin[2]=20;S_AL_RenderBlock((portable_samplepair_t*)output,64);NativePositionAssert(0,-50,80,-175);assert(NativeLoopSource(0)==source&&draws==draw);++groups;
 position_world(0);listener_axis[0][0]=0;listener_axis[0][1]=1;listener_axis[1][0]=-1;listener_axis[1][1]=0;wet_start(0);NativePositionAssert(0,200,200,0);++groups;
 position_world(0);listener_axis[0][0]=2;listener_axis[1][1]=3;listener_axis[2][2]=4;wet_start(0);NativePositionAssert(0,0,800,-400);++groups;
 position_world(1);wet_start(1);source=NativeLoopSource(0);serial=snvRows[0].serial;draw=nativeFreshCalls;next_clear(50);wet_position(-100);assert(invoke_operation(C1NO_LOOP,0)==C1NO_SELECTED&&nativeFreshCalls==draw&&snvRows[0].serial==serial&&NativeLoopSource(0)==source);NativePositionAssert(0,0,0,-200);NativeWetAssert(0,0,0,0);idle();++groups;
 position_world(0);table="name,file,channel,loop,type,vol_min,vol_max,pitch_min,pitch_max,dist_min,dist_max\nshot,b.wav,body,nonlooping,loaded,1,1,.5,.5,100,300\n";wet_position(40000);assert(invoke_operation(C1NO_EVENT,0)==C1NO_SELECTED&&voice_count()==1);NativePositionAssert(45,0,0,0);NativeWetAssert(45,0,0,-10000);idle();++groups;
 bad[0]=NAN;assert(!C1NX_Project(listener_origin,listener_origin,bad,out)&&out[0]==123&&out[1]==456&&out[2]==789);
 position_world(0);listener_axis[0][0]=FLT_MAX;assert(invoke_operation(C1NO_EVENT,0)==C1NO_SELECTED&&!voice_count()&&ALab_Active()&&!snvPendingPCM&&!snvAbortCookie);idle();++groups;
 position_world(0);NativePositionInject(1);assert(invoke_operation(C1NO_EVENT,0)==C1NO_SELECTED&&!voice_count()&&!snvPendingPCM&&!snvAbortCookie);idle();position_world(0);wet_start(0);NativePositionInject(1);sentinel(output,512);assert(!S_Cod1NativeVoiceALOutput(output,256)&&!voice_count());untouched(output,512);++groups;
 for(i=2;i<=3;i++){position_world(0);wet_start(0);NativePositionInject(i);sentinel(output,512);assert(!S_Cod1NativeVoiceALOutput(output,256)&&!voice_count());untouched(output,512);}++groups;
 position_world(0);wet_start(0);NativePositionCopied(0);++groups;
 S_Cod1NativeAliasClear();ALab_Shutdown();S_AL_MapReset();assert(groups==10&&!bindingAllocations&&!mapOwned&&!alMapData&&!alMapAbort&&!alMapBusy);printf("NATIVE_POSITION groups=%d passed; actual original raw-axis source projection/AL relative position, world EAL independent, current listener/reentry/copy fences; no provider PCM parity\n",groups);return 0;
}
