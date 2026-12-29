"""Check script particle opacity through the CGAME scheduler and quad submission.

Run with an x86 MSVC developer prompt. --main or --manifest adds two original
smoke effects and their long-lived runner. No assets are extracted, no sound
is opened, and no display or game process is used.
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

ORIGINAL = ("fx/smoke/blacksmokelinger.efx", "fx/smoke/chimneysmoke.efx",
            "fx/smoke/oneshotblacksmokelinger.efx")


def inputs(paths):
    base = (b"Particle\n{\nlife 1000\ndelay 120\n"
            b"alpha\n{\nend 0\nflags nonlinear\n}\nflags useAlpha\n"
            b"rgb\n{\nstart 0.25 0.5 0.75\n}\nshaders [ gfx/test/opacity ]\n}\n")
    rows = {
        "fx/test/fall.efx": base,
        "fx/test/rise.efx": base.replace(b"end 0", b"start -0.5\nend 1.5"),
        "fx/test/levels.efx": base.replace(b"end 0", b"start 0.75\nend 0.25"),
        "fx/test/size.efx": base.replace(b"alpha\n", b"size\n"),
    }
    negative = (
        base.replace(b"flags useAlpha\n", b""),
        base.replace(b"useAlpha", b"useAlpha usePhysics impactKills"),
        base.replace(b"Particle", b"OrientedParticle"),
        base.replace(b"alpha\n", b"rgb\n").replace(b"end 0", b"end 0 0 0"),
        base.replace(b"nonlinear", b"nonlinear linear"),
        base.replace(b"nonlinear", b"random nonlinear"),
        base.replace(b"nonlinear", b"nonlinear clamp"),
        base.replace(b"end 0", b"end 0\nparm 75"),
        base.replace(b"end 0", b"end 0\nparm 10 60"),
        base.replace(b"delay", b"wind 32\ndelay"),
        base.replace(b"nonlinear", b"wave"),
    )
    for i, data in enumerate(negative):
        rows[f"fx/test/reject{i}.efx"] = data
    limit = len(rows)
    if paths:
        found = {}
        for path in paths:
            with zipfile.ZipFile(path) as pak:
                for member in pak.infolist():
                    name = member.filename.replace("\\", "/").lower()
                    if name in ORIGINAL:
                        if not 0 < member.file_size <= 131072:
                            raise ValueError(f"Invalid FX size for {name}")
                        found[name] = pak.read(member)
        for key in ORIGINAL:
            if key not in found:
                raise ValueError(f"Missing original EFX {key}")
            rows[key] = found[key]
    data = struct.pack("<II", len(rows), limit)
    for name, raw in rows.items():
        key = name.encode("ascii")
        data += struct.pack("<II", len(key), len(raw)) + key + raw
    return data


MAIN = r"""
#if !defined(_M_IX86)
#error Select the x86 MSVC environment.
#endif
static vec3_t origin={30,50,100},dir={0,0,1};
static int checks,negative,quads,rangeFrames,heldFrames,roots;
static int shifted;
static byte rgba[128][4];
static qhandle_t material[128];
static ceLive emitted[128];
void CG_Cod1RenderTestShiftMarks(int ms){shifted+=ms;}
void trap_R_AddPolyToScene(qhandle_t h,int n,const polyVert_t *v){
    if(n!=4 || polygons>=128 || !h)abort();
    for(int k=1;k<4;k++)if(memcmp(v[0].modulate,v[k].modulate,4))abort();
    material[polygons]=h;memcpy(rgba[polygons],v[0].modulate,4);++polygons;
}
static void reset(void){
    CG_Cod1EfxShutdown();CG_Cod1EfxClear();
    cg.time=173000;cgs.localServer=1;cgs.gametype=GT_SINGLE_PLAYER;cgs.cod1MapEntities=1;
    strcpy(cgs.mapname,"maps/redsquare.bsp");AxisClear(cg.refdef.viewaxis);
    cg.refdef.rdflags=0;ceState.random=0xa61579b3U;
}
static int inspect(int kind,int used,int when){
    int expected=0;
    for(int i=0;i<used;i++){
        const ceLive *l=&emitted[i];
        if(when<l->start || when>=l->end)continue;
        /* Independent form of the remaining-time fraction. Blend sampled
         * values before clamp. Do not treat either endpoint as a time. */
        const float left=(float)((l->end-when)/(l->end-l->start));
        float a=(float)((double)l->alpha1+((double)l->alpha0-l->alpha1)*left);
        if(a<0)a=0;if(a>1)a=1;
        CHECK(expected<polygons && material[expected]==l->shader);
        CHECK(rgba[expected][3]==(byte)(a*255.0f));
        if(kind<3)CHECK(rgba[expected][0]==63 && rgba[expected][1]==127 && rgba[expected][2]==191);
        if(kind==0){
            int age=when-173120;
            if(age==0)CHECK(rgba[expected][3]==255);
            if(age==250)CHECK(rgba[expected][3]==191);
            if(age==500)CHECK(rgba[expected][3]==127);
            if(age==600)CHECK(rgba[expected][3]==102);
            if(age==750)CHECK(rgba[expected][3]==63);
            if(age==999)CHECK(rgba[expected][3]==0);
        }
        ++expected;
    }
    CHECK(polygons==expected && !lights && !refs && !marks && !traces);
    ++checks;quads+=expected;
    return 0;
}
static int exercise(int index,int kind){
    const int shortAges[]={0,119,120,121,370,620,720,870,1119,1120,1121};
    const int smokeAges[]={0,30,530,1250,2500,3200,3999,4300,5030,5999,6031};
    const int longAges[]={149999,150100,150600,151600,154000,159900};
    const int *ages=kind<3?shortAges:kind==5?longAges:smokeAges;
    int n=kind==5?6:11,used=0,id,first=quads;
    const char *shader=kind<3?"gfx/test/opacity":"gfx/effects/whitesmoke";
    reset();
    id=CG_Cod1EfxScriptRegister(files[index].path,allow,NULL);
    if(!id)printf("rejected %s: %s\n",files[index].path,lastLog);
    CHECK(id && CG_Cod1EfxScriptPlay(id,origin,0,dir,allow,NULL));
    unsigned saved=ceState.random;
    for(int i=0;i<CE_LIVE;i++)if(ceState.live[i].used){
        const ceLive *l=ceState.live+i;
        const ceCached *c=ceState.cache+l->defId-1;
        const cePrimitive *p=c->def->prim+l->primId;
        CHECK(used<128 && c->mode==6 && l->type==CE_PARTICLE && l->script && l->flags==CE_ALPHA);
        CHECK(p->alpha.nonlinear && !p->alpha.linear && !p->alpha.parmCount);
        CHECK(p->shaderCount==1 && !Q_stricmp(p->shaders[0],shader));
        CHECK(l->shader==trap_R_RegisterShader(shader));
        if(kind<3)CHECK(l->start==173120 && l->end==174120);
        if(kind>=3){
            CHECK(l->end-l->start>=4000 && l->end-l->start<=6000 && l->alpha1==0);
            if(kind==4){CHECK(l->alpha0>=.9f && l->alpha0<=1);}
            else {CHECK(l->alpha0==1);}
            if(kind!=5){CHECK(l->start>=173000 && l->start<=173030);}
            else {CHECK(l->start>=323000 && l->start<=383030 && l->depth==1);}
        }
        emitted[used++]=*l;
    }
    CHECK(kind==5?(used>=90 && used<=120):used==1);
    for(int i=0;i<n;i++){
        int when=173000+ages[i],countLive;
        cg.time=when;polygons=0;CG_Cod1EfxAdd();
        CHECK(!inspect(kind,used,when) && ceState.random==saved);
        countLive=polygons;
        strcpy(cgs.mapname,"maps/render_test.bsp");cg.time=when+53013;polygons=0;
        int got=CG_Cod1EfxRangeSample(id,origin,0,dir,allow,NULL,ages[i]);
        CHECK(got==countLive && !inspect(kind,used,when) && ceState.random==saved);
        strcpy(cgs.mapname,"maps/redsquare.bsp");
        ++rangeFrames;
    }
    CHECK(quads>first);
    ++roots;return 0;
}
static int held(void){
    reset();strcpy(cgs.mapname,"maps/render_test.bsp");
    int id=CG_Cod1EfxScriptRegister(files[0].path,allow,NULL);
    CHECK(id && CG_Cod1EfxScriptPlay(id,origin,0,dir,allow,NULL));
    cg.time+=720;polygons=0;CG_Cod1EfxAdd();
    CHECK(polygons==1 && rgba[0][3]==102);
    unsigned rng=ceState.random;
    cg.refdef.rdflags|=RDF_COD1_RANGE_CLOCK;
    for(int i=0;i<3;i++){
        cg.time+=451;polygons=0;
        CG_Cod1EfxRangeHold(451,720,720);CG_Cod1EfxAdd();
        CHECK(polygons==1 && rgba[0][3]==102 && ceState.random==rng);
        ++heldFrames;
    }
    CHECK(shifted==1353);
    return 0;
}
int main(void){
    unsigned limit;
    _setmode(_fileno(stdin),_O_BINARY);
    CHECK(fread(&count,4,1,stdin)==1 && count<=24);
    CHECK(fread(&limit,4,1,stdin)==1 && limit>=4 && (limit==count || count==limit+3));
    for(unsigned i=0;i<count;i++){
        unsigned len;
        CHECK(fread(&len,4,1,stdin)==1 && len>0 && len<CEFX_PATH);
        CHECK(fread(&files[i].n,4,1,stdin)==1 && files[i].n>0 && files[i].n<=CEFX_FILE_LIMIT);
        CHECK(fread(files[i].path,len,1,stdin)==1);
        files[i].raw=malloc(files[i].n);CHECK(files[i].raw && fread(files[i].raw,files[i].n,1,stdin)==1);
    }
    reset();
    ceDefinition *def=malloc(sizeof(*def));char why[256];CHECK(def);
    for(int mode=0;mode<=7;mode++)if(mode!=6){
        CHECK(!ceParseMode(files[0].raw,files[0].n,def,why,mode));++negative;
    }
    CHECK(ceParseMode(files[3].raw,files[3].n,def,why,6));
    CHECK(def->prim[0].size.nonlinear && !def->prim[0].alpha.nonlinear);free(def);
    for(unsigned i=4;i<limit;i++){
        CHECK(!CG_Cod1EfxScriptRegister(files[i].path,allow,NULL));++negative;
    }
    refusedShader=1;
    CHECK(!CG_Cod1EfxScriptRegister(files[0].path,allow,NULL));++negative;
    refusedShader=0;
    for(int i=0;i<3;i++){CHECK(!exercise(i,i));}
    for(unsigned i=limit;i<count;i++){CHECK(!exercise((int)i,(int)(3+i-limit)));}
    CHECK(!held());
    CG_Cod1EfxShutdown();
    CHECK(!opened && reads==closes);
    for(unsigned i=0;i<count;i++)free(files[i].raw);
    printf("x86 roots=%d checks=%d rangeFrames=%d quads=%d held=%d negatives=%d\n",
           roots,checks,rangeFrames,quads,heldFrames,negative);
    return 0;
}
"""


def source():
    head = impact.source().split(impact.MAIN)[0]
    head = "\n".join(line for line in head.splitlines() if not line.startswith((
        "void trap_R_AddPolyToScene(", "void CG_Cod1RenderTestShiftMarks(")))
    return head.replace("static File files[16];", "static File files[24];") + "\n" + MAIN


def run(args):
    payload = inputs(archive_paths(args))
    with tempfile.TemporaryDirectory(prefix="render_fx_alpha_") as folder:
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
        subprocess.run([work / "probe.exe"], cwd=work, input=payload, check=True)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    source_args = parser.add_mutually_exclusive_group()
    source_args.add_argument("--main", type=Path)
    source_args.add_argument("--manifest", type=Path)
    parser.add_argument("--asan", action="store_true")
    parser.add_argument("--compile-units", action="store_true")
    run(parser.parse_args())
