"""Verify isolated natural-expiry, model and world-trace captures on the actual CGAME scheduler.

The probe compiles the active solid list and CG_Trace. Only the engine's
collision, VFS and rendering boundaries are mocked. --main or --manifest
adds the local user library. No campaign or graphics process is launched.
"""
import argparse
from pathlib import Path
import struct
import subprocess
import tempfile

import run_render_material_efx_impact as impact
from run_render_material_common import archive_paths
from run_render_material_efx_sampling import stage, ROOT
from run_render_material_inventory import parse_fx, load_archives

ROOTS = (
    "cannon/dirt", "cannon/glass", "cannon/woodplank", "explosions/exploder_brick",
    "explosions/flameout_part2", "explosions/grenade_molotov", "explosions/grenade_snow",
    "explosions/grenade_water", "explosions/metal_b", "explosions/metal_bbackup",
    "explosions/newmetal_b", "explosions/newmetal_c", "explosions/v2_exlosion", "fire/testj2",
    "impacts/bark", "impacts/coolaidmanbrick", "impacts/coolaidmanconcrete", "impacts/grass",
    "impacts/ground", "impacts/leafs", "impacts/small_foliage", "impacts/small_grass", "impacts/stick",
    "surfacehits/mortarimpact_snow", "surfacehits/mortarimpact_snow_nolight", "surfacehits/radstones1",
    "surfacehits/radstones1sml", "water/grenade_base",
)

LEAF = (b"Particle\n{\nlife 650\nvelocity 50 0 0\n"
        b"acceleration 0 5 0\nshaders [ gfx/test/leaf ]\n}\n")
DEATH = (b"Particle\n{\nflags deathFx\nlife 137\nvelocity 10 0 0\n"
         b"shaders [ gfx/test/glow ]\ndeathfx [ test/end ]\n}\n")
MODEL = (b"Emitter\n{\nflags useModel usePhysics impactFx impactKills\nlife 1000\n"
         b"velocity 0 0 -12\nmodels [ xmodel/fixture ]\nimpactfx [ test/end ]\n}\n")


def inputs(paths):
    rows = {
        "fx/test/expire.efx": DEATH,
        "fx/test/impact.efx": MODEL,
        "fx/test/bounce.efx": MODEL.replace(b"impactFx impactKills", b"").replace(
            b"impactfx [ test/end ]", b"bounce 0.6\nangledelta 0 0 14"),
        "fx/test/physical.efx": LEAF.replace(b"life", b"flags usePhysics impactKills\nlife"),
        "fx/test/nested.efx": DEATH.replace(b"test/end", b"test/impact"),
        "fx/test/end.efx": LEAF,
    }
    checks = list(range(5))
    # Fill the pool in cursor order, then expire all but its final row.
    # A death child occupying slot zero waits for the next scheduler frame.
    brief = LEAF.replace(b"life 650", b"count 128\nlife 20")
    rows["fx/test/wrap.efx"] = brief*15 + brief.replace(b"128", b"127") + DEATH
    rows["fx/test/tracecap.efx"] = rows["fx/test/physical.efx"].replace(b"life 650", b"count 128\nlife 5900")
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


TRAPS = r"""
#include "../game/bg_cod1_character_contact.h"
centity_t cg_entities[MAX_GENTITIES];
static snapshot_t first,second;
static int collision,hook,range,nested,idProbe,transformed,limit;
static int sample(int id,int ms);
static unsigned host,traceHash;
static void hashbytes(const void*memory,int n){
    const unsigned char*p=(const unsigned char*)memory;
    while(n-->0)traceHash=(traceHash^*p++)*16777619u;
}
clipHandle_t trap_CM_InlineModel(int index){abort();return 0;}
clipHandle_t trap_CM_TempBoxModel(const vec3_t mins,const vec3_t maxs){return 9;}
clipHandle_t trap_CM_TempCapsuleModel(const vec3_t mins,const vec3_t maxs){abort();return 0;}
void trap_CM_TransformedBoxTrace(trace_t *t,const vec3_t a,const vec3_t b,
    const vec3_t mins,const vec3_t maxs,clipHandle_t m,int mask,const vec3_t o,const vec3_t r){
    if(m!=9)abort();memset(t,0,sizeof(*t));t->fraction=.1f;++transformed;
}
void trap_CM_TransformedCapsuleTrace(trace_t *t,const vec3_t a,const vec3_t b,
    const vec3_t mins,const vec3_t maxs,clipHandle_t m,int mask,const vec3_t o,const vec3_t r){abort();}
void trap_CM_BoxTrace(trace_t *t,const vec3_t a,const vec3_t b,
                      const vec3_t mins,const vec3_t maxs,clipHandle_t m,int mask){
    int i,action=hook;
    if(mins||maxs||m||mask!=MASK_SOLID||(range&&ceState.random!=host))abort();
    ++traces;hashbytes(a,sizeof(vec3_t));hashbytes(b,sizeof(vec3_t));
    memset(t,0,sizeof(*t));t->fraction=collision==1?.25f:1;
    t->plane.normal[2]=1;
    if(collision==2)t->startsolid=1;
    if(collision==3)t->allsolid=1;
    for(i=0;i<3;i++)t->endpos[i]=a[i]+t->fraction*(b[i]-a[i]);
    hook=0;
    switch(action) {
    case 1:CG_Cod1EfxScriptClear();break;
    case 2:CG_Cod1EfxShutdown();break;
    case 3:++cgs.processedSnapshotNum;break;
    case 4:++cg.snap->serverTime;break;
    case 5:cg.nextSnap=&second;break;
    case 6:cg.refdef.vieworg[1]+=40;break;
    case 7:++cg.physicsTime;break;
    case 8:admitted=0;break;
    case 9:nested=sample(idProbe,20);break;
    case 10:host+=17;ceState.random=host;++ceState.played;break;
    case 11:cg_entities[2].nextState.solid=123;CG_BuildSolidList();break;
    case 12:t->fraction=-1.0f;break;
    case 13:t->fraction=.3f;t->plane.normal[0]=NAN;break;
    case 14:cg.refdef.rdflags^=RDF_COD1_RANGE_CLOCK;break;
    }
}
void CG_ImpactMark(qhandle_t h,const vec3_t org,const vec3_t dir,float angle,
                   float r,float g,float b,float a,qboolean fade,float radius,qboolean temp,int duration){abort();}
void CG_Cod1ImpactMark(qhandle_t h,const vec3_t org,const vec3_t dir,float angle,
                   float r,float g,float b,float a,qboolean fade,float radius,qboolean temp,int duration){abort();}
"""

MAIN = r"""
static vec3_t origin={30,50,100},dir={0,0,1};
static int roots,legacy,negative,frames,submitted,occupied,modelFrames,allTraces,most;
static unsigned digest=2166136261u;
static int directed;
static int polygonsNow[STEPS],lightsNow[STEPS],refsNow[STEPS],tracesNow[STEPS];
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
    VectorClear(cg.refdef.vieworg);AxisClear(cg.refdef.viewaxis);
    cg.refdef.rdflags|=RDF_COD1_RANGE_CLOCK;
    admitted=enabled=1;cg.time=70000;
    CG_BuildSolidList();
}
static int sample(int id,int ms) {
    return CG_Cod1EfxRangeSample(id,origin,directed,dir,allow,NULL,ms);
}
static int reference(int id,int ms,int frame){
    int i,at;
    cg.time=0;CG_Cod1EfxClear();ceState.random=0xa61579b3U;
    ceState.dropped=ceState.spawned=0;
    traces=0;traceHash=2166136261u;range=0;
    CHECK(CG_Cod1EfxScriptPlay(id,origin,directed,dir,allow,NULL));
    for(at=0;at<ms;at+=50) {
        cg.time=at;CG_Cod1EfxAdd();
    }
    cg.time=ms;step=frame;stageMode=2;offset=0;
    polygons=lights=refs=marks=models=0;
    CG_Cod1EfxAdd();
    stageMode=0;
    CHECK(!marks&&!transformed&&!ceState.dropped);
    sizes[step]=offset;
    polygonsNow[step]=polygons;lightsNow[step]=lights;refsNow[step]=refs;
    tracesNow[step]=traces;hashNow[step]=traceHash;
    if(polygons+lights+refs)++submitted;
    if(models)++modelFrames;
    digest=(digest^(unsigned)ms)*16777619u;
    digest=(digest^ceState.random)*16777619u;
    digest=(digest^traceHash)*16777619u;
    digest=(digest^ceState.spawned)*16777619u;
    for(i=0;i<offset;i++)digest=(digest^baseline[step][i])*16777619u;
    return 0;
}
static int verify(int id,int ms,int frame){
    int i,n;
    uint64_t serial=ceScriptSerial,scene=ceScriptSceneGeneration;
    cg.time=70000+frame;
    host=ceState.random=13579864u;
    ceState.clock=cg.time+127;ceState.clockValid=1;
    ceState.budgetTime=cg.time+7;ceState.budget=117;
    ceState.allocCursor=81;ceState.live[80].used=1;ceState.live[80].depth=77;
    ceState.spawned=ceState.played=ceState.collided=ceState.dropped=124;
    step=frame;stageMode=6;offset=0;polygons=lights=refs=marks=0;
    range=1;traces=0;traceHash=2166136261u;
    n=sample(id,ms);stageMode=0;range=0;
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
    static const int ages[]={0,7,49,50,136,137,150,166,200,401,905,1800,3250};
    int i,id,n=sizeof(ages)/sizeof(*ages),observed;
    const char *path=files[index].path;
    CG_Cod1EfxShutdown();CG_Cod1EfxClear();world();
    directed=!strncmp(path,"fx/impacts/",11);
    id=CG_Cod1EfxScriptRegister(path,allow,NULL);CHECK(id);
    polygons=lights=refs=marks=0;
    observed=sample(id,0);
    ++roots;
    if(observed==-1)++legacy;
    else {CHECK(observed>=0);}
    for(collision=0;collision<4;collision++) {
        for(i=0;i<n;++i){CHECK(!reference(id,ages[i],i));}
        if(observed!=-1){
            CG_Cod1EfxClear();
            for(i=n-1;i>=0;i--){CHECK(!verify(id,ages[i],i));}
            polygons=lights=refs=traces=0;
            CHECK(sample(id,86400000)==0);
            CHECK(!polygons&&!lights&&!refs);
            if(most<traces)most=traces;
        }
    }
    return 0;
}
static int boundaries(void){
    int i,id,pure,n;
    unsigned played;
    directed=collision=0;
    CG_Cod1EfxShutdown();CG_Cod1EfxClear();world();
    id=CG_Cod1EfxScriptRegister(files[1].path,allow,NULL);CHECK(id);
    pure=CG_Cod1EfxScriptRegister(files[0].path,allow,NULL);CHECK(pure);
    CHECK(cg_numSolidEntities==0&&cg_numTriggerEntities==1&&sample(id,50)>0);
    cg.nextSnap=&second;CG_BuildSolidList();traces=0;
    CHECK(cg_numSolidEntities==1&&sample(id,50)==-1&&!traces);
    CHECK(sample(pure,138)>0&&!traces);
    cg.nextFrameTeleport=1;CG_BuildSolidList();
    CHECK(!cg_numSolidEntities&&sample(id,50)>0&&traces>0);
    cg.nextFrameTeleport=0;cg_entities[3].nextState.eFlags=EF_NONSOLID_BMODEL;
    CG_BuildSolidList();CHECK(!cg_numSolidEntities&&sample(id,50)>0);
    negative+=2;
    for(i=1;i<=14;i++){
        CG_Cod1EfxShutdown();CG_Cod1EfxClear();world();
        id=idProbe=CG_Cod1EfxScriptRegister(files[1].path,allow,NULL);CHECK(id);
        polygons=lights=refs=traces=transformed=0;
        host=ceState.random=371u;played=ceState.played;
        hook=i;range=1;n=sample(id,150);range=0;
        CHECK(!hook&&traces>=1);
        if(i==9){CHECK(n==1&&nested==-2);}
        else if(i==10){CHECK(n==1&&ceState.random==388u&&ceState.played==played+1);}
        else {CHECK(n==-2&&!polygons&&!lights&&!refs);}
        if(i==11){CHECK(transformed==1&&cg_numSolidEntities==1);}
        CHECK(i==2||ceState.random==host);
        ++negative;
    }
    CG_Cod1EfxShutdown();CG_Cod1EfxClear();world();
    id=CG_Cod1EfxScriptRegister(files[6].path,allow,NULL);CHECK(id);
    polygons=lights=refs=0;
    CHECK(sample(id,150)==0&&!polygons&&!lights&&!refs);
    CHECK(sample(id,200)==1&&polygons==1);
    id=CG_Cod1EfxScriptRegister(files[7].path,allow,NULL);CHECK(id);
    polygons=lights=refs=traces=0;
    CHECK(sample(id,4500)==-2&&traces==CE_LIVE*4&&!polygons&&!lights&&!refs);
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
    CHECK(submitted&&modelFrames);
    if(!legacy){CHECK(!boundaries());}
    CG_Cod1EfxShutdown();
    CHECK(!opened&&closes==reads&&!marks);
    for(i=0;i<count;i++)free(files[i].raw);
    printf("roots=%d rejected=%d negatives=%d files=%u frames=%d bytes=%d live=%d drawn=%d models=%d traces=%d max=%d reference=%08x\n",
           roots,legacy,negative,count,frames,compared,occupied,submitted,modelFrames,allTraces,most,digest);
    return 0;
}
"""


def source(predictor):
    # Compile the actual client implementation and replace only engine CM.
    start = predictor.index("static int cg_numSolidEntities;")
    end = predictor.index("CG_TraceCapsule", start)
    clip = predictor[start:end].rsplit("/*", 1)[0]
    head = impact.source().split(impact.MAIN)[0]
    head = head[:head.index("void CG_Trace(")] + TRAPS + clip + head[head.index("static int check("):]
    head = head.replace("int CG_Cod1RenderTestSolidCount(void){return -1;}", "")
    head = head.replace("static File files[16];", "static File files[512];")
    head = head.replace("#define STEPS 91", "#define STEPS 16")
    head = head.replace("[STEPS][8192]", "[STEPS][262144]").replace("offset>8192-bytes", "offset>262144-bytes")
    head = head.replace("qhandle_t trap_R_RegisterModel(const char*s){abort();return 0;}",
                        "qhandle_t trap_R_RegisterModel(const char*s){return trap_R_RegisterShader(s);}")
    head = head.replace("lights++;capture(", "lights++;capture(&r,4);capture(&g,4);capture(&b,4);capture(")
    head = head.replace("refs++;capture(", "refs++;if(re->reType==RT_MODEL)++models;"
                        "capture(&re->reType,sizeof(re->reType));capture(&re->hModel,sizeof(re->hModel));"
                        "capture(&re->shaderTime,4);capture(&re->radius,4);capture(&re->renderfx,4);capture(")
    head = head.replace("static unsigned sampleHash;", "static unsigned sampleHash;\nstatic int models;")
    return head + MAIN


def probe(payload, asan, overrides=None, compile_units=False):
    with tempfile.TemporaryDirectory(prefix="render_fx_trace_") as tmp:
        work = stage(Path(tmp))
        rel = Path("src/cgame/cg_predict.c")
        predictor = ROOT / "tools/source-revisions/campaign" / rel
        if not predictor.exists():
            predictor = ROOT / rel
        (work / "cg_predict.c").write_bytes(predictor.read_bytes())
        for filename, text in (overrides or {}).items():
            (work / Path(filename).name).write_text(text, encoding="utf-8")
        (work / "probe.c").write_text(source((work / "cg_predict.c").read_text("utf-8")), encoding="utf-8")
        cmd = ["cl", "/nologo", "/std:c11", "/MT", "/W3", "/DNDEBUG", "/DWIN32", "/D_WINDOWS",
               "/DCGAMEDLL", "/D_CRT_SECURE_NO_WARNINGS", "/Gy", "/I.", "/I../game",
               "/I../renderer", "/I../qcommon"]
        cmd += ["/Od", "/Zi", "/fsanitize=address"] if asan else ["/O2"]
        if compile_units:
            subprocess.run(cmd + ["/c", "cg_effects.c", "cg_ents.c", "cg_predict.c"], cwd=work, check=True)
        subprocess.run(cmd + ["probe.c", "../game/q_math.c", "../game/q_shared.c",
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
