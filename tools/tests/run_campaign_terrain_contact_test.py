"""Trace world and inline V59 edges through the server and GAME route checks."""
import argparse
from pathlib import Path
import subprocess
import tempfile


ROOT = Path(__file__).resolve().parents[2]
FIXTURE = r"""
#include <assert.h>
#include <float.h>
#include "v59/v59_internal.h"
#include "bg_cod1_path_reachable.h"

enum {ENTITYNUM_WORLD=1022, ENTITYNUM_NONE=1023, COD1_SPATIAL_OK=1,
      COD1_SPATIAL_INVALID=-1,COD1_SPATIAL_UNAVAILABLE=-2,MAX_INLINE_MODELS=510,
      MAX_CLIENTS=128,MESH_SLOT=MAX_CLIENTS+1,SVF_CAPSULE=512,COD1_SPATIAL_NATIVE_CAPSULE_FLAG=4,
      COD1_SPATIAL_NATIVE_DOBJ_FLAG=8};
typedef struct {
 float fraction,endpos[3];
 struct {float normal[3],dist;} plane;
 int startsolid,allsolid,contents,entityNum;
} trace_t;
typedef struct {
 struct {float currentOrigin[3],currentAngles[3],mins[3],maxs[3];int svFlags,bmodel,linked,contents;} r;
 struct {int number,modelindex;} s;
 int inuse;
} gentity_t,sharedEntity_t;
static gentity_t g_entities[ENTITYNUM_WORLD];
#include "g_cod1_mesh_contact.h"
typedef struct {float start[3],end[3],mins[3],maxs[3];int passEntity[2];uint32_t contentsMask;} cod1SpatialTraceQuery_t;
typedef struct {int sentient,pass;} C1MayMoveHit;
static v59_context*ctx;
static trace_t last;
static int queries,fault,includeMesh,brushOnly;
typedef int clipHandle_t,cod1LocationPart_t,qboolean;
typedef struct {int count,slots[1];uint32_t mask;const float*mins,*maxs;} cod1SpatialArea_t;
static struct {int active,hasDObj,flags;} cod1SpatialActors[ENTITYNUM_WORLD];
static const float vec3_origin[3];
#define VectorCompare(a,b) (!memcmp(a,b,12))
#define CM_TempBoxModelContents(...) (abort(),0)
#define CM_NumInlineModels() 2
#define CM_InlineModel(i) (i)
#define CM_Cod1InlineBrushModel(i) brushOnly
#define C1PC_MovingBoxTrace(...) (abort(),0)
#define CS_TableReady() 1
#define CM_HasV59() 1
#define sv_numworldSectors 1
#define CS_Passes(p) ((p)[0]==ENTITYNUM_NONE&&(p)[1]==ENTITYNUM_NONE)
#define CS_Area_r(s,a,k) ((a)->count=includeMesh,(a)->slots[0]=MESH_SLOT,COD1_SPATIAL_OK)
#define SV_GentityNum(slot) (g_entities+(slot))
#define CS_Ignored(x,y,z) 0
#define CS_Contents(x,y,z) (*(z)=(y)->r.contents,COD1_SPATIAL_OK)
#define CS_LocationTarget(...) (abort(),0)
#define CS_PointMissesArea(...) (abort(),0)
#define Com_Printf(...) ((void)0)
static int nativeTrace(trace_t*t,const float*a,const float*b,const float*lo,const float*hi,
 int id,uint32_t mask,int capsule){
 v59_hit h;
 assert(capsule&&!v59_query(ctx,a,b,lo,hi,mask,id,1));v59_read_hit(ctx,&h);
 memset(t,0,sizeof(*t));t->fraction=h.fraction;t->startsolid=h.startsolid;t->allsolid=h.allsolid;
 t->contents=h.contents;t->entityNum=h.fraction<1||h.startsolid||h.allsolid?ENTITYNUM_WORLD:ENTITYNUM_NONE;
 memcpy(t->plane.normal,h.normal,12);memcpy(t->endpos,h.end,12);return 1;
}
#define CM_Cod1NativeWorldTrace(t,a,b,lo,hi,mask,cap) nativeTrace(t,a,b,lo,hi,0,mask,cap)
#define CM_Cod1NativeTransformedBoxTrace(t,a,b,lo,hi,id,mask,o,r,c) nativeTrace(t,a,b,lo,hi,id,mask,c)

@SERVER@

static void ActorRouteQuery(cod1SpatialTraceQuery_t*q,const float*a,const float*b,const float*mi,const float*ma){
 memcpy(q->start,a,12);memcpy(q->end,b,12);memcpy(q->mins,mi,12);memcpy(q->maxs,ma,12);
 q->passEntity[0]=q->passEntity[1]=ENTITYNUM_NONE;
}
static int ActorMayMoveHit(int slot,int pass,C1MayMoveHit*out){
 assert(slot==MESH_SLOT&&pass==2047);
 memset(out,0,sizeof(*out));return 1;
}
static int trap_Cod1SpatialCapsuleTrace(cod1SpatialTraceQuery_t*q,trace_t*t){
 int worldOnly=1,status=CS_QueryTrace(t,q->start,q->end,q->mins,q->maxs,q->passEntity,
  q->contentsMask,1,0,0,NULL,0,NULL,ENTITYNUM_NONE,&worldOnly);
 assert(worldOnly==!includeMesh);
 queries++;if(status==COD1_SPATIAL_OK)last=*t;
 return status;
}

@GAME@

static int current(void*u){return u==ctx;}
static int trace(void*u,int capsule,const float*a,const float*b,const float*lo,const float*hi,
 int pass,uint32_t mask,c1mmp14Trace_t*t){
 if(!ActorMapReachTrace(u,current,capsule,a,b,lo,hi,pass,mask,t))return 0;
 if(t->fraction<0)switch(fault){
  case 1:t->world=t->inlineMesh=0;break;
  case 2:t->world=2;break;
  case 3:t->sentient=1;break;
  case 4:t->allsolid=1;break;
  case 5:memset(t->normal,0,12);break;
  case 6:t->fraction=nextafterf(-C1_V59_MESH_EPSILON,-1.f);break;
  case 7:t->end[1]=NAN;break;
  case 8:t->fraction=NAN;break;
 }
 return 1;
}
static void validate(int mesh){
 trace_t v=last;
 float sample=-1;
 assert(ActorDeathGroundContact(&v,1,&sample)&&sample==0&&v.fraction<0);
 assert(v.fraction>=-C1_V59_MESH_EPSILON&&v.fraction<0&&v.plane.normal[2]>.99f);
 assert(!v.allsolid&&!v.startsolid&&!CS_TraceValid(&v)&&CS_WorldTraceValid(&v,1)==!mesh);
 assert(v.entityNum==(mesh?MESH_SLOT:ENTITYNUM_WORLD)&&G_Cod1InlineMeshContact(&v,1)==mesh);
 if(mesh){
  gentity_t *ent=g_entities+MESH_SLOT,saved=*ent;
  for(int i=0;i<8;i++){
   switch(i){
    case 0:ent->r.bmodel=0;break;
    case 1:ent->r.linked=0;break;
    case 2:ent->inuse=0;break;
    case 3:ent->s.modelindex=0;break;
    case 4:ent->s.modelindex=MAX_INLINE_MODELS;break;
    case 5:ent->s.number++;break;
    case 6:ent->r.currentAngles[0]=15;break;
    case 7:ent->r.contents=2;break;
   }
   assert(!G_Cod1InlineMeshContact(&v,1)&&!ActorDeathGroundContact(&v,1,&sample));*ent=saved;
  }
  v.entityNum=ENTITYNUM_WORLD;
 }
 v.fraction=-C1_V59_MESH_EPSILON;assert(CS_WorldTraceValid(&v,1));
 assert(ActorDeathGroundContact(&v,1,&sample)&&sample==0);
 v.fraction=0.25f;assert(ActorDeathGroundContact(&v,1,&sample)&&sample==0.25f);
 v.fraction=1;assert(ActorDeathGroundContact(&v,1,&sample)&&sample==1);
 for(int i=1;i<=9;i++){
  v=last;
  switch(i){
   case 1:v.entityNum=0;break;
   case 2:v.entityNum=ENTITYNUM_NONE;break;
   case 3:v.allsolid=1;break;
   case 4:v.contents=2;break;
   case 5:memset(v.plane.normal,0,12);break;
   case 6:v.fraction=nextafterf(-C1_V59_MESH_EPSILON,-1.f);break;
   case 7:v.endpos[2]=NAN;break;
   case 8:v.fraction=INFINITY;break;
   case 9:v.plane.dist=NAN;break;
  }
  assert(!CS_WorldTraceValid(&v,1));
  assert(!ActorDeathGroundContact(&v,1,&sample)&&sample==1);
 }
}
int main(void){
 triangle tri={{0,0,1,0},{{1.f/64,0,0,0},{0,1.f/64,0,-.5f}},{-1,-1,-1},{-1,-1,-1}};
 edge line={{0,-32,0},{{1,0,0},{0,0,1}},{0,1,0},64};
 float vertices[1][3]={{0,0,0}},planes[1][4]={{1,0,0,0}};
 surface face={0,1,1,{-64,-64,-64,64,64,64},{1,1,1,0,&tri,&line,vertices}};
 material mat={0,1};
 model models[2]={0};
 node nodes[1]={{{0,-1,-1}}},leaves[1]={{{0,0,0,1}}};
 v59_world w={0};
 uint32_t ref=0;
 w.nm=w.ns=w.np=w.nn=w.nl=w.nsr=w.maxedges=w.maxvertices=w.maxdepth=1;
 w.nmodels=2;models[1].ranges[3]=1;
 gentity_t*ent=g_entities+MESH_SLOT;
 ent->inuse=ent->r.bmodel=ent->r.linked=ent->r.contents=ent->s.modelindex=1;ent->s.number=MESH_SLOT;
 w.materials=&mat;w.surfaces=&face;w.planes=planes;w.nodes=nodes;w.leaves=leaves;
 w.brushrefs=w.surfacerefs=&ref;w.models=models;
 for(int scene=0;scene<3;scene++){
 /* A shared edge must retain the world on a tie. A sole inline contact
  * must reach GAME with the actual slot and the same signed endpoint. */
 includeMesh=scene!=0;leaves[0].v[3]=scene==2?0:1;
 ctx=v59_context_create(&w);assert(ctx);
 for(int edgeCase=0;edgeCase<2;edgeCase++){
  tri.edges[1]=edgeCase?0:-1;tri.vertices[0]=edgeCase?-1:0;
  for(int j=1;j<=16;j++){
   float z=sqrtf(15.125f*15.125f-.125f*.125f)-33.f+.00003f*j;
   float a[3]={-.125f,-1,z},b[3]={-.125f,0,z};
   C1PRResult out={0},before={0};
   fault=queries=0;
   assert(C1PRApply(a,b,2047,2047,0x02824015,trace,NULL,ctx,&out)&&out.reachable&&queries==2);
   validate(scene==2);
   assert(last.endpos[2]>z&&out.end[2]==last.endpos[2]+18.f);
   before=out;
   for(fault=1;fault<=8;fault++){
    assert(!C1PRApply(a,b,2047,2047,0x02824015,trace,NULL,ctx,&out));
    assert(!memcmp(&out,&before,sizeof(out)));
   }
   if(includeMesh){
    fault=0;brushOnly=1;
    assert(!C1PRApply(a,b,2047,2047,0x02824015,trace,NULL,ctx,&out));
    assert(!memcmp(&out,&before,sizeof(out)));brushOnly=0;
   }
  }
 }
 v59_context_free(ctx);
 }
 puts("PASS 96 signed V59 edge/vertex contacts, inline ownership, world ties, invalid contacts and rejected routes");
 return 0;
}
"""


def routine(text, name):
    start = text.index("static int " + name + "(")
    return text[start:text.index("\n}", start) + 2]


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--asan", action="store_true")
    args = parser.parse_args()
    overlay = ROOT / "tools/source-revisions/campaign/src"
    server = (overlay / "server/sv_cod1_spatial.inc").read_text(encoding="utf-8")
    game = (ROOT / "src/game/gsc_host/g_cod1_actor_reacquire.inc").read_text(encoding="utf-8")
    checks = "\n".join(routine(server, name) for name in (
        "CS_Finite", "CS_Bounds", "CS_TraceValid", "CS_WorldTraceValid", "CS_TargetTrace", "CS_QueryTrace"))
    death = (ROOT / "src/game/gsc_host/g_cod1_actor_map_death.inc").read_text(encoding="utf-8")
    checks += "\n" + routine(death, "ActorDeathGroundContact")
    fixture = FIXTURE.replace("@SERVER@", checks).replace("@GAME@", routine(game, "ActorMapReachTrace"))
    with tempfile.TemporaryDirectory() as work:
        d = Path(work)
        (d / "v59").mkdir()
        for folder in (ROOT / "src/qcommon", overlay / "qcommon"):
            for pattern in ("cod1*.h", "v59/*.h", "v59/*.inc", "v59/*.c"):
                for src in folder.glob(pattern):
                    (d / src.relative_to(folder)).write_bytes(src.read_bytes())
        (d / "terrain.c").write_text(fixture, encoding="utf-8")
        flags = ["/Od", "/fsanitize=address", "/Zi"] if args.asan else ["/O2"]
        subprocess.run(["cl", "/nologo", "/W3", "/MT", "/std:c11", "/fp:strict", "/DWIN32",
                        "/D_CRT_SECURE_NO_WARNINGS", "/I.", "/I" + str(ROOT / "src/qcommon/v59"),
                        "/I" + str(ROOT / "src/game"), *flags, "terrain.c",
                        *sorted((d / "v59").glob("*.c")), "/link", "/incremental:no"], check=True, cwd=d)
        subprocess.run([d / "terrain.exe"], cwd=d, check=True)


if __name__ == "__main__":
    main()
