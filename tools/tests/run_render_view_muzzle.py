"""Replay original first-person muzzle EFX with private renderer and FS mocks."""
import argparse
from contextlib import ExitStack
from pathlib import Path
import struct
import subprocess
import tempfile
import zipfile

from run_render_material_common import archive_paths
from run_render_material_efx_sampling import stage

PATH = "fx/muzzleflashes/panzerfaust.efx"


def inputs(args):
    with ExitStack() as stack:
        index = {}
        for path in archive_paths(args):
            archive = stack.enter_context(zipfile.ZipFile(path))
            for info in archive.infolist():
                index[info.filename.lower().replace("\\","/")] = archive, info
        paths = []
        for key,(archive,info) in sorted(index.items()):
            if not key.startswith("weapons/sp/") or info.is_dir():
                continue
            if not 0 < info.file_size < 16384:
                raise ValueError(f"Bad size for {key}")
            values = archive.read(info).decode("latin1").split("\\")
            fields = dict(zip(values[1::2],values[2::2]))
            if fields.get("handModel") and fields.get("gunModel") and fields.get("viewFlashEffect"):
                paths.append(fields["viewFlashEffect"].lower())
        if len(paths) < 28 or len(set(paths)) != 6 or PATH not in paths:
            raise ValueError("Expected complete SP first-person resources")
        data = bytearray()
        for name in sorted(set(paths)-{PATH}) + [PATH]:
            archive,info = index[name]
            if not 0 < info.file_size <= 131072:
                raise ValueError(f"Bad size for {name}")
            for block in (name.encode("ascii"),archive.read(info)):
                data += struct.pack("<I",len(block)) + block
        return bytes(data)


def main(args, override=None, directory=None):
    data = inputs(args)
    with tempfile.TemporaryDirectory(prefix="teamhud_muzzle_",dir=directory) as tmp:
        work = stage(Path(tmp))
        if override is not None:
            (work / "cg_cod1_muzzle.h").write_text(override,encoding="utf-8")
        (work / "probe.c").write_text(C_SRC, encoding="utf-8")
        cmd = ["cl", "/nologo", "/std:c11", "/MT", "/W3", "/DNDEBUG", "/DWIN32",
               "/D_WINDOWS", "/DCGAMEDLL", "/D_CRT_SECURE_NO_WARNINGS", "/Gy",
               "/I.", "/I../game", "/I../renderer", "/I../qcommon"]
        cmd += ["/Od", "/Zi", "/fsanitize=address"] if args.asan else ["/O2"]
        if args.compile_units:
            subprocess.run(cmd + ["/c","cg_effects.c"],cwd=work,check=True)
        subprocess.run(cmd + ["probe.c","../game/q_math.c","../game/q_shared.c",
                              "/link","/OPT:REF","/incremental:no"],cwd=work,check=True)
        subprocess.run([work / "probe.exe"],cwd=work,input=data,check=True)


C_SRC = r'''
#include "cg_local.h"
#include "cg_cod1_efx.h"
#include <io.h>
#include <fcntl.h>
#include <stdarg.h>
#define CHECK(x) do {if(!(x)){printf("FAILED line %d: %s (%s)\n",__LINE__,#x,path);exit(2);}}while(0)
static char path[MAX_QPATH],buffer[CEFX_FILE_LIMIT+1];
static int length,missing,lights,refs,enabled=1;
static unsigned geometry;
static void capture(const void *p,size_t n){
    const unsigned char *b=p;
    while(n--)geometry=(geometry^*b++)*16777619u;
}
cg_t cg;
cgs_t cgs;
vmCvar_t cg_markTime;
int CG_Cod1RenderTestInG(void){return 0;}
int CG_Cod1RangeProject(qhandle_t h,const vec3_t o,const vec3_t n,float a,float r,float g,float b,float alpha,float z,int born,int d,cod1RangeMarkSink_t sink,void *user){abort();return 0;}
int CG_Cod1RangeDrawMark(markPoly_t *m,int now){abort();return 0;}
void CG_Cod1RenderTestClearMarks(void){abort();}
void CG_Cod1RenderTestShiftMarks(int delta){abort();}
void CG_Cod1ScriptImpactMark(qhandle_t h,const vec3_t o,const vec3_t n,float a,float r,float g,float b,float alpha,qboolean f,float z,qboolean t,int d){CG_ImpactMark(h,o,n,a,r,g,b,alpha,f,z,t,d);}
int CG_Cod1RenderTestSolidCount(void){abort();return -1;}
vmCvar_t cg_tracerChance;
void BG_EvaluateTrajectory(const trajectory_t*t,int n,vec3_t v){abort();}
void BG_EvaluateTrajectoryDelta(const trajectory_t*t,int n,vec3_t v){abort();}
void QDECL CG_Printf(const char*s,...){
    if(strstr(s,"cannot read")){va_list a;va_start(a,s);vprintf(s,a);va_end(a);}
}
void QDECL Com_Printf(const char*s,...){abort();}
void QDECL Com_Error(int n,const char*s,...){abort();}
int CG_PointContents(const vec3_t p,int e){abort();return 0;}
void trap_Cvar_Register(vmCvar_t*v,const char*n,const char*s,int f){v->integer=1;}
int trap_Argc(void){abort();return 0;}
void trap_Argv(int n,char*b,int l){abort();}
int trap_FS_FOpenFile(const char*s,fileHandle_t*f,fsMode_t m){CHECK(!strcmp(s,path));*f=1;return length;}
void trap_FS_Read(void*b,int n,fileHandle_t f){CHECK(f==1 && n==length);memcpy(b,buffer,n);}
void trap_FS_FCloseFile(fileHandle_t f){CHECK(f==1);}
qhandle_t trap_R_RegisterModel(const char*s){abort();return 0;}
qhandle_t trap_R_RegisterShader(const char*s){CHECK(*s);return missing?0:12;}
int trap_R_LerpTag(orientation_t*t,const refEntity_t*e,const char*n,int i){abort();return 0;}
int trap_Cod1FS_GetFileList(const char*p,const char*e,char*b,int n){abort();return 0;}
void CG_SpawnTracer(int n,vec3_t a,vec3_t b){abort();}
sfxHandle_t trap_S_RegisterSound(const char*s){abort();return 0;}
void trap_Cod1StartAliasSound(vec3_t o,int n,int c,sfxHandle_t s,float g,float p,float a,float b){abort();}
void trap_Cvar_Update(vmCvar_t *cv){cv->integer=enabled;}
void trap_Cvar_VariableStringBuffer(const char *name,char *b,int n){if(n>=2){b[0]='1';b[1]=0;}}
void trap_R_AddRefEntityToScene(const refEntity_t *re){CHECK(re->customShader==12);capture(re->origin,sizeof(re->origin));capture(re->axis,sizeof(re->axis));capture(re->shaderRGBA,sizeof(re->shaderRGBA));refs++;}
void trap_R_AddPolyToScene(qhandle_t h,int n,const polyVert_t *v){CHECK(h==12 && n==4);refs++;}
void trap_R_AddLightToScene(const vec3_t pos,float intensity,float r,float g,float b,int overdraw){CHECK(intensity>0);capture(pos,sizeof(vec3_t));capture(&intensity,sizeof(float));lights++;}
void CG_Trace(trace_t *t,const vec3_t a,const vec3_t mins,const vec3_t maxs,const vec3_t b,int sk,int mask){abort();}
void CG_ImpactMark(qhandle_t h,const vec3_t org,const vec3_t dir,float angle,
                   float r,float g,float b,float a,qboolean fade,float radius,qboolean temp,int duration){abort();}
void CG_Cod1ImpactMark(qhandle_t h,const vec3_t org,const vec3_t dir,float angle,
                   float r,float g,float b,float a,qboolean fade,float radius,qboolean temp,int duration){abort();}
static int read_block(char *dst,int capacity){
    int n;
    CHECK(fread(&n,4,1,stdin)==1&&n>0&&n<capacity&&fread(dst,1,n,stdin)==n);
    dst[n]=0;return n;
}
int main(void){
    int i,id,n=0;
    refEntity_t gun={0};
    orientation_t tag={0};
    _setmode(_fileno(stdin),_O_BINARY);
    AxisClear(cg.refdef.viewaxis);AxisClear(gun.axis);AxisClear(tag.axis);gun.hModel=4;
    VectorSet(gun.origin,0,50,0);VectorSet(tag.origin,32,0,0);
    CG_Cod1EfxReset();
    CHECK(!CG_Cod1EfxRegisterMuzzle("fx/muzzleflashes/not-a-view.efx") && !ceState.cacheCount);
    for(i=0;i<6;i++){
        read_block(path,sizeof(path));length=read_block(buffer,sizeof(buffer));
        id=CG_Cod1EfxRegisterMuzzle(path);CHECK(id==i+1);
        CHECK(CG_Cod1EfxRegisterMuzzle(path)==id && ceState.cacheCount==id);
        CHECK(ceState.cache[id-1].mode==1 && ceState.cache[id-1].state==2);
        n+=ceState.cache[id-1].def->count;
    }
    CHECK(ceState.cache[id-1].def->count==5);
    cg.time=1000;CG_Cod1EfxMuzzleShot(id,7);CG_Cod1EfxBeginView();
    CG_Cod1EfxMuzzleViewPose(id,7,&gun,&tag,qtrue);
    CHECK(ceMuzzle.played==1 && !ceMuzzle.count);
    CHECK(ceMuzzle.view.tag.origin[0]==32 && ceMuzzle.view.tag.origin[1]==50);
    for(i=0;i<50;i++){cg.time=1000+i*10;CG_Cod1EfxAddView();}
    CHECK(lights>0 && refs>0);
    CG_Cod1EfxClear();
    CG_Cod1EfxMuzzleShot(id,7);CG_Cod1EfxBeginView();
    CG_Cod1EfxMuzzleViewPose(id,8,&gun,&tag,qtrue);CG_Cod1EfxAddView();
    CHECK(ceMuzzle.played==1 && ceMuzzle.discarded==1);
    CG_Cod1EfxMuzzleShot(id,7);CG_Cod1EfxBeginView();
    CG_Cod1EfxMuzzleViewPose(id,7,&gun,NULL,qtrue);CG_Cod1EfxAddView();
    CHECK(ceMuzzle.played==1 && ceMuzzle.discarded==2);
    {
        int f,t,iteration,rendered=0,savedRefs=refs,savedLights=lights;
        static unsigned char muzzle[sizeof(ceMuzzle)],state[sizeof(ceState)];
        CG_Cod1EfxBeginView();
        memcpy(muzzle,&ceMuzzle,sizeof(ceMuzzle));memcpy(state,&ceState,sizeof(ceState));
        CHECK(CG_RenderTestSampleMuzzle(id,&gun,&tag,0)<0);
        cgs.localServer=cgs.cod1MapEntities=qtrue;cgs.gametype=GT_SINGLE_PLAYER;
        strcpy(cgs.mapname,"maps/render_test.bsp");
        CHECK(CG_RenderTestSampleMuzzle(id,&gun,NULL,0)<0);
        CHECK(CG_RenderTestSampleMuzzle(id,&gun,&tag,-1)<0);
        CHECK(CG_RenderTestSampleMuzzle(0,&gun,&tag,50)<0);
        CHECK(CG_RenderTestSampleMuzzle(id,&gun,&tag,86400000)==0);
        CHECK(refs==savedRefs && lights==savedLights);
        for(f=1;f<=6;f++){
            int first=refs;
            for(t=0;t<=500;t+=10) {
                unsigned expected=0;
                int count=-1;
                for(iteration=0;iteration<2;iteration++){
                    int active;
                    cg.time=10000+t+iteration*777;
                    geometry=2166136261u;
                    active=CG_RenderTestSampleMuzzle(f,&gun,&tag,t);
                    CHECK(active>=0);
                    if(iteration)CHECK(expected==geometry && count==active);
                    expected=geometry;count=active;
                }
            }
            if(refs>first)rendered++;
        }
        CHECK(rendered==6 && !memcmp(muzzle,&ceMuzzle,sizeof(muzzle)) && !memcmp(state,&ceState,sizeof(state)));
        printf("Frozen shots: %d/6, 306 repeated times, unchanged live state. ",rendered);
        refs=savedRefs;lights=savedLights;
    }
    CG_Cod1EfxReset();missing=1;
    CHECK(!CG_Cod1EfxRegisterMuzzle(path));
    CG_Cod1EfxMuzzleShot(1,7);CHECK(!ceMuzzle.count);
    CG_Cod1EfxShutdown();
    printf("muzzle definitions=6 primitives=%d panzer refs=%d lights=%d guard checks OK\n",n,refs,lights);
    return 0;
}
'''


def options():
    parser = argparse.ArgumentParser(description=__doc__)
    source = parser.add_mutually_exclusive_group(required=True)
    source.add_argument("--main", type=Path)
    source.add_argument("--manifest", type=Path)
    parser.add_argument("--asan", action="store_true")
    parser.add_argument("--compile-units", action="store_true")
    return parser.parse_args()


if __name__ == "__main__":
    main(options())
