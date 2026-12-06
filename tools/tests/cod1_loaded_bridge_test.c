#define COD1_LOADED_BRIDGE_TEST
#include "cod1_loaded_owner_test.c"
extern void Bridge_Fault(int mode);
extern unsigned Bridge_Source(int slot);
extern double Bridge_Cursor(int slot);
static SLDLoop callbackRequest;
static int callbackCount,callbackMode;
channel_t s_channels[MAX_CHANNELS];
streamingSound_t streamingSounds[MAX_STREAMING_SOUNDS];
int s_rawend[MAX_STREAMING_SOUNDS];
portable_samplepair_t s_rawsamples[MAX_STREAMING_SOUNDS][MAX_RAW_SAMPLES],s_rawVolume[MAX_STREAMING_SOUNDS];
static int listener_number,alLabRawChannels[MAX_STREAMING_SOUNDS];
static vec3_t listener_axis[3]={{1,0,0},{0,1,0},{0,0,1}};
static cvar_t testEffects;static cvar_t *alLabEffects=&testEffects;
static char alLabMap[MAX_QPATH],testMap[]="bridge";
typedef struct {int unused;} BridgeVoice;
static BridgeVoice scvTracks[MAX_STREAMING_SOUNDS];
static int SCV_Reserved(int i){(void)i;return 0;}
static int SCL_Reserved(int i){(void)i;return 0;}
static const float *SCV_Origin(const BridgeVoice*v){(void)v;assert(0);return listener_origin;}
char *Cvar_VariableString(const char *name){assert(!strcmp(name,"mapname"));return testMap;}
int FS_ReadFile(const char *path,void **out){assert(!strcmp(path,"eagle/bridge.eal"));*out=NULL;return 0;}
void FS_FreeFile(void *p){(void)p;assert(0);}
void *Hunk_AllocateTempMemory(int bytes){(void)bytes;assert(0);return NULL;}
void Hunk_FreeTempMemory(void *p){(void)p;assert(0);}
#include "loaded_bridge_adapter.inc"
void Bridge_Reentry(int mode){
    int before=draws;++callbackCount;callbackMode=mode;
    if(mode==6){assert(sldBusy);++epoch;return;}
    assert(sldBusy && sldPendingPin.active && S_Cod1LoadedUsesSfx(sldPendingPin.sfx));
    assert(!S_Cod1LoadedInvalidate(sldPendingPin.sfx));
    assert(!S_Cod1LoadedLoop(&callbackRequest) && draws==before && !S_Cod1LoadedReset(&scene));
    if(mode==1 || mode==2){S_Cod1LoadedClear(1);assert(S_Cod1LoadedUsesSfx(sldPendingPin.sfx));}
    else if(mode==3)S_Cod1LoadedClear(0);
}
static void fresh(void){S_Cod1LoadedClear(1);ALab_Shutdown();base();assert(ALab_Init(22050,0,NULL)&&ALab_LoadedReady(22050));callbackCount=0;}
static void render(int clock,int n){float forward[3]={1,0,0},up[3]={0,0,1};memset(paintbuffer,0,sizeof(paintbuffer));
    S_Cod1LoadedMix(clock,n);ALab_Listener(listener_origin,forward,up,0);assert(S_Cod1LoadedALRender(clock));ALab_Render((int*)paintbuffer,n);s_paintedtime=clock+n;
}
int Bridge_Run(void){SLDLoop a,b;SLDLane saved;unsigned source;uint64_t cookie;int before,i;
    /* Entire production S_AL_RenderBlock, including EAL clear AFTER intake
     * and actual per-block software fallback/AL clock advancement. */
    fresh();alLabMap[0]=0;a=request(12,1);a.range.pitch_min=a.range.pitch_max=1;assert(S_Cod1LoadedLoop(&a)==1);cookie=sldLanes[0].playback;
    memset(paintbuffer,0,sizeof(paintbuffer));S_Cod1LoadedMix(100,16);S_AL_RenderBlock(paintbuffer,16);s_paintedtime=116;
    assert(sldLanes[0].playback==cookie&&draws==2&&fabs(Bridge_Cursor(0)-1)<.001);++groups;
    {portable_samplepair_t control[16];ALab_Clear(1,1);Bridge_Fault(4);memset(paintbuffer,0,sizeof(paintbuffer));S_Cod1LoadedMix(116,16);memcpy(control,paintbuffer,sizeof(control));
     S_AL_RenderBlock(paintbuffer,16);s_paintedtime=132;assert(!memcmp(control,paintbuffer,sizeof(control))&&ALab_Active()&&lanes()==1&&draws==2);}
    memset(paintbuffer,0,sizeof(paintbuffer));S_Cod1LoadedMix(132,8);S_AL_RenderBlock(paintbuffer,8);s_paintedtime=140;
    assert(draws==2&&fabs(Bridge_Cursor(0))<.001);++groups;
    fresh();a=request(12,1);a.range.pitch_min=a.range.pitch_max=1;assert(S_Cod1LoadedLoop(&a)==1 && draws==2);
    cookie=sldLanes[0].playback;source=Bridge_Source(0);assert(source&&ALab_LoadedPlaying(0,cookie,a.key.resource));++groups;
    render(100,32);assert(fabs(Bridge_Cursor(0)-2)<.001);for(i=0;i<64;i++)if(((int*)paintbuffer)[i])break;assert(i<64);++groups;
    a.frame=2;a.origin[0]=23;assert(S_Cod1LoadedLoop(&a)==1 && draws==2 && sldLanes[0].playback==cookie && Bridge_Source(0)==source && fabs(Bridge_Cursor(0)-2)<.001);++groups;
    /* This is the real EAL/map clear boundary, after logical intake. */
    ALab_Clear(1,1);assert(!ALab_LoadedPlaying(0,cookie,a.key.resource));render(132,8);
    assert(sldLanes[0].playback==cookie&&draws==2&&fabs(Bridge_Cursor(0))<.001);++groups;
    saved=sldLanes[0];b=a;b.sequence++;b.key.alias_generation++;b.key.handle=2;b.key.resource=S_Cod1LoadedResource(2);
    callbackRequest=b;before=draws;Bridge_Fault(4);assert(!S_Cod1LoadedLoop(&b));
    assert(draws==before+2 && !memcmp(&saved,sldLanes,sizeof(saved)) && !sldPendingPin.active && ALab_LoadedPlaying(0,cookie,a.key.resource));++groups;
    /* Clear while a C++ LOCAL prepare exists. Backend may return a pending
     * handle, but C operation revocation must still abort it before publish. */
    Bridge_Fault(1);assert(!S_Cod1LoadedLoop(&b)&&callbackCount==1&&callbackMode==1&&!lanes()&&!sldPendingPin.active&&!S_Cod1LoadedUsesSfx(NULL));++groups;
    fresh();a=request(12,1);callbackRequest=a;Bridge_Fault(2);
    assert(!S_Cod1LoadedLoop(&a)&&callbackCount==1&&!lanes()&&!sldPendingPin.active&&!S_Cod1LoadedUsesSfx(NULL));++groups;
    fresh();a=request(12,1);assert(S_Cod1LoadedLoop(&a)==1);saved=sldLanes[0];b=a;b.frame=2;
    callbackRequest=b;Bridge_Fault(3);assert(!S_Cod1LoadedLoop(&b)&&callbackCount==1&&!lanes()&&!sldPendingPin.active);++groups;
    /* A failed physical restore keeps base PCM available; no RNG is drawn. */
    fresh();a=request(12,1);a.range.pitch_min=a.range.pitch_max=1;assert(S_Cod1LoadedLoop(&a)==1);ALab_Clear(1,1);Bridge_Fault(4);
    memset(paintbuffer,0,sizeof(paintbuffer));S_Cod1LoadedMix(100,16);before=draws;
    assert(!S_Cod1LoadedALRender(100)&&draws==before&&lanes()==1&&paintbuffer[0].left!=0);
    ALab_Skip(16);s_paintedtime=116;memset(paintbuffer,0,sizeof(paintbuffer));S_Cod1LoadedMix(116,16);
    assert(S_Cod1LoadedALRender(116)&&draws==before&&fabs(Bridge_Cursor(0)-1)<.001);ALab_Render((int*)paintbuffer,16);s_paintedtime=132;++groups;
    cookie=sldLanes[0].playback;a.frame=2;assert(S_Cod1LoadedLoop(&a)==1);assert(S_Cod1LoadedStop(&scene,&a.key,a.sequence)&&!ALab_LoadedPlaying(0,cookie,a.key.resource));++groups;
    fresh();a=request(12,1);assert(S_Cod1LoadedLoop(&a)==1);cookie=sldLanes[0].playback;
    b=a;b.sequence++;b.key.generation++;assert(S_Cod1LoadedLoop(&b)==1&&sldLanes[0].playback!=cookie);
    assert(!S_Cod1LoadedStop(&scene,&a.key,a.sequence)&&ALab_LoadedPlaying(0,sldLanes[0].playback,b.key.resource));++groups;
    assert(S_Cod1LoadedEndFrame(&scene,1)&&S_Cod1LoadedEndFrame(&scene,2)&&!lanes());++groups;
    fresh();a=request(12,1);assert(S_Cod1LoadedLoop(&a)==1);Bridge_Fault(6);
    assert(!S_Cod1LoadedStop(&scene,&a.key,a.sequence)&&callbackCount==1&&!lanes());++groups;
    fresh();a=request(12,1);assert(S_Cod1LoadedLoop(&a)==1);Bridge_Fault(6);
    assert(!S_Cod1LoadedEndFrame(&scene,2)&&callbackCount==1&&!lanes()&&!sldEndedFrame);++groups;
    fresh();a=request(12,1);assert(S_Cod1LoadedLoop(&a)==1);Bridge_Fault(5);
    b=a;b.sequence++;b.key.alias_generation++;callbackRequest=b;assert(!S_Cod1LoadedLoop(&b)&&lanes()==1&&!ALab_Active());
    memset(paintbuffer,0,sizeof(paintbuffer));S_Cod1LoadedMix(100,16);assert(paintbuffer[0].left!=0&&lanes()==1);++groups;
    S_Cod1LoadedClear(1);ALab_Shutdown();assert(!sldPendingPin.active&&!S_Cod1LoadedUsesSfx(NULL));
    printf("PASS %d actual C owner/OpenAL bridge groups; retained PCM/phase/pins/foreign revocation\n",groups);return 0;
}
