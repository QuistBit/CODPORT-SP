"""Compare detached actor geometry with per-part posed skeletons on Win32."""
import argparse
from pathlib import Path
import subprocess
import tempfile

ROOT = Path(__file__).resolve().parents[2]


def fixture():
    # Use the same synthetic source and bytewise frame comparison as the
    # portable geometry tests. Exercise real Win32 worker admission here.
    src = (ROOT / "tools/tests/mt_skin_geometry_test.c").read_text(encoding="utf-8")
    helpers = src[src.index("static void init_pose("):src.index("/* Same serial caller loop;")]
    helpers += src[src.index("static c1aa14Resource_t *actor_resource("):src.index("static void test_actor_capture(")]
    return BODY.replace("@HELPERS@", helpers)


BODY = r"""
#include <assert.h>
#include <fenv.h>
#include <float.h>
#include <math.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#define C1AA14_PARALLEL 1
#include "cod1_actor_sealed14.h"
#include "cod1_jobs_win.inc"
int C1L_Detach(FILE *unused){(void)unused;return 1;}

@HELPERS@

static void verify_part(const c1aa14Resource_t*r,const c1aa14Frame_t*frame,const cv14Transform*world) {
    unsigned p,i;
    for(p=0;p<r->partCount;p++){
        const c1aa14Part_t*part=&r->part[p];
        cv14Skeleton copy=part->mesh.bind;
        unsigned first=r->topology.models[p].firstBone;
        assert(frame->firstBone[p]==first&&frame->partBones[p]==(unsigned)copy.n);
        assert(!strcmp(part->source.modelName,frame->modelName[p]));
        for(i=0;i<(unsigned)copy.n;i++){
            copy.world[i]=world[first+i];
            assert(!memcmp(frame->world+first+i,world+first+i,sizeof(*world)));
            assert(!strcmp(frame->boneName[first+i],copy.name[i]));
        }
        for(i=0;i<frame->surfaceCount;i++){
            const c1aa14Surface_t*s=frame->surface+i;
            const cnSourceSurface_t*mesh;
            int j;
            if(s->part!=p)continue;
            mesh=part->mesh.surfaces+s->localSurface;
            assert(s->vertices==mesh->numVerts&&s->indexes==mesh->numIndexes);
            assert(!memcmp(s->index,mesh->indexes,s->indexes*sizeof(*s->index)));
            for(j=0;j<s->vertices;j++){
                c1aa14Vertex_t v;
                float norm=0;
                int k;
                assert(CN_SourceSkinVertex(mesh->verts+j,&copy,v.xyz,v.normal));
                for(k=0;k<3;k++)norm+=v.normal[k]*v.normal[k];
                norm=sqrtf(norm);
                for(k=0;k<3;k++)v.normal[k]/=norm;
                memcpy(v.uv,mesh->verts[j].uv,sizeof(v.uv));
                assert(!memcmp(s->vertex+j,&v,sizeof(v)));
            }
        }
    }
}

static void pair(int mode,unsigned parts,int hidden) {
    c1aa14Resource_t*r=actor_resource(parts);
    c1aa14Seal_t seal={0};
    cv14Transform live[2*C1AA14_PARTS],expected[2*C1AA14_PARTS];
    signed char levels[C1AA14_PARTS]={0};
    cnsArena_t a={malloc(1024*1024),1024*1024,32};
    cnsArena_t b={malloc(1024*1024),1024*1024,32};
    cnsArena_t g={malloc(1024*1024),1024*1024,32};
    c1aa14Frame_t*serial,*worker;
    unsigned i;
    int af,bf;
    c1jStatus before,after;
    assert(a.data&&b.data&&g.data);
    for(i=0;i<2*parts;i++){
        live[i]=r->part[i/2].mesh.bind.world[i%2];
        live[i].p[0]+=(float)(19*i+7);
        live[i].p[2]-=(float)(3*i+2);
        if(i&2)live[i].q[2]*=-1;
    }
    memcpy(expected,live,2*parts*sizeof(*live));
    if(hidden)levels[0]=-1;
    assert(C1AA14_Seal(r,&seal));
    assert(!fesetround(mode));
    C1J_Configure(0,0);
    feclearexcept(FE_ALL_EXCEPT);
    serial=C1AA14_CaptureRegisteredLods(NULL,r,live,2*parts,&a,1,levels);
    af=fetestexcept(FE_ALL_EXCEPT);
    C1J_Configure(1,2);
    C1J_Status(&before);
    feclearexcept(FE_ALL_EXCEPT);
    worker=C1AA14_CaptureSealedGeometry(&seal,seal.resource,live,2*parts,&b,&g,1,levels);
    bf=fetestexcept(FE_ALL_EXCEPT);
    C1J_Status(&after);
    assert(serial&&worker&&af==bf&&fegetround()==mode);
    assert(after.batches==before.batches+1);
    assert(serial->surfaceCount==2*(parts-(unsigned)hidden));
    assert(!memcmp(expected,live,2*parts*sizeof(*live)));
    memset(live,0,sizeof(live));
    C1AA14_Unseal(&seal);
    compare_actor(serial,worker);
    verify_part(r,serial,expected);
    verify_part(r,worker,expected);
    /* Late invalid normal exercises retry and arena rollback in both paths. */
    memset(r->part[parts-1].mesh.surfaces[1].verts[7].normal,0,12);
    assert(C1AA14_Seal(r,&seal));
    a.used=b.used=g.used=32;
    C1J_Configure(0,0);
    assert(!C1AA14_CaptureRegisteredLods(NULL,r,expected,2*parts,&a,1,levels));
    C1J_Configure(1,2);
    assert(!C1AA14_CaptureSealedGeometry(&seal,seal.resource,expected,2*parts,&b,&g,1,levels));
    assert(a.used==32&&b.used==32&&g.used==32);
    C1AA14_Unseal(&seal);C1AA14_Free(r);
    free(a.data);free(b.data);free(g.data);
}

static void limits(void) {
    cv14Skeleton skeleton;
    cnSourceVertex_t v;
    cnSkinPose_t pose;
    float xyz[3],normal[3];
    init_pose(&skeleton,CV14_BONES);
    init_vertex(&v,1,2);
    assert(!CN_SourcePrepareSkinWorld(NULL,1,&pose));
    assert(!CN_SourcePrepareSkinWorld(skeleton.world,0,&pose));
    assert(!CN_SourcePrepareSkinWorld(skeleton.world,CV14_BONES+1,&pose));
    assert(!CN_SourcePrepareSkinWorld(skeleton.world,CV14_BONES,NULL));
    assert(CN_SourcePrepareSkinPose(&skeleton,&pose));
    assert(pose.world==skeleton.world&&pose.bones==CV14_BONES);
    v.normalBone=CV14_BONES;
    assert(!CN_SourceSkinPrepared(&v,&pose,xyz,normal));
    v.normalBone=CV14_BONES-1;
    v.weight[1].bone=CV14_BONES;
    assert(!CN_SourceSkinPrepared(&v,&pose,xyz,normal));
    v.weight[1].bone=CV14_BONES-1;
    assert(CN_SourceSkinPrepared(&v,&pose,xyz,normal));
    v.numWeights=0;
    assert(!CN_SourceSkinPrepared(&v,&pose,xyz,normal));
    assert(!CN_SourceSkinPrepared(&v,NULL,xyz,normal));
}

int main(void) {
    int modes[]={FE_TONEAREST,FE_DOWNWARD,FE_UPWARD,FE_TOWARDZERO};
    unsigned i;
    limits();
    for(i=0;i<4;i++){
        pair(modes[i],2,0);
        pair(modes[i],C1AA14_PARTS,0);
        pair(modes[i],C1AA14_PARTS,1);
    }
    C1J_Shutdown();
    assert(!fesetround(FE_TONEAREST));
    printf("12 serial/worker comparisons, hidden parent, detached arrays, rejection and rollback, skeleton bytes=%zu\n",sizeof(cv14Skeleton));
    return 0;
}
"""


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--asan", action="store_true")
    args = parser.parse_args()
    with tempfile.TemporaryDirectory() as tmp:
        target = Path(tmp)
        (target / "test.c").write_text(fixture(), encoding="utf-8")
        flags = ["/Zi", "/Od", "/fsanitize=address"] if args.asan else ["/O2"]
        subprocess.run(["cl", "/nologo", "/std:c11", "/W3", "/MT", "/fp:precise",
                        "/D_CRT_SECURE_NO_WARNINGS", "/I" + str(ROOT / "src/renderer"),
                        "/I" + str(ROOT / "src/qcommon"), *flags, "test.c", "/link",
                        "/STACK:16777216", "/INCREMENTAL:NO"], cwd=target, check=True)
        subprocess.run([target / "test.exe"], cwd=target, check=True)
