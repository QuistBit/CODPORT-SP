"""Check Particle length metadata with x86 CGAME live and render_test samples.

An optional --main or --manifest supplies the unmodified local barrel fire.
The probe compares emitted vertex values, material handles and the RNG state.
"""
import argparse
from pathlib import Path
import struct
import subprocess
import tempfile
import zipfile

from run_render_material_common import archive_paths
import run_render_material_efx_impact as impact
from run_render_material_efx_sampling import stage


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
    base = (b"Particle\n{\ncount 2\nlife 1000\nvelocity 1 4 2 3 6 -4\n"
            b"alpha\n{\nend 0\nflags linear\n}\nshaders [ gfx/test/glow ]\n}\n")
    curve = b"length\n{\nstart 2 7\nend 11 19\nflags linear nonlinear\n}\n"
    mixed = base.replace(b"shaders [", curve + b"shaders [")
    rows = {
        "fx/test/none.efx": base,
        "fx/test/both.efx": mixed,
        "fx/test/reverse.efx": mixed.replace(b"linear nonlinear", b"nonlinear linear"),
        "fx/test/single.efx": mixed.replace(b"linear nonlinear", b"nonlinear"),
    }
    negatives = (
        mixed.replace(b"Particle", b"Tail"),
        mixed.replace(b"Particle", b"OrientedParticle"),
        mixed.replace(b"length", b"size"),
        mixed.replace(b"length", b"size2"),
        base.replace(b"flags linear", b"flags linear nonlinear").replace(b"life", b"flags useAlpha\nlife"),
        mixed.replace(b"start 2 7", b"start bad 7"),
        mixed.replace(b"end 11 19", b"end 11 19 23"),
        mixed.replace(b"linear nonlinear", b"linear nonlinear random"),
        mixed.replace(b"linear nonlinear", b"clamp nonlinear"),
        mixed.replace(b"linear nonlinear", b"linear nonlinear\nparm 75"),
        mixed.replace(b"linear nonlinear", b"linear wave"),
        mixed.replace(b"shaders [", b"wind 5\nshaders ["),
        mixed.replace(b"length", b"flags relative depthHack\nlength"),
    )
    for i, raw in enumerate(negatives):
        rows[f"fx/test/reject{i}.efx"] = raw
    return payload(rows, paths, ("fx/fire/barrelfire.efx",))


MAIN = r"""
#if !defined(_M_IX86)
#error Select the x86 MSVC environment.
#endif
static vec3_t origin={30,50,100},dir={0,0,1};
static unsigned limit;
static ceDefinition parsed;
static int load(void) {
    _setmode(_fileno(stdin),_O_BINARY);
    CHECK(fread(&count,4,1,stdin)==1 && count>0 && count<=sizeof(files)/sizeof(files[0]));
    CHECK(fread(&limit,4,1,stdin)==1 && limit<=count);
    for(unsigned i=0;i<count;i++){
        unsigned len;
        CHECK(fread(&len,4,1,stdin)==1 && len>0 && len<CEFX_PATH);
        CHECK(fread(&files[i].n,4,1,stdin)==1 && files[i].n>0 && files[i].n<=CEFX_FILE_LIMIT);
        CHECK(fread(files[i].path,len,1,stdin)==1);
        files[i].raw=malloc(files[i].n);
        CHECK(files[i].raw && fread(files[i].raw,files[i].n,1,stdin)==1);
    }
    return 0;
}
static void reset(void) {
    CG_Cod1EfxShutdown();CG_Cod1EfxClear();
    cg.time=173000;cgs.localServer=1;cgs.gametype=GT_SINGLE_PLAYER;cgs.cod1MapEntities=1;
    strcpy(cgs.mapname,"maps/carride.bsp");AxisClear(cg.refdef.viewaxis);
    cg.refdef.rdflags=0;ceState.random=0xa61579b3U;
    traces=lights=marks=refs=polygons=0;
}
typedef struct {
    qhandle_t shader;
    polyVert_t vertices[4];
} Recorded;
static Recorded frame[8],expected[8],reference[26][8];
static int sizesLive[26],liveFrames,draws;
static unsigned randomAfter;
void trap_R_AddPolyToScene(qhandle_t shader,int n,const polyVert_t *v) {
    if(!shader||n!=4||polygons>=8)abort();
    frame[polygons].shader=shader;
    memcpy(frame[polygons].vertices,v,4*sizeof(*v));
    ++polygons;
}
static int exercise(unsigned index) {
    int id,original=index==limit,n=0;
    const ceCurve *length;
    const char *names[2]={"gfx/effects/fire/smallfill","gfx/effects/fire/top"};
    unsigned saved;
    reset();
    id=CG_Cod1EfxScriptRegister(files[index].path,allow,NULL);
    if(!id)printf("rejected %s %s\n",files[index].path,lastLog);
    CHECK(id && CG_Cod1EfxScriptPlay(id,origin,0,dir,allow,NULL));
    const ceDefinition *def=ceState.cache[id-1].def;
    CHECK(def->count==(original?2:1));
    length=&def->prim[def->count-1].length;
    CHECK(!!length->nonlinear==(index!=0) && !!length->linear==(original||index==1||index==2));
    if(original){
        CHECK(length->start[0].a==1 && length->start[0].b==5);
        CHECK(length->end[0].a==40 && length->end[0].b==75);
    } else if(index) {
        CHECK(length->start[0].a==2 && length->start[0].b==7);
        CHECK(length->end[0].a==11 && length->end[0].b==19);
    }
    for(int i=0;i<CE_LIVE;i++)if(ceState.live[i].used) {
        const ceLive *l=ceState.live+i;
        CHECK(l->defId==id && l->type==CE_PARTICLE && l->script && !l->flags);
        CHECK(l->length0==0 && l->length1==0 && !l->lengthLinear);
        CHECK(l->primId==(original&&n>=3) && l->start==173000);
        CHECK(l->shader==trap_R_RegisterShader(original?names[l->primId]:"gfx/test/glow"));
        CHECK(l->alpha0==1 && l->alpha1==0 && l->alphaLinear);
        ++n;
    }
    CHECK(n==(original?8:2));
    saved=ceState.random;
    if(!index)randomAfter=saved;
    if(!original){CHECK(randomAfter==saved);}
    for(int i=0;i<26;i++) {
        int age=i*50, visible;
        cg.time=173000+age;polygons=0;
        CG_Cod1EfxAdd();
        CHECK(!refs && !marks && !lights && !traces && !leaks && ceState.random==saved);
        if(age<750){CHECK(polygons==n);}
        if(age>=1000){CHECK(polygons<=(original?5:0));}
        if(age==1250){CHECK(!polygons);}
        for(int p=0;p<polygons;p++) {
            const byte *rgba=frame[p].vertices[0].modulate;
            CHECK(rgba[3]==255);
            for(int j=1;j<4;j++) {CHECK(!memcmp(rgba,frame[p].vertices[j].modulate,4));}
            if(!original || (age<1000&&p<3)) {
                if(age==0){CHECK(rgba[0]==255 && rgba[1]==255 && rgba[2]==255);}
                if(age==500){CHECK(rgba[0]==127 && rgba[1]==127 && rgba[2]==127);}
            }
        }
        if(!index){
            sizesLive[i]=polygons;
            memcpy(reference[i],frame,polygons*sizeof(*frame));
        } else if(!original) {
            CHECK(sizesLive[i]==polygons && !memcmp(reference[i],frame,polygons*sizeof(*frame)));
        }
        visible=polygons;draws+=visible;++liveFrames;
        memcpy(expected,frame,visible*sizeof(*frame));
        polygons=0;strcpy(cgs.mapname,"maps/render_test.bsp");cg.time+=31003;
        CHECK(CG_Cod1EfxRangeSample(id,origin,0,dir,allow,NULL,age)==visible);
        CHECK(ceState.random==saved && polygons==visible && !memcmp(expected,frame,visible*sizeof(*frame)));
        strcpy(cgs.mapname,"maps/carride.bsp");
    }
    return 0;
}
int main(void) {
    char error[256];
    CHECK(!load() && limit==17 && (count==limit||count==limit+1));
    for(unsigned i=0;i<4;i++){CHECK(!exercise(i));}
    if(count>limit){CHECK(!exercise(limit));}
    reset();
    for(unsigned i=4;i<limit;i++) {
        CHECK(!CG_Cod1EfxScriptRegister(files[i].path,allow,NULL));
    }
    for(int mode=0;mode<=7;mode++)if(mode!=6) {
        CHECK(!ceParseMode(files[1].raw,files[1].n,&parsed,error,mode));
        CHECK(!parsed.count && error[0]);
    }
    reset();refusedShader=1;
    CHECK(!CG_Cod1EfxScriptRegister(files[count>limit?limit:1].path,allow,NULL));
    CHECK(!opened && reads==closes);
    CG_Cod1EfxShutdown();
    for(unsigned i=0;i<count;i++)free(files[i].raw);
    printf("PASS particle length, originals=%u frames=%d range=%d quads=%d rejected=21\n",
           count-limit,liveFrames,liveFrames,draws);
    return 0;
}
"""


def source():
    head = impact.source().split(impact.MAIN)[0]
    head = "\n".join(line for line in head.splitlines() if not line.startswith("void trap_R_AddPolyToScene("))
    return head.replace("static File files[16];", "static File files[24];") + "\n" + MAIN


def run(args):
    data = inputs(archive_paths(args))
    with tempfile.TemporaryDirectory(prefix="render_fx_length_") as folder:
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
