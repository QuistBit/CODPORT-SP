"""Check the shared emitter random stream and the resulting spawn schedule.

Use both the campaign's inlining switch and the one in isolated renderer
tests. The expected order comes from the working x86 port, independent of
the original engine's unknown choice of emitter distance distribution.
"""
import argparse
from pathlib import Path
import struct
import subprocess
import tempfile

import run_render_material_efx_seek as seek
from run_render_material_efx_sampling import stage

MAIN = r"""
static unsigned stepRandom(unsigned *r){
    *r=1664525u * (*r)+1013904223u;
    return *r;
}
static float unit(unsigned *r){
    return (stepRandom(r)>>8)*(1.0f/16777216.0f);
}
static int precision(void){
    static const unsigned seeds[]={0u,42u,0xa61579b3u,0x80000000u,0xffffffffu};
    cePrimitive p={0};
    int i,j,misses=0;
    for(i=0;i<5;i++){
        unsigned r=seeds[i];
        ceState.random=r;
        for(j=0;j<20;j++){
            float u,d,v,expected,actual;
            p.density.a=(j&1)?3.0f:4.0f;
            p.density.b=(j&1)?11.0f:4.0f;
            p.variance.a=(j&2)?12.0f:9.0f;
            p.variance.b=(j&2)?1.0f:9.0f;
            u=unit(&r);
            d=p.density.a+(p.density.b-p.density.a)*unit(&r);
            v=p.variance.a+(p.variance.b-p.variance.a)*unit(&r);
            expected=fmaxf(0.25f,fabsf(d+(2*u-1)*v));
            actual=ceEmitterStep(&p);
            CHECK(ceState.random==r);
            if(!(fabsf(expected-actual)<=0.000004f))++misses;
        }
    }
    printf("offsets=%u,%u samples=100 different=%d ",
           (unsigned)offsetof(cePrimitive,density),(unsigned)offsetof(cePrimitive,variance),misses);
    return 0;
}
static int schedule(void){
    static const int times[]={0,49,50,100,150,275,460,840,850,1300,1550};
    int i,n=(int)(sizeof(times)/sizeof(*times)),id;
    CG_Cod1EfxShutdown();CG_Cod1EfxClear();
    cgs.localServer=1;cgs.gametype=GT_SINGLE_PLAYER;cgs.cod1MapEntities=1;
    strcpy(cgs.mapname,"maps/render_test.bsp");AxisClear(cg.refdef.viewaxis);
    cg.refdef.rdflags|=RDF_COD1_RANGE_CLOCK;
    id=CG_Cod1EfxScriptRegister(files[0].path,allow,NULL);CHECK(id);
    printf("live=");
    for(i=0;i<n;++i){
        ages[i]=times[i];CHECK(!reference(id,times[i],i));
        printf("%u,",active[i]);
    }
    CG_Cod1EfxClear();
    for(i=n-1;i>=0;i--){CHECK(!verify(id,i,70000+i));}
    printf(" frames=%d bytes=%d\n",frames,compared);
    return 0;
}
int main(void){
    unsigned i;
    _setmode(_fileno(stdin),_O_BINARY);
    count=2;
    for(i=0;i<count;i++){
        unsigned len;
        CHECK(fread(&len,4,1,stdin)==1&&len>0&&len<CEFX_PATH);
        CHECK(fread(&files[i].n,4,1,stdin)==1&&files[i].n>0&&files[i].n<=CEFX_FILE_LIMIT);
        CHECK(fread(files[i].path,len,1,stdin)==1);
        files[i].raw=malloc(files[i].n);
        CHECK(files[i].raw&&fread(files[i].raw,files[i].n,1,stdin)==1);
    }
    CHECK(!precision());CHECK(!schedule());
    CG_Cod1EfxShutdown();
    CHECK(!opened&&closes==reads);
    for(i=0;i<count;i++)free(files[i].raw);
    return 0;
}
"""


def source():
    head = seek.source().split(seek.MAIN)[0]
    return '#include <stddef.h>\n' + head + seek.MAIN.split("static int compare(")[0] + MAIN


def probe(mode, header=None):
    rows = {
        "fx/test/emitter.efx": seek.EMIT.replace(b"density 9", b"density 3 11").replace(
            b"variance 1", b"variance 12 1"),
        "fx/test/leaf.efx": seek.LEAF,
    }
    payload = b"".join(struct.pack("<II", len(k), len(v)) + k.encode("ascii") + v
                       for k, v in rows.items())
    with tempfile.TemporaryDirectory(prefix="render_fx_emitter_") as tmp:
        work = stage(Path(tmp))
        if header is not None:
            (work / "cg_cod1_efx.h").write_text(header, encoding="utf-8")
        (work / "probe.c").write_text(source(), encoding="utf-8")
        cmd = ["cl", "/nologo", "/std:c11", "/MT", "/W3", "/DNDEBUG", "/DWIN32", "/D_WINDOWS",
               "/DCGAMEDLL", "/D_CRT_SECURE_NO_WARNINGS", "/Gy", "/I.", "/I../game",
               "/I../renderer", "/I../qcommon"]
        cmd += (["/Od", "/Zi", "/fsanitize=address"] if mode == "ASAN" else
                ["/O2", "/" + mode, "/Oy-", "/fp:precise"])
        subprocess.run(cmd + ["probe.c", "../game/q_math.c", "../game/q_shared.c",
                              "/link", "/OPT:REF", "/incremental:no"], cwd=work, check=True)
        return subprocess.run([work / "probe.exe"], cwd=work, input=payload, stdout=subprocess.PIPE)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--asan", action="store_true")
    args = parser.parse_args()
    for variant in (("ASAN",) if args.asan else ("Ob1", "Ob2")):
        result = probe(variant)
        print(variant, result.stdout.decode("ascii", "replace"), end="")
        if (result.returncode or b"different=0 " not in result.stdout or
                b"live=0,3,3,5,7,14,25,36,35,8,0, frames=11 " not in result.stdout):
            raise SystemExit(result.returncode or 1)
