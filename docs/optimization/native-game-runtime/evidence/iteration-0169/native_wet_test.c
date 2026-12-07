/* Real original-qualified native3D acoustic routing, not whole Miles PCM.
 * The authored EAL has a split in EAL Y (game Z), two leaves and one matrix.
 * Actual CNO/native owner/map/mixer/full EAL/OpenAL execute. */
int Cvar_VariableIntegerValue(const char*);
extern int NativeWetDataset(void**,int);
static int wetMaterial;
#include "wet_prior.inc"
extern void NativeWetAssert(int,int,int,int),NativeWetInject(int);
int Cvar_VariableIntegerValue(const char*name){assert(!strcmp(name,"s_alEffects"));return mapEffects.integer;}
void NativeWetCallback(int mode){if(mode==1)S_Cod1NativeVoiceRetire(&snvPending.owner);else if(mode==2)mapEffects.integer=0;else if(mode==3)listener_origin[2]+=1;else assert(0);}
static void wet_position(float z){spatial_position(200);cg_entities[MAX_CLIENTS].currentState.pos.trBase[2]=z;cg_entities[MAX_CLIENTS].lerpOrigin[2]=z;cl.parseEntities[9]=cg_entities[MAX_CLIENTS].currentState;bindSnapshot.entities[0]=cl.parseEntities[9];}
static void wet_world(int loop,int material,float listenerZ){map_world(loop);mapIoMode=3;wetMaterial=material;table=spatialTable;VectorClear(listener_origin);listener_origin[2]=listenerZ;wet_position(100);}
static void wet_start(int loop){assert(invoke_operation(loop?C1NO_LOOP:C1NO_EVENT,0)==C1NO_SELECTED&&voice_count()==1);currentOwner=snvRows[0].owner;idle();}
int main(void){int groups=0,i,draw,slot,output[512];unsigned source;uint64_t serial;
 assert(!SpatialMain());
 wet_world(0,0,-100);wet_start(0);NativeWetAssert(0,-2300,0,0);assert(mapReads==1&&mapFrees==1);++groups;
 wet_world(1,0,-100);wet_start(1);source=NativeLoopSource(0);serial=snvRows[0].serial;draw=nativeFreshCalls;next_clear(50);wet_position(-100);assert(invoke_operation(C1NO_LOOP,0)==C1NO_SELECTED&&nativeFreshCalls==draw&&snvRows[0].serial==serial&&NativeLoopSource(0)==source);NativeWetAssert(0,0,0,0);idle();++groups;
 wet_world(0,0,100);wet_start(0);NativeWetAssert(0,0,0,0);source=NativeLoopSource(0);draw=draws;listener_origin[2]=-100;S_AL_RenderBlock((portable_samplepair_t*)output,64);NativeWetAssert(0,-2300,0,0);assert(NativeLoopSource(0)==source&&draws==draw);++groups;
 mapEffects.integer=0;S_AL_RenderBlock((portable_samplepair_t*)output,64);NativeWetAssert(0,0,0,-10000);mapEffects.integer=1;S_AL_RenderBlock((portable_samplepair_t*)output,64);NativeWetAssert(0,-2300,0,0);assert(NativeLoopSource(0)==source&&draws==draw);++groups;
 wet_world(0,0,-100);table="name,file,channel,loop,type,vol_min,vol_max,pitch_min,pitch_max,dist_min,dist_max\nshot,b.wav,body,nonlooping,loaded,1,1,.5,.5,100,300\n";wet_position(40000);assert(invoke_operation(C1NO_EVENT,0)==C1NO_SELECTED&&voice_count()==1);slot=voice_first();assert(slot==45);NativeWetAssert(slot,0,0,-10000);idle();++groups;
 wet_world(0,1,-100);wet_start(0);NativeWetAssert(0,0,-2300,0);++groups;
 wet_world(0,0,-100);wet_position(40000);assert(invoke_operation(C1NO_EVENT,0)==C1NO_SELECTED&&!voice_count()&&!ALab_Active()&&!snvPendingPCM&&!snvAbortCookie);idle();++groups;
 wet_world(0,0,-100);NativeWetInject(1);assert(invoke_operation(C1NO_EVENT,0)==C1NO_SELECTED&&!voice_count()&&!snvPendingPCM&&!snvAbortCookie);idle();
 wet_world(1,0,-100);wet_start(1);next_clear(50);wet_position(-100);draw=nativeFreshCalls;NativeWetInject(1);assert(invoke_operation(C1NO_LOOP,0)==C1NO_SELECTED&&!voice_count()&&nativeFreshCalls==draw&&!snvPendingPCM);idle();
 wet_world(0,0,-100);wet_start(0);listener_origin[2]=100;NativeWetInject(1);sentinel(output,512);assert(!S_Cod1NativeVoiceALOutput(output,256)&&!voice_count()&&!snvPendingPCM);untouched(output,512);++groups;
 for(i=2;i<=3;i++){wet_world(0,0,-100);NativeWetInject(i);assert(invoke_operation(C1NO_EVENT,0)==C1NO_SELECTED&&!voice_count()&&!snvPendingPCM&&!snvAbortCookie);idle();wet_world(0,0,-100);wet_start(0);listener_origin[2]=100;NativeWetInject(i);sentinel(output,512);assert(!S_Cod1NativeVoiceALOutput(output,256)&&!voice_count());untouched(output,512);}++groups;
 wet_world(0,0,-100);wet_start(0);listener_origin[2]=100;NativeWetInject(4);sentinel(output,512);assert(!S_Cod1NativeVoiceALOutput(output,256)&&!voice_count()&&!ALab_Active());untouched(output,512);++groups;
 S_Cod1NativeAliasClear();ALab_Shutdown();S_AL_MapReset();assert(groups==10&&!bindingAllocations&&!mapOwned&&!alMapData&&!alMapAbort&&!alMapBusy);printf("NATIVE_WET groups=%d passed; actual native3D first/refresh/output EAL BSP/matrix/EAX readback, current listener/effects/reentry refusal; authored geometry, no Miles/final PCM parity\n",groups);return 0;
}
