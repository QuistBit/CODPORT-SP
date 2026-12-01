#include "tr_local.h"
#include "cod1_triangle_copy.h"
#include <assert.h>
#define CHECK(x) do{if(!(x)){fprintf(stderr,"backend line %d: %s\n",__LINE__,#x);exit(2);}}while(0)
shaderCommands_t tess;
static shaderCommands_t initial,reference;
glconfig_t glConfig;
backEndState_t backEnd;
trGlobals_t tr;
refimport_t ri;
static shader_t material;
static unsigned flushes,errors,portalBegins,planeCalls,offCases;
static int mode,mirror;
static void QDECL Report(int level,const char *format,...){
 CHECK(level==ERR_DROP&&!strcmp(format,"R52: static triangle has no precalc input"));errors++;
}
qboolean R_Cod1StaticModelColors(const srfTriangles_t *s,const trRefdef_t *ref,const byte **colors){abort();return qfalse;}
void RB_EndSurface(void){flushes++;}
void RB_BeginSurface(shader_t *s,int fog){tess.numVertexes=tess.numIndexes=0;tess.shader=s;tess.fogNum=fog;tess.dlightBits=0;tess.cod1PreparedModelDiffuse=qfalse;portalBegins++;}
static void RB_SurfaceTrianglesChunked(srfTriangles_t *s,qboolean p,const byte *c){abort();}
static void R_RotateForViewer(void){}
void R_DecomposeSort(unsigned key,int *e,shader_t **s,int *f,int *d,int *ati){*e=0;*s=&material;*f=*d=*ati=0;}
void R_TransformModelToClip(const vec3_t p,const float *m,const float *projection,vec4_t eye,vec4_t clip){
 int i;for(i=0;i<3;i++)clip[i]=mode==1?5.0f:p[i]*.0001f;clip[3]=1;
}
static qboolean IsMirror(const drawSurf_t *draw,int entity){return mirror?qtrue:qfalse;}
void (*rb_surfaceTable[SF_NUM_SURFACE_TYPES])(void *);
