#include "snd_local.h"
#include "client.h"
#include "snd_cod1_alias.h"
#include "snd_cod1_loaded_owner.h"
#include <assert.h>
#include <limits.h>
#include <setjmp.h>
#include <stdio.h>
#include <stdlib.h>

#define MAX_SFX 4096
#define SOUND_RANGE_DEFAULT 1250
snd_t snd;dma_t dma;clientStatic_t cls;
sfx_t s_knownSfx[MAX_SFX];
int s_paintedtime;void *crit=(void*)1;
vec3_t listener_origin;
portable_samplepair_t paintbuffer[PAINTBUFFER_SIZE];
static int snd_vol=256,alActive,ready=1,streamMaster,draws,frees,loads,expectError;
static uint32_t server=7;static uint64_t epoch=19;
static jmp_buf errorJump;
static sndBuffer pcm[3];
static cvar_t testVolume,testMute;
cvar_t *s_volume=&testVolume,*s_mute=&testMute;
#ifndef COD1_LOADED_BRIDGE_TEST
static int ALab_Active(void){return alActive;}
int ALab_LoadedReady(int rate){(void)rate;return 0;}
int ALab_LoadedPlaying(int s,unsigned long long c,unsigned long long r){(void)s;(void)c;(void)r;return 0;}
int ALab_LoadedStatus(int s,unsigned long long c,unsigned long long r){(void)s;(void)c;(void)r;return ALAB_LOADED_ERROR;}
int ALab_LoadedPrepare(int s,unsigned long long c,unsigned long long r,const short*p,int n,int hz,const float*x,int a,int b,float g,float v,double o){(void)s;(void)c;(void)r;(void)p;(void)n;(void)hz;(void)x;(void)a;(void)b;(void)g;(void)v;(void)o;return 0;}
int ALab_LoadedCommit(int s,unsigned long long c){(void)s;(void)c;return 0;}
int ALab_LoadedPrepareOneShot(int s,unsigned long long c,unsigned long long r,const short*p,int n,int hz,const float*x,int a,int b,float g,float v,double o){return ALab_LoadedPrepare(s,c,r,p,n,hz,x,a,b,g,v,o);}
int ALab_LoadedUpdate(int s,unsigned long long c,unsigned long long r,const float*p,int a,int b,float g,float v){(void)s;(void)c;(void)r;(void)p;(void)a;(void)b;(void)g;(void)v;return 0;}
void ALab_LoadedAbort(unsigned long long c){(void)c;}
int ALab_LoadedRelease(int s,unsigned long long c){(void)s;(void)c;return 0;}
#endif
uint32_t CL_Cod1AmbientServerId(void){return server;}
int CL_Cod1AmbientAuthorityReady(void){return ready;}
static uint64_t SCV_EffectsEpoch(void){return epoch;}
static int SCV_MasterActive(void){return streamMaster;}
static int S_Cod1AliasMasterActive(void);
int Sys_Milliseconds(void){return 100;}
void QDECL Com_Printf(const char *fmt,...){(void)fmt;}
void QDECL Com_DPrintf(const char *fmt,...){(void)fmt;}
void QDECL Com_Error(int code,const char *fmt,...){(void)code;(void)fmt;assert(expectError);longjmp(errorJump,1);}
void SND_free(sndBuffer *b){assert(b==pcm+1 || b==pcm+2);++frees;}
qboolean S_LoadSound(sfx_t *s){++loads;s->soundData=pcm+1;s->soundLength=5;return qtrue;}
static int counted_rand(void){++draws;return rand();}
/* Spatialization remains the actual existing port numeric path. Only its
 * panning leaf is authored here; no native attenuation parity is claimed. */
static void S_SpatializeOrigin(vec3_t origin,int volume,int*l,int*r,float range){(void)origin;(void)range;*l=*r=volume;}
#include "loaded_owner_numeric.inc"
#include "loaded_owner_pcm.inc"
#define rand counted_rand
#include "snd_cod1_loaded_owner.inc"
#undef rand
#include "loaded_owner_cache.inc"
static int sclBusy,resetCalls;
static uint64_t sclRevision=1,sclIncarnation,sclEpoch,sclEndedFrame,sclLastSequence[1024];
static uint32_t sclServer;
static void SCL_Advance(void){++sclRevision;}
static int SCL_Clear(void){assert(!S_Cod1LoadedUsesSfx(NULL) && !sldScene.incarnation);++resetCalls;return 1;}
void Sys_EnterCriticalSection(void *lock){assert(lock==crit);}
void Sys_LeaveCriticalSection(void *lock){assert(lock==crit);}
#include "loaded_owner_lifecycle.inc"

static SLDScene scene={1,19,7};
static int groups;
static void base(void){
    int i;S_Cod1LoadedCacheReset();alActive=streamMaster=0;ready=1;server=7;epoch=19;
    snd.s_soundStarted=1;snd.s_soundMute=0;snd.s_numSfx=3;dma.speed=22050;cls.state=CA_ACTIVE;s_paintedtime=100;
    testVolume.value=1;testMute.integer=0;snd.volCurrent=1;
    memset(s_knownSfx,0,sizeof(s_knownSfx));memset(paintbuffer,0,sizeof(paintbuffer));
    for(i=1;i<3;i++){s_knownSfx[i].inMemory=1;s_knownSfx[i].soundData=pcm+i;s_knownSfx[i].soundLength=5;s_knownSfx[i].lastTimeUsed=i;S_Cod1LoadedLoaded(s_knownSfx+i);}
    for(i=0;i<5;i++){pcm[1].sndChunk[i]=(short)(1000+i*100);pcm[2].sndChunk[i]=(short)(-2000-i*100);}
    assert(S_Cod1LoadedReset(&scene));draws=frees=loads=0;
}
static SLDLoop request(unsigned entity,uint64_t seq){
    SLDLoop r;memset(&r,0,sizeof(r));r.scene=scene;r.key.entity=entity;r.key.entity_epoch=19;r.key.generation=3;
    r.key.alias_generation=11;r.key.channel=CHAN_WEAPON;r.key.handle=1;r.key.resource=S_Cod1LoadedResource(1);strcpy(r.key.alias,"test_loop");
    r.frame=1;r.sequence=seq;r.spatial=1;r.end_stamp=100;r.range.volume_min=r.range.volume_max=1;r.range.pitch_min=.5f;r.range.pitch_max=2;r.dist_max=1000;return r;
}
static int lanes(void){int i,n=0;for(i=0;i<MAX_CHANNELS;i++)n+=!!sldLanes[i].active;return n;}
#ifndef COD1_LOADED_BRIDGE_TEST
int main(void){
    SLDLoop a,b;SLDLane saved;int before,i;uint64_t token;
    {const char*names[]={"auto","menu","weapon","voice","item","body","local","music","announcer","shellshock"};
     const char*admitted[]={"auto","body","weapon","voice","item","local"};int ordinals[]={0,5,2,3,4,6};
     char csv[256];Cod1SSPlan plan;Cod1SSDiagnostic diag;
     for(i=0;i<10;i++){assert(C1SC_Index(names[i])==i && C1SC_Valid(i));assert(C1SC_Spatial(i)==(i==0 || (i>=2 && i<=4)));}
     assert(C1SC_Index("VoIcE")==3 && C1SC_Index("weapons")==-1 && C1SC_Index("")==-1 && C1SC_Index(NULL)==-1 && !C1SC_Valid(10) && !C1SC_Valid(255));
     for(i=0;i<6;i++){sprintf(csv,"name,file,channel\ntest,test.wav,%s\n",admitted[i]);memset(&plan,0,sizeof(plan));
       assert(Cod1ScriptSoundParseTable(csv,strlen(csv),"test","training",&plan,&diag)==COD1_SS_RESOURCE_READY && plan.count==1 && plan.variants[0].native_channel==(unsigned)ordinals[i]);}
     sprintf(csv,"name,file,channel\ntest,test.wav,menu\n");assert(Cod1ScriptSoundParseTable(csv,strlen(csv),"test","training",&plan,&diag)==COD1_SS_RESOURCE_HELD);
    }++groups;
    base();a=request(12,1);srand(17);assert(S_Cod1LoadedLoop(&a)==1 && draws==2 && lanes()==1);saved=sldLanes[0];++groups;
    b=a;b.native_channel=10;assert(!S_Cod1LoadedOneShot(&b)&&draws==2);b.native_channel=255;assert(!S_Cod1LoadedLoop(&b)&&draws==2);++groups;
    s_paintedtime=117;a.frame=2;a.origin[0]=23;a.range.volume_min=.5f;a.range.volume_max=1.5f;
    assert(S_Cod1LoadedLoop(&a)==1 && draws==2 && sldLanes[0].start==saved.start && sldLanes[0].channel.cod1Pitch==saved.channel.cod1Pitch);
    assert(sldLanes[0].channel.master_vol==(int)(127*(float)((double).5f*(double).8f)+.5f) && sldLanes[0].request.origin[0]==23);++groups;
    assert(S_Cod1LoadedEndFrame(&scene,2) && !S_Cod1LoadedEndFrame(&scene,2));
    assert(S_Cod1LoadedEndFrame(&scene,3) && lanes()==0 && !S_Cod1LoadedUsesSfx(NULL));
    a.frame=4;assert(S_Cod1LoadedLoop(&a)==1 && draws==4);++groups;
    assert(S_Cod1LoadedStop(&scene,&a.key,a.sequence) && !S_Cod1LoadedLoop(&a));
    ++a.sequence;assert(S_Cod1LoadedLoop(&a)==1 && draws==6);++groups;
    saved=sldLanes[0];before=draws;b=a;b.sequence++;b.key.resource++;assert(!S_Cod1LoadedLoop(&b) && !memcmp(&saved,sldLanes,sizeof(saved)) && draws==before);++groups;
    b=a;b.sequence++;b.key.generation++;b.key.handle=2;b.key.resource=S_Cod1LoadedResource(2);
    assert(S_Cod1LoadedLoop(&b)==1 && draws==before+2 && lanes()==1);
    assert(!S_Cod1LoadedStop(&scene,&a.key,a.sequence) && !S_Cod1LoadedLoop(&a));++groups;
    a=b;a.scene.incarnation++;assert(!S_Cod1LoadedLoop(&a) && !S_Cod1LoadedEndFrame(&a.scene,5) && !S_Cod1LoadedStop(&a.scene,&b.key,b.sequence));++groups;
    assert(!S_Cod1LoadedInvalidate(&s_knownSfx[2]));S_FreeOldestSound();assert(frees==1 && !s_knownSfx[1].inMemory && s_knownSfx[2].inMemory);++groups;
    expectError=1;if(!setjmp(errorJump)){S_memoryLoad(&s_knownSfx[2]);assert(0);}expectError=0;assert(loads==0);++groups;
    s_knownSfx[1].inMemory=0;expectError=1;if(!setjmp(errorJump)){S_FreeOldestSound();assert(0);}expectError=0;assert(s_knownSfx[2].soundData==pcm+2);++groups;
    assert(S_Cod1LoadedStop(&scene,&b.key,b.sequence));token=b.key.resource;assert(S_Cod1LoadedInvalidate(&s_knownSfx[2]));assert(!S_Cod1LoadedResource(2));S_Cod1LoadedLoaded(&s_knownSfx[2]);assert(S_Cod1LoadedResource(2)>token);
    b.sequence++;assert(!S_Cod1LoadedLoop(&b));++groups;
    base();a=request(12,1);a.spatial=1;a.origin[0]=1001;assert(S_Cod1LoadedLoop(&a)==2 && draws==0 && lanes()==0);
    a.origin[0]=0;assert(S_Cod1LoadedLoop(&a)==1 && draws==2);a.origin[0]=1001;a.frame=2;assert(S_Cod1LoadedLoop(&a)==1 && draws==2);++groups;
    base();a=request(12,1);a.range.pitch_min=a.range.pitch_max=1;a.mix_mode=2;a.slave_cap=.25f;assert(S_Cod1LoadedLoop(&a)==1);
    S_Cod1LoadedMix(100,5);assert(paintbuffer[0].left==1000*102);memset(paintbuffer,0,sizeof(paintbuffer));s_paintedtime=105;
    b=request(13,2);b.key.handle=2;b.key.resource=S_Cod1LoadedResource(2);b.mix_mode=1;b.range.volume_min=b.range.volume_max=0;
    assert(S_Cod1LoadedLoop(&b)==1 && S_Cod1LoadedMasterActive());assert(S_Cod1SlaveScale(listener_origin,1250,.8f,.25f)==.25f/.8f);S_Cod1LoadedMix(105,5);
    assert(paintbuffer[0].left==1000*31);++groups;
    assert(S_Cod1LoadedStop(&scene,&b.key,b.sequence) && !S_Cod1LoadedMasterActive());
    streamMaster=1;s_paintedtime=110;memset(paintbuffer,0,sizeof(paintbuffer));S_Cod1LoadedMix(110,5);assert(paintbuffer[0].left==1000*31);++groups;
    base();a=request(12,1);a.mix_mode=2;a.slave_cap=50;assert(S_Cod1LoadedLoop(&a)==1);streamMaster=1;S_Cod1LoadedMix(100,4);assert(sldLanes[0].channel.leftvol==102);++groups;
    base();a=request(12,1);assert(S_Cod1LoadedLoop(&a)==1);a.frame=4;assert(S_Cod1LoadedLoop(&a)==1);assert(!S_Cod1LoadedEndFrame(&scene,3) && lanes()==1);++groups;
    s_paintedtime=99;a.frame=5;assert(!S_Cod1LoadedLoop(&a));S_Cod1LoadedMix(99,4);assert(lanes()==0);++groups;
    base();a=request(12,1);assert(S_Cod1LoadedLoop(&a)==1);S_Cod1LoadedMix(100,4);memset(paintbuffer,0,sizeof(paintbuffer));S_Cod1LoadedMix(100,4);assert(lanes()==0);++groups;
    base();a=request(12,1);assert(S_Cod1LoadedLoop(&a)==1);S_Cod1LoadedClear(0);assert(S_Cod1LoadedLoop(&a)==1 && draws==4);++groups;
    for(i=0;i<5;i++){base();a=request(12,1);assert(S_Cod1LoadedLoop(&a)==1);if(i==0)epoch++;if(i==1)server++;if(i==2)ready=0;if(i==3)alActive=1;if(i==4)dma.speed++;
        memset(paintbuffer,0,sizeof(paintbuffer));S_Cod1LoadedMix(100,4);assert(lanes()==0 && !S_Cod1LoadedUsesSfx(NULL) && !S_Cod1LoadedMasterActive());++groups;}
    base();a=request(12,1);alActive=1;assert(!S_Cod1LoadedLoop(&a) && !draws);++groups;
    base();a=request(12,1);assert(S_Cod1LoadedLoop(&a)==1);snd.s_soundMute=1;alActive=1;assert(S_Cod1LoadedStop(&scene,&a.key,a.sequence) && !lanes());++groups;
    base();token=S_Cod1LoadedResource(1);S_memoryLoad(&s_knownSfx[1]);assert(loads==1 && S_Cod1LoadedResource(1)>token);dma.speed++;assert(!S_Cod1LoadedResource(1));++groups;
    base();a=request(12,1);assert(S_Cod1LoadedLoop(&a)==1);S_Cod1LoopModuleReset();assert(resetCalls==1 && !lanes() && !S_Cod1LoadedLoop(&a));++groups;
    base();for(i=0;i<32;i++){a=request(i,i+1);a.native_channel=2;assert(S_Cod1LoadedLoop(&a)==1);}a=request(32,33);before=draws;
    assert(!S_Cod1LoadedLoop(&a) && lanes()==32 && draws==before+2);++groups;
    a=request(0,34);a.native_channel=2;a.key.generation++;assert(S_Cod1LoadedLoop(&a)==1 && lanes()==32 && draws==before+4);++groups;
    base();a=request(12,1);a.range.pitch_min=a.range.pitch_max=1;assert(S_Cod1LoadedOneShot(&a)==1 && draws==2);
    S_Cod1LoadedMix(100,16);assert(paintbuffer[4].left!=0 && !paintbuffer[5].left && !paintbuffer[15].left);s_paintedtime=116;
    assert(S_Cod1LoadedOneShotStatus(&scene,&a.key,a.sequence)==2 && S_Cod1LoadedUsesSfx(s_knownSfx+1));++groups;
    memset(paintbuffer,0,sizeof(paintbuffer));S_Cod1LoadedMix(116,8);assert(!lanes() && !S_Cod1LoadedUsesSfx(NULL));
    a.frame=2;assert(!S_Cod1LoadedOneShot(&a) && draws==2);++groups;
    printf("PASS %d loaded owner groups; actual cache eviction/load, numeric cap and PCM kernels\n",groups);return 0;
}
#endif
