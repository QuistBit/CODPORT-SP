"""Exercise mode 2 bullet effects through the CSV, event, CGAME and trap boundary.

Pass --main or --manifest to include two local impacts and their CSV bindings.
No original files are written. No sound or renderer data is required.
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
            if key.endswith(".csv"):
                # Isolate the original primary and reflect rows, including
                # genuinely empty rows. Leave all EFX bytes untouched.
                prefixes = (b"bullet_small_normal,water", b"bullet_small_reflect,water",
                            b"bullet_large_normal,glass", b"bullet_large_reflect,glass")
                subset = [line for line in found[key].splitlines()
                          if b",".join(line.split(b",")[:2]).lower() in prefixes]
                if len(subset) != 4:
                    raise ValueError(f"Missing impact rows in {key}")
                rows[key] = b"\n".join(subset) + b"\n"
            else:
                rows[key] = found[key]
    data = struct.pack("<II", len(rows), limit)
    for name, raw in rows.items():
        key = name.encode("ascii")
        data += struct.pack("<II", len(key), len(raw)) + key + raw
    return data


def inputs(paths):
    ring = (b"OrientedParticle\n{\nlife 1000\nalpha\n{\nstart 0.4\nend 0\nflags linear\n}\n"
            b"size\n{\nend 30\nflags linear\n}\nshaders [ gfx/test/ripple ]\n}\n")
    mark = b"Decal\n{\nlife 5000\nshaders [ gfx/test/mark ]\n}\n"
    shard = (b"Emitter\n{\nlife 1000\nangle 0 0 0\nangleDelta 0 20 0\n"
             b"velocity 48 -10 8\ngravity -100\nbounce 0.5\n"
             b"models [ xmodel/test1 xmodel/test2 ]\nflags useModel usePhysics impactKills\n}\n")
    rows = {
        "fx/test/ripple.efx": ring,
        "fx/test/shard.efx": mark + shard,
        "fx/test.csv": (b"bullet_small_normal,water,fx/test/ripple.efx\nbullet_small_reflect,water\n"
                        b"bullet_large_normal,glass,fx/test/shard.efx\nbullet_large_reflect,glass\n"),
    }
    negative = (
        ring.replace(b"life", b"flags relative\nlife"),
        ring.replace(b"life", b"origin 1 2 3\nlife"),
        ring.replace(b"life", b"spawnFlags orgOnSphere\nlife"),
        ring.replace(b"life", b"velocity 10 0 0\nlife"),
        ring.replace(b"shaders [ gfx/test/ripple ]", b""),
        ring.replace(b"OrientedParticle", b"Particle").replace(b"life", b"flags useModel\nlife"),
        shard.replace(b"usePhysics ", b""),
        shard.replace(b" impactKills", b""),
        shard.replace(b"useModel ", b""),
        shard.replace(b"impactKills", b"impactKills relative"),
        shard.replace(b"impactKills", b"impactKills emitFx\nemitfx [ fx/test/ripple ]"),
        shard.replace(b"impactKills", b"impactKills\nshaders [ gfx/test/ripple ]"),
        shard.replace(b"impactKills", b"impactKills\nspawnFlags orgOnSphere"),
        shard.replace(b"xmodel/test1 xmodel/test2", b""),
        shard.replace(b"xmodel/test1", b"gfx/test/illegal"),
        shard.replace(b"models [", b"models [ xmodel/extra ]\nmodels ["),
        b"Emitter\n{\nflags emitFx\nemitfx [ fx/test/ripple ]\nbounce 1\n}\n",
    )
    for i, raw in enumerate(negative):
        rows[f"fx/test/reject{i}.efx"] = raw
    originals = ("fx/impacts/waterhit_small.efx", "fx/impacts/large_glass.efx", "fx/iw_impacts.csv")
    return payload(rows, paths, originals)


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

static int original,modelRegistrations,failModel,ringCount,hitMode;
static int waterRuns,glassRuns;
static qhandle_t ringMaterial,markMaterial;
static polyVert_t water[4];
static refEntity_t submitted;
static unsigned selected;
int trap_Cod1FS_GetFileList(const char *folder,const char *ext,char *out,int n) {
    if(strcmp(ext,".csv") || n<32)abort();
    if(!strcmp(folder,"soundaliases"))return 0;
    if(strcmp(folder,"fx"))abort();
    strcpy(out,original?"iw_impacts.csv":"test.csv");return 1;
}
qhandle_t trap_R_RegisterModel(const char *s) {
    const char *names[]={"xmodel/test1","xmodel/test2","xmodel/gib_glass1","xmodel/gib_glass2"};
    for(int i=0;i<2;i++)if(!Q_stricmp(s,names[i+original*2])){
        ++modelRegistrations;
        return failModel==i+1?0:301+i;
    }
    abort();return 0;
}
void trap_R_AddRefEntityToScene(const refEntity_t *re) {
    if(re->reType!=RT_MODEL || (re->hModel!=301 && re->hModel!=302))abort();
    submitted=*re;selected|=1u<<(re->hModel-301);++refs;
}
void trap_R_AddPolyToScene(qhandle_t shader,int n,const polyVert_t *v) {
    if(!shader || n!=4)abort();
    if(shader==ringMaterial){memcpy(water,v,sizeof(water));++ringCount;}
    ++polygons;
}
void CG_Cod1ImpactMark(qhandle_t h,const vec3_t org,const vec3_t normal,float angle,
                       float r,float g,float b,float a,qboolean fade,float radius,qboolean temp,int duration) {
    if(h!=markMaterial || temp || radius<=0 || duration!=(original?10000:5000))abort();
    if(!VectorCompare(org,origin) || normal[2]!=1)abort();
    ++marks;
}
void CG_Trace(trace_t *t,const vec3_t a,const vec3_t mins,const vec3_t maxs,const vec3_t b,int sk,int mask) {
    if(mins || maxs || sk!=ENTITYNUM_NONE || mask!=MASK_SOLID)abort();
    ++traces;memset(t,0,sizeof(*t));t->fraction=hitMode==1?0.25f:1;
    t->startsolid=hitMode==2;t->allsolid=hitMode==3;
    VectorCopy(b,t->endpos);VectorCopy(dir,t->plane.normal);
}
static int prepare(unsigned seed,int fail) {
    reset();modelRegistrations=0;failModel=fail;hitMode=ringCount=0;ceState.random=seed;
    ringMaterial=trap_R_RegisterShader(original?"gfx/effects/watering1":"gfx/test/ripple");
    markMaterial=trap_R_RegisterShader(original?"gfx/impact/bullethit_glass":"gfx/test/mark");
    CG_Cod1ImpactPrepare();
    CHECK(ciState.capable && ciState.tableFiles==1 && !ciState.tableErrors);
    CHECK(modelRegistrations==2 && !opened && reads==closes);
    CHECK(ciState.table.row[0][20].present && ciState.table.row[1][20].present);
    CHECK(ciState.table.row[2][9].present && ciState.table.row[3][9].present);
    CHECK(!ciState.table.row[1][20].path[0] && !ciState.table.row[3][9].path[0]);
    if(fail){CHECK(!ciState.effect[2][9]);}
    else {CHECK(ciState.effect[2][9]>0 && ciState.effect[0][20]>0);}
    return 0;
}
static int contact(int rifle,int surface) {
    vec3_t start={30,50,115},end={30,50,85};
    entityState_t evt={0};trace_t tr={0};
    tr.surfaceFlags=surface;tr.fraction=.5f;VectorCopy(dir,tr.plane.normal);
    CI_TraceSurface(&tr,(unsigned)(rifle?9:20)<<20);
    CI_WriteEvent(&evt,&tr,origin,start,end,1,rifle);
    evt.otherEntityNum=ENTITYNUM_NONE;
    CHECK(CG_Cod1BulletImpact(&evt)==qtrue && !ceImpactNoMarks);
    CHECK(ciState.events==1 && !ciState.unknown && !ciState.sounds);
    return 0;
}
static int ripple(void) {
    polyVert_t previous[4];
    CHECK(!prepare(23,0) && !contact(0,0));
    CHECK(ciState.visuals==1 && !ciState.unsupported);
    int id=ciState.effect[0][20],active=0;
    const ceCached *c=ceState.cache+id-1;
    CHECK(c->mode==2 && c->def->count==(original?5:1));
    for(int i=0;i<CE_LIVE;i++)if(ceState.live[i].used) {
        const ceLive *l=ceState.live+i;
        CHECK(l->impact && !l->rocket && !l->script && !l->model);
        if(l->type==CE_ORIENTED){
            CHECK(l->shader==ringMaterial && !l->flags && l->axis[0][2]==1);
            ++active;
        }
    }
    CHECK(active==1);
    CG_Cod1EfxAdd();
    CHECK(ringCount==1 && polygons>=(original?14:1) && !refs && !marks && !traces);
    for(int i=0;i<4;i++) {
        const byte *rgba=water[i].modulate;
        CHECK(water[i].xyz[2]==origin[2]);
        CHECK(rgba[0]==102 && rgba[1]==102 && rgba[2]==102 && rgba[3]==255);
    }
    memcpy(previous,water,sizeof(water));ringCount=polygons=0;
    VectorSet(cg.refdef.viewaxis[0],0,1,0);VectorSet(cg.refdef.viewaxis[1],0,0,1);
    VectorSet(cg.refdef.viewaxis[2],1,0,0);CG_Cod1EfxAdd();
    CHECK(ringCount==1 && !memcmp(previous,water,sizeof(water)));
    cg.time+=500;ringCount=polygons=0;CG_Cod1EfxAdd();
    CHECK(ringCount==1 && polygons==1 && water[0].modulate[0]>0 && water[0].modulate[0]<102);
    CHECK(water[0].xyz[2]==origin[2] && water[0].xyz[0]>previous[0].xyz[0]);
    cg.time+=900;polygons=0;CG_Cod1EfxAdd();
    CHECK(!polygons && !refs && !marks && !traces);
    ++waterRuns;
    return 0;
}
static int shard(unsigned seed,int surface,int overlap) {
    ceLive *l=NULL;
    refEntity_t first;
    CHECK(!prepare(seed,0) && !contact(1,surface));
    CHECK(ciState.visuals==1 && !ciState.unsupported);
    for(int i=0;i<CE_LIVE;i++)if(ceState.live[i].used && ceState.live[i].model) {
        CHECK(!l);l=&ceState.live[i];
    }
    CHECK(l && l->impact && !l->rocket && !l->script && l->type==CE_EMITTER);
    CHECK(l->flags==(CE_MODEL|CE_PHYSICS|CE_IMPACT_KILLS));
    CHECK(!traces && !refs && !marks);
    CG_Cod1EfxAdd();
    CHECK(refs==1 && marks==!(surface&SURF_NOMARKS) && !traces && !polygons);
    CHECK(submitted.hModel==l->model && VectorCompare(submitted.origin,origin));
    first=submitted;refs=0;marks=0;
    cg.time+=50;CG_Cod1EfxAdd();
    CHECK(refs==1 && !marks && traces==1 && !VectorCompare(submitted.origin,origin));
    CHECK(!VectorCompare(submitted.axis[0],first.axis[0]) || !VectorCompare(submitted.axis[1],first.axis[1]));
    first=submitted;refs=0;CG_Cod1EfxAdd();
    CHECK(refs==1 && !marks && traces==1 && !memcmp(&first,&submitted,sizeof(first)));
    if(overlap){
        hitMode=overlap;cg.time+=50;refs=0;CG_Cod1EfxAdd();
        CHECK(refs==1 && l->used && traces==2);
    }
    hitMode=1;cg.time+=50;refs=0;CG_Cod1EfxAdd();
    CHECK(traces==(overlap?3:2) && !l->used && !refs && !marks && !polygons && ceState.collided==1);
    cg.time+=50;CG_Cod1EfxAdd();CHECK(!refs && !marks && !polygons && !leaks);
    ++glassRuns;
    return 0;
}
static int rejected(void) {
    char error[256];
    for(unsigned i=3;i<limit;i++) {
        CHECK(!ceParseMode(files[i].raw,files[i].n,&parsed,error,2));
        CHECK(!parsed.count && error[0]);
    }
    for(int i=0;i<2;i++) {
        for(int mode=0;mode<8;mode++)if(mode!=2 && mode!=4 && mode!=6) {
            CHECK(!ceParseMode(files[i].raw,files[i].n,&parsed,error,mode));
        }
        CHECK(ceParseMode(files[i].raw,files[i].n,&parsed,error,4));
        CHECK(ceParseMode(files[i].raw,files[i].n,&parsed,error,6));
    }
    return 0;
}
int main(void) {
    CHECK(!load() && limit==20 && (count==limit||count==limit+3));
    CHECK(!rejected());
    for(original=0;original<=(count>limit);original++){
        selected=0;
        CHECK(!ripple());
        CHECK(!shard(1,0,0) && !shard(2,SURF_NOMARKS,2) && !shard(3,0,3));
        CHECK(selected==3);
        CHECK(!prepare(23,0) && !contact(1,SURF_NOIMPACT));
        CG_Cod1EfxAdd();CHECK(!ciState.visuals && ciState.suppressed==1 && !refs && !marks && !traces);
        for(int i=1;i<=2;i++) {
            CHECK(!prepare(23,i) && !contact(1,0));
            CG_Cod1EfxAdd();CHECK(ciState.unsupported==1 && !ciState.visuals && !refs && !marks && !traces);
        }
        refusedShader=1;
        CHECK(!prepare(23,1) && !contact(0,0));
        CHECK(!ciState.effect[0][20] && ciState.unsupported==1 && !ciState.visuals);
        CG_Cod1EfxAdd();CHECK(!refs && !marks && !traces && !polygons);
        refusedShader=0;
    }
    CHECK(!opened && reads==closes);
    CG_Cod1EfxShutdown();
    for(unsigned i=0;i<count;i++)free(files[i].raw);
    printf("PASS mode2 impact events water=%d glass=%d rejected=%u\n",waterRuns,glassRuns,limit-3);
    return 0;
}
"""


def source():
    head = impact.source().split(impact.MAIN)[0]
    head = head[:head.index("void CG_Trace(")] + head[head.index("void CG_ImpactMark("):]
    head = head[:head.index("void CG_Cod1ImpactMark(")] + head[head.index("static int check("):]
    remove = ("void trap_R_AddPolyToScene(", "void trap_R_AddRefEntityToScene(",
              "int trap_Cod1FS_GetFileList(", "qhandle_t trap_R_RegisterModel(")
    head = "\n".join(line for line in head.splitlines() if not line.startswith(remove))
    return head.replace("static File files[16];", "static File files[24];") + "\n" + MAIN


def run(args):
    data = inputs(archive_paths(args))
    with tempfile.TemporaryDirectory(prefix="render_fx_bullet_") as folder:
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
