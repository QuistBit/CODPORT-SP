"""Verify script impact and natural-expiry children at the ordinary CGAME trap boundary.

Synthetic fixtures are always checked. --main or --manifest adds complete
local resource graphs. No archive material is written to the source tree.
"""
import argparse
from pathlib import Path
import struct
import subprocess
import tempfile

import run_render_material_efx_impact as impact
from run_render_material_inventory import parse_fx, load_archives
from run_render_material_common import archive_paths
from run_render_material_efx_sampling import stage

ROOTS = (
    "cannon/brick", "cannon/wood_close", "cannon/woodplank", "explosions/grenade_snow",
    "fire/testj2", "impacts/newimps/v_blast1", "impacts/newimps/v_blast1wood",
    "impacts/snow_mortar", "impacts/snow_mortarlite", "surfacehits/mortarimpact_snow",
    "surfacehits/mortarimpact_snow_nolight", "surfacehits/mortarimpact_snow_nolight2",
)
SCRIPT_ONLY = ("explosions/v2_exlosion",)
BLOCKED = ("cannon/wood", "smoke/pathfinder_smoke", "smoke/pathfinder_special_smoke",
           "atmosphere/antiair_tracersmedium", "impacts/newimps/minefield")
PARTICLE = (b"Particle\n{\nflags deathFx useAlpha\nlife 137\nvelocity 10 0 0\n"
            b"shaders [ gfx/test/glow ]\ndeathfx [ test/end ]\n}\n")
MODEL = (b"Emitter\n{\nflags useModel usePhysics impactFx impactKills\nlife 1000\n"
         b"velocity 0 0 -12\nmodels [ xmodel/fixture ]\nimpactfx [ test/end ]\n}\n")


def inputs(paths):
    rows = {
        "fx/test/expire.efx": PARTICLE,
        "fx/test/impact.efx": MODEL,
        "fx/test/end.efx": b"Particle\n{\nlife 450\nshaders [ gfx/test/end ]\n}\n",
    }
    negative = (
        PARTICLE.replace(b"deathFx useAlpha", b"useAlpha"),
        PARTICLE.replace(b"deathfx [ test/end ]", b""),
        PARTICLE.replace(b"test/end", b"test/end test/end"),
        PARTICLE.replace(b"test/end", b""),
        PARTICLE.replace(b"test/end", b"test/reject4"),
        PARTICLE.replace(b"test/end", b"test/missing"),
        PARTICLE.replace(b"useAlpha", b"useAlpha usePhysics impactKills"),
        PARTICLE.replace(b"Particle", b"Tail"),
        PARTICLE.replace(b"deathfx [ test/end ]", b"deathfx [ test/end ]\ndeathfx [ test/end ]"),
        MODEL.replace(b" usePhysics", b""),
        MODEL.replace(b"impactFx ", b""),
        MODEL.replace(b"impactfx [ test/end ]", b""),
        MODEL.replace(b"test/end", b"test/end test/end"),
        MODEL.replace(b"impactfx [ test/end ]", b"deathfx [ test/end ]"),
        MODEL.replace(b"models [ xmodel/fixture ]", b""),
        MODEL.replace(b"test/end", b"test/missing"),
    )
    for i, data in enumerate(negative):
        rows[f"fx/test/reject{i}.efx"] = data
    checks = [(0, 1), (1, 1)] + [(3+i, 0) for i in range(len(negative))]
    if paths:
        _, effects, _ = load_archives(paths)
        graph = parse_fx(effects, False)
        for group, kind in ((ROOTS, 1), (SCRIPT_ONLY, 2), (BLOCKED, 0)):
            for stem in group:
                key = "fx/" + stem + ".efx"
                rows[key] = effects[key]
                checks.append((list(rows).index(key), kind))
        pending = list(rows)
        while pending:
            key = pending.pop()
            for child in graph.get(key, {}).get("children", ()):
                if child not in rows:
                    rows[child] = effects[child]
                    pending.append(child)
    return (struct.pack("<II", len(rows), len(checks)) +
            b"".join(struct.pack("<II", *check) for check in checks) +
            b"".join(struct.pack("<II", len(k), len(v)) + k.encode("ascii") + v
                     for k, v in rows.items()))


TRAPS = r"""
static int traceMode,modelFail,regCancel;
qhandle_t trap_R_RegisterModel(const char *s){
    if(modelFail)return 0;
    return trap_R_RegisterShader(s);
}
void CG_Trace(trace_t *t,const vec3_t a,const vec3_t mins,const vec3_t maxs,const vec3_t b,int sk,int mask){
    int i;
    ++traces;memset(t,0,sizeof(*t));t->plane.normal[2]=1;
    t->fraction=(traceMode==1&&cg.time==50)?.25f:1.0f;
    if(traceMode==2)t->startsolid=1;
    if(traceMode==3)t->allsolid=1;
    if(traceMode==4){t->fraction=.25f;CG_Cod1EfxScriptClear();}
    for(i=0;i<3;i++)t->endpos[i]=a[i]+t->fraction*(b[i]-a[i]);
}
/* Decal projection differs between impact and ordinary script placement.
 * Compare quads, light submissions and model records independently of marks. */
void CG_ImpactMark(qhandle_t h,const vec3_t org,const vec3_t dir,float angle,
                   float r,float g,float b,float a,qboolean fade,float radius,qboolean temp,int duration){
    if(temp||duration<1)abort();marks++;
}
void CG_Cod1ImpactMark(qhandle_t h,const vec3_t org,const vec3_t dir,float angle,
                   float r,float g,float b,float a,qboolean fade,float radius,qboolean temp,int duration){
    if(temp||duration<1)abort();marks++;
}
"""

MAIN = r"""
static int legacy,frames,roots,pairs,scriptOnly,denied,childFrames,checks,impacts,deaths;
static unsigned savedRandom[STEPS];
static int compare(int id,int kind,unsigned seed,int collision) {
    vec3_t origin={30,50,100},dir={0,0,1},basis[3];
    int i,j,n=0,commands=0;
    cg.time=0;strcpy(cgs.mapname,"maps/pathfinder.bsp");
    CG_Cod1EfxClear();ceState.random=seed;traces=0;traceMode=collision;
    ceCheckClock();AxisClear(basis);
    if(kind==4)ceSpawn(id,origin,basis,0,0);
    else {CHECK(CG_Cod1EfxScriptPlay(id,origin,0,dir,allow,NULL));}
    for(j=0;j<CE_LIVE;j++) {
        const ceLive *l=ceState.live+j;
        if(!l->used)continue;
        if(l->flags&CE_IMPACTFX){CHECK(l->model&&l->impactFx>0);++impacts;}
        if(l->flags&CE_DEATHFX){CHECK(l->type==CE_PARTICLE&&l->deathFx>0);++deaths;}
        ++n;
    }
    CHECK(n>0);
    for(i=0;i<STEPS;i++){
        polygons=marks=refs=lights=0;sampleHash=2166136261u;
        step=i;stageMode=kind==4?2:kind==6?6:0;offset=0;
        cg.time=i*50;CG_Cod1EfxAdd();
        if(kind==4){sizes[i]=offset;savedRandom[i]=ceState.random;}
        if(kind==6){CHECK(sizes[i]==offset&&ceState.random==savedRandom[i]);++frames;}
        stageMode=0;
        commands+=polygons+refs+lights;
        if(kind!=4)for(j=0;j<CE_LIVE;j++)if(ceState.live[j].used){
            const ceLive *l=ceState.live+j;
            CHECK(l->script && !l->rocket && !l->impact &&
                  ceScriptLiveCurrent(l,l->scriptCacheGeneration,l->scriptSceneGeneration,l->scriptSerial));
            if(l->depth>0)++childFrames;
        }
    }
    CHECK(commands>0);
    return 0;
}
static int pair(int index,int expected){
    vec3_t origin={30,50,100},dir={0,0,1};
    int a=0,b,i;
    CG_Cod1EfxShutdown();cg.time=0;
    if(expected==1) {
        a=ceRegisterMode(files[index].path,0,4);
        CHECK(a);
    }
    b=CG_Cod1EfxScriptRegister(files[index].path,allow,NULL);
    if(!expected){CHECK(!b);++denied;return 0;}
    ++roots;
    if(!b){printf("refused %s: %s\n",files[index].path,lastLog);++legacy;return 0;}
    strcpy(cgs.mapname,"maps/render_test.bsp");
    {
        /* This fixture has no snapshot. Only the four collision-free death
         * graphs and their synthetic control can seek without a solid list. */
        const char *path=files[index].path;
        int live=!strcmp(path,"fx/test/expire.efx")?1:
                 !strcmp(path,"fx/explosions/grenade_snow.efx")?209:
                 !strcmp(path,"fx/fire/testj2.efx")?15:
                 !strcmp(path,"fx/surfacehits/mortarimpact_snow.efx")?18:
                 !strcmp(path,"fx/surfacehits/mortarimpact_snow_nolight.efx")?20:-1;
        CHECK(CG_Cod1EfxRangeSample(b,origin,0,dir,allow,NULL,100)==live);
    }
    for(i=0;i<2;++i){
        unsigned seed=i?0xa61579b3u:0x9a1f2c51u;
        if(a) {
            CHECK(!compare(a,4,seed,i));
            CHECK(!compare(b,6,seed,i));
            ++pairs;
        }else{
            CHECK(!compare(b,0,seed,i));
            ++scriptOnly;
        }
    }
    return 0;
}
static int children(int id,int start,float x,float y,float z){
    int i,n=0;
    for(i=0;i<CE_LIVE;i++){
        const ceLive *l=ceState.live+i;
        if(!l->used||l->defId!=id)continue;
        CHECK(l->depth==1 && l->script && l->start==start &&
              fabs(l->base[0]-x)<.0001 && fabs(l->base[1]-y)<.0001 && fabs(l->base[2]-z)<.0001);
        ++n;
    }
    CHECK(n==(start>0));
    return 0;
}
static int boundaries(void){
    int id,child,i;
    vec3_t origin={30,50,100},dir={0,0,1};
    CG_Cod1EfxShutdown();CG_Cod1EfxClear();cg.time=0;
    id=CG_Cod1EfxScriptRegister(files[0].path,allow,NULL);
    child=CG_Cod1EfxScriptRegister(files[2].path,allow,NULL);
    CHECK(id&&child);
    CHECK(CG_Cod1EfxScriptPlay(id,origin,0,dir,allow,NULL));
    cg.time=136;CG_Cod1EfxAdd();CHECK(!children(child,0,0,0,0));
    cg.time=166;CG_Cod1EfxAdd();CHECK(!children(child,137,31.37f,50,100));
    CG_Cod1EfxAdd();CHECK(!children(child,137,31.37f,50,100));
    cg.time=800;CG_Cod1EfxAdd();CHECK(!children(child,0,0,0,0));
    id=CG_Cod1EfxScriptRegister(files[1].path,allow,NULL);CHECK(id);
    for(i=0;i<5;i++){
        cg.time=0;CG_Cod1EfxClear();traceMode=i;
        CHECK(CG_Cod1EfxScriptPlay(id,origin,0,dir,allow,NULL));
        cg.time=50;CG_Cod1EfxAdd();
        CHECK(!children(child,i==1?50:0,30,50,99.85f));
        CG_Cod1EfxAdd();CHECK(!children(child,i==1?50:0,30,50,99.85f));
    }
    CG_Cod1EfxShutdown();modelFail=1;
    CHECK(!CG_Cod1EfxScriptRegister(files[1].path,allow,NULL));modelFail=0;
    CG_Cod1EfxShutdown();regCancel=1;
    CHECK(!CG_Cod1EfxScriptRegister(files[0].path,allow,NULL)&&regCancel==0);
    CHECK(CG_Cod1EfxScriptRegister(files[0].path,allow,NULL));
    CG_Cod1EfxShutdown();regCancel=2;
    CHECK(!CG_Cod1EfxScriptRegister(files[1].path,allow,NULL));
    regCancel=0;
    CHECK(!CG_Cod1EfxScriptRegister(files[1].path,allow,NULL));
    return 0;
}
int main(void){
    unsigned i,index[64][2];
    _setmode(_fileno(stdin),_O_BINARY);
    CHECK(fread(&count,4,1,stdin)==1&&count>0&&count<=512);
    CHECK(fread(&checks,4,1,stdin)==1&&checks>0&&checks<=64);
    CHECK(fread(index,8,checks,stdin)==checks);
    for(i=0;i<count;i++){
        unsigned len;
        CHECK(fread(&len,4,1,stdin)==1 && len>0 && len<CEFX_PATH);
        CHECK(fread(&files[i].n,4,1,stdin)==1 && files[i].n>0 && files[i].n<=CEFX_FILE_LIMIT);
        CHECK(fread(files[i].path,len,1,stdin)==1);
        files[i].raw=malloc(files[i].n);
        CHECK(files[i].raw && fread(files[i].raw,files[i].n,1,stdin)==1);
    }
    cgs.localServer=1;cgs.gametype=GT_SINGLE_PLAYER;cgs.cod1MapEntities=1;
    strcpy(cgs.mapname,"maps/pathfinder.bsp");AxisClear(cg.refdef.viewaxis);
    for(i=0;i<(unsigned)checks;i++){
        CHECK(index[i][0]<count);
        if(pair(index[i][0],index[i][1])){printf("at %s: %s\n",files[index[i][0]].path,lastLog);return 1;}
    }
    if(!legacy){
        CHECK(impacts>0&&deaths>0&&childFrames>0);
        CHECK(!boundaries());
    }
    CG_Cod1EfxShutdown();
    CHECK(!opened&&reads==closes);
    for(i=0;i<count;i++)free(files[i].raw);
    printf("roots=%d rejected=%d negatives=%d files=%u comparisons=%d frames=%d bytes=%d scriptOnly=%d childFrames=%d impacts=%d deaths=%d\n",
           roots,legacy,denied,count,pairs,frames,compared,scriptOnly,childFrames,impacts,deaths);
    return 0;
}
"""


def source():
    head = impact.source().split(impact.MAIN)[0]
    head = head[:head.index("void CG_Trace(")] + TRAPS + head[head.index("static int check("):]
    head = head.replace("qhandle_t trap_R_RegisterModel(const char*s){abort();return 0;}", "")
    head = head.replace("static File files[16];", "static File files[512];")
    head = head.replace("[STEPS][8192]", "[STEPS][131072]").replace("offset>8192-bytes", "offset>131072-bytes")
    head = head.replace("static int traceMode,modelFail,regCancel;", "")
    head = head.replace("static char lastLog[512];", "static int traceMode,modelFail,regCancel;\nstatic char lastLog[512];")
    head = head.replace("if(refusedShader)return 0;", """if(refusedShader)return 0;
    if(!Q_stricmp(s,"gfx/test/end")){
        if(regCancel==1){regCancel=0;CG_Cod1EfxScriptClear();}
        else if(regCancel==2)return 0;
    }""")
    head = head.replace("refs++;capture(", "refs++;capture(&re->hModel,sizeof(re->hModel));capture(")
    head = head.replace("lights++;capture(", "lights++;capture(&r,4);capture(&g,4);capture(&b,4);capture(")
    return head + MAIN


def probe(payload, asan, overrides=None, compile_units=False):
    with tempfile.TemporaryDirectory(prefix="render_fx_children_") as tmp:
        work = stage(Path(tmp))
        for filename, text in (overrides or {}).items():
            (work / Path(filename).name).write_text(text, encoding="utf-8")
        (work / "probe.c").write_text(source(), encoding="utf-8")
        cmd = ["cl", "/nologo", "/std:c11", "/MT", "/W3", "/DNDEBUG", "/DWIN32", "/D_WINDOWS",
               "/DCGAMEDLL", "/D_CRT_SECURE_NO_WARNINGS", "/Gy", "/I.", "/I../game",
               "/I../renderer", "/I../qcommon"]
        cmd += ["/Od", "/Zi", "/fsanitize=address"] if asan else ["/O2"]
        if compile_units:
            subprocess.run(cmd + ["/c", "cg_effects.c", "cg_ents.c"], cwd=work, check=True)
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
