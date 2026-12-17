/* Controlled axial model for the same production CM position test.
 * Populate both v59 and exported representations from the bound brush. */
#include "v59/v59_internal.h"
#include "cm_local.h"
clipMap_t cm;
static cmodel_t box_model;
#include "trigger-state.inc"
void Com_Memset(void*dst,const int v,const size_t count){memset(dst,v,count);}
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
void COD1_CollisionTraceShape(const cod1CollisionTri_t*a,int b,const vec3_t c,const vec3_t d,
                             const vec3_t e,const vec3_t f,trace_t*g,int h){abort();}
#undef NDEBUG
#include <assert.h>
static cvar_t clip,curves;
static cmodel_t entries[18];
static cbrush_t legacy;
static int legacyIndex;
static v59_world owner;
static model models[18];
static brush volume;
static unsigned empty,issued;
void ContactModelBegin(const vec3_t mins,const vec3_t maxs){
 int k;
 assert(!codWorld&&!codContext);
 memset(&owner,0,sizeof(owner));memset(&legacy,0,sizeof(legacy));
 memset(entries,0,sizeof(entries));
 clip.integer=1;codPlayerClip=&clip;cm_noCurves=&curves;
 cm.cmodels=entries;cm.numSubModels=18;cm.numNodes=1;
 cm.brushes=&legacy;cm.leafbrushes=&legacyIndex;
 entries[17].leaf.numLeafBrushes=1;
 for(k=0;k<3;k++){
    models[17].bounds[k]=volume.mins[k]=legacy.bounds[0][k]=mins[k];
    models[17].bounds[k+3]=volume.maxs[k]=legacy.bounds[1][k]=maxs[k];
 }
 models[17].ranges[5]=1;
 volume.contents=legacy.contents=0x405c0008u;volume.n=legacy.numsides=6;
 owner.models=models;owner.nmodels=18;
 owner.brushes=&volume;owner.nb=1;owner.surfacerefs=&empty;
 issued=nativeQueries+fallbackQueries;
 codWorld=&owner;codContext=v59_context_create(codWorld);assert(codContext);
}
void ContactModelEnd(void){
 assert(nativeQueries+fallbackQueries==issued+1&&c_traces==(int)issued+1);
 assert(fallbackQueries==shapeFallbacks&&!tiltedFallbacks&&!triangleOnlyQueries&&!mergedPointQueries);
 v59_context_free(codContext);codWorld=NULL;codContext=NULL;
}
