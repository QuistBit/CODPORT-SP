"""Verify original v14 LOD distances, base skeleton reuse and per-level CPU mesh capture."""
import argparse
from contextlib import ExitStack
from pathlib import Path
import struct
import subprocess
import tempfile
import zipfile

ROOT = Path(__file__).resolve().parents[2]
CHECK = r"""
#include <stdint.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <math.h>
#include <float.h>
#include <fcntl.h>
#include <io.h>
#include "qcommon/cod1_actor_world14.h"
#include "renderer/cod1_actor_assembly14.h"
#include "renderer/cod1_actor_lod.h"

static char name[128];
static unsigned models,levels,alternates,ownSkins,sharedParts,visible,cutoffs,overflows;
static unsigned worldOK,orderedOK,matches,differentIndices,unsupported;
static float maxDelta;
static int verbose;
static cnsArena_t arena;
static xm14Model meta;
static cv14Skeleton base;
static cv14Pose bindPose;
#define REQUIRE(x) do { if(!(x)){fprintf(stderr,"%s line %d failed: %s\n",name,__LINE__,#x);exit(1);} } while(0)

static unsigned word(void) {
    unsigned v;
    REQUIRE(fread(&v,4,1,stdin)==1&&v<=16*1024*1024);
    return v;
}
static void *blob(size_t *n) {
    *n=word();
    void *p=malloc(*n);
    REQUIRE(*n&&p&&fread(p,1,*n,stdin)==*n);
    return p;
}
static void distances(unsigned count) {
    const float eye[3]={0},origin[3]={300,400,0},custom[3]={32,96,0};
    float scale=C1LOD_ViewMultiplier(80,80,1);
    REQUIRE(fabs(scale-1.0f)<1e-5);
    REQUIRE(C1LOD_Distance(eye,origin,2,60,2)==530);
    REQUIRE(C1LOD_Select(0,meta.distance,count,NULL,0)==0);
    for(unsigned i=0;i<count;++i) {
        float end=meta.distance[i];
        REQUIRE(isfinite(end)&&end>=0);
        if(!end) {
            REQUIRE(i+1==count);
            REQUIRE(C1LOD_Select(1.e7f,meta.distance,count,NULL,0)==(int)i);
            continue;
        }
        REQUIRE(!i||end>meta.distance[i-1]);
        int next=i+1==count?-1:(int)i+1;
        REQUIRE(C1LOD_Select(nextafterf(end,0),meta.distance,count,NULL,0)==(int)i);
        REQUIRE(C1LOD_Select(end,meta.distance,count,NULL,0)==next);
        REQUIRE(C1LOD_Select(1,meta.distance,count,NULL,end)==next);
        if(next<0)++cutoffs;
    }
    REQUIRE(C1LOD_Select(32,meta.distance,count,custom,0)==(count>1?1:-1));
    REQUIRE(C1LOD_Select(130,meta.distance,count,custom,0)==(count>2?2:-1));
    for(unsigned i=0;i<6;++i) {
        float pos[3]={128.0f*(1u<<i),0,0};
        float effective=C1LOD_Distance(eye,pos,C1LOD_ViewMultiplier(90,60,1),0,0);
        int level=C1LOD_Select(effective,meta.distance,count,NULL,0);
        if(level>=0)++visible;
        if(verbose)printf(" distance=%.0f effective=%.4f level=%d\n",pos[0],effective,level);
    }
}
static void compare(const c1aa14Frame_t *frame,unsigned level,const xm14Mesh *mesh) {
    REQUIRE(frame->partCount==1&&frame->boneCount==(unsigned)base.n);
    REQUIRE(frame->surfaceCount==(unsigned)meta.ns[level]);
    for(unsigned i=0;i<frame->boneCount;++i){
        REQUIRE(!strcmp(frame->boneName[i],base.name[i]));
        REQUIRE(!memcmp(frame->world+i,base.world+i,sizeof(cv14Transform)));
    }
    for(unsigned j=0;j<frame->surfaceCount;++j) {
        const c1aa14Surface_t *s=frame->surface+j;
        REQUIRE(s->part==0&&s->lod==level&&s->localSurface==j);
        REQUIRE(!strcmp(s->material,meta.skin[level][j]));
        if(!mesh)continue;
        const xm14Surface *m=mesh->s+j;
        REQUIRE(m->nv==s->vertices&&3*m->nt==s->indexes);
        if(memcmp(m->idx,s->index,s->indexes*sizeof(*s->index)))++differentIndices;
        for(int v=0;v<m->nv;++v) {
            REQUIRE(!memcmp(m->v[v].uv,s->vertex[v].uv,2*sizeof(float)));
            for(int k=0;k<3;++k) {
                float delta=fabsf(m->v[v].xyz[k]-s->vertex[v].xyz[k]);
                REQUIRE(isfinite(delta));
                if(delta>maxDelta)maxDelta=delta;
            }
        }
    }
    if(mesh)++matches;
}
static void asset(void) {
    size_t modelSize,partsSize,sizes[3]={0};
    void *model,*parts,*surfs[3]={0};
    unsigned bytes=word();REQUIRE(bytes&&bytes<sizeof(name));
    REQUIRE(fread(name,1,bytes,stdin)==bytes);name[bytes]=0;
    unsigned count=word();REQUIRE(count&&count<=3);
    model=blob(&modelSize);parts=blob(&partsSize);
    for(unsigned i=0;i<count;++i){
        surfs[i]=blob(&sizes[i]);
        if(i&&!word())++sharedParts;
    }
    ++models;
    levels+=count;
    alternates+=count-1;
    if(!XM14_Model(model,modelSize,&meta)||!CV14_Parts(parts,partsSize,&base)){
        printf("unsupported base=%s\n",name);++unsupported;goto done;
    }
    if(verbose)printf("model=%s bones=%d levels=%u\n",name,base.n,count);
    distances(count);
    cv14Transform root;
    CV14_Identity(&root);
    CV14_ApplyPose(&base,&bindPose,&root);
    c1aa14PartInput_t input={0};
    c1aa14Resource_t *resource=NULL;
    input.modelName=name;input.tag="";input.partsName=meta.lod[0];
    input.model=model;input.modelBytes=modelSize;
    input.parts=parts;input.partsBytes=partsSize;
    input.mesh=surfs[0];input.meshBytes=sizes[0];
    int loaded=C1AA14_Create(&input,1,&resource);
    for(unsigned i=0;i<count;++i){
        signed char selected[C1AA14_PARTS]={(signed char)i};
        xm14Mesh mesh={0};
        int wide=0,vertices=0;
        int world=CV14_Mesh(surfs[i],sizes[i],&base,&mesh)&&mesh.ns==meta.ns[i];
        if(world) {
            ++worldOK;
            for(int j=0;j<mesh.ns;++j){
                vertices+=mesh.s[j].nv;
                for(int v=0;v<mesh.s[j].nv;++v)for(int k=0;k<3;++k) {
                    float x=mesh.s[j].v[v].xyz[k];
                    if(!(x>=-512&&x<512))wide=1;
                }
            }
            if(wide)++overflows;
        }
        if(i) {
            if(meta.ns[i]!=meta.ns[0]||memcmp(meta.skin[i],meta.skin[0],sizeof(meta.skin[i])))++ownSkins;
            if(loaded) {
                size_t used=resource->sourceBytes;
                REQUIRE(!C1AA14_LoadLod(resource,0,i,surfs[i],sizes[i]-1));
                REQUIRE(!resource->part[0].alternate[i-1].count&&resource->sourceBytes==used);
            }
        }
        int present=loaded&&(!i||C1AA14_LoadLod(resource,0,i,surfs[i],sizes[i]));
        if(present&&i)REQUIRE(!C1AA14_LoadLod(resource,0,i,surfs[i],sizes[i]));
        CNS_Reset(&arena);
        c1aa14Frame_t *frame=present?C1AA14_CaptureCheckedMode(resource,base.world,base.n,
            &arena,1,0,NULL,selected):NULL;
        if(frame) {
            ++orderedOK;
            compare(frame,i,world?&mesh:NULL);
        }
        if(verbose||!world||!frame)printf(" level=%u model=%s mesh=%s band=%.2f surfaces=%d verts=%d wide=%d world=%d assembly=%d capture=%d\n",
            i,name,meta.lod[i],meta.distance[i],meta.ns[i],vertices,wide,world,present,!!frame);
        XM14_Free(&mesh);
    }
    C1AA14_Free(resource);
done:
    for(unsigned i=0;i<count;++i)free(surfs[i]);
    free(model);free(parts);
}
int main(void) {
    _setmode(_fileno(stdin),_O_BINARY);
    arena.capacity=16*1024*1024;arena.data=malloc(arena.capacity);REQUIRE(arena.data);
    verbose=word();unsigned n=word();REQUIRE(n);
    for(unsigned i=0;i<n;++i)asset();
    free(arena.data);
    printf("models=%u levels=%u alternate=%u no_alt_parts=%u different_material_lists=%u cutoffs=%u wide_levels=%u\n",
        models,levels,alternates,sharedParts,ownSkins,cutoffs,overflows);
    printf("world=%u ordered=%u compared=%u different_index_arrays=%u max_position_delta=%.9g unsupported_base=%u visible_distance_samples=%u\n",
        worldOK,orderedOK,matches,differentIndices,maxDelta,unsupported,visible);
    REQUIRE(!unsupported&&worldOK==levels&&orderedOK==levels&&matches==levels);
    REQUIRE(!differentIndices&&maxDelta==0);
    puts("CPU poses and mesh data only. No shader lookup or GL visibility assertion.");
    return 0;
}
"""


def packed(data):
    return struct.pack("<I", len(data)) + data


def inputs(main, models, verbose):
    with ExitStack() as stack:
        index = {}
        for path in sorted(main.glob("*.pk3"), key=lambda p: p.name.lower()):
            archive = stack.enter_context(zipfile.ZipFile(path))
            for key in archive.namelist():
                index[key.lower().replace("\\", "/")] = (archive, key)

        def get(key):
            archive, name = index[key.lower()]
            return archive.read(name)

        names = models or sorted(s[7:] for s in index if s.startswith("xmodel/") and len(s) > 7)
        data = bytearray(struct.pack("<II", int(verbose), len(names)))
        for name in names:
            model = get("xmodel/" + name)
            assert struct.unpack_from("<H", model)[0] == 14
            lods = []
            offset = 26
            for i in range(3):
                offset += 4
                end = model.index(0, offset)
                if end > offset:
                    assert len(lods) == i
                    lods.append(model[offset:end].decode("ascii"))
                offset = end + 1
            data.extend(packed(name.encode("ascii")))
            data.extend(struct.pack("<I", len(lods)))
            data.extend(packed(model))
            data.extend(packed(get("xmodelparts/" + lods[0])))
            for i, lod in enumerate(lods):
                data.extend(packed(get("xmodelsurfs/" + lod)))
                if i:
                    data.extend(struct.pack("<I", int("xmodelparts/" + lod.lower() in index)))
        return data


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--main", type=Path, required=True)
    parser.add_argument("--asan", action="store_true")
    parser.add_argument("--verbose", action="store_true")
    parser.add_argument("models", nargs="*")
    args = parser.parse_args()
    flags = ["/Od", "/fsanitize=address", "/Zi"] if args.asan else ["/O2"]
    with tempfile.TemporaryDirectory() as work:
        path = Path(work)
        (path / "lod.c").write_text(CHECK, encoding="utf-8")
        subprocess.run(["cl", "/nologo", "/W3", "/MT", "/std:c11", *flags, "/DWIN32",
                        "/D_WINDOWS", "/D_CRT_SECURE_NO_WARNINGS", "/I" + str(ROOT / "src"),
                        "lod.c", "/link", "/incremental:no"], check=True, cwd=path)
        subprocess.run([path / "lod.exe"], input=inputs(args.main, args.models, args.verbose),
                       check=True, cwd=path)


if __name__ == "__main__":
    main()
