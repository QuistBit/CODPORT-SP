"""Exercise inline capsule contacts and transformed sweeps through CM and the v59 brush kernel."""
import argparse
from pathlib import Path
import struct
import subprocess
import tempfile
import zipfile

ROOT = Path(__file__).resolve().parents[2]
OVER = ROOT / "tools/source-revisions/campaign/src"

FIXTURE = r"""
#include <assert.h>
#include <fcntl.h>
#include <io.h>
#include <stdint.h>
#include "v59/v59_internal.h"
typedef float vec3_t[3];
typedef int clipHandle_t,qboolean;
enum {qtrue=1,qfalse=0,ENTITYNUM_WORLD=1022,ENTITYNUM_NONE=1023,BOX_MODEL_HANDLE=511,
 PITCH=0,YAW=1,ROLL=2,CONTENTS_PLAYERCLIP=65536,ERR_DROP=1};
typedef unsigned char byte;
typedef struct {int use;float radius,halfheight;vec3_t offset;} sphere_t;
typedef struct {float fraction;vec3_t endpos;
 struct {vec3_t normal;int type,signbits;}plane;
 int surfaceFlags,contents,startsolid,allsolid,entityNum;} trace_t;
typedef struct {struct {vec3_t currentOrigin,currentAngles;}r;int id;} sharedEntity_t;
static vec3_t vec3_origin;
static struct {int integer;} active={1},*codPlayerClip=&active;
static unsigned fallbackQueries,nativeQueries,shapeFallbacks,tiltedFallbacks,warnedRotation;
static v59_world *codWorld;
static v59_context *codContext;
static int reports,warnings;
static void CM_Cod1DiagReport(void){++reports;}
static void Com_Printf(const char*line){++warnings;}
static void Com_Error(int tag,const char*fmt,int n){abort();}
static void CI_TraceSurface(trace_t*t,int n){assert(t->fraction<1&&!t->allsolid);}
static int CM_V59SurfaceFlags(unsigned n){return (int)n;}
#define VectorCopy(a,b) memcpy(b,a,12)
#define VectorSubtract(a,b,c) do{for(int j=0;j<3;j++)(c)[j]=(a)[j]-(b)[j];}while(0)
#define VectorSet(a,x,y,z) do{(a)[0]=(x);(a)[1]=(y);(a)[2]=(z);}while(0)
#define VectorInverse(a) do{for(int j=0;j<3;j++)(a)[j]=-(a)[j];}while(0)
#define DotProduct(a,b) ((a)[0]*(b)[0]+(a)[1]*(b)[1]+(a)[2]*(b)[2])
#define M_PI 3.14159265358979323846
@CM@
static void CM_TraceInternal(trace_t*tr,const vec3_t start,const vec3_t end,const vec3_t mins,
 const vec3_t maxs,int id,const vec3_t origin,int mask,int capsule,const sphere_t*sphere,
 int geometryOnly,int nativeRaw){
 assert(!geometryOnly&&capsule&&sphere->use&&id>0);
 if(!nativeRaw)assert(!memcmp(start,end,12)&&mask==-1);
 assert(CM_TraceV59Internal(tr,start,end,mins,maxs,id,mask,capsule,sphere,!nativeRaw));
}
static int SV_ClipHandleForEntity(const sharedEntity_t*e){return e->id;}
@CONTACT@
static int calls,sweeps;
static int test(int id,float pitch,float yaw,float roll,const float center[3],float radius,float span){
 sharedEntity_t e={0};
 vec3_t a,b,lo,hi;
 e.id=id;
 VectorSet(e.r.currentAngles,pitch,yaw,roll);
 for(int k=0;k<3;++k){
  float size=radius+(k==2?span:0);
  a[k]=center[k]-size;b[k]=center[k]+size;
 }
 VectorCopy(a,lo);VectorCopy(b,hi);
 int result=SV_EntityContact(lo,hi,&e,1);
 assert(!memcmp(a,lo,12)&&!memcmp(b,hi,12));
 assert(v59_stationary(codContext)&&codContext->t.startsolid==result&&codContext->t.allsolid==result);
 assert(v59_event_count(codContext)>=1&&v59_events(codContext)[0]==3&&v59_events(codContext)[1]==id);
 ++calls;
 return result;
}
/* 41D530 takes radius from the first centering, 41CE9C copies that
 * sphere even when centering the same corners again shifts the start.
 * Use world rather than local bounds (float precision changes at powers
 * of two). A +/-10 brush makes the sign of each error observable. */
static void centered_capsules(void){
 const struct {
  float center[3], origin[3], pitch, yaw;
  int hit;
 } cases[]={
  /* X would give 14.9990234375 instead of 15, losing exact Y contact. */
  {{32767.001953125f,-25,36},{32767,0,36},.94f,0,1},
  {{32767.001953125f,-25,36},{32767,0,36},0,0,1},
  /* X would give 15.00048828125 and close a real gap on Y. */
  {{16383.9990234375f,-25.000244140625f,36},{16384,0,36},.94f,0,0},
  /* Equal X and Y spans do not prove a zero second centering. */
  {{16383.9990234375f,16383.9990234375f,36},{16384,16409,36},0,0,0},
  /* Equal spans, yaw only. Recomputing the half-axis from the second
   * halfheight (36.00048828125) gives a false contact along Z. */
  {{0,0,16383.9990234375f},{0,0,16430},0,90,0}
 };
 for(unsigned i=0;i<sizeof(cases)/sizeof(cases[0]);i++){
  sharedEntity_t e={0};
  vec3_t a,b,lo,hi;
  e.id=1;
  VectorCopy(cases[i].origin,e.r.currentOrigin);
  VectorSet(e.r.currentAngles,cases[i].pitch,cases[i].yaw,0);
  for(unsigned j=0;j<3;j++){
   const float d=j==2?36.f:15.f;
   a[j]=cases[i].center[j]-d;
   b[j]=cases[i].center[j]+d;
  }
  VectorCopy(a,lo);VectorCopy(b,hi);
  const int result=SV_EntityContact(lo,hi,&e,1);
  assert(result==cases[i].hit);
  assert(!memcmp(a,lo,12)&&!memcmp(b,hi,12));
  assert(v59_stationary(codContext)&&codContext->t.startsolid==result&&codContext->t.allsolid==result);
  assert(codContext->t.radius==15.f&&codContext->t.halfheight==36.f);
  if(!cases[i].pitch)assert(codContext->t.offset[2]==21.f);
  ++calls;
 }
}
static trace_t sweep(int id,const float*origin,const float*angles,const float*s,const float*e,
 const float*lo,const float*hi,int mask){
 trace_t tr;
 assert(CM_Cod1InlineBrushModel(id));
 CM_Cod1NativeTransformedBoxTrace(&tr,s,e,lo,hi,id,mask,origin,angles,1);
 assert(!v59_stationary(codContext)&&tr.fraction>=0&&tr.fraction<=1);
 for(int j=0;j<3;j++)assert(fabs(tr.endpos[j]-(s[j]+tr.fraction*(e[j]-s[j])))<.002);
 ++sweeps;return tr;
}
static void synthetic(void){
 v59_world w={0};
 model models[3]={0};
 brush b={0};
 brush_plane planes[7]={0};
 vec3_t lo={-1,-1,-5},hi={1,1,5},axis={0,0,4},c={0,0,0};
 material mat={0};w.materials=&mat;
 w.nmodels=3;w.models=models;w.nb=1;w.brushes=&b;
 models[1].ranges[5]=1;models[2].ranges[3]=1;
 b.n=7;b.planes=planes;b.contents=1;
 for(int k=0;k<3;++k){b.mins[k]=-10;b.maxs[k]=10;}
 for(int k=0;k<6;k++){
  brush_plane*p=planes+k;p->axis=k%3;p->sign=k<3?-1:1;
  p->bound=10*p->sign;p->n[k%3]=p->sign;p->d=10;
 }
 planes[6].axis=-1;
 /* A sloping side distinguishes the native sign of the Y offset.
  * At +45 roll, -sin(roll) and cos(roll) cancel in the dot product. */
 VectorSet(planes[6].n,0,.70710677f,.70710677f);
 planes[6].d=-2;
 codWorld=&w;codContext=v59_context_create(&w);assert(codContext);
 assert(!test(1,0,0,45,c,1,4));
 assert(codContext->t.offset[1]<-2.8f&&codContext->t.offset[2]>2.8f);
 assert(test(1,0,0,-45,c,1,4));
 assert(test(1,0,90,0,c,1,4));
 assert(test(1,0,0,180,c,1,4));
 b.n=6;
 centered_capsules();
 c[0]=15;
 assert(!test(1,0,0,0,c,1,4));
 /* After pitch the signed segment is horizontal. Move along world Z
  * to put the center 15 units away on the local X axis. */
 VectorSet(c,0,0,15);
 assert(test(1,90,0,0,c,1,4));
 c[2]=15.01f;
 assert(!test(1,90,0,0,c,1,4));
 assert(!v59_inline_capsule_position(codContext,c,lo,hi,axis,1,5,2,1));
 assert(!codContext->t.startsolid&&v59_event_count(codContext)==1);
 /* A caller may use the previous capsule offset as the next input. */
 assert(!v59_inline_capsule_position(codContext,c,lo,hi,codContext->t.offset,1,5,2,1));
 assert(!memcmp(axis,codContext->t.offset,sizeof axis));
 assert(v59_inline_capsule_position(codContext,c,lo,hi,axis,1,5,1,0)<0);
 assert(v59_inline_capsule_position(codContext,c,lo,hi,axis,1,5,1,2)<0);
 assert(v59_inline_capsule_position(codContext,c,lo,hi,axis,1,5,1,510)<0);
 assert(v59_inline_capsule_position(codContext,c,lo,hi,NULL,1,5,1,1)<0);
 assert(v59_inline_capsule_position(codContext,c,lo,hi,axis,0,5,1,1)<0);
 assert(v59_inline_capsule_position(codContext,c,lo,hi,axis,-1,5,1,1)<0);
 assert(v59_inline_capsule_position(codContext,c,lo,hi,axis,NAN,5,1,1)<0);
 assert(v59_inline_capsule_position(codContext,c,lo,hi,axis,1,NAN,1,1)<0);
 assert(v59_inline_capsule_position(codContext,c,lo,hi,axis,1,INFINITY,1,1)<0);
 assert(v59_inline_capsule_position(codContext,c,lo,hi,axis,2,1,1,1)<0);
 axis[1]=NAN;
 assert(v59_inline_capsule_position(codContext,c,lo,hi,axis,1,5,1,1)<0);
 axis[1]=0;
 sphere_t tilted={1,1,5,{0,3,-3}};
 trace_t tr;
 /* Client prediction and native movement share the signed axis.
  * A model with a mesh still needs the legacy fallback. */
 assert(CM_TraceV59Internal(&tr,c,lo,lo,hi,1,-1,1,&tilted,1));
 assert(!memcmp(codContext->t.offset,tilted.offset,12));++sweeps;
 assert(!CM_TraceV59Internal(&tr,c,lo,lo,hi,2,-1,1,&tilted,1));
 assert(!CM_TraceV59Internal(&tr,c,c,lo,hi,2,-1,1,&tilted,1));
 assert(tiltedFallbacks==2&&fallbackQueries==2&&warnings==1);
 {
  const vec3_t a={90,0,0},o={100,20,0},from={100,20,20},to={100,20,-20},inside={100,20,2};
  assert(!CM_Cod1InlineBrushModel(0)&&!CM_Cod1InlineBrushModel(2)&&!CM_Cod1InlineBrushModel(510));
  {
   const vec3_t u={100,14,20},v={100,14,-20},m={100,14,0},zero={0};
   /* Trace through the box on the inside of its sloping face. */
   b.n=7;
   tr=sweep(1,o,a,u,v,zero,zero,1);
   assert(codContext->t.point&&!codContext->t.capsule&&codContext->t.radius==0);
   assert(!tr.startsolid&&!tr.allsolid&&fabsf(tr.fraction-(10-.125f)/40)<.00001f);
   assert(tr.contents==1&&tr.plane.normal[2]>.9999f);
   tr=sweep(1,o,a,v,u,zero,zero,1);
   assert(fabsf(tr.fraction-(10-.125f)/40)<.00001f&&tr.plane.normal[2]<-.9999f);
   tr=sweep(1,o,a,u,v,zero,zero,2);
   assert(tr.fraction==1&&!tr.startsolid&&!tr.allsolid);
   tr=sweep(1,o,a,from,to,zero,zero,1);
   assert(tr.fraction==1&&!tr.startsolid&&!tr.allsolid);
   CM_Cod1NativeTransformedBoxTrace(&tr,m,m,zero,zero,1,1,o,a,1);
   assert(codContext->t.point&&v59_stationary(codContext)&&tr.startsolid&&tr.allsolid);++calls;
   CM_Cod1NativeTransformedBoxTrace(&tr,u,u,zero,zero,1,1,o,a,1);
   assert(codContext->t.point&&v59_stationary(codContext)&&!tr.startsolid&&!tr.allsolid);++calls;
   /* Only a native capsule with an actual point shape on a brush-only
    * submodel may take this path. Preserve the existing fallback for
    * mixed geometry, diagnostic traces and inconsistent hulls. */
   const sphere_t point={1,0,0,{0,0,0}};
   const sphere_t invalid[]={
    {0,0,0,{0,0,0}}, {1,1,0,{0,0,0}}, {1,0,1,{0,0,0}},
    {1,0,0,{1,0,0}}, {1,0,0,{0,-1,0}}, {1,0,0,{0,0,1}}
   };
   unsigned before=nativeQueries;
   assert(!CM_TraceV59Internal(&tr,u,v,zero,zero,2,1,1,&point,0));
   assert(!CM_TraceV59Internal(&tr,u,v,zero,zero,1,1,1,&point,1));
   assert(!CM_TraceV59Internal(&tr,u,v,zero,zero,1,1,0,&point,0));
   assert(!CM_TraceV59Internal(&tr,u,v,zero,zero,1,1,1,NULL,0));
   for(unsigned i=0;i<sizeof(invalid)/sizeof(*invalid);++i)
    assert(!CM_TraceV59Internal(&tr,u,v,zero,zero,1,1,1,invalid+i,0));
   assert(nativeQueries==before&&shapeFallbacks==10&&fallbackQueries==12);
   b.n=6;
  }
  assert(v59_inline_capsule_trace(codContext,from,NULL,lo,hi,axis,1,5,1,1)<0);
  assert(v59_inline_capsule_trace(codContext,from,to,lo,hi,axis,1,5,1,2)<0);
  tr=sweep(1,o,a,from,to,lo,hi,1);
  assert(!tr.startsolid&&!tr.allsolid&&fabsf(tr.fraction-(20-10-5-.125f)/40)<.00001f);
  assert(tr.contents==1&&tr.plane.normal[2]>.9999f);
  assert(fabsf(codContext->t.extents[0]-5)<.0001f&&fabsf(codContext->t.extents[2]-1)<.0001f);
  tr=sweep(1,o,a,to,from,lo,hi,1);
  assert(!tr.startsolid&&fabsf(tr.fraction-(20-10-5-.125f)/40)<.00001f&&tr.plane.normal[2]<-.9999f);
  tr=sweep(1,o,a,from,to,lo,hi,2);assert(tr.fraction==1&&!tr.startsolid);
  tr=sweep(1,o,a,o,from,lo,hi,1);assert(tr.startsolid&&!tr.allsolid);
  tr=sweep(1,o,a,o,inside,lo,hi,1);assert(tr.startsolid&&tr.allsolid&&!tr.fraction);
  /* The sloping side sees opposite cap projections for the two axes. */
  vec3_t p={0,8,8},q={0,-7,-7},u={0,3,-3},v={0,-3,-3};
  b.n=7;
  assert(!v59_inline_capsule_trace(codContext,p,q,lo,hi,u,1,5,1,1));
  float late=codContext->t.fraction;
  assert(late>.5f&&late<1&&codContext->t.normal[1]>.7f);
  assert(!v59_inline_capsule_trace(codContext,p,q,lo,hi,v,1,5,1,1));
  assert(fabsf((late-codContext->t.fraction)-.2f)<.00001f);
 }
 v59_context_free(codContext);codWorld=NULL;codContext=NULL;
}
/* Independent support-function check against all planes, in double.
 * Do not compare cases within a rounding unit of a separating plane. */
static int oracle(int index,const trace_work*t){
 const brush*b=codWorld->brushes+index;
 int uncertain=0;
 for(int k=0;k<3;++k){
  double ext=t->radius+fabs((double)t->offset[k]);
  double d=fmax((double)b->mins[k]-t->start[k],(double)t->start[k]-b->maxs[k])-ext;
  if(d>.0001)return 0;
  if(d>=-.0001)uncertain=1;
 }
 for(int j=6;j<b->n;++j){
  const brush_plane*p=b->planes+j;
  double extent=0,d=-(double)p->d-t->radius;
  for(int k=0;k<3;++k){d+=(double)p->n[k]*t->start[k];extent+=(double)p->n[k]*t->offset[k];}
  d-=fabs(extent);
  if(d>.0001)return 0;
  if(d>=-.0001)uncertain=1;
 }
 return uncertain?-1:1;
}
static double first_hit(const brush*,const trace_work*,double);
static void local_map(unsigned n){
 char error[256];
 void *mem=malloc(n);
 assert(mem&&n&&n<=134217728&&fread(mem,1,n,stdin)==n);
 codWorld=v59_load(mem,n,error,sizeof(error));assert(codWorld);
 codContext=v59_context_create(codWorld);assert(codContext);
 const float pose[][3]={{.94f,358.99f,1.09f},{0,0,0},{52,45,-50},{-14,4,91},{90,0,180}};
 for(int id=46;id<=47;++id){
  int first,count,surfaces,hits=0,misses=0;
  assert(!v59_model_brush_range(codWorld,id,&first,&count,&surfaces)&&!surfaces&&count==1);
  assert(codWorld->brushes[first].n==(id==46?14:16));
  for(int i=0;i<5;++i)for(int j=-7;j<=7;++j)for(int k=-4;k<=4;++k){
   vec3_t c={6.15f*j,5.25f*k,3.75f*(k+j)};
   int result=test(id,pose[i][0],pose[i][1],pose[i][2],c,15,21);
   int truth=oracle(first,&codContext->t);
   if(truth>=0){assert(result==truth);if(result)++hits;else ++misses;}
  }
  printf("Carride *%d: aligned and tilted contacts=%d separated=%d\n",id,hits,misses);
  assert(hits>20&&misses>20&&hits+misses>=670);
  /* Use the movement transform and a separate, zero-bias interval as
   * the reference for sight. These models include non-axial bevels. */
  const vec3_t origin={121.5f,-42.25f,71},hi={15,15,72};
  int blocked=0,clear=0;
  for(int i=0;i<5;i++)for(int j=-7;j<=7;j++)for(int k=-4;k<=4;k++){
   vec3_t lo={-15,-15,(j&1)?17:18},s={35.75f,-42.1f+j*7.1f,26.2f+k*11.3f};
   vec3_t e={207.25f,s[1]+6.3f,s[2]-5.4f};
   unsigned mask=(k&1)?0x2820011:0x820011;
   int result=-9;
   sweep(id,origin,pose[i],s,e,lo,hi,mask);
   int expected=first_hit(codWorld->brushes+first,&codContext->t,0)<1?first+1:0;
   assert(v59_path_inline_sight(codContext,s,e,lo,hi,origin,pose[i],mask,id,&result));
   assert(result==expected);
   if(result)++blocked;else ++clear;
  }
  assert(blocked>20&&clear>20);
  printf("Carride *%d: tilted path sight blocked=%d clear=%d\n",id,blocked,clear);
 }
 v59_context_free(codContext);v59_free(codWorld);free(mem);
}
/* Independent double precision interval for a moving capsule against a
 * convex brush. Expand each plane by the support of the signed axis. */
static double first_hit(const brush*b,const trace_work*t,double bias){
 double entry=0,exit=1;
 for(int j=0;j<b->n;++j){
  const brush_plane*p=b->planes+j;
  double offset=0,a=0,z=0;
  for(int k=0;k<3;++k){
   offset+=(double)p->n[k]*t->offset[k];
   a+=(double)p->n[k]*t->start[k];z+=(double)p->n[k]*t->end[k];
  }
  double plane=p->d+t->radius+fabs(offset);
  a-=plane;z-=plane;
  if(a>0){
    if((bias?z>=bias:z>0)||z>=a)return 1;
    entry=fmax(entry,(a-bias)/(a-z));
  }else if(z>0)exit=fmin(exit,a/(a-z));
  if(entry>=exit)return 1;
 }
 return entry;
}
static void local_damage_trigger(void){
 /* A rotating parent moves the trigger origin by thousands of units.
  * Keep the tank pivot fixed and test the player at the pivot, then
  * on the route back from the northeast attack. */
 const vec3_t at[2]={{1335.51f,-16174.9f,5.55673f},{-763,-17535,36}};
 sharedEntity_t e={0};
 e.id=3;
 assert(CM_Cod1InlineBrushModel(e.id));
 assert(!CM_Cod1InlineBrushModel(0)&&!CM_Cod1InlineBrushModel(-1));
 assert(!CM_Cod1InlineBrushModel(BOX_MODEL_HANDLE-1));
 for(int i=0;i<=75;i+=5){
  double a=i*(3.141592653589793/180.0),s=sin(a),c=cos(a);
  VectorSet(e.r.currentAngles,360,i,1.34e-12f);
  VectorSet(e.r.currentOrigin,(float)((1-c)*at[1][0]+s*at[1][1]),
             (float)((1-c)*at[1][1]-s*at[1][0]),-0.0000610352f);
  for(int j=0;j<2;j++){
   vec3_t lo,hi;
   VectorSet(lo,at[j][0]-15,at[j][1]-15,at[j][2]-24);
   VectorSet(hi,at[j][0]+15,at[j][1]+15,at[j][2]+48);
   int result=SV_EntityContact(lo,hi,&e,1);
   assert(result==j&&v59_stationary(codContext));
   assert(codContext->t.startsolid==j&&codContext->t.allsolid==j);
   ++calls;
  }
 }
 puts("Dawnville *3: player inside and outside moving tank damage volume at 16 angles");
}
static void local_sweep(unsigned n){
 char error[256];
 void*mem=malloc(n);
 assert(mem&&n&&n<=134217728&&fread(mem,1,n,stdin)==n);
 codWorld=v59_load(mem,n,error,sizeof(error));assert(codWorld);
 codContext=v59_context_create(codWorld);assert(codContext);
 int first,count,surfaces,hits=0,misses=0;
 local_damage_trigger();
 assert(!v59_model_brush_range(codWorld,52,&first,&count,&surfaces)&&!surfaces&&count==2);
 const vec3_t origin={-.000854492f,0,-.0000610352f},angles={.00001f,0,-.00001f};
 {
  const vec3_t zero={0},pivot={-17332.3f,-12117.4f,-.0000610352f},rot={360,74.998161f,-1.3080888e-12f};
  const vec3_t p={308,-17111,37.7729f},q={296.929f,-17132.3f,40.0104f};
  trace_t clearance=sweep(52,pivot,rot,p,q,zero,zero,0x820011);
  assert(codContext->t.point&&clearance.fraction==1&&!clearance.startsolid&&!clearance.allsolid);
  int blocked=0;
  for(int d=-1;d<=1;d+=2)for(int j=-7;j<=7;++j)for(int i=-12;i<=12;++i){
   vec3_t s={-766+400*d,-17540+24*i,56+25*j},e={-766-400*d,s[1],s[2]};
   trace_t r=sweep(52,pivot,rot,s,e,zero,zero,0x820011);
   const trace_work *t=&codContext->t;
   double hit=1;
   assert(t->point&&!t->capsule&&!t->radius);
   for(int k=first;k<first+count;k++){
    const brush*b=codWorld->brushes+k;
    if(b->contents&0x820011)hit=fmin(hit,first_hit(b,t,.125));
   }
   assert(!r.startsolid&&!r.allsolid&&fabs(hit-r.fraction)<.0001);
   if(hit<1)++blocked;
  }
  assert(blocked>20&&blocked<730);
  printf("Dawnville *52: prone clearance and 750 point probes, %d blocked\n",blocked);
 }
 const vec3_t lo={-15,-15,17},hi={15,15,72};
 const vec3_t from={167.18f,-15738.2f,15.5942f},to={177,-15782,21.3011f};
 trace_t tr=sweep(52,origin,angles,from,to,lo,hi,0x820011);
 assert(tr.fraction==1&&!tr.startsolid&&!tr.allsolid);
 /* Another actor checked a node across the map on the same frame.
  * The brush's angles were near one full turn, including nonzero roll. */
 const vec3_t a={2186.233f,-15902.627f,-55.553f},b={2246,-15889,-55.89f};
 const vec3_t attitude={360,360,1.3428208e-12f};
 int result=-9,blocked=0;
 assert(v59_path_inline_sight(codContext,a,b,lo,hi,origin,attitude,0x820011,52,&result)&&!result);
 for(int i=-12;i<=12;++i)for(int j=-7;j<=7;++j)for(int d=-1;d<=1;d+=2){
  vec3_t s={-766+400*d,-17540+24*i,56+25*j},e={-766-400*d,s[1],s[2]};
  tr=sweep(52,origin,angles,s,e,lo,hi,0x820011);
  const trace_work*t=&codContext->t;
  double hit=1;
  int id=0;
  for(int k=first;k<first+count;++k){
   const brush*b=codWorld->brushes+k;
   if(b->contents&0x820011){
    hit=fmin(hit,first_hit(b,t,.125));
    if(!id&&first_hit(b,t,0)<1)id=k+1;
   }
  }
  assert(!tr.startsolid&&!tr.allsolid&&fabs(hit-tr.fraction)<.0001);
  assert(v59_path_inline_sight(codContext,s,e,lo,hi,origin,angles,0x820011,52,&result));
  assert(result==id);
  if(result)++blocked;
  if(hit<1)++hits;else ++misses;
 }
 assert(hits>20&&misses>20);
 assert(blocked>20&&blocked<730);
 printf("Dawnville *52: 751 unbiased path queries, %d blocked\n",blocked);
 printf("Dawnville *52: clear standing-node path and %d hits, %d misses\n",hits,misses);
 v59_context_free(codContext);v59_free(codWorld);free(mem);
}
int main(void){
 unsigned n=0;
 _setmode(_fileno(stdin),_O_BINARY);
 assert(fread(&n,4,1,stdin)==1);
 synthetic();
 if(n)local_map(n);
 assert(fread(&n,4,1,stdin)==1);
 if(n)local_sweep(n);
 assert(shapeFallbacks==10&&tiltedFallbacks==2&&fallbackQueries==12&&nativeQueries==(unsigned)(calls+sweeps));
 printf("PASS %d rotated sweeps plus signed sloping clips, overlaps and mask filtering\n",sweeps);
 printf("PASS %d stationary v59 queries, mask, signed axis, invalid input and unsupported shapes\n",calls);
 return 0;
}
"""


def routine(text, signature):
    start = text.index(signature)
    return text[start:text.index("\n}", start) + 2]


def fixture():
    cm = (OVER / "qcommon/cm_trace.c").read_text(encoding="utf-8")
    main = (ROOT / "src/qcommon/cm_v59.c").read_text(encoding="utf-8")
    sv = (OVER / "server/sv_game.c").read_text(encoding="utf-8")
    math = (ROOT / "src/game/q_math.c").read_text(encoding="utf-8")
    core = [routine(math, "void AngleVectors("), routine(cm, "void RotatePoint("),
            routine(cm, "void TransposeMatrix("), routine(cm, "void CreateRotationMatrix("),
            routine(main, "qboolean CM_Cod1InlineBrushModel("), routine(main, "static qboolean CM_TraceV59Internal(")]
    contact = [routine(cm, "static void CM_TransformedBoxTraceInternal("),
               routine(cm, "void CM_TransformedBoxTrace( "), routine(cm, "void CM_Cod1NativeTransformedBoxTrace("),
               routine(sv, "qboolean    SV_EntityContact(")]
    return FIXTURE.replace("@CM@", "\n".join(core)).replace("@CONTACT@", "\n".join(contact))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--asan", action="store_true")
    parser.add_argument("--main", type=Path, help="read Carride and, if installed, Dawnville from local PK3 files")
    args = parser.parse_args()
    maps = {}
    if args.main:
        for pk in sorted(args.main.glob("*.pk3"), reverse=True):
            with zipfile.ZipFile(pk) as package:
                files = {path.lower(): path for path in package.namelist()}
                for key in ("maps/carride.bsp", "maps/dawnville.bsp"):
                    if key not in maps and key in files:
                        maps[key] = package.read(files[key])
                if len(maps) == 2:
                    break
        assert "maps/carride.bsp" in maps
        assert all(b[:8] == b"IBSP" + struct.pack("<I", 59) for b in maps.values())
    overlay = OVER
    with tempfile.TemporaryDirectory() as work:
        d = Path(work)
        (d / "v59").mkdir()
        for folder in (ROOT / "src/qcommon", overlay / "qcommon"):
            for pattern in ("cod1*.h", "v59/*.h", "v59/*.inc", "v59/*.c"):
                for src in folder.glob(pattern):
                    (d / src.relative_to(folder)).write_bytes(src.read_bytes())
        (d / "contact.c").write_text(fixture(), encoding="utf-8")
        flags = ["/Od", "/fsanitize=address", "/Zi"] if args.asan else ["/O2"]
        subprocess.run(["cl", "/nologo", "/W3", "/MT", "/std:c11", "/fp:strict", "/DWIN32",
                        "/D_CRT_SECURE_NO_WARNINGS", "/I.", "/I" + str(ROOT / "src/qcommon/v59"),
                        "/I" + str(ROOT / "src/game"), *flags, "contact.c",
                        *sorted((d / "v59").glob("*.c")), "/link", "/incremental:no"], check=True, cwd=d)
        data = b"".join(struct.pack("<I", len(b)) + b for b in
                        (maps.get("maps/carride.bsp", b""), maps.get("maps/dawnville.bsp", b"")))
        subprocess.run([d / "contact.exe"], cwd=d, check=True, input=data)


if __name__ == "__main__":
    main()
