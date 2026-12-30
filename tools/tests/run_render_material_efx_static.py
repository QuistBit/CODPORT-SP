"""Verify script-only trajectories, natural expiry, and static Line endpoints.

The paired fixtures compare an inert spawn option with the plain Line, a
free model with a physical one having no contacts, and an oriented parent
with an ordinary particle sharing its end transform. Local archive inputs
are optional and are only passed to the test process in memory.
"""
import argparse
from pathlib import Path
import struct
import subprocess
import tempfile

import run_render_material_efx_trace as trace
from run_render_material_common import archive_paths
from run_render_material_efx_sampling import stage, ROOT
from run_render_material_inventory import parse_fx, load_archives

ROOTS = (
    "cannon/glass_nolight", "cannon/glass_tame", "explosions/glass_shatter",
    "impacts/largemortar_dirt", "impacts/pathfinder_special",
    "surfacehits/dawnville_mortar", "surfacehits/mortarimpact",
)
PLAIN = (b"Line\n{\nflags useAlpha\nlife 1422\ndelay 63\norigin2 -40 3 2\n"
         b"size\n{\nstart 2\n}\nshaders [ gfx/test/beam ]\n}\n")
LINE = PLAIN.replace(b"delay", b"spawnflags cheapOrgCalc axisFromSphere\ndelay")
FREE = (b"Emitter\n{\nflags useModel impactKills\nlife 1490\nvelocity 2 -4 5\ngravity -10\n"
        b"angledelta 0 21 4\nmodels [ xmodel/fixture ]\n}\n")
END = trace.DEATH.replace(b"Particle", b"OrientedParticle").replace(b"deathFx", b"deathFx useAlpha")


def inputs(paths):
    rows = {
        "fx/test/static.efx": LINE,
        "fx/test/free.efx": FREE,
        "fx/test/oriented.efx": END,
        "fx/test/plain.efx": PLAIN,
        "fx/test/solid.efx": FREE.replace(b"useModel", b"useModel usePhysics"),
        "fx/test/sprite.efx": trace.DEATH,
        "fx/test/end.efx": trace.LEAF,
        "fx/test/retry.efx": FREE.replace(b"impactKills", b""),
    }
    checks = [0, 1, 2]
    negative = (
        LINE.replace(b"delay", b"origin 1 0 0\ndelay"),
        LINE.replace(b"delay", b"origin 0 0 0 0 1 0\ndelay"),
        LINE.replace(b"delay", b"velocity 0 0 1\ndelay"),
        LINE.replace(b"delay", b"gravity 20\ndelay"),
        LINE.replace(b"delay", b"nonuniformscale 1\ndelay"),
        LINE.replace(b"cheapOrgCalc", b"orgOnCylinder"),
        LINE.replace(b"cheapOrgCalc", b"orgOnSphere"),
        LINE.replace(b"cheapOrgCalc", b"evenDistribution"),
        FREE.replace(b"life", b"bounce 0.1\nlife"),
        FREE.replace(b"life", b"shaders [ gfx/test/mark ]\nlife"),
        FREE.replace(b"impactKills", b"impactFx\nimpactfx [ test/end ]"),
        FREE.replace(b"impactKills", b"emitFx\nemitfx [ test/end ]"),
        FREE.replace(b"impactKills", b"relative"),
        FREE.replace(b"impactKills", b"deathFx\ndeathfx [ test/end ]"),
        END.replace(b"useAlpha", b"useAlpha usePhysics impactKills"),
        END.replace(b"useAlpha", b"useAlpha setShaderTime"),
        END.replace(b"OrientedParticle", b"Tail"),
        END.replace(b"test/end", b"test/end test/end"),
        END.replace(b"deathfx [ test/end ]", b""),
        END.replace(b"deathFx useAlpha", b"useAlpha"),
    )
    for i, raw in enumerate(negative):
        rows[f"fx/test/reject{i}.efx"] = raw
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


CHECKS = r"""
static int pair(int firstId,int otherId,int mode) {
    vec3_t rolled[3]={{0,1,0},{0,0,1},{1,0,0}};
    int pass,i,at,limit=(mode==0?1485:mode==1?1490:138);
    ceLive saved;
    unsigned stream=0;
    for(pass=0;pass<2;pass++) {
        ceLive *l=NULL;
        int n=0,id=pass?otherId:firstId;
        CG_Cod1EfxClear();cg.time=0;ceState.random=0xa61579b3u;
        traces=0;collision=0;
        CHECK(CG_Cod1EfxScriptPlayBasis(id,origin,rolled,allow,NULL));
        for(at=0;at<limit-1;at+=50) {
            cg.time=at;polygons=refs=0;CG_Cod1EfxAdd();
            if(!mode&&at<63){CHECK(!polygons);}
        }
        cg.time=limit-1;polygons=refs=0;CG_Cod1EfxAdd();
        if(mode==0){CHECK(polygons==1&&!refs);}
        if(mode==1){CHECK(refs==1&&!polygons);}
        for(i=0;i<CE_LIVE;i++)if(ceState.live[i].used){l=ceState.live+i;++n;}
        CHECK(n==1&&l&&l->script);
        if(mode==0) {
            CHECK(l->type==CE_LINE&&l->start==63&&l->end==1485);
            CHECK(!memcmp(l->pos,origin,sizeof(origin))&&
               l->lineEnd[0]==origin[0]+2&&l->lineEnd[1]==origin[1]-40&&l->lineEnd[2]==origin[2]+3);
        } else if(mode==1) {
            CHECK(l->model>0&&l->type==CE_EMITTER&&(pass?traces>0:traces==0));
            CHECK(l->angles[1]>0&&l->pos[2]<origin[2]);
        } else {
            CHECK(l->defId!=id&&l->start==137&&l->type==CE_PARTICLE);
        }
        if(!pass){saved=*l;stream=ceState.random;}
        else {
            CHECK(stream==ceState.random);
            CHECK(!memcmp(saved.pos,l->pos,sizeof(saved.pos))&&!memcmp(saved.vel,l->vel,sizeof(saved.vel)));
            CHECK(!memcmp(saved.axis,l->axis,sizeof(saved.axis))&&!memcmp(saved.angles,l->angles,sizeof(saved.angles)));
            CHECK(!memcmp(saved.lineEnd,l->lineEnd,sizeof(saved.lineEnd)));
            CHECK(saved.start==l->start&&saved.end==l->end&&saved.shader==l->shader&&saved.model==l->model);
        }
        if(mode!=2){
            cg.time=limit;polygons=refs=0;CG_Cod1EfxAdd();CHECK(!polygons&&!refs&&!l->used);
        }
    }
    return 0;
}
static int boundaries(void){
    int i,id[7];
    CG_Cod1EfxShutdown();CG_Cod1EfxClear();world();
    for(i=0;i<7;i++){
        id[i]=CG_Cod1EfxScriptRegister(files[i].path,allow,NULL);
        CHECK(id[i]);
    }
    for(i=0;i<3;i++){CHECK(!pair(id[i],id[i+3],i));}
    for(i=8;i<28;i++){
        CHECK(!CG_Cod1EfxScriptRegister(files[i].path,allow,NULL));++negative;
    }
    CG_Cod1EfxShutdown();CG_Cod1EfxClear();world();
    stale=1;CHECK(!CG_Cod1EfxScriptRegister(files[7].path,allow,NULL));
    CHECK(!stale);++negative;
    CG_Cod1EfxShutdown();CG_Cod1EfxClear();world();
    CHECK(CG_Cod1EfxScriptRegister(files[7].path,allow,NULL));
    return 0;
}
"""


def source(predictor):
    head = trace.source(predictor).split(trace.MAIN, 1)[0]
    head = head.replace(
        "qhandle_t trap_R_RegisterModel(const char*s){return trap_R_RegisterShader(s);}",
        "static int stale;\nqhandle_t trap_R_RegisterModel(const char*s){"
        "if(stale){stale=0;CG_Cod1EfxShutdown();}return trap_R_RegisterShader(s);}")
    body = (trace.MAIN.split("static int boundaries(void){", 1)[0] + CHECKS +
            "int main(void){" + trace.MAIN.split("int main(void){", 1)[1])
    body = body.replace("0,7,49,50,136,137,150,166,200,401,905,1800,3250",
                        "0,50,62,63,64,99,100,137,150,200,850,1484,1485,1700,3250")
    body = body.replace('directed=!strncmp(path,"fx/impacts/",11);', 'directed=1;')
    body = body.replace('id=CG_Cod1EfxScriptRegister(path,allow,NULL);CHECK(id);',
                        'id=CG_Cod1EfxScriptRegister(path,allow,NULL);if(!id){++legacy;++roots;return 0;}')
    body = body.replace('CHECK(submitted&&modelFrames);', 'if(!legacy){CHECK(submitted&&modelFrames);}')
    return head + body


def probe(payload, asan, overrides=None, compile_units=False):
    with tempfile.TemporaryDirectory(prefix="render_fx_static_") as tmp:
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
