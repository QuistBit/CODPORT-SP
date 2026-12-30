"""Run world XModel registration and R_AddMD3Surfaces against the user's v14 resources, without GL."""
import argparse
from pathlib import Path
import subprocess
import tempfile

from run_render_actor_lod_test import ROOT, inputs

CHECK = r"""
#include <stdint.h>
#include <float.h>
#include <io.h>
#include <fcntl.h>
#include "tr_local.h"
#include "tr_cod1_viewmodel.h"
#include "tr_cod1_worldmodel.h"
/* Keep the optional range callback isolated from UI/report delivery. */
#define TR_COD1_RANGE_TRACE_H
static cvar_t traceCvar, *r_renderTestTrace=&traceCvar;
static int traceCount,traceLevel,traceMaterial,queuedMaterial;
static const char *traceStage;
static void R_RenderTestModel(const trRefEntity_t *ent,int lod,int material,const char *stage){
    if(!strcmp(stage,"surface")&&material!=queuedMaterial)exit(2);
    ++traceCount;traceLevel=lod;traceMaterial=material;traceStage=stage;
}
#include "tr_mesh.c"
#include "cod1_actor_lod.h"

refimport_t ri;
trGlobals_t tr;
static cvar_t normal,bias,shadows,enabled,scale,high,medium,low,forced;
static cvar_t *getCvar(const char *name,const char *value,int flags){
    if(!strcmp(name,"r_cod1ActorLod"))return &enabled;
    if(!strcmp(name,"r_cod1ActorLodScale"))return &scale;
    if(!strcmp(name,"r_highLodDist"))return &high;
    if(!strcmp(name,"r_mediumLodDist"))return &medium;
    if(!strcmp(name,"r_lowLodDist"))return &low;
    if(!strcmp(name,"r_lodViewDist"))return &forced;
    return NULL;
}
cvar_t *r_lodscale=&normal,*r_lodbias=&bias,*r_shadows=&shadows;
static char modelName[128],resource[5][160];
static xm14Model meta;
static void *bytes[5],*hunks[8];
static int sizes[5],hunkCount,shaders,count,draws,selected,verbose,reported;
static shader_t materials[XM14_SURFS*3+1];
static int missing,defaultAt,frustum,faultsRun;
static int baseOK,allLevels,baseMissing,alternateMissing,allSamples,cutoffSamples,incorrect;
static size_t baseBytes,extraBytes;
#define CHECK(x) do { if(!(x)){fprintf(stderr,"%s line %d failed: %s\n",modelName,__LINE__,#x); exit(1);} } while(0)

static unsigned word(void){
    unsigned n;
    CHECK(fread(&n,4,1,stdin)==1&&n<=16*1024*1024);
    return n;
}
static void blob(int i){
    sizes[i]=word();bytes[i]=malloc(sizes[i]);
    CHECK(bytes[i]&&fread(bytes[i],1,sizes[i],stdin)==(size_t)sizes[i]);
}
static int readFile(const char *path,void **out){
    for(int i=0;i<2+count;++i)if(!_stricmp(path,resource[i])){
        if(missing&&i==missing)break;
        *out=malloc(sizes[i]);CHECK(*out);memcpy(*out,bytes[i],sizes[i]);return sizes[i];
    }
    *out=NULL;return -1;
}
static void *allocate(int size,ha_pref pref){
    CHECK(hunkCount<8&&size>0&&pref==h_low);
    void *p=calloc(1,size);CHECK(p);hunks[hunkCount++]=p;return p;
}
static void QDECL message(int level,const char *fmt,...){++reported;}
void QDECL Com_sprintf(char *dst,int n,const char *fmt,...){
    va_list ap;va_start(ap,fmt);int size=vsnprintf(dst,n,fmt,ap);va_end(ap);CHECK(size>=0&&size<n);
}
void Q_strncpyz(char *dst,const char *src,int n){CHECK(strlen(src)<(size_t)n);strcpy(dst,src);}
int Q_stricmp(const char *a,const char *b){return _stricmp(a,b);}
int Q_stricmpn(const char *a,const char *b,int n){return _strnicmp(a,b,n);}
int Q_strncmp(const char *a,const char *b,int n){return strncmp(a,b,n);}
long myftol(float n){return (long)n;}
int R_CullLocalPointAndRadius(vec3_t origin,float radius){CHECK(radius>=0&&isfinite(radius));return frustum?CULL_OUT:CULL_IN;}
int R_CullLocalBox(vec3_t bounds[2]){return frustum?CULL_OUT:CULL_IN;}
skin_t *R_GetSkinByHandle(qhandle_t handle){CHECK(0);return NULL;}
shader_t *R_GetShaderByHandle(qhandle_t handle){CHECK(0);return NULL;}
void R_SetupEntityLighting(const trRefdef_t *r,trRefEntity_t *ent){}
shader_t *R_FindShader(const char *name,int lightmap,qboolean mip){
    CHECK(!strncmp(name,"skins/",6)&&lightmap==LIGHTMAP_NONE&&mip==qtrue);
    CHECK(shaders<XM14_SURFS*3);
    shader_t *sh=materials+(++shaders);sh->index=shaders;tr.shaders[shaders]=sh;
    sh->defaultShader=defaultAt==shaders;
    Q_strncpyz(sh->name,name,sizeof(sh->name));return sh;
}
void R_AddDrawSurf(surfaceType_t *surface,shader_t *shader,int fog,int dlight,int tess){
    CHECK(*surface==SF_MD3||*surface==SF_COD1_ACTOR_GEOMETRY);
    if(*surface==SF_COD1_ACTOR_GEOMETRY){
        srfCod1ActorGeometry_t *g=(srfCod1ActorGeometry_t *)surface;
        CHECK(g->verts&&g->indexes&&g->numVerts>0&&g->numIndexes>0);
        for(int i=0;i<g->numIndexes;++i)CHECK(g->indexes[i]<g->numVerts);
    }
    CHECK(shader&&selected>=0&&draws<meta.ns[selected]);
    CHECK(!strcmp(shader->name+6,meta.skin[selected][draws]));
    queuedMaterial=shader->index;
    ++draws;
}
static unsigned packedShort,packedFloat,packedFaces,legacyControls;
static void checkPacked(model_t *model){
    cv14Skeleton *sk=calloc(1,sizeof(*sk));
    cv14Pose bind={0};cv14Transform root;
    CHECK(sk&&CV14_Parts(bytes[1],sizes[1],sk));
    CV14_Identity(&root);CV14_ApplyPose(sk,&bind,&root);
    for(int l=0;l<count;++l){
        md3Header_t *h=model->md3[l];
        md3Surface_t *s=(md3Surface_t *)((byte *)h+h->ofsSurfaces);
        xm14Mesh mesh={0};
        CHECK(CV14_Mesh(bytes[2+l],sizes[2+l],sk,&mesh)&&mesh.ns==h->numSurfaces);
        CHECK(h->ident==model->md3[0]->ident);
        for(int i=0;i<mesh.ns;++i){
            const xm14Surface *m=mesh.s+i;
            CHECK(m->nv==s->numVerts&&m->nt==s->numTriangles);
            packedFaces+=m->nt;
            if(h->ident==C1_FLOAT_IDENT){
                const srfCod1ActorGeometry_t *g=&((cod1FloatSurface_t *)s)->geometry;
                CHECK(g->numVerts==m->nv&&g->numIndexes==m->nt*3);
                CHECK(!memcmp(g->indexes,m->idx,m->nt*3*sizeof(*m->idx)));
                for(int j=0;j<m->nv;++j){
                    CHECK(!memcmp(g->verts[j].xyz,m->v[j].xyz,3*sizeof(float)));
                    CHECK(!memcmp(g->verts[j].normal,m->v[j].normal,3*sizeof(float)));
                    CHECK(!memcmp(g->verts[j].uv,m->v[j].uv,2*sizeof(float)));
                }
                packedFloat+=m->nv;
            }else{
                md3Triangle_t *tri=(md3Triangle_t *)((byte *)s+s->ofsTriangles);
                md3St_t *st=(md3St_t *)((byte *)s+s->ofsSt);
                md3XyzNormal_t *v=(md3XyzNormal_t *)((byte *)s+s->ofsXyzNormals);
                CHECK(h->ident==C1_WORLD_IDENT&&s->ident==SF_MD3);
                for(int j=0;j<m->nt;++j)for(int k=0;k<3;++k)
                    CHECK(tri[j].indexes[k]==m->idx[j*3+k]);
                for(int j=0;j<m->nv;++j){
                    for(int k=0;k<3;++k)
                        CHECK(fabsf(v[j].xyz[k]*MD3_XYZ_SCALE-m->v[j].xyz[k])<MD3_XYZ_SCALE);
                    CHECK(!memcmp(st[j].st,m->v[j].uv,2*sizeof(float)));
                    CHECK(v[j].normal==R_CV14Normal(m->v[j].normal));
                }
                packedShort+=m->nv;
            }
            s=(md3Surface_t *)((byte *)s+s->ofsEnd);
        }
        CHECK((byte *)s==(byte *)h+h->ofsEnd);
        XM14_Free(&mesh);
    }
    free(sk);
}
/* Repack the base triangles into a plain one-frame MD3 with no XModel
   header extension, as used by the legacy first-person adapter. */
static void checkPlainMD3(model_t *model){
    md3Header_t *base=model->md3[0];
    if(base->ident!=C1_WORLD_IDENT)return;
    int pad=base->ofsFrames-sizeof(*base);
    md3Header_t *h=malloc(base->ofsEnd-pad);
    CHECK(h);*h=*base;
    h->ident=MD3_IDENT;h->ofsFrames-=pad;h->ofsTags-=pad;h->ofsSurfaces-=pad;h->ofsEnd-=pad;
    memcpy((byte *)h+h->ofsFrames,(byte *)base+base->ofsFrames,h->ofsEnd-h->ofsFrames);
    model_t legacy={0};legacy.type=MOD_MESH;legacy.numLods=1;legacy.md3[0]=h;
    trRefEntity_t e={0};AxisClear(e.e.axis);e.e.renderfx=RF_FIRST_PERSON|RF_DEPTHHACK;
    tr.currentModel=&legacy;high.value=1;forced.value=2;
    draws=traceCount=selected=0;
    R_AddMD3Surfaces(&e);
    CHECK(draws==meta.ns[0]&&draws>0&&traceCount==draws&&traceLevel==0&&!strcmp(traceStage,"surface"));
    high.value=-1;forced.value=0;tr.currentModel=model;
    ++legacyControls;free(h);
}
static void distances(model_t *model){
    trRefEntity_t e={0};
    tr.currentModel=model;
    tr.refdef.rdflags=RDF_NOWORLDMODEL;
    tr.viewParms.fovX=90;tr.viewParms.fovY=60;
    AxisClear(e.e.axis);
    float scale=C1LOD_ViewMultiplier(90,60,1);
    for(int i=0;i<count;++i){
        float low=i?meta.distance[i-1]:0;
        float high=meta.distance[i]?meta.distance[i]:low+1000;
        draws=0;selected=i;traceCount=0;
        e.e.origin[0]=.5f*(low+high)/scale;
        R_AddMD3Surfaces(&e);
        CHECK(draws>0&&traceCount==draws&&traceLevel==i&&traceMaterial>0&&!strcmp(traceStage,"surface"));
        if(draws!=meta.ns[i])++incorrect;
        ++allSamples;
        if(verbose)printf(" model=%s physical_distance=%.3f level=%d surfaces=%d\n",
            modelName,e.e.origin[0],i,draws);
    }
    float last=meta.distance[count-1];
    if(last>0){
        draws=0;selected=-1;traceCount=0;e.e.origin[0]=(last+128)/scale;
        R_AddMD3Surfaces(&e);CHECK(!draws);++cutoffSamples;
        CHECK(traceCount==1&&traceLevel==-1&&traceMaterial==-1&&!strcmp(traceStage,"lod-culled"));
    }
}
static void checkControls(model_t *model){
    trRefEntity_t e={0};
    tr.currentModel=model;
    tr.refdef.rdflags=RDF_NOWORLDMODEL;
    tr.viewParms.fovX=90;tr.viewParms.fovY=60;
    AxisClear(e.e.axis);
    draws=traceCount=selected=0;
    frustum=1;R_AddMD3Surfaces(&e);
    CHECK(!draws&&traceCount==1&&traceLevel==0&&traceMaterial==-1&&!strcmp(traceStage,"frustum"));
    frustum=0;
    traceCvar.integer=0;traceCount=0;R_AddMD3Surfaces(&e);
    CHECK(draws==meta.ns[0]&&!traceCount);traceCvar.integer=1;
    if(count<2)return;
    const float boundary=meta.distance[0];
    e.e.origin[0]=1.01f*boundary/C1LOD_ViewMultiplier(90,60,1);
    CHECK(R_Cod1WorldLOD(&e,model)==1);
    e.e.nonNormalizedAxes=qtrue;e.e.axis[0][0]=2;
    CHECK(R_Cod1WorldLOD(&e,model)==0);
    e.e.nonNormalizedAxes=qfalse;
    scale.value=.5f;CHECK(R_Cod1WorldLOD(&e,model)==0);scale.value=1;
    bias.value=-.25f*boundary;CHECK(R_Cod1WorldLOD(&e,model)==0);bias.value=0;
    tr.viewParms.fovY=30;CHECK(R_Cod1WorldLOD(&e,model)==0);tr.viewParms.fovY=60;
    high.value=0;CHECK(R_Cod1WorldLOD(&e,model)==0);high.value=-1;
    forced.value=1;CHECK(R_Cod1WorldLOD(&e,model)==0);forced.value=0;
    enabled.integer=0;CHECK(R_Cod1WorldLOD(&e,model)==0);enabled.integer=1;
}
static void release(void){
    for(int i=0;i<hunkCount;++i)free(hunks[i]);
    hunkCount=0;shaders=0;
}
static void faultCases(void){
    /* Omit LOD1, then fail only its material lookup. LOD2 remains selectable,
       and a request for the missing level uses the complete base mesh. */
    trRefEntity_t e={0};
    int before=reported;
    for(int i=0;i<2;++i){
        model_t m={0};
        missing=i?0:3;
        defaultAt=i?meta.ns[0]+1:0;
        Q_strncpyz(m.name,resource[0],sizeof(m.name));m.index=3;
        CHECK(R_LoadCod1WorldModel(&m,resource[0])&&m.numLods==3);
        CHECK(m.md3[0]&&!m.md3[1]&&m.md3[2]);
        forced.value=meta.distance[0];
        CHECK(R_Cod1WorldLOD(&e,&m)==0);
        forced.value=meta.distance[1];
        CHECK(R_Cod1WorldLOD(&e,&m)==2);
        forced.value=0;missing=defaultAt=0;release();
    }
    CHECK(reported>before);
    for(int i=1;i<=2;++i){
        model_t m={0};missing=i;
        CHECK(!R_LoadCod1WorldModel(&m,resource[0])&&!m.md3[0]&&!m.numLods&&!hunkCount);
    }
    missing=0;faultsRun=1;
}
static void model(void){
    model_t m={0};
    unsigned n=word();CHECK(n&&n<sizeof(modelName));
    CHECK(fread(modelName,1,n,stdin)==n);modelName[n]=0;
    count=word();CHECK(count>0&&count<=3);
    blob(0);blob(1);
    CHECK(XM14_Model(bytes[0],sizes[0],&meta));
    snprintf(resource[0],sizeof(resource[0]),"xmodel/%s",modelName);
    snprintf(resource[1],sizeof(resource[1]),"xmodelparts/%s",meta.lod[0]);
    for(int i=0;i<count;++i){
        blob(i+2);if(i)word();
        snprintf(resource[i+2],sizeof(resource[0]),"xmodelsurfs/%s",meta.lod[i]);
    }
    Q_strncpyz(m.name,resource[0],sizeof(m.name));m.index=3;
    shaders=0;
    if(!R_LoadCod1WorldModel(&m,resource[0])){
        ++baseMissing;if(verbose)printf(" rejected=%s\n",modelName);goto done;
    }
    ++baseOK;CHECK(m.type==MOD_MESH&&m.md3[0]&&m.numLods>=1);
    baseBytes+=m.md3[0]->ofsEnd;
    extraBytes+=m.dataSize-m.md3[0]->ofsEnd;
    for(int i=0;i<count;++i){
        md3Header_t *h=m.md3[i];
        if(!h||i>=m.numLods){++alternateMissing;continue;}
        ++allLevels;
        CHECK(h->numFrames==1&&h->numSurfaces==meta.ns[i]);
        CHECK(h->ofsFrames>=sizeof(*h)&&h->ofsSurfaces>=h->ofsFrames+sizeof(md3Frame_t));
        CHECK(h->ofsEnd>h->ofsSurfaces);
    }
    if(m.numLods==count){checkPacked(&m);distances(&m);checkControls(&m);checkPlainMD3(&m);}
done:
    release();
    if(count==3&&!faultsRun&&strcmp(meta.lod[0],meta.lod[1])&&strcmp(meta.lod[1],meta.lod[2]))faultCases();
    for(int i=0;i<2+count;++i)free(bytes[i]);
}
int main(void){
    _setmode(_fileno(stdin),_O_BINARY);
    ri.FS_ReadFile=readFile;ri.FS_FreeFile=free;ri.Hunk_Alloc=allocate;ri.Printf=message;
    ri.Cvar_Get=getCvar;enabled.integer=1;scale.value=1;high.value=-1;traceCvar.integer=1;
    normal.integer=1;normal.value=1;
    char path[128];
    CHECK(R_Cod1WorldPath(path,sizeof(path),"skins/","foliage_masked@pine#0.tga"));
    CHECK(!strcmp(path,"skins/foliage_masked@pine#0.tga"));
    CHECK(R_Cod1WorldPath(path,sizeof(path),"xmodelsurfs/","low lod rifle0"));
    CHECK(!R_Cod1WorldPath(path,sizeof(path),"xmodelsurfs/","../other"));
    CHECK(!R_Cod1WorldPath(path,sizeof(path),"xmodel/","/absolute"));
    CHECK(!R_Cod1WorldPath(path,sizeof(path),"xmodel/","other\\file"));
    CHECK(!R_Cod1WorldPath(path,8,"xmodel/","name"));
    verbose=word();int total=word();CHECK(total);
    for(int i=0;i<total;++i)model();
    printf("world models=%d registered=%d missing_base=%d levels=%d missing_alternates=%d "
           "samples=%d cutoff=%d incorrect=%d test_fault_reports=%d bytes=%zu extra=%zu\n",
           total,baseOK,baseMissing,allLevels,alternateMissing,allSamples,cutoffSamples,incorrect,
           reported,baseBytes,extraBytes);
    CHECK(baseOK==total&&!baseMissing&&!alternateMissing&&!incorrect&&allSamples==allLevels);
    printf("short_verts=%u float_verts=%u triangles=%u plain_md3_controls=%u\n",
           packedShort,packedFloat,packedFaces,legacyControls);
    puts("CPU registration and draw requests only. Shaders, file and scene callbacks are isolated.");
    return 0;
}
"""


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--main", type=Path, required=True)
    parser.add_argument("--asan", action="store_true")
    parser.add_argument("--verbose", action="store_true")
    parser.add_argument("models", nargs="*")
    args = parser.parse_args()
    flags = ["/Od", "/fsanitize=address", "/Zi"] if args.asan else ["/O2"]
    src = ROOT / "src"
    includes = [src / "renderer", src / "game", src / "cgame", src]
    with tempfile.TemporaryDirectory() as work:
        path = Path(work)
        (path / "world.c").write_text(CHECK, encoding="utf-8")
        subprocess.run(["cl", "/nologo", "/W3", "/MT", "/std:c11", *flags, "/DWIN32",
                        "/D_WINDOWS", "/D_CRT_SECURE_NO_WARNINGS", *["/I" + str(p) for p in includes],
                        "/Gy", "world.c", str(src / "game/q_math.c"),
                        "/link", "/incremental:no", "/opt:ref"], check=True, cwd=path)
        subprocess.run([path / "world.exe"], input=inputs(args.main, args.models, args.verbose),
                       check=True, cwd=path)


if __name__ == "__main__":
    main()
