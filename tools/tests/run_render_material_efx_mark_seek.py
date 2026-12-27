"""Trace clocked script Decals through CG_Trace, CG_ImpactMarkEx and R_MarkFragments.

Use the actual scheduler and projector on the same pair of upward-facing
triangles for ordinary frames and reverse-order samples. Engine collision,
resource handles, VFS and draw submissions are the only mocked boundaries.
"""
import argparse
from pathlib import Path
import struct
import subprocess
import tempfile

import run_render_material_efx_decal as decal
import run_render_material_efx_trace as trace
from run_render_material_common import archive_paths
from run_render_material_efx_sampling import stage, ROOT
from run_render_material_inventory import parse_fx, load_archives

ROOTS = decal.ROOTS + (
    "cannon/brick", "cannon/wood_close", "explosions/berlin_explosion",
    "explosions/grenade1", "explosions/grenade2", "explosions/grenade3",
    "impacts/default_hit", "impacts/large_brick", "impacts/large_glass",
    "impacts/large_gravel", "impacts/large_gravel2", "impacts/large_plaster",
    "impacts/large_rock", "impacts/newimps/blast_gen", "impacts/newimps/blast_gen2",
    "impacts/newimps/blast_gen3", "impacts/newimps/dirthit_mortar2daymarked", "impacts/newimps/v_blast1",
    "impacts/newimps/v_blast1dirt", "impacts/newimps/v_blast1wood", "impacts/small_brick",
    "impacts/small_concrete", "impacts/small_gravel", "impacts/small_gravel2",
    "impacts/small_plaster", "impacts/small_rock", "impacts/snow_mortar",
    "impacts/snow_mortarlite", "impacts/woodhit_small", "surfacehits/mortarimpact_snow_nolight2",
)

RUN = b"FxRunner\n{\nplayfx [ test/decal ]\n}\n"


def inputs(paths):
    rows = {
        "fx/test/runner.efx": RUN,
        "fx/test/ordered.efx": RUN + decal.DECAL.replace(b"/mark", b"/initial") + trace.LEAF,
        "fx/test/death.efx": trace.DEATH.replace(b"test/end", b"test/decal"),
        "fx/test/decal.efx": decal.DECAL,
        "fx/test/cap.efx": RUN.replace(b"test/decal", b"test/many"),
        "fx/test/many.efx": decal.DECAL.replace(b"life", b"count 128\nlife")*5,
        "fx/test/physical.efx": trace.MODEL.replace(b"test/end", b"test/decal"),
        "fx/test/mixed.efx": trace.MODEL.replace(b"test/end", b"test/decal") + trace.LEAF + RUN,
        "fx/test/rolled.efx": RUN.replace(b"playfx", b"spawnflags randRotAroundFwd\nplayfx"),
        "fx/test/shared.efx": RUN + RUN,
        "fx/test/composite.efx": trace.LEAF + decal.DECAL + trace.MODEL.replace(b"test/end", b"test/decal"),
    }
    checks = [0, 1, 2, 3]
    if paths:
        _, effects, _ = load_archives(paths)
        graph = parse_fx(effects, False)
        pending = []
        for stem in ROOTS:
            key = "fx/" + stem + ".efx"
            checks.append(len(rows))
            rows[key] = effects[key]
            pending.append(key)
        while pending:
            for child in graph[pending.pop()]["children"]:
                if child not in rows:
                    rows[child] = effects[child]
                    pending.append(child)
    return (struct.pack("<II", len(rows), len(checks)) +
            b"".join(struct.pack("<I", index) for index in checks) +
            b"".join(struct.pack("<II", len(k), len(v)) + k.encode("ascii") + v
                     for k, v in rows.items()))


SUPPORT = r"""
vmCvar_t cg_markTime;
extern markPoly_t cg_activeMarkPolys;
void configureFloor(int cod1,int policy);
void QDECL CG_Error(const char *msg,...){abort();}
static int zone=1,markHook,projectors,drawMarks;
int CG_Cod1RenderTestInG(void){return zone;}
void projectHook(void){
    int action=markHook;
    ++projectors;
    if(range&&ceState.random!=host)abort();
    markHook=0;
    switch(action) {
    case 1:CG_Cod1EfxRangeClear();break;
    case 2:CG_Cod1EfxScriptClear();break;
    case 3:CG_Cod1EfxShutdown();break;
    case 4:++cgs.processedSnapshotNum;break;
    case 5:++cg.snap->serverTime;break;
    case 6:cg.nextSnap=&second;break;
    case 7:zone=0;break;
    case 8:cg_markTime.integer=0;break;
    case 9:nested=sample(idProbe,20);break;
    case 10:host+=17;ceState.random=host;++ceState.played;break;
    case 11:cg_entities[2].nextState.solid=123;CG_BuildSolidList();break;
    case 12:admitted=0;break;
    }
}
static int active(void){
    int n=0;
    markPoly_t *p=cg_activeMarkPolys.nextMark;
    while(p!=&cg_activeMarkPolys){if(!p||++n>MAX_MARK_POLYS)abort();p=p->nextMark;}
    return n;
}
static void drawLive(void){
    int before=polygons;
    CG_AddMarks();
    if(stageMode)drawMarks+=polygons-before;
    CG_Cod1EfxAdd();
}
"""

MAIN = r"""
static vec3_t origin={2048,2048,16},dir={0,0,1};
static int roots,legacy,negative,frames,submitted,occupied,allTraces,most;
static unsigned digest=2166136261u;
static int directed;
static int polygonsNow[STEPS],lightsNow[STEPS],refsNow[STEPS],tracesNow[STEPS];
static int projectsNow[STEPS],markRoots;
static unsigned hashNow[STEPS];
static void world(void){
    cg.snap=&first;cg.nextSnap=NULL;
    first.serverTime=70000;second.serverTime=70050;
    first.numEntities=2;first.entities[0].number=1;first.entities[1].number=2;
    second.numEntities=1;second.entities[0].number=3;
    cg_entities[1].currentState.number=1;cg_entities[1].currentState.eType=ET_ITEM;
    cg_entities[1].nextState.solid=11;
    cg_entities[2].currentState.number=2;cg_entities[2].currentState.eType=ET_GENERAL;
    cg_entities[2].currentState.solid=123;cg_entities[2].nextState.solid=0;
    cg_entities[3].currentState.number=3;cg_entities[3].currentState.eType=ET_MOVER;
    cg_entities[3].currentState.solid=SOLID_BMODEL;cg_entities[3].nextState.solid=SOLID_BMODEL;
    cg_entities[3].nextState.eFlags=0;
    cg.nextFrameTeleport=cg.thisFrameTeleport=0;
    cg.physicsTime=70000;cgs.processedSnapshotNum=8;
    VectorSet(cg.refdef.vieworg,1848,2048,66);AxisClear(cg.refdef.viewaxis);
    cg.refdef.rdflags|=RDF_COD1_RANGE_CLOCK;
    admitted=enabled=1;cg.time=70000;
    CG_BuildSolidList();
    CG_InitMarkPolys();cg_markTime.integer=10000;
    configureFloor(1,0);zone=1;projectors=0;
}
static int sample(int id,int ms) {
    return CG_Cod1EfxRangeSample(id,origin,directed,dir,allow,NULL,ms);
}
static int reference(int id,int ms,int frame){
    int i,at;
    cg.time=0;CG_InitMarkPolys();CG_Cod1EfxClear();ceState.random=0xa61579b3U;
    ceState.dropped=ceState.spawned=0;
    traces=projectors=0;traceHash=2166136261u;range=0;
    CHECK(CG_Cod1EfxScriptPlay(id,origin,directed,dir,allow,NULL));
    for(at=0;at<ms;at+=50) {
        cg.time=at;drawLive();
    }
    cg.time=ms;step=frame;stageMode=2;offset=0;
    polygons=lights=refs=marks=models=0;
    drawLive();
    stageMode=0;
    CHECK(!marks&&!transformed&&!ceState.dropped);
    sizes[step]=offset;
    polygonsNow[step]=polygons;lightsNow[step]=lights;refsNow[step]=refs;
    projectsNow[step]=projectors;
    tracesNow[step]=traces;hashNow[step]=traceHash;
    if(polygons+lights+refs)++submitted;
    digest=(digest^(unsigned)ms)*16777619u;
    digest=(digest^ceState.random)*16777619u;
    digest=(digest^traceHash)*16777619u;
    digest=(digest^ceState.spawned)*16777619u;
    for(i=0;i<offset;i++)digest=(digest^baseline[step][i])*16777619u;
    return 0;
}
static int verify(int id,int ms,int frame){
    int i,n;
    markPoly_t before[2];
    CHECK(active()==2);
    before[0]=*cg_activeMarkPolys.nextMark;
    before[1]=*cg_activeMarkPolys.prevMark;
    uint64_t serial=ceScriptSerial,scene=ceScriptSceneGeneration;
    cg.time=70000+frame;
    host=ceState.random=13579864u;
    ceState.clock=cg.time+127;ceState.clockValid=1;
    ceState.budgetTime=cg.time+7;ceState.budget=117;
    ceState.allocCursor=81;ceState.live[80].used=1;ceState.live[80].depth=77;
    ceState.spawned=ceState.played=ceState.collided=ceState.dropped=124;
    step=frame;stageMode=6;offset=0;polygons=lights=refs=marks=0;
    range=1;traces=projectors=0;traceHash=2166136261u;
    n=sample(id,ms);stageMode=0;range=0;
    CHECK(active()==2&&!memcmp(&before[0],cg_activeMarkPolys.nextMark,sizeof(markPoly_t)));
    CHECK(!memcmp(&before[1],cg_activeMarkPolys.prevMark,sizeof(markPoly_t)));
    CHECK(projectors==projectsNow[step]);
    if(n<0||traces!=tracesNow[step]||hashNow[step]!=traceHash)
        printf("frame=%d ms=%d got=%d traces=%d expected=%d hash=%08x expected=%08x\n",
            frame,ms,n,traces,tracesNow[step],traceHash,hashNow[step]);
    CHECK(n>=0 && offset==sizes[step] && traces==tracesNow[step] && traceHash==hashNow[step]);
    CHECK(polygons==polygonsNow[step]&&lights==lightsNow[step]&&refs==refsNow[step]);
    CHECK(!marks&&!transformed&&ceState.random==host&&cg.time==70000+frame);
    CHECK(ceState.clock==cg.time+127&&ceState.clockValid&&ceState.budgetTime==cg.time+7&&ceState.budget==117);
    CHECK(ceState.allocCursor==81&&ceState.live[80].depth==77);
    CHECK(ceState.spawned==124&&ceState.played==124&&ceState.collided==124&&ceState.dropped==124);
    CHECK(ceScriptSerial==serial&&ceScriptSceneGeneration==scene);
    for(i=0;i<CE_LIVE;i++){CHECK(ceState.live[i].used==(i==80));}
    ++frames;occupied+=n;allTraces+=traces;
    if(most<traces)most=traces;
    return 0;
}
static int compare(int index){
    static const int ages[]={0,1,7,49,50,136,137,150,166,200,250,300,350,399,400,401,549,550,551,905,1800,3250};
    int i,id,n=sizeof(ages)/sizeof(*ages),observed;
    const char *path=files[index].path;
    int start=drawMarks;
    vec3_t floorPoint={2048,2048,0};
    CG_Cod1EfxShutdown();CG_Cod1EfxClear();world();
    directed=1;collision=0;
    id=CG_Cod1EfxScriptRegister(path,allow,NULL);CHECK(id);
    polygons=lights=refs=marks=0;
    observed=sample(id,0);
    ++roots;
    if(observed==-1)++legacy;
    else {CHECK(observed>=0);}
    for(collision=0;collision<5;collision++) {
        directed=(collision!=4);
        if(collision==1 && index>=11)directed=CG_Cod1EfxRangeGrounded(id);
        for(i=0;i<n;++i){CHECK(!reference(id,ages[i],i));}
        if(observed!=-1){
            CG_Cod1EfxClear();CG_InitMarkPolys();
            cg.time=70000;
            CG_Cod1ImpactMark(7,floorPoint,dir,0,1,1,1,1,qtrue,16,qfalse,400);
            CHECK(active()==2);
            for(i=n-1;i>=0;i--){CHECK(!verify(id,ages[i],i));}
            polygons=lights=refs=traces=0;
            CHECK(sample(id,86400000)==0);
            CHECK(!polygons&&!lights&&!refs);
            if(most<traces)most=traces;
        }
    }
    if(drawMarks>start)++markRoots;else printf("no-range-hit %s\n",path);
    return 0;
}
static int direction(void) {
    int i,id,child;
    static const int expected[]={1,1,0,1,1,1,0,1,1,1,1};
    unsigned random,played;
    uint64_t serial;
    CG_Cod1EfxShutdown();CG_Cod1EfxClear();world();
    CHECK(!CG_Cod1EfxRangeGrounded(0)&&!CG_Cod1EfxRangeGrounded(-1));
    for(i=0;i<(int)(sizeof(expected)/sizeof(*expected));i++) {
        id=CG_Cod1EfxScriptRegister(files[i].path,allow,NULL);CHECK(id);
        random=ceState.random;played=ceState.played;serial=ceScriptSerial;
        CHECK(CG_Cod1EfxRangeGrounded(id)==expected[i]);
        CHECK(CG_Cod1EfxRangeGrounded(id)==expected[i]);
        CHECK(ceState.random==random&&ceState.played==played&&ceScriptSerial==serial);
    }
    id=CG_Cod1EfxScriptRegister(files[0].path,allow,NULL);CHECK(id);
    child=ceState.cache[id-1].child[0][0];CHECK(child);
    ceState.cache[id-1].child[0][0]=id;CHECK(!CG_Cod1EfxRangeGrounded(id));
    ceState.cache[id-1].child[0][0]=CE_CACHE+1;CHECK(!CG_Cod1EfxRangeGrounded(id));
    ceState.cache[id-1].child[0][0]=child;
    ceState.cache[child-1].state=1;CHECK(!CG_Cod1EfxRangeGrounded(id));
    ceState.cache[child-1].state=2;CHECK(CG_Cod1EfxRangeGrounded(id));
    ceState.cache[child-1].mode=7;CHECK(!CG_Cod1EfxRangeGrounded(id));
    ceState.cache[child-1].mode=6;
    ceState.cache[id-1].def->prim[0].spawn|=CE_SPHERE|CE_AXIS;
    CHECK(!CG_Cod1EfxRangeGrounded(id));
    strcpy(cgs.mapname,"maps/pathfinder.bsp");CHECK(!CG_Cod1EfxRangeGrounded(child));
    CG_Cod1EfxShutdown();world();CHECK(!CG_Cod1EfxRangeGrounded(id));
    return 0;
}
static int boundaries(void){
    int i,id,n;
    unsigned played;
    directed=collision=1;
    CG_Cod1EfxShutdown();CG_Cod1EfxClear();world();
    id=CG_Cod1EfxScriptRegister(files[0].path,allow,NULL);CHECK(id);
    CHECK(!cg_numSolidEntities&&cg_numTriggerEntities==1);
    polygons=lights=refs=0;
    CHECK(sample(id,0)==0&&!polygons);
    CHECK(sample(id,1)==2&&polygons==2&&!active());
    CHECK(sample(id,400)==2&&polygons==4&&!active());
    CHECK(sample(id,401)==0&&polygons==4&&!active());
    polygons=0;
    origin[2]=36;CHECK(sample(id,200)==0&&!polygons);origin[2]=16;
    zone=0;CHECK(sample(id,1)==-1&&!polygons);zone=1;
    cg_markTime.integer=0;CHECK(sample(id,1)==0&&!polygons);cg_markTime.integer=5000;
    cg.snap=NULL;CHECK(sample(id,1)==-1);cg.snap=&first;
    cg.nextSnap=&second;CG_BuildSolidList();traces=0;
    CHECK(cg_numSolidEntities==1&&sample(id,50)==-1&&!traces);
    cg.nextFrameTeleport=1;CG_BuildSolidList();
    CHECK(!cg_numSolidEntities&&sample(id,50)==2&&traces>0);
    negative+=10;
    for(i=1;i<=12;i++){
        CG_Cod1EfxShutdown();CG_Cod1EfxClear();world();
        id=idProbe=CG_Cod1EfxScriptRegister(files[0].path,allow,NULL);CHECK(id);
        polygons=lights=refs=traces=transformed=0;
        host=ceState.random=371u;played=ceState.played;
        markHook=i;range=1;n=sample(id,150);range=0;
        CHECK(!markHook&&traces>=1&&!active());
        if(i==9){CHECK(n==2&&nested==-2);}
        else if(i==10){CHECK(n==2&&ceState.random==388u&&ceState.played==played+1);}
        else {CHECK(n==-2&&!polygons&&!lights&&!refs);}
        CHECK(i==3||ceState.random==host);
        ++negative;
    }
    CG_Cod1EfxShutdown();CG_Cod1EfxClear();world();
    id=CG_Cod1EfxScriptRegister(files[4].path,allow,NULL);CHECK(id);
    polygons=lights=refs=traces=0;
    CHECK(sample(id,150)==-2&&!polygons&&!lights&&!refs&&!active());
    CHECK(projectors==MAX_MARK_POLYS/2+1);
    ++negative;
    for(i=0;i<CE_LIVE;i++){CHECK(!ceState.live[i].used);}
    return 0;
}
int main(void){
    unsigned i,index[256],checks;
    _setmode(_fileno(stdin),_O_BINARY);
    CHECK(fread(&count,4,1,stdin)==1&&count>0&&count<=512);
    CHECK(fread(&checks,4,1,stdin)==1&&checks>0&&checks<=256);
    CHECK(fread(index,4,checks,stdin)==checks);
    for(i=0;i<count;i++){
        unsigned len;
        CHECK(fread(&len,4,1,stdin)==1 && len>0 && len<CEFX_PATH);
        CHECK(fread(&files[i].n,4,1,stdin)==1 && files[i].n>0 && files[i].n<=CEFX_FILE_LIMIT);
        CHECK(fread(files[i].path,len,1,stdin)==1);
        files[i].raw=malloc(files[i].n);
        CHECK(files[i].raw && fread(files[i].raw,files[i].n,1,stdin)==1);
    }
    cgs.localServer=1;cgs.gametype=GT_SINGLE_PLAYER;cgs.cod1MapEntities=1;
    strcpy(cgs.mapname,"maps/render_test.bsp");
    for(i=0;i<checks;i++){
        CHECK(index[i]<count);
        if(compare(index[i])){printf("at %s: %s\n",files[index[i]].path,lastLog);return 1;}
    }
    CHECK(submitted&&drawMarks&&markRoots==roots);
    if(!legacy){CHECK(!boundaries());CHECK(!direction());}
    CG_Cod1EfxShutdown();
    CHECK(!opened&&closes==reads&&!marks);
    for(i=0;i<count;i++)free(files[i].raw);
    printf("roots=%d rejected=%d negatives=%d files=%u frames=%d bytes=%d live=%d drawn=%d markRoots=%d visibleFragments=%d traces=%d max=%d reference=%08x\n",
           roots,legacy,negative,count,frames,compared,occupied,submitted,markRoots,drawMarks,allTraces,most,digest);
    return 0;
}
"""


def source(predictor):
    # trace.source compiles the active solid list and CG_Trace. Use the
    # renderer for all mark work instead of the previous no-marks traps.
    head = trace.source(predictor).split(trace.MAIN, 1)[0]
    head = head.replace(trace.TRAPS[trace.TRAPS.index("void CG_ImpactMark("):], "")
    head = "\n".join(line for line in head.splitlines() if not line.startswith((
        "vmCvar_t cg_markTime;", "int CG_Cod1RenderTestInG(", "int CG_Cod1RangeProject(",
        "int CG_Cod1RangeDrawMark(", "void CG_Cod1RenderTestClearMarks(", "void CG_Cod1RenderTestShiftMarks(", "void CG_Cod1ScriptImpactMark(")))
    head = head.replace("collision==1?.25f:1", "(collision==1||collision==4)&&a[2]>0&&b[2]<=0?a[2]/(a[2]-b[2]):1")
    head = head.replace("#define STEPS 16", "#define STEPS 24")
    head = head.replace("polygons++;capture(&h,", "polygons++;capture(&n,4);capture(&h,")
    return head + SUPPORT + MAIN



def probe(payload, asan, overrides=None, compile_units=False, transform=None):
    with tempfile.TemporaryDirectory(prefix="render_fx_mark_seek_") as tmp:
        work = stage(Path(tmp))
        decal.stage_marks(work)
        renderer = decal.RENDERER.replace("    return R_MarkFragments(",
                                          "    extern void projectHook(void);projectHook();\n    return R_MarkFragments(")
        (work / "world.c").write_text(renderer, encoding="utf-8")
        rel = Path("src/cgame/cg_predict.c")
        predictor = ROOT / "tools/source-revisions/campaign" / rel
        if not predictor.exists():
            predictor = ROOT / rel
        (work / "cg_predict.c").write_bytes(predictor.read_bytes())
        for filename, text in (overrides or {}).items():
            (work / Path(filename).name).write_text(text, encoding="utf-8")
        core = source((work / "cg_predict.c").read_text("utf-8"))
        (work / "probe.c").write_text(transform(work, core) if transform else core, encoding="utf-8")
        cmd = ["cl", "/nologo", "/std:c11", "/MT", "/W3", "/DNDEBUG", "/DWIN32", "/D_WINDOWS",
               "/DCGAMEDLL", "/D_CRT_SECURE_NO_WARNINGS", "/Gy", "/I.", "/I../game",
               "/I../renderer", "/I../qcommon"]
        cmd += ["/Od", "/Zi", "/fsanitize=address"] if asan else ["/O2"]
        if compile_units:
            subprocess.run(cmd + ["/c", "cg_effects.c", "cg_ents.c", "cg_predict.c"], cwd=work, check=True)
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
    if result.returncode or b"rejected=0 " not in result.stdout:
        raise SystemExit(result.returncode or 1)
