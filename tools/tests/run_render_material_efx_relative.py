"""Check ownerless relative Particle groups separately from real attachments.

The optional local resource is the aircraft burst used via playfx in Airfield.
The x86 CGAME tests retain the script command and tag ownership distinction.
"""
import argparse
from pathlib import Path
import subprocess
import tempfile

from run_render_material_common import archive_paths
import run_render_material_efx_length as length
from run_render_material_efx_sampling import stage


def inputs(paths):
    base = (b"Particle\n{\nlife 1000\norigin 4 3 2\nvelocity 1 4 2\n"
            b"alpha\n{\nend 0\nflags linear\n}\nshaders [ gfx/test/glow ]\n}\n")
    rel = base.replace(b"life", b"flags relative\nlife")
    shaped = b"spawnFlags orgOnCylinder axisFromSphere\nlife"
    rows = {
        "fx/test/ordinary.efx": base + base.replace(b"life", shaped),
        "fx/test/unbound.efx": rel + rel.replace(b"life", shaped),
        "fx/test/attach.efx": rel,
        "fx/test/nested.efx": b"FxRunner\n{\nplayfx [ test/unbound ]\n}\n",
        "fx/test/metadata.efx": rel.replace(
            b"life", b"length\n{\nstart 3 4\nflags linear nonlinear\n}\nlife"),
    }
    negative = (
        base + rel, rel + base,
        rel.replace(b"relative", b"relative depthHack"),
        rel.replace(b"relative", b"relative useAlpha"),
        rel.replace(b"relative", b"relative usePhysics impactKills"),
        rel.replace(b"Particle", b"Tail"),
        rel.replace(b"Particle", b"OrientedParticle"),
        rel + b"Sound\n{\nsounds [ cue ]\n}\n",
        b"Emitter\n{\nflags useModel relative\nmodels [ xmodel/fixture ]\n}\n",
    )
    for i, raw in enumerate(negative):
        rows[f"fx/test/reject{i}.efx"] = raw
    return length.payload(rows, paths, ("fx/tagged/stukka_boom1.efx",))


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
static Recorded frame[12],held[12],reference[21][2];
static unsigned randomAfter;
static int ownerCalls,readOwner,shift,checks;
static int matrix(int owner,uint64_t epoch,uint32_t generation,float out[16]) {
    if(!readOwner || owner!=41 || epoch!=7 || generation!=3)abort();
    ++ownerCalls;
    if(readOwner<0)return 0;
    memset(out,0,16*sizeof(float));out[0]=out[5]=out[10]=out[15]=1;
    out[12]=2.0f+shift;out[13]=5;out[14]=8;
    return 1;
}
void trap_R_AddPolyToScene(qhandle_t shader,int n,const polyVert_t *v) {
    if(!shader||n!=4||polygons>=12)abort();
    frame[polygons].shader=shader;
    memcpy(frame[polygons].vertices,v,4*sizeof(*v));
    ++polygons;
}
static int captureWorld(int index,int directed){
    int original=index==limit,n=0;
    vec3_t basis[3];
    reset();cg.time=0;AxisClear(basis);
    int id=CG_Cod1EfxScriptRegister(files[index].path,allow,NULL);
    CHECK(id && CG_Cod1EfxScriptPlay(id,origin,directed,dir,allow,NULL));
    unsigned saved=ceState.random;
    if(!index)randomAfter=saved;
    if(index){
        unsigned played=ceState.played;
        CHECK(!CG_Cod1EfxScriptPlayBasis(id,origin,basis,allow,NULL));
        CHECK(ceState.played==played && ceState.random==saved);
    }
    for(int i=0;i<CE_LIVE;i++)if(ceState.live[i].used) {
        const ceLive *l=ceState.live+i;
        CHECK(l->type==CE_PARTICLE && l->script && !l->worldOwner && !l->relative && !l->attachment);
        CHECK(l->flags==(index?CE_RELATIVE:0));
        if(original) {
            CHECK(l->primId==(n<3?0:n<7?1:2));
            CHECK(l->end==(n<7?500:1000));
            if(n<3){
                CHECK(l->shader==trap_R_RegisterShader("gfx/effects/explosion/explosion_1") ||
                      l->shader==trap_R_RegisterShader("gfx/effects/fire/hotspot"));
            } else {
                CHECK(l->shader==trap_R_RegisterShader(n<7?"gfx/effects/fire/burn":"gfx/effects/fire/hotspot"));
            }
        }
        ++n;
    }
    CHECK(n==(original?11:2));
    if(!original){CHECK(randomAfter==saved);}
    for(int i=0;i<21;i++){
        int age=i*50,visible=age>=1000?0:original?(age<500?11:4):2;
        cg.time=age;polygons=0;CG_Cod1EfxAdd();
        CHECK(!refs && !marks && !lights && !traces && polygons==visible && ceState.random==saved);
        if(!index){
            memcpy(reference[i],frame,visible*sizeof(*frame));
        }else if(!original){
            CHECK(!memcmp(reference[i],frame,visible*sizeof(*frame)));
        }
        memcpy(held,frame,visible*sizeof(*frame));
        strcpy(cgs.mapname,"maps/render_test.bsp");cg.time+=31003;polygons=0;
        CHECK(CG_Cod1EfxRangeSample(id,origin,directed,dir,allow,NULL,age)==visible);
        CHECK(ceState.random==saved && polygons==visible && !memcmp(held,frame,visible*sizeof(*frame)));
        strcpy(cgs.mapname,"maps/airfield.bsp");++checks;
    }
    CHECK(!ownerCalls);
    return 0;
}
static int tag(void){
    vec3_t basis[3];AxisClear(basis);reset();readOwner=1;
    int a=CG_Cod1EfxScriptRegister(files[2].path,allow,NULL);
    int b=CG_Cod1EfxAttachedRegister(files[2].path,allow,NULL);
    CHECK(a && b && a!=b);
    CHECK(!CG_Cod1EfxScriptPlayBasis(a,origin,basis,allow,NULL));
    CHECK(!CG_Cod1EfxAttachedPlay(a,41,7,3,allow,NULL));
    CHECK(CG_Cod1EfxAttachedPlay(b,41,7,3,allow,NULL));
    ceLive *l=ceState.live;CHECK(l->worldOwner==42 && l->worldEpoch==7 && l->worldGeneration==3);
    CG_Cod1EfxAdd();CHECK(polygons==1 && l->pos[0]==6 && l->pos[1]==8 && l->pos[2]==10);
    shift=11;polygons=0;CG_Cod1EfxAdd();CHECK(polygons==1 && l->pos[0]==17);
    readOwner=-1;polygons=0;CG_Cod1EfxAdd();CHECK(!polygons && !l->used && ownerCalls==4);
    CG_Cod1EfxAttachedResolver(NULL);
    return 0;
}
int main(void){
    vec3_t basis[3];AxisClear(basis);
    CHECK(!load() && limit==14 && (count==limit||count==limit+1));
    CG_Cod1EfxAttachedResolver(matrix);
    for(int i=0;i<2;i++){
        reset();
        if(i){CHECK(CG_Cod1EfxScriptRegister(files[1].path,allow,NULL));}
        CHECK(!CG_Cod1EfxScriptRegister(files[3].path,allow,NULL));
        CHECK(CG_Cod1EfxScriptRegister(files[1].path,allow,NULL));
    }
    reset();
    for(unsigned i=5;i<limit;i++){CHECK(!CG_Cod1EfxScriptRegister(files[i].path,allow,NULL));}
    int id=CG_Cod1EfxScriptRegister(files[4].path,allow,NULL);
    CHECK(id && !CG_Cod1EfxScriptPlayBasis(id,origin,basis,allow,NULL));
    CHECK(CG_Cod1EfxScriptPlay(id,origin,0,dir,allow,NULL));
    CG_Cod1EfxAdd();CHECK(polygons==1);
    for(int directed=0;directed<2;directed++){
        CHECK(!captureWorld(0,directed) && !captureWorld(1,directed));
    }
    if(count>limit){CHECK(!captureWorld(limit,0));}
    CHECK(!tag());
    CHECK(!opened && reads==closes);
    CG_Cod1EfxShutdown();
    for(unsigned i=0;i<count;i++)free(files[i].raw);
    printf("PASS mode6 unbound particles frames=%d originals=%u owner_reads=%d\n",
           checks,count-limit,ownerCalls);
    return 0;
}
"""


def source():
    head = length.source().split(length.MAIN)[0]
    return head + MAIN


def run(args):
    data = inputs(archive_paths(args))
    with tempfile.TemporaryDirectory(prefix="render_fx_unbound_") as folder:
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
