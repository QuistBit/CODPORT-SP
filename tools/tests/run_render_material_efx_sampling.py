"""Check the real CGAME render_test sampler against ordinary 50 ms FX updates.

Run in an x86 MSVC developer prompt. Synthetic input is the default. --main or
--manifest selects the five local effects used by the seven G reference slots.
Files from the archives are streamed to the probe on stdin without extraction.
"""
import argparse
from pathlib import Path
import shutil
import subprocess
import tempfile
import zipfile

from run_render_material_common import ROOT, archive_paths

REFERENCE = (
    "smoke/whitesmoke_em", "explosions/em_exsmoke", "fire/em_fire2",
    "impacts/metalhit_small", "explosions/explosion1",
)


def inputs(args):
    if not (args.manifest or args.main):
        def primitive(kind, fields):
            media = "" if kind == "Light" else "shaders [ gfx/test ]\n"
            return f"{kind}\n{{\n{fields}\n{media}}}\n".encode("ascii")
        return [
            primitive("Particle", "life 1200"),
            primitive("Particle", "life 400\ndelay 50"),
            primitive("Light", "life 1700"),
            primitive("Decal", "life 10000"),
            primitive("Particle", "life 1000 2200\ndelay 13 47\ngravity 120\ncount 4"),
        ]
    names = ["fx/" + stem + ".efx" for stem in REFERENCE]
    selected = {}
    for path in archive_paths(args):
        with zipfile.ZipFile(path) as archive:
            for entry in archive.infolist():
                key = entry.filename.replace("\\", "/").lower()
                if key in names:
                    if not 0 < entry.file_size <= 131072:
                        raise ValueError(f"Bad size for {key}")
                    selected[key] = archive.read(entry)
    return [selected[key] for key in names]


def stage(tmp):
    # Recreate relative includes and the actual campaign overlay order.
    for root in (ROOT, ROOT / "tools/source-revisions/campaign"):
        for folder in ("cgame", "game", "renderer", "qcommon", "ui"):
            dst = tmp / folder
            dst.mkdir(exist_ok=True)
            for path in (root / "src" / folder).glob("*"):
                if path.suffix in (".h", ".inc") or path.name in (
                        "cg_effects.c", "cg_ents.c", "q_math.c", "q_shared.c"):
                    shutil.copyfile(path, dst / path.name)
    return tmp / "cgame"


def main(args):
    data = b"".join(len(content).to_bytes(4, "little") + content for content in inputs(args))
    with tempfile.TemporaryDirectory(prefix="render_material_clock_") as name:
        work = stage(Path(name))
        # This clock-only fixture has no solid entities. The mark seek test
        # separately checks the actual CG_BuildSolidList and mark projector.
        sample = C_SRC.replace("int CG_Cod1RenderTestSolidCount(void){return -1;}",
                               "int CG_Cod1RenderTestSolidCount(void){return 0;}")
        sample = sample.replace("int CG_Cod1RenderTestInG(void){return 0;}",
                                "int CG_Cod1RenderTestInG(void){return 1;}")
        sample = sample.replace("cod1RangeMarkSink_t sink,void *user){abort();return 0;}",
                                "cod1RangeMarkSink_t sink,void *user){++projections;return 1;}")
        sample = sample.replace("t->fraction=0.25f;", "t->entityNum=ENTITYNUM_WORLD;t->fraction=0.25f;")
        (work / "sample.c").write_text(sample, encoding="utf-8")
        cmd = ["cl", "/nologo", "/std:c11", "/MT", "/W3", "/DNDEBUG", "/DWIN32",
               "/D_WINDOWS", "/DCGAMEDLL", "/D_CRT_SECURE_NO_WARNINGS", "/Gy",
               "/I.", "/I../game", "/I../renderer", "/I../qcommon"]
        cmd += ["/Od", "/Zi", "/fsanitize=address"] if args.asan else ["/O2"]
        if args.compile_units:
            subprocess.run(cmd + ["/c", "cg_effects.c", "cg_ents.c"], cwd=work, check=True)
        subprocess.run(cmd + ["sample.c", "../game/q_math.c", "../game/q_shared.c",
                              "/link", "/OPT:REF", "/incremental:no"], cwd=work, check=True)
        subprocess.run([work / "sample.exe"], cwd=work, input=data, check=True)


C_SRC = r'''
#include "cg_local.h"
#include "cg_cod1_efx.h"
#include <io.h>
#include <fcntl.h>
cg_t cg;
cgs_t cgs;

/* Fail if an unused engine service is unexpectedly reached. */
vmCvar_t cg_tracerChance;
void BG_EvaluateTrajectory(const trajectory_t*t,int n,vec3_t v){abort();}
void BG_EvaluateTrajectoryDelta(const trajectory_t*t,int n,vec3_t v){abort();}
void QDECL CG_Printf(const char*s,...){abort();}
void QDECL Com_Printf(const char*s,...){abort();}
void QDECL Com_Error(int n,const char*s,...){abort();}
int CG_PointContents(const vec3_t p,int e){abort();return 0;}
void trap_Cvar_Register(vmCvar_t*v,const char*n,const char*s,int f){abort();}
int trap_Argc(void){abort();return 0;}
void trap_Argv(int n,char*b,int l){abort();}
int trap_FS_FOpenFile(const char*s,fileHandle_t*f,fsMode_t m){abort();return 0;}
void trap_FS_Read(void*b,int n,fileHandle_t f){abort();}
void trap_FS_FCloseFile(fileHandle_t f){abort();}
qhandle_t trap_R_RegisterModel(const char*s){abort();return 0;}
qhandle_t trap_R_RegisterShader(const char*s){abort();return 0;}
int trap_R_LerpTag(orientation_t*t,const refEntity_t*e,const char*n,int i){abort();return 0;}
int trap_Cod1FS_GetFileList(const char*p,const char*e,char*b,int n){abort();return 0;}
void CG_SpawnTracer(int n,vec3_t a,vec3_t b){abort();}
sfxHandle_t trap_S_RegisterSound(const char*s){abort();return 0;}
void trap_Cod1StartAliasSound(vec3_t o,int n,int c,sfxHandle_t s,float g,float p,float a,float b){abort();}

static int projections;
vmCvar_t cg_markTime;
int CG_Cod1RenderTestInG(void){return 0;}
int CG_Cod1RangeProject(qhandle_t h,const vec3_t o,const vec3_t n,float a,float r,float g,float b,float alpha,float z,int born,int d,cod1RangeMarkSink_t sink,void *user){abort();return 0;}
int CG_Cod1RangeDrawMark(markPoly_t *m,int now){abort();return 0;}
void CG_Cod1RenderTestClearMarks(void){abort();}
void CG_Cod1RenderTestShiftMarks(int delta){abort();}
void CG_Cod1ScriptImpactMark(qhandle_t h,const vec3_t o,const vec3_t n,float a,float r,float g,float b,float alpha,qboolean f,float z,qboolean t,int d){CG_ImpactMark(h,o,n,a,r,g,b,alpha,f,z,t,d);}
int CG_Cod1RenderTestSolidCount(void){return -1;}
static int enabled=1,admitted=1,stopOnDraw;
static int polygons,marks,refs,lights,leaks,ignoreMarks;
static unsigned sampleHash;
static void capture(const void *src,int bytes) {
    const byte *data=(const byte *)src;int i;
    for(i=0;i<bytes;i++)sampleHash=(sampleHash^data[i])*16777619u;
    if(stopOnDraw){stopOnDraw=0;CG_Cod1EfxScriptClear();}
}
/* Only the renderer and engine boundaries are mocked. */
static int allow(void *user) { return admitted; }
void trap_Cvar_Update(vmCvar_t *cv){cv->integer=enabled;}
void trap_Cvar_VariableStringBuffer(const char *name,char *b,int n){if(n>=2){b[0]='1';b[1]=0;}}
void trap_R_AddRefEntityToScene(const refEntity_t *re){refs++;capture(re->origin,sizeof(vec3_t));capture(re->shaderRGBA,4);}
void trap_R_AddPolyToScene(qhandle_t h,int n,const polyVert_t *v){polygons++;capture(v,n*sizeof(*v));}
void trap_R_AddLightToScene(const vec3_t pos,float intensity,float r,float g,float b,int overdraw){lights++;capture(pos,sizeof(vec3_t));capture(&intensity,4);}
void CG_Trace(trace_t *t,const vec3_t a,const vec3_t mins,const vec3_t maxs,const vec3_t b,int sk,int mask){
    memset(t,0,sizeof(*t));t->fraction=0.25f;t->plane.normal[2]=1;VectorCopy(a,t->endpos);
}
void CG_ImpactMark(qhandle_t h,const vec3_t org,const vec3_t dir,float angle,
                   float r,float g,float b,float a,qboolean fade,float radius,qboolean temp,int duration){
    if(ignoreMarks)return;marks++;if(!temp)leaks++;capture(org,sizeof(vec3_t));capture(&angle,4);capture(&duration,4);
}
void CG_Cod1ImpactMark(qhandle_t h,const vec3_t org,const vec3_t dir,float angle,
                   float r,float g,float b,float a,qboolean fade,float radius,qboolean temp,int duration){leaks++;}
static char buffer[CEFX_FILE_LIMIT+1];
static int check(int cond,int line) {if(!cond)printf("failed line %d\n",line);return !!cond;}
#define CHECK(x) if(!check(!!(x),__LINE__))return 1
static int sample(int id,int age) {
    vec3_t origin={30,50,100}, direction={0,0,1};
    polygons=marks=refs=lights=0;sampleHash=2166136261u;
    return CG_Cod1EfxRangeSample(id,origin,id==4,direction,allow,NULL,age);
}
int main(void){
    static snapshot_t first;
    int i,j,k,n,live;char error[256];unsigned hash;
    static const int times[]={0,50,850,4500,86400000};
    _setmode(_fileno(stdin),_O_BINARY);
    cg.time=1000;cg.snap=&first;cg_markTime.integer=10000;
    cgs.localServer=1;cgs.gametype=GT_SINGLE_PLAYER;cgs.cod1MapEntities=1;
    strcpy(cgs.mapname,"maps/render_test.bsp");
    AxisClear(cg.refdef.viewaxis);
    ceState.random=42;
    for(i=0;i<5;i++){
        ceCached *c=ceState.cache+i;
        CHECK(fread(&n,4,1,stdin)==1&&n>0&&n<=CEFX_FILE_LIMIT);
        CHECK(fread(buffer,n,1,stdin)==1);buffer[n]=0;
        c->scriptTicket=i+1;c->state=2;c->mode=6;c->def=calloc(1,sizeof(ceDefinition));
        CHECK(c->def!=NULL);
        if(!ceParseMode(buffer,n,c->def,error,6)){printf("failed parse %d %s\n",i,error);return 1;}
        for(j=0;j<c->def->count;j++)for(k=0;k<c->def->prim[j].shaderCount;k++)c->shaders[j][k]=k+1;
        ceState.cacheCount++;
        printf("id=%d",i+1);
        for(j=0;j<5;j++){
            cg.time+=237;
            live=sample(i+1,times[j]);hash=sampleHash;
            printf(" %d:%d/%d",times[j],live,polygons+marks+refs+lights);
            CHECK(live>=0);
            cg.time+=831;
            CHECK(live==sample(i+1,times[j]));
            CHECK(hash==sampleHash);
            CHECK(ceState.random==42&&ceState.spawned==0&&ceState.allocCursor==0);
            if(j==4)CHECK(!live&&!polygons&&!marks&&!refs&&!lights);
        }
        printf("\n");
    }
    /* Compare the ordinary scheduler in a campaign against the same seed,
       origin, basis and elapsed ticks on render_test. Persistent campaign
       mark polygons are checked in run_render_material_efx_mark_seek.py. */
    {
        int f,m,bad=0;
        int ms[]={0,50,451,850,4500};
        vec3_t origin={30,50,100}, direction={0,0,1};
        ignoreMarks=1;
        for(f=1;f<=5;f++){
            for(m=0;m<5;m++){
                int t=0,n=ms[m],submitted;
                unsigned prior;
                ceState.clockValid=0;
                ceState.budgetTime=-1;
                cg.time=0;
                ceState.allocCursor=0;
                ceState.random=0xa61579b3U;
                CG_Cod1EfxScriptClear();
                strcpy(cgs.mapname,"maps/pathfinder.bsp");
                CHECK(CG_Cod1EfxScriptPlay(f,origin,f==4,direction,allow,NULL));
                for(;;){
                    polygons=marks=refs=lights=0;sampleHash=2166136261u;
                    cg.time=t;
                    CG_Cod1EfxAdd();
                    if(t==n)break;
                    t=t+50>n?n:t+50;
                }
                prior=sampleHash;submitted=polygons+refs+lights;
                CG_Cod1EfxScriptClear();
                cg.time=50001+n;
                strcpy(cgs.mapname,"maps/render_test.bsp");
                CHECK(sample(f,n)>=0);
                if(prior!=sampleHash||submitted!=polygons+refs+lights){
                    printf("diff id=%d age=%d before=%d/%08x sample=%d/%08x\n",f,n,submitted,prior,
                           polygons+refs+lights,sampleHash);
                    bad++;
                }
            }
        }
        printf("normal scheduler vs clocked direct effects (marks independent): %d / 25 mismatches\n",bad);
        CHECK(!bad);
        ignoreMarks=0;
    }
    admitted=0;CHECK(!sample(1,50));admitted=1;
    enabled=0;CHECK(!sample(1,50));enabled=1;
    cgs.localServer=0;CHECK(!sample(1,50));cgs.localServer=1;
    cgs.cod1MapEntities=0;CHECK(!sample(1,50));cgs.cod1MapEntities=1;
    strcpy(cgs.mapname,"maps/pathfinder.bsp");CHECK(!sample(1,50));
    strcpy(cgs.mapname,"maps/render_test.bsp");
    CHECK(sample(1,-1)==-2&&sample(1,86400001)==-2);
    ceState.budgetTime=cg.time;ceState.budget=0;
    CHECK(sample(1,50)==-2&&!ceState.budget);cg.time++;
    stopOnDraw=1;CHECK(sample(1,50)==-2&&!stopOnDraw);
    ceState.cache[0].def->prim[0].type=CE_EMITTER;CHECK(sample(1,50)==-1);
    for(j=0;j<CE_LIVE;j++)CHECK(!ceState.live[j].used);
    CHECK(!leaks && projections>0);
    for(j=0;j<5;j++)free(ceState.cache[j].def);
    printf("world samples deterministic; no leaks; negative controls passed\n");
    return 0;
}
'''


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    source = parser.add_mutually_exclusive_group()
    source.add_argument("--main", type=Path)
    source.add_argument("--manifest", type=Path)
    parser.add_argument("--asan", action="store_true")
    parser.add_argument("--compile-units", action="store_true")
    main(parser.parse_args())
