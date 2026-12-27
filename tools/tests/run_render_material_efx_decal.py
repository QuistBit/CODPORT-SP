"""Verify live script Decal projection with the real CGAME and renderer clippers.

Two upward-facing triangles use the public G floor coordinates and winding.
Only the file, collision and final draw interfaces are mocked. Optional local
resources are read from the user's archives, never copied to the repository.
"""
import argparse
from pathlib import Path
import struct
import subprocess
import tempfile

import run_render_material_efx_impact as impact
from run_render_material_common import archive_paths
from run_render_material_efx_sampling import stage, ROOT
from run_render_material_inventory import load_archives

ROOTS = (
    "impacts/metalhit_large", "impacts/metalhit_small", "impacts/small_glass",
    "impacts/snowhit_large", "impacts/snowhit_small", "surfacehits/dirthit_large",
)
DECAL = (b"Decal\n{\nlife 400\nsize\n{\nstart 16\n}\n"
         b"shaders [ gfx/test/mark ]\n}\n")
HELD = b"Particle\n{\nlife 5000\nshaders [ gfx/test/held ]\n}\n"


def inputs(paths):
    rows = {"fx/test/decal.efx": DECAL, "fx/test/held.efx": HELD}
    if paths:
        _, effects, _ = load_archives(paths)
        for stem in ROOTS:
            key = "fx/" + stem + ".efx"
            rows[key] = effects[key]
    return (struct.pack("<I", len(rows)) +
            b"".join(struct.pack("<II", len(k), len(v)) + k.encode("ascii") + v
                     for k, v in rows.items()))


RENDERER = r"""
#include "tr_marks.c"

trGlobals_t tr;
refimport_t ri;
static world_t map;
static msurface_t floorSurface,*markSurface;
static mnode_t node;
static shader_t shader;
static srfTriangles_t tri;
static drawVert_t verts[4];
static int indices[]={0,2,1,0,3,2};
static unsigned flags;
void configureFloor(int cod1,int policy){
    int i;
    const int xy[4][2]={{1024,1024},{3072,1024},{3072,3072},{1024,3072}};
    memset(&map,0,sizeof(map));memset(&node,0,sizeof(node));
    memset(&floorSurface,0,sizeof(floorSurface));memset(&tri,0,sizeof(tri));
    memset(&shader,0,sizeof(shader));
    tr.world=&map;tr.visCount=1;
    map.isCod1=cod1;map.nodes=&node;map.surfaces=&floorSurface;
    map.numsurfaces=map.cod1WorldSurfaceCount=1;map.cod1FirstWorldSurface=0;
    flags=policy==1?SURF_NOIMPACT:policy==2?SURF_NOMARKS:policy==3?SURF_NODRAW:policy==4?SURF_SKY:0;
    map.cod1MarkFlags=&flags;shader.isSky=policy==5;
    shader.surfaceFlags=policy==6?SURF_NOMARKS:0;
    floorSurface.shader=&shader;floorSurface.data=(surfaceType_t*)&tri;
    markSurface=&floorSurface;node.firstmarksurface=&markSurface;
    node.nummarksurfaces=1;node.visframe=1;
    tri.surfaceType=SF_TRIANGLES;
    tri.numVerts=4;tri.verts=verts;tri.numIndexes=6;tri.indexes=indices;
    ClearBounds(tri.bounds[0],tri.bounds[1]);
    for(i=0;i<4;i++) {
        VectorSet(verts[i].xyz,xy[i][0],xy[i][1],0);
        VectorSet(verts[i].normal,0,0,1);
        AddPointToBounds(verts[i].xyz,tri.bounds[0],tri.bounds[1]);
    }
}
int trap_CM_MarkFragments(int orientation,const vec3_t *points,const vec3_t projection,
                          int maxPoints,vec3_t buf,int maxFragments,markFragment_t *fragments){
    return R_MarkFragments(orientation,points,projection,maxPoints,buf,maxFragments,fragments);
}
"""

MARKS = r"""
vmCvar_t cg_markTime;
extern markPoly_t cg_activeMarkPolys;
void configureFloor(int cod1,int policy);
void QDECL CG_Error(const char *msg,...){abort();}
static int zone=1,markPass,expectedAlpha,projected;
static int legacy,denied,fragments,drawnFrames;
static vec3_t origin={2048,2048,16},up={0,0,1},floorPoint={2048,2048,0};
static snapshot_t first;
int CG_Cod1RenderTestSolidCount(void){return 0;}
int CG_Cod1RenderTestInG(void){return zone;}
void CG_Trace(trace_t *t,const vec3_t a,const vec3_t mins,const vec3_t maxs,const vec3_t b,int sk,int mask){
    int i;
    if(mins||maxs||sk!=ENTITYNUM_NONE||mask!=MASK_SOLID)abort();
    ++traces;memset(t,0,sizeof(*t));t->fraction=1;
    t->plane.normal[2]=1;
    if(a[2]>0&&b[2]<=0)t->fraction=a[2]/(a[2]-b[2]);
    for(i=0;i<3;i++)t->endpos[i]=a[i]+t->fraction*(b[i]-a[i]);
    t->entityNum=t->fraction<1?ENTITYNUM_WORLD:ENTITYNUM_NONE;
}
void trap_R_AddPolyToScene(qhandle_t shader,int n,const polyVert_t*v){
    int i;
    if(!markPass)return;
    if(shader<=0||n<3||n>MAX_VERTS_ON_POLY)abort();
    ++projected;
    for(i=0;i<n;++i){
        if(fabs(v[i].xyz[0]-2048)>17||fabs(v[i].xyz[1]-2048)>17||
           fabs(v[i].xyz[2]-.05f)>.001f ||
           (expectedAlpha>=0&&v[i].modulate[3]!=expectedAlpha))abort();
    }
}
static int active(void){
    int n=0;
    markPoly_t *p=cg_activeMarkPolys.nextMark;
    while(p!=&cg_activeMarkPolys){if(!p||++n>MAX_MARK_POLYS)abort();p=p->nextMark;}
    return n;
}
"""

MAIN = r"""
static void reset(int test){
    CG_Cod1EfxShutdown();CG_Cod1EfxClear();CG_InitMarkPolys();
    cg.time=70000;cg_markTime.integer=10000;
    cgs.localServer=1;cgs.gametype=GT_SINGLE_PLAYER;cgs.cod1MapEntities=1;
    strcpy(cgs.mapname,test?"maps/render_test.bsp":"maps/pathfinder.bsp");
    AxisClear(cg.refdef.viewaxis);VectorSet(cg.refdef.vieworg,1848,2048,66);
    markPass=0;zone=1;projected=0;expectedAlpha=-1;
    ceState.random=0xa61579b3u;
    configureFloor(1,0);
}
static int ordinary(int index){
    int id=CG_Cod1EfxScriptRegister(files[index].path,allow,NULL);
    CHECK(id&&CG_Cod1EfxScriptPlay(id,origin,1,up,allow,NULL));
    CG_Cod1EfxAdd();
    return 0;
}
static int live(int index){
    int i,n;
    reset(0);
    CHECK(!ordinary(index));
    n=active();
    if(!n){++legacy;return 0;}
    CHECK(n==2);fragments+=n;
    for(i=1;i<=(index?1:9);i++){
        cg.time=70000+i*50;markPass=1;projected=0;
        if(!index)expectedAlpha=i<=4?255:255*(8-i)/4;
        CG_AddMarks();markPass=0;
        CHECK(projected==(i==9?0:2));++drawnFrames;
    }
    return 0;
}
static int boundaries(void){
    int i,id,liveId=0,n;
    unsigned random,spawned,played;
    uint64_t cache,scene,ticket,serial;
    reset(0);markPass=1;
    for(i=0;i<=6;++i){
        configureFloor(1,i);projected=0;
        CG_ImpactMark(7,floorPoint,up,0,1,1,1,1,qtrue,16,qtrue,400);
        CHECK(!projected);
        CG_Cod1ImpactMark(7,floorPoint,up,0,1,1,1,1,qtrue,16,qtrue,400);
        CHECK(projected==(i?0:2)&&!active());++denied;
    }
    reset(0);cgs.cod1MapEntities=0;CHECK(!ordinary(0)&&!active());
    reset(0);configureFloor(0,0);CHECK(!ordinary(0)&&!active());
    reset(0);cg_markTime.integer=0;CHECK(!ordinary(0)&&!active());
    reset(0);origin[2]=36;CHECK(!ordinary(0)&&!active());origin[2]=16;
    reset(0);zone=0;CHECK(!ordinary(0)&&active()==2);
    CG_Cod1EfxRangeClear();CHECK(active()==2);
    denied+=5;
    reset(1);zone=0;CHECK(!ordinary(0)&&!active());zone=1;
    id=CG_Cod1EfxScriptRegister(files[0].path,allow,NULL);CHECK(id);
    expectedAlpha=255;markPass=1;projected=0;
    cg.snap=NULL;
    CHECK(CG_Cod1EfxRangeSample(id,origin,1,up,allow,NULL,100)==-1&&!projected);
    cg.snap=&first;
    CHECK(CG_Cod1EfxRangeSample(id,origin,1,up,allow,NULL,0)==0&&!projected);
    CHECK(CG_Cod1EfxRangeSample(id,origin,1,up,allow,NULL,100)==2);
    CHECK(projected==2&&!active());markPass=0;
    CG_Cod1ImpactMark(7,floorPoint,up,0,1,1,1,1,qtrue,16,qfalse,400);
    CHECK(active()==2&&!ordinary(0)&&active()==4&&!ordinary(1));
    for(i=0;i<CE_LIVE;i++)if(ceState.live[i].used)++liveId;
    CHECK(liveId==1);
    n=++ceState.cacheCount;ceState.cache[n-1].mode=7;
    ceState.live[CE_LIVE-1].used=ceState.live[CE_LIVE-1].script=1;
    ceState.live[CE_LIVE-1].defId=n;
    ceState.live[CE_LIVE-1].scriptSerial=ceScriptSerial;
    ceState.live[CE_LIVE-1].scriptCacheGeneration=ceScriptCacheGeneration;
    ceState.live[CE_LIVE-1].scriptSceneGeneration=ceScriptSceneGeneration;
    ceMuzzle.count=1;ceMuzzle.shot[0].time=121;
    random=ceState.random;spawned=ceState.spawned;played=ceState.played;
    cache=ceScriptCacheGeneration;scene=ceScriptSceneGeneration;
    ticket=ceScriptTicket;serial=ceScriptSerial;zone=0;
    CG_Cod1EfxRangeClear();CG_Cod1EfxRangeClear();
    CHECK(active()==2&&ceState.live[CE_LIVE-1].used);
    for(i=0;i<CE_LIVE-1;i++){CHECK(!ceState.live[i].used);}
    CHECK(ceMuzzle.count==1&&ceMuzzle.shot[0].time==121&&ceState.cacheCount==n);
    CHECK(cache==ceScriptCacheGeneration&&scene==ceScriptSceneGeneration&&
          ticket==ceScriptTicket&&serial==ceScriptSerial);
    CHECK(random==ceState.random&&spawned==ceState.spawned&&played==ceState.played);
    CHECK(CG_Cod1EfxScriptRegister(files[0].path,allow,NULL)==id);
    reset(1);CHECK(!ordinary(0)&&active()==2);
    cg.time+=200;CHECK(!ordinary(0)&&active()==4);
    cg.time+=201;CG_AddMarks();CHECK(active()==2);
    CG_Cod1ImpactMark(7,floorPoint,up,0,1,1,1,1,qtrue,16,qfalse,400);
    CG_Cod1EfxRangeClear();CHECK(active()==2);
    reset(1);CHECK(!ordinary(0)&&active()==2);
    CG_Cod1ImpactMark(7,floorPoint,up,0,1,1,1,1,qtrue,16,qfalse,400);
    CHECK(active()==4);
    cg.time=70100;CG_Cod1RenderTestShiftMarks(0);CG_Cod1RenderTestShiftMarks(-15);
    CHECK(cg_activeMarkPolys.prevMark->time==70000);
    CG_Cod1RenderTestShiftMarks(100);
    CHECK(cg_activeMarkPolys.prevMark->time==70100&&cg_activeMarkPolys.nextMark->time==70000);
    cg.time=70500;CG_Cod1RenderTestShiftMarks(400);CG_AddMarks();
    CHECK(active()==2&&cg_activeMarkPolys.prevMark->time==70500);
    cg.time=INT_MAX-1;CG_Cod1RenderTestShiftMarks(cg.time-70500);
    CHECK(cg_activeMarkPolys.prevMark->time==INT_MAX-400);
    CG_AddMarks();CHECK(active()==2);
    reset(1);CHECK(!ordinary(0)&&active()==2);
    cg.time+=500;CG_Cod1RenderTestShiftMarks(20);CG_AddMarks();
    CHECK(!active());
    denied+=4;
    return 0;
}
int main(void){
    unsigned i;
    _setmode(_fileno(stdin),_O_BINARY);
    CHECK(fread(&count,4,1,stdin)==1&&count>=2&&count<=16);
    for(i=0;i<count;i++){
        unsigned len;
        CHECK(fread(&len,4,1,stdin)==1 && len>0 && len<CEFX_PATH);
        CHECK(fread(&files[i].n,4,1,stdin)==1 && files[i].n>0 && files[i].n<=CEFX_FILE_LIMIT);
        CHECK(fread(files[i].path,len,1,stdin)==1);
        files[i].raw=malloc(files[i].n);
        CHECK(files[i].raw && fread(files[i].raw,files[i].n,1,stdin)==1);
    }
    for(i=0;i<count;i++)if(i!=1){
        if(live(i)){printf("at %s: %s\n",files[i].path,lastLog);return 1;}
    }
    if(!legacy){CHECK(!boundaries());}
    CG_Cod1EfxShutdown();
    CHECK(!opened&&closes==reads);
    for(i=0;i<count;i++)free(files[i].raw);
    printf("roots=%u lost=%d fragments=%d frames=%d negatives=%d\n",
           count-1,legacy,fragments,drawnFrames,denied);
    return 0;
}
"""


def source():
    head = impact.source().split(impact.MAIN)[0]
    head = "\n".join(line for line in head.splitlines() if not line.startswith((
        "int CG_Cod1RenderTestSolidCount(", "vmCvar_t cg_markTime;", "int CG_Cod1RenderTestInG(", "int CG_Cod1RangeProject(",
        "int CG_Cod1RangeDrawMark(", "void CG_Cod1RenderTestClearMarks(", "void CG_Cod1RenderTestShiftMarks(", "void CG_Cod1ScriptImpactMark(",
        "void trap_R_AddPolyToScene("))) + "\n"
    return head[:head.index("void CG_Trace(")] + MARKS + head[head.index("static int check("):] + MAIN


def stage_marks(work):
    for name in ("cgame/cg_marks.c", "renderer/tr_marks.c"):
        path = ROOT / "tools/source-revisions/campaign/src" / name
        if not path.exists():
            path = ROOT / "src" / name
        (work.parent / name).write_bytes(path.read_bytes())
    (work / "world.c").write_text(RENDERER, encoding="utf-8")


def probe(payload, asan, overrides=None, compile_units=False):
    with tempfile.TemporaryDirectory(prefix="render_fx_decal_") as tmp:
        work = stage(Path(tmp))
        stage_marks(work)
        for filename, text in (overrides or {}).items():
            (work / Path(filename).name).write_text(text, encoding="utf-8")
        (work / "probe.c").write_text(source(), encoding="utf-8")
        cmd = ["cl", "/nologo", "/std:c11", "/MT", "/W3", "/DNDEBUG", "/DWIN32", "/D_WINDOWS",
               "/DCGAMEDLL", "/D_CRT_SECURE_NO_WARNINGS", "/Gy", "/I.", "/I../game",
               "/I../renderer", "/I../qcommon"]
        cmd += ["/Od", "/Zi", "/fsanitize=address"] if asan else ["/O2"]
        if compile_units:
            subprocess.run(cmd + ["/c", "cg_effects.c", "cg_ents.c"], cwd=work, check=True)
        subprocess.run(cmd + ["probe.c", "world.c", "cg_marks.c", "../game/q_math.c", "../game/q_shared.c",
                              "/link", "/OPT:REF", "/incremental:no"], cwd=work, check=True)
        return subprocess.run([work / "probe.exe"], cwd=work, input=payload, stdout=subprocess.PIPE)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    source_args = parser.add_mutually_exclusive_group()
    source_args.add_argument("--main", type=Path)
    source_args.add_argument("--manifest", type=Path)
    parser.add_argument("--asan", action="store_true")
    parser.add_argument("--compile-units", action="store_true")
    args = parser.parse_args()
    result = probe(inputs(archive_paths(args)), args.asan, compile_units=args.compile_units)
    print(result.stdout.decode("ascii", "replace"), end="")
    if result.returncode or b"lost=0 " not in result.stdout:
        raise SystemExit(result.returncode or 1)
