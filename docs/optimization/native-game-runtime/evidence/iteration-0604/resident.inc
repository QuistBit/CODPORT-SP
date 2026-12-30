/* Actual loader, registration, resampler and both painter entries. The
 * filesystem, temporary allocator, panning and device are test leaves. */
#include <ctype.h>
#include "snd_cod1_loaded_owner.h"
#include <stdlib.h>
#include <math.h>
#define MAX_SFX 4096
#define ALab_Active() 0
#define ALab_LoadedReady(...) 0
#define ALab_LoadedStatus(...) 0
#define ALab_LoadedPlaying(...) 0
#define ALab_LoadedAbort(...) ((void)0)
#define ALab_LoadedRelease(...) ((void)0)
#define ALab_LoadedUpdate(...) 0
#define ALab_LoadedPrepareOneShot(...) 0
#define ALab_LoadedPrepare(...) 0
#define ALab_LoadedCommit(...) 0
#define ALAB_LOADED_COMPLETE 2
#define Q_stricmp _stricmp
#define Com_Memset memset
#define Com_Printf(...) ((void)0)
#define Com_DPrintf(...) ((void)0)
#define Com_Error(...) abort()
#define Cbuf_ExecuteText(...) abort()
#define S_AdpcmEncodeSound(...) abort()
#define Hunk_AllocateTempMemory(n) malloc(n)
#define Hunk_FreeTempMemory(x) free(x)
#define FS_FreeFile(x) free(x)
#define Sys_Milliseconds() 100
#define LittleShort(x) (x)
static cvar_t noCompress,gather;
#define s_nocompressed (&noCompress)
#define cl_cacheGathering (&gather)
#define com_developer (&gather)
static sfx_t s_knownSfx[MAX_SFX];
static int registered,residentReads,blocksUsed,driftLoad;
static sndBuffer chunks[512];
static sndBuffer *chunk_test(void){
 assert(blocksUsed<512);
 return chunks+blocksUsed++;
}
#define SND_malloc chunk_test
static int sclBusy;
static int read_asset(const char *name,void **out){
 FILE *f;unsigned n;
 *out=NULL;
 if(_stricmp(name,"sound/misc/german_pissing.wav"))return -1;
 assert(depth==1&&sclBusy);
 if(driftLoad){driftLoad=0;++module;}
 f=fopen("files/german_pissing.wav","rb");assert(f);
 n=579704;*out=malloc(n);assert(*out&&fread(*out,1,n,f)==n&&fgetc(f)==EOF);
 fclose(f);++residentReads;return n;
}
#define FS_ReadFile read_asset
static int S_Cod1AliasMasterActive(void);
static void S_Cod1SpatializeSlave(const vec3_t pos,int volume,int*l,int*r,float lo,float hi,float cap){
 assert(hi==2000&&lo==400&&cap==-1&&volume>0);*l=*r=volume;
}
static portable_samplepair_t paintbuffer[2048];
static int snd_vol=256;
#include "reader.inc"
#include "paint.inc"
static sfxHandle_t count_reg(const char*name,qboolean compressed){
 assert(depth==1);++registered;return S_RegisterSound(name,compressed);
}
#define S_RegisterSound count_reg
