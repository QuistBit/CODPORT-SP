/* Actual native3D AL source-parameter consumer; full pipeline remains real,
 * with inherited authored GAME/world/VFS/DMA and base pan leaves explicit. */
#include "spatial_prior.inc"
extern float NativeSpatialGain(int);
static const char spatialTable[]="name,file,channel,loop,type,vol_min,vol_max,pitch_min,pitch_max,dist_min,dist_max\nloop,a.wav,weapon,looping,loaded,1,1,.5,.5,100,300\nshot,b.wav,weapon,nonlooping,loaded,1,1,.5,.5,100,300\n";
static void spatial_position(float distance){cg_entities[MAX_CLIENTS].currentState.pos.trBase[0]=distance;cg_entities[MAX_CLIENTS].lerpOrigin[0]=distance;cl.parseEntities[9]=cg_entities[MAX_CLIENTS].currentState;bindSnapshot.entities[0]=cl.parseEntities[9];}
static void spatial_start(int loop,float distance,const char*tableInput){map_world(loop);VectorClear(listener_origin);table=tableInput;spatial_position(distance);assert(invoke_operation(loop?C1NO_LOOP:C1NO_EVENT,0)==C1NO_SELECTED&&voice_count()==1);currentOwner=snvRows[voice_first()].owner;idle();}
int main(void){int groups=0,i,draw,slot;int output[512];unsigned source;SNVRow old;float a,g,expected;
 assert(!MapMain());
 {const float d[]={0,50,100,150,200,250,300,400},levels[]={.8f,.8f,.8f,.6f,.4f,.2f,0,0};for(i=0;i<8;i++){spatial_start(0,d[i],spatialTable);assert(NativeSpatialGain(0)==levels[i]&&snvRows[0].fresh.gain==.8f);}}++groups;
 spatial_start(0,200,spatialTable);source=NativeLoopSource(0);draw=draws;assert(NativeSpatialGain(0)==.4f);listener_origin[0]=100;S_AL_RenderBlock((portable_samplepair_t*)output,64);assert(NativeSpatialGain(0)==.8f&&NativeLoopSource(0)==source&&draws==draw);s_volume->value=.5f;snd.volCurrent=.5f;S_AL_RenderBlock((portable_samplepair_t*)output,64);assert(NativeSpatialGain(0)==.2f&&NativeLoopSource(0)==source&&draws==draw);++groups;
 spatial_start(1,250,"name,sequence,file,channel,loop,type,vol_min,vol_max,pitch_min,pitch_max,dist_min,dist_max\nloop,1,a.wav,weapon,looping,loaded,.1,.6,.5,.5,100,300\nloop,2,b.wav,weapon,looping,loaded,.4,.9,1.25,1.25,200,600\nloop,3,c.wav,weapon,looping,loaded,.8,1.2,2,2,50,1000\n");old=snvRows[0];source=NativeLoopSource(0);draw=nativeFreshCalls;
 next_clear(50);assert(invoke_operation(C1NO_LOOP,0)==C1NO_SELECTED&&nativeFreshCalls==draw&&snvRows[0].serial==old.serial&&snvRows[0].fresh.variant==old.fresh.variant&&NativeLoopSource(0)==source);assert(C1NP_Source(250,snaRows[1]->plan.variants[old.fresh.variant].dist_min,snaRows[1]->plan.variants[old.fresh.variant].dist_max,1,snvRows[0].fresh.gain,1,&a,&g)&&NativeSpatialGain(0)==g);idle();++groups;
 for(i=0;i<2;i++){spatial_start(0,i?100.5f:100,"name,file,channel,loop,type,vol_min,vol_max,pitch_min,pitch_max,dist_min,dist_max\nshot,b.wav,weapon,nonlooping,loaded,1,1,.5,.5,100,100\n");assert(NativeSpatialGain(0)==(i?0:.8f));}++groups;
 spatial_start(0,1000000,"name,file,channel,loop,type,vol_min,vol_max,pitch_min,pitch_max,dist_min,dist_max\nshot,b.wav,body,nonlooping,loaded,1,1,.5,.5,100,300\n");slot=voice_first();expected=(float)(int)(127*snvRows[slot].fresh.gain+.5f)/256*1.41421356f;assert(slot==45&&NativeSpatialGain(slot)==expected);++groups;
 spatial_start(0,0,spatialTable);s_volume->value=8;S_AL_RenderBlock((portable_samplepair_t*)output,64);assert(NativeSpatialGain(0)==4);++groups;
 spatial_start(0,400,spatialTable);source=NativeLoopSource(0);draw=draws;sentinel(output,512);S_AL_RenderBlock((portable_samplepair_t*)output,256);assert(voice_count()==1&&NativeLoopSource(0)==source&&ALab_NativePlaying(0,snvRows[0].serial,snvRows[0].fresh.resource)&&!changed(output,512)&&draws==draw);++groups;
 a=123;g=456;assert(!C1NP_Source(NAN,0,100,1,1,1,&a,&g)&&a==123&&g==456);assert(!C1NP_Source(0,100,0,1,1,1,&a,&g)&&a==123&&g==456);++groups;
 spatial_start(0,0,spatialTable);s_volume->value=.8f;S_AL_RenderBlock((portable_samplepair_t*)output,64);expected=.8f*.8f;assert(NativeSpatialGain(0)==expected);++groups;
 S_Cod1NativeAliasClear();ALab_Shutdown();S_AL_MapReset();assert(groups==9&&!bindingAllocations);printf("NATIVE_SPATIAL groups=%d passed; actual native3D scalar-envelope/source-gain consumption, original2D/base pan/wet/class controller/CRT distance remain separate\n",groups);return 0;
}
