/* Standalone map loading. Model and collision data come from the supplied v59. */
#include <stdio.h>
#include "cm_local.h"
clipMap_t cm;
static cmodel_t box_model;
#include "state.inc"
void Com_Memset(void*dst,const int v,const size_t count){memset(dst,v,count);}
void QDECL Com_Printf(const char*fmt,...){if(strncmp(fmt,"CoD1 inline ",12))abort();}
void QDECL Com_DPrintf(const char*fmt,...){if(strncmp(fmt,"CoD1 inline ",12))abort();}
static void*owned[4096];
static unsigned used;
void*Hunk_Alloc(int size,ha_pref pref){
 if(size<1||pref!=h_high||used>=4096)abort();
 if(!(owned[used]=calloc(1,size)))abort();
 return owned[used++];
}
void QDECL Com_Error(int code,const char*fmt,...){abort();}
int Sys_Milliseconds(void){abort();}
clipHandle_t CM_TempBoxModel(const vec3_t mins,const vec3_t maxs,int capsule){abort();}
int CM_TempModelContents(void){abort();}
qboolean CM_TempModelHasNativeContents(void){abort();}
int c_traces,c_brush_traces,c_patch_traces;
cvar_t *cm_noCurves;
void CM_StoreLeafs(leafList_t*ll,int n){abort();}
void CM_BoxLeafnums_r(leafList_t*ll,int n){abort();}
void CM_TraceThroughPatchCollide(traceWork_t*tw,const struct patchCollide_s*pc){abort();}
qboolean CM_PositionTestInPatchCollide(traceWork_t*tw,const struct patchCollide_s*pc){abort();}
clipHandle_t CM_TempBoxModelContents(const vec3_t a,const vec3_t b,int c,int d){abort();}
void CM_ModelBounds(clipHandle_t h,vec3_t mins,vec3_t maxs){abort();}
qboolean CM_HasV59(void){abort();}
void COD1_CollisionTraceShape(const cod1CollisionTri_t*a,int b,const vec3_t c,const vec3_t d,
                             const vec3_t e,const vec3_t f,trace_t*g,int h){abort();}
#undef NDEBUG
#include <assert.h>
static cvar_t clip,curves;
static cmodel_t entries[183];
void SelectTriggerMap(const void*bytes,int n){
    char error[512]={0};
    codWorld=v59_load(bytes,n,error,sizeof(error));
    assert(codWorld&&v59_model_count(codWorld)==183&&!error[0]);
    codContext=v59_context_create(codWorld);
    assert(codContext);
    cm.cmodels=entries;cm.numSubModels=183;cm.numNodes=1;
    clip.integer=1;codPlayerClip=&clip;cm_noCurves=&curves;
    CM_LoadV59InlineBrushes();
}
void ClearTriggerMap(void){
    assert(nativeQueries+fallbackQueries==(unsigned)c_traces&&fallbackQueries==shapeFallbacks);
    unsigned stats[4]={nativeQueries,shapeFallbacks,c_brush_traces,c_traces};
    assert(fwrite(stats,sizeof(stats),1,stdout)==1&&!fflush(stdout));
    while(used)free(owned[--used]);
    assert(!tiltedFallbacks&&!triangleOnlyQueries&&!mergedPointQueries);
    v59_context_free(codContext);
    v59_free(codWorld);
}
