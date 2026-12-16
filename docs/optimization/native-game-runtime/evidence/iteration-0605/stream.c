/* Call the same ambient service and streaming reader as WolfSP. Memory VFS
 * models only zero seeks in PK3. The clock, peripheral APIs and unrelated
 * sound services are controlled. Source and decoded audio remain local. */
#include <stdio.h>
#include <stdlib.h>
#include <assert.h>
#include <limits.h>
#undef assert
#define assert(c) ((c)?(void)0:(fprintf(stderr,"check failed at %s line %d %s\n",__FILE__,__LINE__,#c),exit(2)))
#include <string.h>
#include "snd_local.h"
#include "client.h"
#include <cod1_mp3.h>
#include "../game/bg_cod1_ambient.h"
snd_t snd;
dma_t dma;
clientStatic_t cls;
streamingSound_t streamingSounds[MAX_STREAMING_SOUNDS];
int numStreamingSounds,s_soundtime,s_paintedtime,s_rawend[MAX_STREAMING_SOUNDS],s_rawpainted[MAX_STREAMING_SOUNDS];
portable_samplepair_t s_rawsamples[MAX_STREAMING_SOUNDS][MAX_RAW_SAMPLES],s_rawVolume[MAX_STREAMING_SOUNDS];
static int alLabRawChannels[MAX_STREAMING_SOUNDS];
static cvar_t volume,mute;
cvar_t *s_volume=&volume,*s_musicVolume=&volume,*s_debugMusic=&mute,*s_mute=&mute;
static void *crit=&snd;
static struct {int active,starting,looping;int64_t lastClock,fadeEnd;fileHandle_t file;}s_cod1Music;
typedef struct {const char *name;int length,offset,frames,rate,channels,width,tail;unsigned char *data;} Media;
static Media media[]={
#include "media.inc"
};
static Media mp3={"sound/ambient/amb_burnville_ext.mp3"},cache,custom;
static const char *names[]={
#include "tables.inc"
};
typedef struct {Media *m;int pos,started,write;} Handle;
static Handle handles[24];
static unsigned module=7;
static int depth,reads,starts,ends,opened,closed,seeks,streamed,cacheWrites,nextId,tableReads;
enum {OPEN=1,READ,SEEK,BEGIN,END,STREAM,CLOSE,LOCK,UNLOCK};
enum {RESET=1,DRIFT,SHORT};
static int watch,kind,left,triggered;
static int hook(int type){
    if(watch!=type || --left)return 0;
    watch=0;++triggered;
    if(kind==RESET)S_Cod1AmbientModuleReset();
    else if(kind==DRIFT)++s_soundtime;
    else if(kind==SHORT)return 1;
    else assert(0);
    return 0;
}
static void arm(int type,int op,int count){assert(!watch);watch=type;kind=op;left=count;triggered=0;}
static void caught(void){assert(!watch&&triggered==1);}
static unsigned char *load(const char *path,int *size){
    char file[128];FILE *f;unsigned char *p;
    const char *name=strrchr(path,'/');
    sprintf(file,"files/%s",name?name+1:path);
    f=fopen(file,"rb");assert(f);fseek(f,0,SEEK_END);*size=(int)ftell(f);rewind(f);
    p=malloc((size_t)*size+1);assert(*size>0&&p&&fread(p,1,*size,f)==(unsigned)*size);
    p[*size]=0;fclose(f);return p;
}
static int list_files(void *u,char*out,int cap){
    int i,at=0;
    for(i=0;i<6;++i){assert(at+strlen(names[i])+1<(unsigned)cap);strcpy(out+at,names[i]);at+=(int)strlen(names[i])+1;}
    return 6;
}
static int table_read(void*u,const char*path,char**out,int*n){
    assert(!strncmp(path,"soundaliases/",13));++tableReads;*out=(char*)load(path,n);return 1;
}
static void release(void *u,char *buf){free(buf);}
static Media *lookup(const char *path){
    int i;
    for(i=0;i<7;++i)if(!strcmp(path,media[i].name))return &media[i];
    if(!strcmp(path,mp3.name))return &mp3;
    if(custom.name&&!strcmp(path,custom.name))return &custom;
    if(!strncmp(path,"cod1cache/",10))return cache.data?&cache:NULL;
    return NULL;
}
static int exists(void *u,const char *path){return lookup(path)!=NULL;}
static cod1AmbientFiles aliases={NULL,list_files,table_read,release,exists};
static int acquire(Media *m,int write){
    int i;for(i=1;i<24&&handles[i].m;++i){}
    assert(i<24&&m);handles[i].m=m;handles[i].write=write;++opened;return i;
}
int FS_FOpenFileRead(const char*path,fileHandle_t*out,qboolean unique){
    Media *m=lookup(path);assert(unique==qtrue);
    if(!m){*out=0;return -1;}
    *out=acquire(m,0);hook(OPEN);return m->length;
}
int FS_Read(void*buf,int n,fileHandle_t f){
    Handle *h=handles+f;int got=n;
    assert(h->m&&!h->started&&!h->write&&n>0&&n<=8192);
    if(got>h->m->length-h->pos)got=h->m->length-h->pos;
    if(got>0)memcpy(buf,h->m->data+h->pos,got);
    h->pos+=got;++reads;
    if(hook(READ)&&got>0)--got;
    return got;
}
int FS_Seek(fileHandle_t f,long pos,int origin){
    Handle *h=handles+f;assert(h->m&&!h->started&&!pos&&origin==FS_SEEK_SET);
    h->pos=0;++seeks;return hook(SEEK)?-1:0;
}
void Sys_StreamSeek(fileHandle_t f,int pos,int origin){
#ifdef CONTROL
    Handle *h=handles+f;assert(h->m&&h->started&&pos==44&&origin==FS_SEEK_SET);
    h->pos=pos;++seeks;
#else
    assert(0);
#endif
}
void FS_FCloseFile(fileHandle_t f){
    Handle *h=handles+f;assert(h->m&&!h->started);memset(h,0,sizeof(*h));++closed;hook(CLOSE);
}
void Sys_BeginStreamedFile(fileHandle_t f,int n){
    Handle *h=handles+f;
    assert(h->m&&!h->started&&h->pos==h->m->offset&&n==0x10000);
    h->started=1;++starts;hook(BEGIN);
}
void Sys_EndStreamedFile(fileHandle_t f){
    Handle *h=handles+f;
    assert(h->m&&h->started);h->started=0;++ends;hook(END);
}
int Sys_StreamedRead(void*buf,int size,int n,fileHandle_t f){
    Handle *h=handles+f;Media *m=h->m;
    assert(m&&h->started&&size==1&&n>0&&n<=30000);
    assert(h->pos>=m->offset&&h->pos+n<=m->length-m->tail);
    memcpy(buf,m->data+h->pos,n);h->pos+=n;++streamed;
    return hook(STREAM)?n-1:n;
}
int FS_ReadFile(const char*name,void**out){
    assert(!strcmp(name,mp3.name));if(out){*out=malloc(mp3.length);assert(*out);memcpy(*out,mp3.data,mp3.length);}
    return mp3.length;
}
void FS_FreeFile(void*p){assert(p);free(p);}
unsigned Com_BlockChecksum(const void*data,int n){assert(n==mp3.length&&!memcmp(data,mp3.data,n));return 31337;}
fileHandle_t FS_FOpenFileWrite(const char*name){assert(!strncmp(name,"cod1cache/",10));return acquire(&cache,1);}
int FS_Write(const void*p,int n,fileHandle_t f){
    assert(handles[f].write&&handles[f].m==&cache&&n>44);
    ++cacheWrites;free(cache.data);cache.data=malloc(n);assert(cache.data);memcpy(cache.data,p,n);
    cache.offset=44;cache.length=n;return n;
}
int CL_Cod1AmbientAuthorityReady(void){return 1;}
unsigned CL_Cod1AmbientServerId(void){return module;}
static void enter(void*p){assert(p==crit);++depth;hook(LOCK);}
static void leave(void*p){assert(p==crit&&depth>0);--depth;hook(UNLOCK);}
static void ALab_ResetStream(int i){assert(i>0&&i<MAX_STREAMING_SOUNDS);}
static void copy_name(char*out,const char*in,int size){assert(strlen(in)<(unsigned)size);strcpy(out,in);}
#define Sys_EnterCriticalSection enter
#define Sys_LeaveCriticalSection leave
#define Com_sprintf sprintf_s
#define Q_strncpyz copy_name
#define Q_stricmp _stricmp
#include "u32.inc"
#include <snd_cod1_ambient.inc>
#define SCL_Tick(i) 0
#define SCV_Reserved(i) 0
#define S_Cod1MusicGain() 1.0f
#define S_CheckForQueuedMusic() ((void)0)
#define S_StartBackgroundTrack(...) assert(0)
#define S_SpatializeOrigin(p,v,l,r,q) do {*(l)=0;*(r)=0;assert(0);} while(0)
#define S_FindWavChunk(...) (assert(0),0)
#define FGetLittleShort(...) (assert(0),0)
#define FGetLittleLong(...) (assert(0),0)
#define Cvar_Set(...) assert(0)
#define Com_DPrintf(...) ((void)0)
#define Com_Printf(...) ((void)0)
#ifndef LittleShort
#define LittleShort(x) (x)
#endif
#ifdef CONTROL
#include "reader_control.inc"
#else
#include "reader_active.inc"
#endif
static void clean(void){
    int i;
    assert(!depth&&!s_cod1AmbientBusy&&opened==closed&&starts==ends&&!numStreamingSounds);
    assert(!s_cod1Ambient.acquired&&streamingSounds[0].file==0);
    for(i=1;i<24;++i)assert(!handles[i].m);
    for(i=0;i<MAX_STREAMING_SOUNDS;++i)assert(!streamingSounds[i].file);
}
static void reset(void){
    cod1AmbientPlayback r={0};
    r.kind=COD1_AMBIENT_RESET;r.epoch=((uint64_t)module<<32)|1;
    r.client_incarnation=s_cod1Ambient.incarnation+1;r.operation_id=++nextId;
    assert(S_Cod1ScriptAmbient(&r));clean();
}
static cod1AmbientPlayback event(const char *alias,Media *m,int ms){
    cod1AmbientPlayback r={0};
    r.epoch=s_cod1Ambient.epoch;r.client_incarnation=s_cod1Ambient.incarnation;
    r.kind=COD1_AMBIENT_PLAY;r.operation_id=++nextId;r.client_time=10;
    strcpy(r.alias,alias);r.transitionMs=ms;
    if(m){strcpy(r.plan.path,m->name);r.plan.gain=0.5f;r.plan.looping=1;}
    else{int before=tableReads;
        assert(Cod1AmbientResolve(&aliases,alias,"pathfinder",&r.plan));
        assert(tableReads==before+6&&r.plan.looping);
    }
    return r;
}
static int slot(void){int s=s_cod1Ambient.slot[s_cod1Ambient.current];assert(s>0&&SCA_Owns(s));return s;}
static int play(const char *alias,Media *m,int ms){
    cod1AmbientPlayback r=event(alias,m,ms);
    return S_Cod1ScriptAmbient(&r);
}
static void preflight(void){
    int j,n,accepted=0,frames=0,steps=0,nonzero=0;
    for(j=0;j<7;++j){
        Media *p=media+j;cod1AmbientPlayback r;
        int mainTrack=strstr(p->name,"amb_night03.wav")!=NULL,s;
        dma.speed=p->rate;reset();
        r=mainTrack?event("ambient_pathfinder_quiet",NULL,0):event("raw_wave",p,0);
        assert(!strcmp(r.plan.path,p->name)&&r.plan.gain==0.5f&&r.plan.looping);
        n=S_Cod1ScriptAmbient(&r);
#ifdef CONTROL
        assert(n==(p->tail==0));
#else
        assert(n);
#endif
        printf("asset=%d input=%d tail=%d admitted=%d natural_alias=%d\n",j,p->frames,p->tail,n,mainTrack);
        if(!n){clean();continue;}
        ++accepted;s=slot();
        assert(streamingSounds[s].info.samples==p->frames&&streamingSounds[s].samples==p->frames);
        assert(streamingSounds[s].info.rate==p->rate&&streamingSounds[s].info.channels==p->channels);
        assert(streamingSounds[s].info.width==2&&p->channels==2);
        for(n=0;n<2*p->frames+1;){
            int i,old=s_soundtime;const short *raw=(const short*)(p->data+p->offset);
            S_UpdateStreamingSounds();
            assert(s_rawend[s]>old&&s_rawend[s]-old<=MAX_RAW_SAMPLES&&SCA_Owns(s));
            assert(s_rawVolume[s].left==102&&s_rawVolume[s].right==102&&alLabRawChannels[s]==2);
            for(i=old;i<s_rawend[s];++i,++n){
                int k=(n%p->frames)*2;
                portable_samplepair_t out=s_rawsamples[s][i&(MAX_RAW_SAMPLES-1)];
                assert(out.left==raw[k]*256&&out.right==raw[k+1]*256);
                nonzero+=!!(out.left||out.right);++frames;
            }
            s_soundtime=s_rawend[s];++steps;
        }
        reset();
    }
    printf("admitted=%d total=7 stereo_pairs=%d nonzero=%d updates=%d\n",accepted,frames,nonzero,steps);
}
static void mp3_cache(void){
    int s,frames,firstWrite;
    cod1AmbientPlayback e;dma.speed=22050;reset();
    e=event("ambient_pathfinder",NULL,0);assert(!strcmp(e.plan.path,mp3.name)&&e.plan.gain==1.0f);
    assert(S_Cod1ScriptAmbient(&e));s=slot();frames=streamingSounds[s].samples;
    assert(cacheWrites==1&&cache.length>44&&frames>10000);firstWrite=cache.length;
    S_UpdateStreamingSounds();assert(s_rawend[s]>s_soundtime);reset();
    assert(play("ambient_pathfinder",NULL,0)&&cacheWrites==1&&streamingSounds[slot()].samples==frames);reset();
    cache.data[40]^=16;
    assert(play("ambient_pathfinder",NULL,0)&&cacheWrites==2&&cache.length==firstWrite&&streamingSounds[slot()].samples==frames);reset();
    printf("mp3_frames=%d bytes=%d writes=%d hit=1 repaired=1\n",frames,firstWrite,cacheWrites);
}
#ifndef CONTROL
#include "cases.inc"
#endif
int main(void){
    int i,n;
    setbuf(stdout,NULL);
    cls.state=CA_ACTIVE;snd.s_soundStarted=1;dma.speed=44100;volume.value=snd.volCurrent=1.0f;
    for(i=0;i<7;++i){media[i].data=load(media[i].name,&n);assert(n==media[i].length);}
    mp3.data=load(mp3.name,&mp3.length);
    preflight();mp3_cache();
#ifndef CONTROL
    synthetic();lifetime();callbacks();
#endif
    reset();S_Cod1AmbientModuleReset();clean();
    for(i=0;i<7;++i)free(media[i].data);
    free(mp3.data);free(cache.data);free(custom.data);
    printf("PASS opens=%d closes=%d begins=%d ends=%d reads=%d streamed=%d seeks=%d table_reads=%d\n",opened,closed,starts,ends,reads,streamed,seeks,tableReads);
    return 0;
}
