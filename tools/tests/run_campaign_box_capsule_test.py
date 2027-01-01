"""Compare moving non-locational targets with the V59 six axial brush clipper."""
import argparse
from pathlib import Path
import subprocess
import tempfile

ROOT = Path(__file__).resolve().parents[2]
FIXTURE = r"""
#include <assert.h>
#include <stdint.h>
#include <float.h>
#include <math.h>
#include <string.h>
#include "v59/v59_internal.h"
#include "cod1_world_contact.h"
/* comparator */
typedef int clipHandle_t;
typedef unsigned char byte;
typedef struct {float normal[3],dist;byte type,signbits;} plane_t;
typedef struct {float fraction,endpos[3];int startsolid,allsolid,contents,entityNum;plane_t plane;} trace_t;
typedef struct {
 struct {float currentOrigin[3],currentAngles[3],mins[3],maxs[3];int svFlags,bmodel;} r;
 struct {int modelindex;} s;
} sharedEntity_t;
static struct {int active,flags,hasDObj;} cod1SpatialActors[2];
static const float vec3_origin[3];
enum {SVF_CAPSULE=512,COD1_SPATIAL_NATIVE_CAPSULE_FLAG=4,COD1_SPATIAL_NATIVE_DOBJ_FLAG=8,
      COD1_SPATIAL_OK=1,COD1_SPATIAL_INVALID=-1,COD1_SPATIAL_UNAVAILABLE=-2,
      ENTITYNUM_WORLD=2046,ENTITYNUM_NONE=2047,MAX_INLINE_MODELS=510,qtrue=1};
#define VectorCompare(a,b) ((a)[0]==(b)[0]&&(a)[1]==(b)[1]&&(a)[2]==(b)[2])
#define CM_TempBoxModelContents(a,b,c,d) 1
#define CM_NumInlineModels() 4
#define CM_InlineModel(i) (i)
#define CM_Cod1InlineBrushModel(i) ((i)==2)
static int transformed;
#define CM_Cod1NativeTransformedBoxTrace(tr,a,b,lo,hi,id,mask,o,r,c) do { \
 assert((id)==2&&(c)&&(r)[2]);memset(tr,0,sizeof(*(tr)));(tr)->fraction=1;transformed++; \
} while(0)
#include "cod1_point_capsule.h"
/* target */
static sharedEntity_t ent={{{-881.086f,4760.73f,-7.91026f},{0,0,0},{-15,-15,-24},{15,15,48},SVF_CAPSULE,0}};
static unsigned cases,hits,solid;
static trace_t check(const float a[3],const float b[3],const float lo[3],const float hi[3]){
 const int mask=0x0280e091,contents=0x02000000;
 trace_t hit={0};trace_work t={0};brush_plane planes[6]={0};brush shape={0};
 material mat={0};v59_world world={0};
 world.materials=&mat;shape.planes=planes;shape.n=6;shape.contents=contents;t.fraction=1;
 assert(CS_TargetTrace(&hit,0,&ent,a,b,lo,hi,mask,0,contents,0)==COD1_SPATIAL_OK);
 for(int k=0;k<3;k++){
  float off=fm(fa(lo[k],hi[k]),.5f);
  float center=fm(fa(ent.r.mins[k],ent.r.maxs[k]),.5f);
  t.start[k]=fs(fs(fa(a[k],off),ent.r.currentOrigin[k]),center);
  t.end[k]=fs(fs(fa(b[k],off),ent.r.currentOrigin[k]),center);
  t.extents[k]=k==2?36.f:15.f;
  for(int n=0;n<2;n++){
   brush_plane *s=planes+k+3*n;
   s->bound=fs(n?hi[k]:lo[k],off);s->axis=k;s->n[k]=s->sign=n?1.f:-1.f;
  }
 }
 brush_sweep(&world,&shape,&t);
 assert(hit.fraction==t.fraction&&hit.contents==(int)t.contents);
 assert(hit.startsolid==t.startsolid&&hit.allsolid==t.allsolid);
 for(int k=0;k<3;k++){
  assert(hit.plane.normal[k]==t.normal[k]);
  assert(hit.endpos[k]==fa(a[k],fm(t.fraction,fs(b[k],a[k]))));
  if(t.normal[k])assert(hit.plane.dist==(ent.r.currentOrigin[k]+
   (k==2?12:0)+t.normal[k]*t.extents[k])*t.normal[k]);
 }
 cases++;hits+=t.fraction<1;solid+=t.startsolid;
 return hit;
}
static uint32_t seed=171;
static float next(void){seed=1664525u*seed+1013904223u;return (int)(seed>>16)*(1.f/512)-64;}
int main(void){
 float a[3]={-920.137f,4801.65f,33.8594f},b[3]={-896.706f,4777.1f,8.09855f};
 float lo[3]={-1,-1,-1},hi[3]={1,1,1};
 trace_t hit=check(a,b,lo,hi);
 assert(hit.fraction==1&&!hit.startsolid);
 hi[2]=6.875f;
 assert(check(a,b,lo,hi).fraction==1);
 b[1]=4776.35f;
 assert(check(a,b,lo,hi).fraction<1);
 for(int k=0;k<3;k++)ent.r.currentOrigin[k]=0;
 float left[3]={-50,16,0},right[3]={50,16,0},center[3]={0,0,0},top[3]={0,0,55};
 assert(check(left,right,lo,hi).fraction==33.875f/100);
 assert(check(left,right,vec3_origin,vec3_origin).fraction==1);
 assert(check(center,top,lo,hi).startsolid);
 assert(check(center,hi,lo,hi).allsolid);
 assert(check(top,center,lo,hi).plane.normal[2]==1);
 top[2]=-70;
 assert(check(top,center,lo,hi).fraction==(70-24-6.875f-.125f)/70);
 assert(CS_TargetTrace(&hit,0,&ent,a,a,lo,hi,1,0,1,0)==COD1_SPATIAL_UNAVAILABLE);
 ent.r.svFlags=0;cod1SpatialActors[0].active=cod1SpatialActors[0].hasDObj=1;
 cod1SpatialActors[0].flags=COD1_SPATIAL_NATIVE_CAPSULE_FLAG|COD1_SPATIAL_NATIVE_DOBJ_FLAG;
 assert(CS_TargetTrace(&hit,0,&ent,a,b,center,center,1,0,1,1)==COD1_SPATIAL_UNAVAILABLE);
 assert(CS_TargetTrace(&hit,0,&ent,a,b,lo,hi,1,0,1,1)==COD1_SPATIAL_OK);
 ent.r.bmodel=1;ent.s.modelindex=1;ent.r.currentAngles[2]=1;
 assert(CS_TargetTrace(&hit,0,&ent,a,b,lo,hi,1,1,1,0)==COD1_SPATIAL_UNAVAILABLE);
 assert(CS_TargetTrace(&hit,0,&ent,a,b,center,center,1,1,1,0)==COD1_SPATIAL_UNAVAILABLE);
 ent.s.modelindex=2;
 assert(CS_TargetTrace(&hit,0,&ent,a,b,hi,hi,1,1,1,0)==COD1_SPATIAL_UNAVAILABLE);
 for(int j=0;j<3;j++){
  float flat[3]={hi[0],hi[1],hi[2]};
  flat[j]=lo[j];
  assert(CS_TargetTrace(&hit,0,&ent,a,b,lo,flat,1,1,1,0)==COD1_SPATIAL_UNAVAILABLE);
 }
 assert(!transformed&&CS_TargetTrace(&hit,0,&ent,a,b,lo,hi,1,1,1,0)==COD1_SPATIAL_OK&&transformed==1);
 assert(CS_TargetTrace(&hit,0,&ent,a,b,center,center,0x820011,1,1,0)==COD1_SPATIAL_OK&&transformed==2);
 assert(CS_TargetTrace(&hit,0,&ent,a,a,center,center,0x820011,1,1,0)==COD1_SPATIAL_OK&&transformed==3);
 ent.r.bmodel=ent.s.modelindex=0;ent.r.currentAngles[2]=0;
 for(int j=0;j<8000;j++){
  for(int k=0;k<3;k++){
   ent.r.currentOrigin[k]=next()*75;
   a[k]=ent.r.currentOrigin[k]+next();
   b[k]=ent.r.currentOrigin[k]+next();
   lo[k]=-fabsf(next())/8;hi[k]=fabsf(next())/4;
  }
  check(a,b,lo,hi);check(a,b,vec3_origin,vec3_origin);
 }
 assert(hits>500&&solid>100);
 printf("PASS V59 compared %u sweeps, %u hits, %u initial overlaps, bunker and stationary controls\n",
        cases,hits,solid);
 return 0;
}
"""


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--asan", action="store_true")
    args = parser.parse_args()
    flags = ["/Od", "/Zi", "/fsanitize=address"] if args.asan else ["/O2"]
    src = (ROOT / "tools/source-revisions/campaign/src/server/sv_cod1_spatial.inc").read_text(encoding="utf-8")
    cm = ROOT / "src/qcommon"
    narrow = (cm / "v59/v59_narrow.c").read_text(encoding="utf-8")
    ref = narrow[narrow.index("static void brush_sweep("):narrow.index("static int plane_inside(")]
    parts = []
    for name in ("CS_Finite", "CS_Bounds", "CS_TraceValid", "CS_WorldTraceValid", "CS_TargetTrace"):
        a = src.index("static int " + name + "(")
        parts.append(src[a:src.index("\n}", a) + 2])
    code = FIXTURE.replace("/* comparator */", ref).replace("/* target */", "\n".join(parts))
    with tempfile.TemporaryDirectory() as temp:
        path = Path(temp)
        (path / "work.c").write_text(code, encoding="utf-8")
        subprocess.run(["cl", "/nologo", "/std:c11", "/MT", "/W2", "/fp:precise",
                        "/I" + str(cm), *flags, "work.c", "/link", "/incremental:no"], cwd=path, check=True)
        subprocess.run([path / "work.exe"], cwd=path, check=True)


if __name__ == "__main__":
    main()
