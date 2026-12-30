"""Assert that direct world FX samples preserve live effects, shots and clocks.

The optional local roots cover already supported direct scripts. An explicit
short fixture exercises admission and draw callbacks, including a real nested
live play. The comparison snapshots the full scheduler and muzzle state.
"""
import argparse
from pathlib import Path
import struct
import subprocess
import tempfile

import run_render_material_efx_impact as impact
from run_render_material_common import archive_paths
from run_render_material_efx_sampling import stage
from run_render_material_inventory import load_archives

PARTICLE = (b"Particle\n{\nlife 1300\nvelocity 3 2 0\n"
            b"shaders [ gfx/test/sprite ]\n}\n")
ROOTS = ("smoke/whitesmoke_em", "fire/em_fire2", "explosions/explosion1")


def inputs(paths):
    rows = {"fx/test/plain.efx": PARTICLE, "fx/test/multiple.efx": PARTICLE*3}
    if paths:
        _, effects, _ = load_archives(paths)
        for stem in ROOTS:
            key = "fx/" + stem + ".efx"
            rows[key] = effects[key]
    return (struct.pack("<I", len(rows)) +
            b"".join(struct.pack("<II", len(k), len(v)) + k.encode("ascii") + v
                     for k, v in rows.items()))


HOOKS = r"""
static int onAdmit,onDraw,inner,testId,markClear;
static vec3_t pos={30,50,100},dir={0,0,1};
void CG_Cod1RenderTestClearMarks(void){++markClear;}
static int gate(void *user);
static int seek(int id,int age){
    return CG_Cod1EfxRangeSample(id,pos,1,dir,gate,NULL,age);
}
static void action(int *hook) {
    int which=*hook;*hook=0;
    switch(which){
    case 1:inner=seek(testId,40);break;
    case 2:CG_Cod1EfxRangeClear();break;
    case 3:admitted=0;break;
    case 4:CG_Cod1EfxShutdown();break;
    case 5:inner=CG_Cod1EfxScriptPlay(testId,pos,1,dir,allow,NULL);break;
    case 6:CG_Cod1EfxRangeHold(100,50,17);break;
    case 7:CG_Cod1EfxScriptClear();break;
    }
}
static int gate(void *user){action(&onAdmit);return admitted;}
"""

MAIN = r"""
static int changed,lost,charged,advanced,frames,controls;
static unsigned digest=2166136261u;
static void *savedState,*savedMuzzle;
static uint64_t cache,scene,ticket,serial;

static int reset(int index){
    int id;
    CG_Cod1EfxShutdown();CG_Cod1EfxClear();
    cgs.localServer=1;cgs.gametype=GT_SINGLE_PLAYER;cgs.cod1MapEntities=1;
    strcpy(cgs.mapname,"maps/render_test.bsp");
    AxisClear(cg.refdef.viewaxis);VectorClear(cg.refdef.vieworg);
    cg.time=70000;admitted=enabled=1;onDraw=onAdmit=inner=0;polygons=0;
    id=CG_Cod1EfxScriptRegister(files[index].path,allow,NULL);
    if(!id)abort();
    return id;
}
static void saveState(void){
    cache=ceScriptCacheGeneration;scene=ceScriptSceneGeneration;
    ticket=ceScriptTicket;serial=ceScriptSerial;
    memcpy(savedState,&ceState,sizeof(ceState));
    memcpy(savedMuzzle,&ceMuzzle,sizeof(ceMuzzle));
}
static int preserved(void){
    return !memcmp(savedState,&ceState,sizeof(ceState))&&!memcmp(savedMuzzle,&ceMuzzle,sizeof(ceMuzzle))&&
        cache==ceScriptCacheGeneration&&scene==ceScriptSceneGeneration&&
        ticket==ceScriptTicket&&serial==ceScriptSerial&&!ceRangeSeeking;
}
static int observe(int index,int which){
    int id=reset(index),i,n;
    static const int ages[]={50,500,1300,86400000};
    CHECK(CG_Cod1EfxScriptPlay(id,pos,1,dir,allow,NULL));
    ceMuzzle.count=1;ceMuzzle.shot[0].effect=3;ceMuzzle.shot[0].time=121;
    ceMuzzle.view.valid=1;ceMuzzle.view.generation=42;
    ceState.held=1;ceState.holdTime=cg.time;ceState.holdAge=300;ceState.holdNoise=51;
    ceState.clockValid=1;
    ceState.clock=cg.time+(which==1?100:which==2?-100:0);
    ceState.budgetTime=cg.time+(which==2?-100:0);ceState.budget=333;
    ceState.random=371u;ceState.allocCursor=97;
    ceScriptSerial=UINT64_MAX;
    for(i=0;i<3;i++){
        ceLive *l=ceState.live+CE_LIVE-1-i;
        l->used=1;l->impact=i<2;l->rocket=i==1;l->worldOwner=i==2?7:0;
        l->script=i==2;l->depth=9+i;
    }
    saveState();
    for(i=0;i<(int)(sizeof(ages)/sizeof(ages[0]));i++){
        sampleHash=2166136261u;
        n=seek(id,ages[i]);CHECK(n>=0);
        digest=(digest^sampleHash^(unsigned)n)*16777619u;
        ++frames;
    }
    if(!preserved())++changed;
    if(!ceMuzzle.count||!ceState.live[CE_LIVE-1].used||!ceState.held)++lost;
    if(ceState.budget!=333)++charged;
    if(ceScriptSerial!=serial)++advanced;
    return 0;
}
static int boundaries(void){
    int id=reset(0),i,n;
    ceState.clockValid=1;ceState.clock=cg.time;
    ceState.budgetTime=cg.time;ceState.budget=0;
    saveState();CHECK(seek(id,100)==-2&&preserved());
    cg.time++;saveState();CHECK(seek(id,100)==1&&preserved());
    ceState.budgetTime=cg.time;ceState.budget=1;
    saveState();CHECK(seek(id,100)==1&&seek(id,100)==1&&preserved());
    controls+=3;
    for(i=1;i<=2;++i){
        testId=reset(0);onAdmit=i;
        n=seek(testId,50);CHECK(!onAdmit&&!ceRangeSeeking);
        if(i==1){CHECK(n==1&&inner==-2&&polygons==1);}
        else {CHECK(n==-2&&!polygons);}
        ++controls;
    }
    for(i=1;i<=7;i++){
        id=reset(1);testId=CG_Cod1EfxScriptRegister(files[0].path,allow,NULL);
        CHECK(testId);
        ceState.clockValid=1;ceState.clock=cg.time;
        ceState.budgetTime=cg.time;ceState.budget=7;
        onDraw=i;saveState();n=seek(id,50);
        CHECK(!onDraw&&!ceRangeSeeking);
        if(i==1){CHECK(n==3&&inner==-2&&polygons==3&&preserved());}
        else if(i==5){
            CHECK(n==3&&inner==1&&ceState.live[0].used&&ceState.live[0].defId==testId);
            CHECK(ceState.budget==6&&ceState.played==1&&ceScriptSerial!=serial);
        } else if(i==6){CHECK(n==3&&!ceState.held&&preserved());}
        else {CHECK(n==-2&&polygons==1);}
        ++controls;
    }
    CHECK(markClear==2);
    return 0;
}
int main(void){
    unsigned i,j;
    _setmode(_fileno(stdin),_O_BINARY);
    CHECK(fread(&count,4,1,stdin)==1&&count>=2&&count<=16);
    for(i=0;i<count;i++){
        unsigned len;
        CHECK(fread(&len,4,1,stdin)==1 && len>0 && len<CEFX_PATH);
        CHECK(fread(&files[i].n,4,1,stdin)==1 && files[i].n>0 && files[i].n<=CEFX_FILE_LIMIT);
        CHECK(fread(files[i].path,len,1,stdin)==1);
        files[i].raw=malloc(files[i].n);
        CHECK(files[i].raw&&fread(files[i].raw,files[i].n,1,stdin)==1);
    }
    savedState=malloc(sizeof(ceState));savedMuzzle=malloc(sizeof(ceMuzzle));
    CHECK(savedState&&savedMuzzle);
    for(i=0;i<count;i++)for(j=0;j<3;j++){CHECK(!observe(i,j));}
    if(!changed){CHECK(!boundaries());}
    CG_Cod1EfxShutdown();
    CHECK(!opened&&closes==reads);
    free(savedState);free(savedMuzzle);
    for(i=0;i<count;i++)free(files[i].raw);
    printf("roots=%u frames=%d changed=%d lost=%d charged=%d serial=%d controls=%d digest=%08x\n",
        count,frames,changed,lost,charged,advanced,controls,digest);
    return 0;
}
"""


def source():
    head = impact.source().split(impact.MAIN)[0]
    head = head.replace("void CG_Cod1RenderTestClearMarks(void){abort();}", "")
    head = head.replace("void trap_R_AddPolyToScene(", HOOKS + "\nvoid trap_R_AddPolyToScene(")
    head = head.replace("polygons++;capture(&h,", "action(&onDraw);polygons++;capture(&h,")
    return head + MAIN


def probe(payload, asan, overrides=None, compile_units=False):
    with tempfile.TemporaryDirectory(prefix="render_fx_cursor_") as tmp:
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
    if result.returncode or b"changed=0 " not in result.stdout:
        raise SystemExit(result.returncode or 1)
