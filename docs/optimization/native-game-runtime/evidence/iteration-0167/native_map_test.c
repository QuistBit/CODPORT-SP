/* Actual CNO→map/EAL readiness→native voice and complete outer sound adapter.
 * GAME/world/VFS/DMA and legacy panning/stream leaves remain authored. */
static int map_read(const char*,void**),map_free(void*);
static void map_outer_reentry(void);
#include "handoff_prior.inc"
static char mapCvar[64]="training";
static char alLabMap[MAX_QPATH];
#include "map_prepare.inc"
int listener_number;
channel_t s_channels[MAX_CHANNELS];
streamingSound_t streamingSounds[MAX_STREAMING_SOUNDS];
portable_samplepair_t s_rawsamples[MAX_STREAMING_SOUNDS][MAX_RAW_SAMPLES],s_rawVolume[MAX_STREAMING_SOUNDS];
int s_rawend[MAX_STREAMING_SOUNDS];
static int alLabRawChannels[MAX_STREAMING_SOUNDS],mapReads,mapFrees,mapIoMode=1,mapReadFault,mapFreeFault,mapEalCallbacks;
static void*mapOwned;
static cvar_t mapEffects;
static cvar_t*alLabEffects=&mapEffects;
extern int MapDefaultEal(void**);
extern void MapEalFault(void);
char*Cvar_VariableString(const char*name){assert(!strcmp(name,"mapname"));return mapCvar;}
void*Hunk_AllocateTempMemory(int n){return malloc((size_t)n);}
void Hunk_FreeTempMemory(void*p){free(p);}
#include "legacy_pcm.inc"
#define SCV_Reserved(i) 0
#define SCL_Reserved(i) 0
#define SCV_Origin(a) listener_origin
#include "outer_render.inc"
static void map_outer_reentry(void){long long rendered=HandoffRendered();sentinel((int*)paintbuffer,64);S_AL_RenderBlock(paintbuffer,32);untouched((int*)paintbuffer,64);assert(HandoffRendered()==rendered&&alMapBusy);}
static int map_read(const char*path,void**out){int n=0,mode=mapReadFault;assert(!strcmp(path,"eagle/training.eal")&&!mapOwned);mapReads++;mapReadFault=0;*out=NULL;
 if(mapIoMode==1)n=MapDefaultEal(out);
 if(mapIoMode==2){n=16;*out=malloc(n);assert(*out);memcpy(*out,"RIFFxxxxeal xxxx",n);}
 mapOwned=*out;
 if(mode==1)cl.serverId++;
 if(mode==2){assert(alMapAbort&&alMapData==mapOwned);VM_Cod1InvocationAbort();assert(!alMapData&&!alMapAbort&&!alMapBusy&&!mapOwned);}
 if(mode==3)S_Cod1NativeVoiceClear();
 if(mode==4){ALab_Shutdown();assert(ALab_Init(22050,0,NULL));}
 if(mode==5)assert(invoke_operation(C1NO_EVENT,0)==C1NO_SELECTED);
 if(mode==6)map_outer_reentry();
 if(mode==7){com_errorEntered=1;S_AL_MapReset();com_errorEntered=0;assert(!mapOwned&&!alMapData&&!alMapBusy&&!alMapAbort);}
 return n?n:-1;
}
static int map_free(void*p){if(!mapOwned||p!=mapOwned)return 0;mapOwned=NULL;mapFrees++;free(p);if(mapFreeFault){mapFreeFault=0;cl.serverId++;}return 1;}
void MapEalReentry(void){mapEalCallbacks++;S_Cod1NativeVoiceClear();}
static void map_world(int loop){S_Cod1NativeAliasClear();ALab_Shutdown();assert(ALab_Init(22050,0,NULL));S_AL_MapReset();strcpy(mapCvar,"training");mapOwned=NULL;mapReads=mapFrees=mapReadFault=mapFreeFault=mapEalCallbacks=0;mapIoMode=1;nativeLong=1;nativeFreshCalls=0;handoffAfterMode=basePaintFault=frameFault=frameReads=callbackCalls=0;operation_world(loop?C1NO_LOOP:C1NO_EVENT);S_Cod1LoadedClear(1);table=baseTable;s_volume->value=1;s_mute->integer=0;snd.volCurrent=1;mapEffects.integer=1;memset(s_channels,0,sizeof(s_channels));memset(streamingSounds,0,sizeof(streamingSounds));snd.numLoopSounds=0;}
static void map_start(int loop){assert(invoke_operation(loop?C1NO_LOOP:C1NO_EVENT,0)==C1NO_SELECTED&&voice_count()==1&&alMapValid&&alMapKnown&&mapReads==1&&mapFrees==1&&!mapOwned&&!alMapData&&!alMapAbort&&!vmInvocationAbort.cookie);currentOwner=snvRows[0].owner;idle();}
static void foreign_cleanup(void*p){(void)p;assert(0);}
int main(void){int groups=0,i,draw,n;uint64_t serial,foreign;unsigned source;int output[512];
 assert(!HandoffMain());
 map_world(0);map_start(0);serial=snvRows[0].serial;source=NativeLoopSource(0);draw=draws;sentinel(output,128);S_AL_RenderBlock((portable_samplepair_t*)output,64);assert(changed(output,128)&&voice_count()==1&&snvRows[0].serial==serial&&NativeLoopSource(0)==source&&ALab_NativePlaying(0,serial,snvRows[0].fresh.resource)&&mapReads==1&&draws==draw);++groups;
 map_world(1);map_start(1);source=NativeLoopSource(0);draw=nativeFreshCalls;for(i=0;i<5;i++)S_AL_RenderBlock((portable_samplepair_t*)output,64);assert(voice_count()==1&&NativeLoopSource(0)==source&&nativeFreshCalls==draw&&mapReads==1);next_clear(50);set_loop(0);assert(CG_Cod1NativeSoundLoop(cg_entities+MAX_CLIENTS)==1);idle();S_AL_RenderBlock((portable_samplepair_t*)output,16);assert(voice_count()==1);next_clear(50);assert(!voice_count());idle();++groups;
 map_world(1);map_start(1);currentVM=cgvm;VM_Cod1InvocationEnter(cgvm,arguments);assert(invoke_operation(C1NO_EVENT,0)==C1NO_SELECTED&&voice_count()==2&&mapReads==1);idle();S_AL_RenderBlock((portable_samplepair_t*)output,16);assert(voice_count()==2&&mapReads==1);++groups;
 map_world(0);mapCvar[0]=0;for(i=0;i<SND_CHUNK_SIZE;i++)pcm[1].sndChunk[i]=(short)(6000+i%17*200);s_knownSfx[1].soundData=pcm+1;s_knownSfx[1].soundLength=SND_CHUNK_SIZE;s_channels[0].thesfx=s_knownSfx+1;s_channels[0].startSample=1;s_channels[0].leftvol=s_channels[0].rightvol=128;sentinel(output,512);S_AL_RenderBlock((portable_samplepair_t*)output,256);assert(alMapValid&&!alMapKnown&&!mapReads&&changed(output,512)&&!ALab_NeedsVoice(0,s_knownSfx+1,1));S_AL_RenderBlock((portable_samplepair_t*)output,16);assert(!mapReads&&!ALab_NeedsVoice(0,s_knownSfx+1,1));map_world(0);S_AL_RenderBlock((portable_samplepair_t*)output,16);assert(alMapValid&&!alMapKnown&&mapReads==1);map_start(0);source=NativeLoopSource(0);S_AL_RenderBlock((portable_samplepair_t*)output,16);assert(NativeLoopSource(0)==source&&voice_count()==1&&mapReads==1);++groups;
 map_world(0);map_start(0);n=mapReads;operation_world(C1NO_EVENT);S_Cod1LoadedClear(1);table=baseTable;assert(invoke_operation(C1NO_EVENT,0)==C1NO_SELECTED&&voice_count()==1&&mapReads==n+1);currentOwner=snvRows[0].owner;idle();S_AL_RenderBlock((portable_samplepair_t*)output,16);assert(voice_count()==1);++groups;
 map_world(0);map_start(0);n=mapReads;ALab_Shutdown();assert(ALab_Init(22050,0,NULL));currentVM=cgvm;VM_Cod1InvocationEnter(cgvm,arguments);assert(invoke_operation(C1NO_EVENT,0)==C1NO_SELECTED&&voice_count()==1&&mapReads==n+1);idle();S_AL_RenderBlock((portable_samplepair_t*)output,16);assert(voice_count()==1);++groups;
 map_world(0);ALab_Shutdown();assert(invoke_operation(C1NO_EVENT,0)==C1NO_SELECTED&&voice_count()==1&&snvRows[0].backend==SNV_BASE&&!mapReads);currentOwner=snvRows[0].owner;idle();zero(output,32);assert(S_Cod1NativeVoiceBaseOutput(output,16)&&changed(output,32));++groups;
 map_world(0);strcpy(mapCvar,"burnville");draw=draws;assert(invoke_operation(C1NO_EVENT,0)==C1NO_SELECTED&&!voice_count()&&!mapReads&&draws==draw);++groups;
 map_world(0);mapIoMode=2;draw=draws;assert(invoke_operation(C1NO_EVENT,0)==C1NO_SELECTED&&!voice_count()&&!alMapValid&&!mapOwned&&!alMapAbort&&!ALab_Active()&&draws==draw);currentOwner=(c1neReceipt_t){0};idle();zero(output,32);assert(S_Cod1NativeVoiceBaseOutput(output,16)&&!voice_count());++groups;
 for(i=1;i<=4;i++){if(i==2)continue;map_world(0);mapReadFault=i;draw=draws;n=invoke_operation(C1NO_EVENT,0);assert(n==(i==1?0:C1NO_SELECTED)&&!voice_count()&&!alMapValid&&!alMapBusy&&!mapOwned&&!alMapAbort&&mapFrees==1&&draws==draw);}++groups;
 map_world(0);mapReadFault=2;assert(!invoke_operation(C1NO_EVENT,0)&&!voice_count()&&!mapOwned&&!alMapData&&!alMapAbort&&!alMapBusy&&!vmInvocationAbort.cookie&&mapFrees==1);map_world(0);mapReadFault=7;sentinel(output,32);S_AL_RenderBlock((portable_samplepair_t*)output,16);untouched(output,32);assert(!alMapValid&&!mapOwned&&!alMapBusy&&mapFrees==1);assert(invoke_operation(C1NO_EVENT,0)==C1NO_SELECTED&&voice_count()==1&&mapReads==2&&mapFrees==2);++groups;
 map_world(0);mapReadFault=5;draw=draws;assert(!invoke_operation(C1NO_EVENT,0)&&!voice_count()&&mapReads==1&&draws==draw&&nativeFreshCalls==0&&snaRows[2]->choice_serial==2&&!mapOwned&&!alMapBusy&&!alMapValid);++groups;
 map_world(0);mapReadFault=6;map_start(0);S_AL_RenderBlock((portable_samplepair_t*)output,16);assert(voice_count()==1&&mapReads==1);++groups;
 map_world(0);mapFreeFault=1;assert(!invoke_operation(C1NO_EVENT,0)&&!voice_count()&&!alMapValid&&!mapOwned&&!alMapBusy&&!alMapAbort&&mapFrees==1);++groups;
 map_world(0);mapIoMode=0;MapEalFault();draw=draws;assert(invoke_operation(C1NO_EVENT,0)==C1NO_SELECTED&&!voice_count()&&!alMapValid&&mapEalCallbacks==1&&draws==draw&&!mapOwned&&!alMapBusy&&!alMapAbort);++groups;
 map_world(0);foreign=VM_Cod1InvocationArmAbort(foreign_cleanup,NULL);assert(foreign&&invoke_operation(C1NO_EVENT,0)==C1NO_SELECTED&&!voice_count()&&!mapReads&&vmInvocationAbort.cookie==foreign&&!alMapAbort&&!alMapBusy);assert(VM_Cod1InvocationClearAbort(foreign));map_start(0);++groups;
 S_Cod1NativeAliasClear();ALab_Shutdown();S_AL_MapReset();assert(groups==16&&!bindingAllocations&&!mapOwned&&!alMapData&&!alMapAbort&&!alMapBusy);printf("NATIVE_MAP groups=%d passed; actual CNO/map-EAL/bootstrap/outer sound output/first event/loop/VM file abort, authored GAME/VFS/DMA leaves\n",groups);return 0;
}
