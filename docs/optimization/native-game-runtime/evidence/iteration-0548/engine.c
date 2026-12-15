/* Test-only ENGINE adapter. Read the supplied BSP once, retain the
 * real map loader, SV_EntityContact and all CM brush position code. */
#include "server/server.h"
#include "qcommon/cod1_jobs.h"
#include <assert.h>
#include <stdio.h>
#include <stdlib.h>
#include <stdarg.h>
static void*input;
static int length;
static void *blocks[250000];
static int used;
static cvar_t on,off;
#include "real.inc"
void Com_Memset(void*d,const int value,const size_t n){memset(d,value,n);}
void Com_Memcpy(void*d,const void*p,const size_t n){memcpy(d,p,n);}
void*Z_Malloc(int n){return calloc(n+1,1);}
void Z_Free(void*p){free(p);}
int Sys_Milliseconds(void){return 0;}
void BotDrawDebugPolygons(void(*p)(int,int,float*),int value){abort();}
int C1J_Enabled(void){return 0;}
int C1J_ParallelFor(unsigned n,unsigned g,c1jJobFn f,void*u){abort();}
int FS_ReadFile(const char*n,void**out){assert(input&&out);*out=input;return length;}
void FS_FreeFile(void*p){assert(p==input);}
void *Hunk_Alloc(int n,ha_pref p){
    assert(n>=0 && used<250000);
    blocks[used]=calloc((size_t)n+1,1);
    assert(blocks[used]);return blocks[used++];
}
cvar_t *Cvar_Get(const char*n,const char*v,int flags){
    on.integer=1;on.value=1.0f;return atoi(v)?&on:&off;
}
void QDECL Com_Printf(const char*fmt,...){}
void QDECL Com_DPrintf(const char*fmt,...){}
void QDECL Com_Error(int code,const char*fmt,...){
    va_list ap;va_start(ap,fmt);vfprintf(stderr,fmt,ap);va_end(ap);abort();
}
__declspec(dllexport) void release_geometry(void){
    if(input){
        CM_ClearMap();
        while(used)free(blocks[--used]);
        input=NULL;length=0;
    }
}
__declspec(dllexport) int start_geometry(void*bytes,int n,int entitySize){
    int sum=0;
    assert(!input&&entitySize==sizeof(sharedEntity_t));
    input=bytes;length=n;
    Swap_Init(); /* CM_LoadMap uses endian dispatch installed by engine startup. */
    CM_LoadMap("maps/component.bsp",qfalse,&sum);
    return CM_NumInlineModels();
}
__declspec(dllexport) int test_geometry(const float*lo,const float*hi,const void*e,int capsule){
    return SV_EntityContact(lo,hi,e,capsule);
}
__declspec(dllexport) void model_box(int index,float*lo,float*hi){
    CM_ModelBounds(CM_InlineModel(index),lo,hi);
}
