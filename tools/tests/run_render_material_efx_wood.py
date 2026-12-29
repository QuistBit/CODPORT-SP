"""Verify the world Particle bounce response at the CGAME collision boundary.

The shared trace probe uses the active CG_Trace and solid list. --main or
--manifest adds the original Airfield debris directly from local PK3 memory.
"""
import argparse
from pathlib import Path
import struct
import subprocess
import tempfile
import zipfile

from run_render_material_common import archive_paths
import run_render_material_efx_trace as trace
from run_render_material_efx_sampling import stage, ROOT


def payload(rows, paths, originals):
    limit = len(rows)
    if paths:
        found = {}
        for path in paths:
            with zipfile.ZipFile(path) as pak:
                for member in pak.infolist():
                    name = member.filename.replace("\\", "/").lower()
                    if name in originals:
                        if not 0 < member.file_size <= 131072:
                            raise ValueError(f"Invalid FX size for {name}")
                        found[name] = pak.read(member)
        for key in originals:
            if key not in found:
                raise ValueError(f"Missing original EFX {key}")
            rows[key] = found[key]
    data = struct.pack("<II", len(rows), limit)
    for name, raw in rows.items():
        key = name.encode("ascii")
        data += struct.pack("<II", len(key), len(raw)) + key + raw
    return data


def inputs(paths):
    base = (b"Particle\n{\nlife 1000\nflags usePhysics useAlpha\nbounce 1\n"
            b"velocity 10 5 -10\nacceleration 0 0 -120\nrotationDelta 10\n"
            b"shaders [ gfx/test/chip ]\n}\n")
    rows = {
        "fx/test/whole.efx": base,
        "fx/test/half.efx": base.replace(b"bounce 1", b"bounce 0.5"),
        "fx/test/implied.efx": base.replace(b"usePhysics ", b""),
        "fx/test/rest.efx": base.replace(b"5 -10", b"5 -2").replace(b"0 -120", b"0 0"),
        "fx/test/four.efx": base.replace(b"5 -10", b"5 -4").replace(b"0 -120", b"0 0"),
        "fx/test/ceiling.efx": base.replace(b"5 -10", b"5 10").replace(b"0 -120", b"0 0"),
        "fx/test/kills.efx": base.replace(b"useAlpha", b"useAlpha impactKills"),
    }
    negative = (
        base.replace(b"bounce 1\n", b""),
        base.replace(b"bounce 1", b"bounce 0"),
        base.replace(b"bounce 1", b"bounce -1"),
        base.replace(b"bounce 1", b"bounce 1.5"),
        base.replace(b"bounce 1", b"bounce 0.6 1"),
        base.replace(b"usePhysics useAlpha", b"usePhysics"),
        base.replace(b"Particle", b"OrientedParticle"),
        base.replace(b"Particle", b"Tail"),
        base.replace(b"useAlpha", b"useAlpha relative"),
        base.replace(b"useAlpha", b"useAlpha setShaderTime"),
        base.replace(b"useAlpha", b"useAlpha expensivePhysics"),
    )
    for i, raw in enumerate(negative):
        rows[f"fx/test/reject{i}.efx"] = raw
    return payload(rows, paths, ("fx/cannon/woodcrate.efx",))


MAIN = r"""
#if !defined(_M_IX86)
#error Select the x86 MSVC environment.
#endif
static ceDefinition parsed;
static int responses;
static int closeFloat(float a,float b){return fabsf(a-b)<0.00005f;}
static int response(int index,int traceResult,int planeIndex,
                    float x,float y,float z,float endZ,int resting) {
    CG_Cod1EfxShutdown();CG_Cod1EfxClear();world();
    collision=traceResult;plane=planeIndex;hook=range=stageMode=0;
    int id=CG_Cod1EfxScriptRegister(files[index].path,allow,NULL);
    cg.time=0;ceState.random=0xa61579b3U;traces=polygons=0;
    CHECK(id && CG_Cod1EfxScriptPlay(id,origin,0,dir,allow,NULL));
    ceLive *l=ceState.live;
    CHECK(l->used && l->type==CE_PARTICLE && l->script && (l->flags&CE_PHYSICS));
    unsigned saved=ceState.random;
    CG_Cod1EfxAdd();CHECK(!traces && polygons==1);
    cg.time=50;polygons=0;CG_Cod1EfxAdd();
    CHECK(traces==1 && ceState.random==saved);
    if(index==6){CHECK(!l->used && !polygons && ceState.collided==1);return 0;}
    CHECK(l->used && l->last==50 && polygons==1 && !refs && !marks && !lights);
    CHECK(ceState.collided==(traceResult==1));
    CHECK(!!(l->flags&CE_PHYSICS)==!resting && l->rotation==5.0f);
    CHECK(closeFloat(l->vel[0],x) && closeFloat(l->vel[1],y) && closeFloat(l->vel[2],z));
    CHECK(closeFloat(l->pos[0]-origin[0],traceResult==1?.125f:.5f));
    CHECK(closeFloat(l->pos[1]-origin[1],traceResult==1?.0625f:.25f));
    CHECK(closeFloat(l->pos[2]-origin[2],endZ));
    ceLive held=*l;polygons=0;CG_Cod1EfxAdd();
    CHECK(traces==1 && polygons==1 && !memcmp(&held,l,sizeof(held)));
    if(resting){
        cg.time+=50;polygons=0;CG_Cod1EfxAdd();
        CHECK(traces==1 && polygons==1 && VectorCompare(held.pos,l->pos));
        CHECK(l->acc[0]==0 && l->acc[1]==0 && l->acc[2]==0);
    }
    ++responses;
    return 0;
}
static int verifyResponse(void){
    /* 50 ms, v0.z=-10, a.z=-120. The CPU advances v.z to -16.
     * A 25% contact applies a further -1.5 and reaches z - 0.2375. */
    CHECK(!response(0,1,0,10,5,17.5f,-.2375f,0));
    CHECK(!response(1,1,0,5,2.5f,8.75f,-.2375f,0));
    CHECK(!response(2,1,0,10,5,17.5f,-.2375f,0));
    CHECK(!response(3,1,0,0,0,0,-.025f,1));
    CHECK(!response(4,1,0,10,5,4,-.05f,0));
    CHECK(!response(5,1,2,10,5,-10,.125f,0));
    CHECK(!response(5,1,0,0,0,0,.125f,1));
    CHECK(!response(0,1,1,-10,5,-17.5f,-.2375f,0));
    CHECK(!response(0,0,0,10,5,-16,-.95f,0));
    CHECK(!response(0,2,0,10,5,-16,-.95f,0));
    CHECK(!response(0,3,0,10,5,-16,-.95f,0));
    CHECK(!response(6,1,0,0,0,0,0,0));
    plane=collision=0;
    return 0;
}
static int checkOriginal(int index){
    int seen=0,id;
    CG_Cod1EfxShutdown();CG_Cod1EfxClear();world();
    id=CG_Cod1EfxScriptRegister(files[index].path,allow,NULL);
    CHECK(id && ceState.cache[id-1].def->count==1);
    const cePrimitive *p=ceState.cache[id-1].def->prim;
    CHECK(p->shaderCount==2 && p->bounce.a==1 && p->bounce.b==1);
    CHECK(p->spawn==(CE_CYLINDER|CE_AXIS) && p->flags==(CE_ALPHA|CE_PHYSICS));
    for(unsigned seed=1;seed<=4;seed++){
        int n=0;
        CG_Cod1EfxClear();cg.time=0;ceState.random=seed;
        CHECK(CG_Cod1EfxScriptPlay(id,origin,0,dir,allow,NULL));
        for(int i=0;i<CE_LIVE;i++)if(ceState.live[i].used) {
            ceLive *l=ceState.live+i;
            CHECK(l->type==CE_PARTICLE && l->bounce==1 && l->flags==(CE_ALPHA|CE_PHYSICS));
            CHECK(l->end>=1000 && l->end<=1500);
            if(l->shader==trap_R_RegisterShader("gfx/impact/wood_splinter1"))seen|=1;
            else if(l->shader==trap_R_RegisterShader("gfx/impact/wood_splinter2"))seen|=2;
            else return 1;
            ++n;
        }
        CHECK(n>=7 && n<=15);
    }
    CHECK(seen==3);
    return 0;
}
int main(void){
    char error[256];
    _setmode(_fileno(stdin),_O_BINARY);
    CHECK(fread(&count,4,1,stdin)==1 && (count==18 || count==19));
    CHECK(fread(&limit,4,1,stdin)==1 && limit==18);
    for(unsigned i=0;i<count;i++){
        unsigned len;
        CHECK(fread(&len,4,1,stdin)==1 && len>0 && len<CEFX_PATH);
        CHECK(fread(&files[i].n,4,1,stdin)==1 && files[i].n>0 && files[i].n<=CEFX_FILE_LIMIT);
        CHECK(fread(files[i].path,len,1,stdin)==1);
        files[i].raw=malloc(files[i].n);
        CHECK(files[i].raw && fread(files[i].raw,files[i].n,1,stdin)==1);
    }
    cgs.localServer=1;cgs.gametype=GT_SINGLE_PLAYER;cgs.cod1MapEntities=1;
    strcpy(cgs.mapname,"maps/render_test.bsp");
    CHECK(!verifyResponse());
    for(int i=7;i<limit;i++){
        CHECK(!ceParseMode(files[i].raw,files[i].n,&parsed,error,6));
        CHECK(!parsed.count && error[0]);
    }
    for(int mode=0;mode<8;mode++)if(mode!=4 && mode!=6) {
        CHECK(!ceParseMode(files[0].raw,files[0].n,&parsed,error,mode));
    }
    if(count>limit){CHECK(!checkOriginal(limit));}
    for(int i=0;i<7;i++){CHECK(!compare(i));}
    if(count>limit){CHECK(!compare(limit));}
    CHECK(!legacy && roots==7+(count>limit) && submitted && !modelFrames);
    CHECK(allTraces && compared && !opened && reads==closes);
    CG_Cod1EfxShutdown();
    for(unsigned i=0;i<count;i++)free(files[i].raw);
    printf("PASS physical particles roots=%d responses=%d parity=%d traces=%d bytes=%d\n",
           roots,responses,frames,allTraces,compared);
    return 0;
}
"""


def source():
    rel = Path("src/cgame/cg_predict.c")
    predictor = ROOT / "tools/source-revisions/campaign" / rel
    if not predictor.exists():
        predictor = ROOT / rel
    head = trace.source(predictor.read_text("utf-8")).split("static int boundaries(void){")[0]
    # Keep the real CG_Trace and solid list. Feed the original trace fixture
    # a floor, wall or ceiling and a nontrivial fraction for solid overlaps.
    changes = (
        ("static int collision,hook,", "static int plane,collision,hook,"),
        ("t->fraction=collision==1?.25f:1;", "t->fraction=collision?.25f:1;"),
        ("    t->plane.normal[2]=1;",
         "    if(plane==1)t->plane.normal[0]=-1;else t->plane.normal[2]=plane==2?-1:1;"),
    )
    for before, after in changes:
        if head.count(before) != 1:
            raise RuntimeError(f"Trace fixture changed near {before}")
        head = head.replace(before, after)
    return head + MAIN


def run(args):
    data = inputs(archive_paths(args))
    with tempfile.TemporaryDirectory(prefix="render_fx_wood_") as folder:
        work = stage(Path(folder))
        (work / "probe.c").write_text(source(), encoding="utf-8")
        cmd = ["cl", "/nologo", "/std:c11", "/MT", "/W3", "/DNDEBUG", "/DWIN32", "/D_WINDOWS",
               "/DCGAMEDLL", "/D_CRT_SECURE_NO_WARNINGS", "/Gy", "/I.", "/I../game",
               "/I../renderer", "/I../qcommon"]
        cmd += ["/Od", "/Zi", "/fsanitize=address"] if args.asan else ["/O2"]
        if args.compile_units:
            subprocess.run(cmd + ["/c", "cg_effects.c", "cg_ents.c"], cwd=work, check=True)
        subprocess.run(cmd + ["probe.c", "../game/q_math.c", "../game/q_shared.c",
                              "/link", "/OPT:REF", "/incremental:no"], cwd=work, check=True)
        subprocess.run([work / "probe.exe"], cwd=work, input=data, check=True)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    source_args = parser.add_mutually_exclusive_group()
    source_args.add_argument("--main", type=Path)
    source_args.add_argument("--manifest", type=Path)
    parser.add_argument("--asan", action="store_true")
    parser.add_argument("--compile-units", action="store_true")
    run(parser.parse_args())
