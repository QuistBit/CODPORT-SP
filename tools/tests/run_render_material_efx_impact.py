"""Replay a standalone impactKills Particle with ordinary script and impact schedulers.

Use --main or --manifest for the local retail particle systems and their complete
runner dependencies. The filesystem and graphics calls are mocked at the trap
boundary. All effect text is piped directly to the probe via stdin.
"""
import argparse
from pathlib import Path
import struct
import subprocess
import tempfile
from run_render_material_common import archive_paths
from run_render_material_efx_sampling import C_SRC, stage
from run_render_material_inventory import load_archives

ACTUAL = ("fire/fireheavysmoke", "fire/tank_burn", "fire/tank_burn2",
          "fire/wild1", "fire/wild2")
CHILDREN = ("smoke/firesmoke", "smoke/firesmoke_col2")
PARTICLE = (b"Particle\n{\nflags impactKills\nlife 1200\nvelocity 1 4 2\n"
            b"shaders [ gfx/test/glow ]\n}\n")


def inputs(paths):
    rows = {
        "fx/test/solo.efx": PARTICLE,
        "fx/test/collision.efx": PARTICLE.replace(b"impactKills", b"usePhysics impactKills"),
        "fx/test/noresponse.efx": PARTICLE.replace(b"impactKills", b"usePhysics"),
        "fx/test/mixed.efx": PARTICLE.replace(b"impactKills", b"useAlpha impactKills"),
        "fx/test/oriented.efx": PARTICLE.replace(b"Particle", b"OrientedParticle"),
        # A free model with impactKills is now supported. Its unmodified
        # form and physical counterpart are exercised by the static suite.
        # A relative emitter is still outside that domain.
        "fx/test/model.efx": (b"Emitter\n{\nflags useModel impactKills relative\nlife 1000\n"
                             b"models [ xmodel/fixture ]\n}\n"),
    }
    if paths:
        _, effects, _ = load_archives(paths)
        for name in ACTUAL + CHILDREN:
            key = "fx/" + name + ".efx"
            rows[key] = effects[key]
    return struct.pack("<I", len(rows)) + b"".join(
        struct.pack("<II", len(k), len(v)) + k.encode("ascii") + v for k,v in rows.items())


IO = r"""
typedef struct { char path[CEFX_PATH]; char *raw; unsigned n; } File;
static File files[16];
static unsigned count;
static int reads,closes,traces,opened,refusedShader;
#define STEPS 91
static unsigned char baseline[STEPS][8192];
static int sizes[STEPS],step,offset,stageMode,compared;
static void captureBytes(const void *src,int bytes) {
    if(!stageMode)return;
    if(bytes<0 || offset>8192-bytes)abort();
    if(stageMode==2)memcpy(baseline[step]+offset,src,bytes);
    else {
        if(offset+bytes>sizes[step] || memcmp(baseline[step]+offset,src,bytes))abort();
        compared+=bytes;
    }
    offset+=bytes;
}
static char lastLog[512];
void QDECL CG_Printf(const char *fmt,...) {
    va_list ap;va_start(ap,fmt);vsnprintf(lastLog,sizeof(lastLog),fmt,ap);va_end(ap);
}
int trap_FS_FOpenFile(const char *path,fileHandle_t *file,fsMode_t mode) {
    unsigned i;
    if(opened || mode!=FS_READ)abort();
    for(i=0;i<count;i++)if(!Q_stricmp(files[i].path,path)) {
        *file=opened=(int)i+1;
        return files[i].n;
    }
    *file=0;return -1;
}
void trap_FS_Read(void *dst,int n,fileHandle_t file) {
    if(!opened || file!=opened || files[file-1].n!=(unsigned)n)abort();
    memcpy(dst,files[file-1].raw,n);++reads;
}
void trap_FS_FCloseFile(fileHandle_t file) {
    if(!opened || file!=opened)abort();
    opened=0;++closes;
}
qhandle_t trap_R_RegisterShader(const char *s) {
    unsigned h=0;
    if(!s || !*s)abort();
    if(refusedShader)return 0;
    while(*s)h=31u*h+(unsigned char)*s++;
    return (h&0x3fffffff)+1;
}
"""

MAIN = r"""
typedef struct { unsigned shape,random;int polygons,refs; } Frame;
static int frames,draws,rangeChecks,negatives,scriptRejected,parity,liveFlags;
static int run(int id,int mode,unsigned seed,Frame out[STEPS]) {
    vec3_t origin={30,50,100},dir={0,0,1},basis[3];
    int i,j,n=0;
    cg.time=0;strcpy(cgs.mapname,"maps/pathfinder.bsp");
    CG_Cod1EfxClear();ceState.random=seed;traces=0;
    ceCheckClock();AxisClear(basis);
    if(mode==6) { CHECK(CG_Cod1EfxScriptPlay(id,origin,0,dir,allow,NULL)); }
    else ceSpawn(id,origin,basis,0,0);
    for(j=0;j<CE_LIVE;j++) {
        const ceLive *l=ceState.live+j;
        if(l->used && l->defId==id && !l->primId) {
            CHECK(l->flags==CE_IMPACT_KILLS && l->type==CE_PARTICLE && l->script==(mode==6));
            n++;
        }
    }
    CHECK(n>0);liveFlags+=n;
    for(i=0;i<STEPS;i++) {
        polygons=marks=refs=lights=0;sampleHash=2166136261u;
        step=i;stageMode=mode;offset=0;
        cg.time=i*50;CG_Cod1EfxAdd();
        if(mode==2)sizes[i]=offset;else { CHECK(sizes[i]==offset); }
        stageMode=0;
        CHECK(!traces && !lights && !marks && !leaks);
        out[i].shape=sampleHash;out[i].random=ceState.random;
        out[i].polygons=polygons;out[i].refs=refs;
        if(mode==6){frames++;draws+=polygons+refs;}
    }
    return 0;
}
static int compare(int index) {
    int a,b,c,i,j,n,submitted;
    vec3_t origin={30,50,100},dir={0,0,1};
    static const unsigned seeds[]={0xa61579b3u,1,13579,4294967295u};
    static const int ages[]={0,50,350,850,1200,2000,4500};
    Frame early[STEPS],rocket[STEPS],script[STEPS];
    a=ceRegisterMode(files[index].path,0,2);
    b=ceRegisterMode(files[index].path,0,4);
    if(!a || !b)printf("impact rejection file=%d mode2=%d mode4=%d %s\n",index,a,b,lastLog);
    CHECK(a>0 && b>0);
    c=CG_Cod1EfxScriptRegister(files[index].path,allow,NULL);
    if(!c) {
        printf("script rejection file=%d %s",index,lastLog);
        ++scriptRejected;
    }
    for(j=0;j<4;j++) {
        CHECK(!run(a,2,seeds[j],early));
        CHECK(!run(b,4,seeds[j],rocket));
        CHECK(!memcmp(early,rocket,sizeof(early)));
        if(!c)continue;
        CHECK(!run(c,6,seeds[j],script));
        CHECK(!memcmp(early,script,sizeof(early)));
        parity+=STEPS;
        if(j)continue;
        strcpy(cgs.mapname,"maps/render_test.bsp");
        for(i=0;i<7;i++){
            int t=ages[i];unsigned saved=ceState.random;
            cg.time=10000+t;
            polygons=refs=lights=marks=0;sampleHash=2166136261u;
            step=t/50;stageMode=6;offset=0;
            n=CG_Cod1EfxRangeSample(c,origin,0,dir,allow,NULL,t);
            stageMode=0;CHECK(ceState.random==saved);
            CHECK(offset==sizes[step]);
            submitted=polygons+refs;
            CHECK(n>=0 && submitted==early[t/50].polygons+early[t/50].refs);
            CHECK(early[t/50].shape==sampleHash);
            rangeChecks++;
        }
    }
    return 0;
}
int main(void) {
    unsigned i;int id;
    vec3_t origin={30,50,100},dir={0,0,1};
    _setmode(_fileno(stdin),_O_BINARY);
    CHECK(fread(&count,4,1,stdin)==1 && (count==6||count==13));
    for(i=0;i<count;i++){
        unsigned len;
        CHECK(fread(&len,4,1,stdin)==1 && len>0 && len<CEFX_PATH);
        CHECK(fread(&files[i].n,4,1,stdin)==1 && files[i].n>0 && files[i].n<=CEFX_FILE_LIMIT);
        CHECK(fread(files[i].path,len,1,stdin)==1);
        files[i].raw=malloc(files[i].n);
        CHECK(files[i].raw && fread(files[i].raw,files[i].n,1,stdin)==1);
    }
    cg.time=1000;cgs.localServer=1;cgs.gametype=GT_SINGLE_PLAYER;cgs.cod1MapEntities=1;
    strcpy(cgs.mapname,"maps/pathfinder.bsp");AxisClear(cg.refdef.viewaxis);
    CHECK(!compare(0));
    if(count==13)for(i=6;i<=10;i++) { CHECK(!compare((int)i)); }
    CG_Cod1EfxClear();
    for(i=2;i<=5;i++) {
        CHECK(!CG_Cod1EfxScriptRegister(files[i].path,allow,NULL));++negatives;
    }
    cg.time=500;traces=0;
    id=CG_Cod1EfxScriptRegister(files[1].path,allow,NULL);
    CHECK(id && CG_Cod1EfxScriptPlay(id,origin,0,dir,allow,NULL));
    cg.time=550;polygons=0;CG_Cod1EfxAdd();
    CHECK(traces==1 && polygons==0);
    CHECK(!scriptRejected && rangeChecks==(count==13?42:7));
    printf("rejected=%d physicalTraces=%d untouched=%d flags=%d campaignFrames=%d quads=%d parity=%d sample=%d bytes=%d\n",
           scriptRejected,traces,negatives,liveFlags,frames,draws,parity,rangeChecks,compared);
    CG_Cod1EfxShutdown();
    admitted=0;CHECK(!CG_Cod1EfxScriptRegister(files[0].path,allow,NULL));
    admitted=1;refusedShader=1;CHECK(!CG_Cod1EfxScriptRegister(files[0].path,allow,NULL));
    CG_Cod1EfxShutdown();
    CHECK(!opened && reads==closes);
    for(i=0;i<count;i++)free(files[i].raw);
    return 0;
}
"""


def source():
    head=C_SRC.split("static char buffer[CEFX_FILE_LIMIT+1];")[0]
    for name in ("CG_Printf(", "trap_FS_FOpenFile(", "trap_FS_Read(",
                 "trap_FS_FCloseFile(", "trap_R_RegisterShader("):
        lines=[l for l in head.splitlines() if name in l]
        assert len(lines)==1 and "abort();" in lines[0]
        head=head.replace(lines[0],"")
    head=head.replace("int f){abort();}", "int f){if(strncmp(n,\"cg_cod1Impact\",13))abort();v->integer=atoi(s);}")
    head=head.replace("static void capture(const void *src,int bytes) {",
                      "static void capture(const void *src,int bytes) { captureBytes(src,bytes);")
    head=head.replace("static int enabled=1,",IO+"\nstatic int enabled=1,")
    head=head.replace("memset(t,0,sizeof(*t));t->fraction=", "++traces;memset(t,0,sizeof(*t));t->fraction=")
    head=head.replace("polygons++;capture(v,", "polygons++;capture(&h,sizeof(h));capture(v,")
    head=head.replace("refs++;capture(re->origin,", "refs++;capture(&re->customShader,sizeof(re->customShader));capture(re->axis,sizeof(re->axis));capture(re->origin,")
    checks=C_SRC[C_SRC.index("static int check("):C_SRC.index("static int sample(")]
    return "#include <stdarg.h>\n"+head+checks+MAIN


def probe(payload, asan, overrides=None, parent=None):
    with tempfile.TemporaryDirectory(prefix="team892_effects_",dir=parent) as tmp:
        work=stage(Path(tmp))
        for filename,text in (overrides or {}).items():
            (work / Path(filename).name).write_text(text,encoding="utf-8")
        (work / "probe.c").write_text(source(),encoding="utf-8")
        cmd=["cl","/nologo","/std:c11","/MT","/W3","/DNDEBUG","/DWIN32","/D_WINDOWS",
             "/DCGAMEDLL","/D_CRT_SECURE_NO_WARNINGS","/Gy","/I.","/I../game","/I../renderer","/I../qcommon"]
        cmd+=(["/Od","/Zi","/fsanitize=address"] if asan else ["/O2"])
        subprocess.run(cmd+["probe.c","../game/q_math.c","../game/q_shared.c",
                            "/link","/OPT:REF","/incremental:no"],cwd=work,check=True)
        return subprocess.run([work/"probe.exe"],cwd=work,input=payload,
                              stdout=subprocess.PIPE,check=False)


if __name__=="__main__":
    parser=argparse.ArgumentParser(description=__doc__)
    source_args=parser.add_mutually_exclusive_group()
    source_args.add_argument("--main",type=Path)
    source_args.add_argument("--manifest",type=Path)
    parser.add_argument("--asan",action="store_true")
    args=parser.parse_args()
    paths=archive_paths(args)
    result=probe(inputs(paths),args.asan)
    print(result.stdout.decode("ascii","replace"),end="")
    if result.returncode or b"rejected=0 " not in result.stdout:
        raise SystemExit("Failed Particle impact parity")
