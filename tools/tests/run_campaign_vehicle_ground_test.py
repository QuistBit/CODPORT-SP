"""Exercise vehicle suspension with measured contacts and V59 wheel rays."""
import argparse
from pathlib import Path
import subprocess
import tempfile

ROOT = Path(__file__).resolve().parents[2]
GAME = ROOT / "tools/source-revisions/campaign/src/game"

FIXTURE = r"""
#include <assert.h>
#include <stdio.h>
#include "bg_cod1_vehicle14.h"
#include "bg_cod1_vehicle_ground14.h"
#include "bg_cod1_vehicle_frame14.h"
#include "v59/v59_internal.h"

static v59_hit ray(v59_context *ctx, int id, const float *a, const float *b,
                   unsigned mask, float limit) {
    const float zero[3]={0};
    v59_hit hit;
    assert(!v59_query(ctx,a,b,zero,zero,mask,id,limit));
    v59_read_hit(ctx,&hit);
    assert(!hit.startsolid&&!hit.allsolid);
    return hit;
}

/* A drivable one-sided patch over a lower, solid brush. The last border
 * points back through the face, as in the actual patch builder. */
static void road(void) {
    material mat[2]={{3u<<20,0x200},{6u<<20,1}};
    brush_plane sides[6]={0};
    brush lower={0x200,{-256,-256,-80},{256,256,-64},6,sides};
    curve_plane planes[5]={{{0,0,1,32}},{{1,0,0,64}},{{1,0,0,-64}},
                           {{0,1,0,64}},{{0,1,0,-64}}};
    facet face={0,5,{1,2,3,4,0},{0,1,0,1,1}};
    surface patch={1,0,1,{-80,-80,-64,80,80,96},{0},{5,1,planes,&face}};
    float split[1][4]={{1,0,0,0}};
    node nodes[1]={{{0,-1,-1}}},leaves[1]={{{0,0,0,1,0,1}}};
    model models[2]={0};
    uint32_t ref=0;
    v59_world w={0};
    v59_context *ctx;
    C1V14Record vehicle={0};
    float a[3]={0,0,96},b[3]={0,0,-224},p[4][3];
    float lo[3]={-1,-1,0},hi[3]={1,1,2};
    v59_hit hit;
    int block=0;
    for (int i=0;i<6;i++) {
        int k=i/2;
        sides[i].axis=k;
        sides[i].n[k]=sides[i].sign=(i&1)?1.0f:-1.0f;
        sides[i].bound=(i&1)?lower.maxs[k]:lower.mins[k];
    }
    w.nm=w.nmodels=2;w.nb=w.ns=w.np=w.nn=w.nl=w.nbr=w.nsr=w.maxdepth=1;
    models[1].ranges[3]=1;
    w.materials=mat;w.brushes=&lower;w.surfaces=&patch;w.planes=split;
    w.nodes=nodes;w.leaves=leaves;w.brushrefs=w.surfacerefs=&ref;w.models=models;
    ctx=v59_context_create(&w);assert(ctx);
    for (int i=0;i<4;i++) {
        a[0]=b[0]=(i&2)?-48.0f:48.0f;
        a[1]=b[1]=(i&1)?-32.0f:32.0f;
        assert(v59_point_sight(ctx,a,b,1,0,&block)&&block==2);
        hit=ray(ctx,0,a,b,0x211,1);
        assert(hit.end[2]==32.125f&&hit.normal[2]==1&&hit.contents==1);
        assert(hit.surface_flags==mat[1].flags);
        vehicle.wheelB[i]=32.125f;
        assert(C1VW14_Contact(&vehicle,0,i,1,hit.end,hit.fraction,hit.surface_flags,p[i]));
        assert(vehicle.wheelA[i]==0&&vehicle.wheelSurface[i]==6&&p[i][2]==32.125f);
    }
    assert(ray(ctx,1,a,b,1,1).end[2]==32.125f);
    assert(ray(ctx,0,a,b,0x200,1).end[2]==-63.875f);
    assert(ray(ctx,0,a,b,0x211,.1f).fraction==.1f);
    assert(ray(ctx,0,b,a,1,1).fraction==1); /* back face */
    assert(!v59_query(ctx,a,b,lo,hi,0x211,0,1));v59_read_hit(ctx,&hit);
    assert(hit.end[2]==32.125f);
    assert(!v59_query_box(ctx,a,b,lo,hi,0x211,0,1));v59_read_hit(ctx,&hit);
    assert(hit.end[2]==32.125f);
    a[0]=b[0]=68; /* inside broad bounds, beyond the real edge */
    hit=ray(ctx,0,a,b,0x211,1);
    assert(hit.end[2]==-63.875f&&hit.surface_flags==mat[0].flags);
    assert(C1VW14_Contact(&vehicle,0,0,1,hit.end,hit.fraction,hit.surface_flags,p[0]));
    assert(vehicle.wheelA[0]==-40&&p[0][2]==30.125f);
    a[0]=b[0]=-68;
    assert(ray(ctx,0,a,b,1,1).fraction==1);
    b[0]=0;
    assert(ray(ctx,0,a,b,1,1).end[2]==32.125f); /* crosses inward border first */
    a[0]=0;a[2]=32.0625f;
    assert(ray(ctx,0,a,b,1,1).fraction==0);
    a[2]=31;
    assert(ray(ctx,0,a,b,0x211,1).end[2]==-63.875f);
    a[2]=96;
    planes[0].p[0]=.6f;planes[0].p[2]=.8f;
    hit=ray(ctx,0,a,b,0x211,1);
    assert(hit.normal[0]==.6f&&hit.normal[2]==.8f&&fabsf(hit.end[2]-40.15625f)<.0001f);
    v59_context_free(ctx);
}

static void contacts(void){
    C1V14Record r={0};
    float hit[3]={24,48,100},p[3];
    for(unsigned i=0;i<4;i++){
        hit[2]=100;
        assert(C1VW14_Contact(&r,0,i,0,hit,0.5f,6u<<20,p));
        assert(p[2]==100 && r.wheelB[i]==100 && !r.wheelA[i] && r.wheelSurface[i]==6);
        hit[2]=30;
        assert(C1VW14_Contact(&r,0,i,1,hit,0.75f,10u<<20,p));
        assert(p[2]==98 && r.wheelA[i]==-40 && r.wheelSurface[i]==10);
        assert(C1VW14_Contact(&r,0,i,1,hit,1.0f,10u<<20,p));
        assert(p[2]==94 && r.wheelA[i]==-80 && !r.wheelSurface[i]);
        hit[2]=130;
        assert(C1VW14_Contact(&r,0,i,1,hit,0.1f,13u<<20,p));
        assert(p[2]==130 && !r.wheelA[i] && r.wheelSurface[i]==13 && p[0]==24 && p[1]==48);
    }
    assert(!C1VW14_Contact(&r,0,4,0,hit,0,0,p));
    assert(!C1VW14_Contact(&r,0,1,0,hit,-1,0,p));
    assert(!C1VW14_Contact(&r,0,1,0,hit,NAN,0,p));
    hit[1]=INFINITY;
    assert(!C1VW14_Contact(&r,0,0,0,hit,0.5f,0,p));
}

static void planes(void){
    float p[4][3]={{60,32,8},{60,-32,8},{-60,32,8},{-60,-32,8}};
    float axis[3][3]={{1,0,0},{0,1,0},{0,0,1}};
    float h,origin[3]={12,-6,-5};
    for(int a=-16;a<=16;a++)for(int b=-16;b<=16;b++){
        float x=a/64.0f,y=b/64.0f;
        for(int i=0;i<4;i++) p[i][2]=8+x*p[i][0]+y*p[i][1];
        axis[0][0]=1;axis[0][1]=axis[0][2]=0;
        assert(C1VW14_Plane(p,0,10,origin,axis,&h));
        assert(fabs(h-(8+x*12-y*6))<0.00005);
        assert(fabs(axis[0][2]-axis[0][0]*x-axis[0][1]*y)<0.00001);
        assert(fabs(axis[1][2]-axis[1][0]*x-axis[1][1]*y)<0.00001);
    }
    p[0][2]=p[3][2]=0;p[1][2]=p[2][2]=16;
    assert(C1VW14_Plane(p,0,10,origin,axis,&h) && h==6);
    assert(C1VW14_Plane(p,0,20,origin,axis,&h) && h==0);
    memset(p,0,sizeof(p));
    assert(!C1VW14_Plane(p,0,10,origin,axis,&h));
}

/* Synthetic, oblique axle with asymmetric heights. The reference stores
 * the squared length and the first wheel's two lateral products as floats. */
static void oblique(void){
    float p[4][3]={{-1052.09839f,694.538269f,9.74789715f},
                   {-1112.73413f,629.491699f,-8.98200607f},
                   {-1180.76001f,814.47522f,-46.5186272f},
                   {-1241.39575f,749.42865f,-4.1973877f}};
    float origin[3]={-1146.74707f,721.983459f,-17.6062603f},h;
    float axis[3][3]={{0.731472611f,-0.681870818f,0}};
    float expected[2][3]={{0.73676753f,-0.66099745f,0.142323375f},
                         {0.67595005f,0.725121081f,-0.131494969f}};
    assert(C1VW14_Plane(p,0,13.0325947f,origin,axis,&h));
    assert(h==2.77525663f && !memcmp(axis,expected,sizeof(expected)));
}

static void middle(void){
    float p[6][3]={{60,32,8},{60,-32,8},{-60,32,8},{-60,-32,8},{0,32,8},{0,-32,8}};
    float axis[3][3]={{1,0,0},{0,1,0},{0,0,1}},h,origin[3]={12,-6,-5};
    C1V14Record v={0};
    for(int a=-31;a<=31;a++)for(int b=-31;b<=31;b++){
        float peak=(float)(a>b?a:b);
        float left[3]={0,32,8.0f+a},right[3]={0,-32,8.0f+b};
        assert(C1VW14_Contact(&v,1,4,0,left,0.5f,6u<<20,p[4]));
        assert(C1VW14_Contact(&v,1,5,0,right,0.25f,10u<<20,p[5]));
        assert(v.wheelSurface[4]==6&&v.wheelSurface[5]==10);
        assert(C1VW14_Plane(p,1,7,origin,axis,&h)&&h==8+(peak>7?peak-7:0));
        assert(axis[0][0]==1&&axis[1][1]==1&&axis[0][2]==0&&axis[1][2]==0);
        assert(C1VW14_Plane(p,0,7,origin,axis,&h)&&h==8);
    }
    assert(!C1VW14_Contact(&v,1,6,0,origin,0,0,p[4]));
    assert(!C1VW14_Contact(&v,2,0,0,origin,0,0,p[4]));
    assert(!C1VW14_Plane(p,2,7,origin,axis,&h));
    p[5][2]=NAN;
    assert(!C1VW14_Plane(p,1,7,origin,axis,&h)&&C1VW14_Plane(p,0,7,origin,axis,&h));
}
static void frames(void){
    float zero[3]={0},a[3]={10,0,-10};
    int children[2]={2047,2047};
    C1V14Definition d={0};
    C1V14Record r,f;
    C1VC14Result ev;
    assert(C1V14_RecordInit(89,0,zero,zero,children,&r));
    d.textureScroll=d.steerWheels=1;d.engineSoundSpeed=176;
    assert(C1VF14_Frame(NULL,0,&d,&r,0,1,0,&f,&ev));
    assert(!ev.count && !ev.speed && f.nodeIndex==-1);
    f.angles[1]=15;
    assert(C1VW14_Settle(&f,a,48,1));
    assert(f.origin[2]==48 && f.oldOrigin[2]==48 && f.angles[1]==15);
    assert(f.angles[0]>2.99f && f.angles[0]<=3.0f && f.angles[2]==-f.angles[0]);
    assert(!memcmp(f.oldAngles,f.angles,sizeof(f.angles)));
    assert(C1VF14_Frame(NULL,0,&d,&f,0,0,0,&r,&ev));
    assert(C1VW14_Settle(&r,a,40,0) && r.oldOrigin[2]==48);
    d.type=1;
    assert(C1VF14_Frame(NULL,0,&d,&r,0,1,0,&f,&ev));
    d.type=-1;
    assert(!C1VF14_Frame(NULL,0,&d,&r,0,1,0,&f,&ev));
    d.type=2;
    assert(!C1VF14_Frame(NULL,0,&d,&r,0,1,0,&f,&ev));
    d.steerWheels=d.textureScroll=0;
    assert(C1VF14_Frame(NULL,0,&d,&r,0,1,0,&f,&ev));
    assert(f.origin[2]==40 && f.oldOrigin[2]==40);
}
int main(void){
    road();contacts();planes();oblique();middle();frames();
    puts("PASS V59 wheel rays, upper patch, lower brush, slope, inline, masks, borders and drop");
    puts("PASS 3969 middle pairs, four and six wheels, contact materials, fall and rise, 1089 planes, oblique reference, travel, first think, C47");
    return 0;
}
"""

def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--asan", action="store_true")
    args = parser.parse_args()
    flags = ["/Od", "/Zi", "/fsanitize=address"] if args.asan else ["/O2"]
    with tempfile.TemporaryDirectory() as temp:
        path = Path(temp)
        (path / "v59").mkdir()
        for folder in (ROOT / "src/qcommon", GAME.parent / "qcommon"):
            for pattern in ("cod1*.h", "v59/*.h", "v59/*.inc", "v59/v59_query.c", "v59/v59_narrow.c"):
                for src in folder.glob(pattern):
                    (path / src.relative_to(folder)).write_bytes(src.read_bytes())
        (path / "wheels.c").write_text(FIXTURE, encoding="utf-8")
        subprocess.run(["cl", "/nologo", "/std:c11", "/MT", "/W3", "/fp:precise",
                        "/I" + str(GAME), "/I" + str(ROOT / "src/game"),
                        *flags, "wheels.c", "v59/v59_query.c", "v59/v59_narrow.c",
                        "/link", "/incremental:no"], cwd=path, check=True)
        subprocess.run([path / "wheels.exe"], cwd=path, check=True)

if __name__ == "__main__":
    main()
