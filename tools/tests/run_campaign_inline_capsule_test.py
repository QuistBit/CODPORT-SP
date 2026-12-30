"""Exercise stationary inline capsules through SP server, CM and the v59 brush kernel."""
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
static void CI_TraceSurface(trace_t*t,int n){abort();}
static int CM_V59SurfaceFlags(unsigned n){assert(!n);return 0;}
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
 assert(!geometryOnly&&!nativeRaw&&capsule&&sphere->use&&id>0&&mask==-1);
 assert(!memcmp(start,end,12));
 assert(CM_TraceV59Internal(tr,start,end,mins,maxs,id,mask,capsule,sphere,1));
}
static int SV_ClipHandleForEntity(const sharedEntity_t*e){return e->id;}
@CONTACT@
static int calls;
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
static void synthetic(void){
 v59_world w={0};
 model models[3]={0};
 brush b={0};
 brush_plane planes[7]={0};
 vec3_t lo={-1,-1,-5},hi={1,1,5},axis={0,0,4},c={0,0,0};
 w.nmodels=3;w.models=models;w.nb=1;w.brushes=&b;
 models[1].ranges[5]=1;models[2].ranges[3]=1;
 b.n=7;b.planes=planes;b.contents=1;
 for(int k=0;k<3;++k){b.mins[k]=-10;b.maxs[k]=10;}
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
 /* A sweep or surface still needs a different kernel. */
 assert(!CM_TraceV59Internal(&tr,c,lo,lo,hi,1,-1,1,&tilted,1));
 assert(!CM_TraceV59Internal(&tr,c,c,lo,hi,2,-1,1,&tilted,1));
 assert(tiltedFallbacks==2&&fallbackQueries==2&&warnings==1);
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
 }
 v59_context_free(codContext);v59_free(codWorld);free(mem);
}
int main(void){
 unsigned n=0;
 _setmode(_fileno(stdin),_O_BINARY);
 assert(fread(&n,4,1,stdin)==1);
 synthetic();
 if(n)local_map(n);
 assert(!shapeFallbacks&&tiltedFallbacks==2&&fallbackQueries==2&&nativeQueries==(unsigned)calls);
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
            routine(main, "static qboolean CM_TraceV59Internal(")]
    contact = [routine(cm, "static void CM_TransformedBoxTraceInternal("),
               routine(cm, "void CM_TransformedBoxTrace( "), routine(sv, "qboolean    SV_EntityContact(")]
    return FIXTURE.replace("@CM@", "\n".join(core)).replace("@CONTACT@", "\n".join(contact))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--asan", action="store_true")
    parser.add_argument("--main", type=Path, help="read Carride from local original PK3 files")
    args = parser.parse_args()
    bsp = b""
    if args.main:
        for pk in sorted(args.main.glob("*.pk3"), reverse=True):
            with zipfile.ZipFile(pk) as package:
                files = {path.lower(): path for path in package.namelist()}
                if "maps/carride.bsp" in files:
                    bsp = package.read(files["maps/carride.bsp"])
                    break
        assert bsp[:8] == b"IBSP" + struct.pack("<I", 59)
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
        subprocess.run([d / "contact.exe"], cwd=d, check=True, input=struct.pack("<I", len(bsp)) + bsp)


if __name__ == "__main__":
    main()
