/* Actual loader/resampler/lifetime code with authored FS, Hunk, sound pool
 * and callback boundaries. No new native software-bus completion claim. */
#define WIN32_LEAN_AND_MEAN
#include <windows.h>
#include "snd_local.h"
#include <assert.h>
#include <stdlib.h>
#include <stdio.h>
#include <setjmp.h>
#define CHECK(x) do{if(!(x)){fprintf(stderr,"FAIL line %d: %s\n",__LINE__,#x);exit(1);}}while(0)
static unsigned rawAllocs,rawFrees,rawLive,rawFail,cases,loaded,errors;
static void*rawPointers[16];
static void*OriginalMalloc(size_t n){void*p;unsigned i;if(rawFail){rawFail=0;return NULL;}p=malloc(n);CHECK(p);for(i=0;i<16;i++)if(!rawPointers[i]){rawPointers[i]=p;rawAllocs++;rawLive++;return p;}CHECK(0);return NULL;}
static void OriginalFree(void*p){unsigned i;if(!p)return;for(i=0;i<16;i++)if(rawPointers[i]==p){rawPointers[i]=NULL;rawFrees++;rawLive--;free(p);return;}CHECK(0);}
#define malloc OriginalMalloc
#define free OriginalFree
#include "canonical_owner_actual.inc"
#undef malloc
#undef free
static byte wave[44+16384],*files[8];static int fileSizes[8];static unsigned fileCount;
static void*temporaries[8];
static sndBuffer chunks[512];static unsigned chunkUsed,chunkFrees,allocationCalls;
static cvar_t noCompression; cvar_t*s_nocompressed=&noCompression;
dma_t dma;snd_t snd;sfx_t s_knownSfx[3];
static int action,actionStage,pinned,variant;
static jmp_buf errorJump;static int errorArmed;
static void callback(int stage);
void QDECL Com_Printf(const char*fmt,...){(void)fmt;}
void QDECL Com_DPrintf(const char*fmt,...){(void)fmt;callback(3);}
void QDECL Com_Error(int code,const char*fmt,...){(void)code;(void)fmt;errors++;S_Cod1OriginalAbort();CHECK(errorArmed);longjmp(errorJump,1);}
int Sys_Milliseconds(void){return 10000;}
short LittleShort(short x){return x;}
void*Hunk_AllocateTempMemory(int n){unsigned i;void*p=malloc((size_t)n);CHECK(p);for(i=0;i<8;i++)if(!temporaries[i]){temporaries[i]=p;return p;}CHECK(0);return NULL;}
void Hunk_FreeTempMemory(void*p){unsigned i;for(i=0;i<8;i++)if(temporaries[i]==p){temporaries[i]=NULL;free(p);return;}CHECK(0);}
int ALab_Active(void){return 0;}
int S_Cod1LoadedUsesSfx(const sfx_t*sfx){return pinned&&(!sfx||sfx==s_knownSfx+1);}
int S_Cod1LoadedInvalidate(const sfx_t*sfx){return !S_Cod1LoadedUsesSfx(sfx);}
void S_Cod1LoadedLoaded(const sfx_t*sfx){if(!sfx->defaultSound){CHECK(sfx->cod1Original&&C1PCM_Valid(&sfx->cod1Source));loaded++;}}
sndBuffer*SND_malloc(void){callback(1);CHECK(chunkUsed<512);allocationCalls++;memset(chunks+chunkUsed,0,sizeof(*chunks));return chunks+chunkUsed++;}
void SND_free(sndBuffer*p){CHECK(p>=chunks&&p<chunks+512);chunkFrees++;}
void S_AdpcmEncodeSound(sfx_t*sfx,short*data){(void)sfx;(void)data;CHECK(0);}
int FS_ReadFile(const char*name,void**out){unsigned i;int n;byte*p;(void)name;
 n=*(int*)(wave+40)+44;p=malloc((size_t)n);CHECK(p);memcpy(p,wave,(size_t)n);
 if(variant){for(i=0;i<(unsigned)(n-44)/2;i++)if(i%2){short v;memcpy(&v,p+44+i*2,2);v=(short)(v+1234);memcpy(p+44+i*2,&v,2);}}
 for(i=0;i<8;i++)if(!files[i]){files[i]=p;fileSizes[i]=n;fileCount++;*out=p;return n;}CHECK(0);return -1;
}
void FS_FreeFile(void*p){unsigned i;for(i=0;i<8;i++)if(files[i]==p){files[i]=NULL;fileCount--;memset(p,0xed,(size_t)fileSizes[i]);free(p);callback(2);return;}CHECK(0);}
#define Com_Memset(p,v,n) memset(p,v,n)
#include "canonical_wave_actual.inc"
#include "canonical_resample_actual.inc"
#include "canonical_load_actual.inc"
#include "canonical_memoryload_actual.inc"
#include "canonical_evict_actual.inc"
#include "canonical_resample_control.inc"
static DWORD WINAPI foreign_abort(void*u){(void)u;CHECK(!S_Cod1OriginalBegin(s_knownSfx+1));S_Cod1OriginalAbort();return 0;}
static void callback(int stage){int a;unsigned i;if(!action||actionStage!=stage)return;a=action;action=0;
 if(a==1){for(i=0;i<8;i++)if(files[i])memset(files[i]+44,0,(size_t)fileSizes[i]-44);}
 else if(a==2)S_Cod1OriginalAbort();
 else if(a==3){S_Cod1OriginalAbort();variant=1;S_memoryLoad(s_knownSfx+1);variant=0;}
 else if(a==4){uint64_t serial=c1OriginalOperation.serial;S_memoryLoad(s_knownSfx+2);CHECK(S_Cod1OriginalCurrent(s_knownSfx+1,serial));}
 else if(a==5){HANDLE thread=CreateThread(NULL,0,foreign_abort,NULL,0,NULL);CHECK(thread&&WaitForSingleObject(thread,10000)==WAIT_OBJECT_0);CloseHandle(thread);}
 else if(a==6)s_knownSfx[1].soundName[0]^=1;
 else if(a==7)Com_Error(ERR_DROP,"authored abandoned loader");
 else CHECK(0);
}
static void release_device(sfx_t*sfx){sndBuffer*p=sfx->soundData;while(p){sndBuffer*next=p->next;SND_free(p);p=next;}sfx->soundData=NULL;}
static void reset(void){unsigned i;S_Cod1OriginalAbort();for(i=0;i<3;i++){S_Cod1OriginalRetire(s_knownSfx+i);release_device(s_knownSfx+i);}
 for(i=0;i<8;i++)if(files[i]){free(files[i]);files[i]=NULL;}fileCount=0;CHECK(!rawLive);memset(s_knownSfx,0,3*sizeof(*s_knownSfx));strcpy(s_knownSfx[1].soundName,"sample.wav");strcpy(s_knownSfx[2].soundName,"other.wav");
 for(i=0;i<8;i++)if(temporaries[i]){free(temporaries[i]);temporaries[i]=NULL;}
 snd.s_numSfx=3;chunkUsed=chunkFrees=allocationCalls=0;loaded=errors=0;pinned=variant=action=errorArmed=0;noCompression.value=1;
}
static void put16(byte*p,unsigned v){p[0]=(byte)v;p[1]=(byte)(v>>8);}
static void put32(byte*p,unsigned v){put16(p,v);put16(p+2,v>>16);}
static void make_wave(unsigned samples,unsigned rate,unsigned width){unsigned i,n=samples*width;CHECK(n<=16384);memset(wave,0,44+n);
 memcpy(wave,"RIFF",4);put32(wave+4,36+n);memcpy(wave+8,"WAVEfmt ",8);put32(wave+16,16);put16(wave+20,1);put16(wave+22,1);put32(wave+24,rate);put32(wave+28,rate*width);put16(wave+32,width);put16(wave+34,width*8);memcpy(wave+36,"data",4);put32(wave+40,n);
 for(i=0;i<samples;i++){if(width==2)put16(wave+44+i*2,(unsigned short)((int)(i*331%40000)-20000));else wave[44+i]=(byte)(i*37);}
}
static void same_pcm(const sfx_t*a,const sfx_t*b){sndBuffer*x=a->soundData,*y=b->soundData;int left=a->soundLength;CHECK(left==b->soundLength);while(left){int n=left>SND_CHUNK_SIZE?SND_CHUNK_SIZE:left;CHECK(x&&y&&!memcmp(x->sndChunk,y->sndChunk,(size_t)n*2));left-=n;x=x->next;y=y->next;}}
int main(void){unsigned r,d,w,n,k;const unsigned rates[]={11025,22050,44100},sizes[]={1,1023,1024,1025,4096};C1PCMOriginal*old;uint64_t serial;
 for(r=0;r<3;r++)for(d=0;d<3;d++)for(w=1;w<=2;w++)for(n=0;n<5;n++){
  sfx_t control={0};reset();make_wave(sizes[n],rates[r],w);dma.speed=(int)rates[d];action=1;actionStage=1;S_memoryLoad(s_knownSfx+1);
  CHECK(loaded==1&&!fileCount&&!c1OriginalOperation.busy&&rawLive==1);old=s_knownSfx[1].cod1Original;
  CHECK(old&&old->bytes==sizes[n]*w&&old->source.samples==sizes[n]&&old->source.rate==rates[r]&&old->source.bits==w*8&&!memcmp(old->data,wave+44,old->bytes));
  control.soundLength=(int)sizes[n];ControlResampleSfx(&control,(int)rates[r],(int)w,wave+44,qfalse);same_pcm(s_knownSfx+1,&control);release_device(&control);cases++;
 }
 /* The E0186 source collision now retains different original bytes even
  * though the actual legacy device-cache output remains identical. */
 {sfx_t first={0};byte firstOriginal[8192];reset();make_wave(4096,44100,2);dma.speed=22050;S_memoryLoad(s_knownSfx+1);old=s_knownSfx[1].cod1Original;memcpy(firstOriginal,old->data,8192);
  first.soundData=s_knownSfx[1].soundData;first.soundLength=s_knownSfx[1].soundLength;s_knownSfx[1].soundData=NULL;variant=1;S_memoryLoad(s_knownSfx+1);
  same_pcm(&first,s_knownSfx+1);CHECK(memcmp(firstOriginal,s_knownSfx[1].cod1Original->data,8192));release_device(&first);cases++;
 }
 for(k=2;k<=7;k++)for(d=1;d<=2;d++){
  reset();make_wave(2048,44100,2);dma.speed=22050;action=k;actionStage=(int)d;
  if(k==7){errorArmed=1;if(!setjmp(errorJump)){S_memoryLoad(s_knownSfx+1);CHECK(0);}errorArmed=0;CHECK(!rawLive&&!c1OriginalOperation.busy);}
  else{S_memoryLoad(s_knownSfx+1);CHECK(!fileCount&&!c1OriginalOperation.busy);
   if(k==3){CHECK(loaded==1&&rawLive==1&&s_knownSfx[1].cod1Original);CHECK(s_knownSfx[1].cod1Original->data[46]!=wave[44+46]||memcmp(s_knownSfx[1].cod1Original->data,wave+44,4096));}
   else if(k==4||k==5)CHECK(loaded==1&&rawLive==1);else CHECK(!loaded&&!rawLive);
  }cases++;
 }
 reset();make_wave(1024,22050,2);dma.speed=22050;S_memoryLoad(s_knownSfx+1);old=s_knownSfx[1].cod1Original;serial=old->serial;pinned=1;errorArmed=1;
 if(!setjmp(errorJump)){S_memoryLoad(s_knownSfx+1);CHECK(0);}CHECK(s_knownSfx[1].cod1Original==old&&old->serial==serial&&rawLive==1&&!c1OriginalOperation.busy);errorArmed=0;cases++;
 reset();make_wave(1024,22050,2);dma.speed=22050;rawFail=1;S_memoryLoad(s_knownSfx+1);CHECK(!loaded&&!rawLive&&s_knownSfx[1].defaultSound&&!c1OriginalOperation.busy&&!fileCount);cases++;
 reset();make_wave(1024,22050,2);dma.speed=22050;S_memoryLoad(s_knownSfx+1);CHECK(rawLive==1);s_knownSfx[1].lastTimeUsed=0;S_FreeOldestSound();CHECK(!rawLive&&!s_knownSfx[1].inMemory&&!s_knownSfx[1].cod1Original);cases++;
 reset();make_wave(1024,22050,2);dma.speed=22050;{uint64_t before=c1OriginalSerial;c1OriginalSerial=UINT64_MAX;S_memoryLoad(s_knownSfx+1);CHECK(!loaded&&!rawLive);c1OriginalSerial=before;}cases++;
 reset();CHECK(rawAllocs==rawFrees);printf("CANONICAL_PCM groups=%u passed actual_loader/resampler/memoryLoad/eviction original_collision_preserved=1 decode_input_owned=1 TLS_abort=1 raw_allocs=%u frees=%u; authored FS/Hunk/pool/codec/current-resource leaves, native bus not accepted\n",cases,rawAllocs,rawFrees);return 0;
}
