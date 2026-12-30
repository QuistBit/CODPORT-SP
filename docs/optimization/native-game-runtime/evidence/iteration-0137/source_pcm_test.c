/* Actual WAV parser, accepted PCM loader and device resampler; authored VFS,
 * temporary storage and chunk allocator. No commercial PCM/audio device. */
#include "snd_local.h"
#include <assert.h>
#include <stdio.h>
#include <stdlib.h>
dma_t dma;static cvar_t uncompressed; cvar_t*s_nocompressed=&uncompressed;
static unsigned char wav[4096];static int wavSize,missing,freed,temporaryFreed;
static sfx_t current;static sndBuffer*chunks[16];static unsigned chunkCount;
int ALab_Active(void){return 0;}
void Com_Memset(void*p,const int v,const size_t n){memset(p,v,n);}
void QDECL Com_Printf(const char*f,...){(void)f;}
void QDECL Com_DPrintf(const char*f,...){(void)f;}
void QDECL Com_Error(int c,const char*f,...){(void)c;(void)f;assert(0);}
int Sys_Milliseconds(void){return 17;}
int FS_ReadFile(const char*name,void**out){assert(!strcmp(name,"sound/test.wav"));*out=NULL;if(missing)return -1;*out=malloc(wavSize);assert(*out);memcpy(*out,wav,wavSize);return wavSize;}
void FS_FreeFile(void*p){assert(!C1PCM_Valid(&current.cod1Source));++freed;free(p);}
void*Hunk_AllocateTempMemory(int n){void*p=malloc(n);assert(p);return p;}
void Hunk_FreeTempMemory(void*p){assert(!C1PCM_Valid(&current.cod1Source));++temporaryFreed;free(p);}
sndBuffer*SND_malloc(void){sndBuffer*p=calloc(1,sizeof(*p));assert(p&&chunkCount<16);chunks[chunkCount++]=p;return p;}
void S_AdpcmEncodeSound(sfx_t*s,short*p){(void)s;(void)p;assert(0);}
static byte*data_p,*iff_end,*last_chunk,*iff_data;static int iff_chunk_len;
#include "source_pcm_actual.inc"
static void u16(unsigned n,unsigned v){wav[n]=v;wav[n+1]=v>>8;}
static void u32(unsigned n,unsigned v){u16(n,v);u16(n+2,v>>16);}
static void make(unsigned rate,unsigned bits,unsigned channels){unsigned i,n=101*channels*(bits/8);memset(wav,0,sizeof(wav));memcpy(wav,"RIFF",4);u32(4,36+n+(n&1));memcpy(wav+8,"WAVEfmt ",8);u32(16,16);u16(20,1);u16(22,channels);u32(24,rate);u32(28,rate*channels*(bits/8));u16(32,channels*(bits/8));u16(34,bits);memcpy(wav+36,"data",4);u32(40,n);for(i=0;i<n;i++)wav[44+i]=(i*37+9)&255;wavSize=44+n+(n&1);missing=freed=temporaryFreed=0;}
static void clean(void){unsigned i;for(i=0;i<chunkCount;i++)free(chunks[i]);chunkCount=0;memset(&current,0,sizeof(current));strcpy(current.soundName,"sound/test.wav");}
int main(void){unsigned r,b,device,kind,cases=0;const unsigned rates[]={11025,22050,44100};Swap_Init();uncompressed.value=1;
 for(device=0;device<2;device++)for(r=0;r<3;r++)for(b=8;b<=16;b+=8){C1PCMSource expected;clean();make(rates[r],b,1);dma.speed=device?44100:22050;memset(&current.cod1Source,0xa5,sizeof(current.cod1Source));assert(S_LoadSound(&current));expected=(C1PCMSource){1,101,rates[r],b,1,b/8,101*(b/8)};assert(C1PCM_Valid(&current.cod1Source)&&!memcmp(&expected,&current.cod1Source,sizeof(expected))&&freed==1&&temporaryFreed==1&&current.soundData&&current.soundLength>0);if(rates[r]!=dma.speed)assert(current.soundLength!=101);++cases;}
 for(kind=0;kind<6;kind++){clean();make(22050,16,1);dma.speed=22050;memset(&current.cod1Source,0xa5,sizeof(current.cod1Source));if(kind==0)missing=1;if(kind==1)u16(22,2);if(kind==2)u16(20,3);if(kind==3)u32(24,0);if(kind==4)u32(40,4000);if(kind==5)u16(34,24);assert(!S_LoadSound(&current)&&!C1PCM_Valid(&current.cod1Source)&&!temporaryFreed&&!chunkCount);++cases;}
 for(kind=0;kind<3;kind++){clean();make(22050,16,1);dma.speed=22050;if(kind==0)u16(32,7);if(kind==1)u16(34,12);if(kind==2)u32(40,201);assert(S_LoadSound(&current)&&current.soundData&&!C1PCM_Valid(&current.cod1Source));++cases;}
 clean();printf("PASS %u actual PCM loader/source metadata cases; authored VFS/storage, actual resampling\n",cases);return 0;}
