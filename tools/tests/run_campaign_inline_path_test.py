"""Exercise path sight on rotated models through nearest selection, SERVER and v59 CM."""
import argparse
from pathlib import Path
import subprocess
import tempfile

ROOT = Path(__file__).resolve().parents[2]
OVERLAY = ROOT / "tools/source-revisions/campaign/src"


def source(name):
    path = OVERLAY / name
    if not path.is_file():
        path = ROOT / "src" / name
    return path.read_text(encoding="utf-8")


def section(text, start, end):
    first = text.index(start)
    return text[first:text.index(end, first)]


def stage(work):
    # Compile the actual overlaid includes. The fixture provides only a tiny
    # immutable world, the shared-entity table and the synchronous trap bridge.
    for name in (
            "game/cod1_spatial.h", "game/bg_cod1_node_reachable.h",
            "game/bg_cod1_node_candidates.h", "game/bg_cod1_path_search.h", "game/g_cod1_node_tree.h",
            "qcommon/cod1_path_sight.h", "qcommon/cod1_path_inline_sight.h",
            "qcommon/cm_cod1_point_sight.h", "qcommon/cm_cod1_path_world_sight.inc",
            "qcommon/v59/v59_collision.h", "qcommon/v59/v59_internal.h",
            "qcommon/v59/v59_path_sight.h", "qcommon/v59/v59_path_mesh.h",
            "qcommon/v59/v59_path_curve.h", "qcommon/v59/v59_point_curve.h",
            "qcommon/v59/v59_point_sight.h",
            "qcommon/v59/v59_path_query.inc", "server/sv_cod1_path_sight.inc"):
        dest = work / name
        dest.parent.mkdir(parents=True, exist_ok=True)
        dest.write_text(source(name), encoding="utf-8")
    spatial = source("server/sv_cod1_spatial.inc")
    shared = (section(spatial, "typedef struct {", '#include "sv_cod1_location_trace.h"')
              + section(spatial, "static cod1SpatialActorState_t cod1SpatialActors", "int SV_Cod1SpatialArea(")
              + section(spatial, "static int CS_Ignored(", "static int CS_TraceValid("))
    (work / "server/shared.inc").write_text(shared, encoding="utf-8")
    world = source("server/sv_cod1_path_world_sight.inc")
    (work / "server/world.inc").write_text(world[:world.index("typedef struct {")], encoding="utf-8")
    route = source("game/gsc_host/g_cod1_actor_route.inc")
    (work / "game/route.inc").write_text(section(route, "static void ActorRouteQuery(", "/* 68540"),
                                          encoding="utf-8")
    (work / "inline_path.c").write_text(CHECK, encoding="utf-8")


CHECK = r"""
#include <float.h>
#include "qcommon/v59/v59_internal.h"
#include "qcommon/v59/v59_path_query.inc"
#include "game/cod1_spatial.h"
#include "game/bg_cod1_node_reachable.h"

typedef float vec3_t[3];
typedef int qboolean;
enum {qtrue=1,qfalse=0,CAPSULE_MODEL_HANDLE=510,BOX_MODEL_HANDLE=511};
enum {MAX_GENTITIES=32,ENTITYNUM_WORLD=2046,ENTITYNUM_NONE=2047,
      SVF_CAPSULE=8,SVF_NOCLIENT=4,SVF_BOT=2,SVF_CASTAI=1};
typedef struct {
 struct {int number,modelindex;} s;
 struct {
  int linked,bmodel,svFlags,contents,ownerNum;
  vec3_t mins,maxs,absmin,absmax,currentOrigin,currentAngles;
 } r;
} sharedEntity_t;
typedef struct svEntity_s {struct svEntity_s *nextEntityInWorldSector;} svEntity_t;
typedef struct worldSector_s {
 int axis;
 float dist;
 svEntity_t *entities;
 struct worldSector_s *children[2];
} worldSector_t;
static struct {sharedEntity_t *gentities;int gentitySize,num_entities;svEntity_t svEntities[MAX_GENTITIES];} sv;
static sharedEntity_t entities[2];
static worldSector_t sv_worldSectors[1];
static int sv_numworldSectors=1;
static vec3_t vec3_origin;
static v59_world world,*codWorld=&world;
static v59_context context,*codContext=&context;
static sharedEntity_t *SV_GentityNum(int i){return entities+i;}
static sharedEntity_t *SV_GEntityForSvEntity(svEntity_t *e){return entities+(e-sv.svEntities);}
static int CS_ModelLaneCurrent(int i){return 0;}
static int CM_NumInlineModels(void){return world.nmodels;}
static int CM_HasV59(void){return codWorld!=NULL;}
static int VectorCompare(const float*a,const float*b){return a[0]==b[0]&&a[1]==b[1]&&a[2]==b[2];}
#include "qcommon/cm_cod1_path_world_sight.inc"
#include "server/shared.inc"
#include "server/sv_cod1_path_sight.inc"
#include "server/world.inc"
static int traces,trapStatus;
static int trap_Cod1PathWorldSight(const cod1SpatialTraceQuery_t *q,int *out){
 ++traces;
 return trapStatus=CS_PathWorldNative(q,out);
}
#define G_Printf printf
#include "game/route.inc"
#define TEST(c) do { if(!(c)){printf("FAIL line %d: %s (trap=%d)\n",__LINE__,#c,trapStatus);return 1;} } while(0)

static brush brushes[2];
static brush_plane planes[7];
static model models[2];
static node nodes[1],leaves[1];
static uint32_t refs[1];
static unsigned char visited[2],seen[1];
static float split[1][4]={{1,0,0,0}};
static void set(float*p,float x,float y,float z){p[0]=x;p[1]=y;p[2]=z;}

static void prepare(void){
 sharedEntity_t *e=&entities[1];
 world.nmodels=2;world.models=models;world.nb=2;world.brushes=brushes;
 world.nn=world.nl=1;world.nodes=nodes;world.leaves=leaves;world.planes=split;
 world.brushrefs=world.surfacerefs=refs;
 nodes->v[1]=nodes->v[2]=-1;leaves->v[5]=1;
 models[1].ranges[4]=models[1].ranges[5]=1;
 brushes[1].n=6;brushes[1].planes=planes;brushes[1].contents=1;
 set(brushes[1].mins,-64,-2,-50);set(brushes[1].maxs,0,2,50);
 context.w=&world;context.brushseen=visited;context.surfaceseen=seen;
 sv.gentities=entities;sv.gentitySize=sizeof(*e);sv.num_entities=2;
 sv_worldSectors->axis=-1;sv_worldSectors->entities=sv.svEntities+1;
 entities[0].r.ownerNum=e->r.ownerNum=ENTITYNUM_NONE;
 e->s.number=e->s.modelindex=e->r.linked=e->r.bmodel=e->r.contents=1;
 set(e->r.currentOrigin,250,700,48);
 set(e->r.absmin,160,610,-42);set(e->r.absmax,340,790,138);
}

static int nearest(const float *a,const float *b,int expected){
 unsigned char record[116]={0};
 uint32_t order[1]={0};
 C1NTreeNode leaf={-1,0,0,1};
 C1NTree tree={1,1,order,&leaf};
 C1NRResult result={-9},before=result;
 int ok;
 record[0x24]=1;memcpy(record+0x38,b,12);
 traces=0;
 ok=C1NRNearestInner(record,sizeof(record),&tree,a,192,0xfffffffeu,64,
     NULL,NULL,0,ActorRouteSight,NULL,&result,1);
 if(expected==-2)return !ok&&traces==1&&trapStatus==COD1_SPATIAL_UNAVAILABLE&&!memcmp(&before,&result,sizeof(result));
 return ok&&result.node==expected&&result.candidates==1&&result.traces==1&&traces==1&&trapStatus==COD1_SPATIAL_OK;
}

static int pair(const float *a,const float *b,int expected){
 cod1SpatialTraceQuery_t q;
 cod1PathSightQuery_t t={0};
 sharedEntity_t before=entities[1];
 vec3_t lo={-15,-15,17},hi={15,15,72};
 int status,mask,h,out,untouched=318;
 t.version=COD1_SPATIAL_VERSION;t.bytes=sizeof(t);t.slot=1;t.expectedContents=1;
 memcpy(t.start,a,12);memcpy(t.end,b,12);
 out=untouched;status=SV_Cod1PathSight(&t,&out);
 if(expected==-2?(status!=COD1_SPATIAL_UNAVAILABLE||out!=untouched):
    (status!=COD1_SPATIAL_OK||out!=expected))return 0;
 for(mask=0;mask<2;mask++)for(h=17;h<=18;h++){
  lo[2]=(float)h;
  ActorRouteQuery(&q,a,b,lo,hi);
  if(mask)q.contentsMask=COD1_SPATIAL_FLOOR_MASK;
  out=untouched;status=CS_PathWorldNative(&q,&out);
  if(expected==-2?(status!=COD1_SPATIAL_UNAVAILABLE||out!=untouched):
     (status!=COD1_SPATIAL_OK||out!=expected))return 0;
 }
 return !memcmp(&entities[1],&before,sizeof(before));
}

int main(void){
 sharedEntity_t *e=&entities[1];
 float *angle=e->r.currentAngles;
 vec3_t a={215,661,0},b={215,739,0},c={210,664,0},d={290,664,0};
 vec3_t lo={-15,-15,17},hi={15,15,72},p;
 int out;
 cod1SpatialTraceQuery_t q;
 cod1PathSightQuery_t t={0};
 prepare();
 TEST(pair(a,b,-1)&&pair(c,d,0));
 angle[1]=90;
 TEST(nearest(a,b,0));
 TEST(nearest(c,d,-1));
 TEST(pair(a,b,0)&&pair(c,d,-1));
 angle[1]=-90;
 TEST(pair(c,d,0));
 angle[1]=260.002441f;
 set(a,211,653,0.2f);set(b,230,644,0);
 TEST(nearest(a,b,0)&&pair(a,b,0));
 set(c,210,740,0);set(d,290,740,0);
 TEST(nearest(c,d,-1)&&pair(c,d,-1));
 angle[0]=1;
 TEST(nearest(a,b,0)&&pair(a,b,0)&&nearest(c,d,-1)&&pair(c,d,-1));
 angle[0]=0;angle[2]=-1;
 TEST(pair(a,b,0)&&pair(c,d,-1));
 /* A tilted mesh cannot use the brush-only solution. Preserve outputs. */
 models[1].ranges[3]=1;
 TEST(nearest(a,b,-2)&&pair(a,b,-2));
 models[1].ranges[3]=0;
 out=999;
 TEST(!v59_path_inline_sight(&context,a,b,lo,hi,e->r.currentOrigin,angle,1,1,&out)&&out==999);
 TEST(!v59_path_inline_sight(&context,a,b,lo,hi,e->r.currentOrigin,angle,0x820011,1,(int*)angle));
 TEST(angle[2]==-1);
 angle[2]=0;angle[1]=NAN;
 TEST(pair(a,b,-2));
 angle[1]=1000001.0f;
 TEST(pair(a,b,-2));
 angle[1]=90;
 t.version=COD1_SPATIAL_VERSION;t.bytes=sizeof(t);t.slot=1;
 memcpy(t.start,a,12);memcpy(t.end,b,12);out=710;
 TEST(SV_Cod1PathSight(&t,&out)==COD1_SPATIAL_STALE&&out==710);
 t.expectedContents=1;t.actor.generation=1;
 TEST(SV_Cod1PathSight(&t,&out)==COD1_SPATIAL_STALE&&out==710);
 e->s.modelindex=2;
 ActorRouteQuery(&q,a,b,lo,hi);
 TEST(CS_PathWorldNative(&q,&out)==COD1_SPATIAL_INVALID&&out==710);
 e->s.modelindex=1;
 /* A world obstruction wins before an unavailable second target. */
 models[1].ranges[3]=1;
 brushes[0].n=6;brushes[0].contents=1;
 set(brushes[0].mins,190,630,-40);set(brushes[0].maxs,270,720,90);
 angle[0]=1;
 TEST(CS_PathWorldNative(&q,&out)==COD1_SPATIAL_OK&&out==1);
 brushes[0].contents=0;q.passEntity[1]=1;
 TEST(CS_PathWorldNative(&q,&out)==COD1_SPATIAL_OK&&!out);
 q.passEntity[1]=ENTITYNUM_NONE;q.passEntity[0]=0;e->r.ownerNum=0;
 TEST(CS_PathWorldNative(&q,&out)==COD1_SPATIAL_OK&&!out);
 e->r.ownerNum=ENTITYNUM_NONE;angle[0]=0;
 models[1].ranges[3]=0;
 /* A bevel must use capsule support, not box support. Local (13,13)
  * is outside radius 15 but within an axis-aligned 15 by 15 corner. */
 set(brushes[1].mins,-32,-32,-32);set(brushes[1].maxs,32,32,32);
 brushes[1].n=7;set(planes[6].n,0.70710678f,0.70710678f,0);
 set(p,237,713,3);
 TEST(pair(p,p,0));
 TEST(CM_Cod1BoxSight(p,p,lo,hi,e->r.currentOrigin,angle,1,q.contentsMask,&out)&&out==2);
 set(p,242,708,3);
 TEST(pair(p,p,-1));
 /* A sloped plane also consumes the vertical half-segment. */
 set(planes[6].n,0.6f,0,0.8f);set(p,250,730,9);
 TEST(pair(p,p,-1));
 set(p,250,730,16);
 TEST(pair(p,p,0));
 /* At the origin, the +45 roll cancels the support along (0,1,1).
  * Opposite roll puts a full half-segment along the same normal. */
 set(planes[6].n,0,.70710677f,.70710677f);planes[6].d=-18;
 set(p,250,700,3);set(angle,0,0,45);
 TEST(pair(p,p,0));
 angle[2]=-45;
 TEST(pair(p,p,-1));
 /* Pitch takes height from Z and puts it along X. */
 brushes[1].n=6;
 set(brushes[1].mins,-20,-20,-20);set(brushes[1].maxs,20,20,20);
 set(angle,90,0,0);set(p,250,700,-36);
 TEST(pair(p,p,-1));
 set(p,289,700,3);
 TEST(pair(p,p,0));
 /* A sight ending exactly on the plane does not enter. Check both
  * sides inside the movement trace's 0.125-unit bias. */
 set(angle,0,0,180);set(a,200,700,3);set(b,214.95f,700,3);
 TEST(pair(a,b,0));
 b[0]=215;TEST(pair(a,b,0));
 b[0]=215.05f;TEST(pair(a,b,-1));
 e->r.bmodel=0;e->r.svFlags=SVF_CAPSULE;
 TEST(pair(a,b,-2));
 puts("PASS nearest + target/world path sight with yaw, pitch, signed roll, both hulls and masks, bevels and exclusions");
 return 0;
}
"""


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--asan", action="store_true")
    args = parser.parse_args()
    with tempfile.TemporaryDirectory() as temp:
        path = Path(temp)
        stage(path)
        flags = ["/Od", "/fsanitize=address", "/Zi"] if args.asan else ["/O2"]
        subprocess.run(["cl", "/nologo", "/W3", "/MT", "/std:c11", "/fp:precise", *flags,
                        "inline_path.c", "/link", "/incremental:no"], check=True, cwd=path)
        subprocess.run([path / "inline_path.exe"], check=True, cwd=path)


if __name__ == "__main__":
    main()
