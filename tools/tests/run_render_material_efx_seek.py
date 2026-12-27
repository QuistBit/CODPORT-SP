"""Verify isolated runner and spatial emitter seeks against the live CGAME scheduler.

Synthetic tests need no archive. --main or --manifest adds complete resource
graphs read from local PK3s. No exported textures, effects or audio are used.
"""
import argparse
from pathlib import Path
import struct
import subprocess
import tempfile

import run_render_material_efx_impact as impact
from run_render_material_common import archive_paths
from run_render_material_efx_sampling import stage
from run_render_material_inventory import parse_fx, load_archives

ROOTS = (
    "atmosphere/antiair_tracers", "atmosphere/flash2flak2", "atmosphere/flash2flak3",
    "atmosphere/missile_skyflash", "cannon/missile_flash", "explosions/darksmoke_rnr",
    "explosions/darksmoke_rnr2", "explosions/darksmoke_rnr3", "explosions/dirt_column1",
    "explosions/dirt_column2", "explosions/emsmoke_fill", "explosions/explosionstart",
    "explosions/explosionstart2", "explosions/fire_hit", "explosions/firestraight1",
    "explosions/firethrow1", "explosions/firethrow_fu", "explosions/flakkcannon_exploder",
    "explosions/flameout_part1", "explosions/mutha1_nl", "explosions/new_emsmokerunner",
    "explosions/new_explosions1", "explosions/new_explosions2", "explosions/newstages/heavy_stream",
    "explosions/shit", "explosions/shit2", "explosions/smokerunner1", "explosions/tank_explosion",
    "explosions/test1_emit1", "explosions/whitesmoke_rnr", "fire/extreme_butcool",
    "fire/extreme_butcool1", "fire/extreme_butwide1", "fire/extreme_butwide2", "fire/extreme_butwide3",
    "fire/extreme_stalingrad", "fire/fire_streak1", "fire/fireheavysmoke", "fire/firewallfacade",
    "fire/firewallfacade_1", "fire/firewallfacade_2", "fire/firewallfacade_x", "fire/pathfinder_extreme",
    "fire/tank_burn", "fire/tank_burn2", "fire/test", "fire/version2_dust1", "fire/version2_explosion1",
    "fire/version2_firestream", "impacts/beach_mortar", "impacts/largemortar_dirt3",
    "impacts/largemortar_dirt4", "impacts/mortar_dirt", "impacts/n_waterimpact", "impacts/n_wlarge",
    "impacts/newimps/blast_dusty", "impacts/newimps/blast_gen2night", "impacts/newimps/blast_gen3nomark",
    "impacts/newimps/dirthit_mortar2day", "impacts/newimps/minefield_dark", "impacts/snowjet",
    "impacts/snowjet1", "impacts/snowjet1_large", "impacts/snowjet1_mega", "impacts/stukastrafe_dirt",
    "impacts/waterhit_large", "muzzleflashes/mortarflash", "smoke/bridgelinger",
    "smoke/bridgelinger_small", "smoke/esmokeflame", "smoke/smokecurtain", "surfacehits/mortarhit_water",
    "surfacehits/snowgib1", "tagged/metal_scrape", "tagged/tug_smoke1", "water/splash",
)

LEAF = (b"Particle\n{\nlife 700\nflags useAlpha setShaderTime\nvelocity 50 0 0\n"
        b"acceleration 0 5 0\nshaders [ gfx/test/leaf ]\n}\n")
RUN = b"FxRunner\n{\nplayfx [ test/leaf ]\n}\n"
EMIT = (b"Emitter\n{\nflags emitFx\nlife 840\nvelocity 400 0 0\n"
        b"density 9\nvariance 1\nemitfx [ test/leaf ]\n}\n")


def inputs(paths):
    rows = {
        "fx/test/runner.efx": RUN.replace(b"playfx", b"cullrange 200\nplayfx"),
        "fx/test/emitter.efx": EMIT,
        "fx/test/mixed.efx": RUN.replace(b"playfx", b"count 4\nspawnflags randrotaroundfwd\n"
                                         b"delay 8 103\nplayfx").replace(b"test/leaf", b"test/leaf test/emitter"),
        "fx/test/rollover.efx": EMIT.replace(b"840", b"3100").replace(b"test/leaf", b"test/brief")
                                     .replace(b"density 9", b"count 8\ndensity 0.5"),
        "fx/test/sleep.efx": RUN.replace(b"playfx", b"delay 59000\nplayfx"),
        "fx/test/cascade.efx": EMIT.replace(b"test/leaf", b"test/emitter")
                                    .replace(b"density 9", b"density 180"),
    }
    checks = [(i, 1) for i in range(len(rows))]
    rows.update({
        "fx/test/leaf.efx": LEAF,
        "fx/test/brief.efx": LEAF.replace(b"700", b"87"),
        "fx/test/block.efx": LEAF.replace(b"useAlpha setShaderTime", b"usePhysics impactKills"),
        "fx/test/decal.efx": b"Decal\n{\nlife 400\nshaders [ gfx/test/mark ]\n}\n",
        "fx/test/model.efx": b"Emitter\n{\nlife 400\nflags useModel usePhysics\nmodels [ xmodel/fixture ]\n}\n",
        "fx/test/death.efx": LEAF.replace(b"useAlpha setShaderTime", b"deathFx\ndeathfx [ test/decal ]"),
    })
    for name in ("block", "decal", "model", "death"):
        checks.append((len(rows), 0))
        rows[f"fx/test/unsafe_{name}.efx"] = RUN.replace(b"test/leaf", b"test/leaf test/" + name.encode())
    # Budget exhaustion must cancel the capture without submitting a prefix.
    checks.append((len(rows), 2))
    rows["fx/test/capacity.efx"] = RUN.replace(b"playfx", b"count 64\nplayfx").replace(b"test/leaf", b"test/many")
    rows["fx/test/many.efx"] = LEAF.replace(b"life", b"count 40\nlife")
    checks.append((len(rows), 3))
    rows["fx/test/workcap.efx"] = rows["fx/test/rollover.efx"].replace(b"3100", b"60000")
    if paths:
        _, effects, _ = load_archives(paths)
        graph = parse_fx(effects, False)
        pending = []
        for stem in ROOTS:
            key = "fx/" + stem + ".efx"
            checks.append((len(rows), 1))
            rows[key] = effects[key]
            pending.append(key)
        while pending:
            for child in graph[pending.pop()]["children"]:
                if child not in rows:
                    rows[child] = effects[child]
                    pending.append(child)
    return (struct.pack("<II", len(rows), len(checks)) +
            b"".join(struct.pack("<II", *check) for check in checks) +
            b"".join(struct.pack("<II", len(k), len(v)) + k.encode("ascii") + v
                     for k, v in rows.items()))


MAIN = r"""
static vec3_t origin={30,50,100},dir={0,0,1};
static int roots,legacy,negative,frames,submitted,occupied,rollover,maxSpan;
static unsigned digest=2166136261u;
static unsigned ages[STEPS],active[STEPS],savedRandom;
static int polygonsNow[STEPS],lightsNow[STEPS],refsNow[STEPS];
static int sample(int id,int ms) {
    return CG_Cod1EfxRangeSample(id,origin,0,dir,allow,NULL,ms);
}
static int reference(int id,int ms,int frame){
    int i,at;
    cg.time=0;CG_Cod1EfxClear();ceState.random=0xa61579b3U;
    ceState.dropped=ceState.spawned=0;
    CHECK(CG_Cod1EfxScriptPlay(id,origin,0,dir,allow,NULL));
    for(at=0;at<ms;at+=50) {
        cg.time=at;CG_Cod1EfxAdd();
    }
    cg.time=ms;step=frame;stageMode=2;offset=0;
    polygons=lights=refs=marks=0;
    CG_Cod1EfxAdd();
    stageMode=0;
    CHECK(!marks&&!traces&&!ceState.dropped);
    sizes[step]=offset;
    polygonsNow[step]=polygons;lightsNow[step]=lights;refsNow[step]=refs;
    if(polygons+lights+refs)++submitted;
    active[step]=0;
    for(i=0;i<CE_LIVE;i++){
        const ceLive *l=ceState.live+i;
        if(!l->used)continue;
        if(maxSpan<=i)maxSpan=i+1;
        CHECK(l->script);
        if(l->type!=CE_EMITTER&&l->start<=ms&&ms<l->end)++active[step];
    }
    if(ceState.spawned>CE_LIVE)++rollover;
    digest=(digest^(unsigned)ms)*16777619u;
    digest=(digest^ceState.random)*16777619u;
    digest=(digest^active[step])*16777619u;
    digest=(digest^ceState.spawned)*16777619u;
    for(i=0;i<offset;i++)digest=(digest^baseline[step][i])*16777619u;
    return 0;
}
static int verify(int id,int frame,int wall){
    int i,n;
    uint64_t serial=ceScriptSerial,scene=ceScriptSceneGeneration;
    cg.time=wall;
    savedRandom=ceState.random=13579864u;
    ceState.clock=wall+127;ceState.clockValid=1;
    ceState.budgetTime=wall+7;ceState.budget=117;
    ceState.allocCursor=81;ceState.live[80].used=1;ceState.live[80].depth=77;
    ceState.spawned=ceState.played=ceState.collided=ceState.dropped=124;
    step=frame;stageMode=6;offset=0;polygons=lights=refs=marks=0;
    n=sample(id,ages[step]);stageMode=0;
    if(n!=(int)active[step])printf("frame=%d ms=%u got=%d live=%u\n",frame,ages[step],n,active[step]);
    CHECK(n==(int)active[step]&&offset==sizes[step]);
    CHECK(polygons==polygonsNow[step]&&lights==lightsNow[step]&&refs==refsNow[step]);
    CHECK(!traces&&!marks&&ceState.random==savedRandom&&cg.time==wall);
    CHECK(ceState.clock==wall+127&&ceState.clockValid&&ceState.budgetTime==wall+7&&ceState.budget==117);
    CHECK(ceState.allocCursor==81&&ceState.live[80].depth==77);
    CHECK(ceState.spawned==124&&ceState.played==124&&ceState.collided==124&&ceState.dropped==124);
    CHECK(ceScriptSerial==serial&&ceScriptSceneGeneration==scene);
    for(i=0;i<CE_LIVE;i++){CHECK(ceState.live[i].used==(i==80));}
    ++frames;occupied+=n;
    return 0;
}
static int compare(int index,int expected){
    static const unsigned samples[]={0,7,49,50,57,123,399,800,1049,1800,2050,2750,3100,5927};
    int i,id,n=sizeof(samples)/sizeof(*samples),observed;
    const char *path=files[index].path;
    CG_Cod1EfxShutdown();CG_Cod1EfxClear();cg.time=0;
    id=CG_Cod1EfxScriptRegister(path,allow,NULL);CHECK(id);
    polygons=lights=refs=marks=0;
    observed=sample(id,expected==3?86400000:0);
    if(expected!=1){
        CHECK(!polygons&&!lights&&!refs&&!marks&&!traces);
        CHECK(observed==(expected>=2&&!legacy?-2:-1));++negative;
        return 0;
    }
    ++roots;
    if(observed==-1)++legacy;
    else {CHECK(observed>=0);}
    memcpy(ages,samples,sizeof(samples));
    if(index==4){ages[n++]=58999;ages[n++]=59000;ages[n++]=59057;}
    if(strstr(path,"bridgelinger")){ages[n++]=39987;ages[n++]=40013;}
    CHECK(n<=STEPS);
    for(i=0;i<n;++i){CHECK(!reference(id,ages[i],i));}
    if(observed!=-1){
        CG_Cod1EfxClear();
        for(i=n-1;i>=0;i--){CHECK(!verify(id,i,70000+37*i));}
        CHECK(!verify(id,3,2000000000));
        CHECK(!verify(id,n-1,31));
        polygons=lights=refs=0;
        CHECK(sample(id,86400000)==0);
        CHECK(!polygons&&!lights&&!refs);
    }
    return 0;
}
static int boundaries(void){
    int i,id,child;
    ceCached *root,*leaf;
    CG_Cod1EfxShutdown();CG_Cod1EfxClear();cg.time=60000;
    id=CG_Cod1EfxScriptRegister(files[0].path,allow,NULL);CHECK(id);
    root=ceState.cache+id-1;child=root->child[0][0];CHECK(child);
    leaf=ceState.cache+child-1;
    root->child[0][0]=id;CHECK(sample(id,20)==-1);
    root->child[0][0]=0;CHECK(sample(id,20)==-1);
    root->child[0][0]=child;
    leaf->state=1;CHECK(sample(id,20)==-1);leaf->state=2;
    leaf->mode=7;CHECK(sample(id,20)==-1);leaf->mode=6;
    leaf->def->prim[0].flags|=CE_PHYSICS;
    CHECK(sample(id,20)==-1&&!traces);
    leaf->def->prim[0].flags&=~CE_PHYSICS;
    VectorSet(cg.refdef.vieworg,2000,0,0);CHECK(sample(id,20)==0);
    VectorClear(cg.refdef.vieworg);CHECK(sample(id,20)==1);
    enabled=0;CHECK(sample(id,20)==0);enabled=1;
    admitted=0;CHECK(sample(id,20)==0);admitted=1;
    cgs.localServer=0;CHECK(sample(id,20)==0);cgs.localServer=1;
    strcpy(cgs.mapname,"maps/pathfinder.bsp");CHECK(sample(id,20)==0);
    strcpy(cgs.mapname,"maps/render_test.bsp");
    CHECK(sample(id,-1)==-2&&sample(id,86400001)==-2);
    stopOnDraw=1;CHECK(sample(id,20)==-2&&!stopOnDraw);
    CHECK(sample(id,20)==1);
    stopOnDraw=2;CHECK(sample(id,20)==-2&&!stopOnDraw&&!ceState.cacheCount);
    id=CG_Cod1EfxScriptRegister(files[0].path,allow,NULL);CHECK(id&&sample(id,20)==1);
    for(i=0;i<CE_LIVE;i++){CHECK(!ceState.live[i].used);}
    negative+=14;
    return 0;
}
int main(void){
    unsigned i,index[256][2],checks;
    _setmode(_fileno(stdin),_O_BINARY);
    CHECK(fread(&count,4,1,stdin)==1&&count>0&&count<=512);
    CHECK(fread(&checks,4,1,stdin)==1&&checks>0&&checks<=256);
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
    strcpy(cgs.mapname,"maps/render_test.bsp");AxisClear(cg.refdef.viewaxis);
    cg.refdef.rdflags|=RDF_COD1_RANGE_CLOCK;
    for(i=0;i<checks;i++){
        CHECK(index[i][0]<count);
        if(compare(index[i][0],index[i][1])){printf("at %s: %s\n",files[index[i][0]].path,lastLog);return 1;}
    }
    if(!rollover||maxSpan!=CE_LIVE)printf("rollover=%d submissions=%d high=%d\n",rollover,submitted,maxSpan);
    CHECK(rollover&&submitted&&maxSpan==CE_LIVE);
    if(!legacy){CHECK(!boundaries());}
    CG_Cod1EfxShutdown();
    CHECK(!opened&&closes==reads&&!traces&&!marks);
    for(i=0;i<count;i++)free(files[i].raw);
    printf("roots=%d rejected=%d negatives=%d files=%u frames=%d bytes=%d live=%d drawn=%d rollover=%d max=%d row=%u reference=%08x\n",
           roots,legacy,negative,count,frames,compared,occupied,submitted,rollover,maxSpan,(unsigned)sizeof(ceLive),digest);
    return 0;
}
"""


def source():
    head = impact.source().split(impact.MAIN)[0]
    head = head.replace("static File files[16];", "static File files[512];")
    head = head.replace("#define STEPS 91", "#define STEPS 20")
    head = head.replace("[STEPS][8192]", "[STEPS][262144]").replace("offset>8192-bytes", "offset>262144-bytes")
    head = head.replace("qhandle_t trap_R_RegisterModel(const char*s){abort();return 0;}",
                        "qhandle_t trap_R_RegisterModel(const char*s){return trap_R_RegisterShader(s);}")
    head = head.replace("if(stopOnDraw){stopOnDraw=0;CG_Cod1EfxScriptClear();}",
                        "if(stopOnDraw){int f=stopOnDraw;stopOnDraw=0;if(f==1)CG_Cod1EfxScriptClear();"
                        "else CG_Cod1EfxShutdown();}")
    head = head.replace("lights++;capture(", "lights++;capture(&r,4);capture(&g,4);capture(&b,4);capture(")
    head = head.replace("refs++;capture(", "refs++;capture(&re->reType,sizeof(re->reType));"
                        "capture(&re->shaderTime,4);capture(&re->radius,4);capture(")
    return head + MAIN


def probe(payload, asan, overrides=None, compile_units=False):
    with tempfile.TemporaryDirectory(prefix="render_fx_seek_") as tmp:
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
