"""Verify both GAME seeds and the physical drop stop on a synthetic plane."""
import argparse
from pathlib import Path
import subprocess
import tempfile

ROOT = Path(__file__).resolve().parents[2]


def source():
    game = ROOT / "tools/source-revisions/campaign/src/game"
    main = (game / "g_main.c").read_text(encoding="utf-8")
    owner = (ROOT / "src/game/g_cod1_rng_owner.inc").read_text(encoding="utf-8")
    drop = (game / "gsc_host/g_cod1_dropped_item.inc").read_text(encoding="utf-8")
    a = main.index("static unsigned g_renderTestSeed;")
    b = main.index("\n}", main.index("static unsigned G_RenderTestBatchSeed(", a)) + 2
    gate = main[a:b]
    actor = next(s for s in main.splitlines() if s.startswith("#define C1_ACTOR_BENCHMARK_SEED "))
    a = main.index("g_renderTestSeed = G_RenderTestBatchSeed(map,restart);")
    b = main.index("\n\t{", a)
    c = main.index("#if defined(C1_RENDER_TEST_SEED)", b)
    d = main.index("#endif", c) + 6
    assert b < main.index("srand( randomSeed );") < main.index("G_Cod1RngOwnerBegin( restart );")
    assert main.count("srand(") == 1
    draw = drop[drop.index("static int DropRandom("):drop.index("static void DropQuarantine(")]
    return (HARNESS.replace("/* seed gate */", gate + "\n" + actor)
            .replace("/* draw */", draw).replace("/* owner */", owner)
            .replace("/* admit */", main[a:b]).replace("/* receipt */", main[c:d]))


HARNESS = r"""
#include <assert.h>
#include <stdint.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include "bg_cod1_drop_frame.h"
#define COD1_GSC_TEST_WIP 1
typedef int qboolean;
enum { GT_SINGLE_PLAYER=2, COD1_RNG_POLICY_FRESH_SP=1, COD1_RNG_POLICY_LEGACY=0, qtrue=1, qfalse=0 };
static struct { int time, restarted; } level;
static struct { int integer; } g_gametype = {2};
static int g_actorBenchmarkActive, loading, clocks, lines, cases, fences, reads;
static unsigned g_actorBenchmarkSeed=17;
static uint64_t epoch;
static const char *digits="",*batch="1",*exitMode="1";
static uint64_t G_Cod1EntityMapEpoch(void){return epoch;}
static int trap_Milliseconds(void){++clocks;return 7654;}
static int trap_Cvar_VariableIntegerValue(const char *k){
    if (!strcmp(k,"g_gametype"))return g_gametype.integer;
    assert(!strcmp(k,"savegame_loading"));return loading;
}
static void trap_Cvar_VariableStringBuffer(const char *k,char *dst,int count){
    const char *text;
    if (!strcmp(k,"rt_batch"))text=batch;
    else if (!strcmp(k,"rt_exit"))text=exitMode;
    else {assert(!strcmp(k,"rt_seed"));text=digits;}
    ++reads;
    snprintf(dst,count,"%s",text);
}
static void G_Printf(const char *fmt,unsigned value){
    assert(!strcmp(fmt,"[render_test] stage=seed value=%u\n")&&value);
    ++lines;
}
/* seed gate */
/* owner */
static int DropFence(void*u){++fences;return 1;}
/* draw */
static int current(void*u){return 1;}
static int relink(void*u,const c1dfState*s){return 1;}
static int think(void*u,c1dfState*s){return 1;}
static int contents(void*u,const float*p,int pass,unsigned mask,int*out){
    assert(pass==-1 && mask==0x80000000u);*out=0;return 1;
}
static int plane(void*u,int capsule,const float*a,const float*mins,const float*maxs,
                 const float*b,int pass,unsigned mask,c1dfTrace*tr){
    int i;
    assert(capsule && pass==2047 && mask==C1DM_TRACE_MASK);
    memset(tr,0,sizeof(*tr));
    tr->fraction=b[2]<1.125f ? (a[2]-1.125f)/(a[2]-b[2]) : 1;
    tr->normal[2]=1;tr->ground=2046;
    for(i=0;i<3;i++)tr->end[i]=a[i]+tr->fraction*(b[i]-a[i]);
    return 1;
}
static float landed(int born){
    c1dfServices h={0};
    c1dfState s={0};
    int i;
    s.alive=s.weapon=1;s.kind=5;s.time=born;s.owner=2047;s.flags=16;
    s.base[2]=s.origin[2]=64;s.delta[0]=46;s.delta[2]=45;s.angles[1]=145;
    for(i=0;i<3;++i){s.mins[i]=-C1DM_RADIUS;s.maxs[i]=C1DM_RADIUS;}
    h.current=current;h.link=relink;h.trace=plane;h.draw_random=DropRandom;
    h.think=think;h.contents=contents;
    fences=0;
    for(i=1;i<=11;++i){
        assert(C1DF_Run(&s,born+50*i,born+50*(i-1),&h));
        assert(s.kind==(i<10?5:0));
        assert(fences==(i<10?0:2));
    }
    assert(s.ground==2046 && fabs(s.origin[0]-20.992f)<0.001f);
    return s.origin[2];
}
static void check(const char *map,int restart,unsigned expect){
    int randomSeed=g_actorBenchmarkActive?17:7919;
    unsigned firstSeed=expect?expect:randomSeed;
    int first,second,third;
    uint32_t v,word;
    srand(firstSeed);first=rand();second=rand();third=rand();
    clocks=lines=reads=0;++epoch;++cases;
    /* admit */
    srand( randomSeed );
    assert(g_renderTestSeed==expect && (unsigned)randomSeed==firstSeed);
    if(strcmp(map,"render_test")||restart)assert(!reads);
    G_Cod1RngOwnerBegin(restart);
    /* receipt */
    assert(lines==!!expect);
    if(g_gametype.integer!=GT_SINGLE_PLAYER || loading){
        assert(!G_Cod1RngOwnerReady()&&!clocks);
    }else{
        v=expect?expect:g_actorBenchmarkActive?17u:7654u;
        assert(G_Cod1RngOwnerReady()&&clocks==1&&cod1RngOwner.state==v);
        v=G_Cod1RngStep(v);
        assert(G_Cod1RngDraw15(&word)&&word==(v>>17));
        G_Cod1RngOwnerBegin(restart);
        assert(clocks==1&&cod1RngOwner.state==v);
    }
    assert(fabs(landed(34150)-(1.625+first/65536.0))<0.00001);
    assert(fabs(landed(18000)-(1.625+second/65536.0))<0.00001);
    assert(rand()==third);
}
int main(void){
    static const char *const invalid[]={"","0","00","02","+4","-1","1 "," 12","8.0",
        "2147483648","21474836470","98765432109","4294967296","2003xyz",
        "1000000000000000000000000000000000000000000000"};
    unsigned i;
    assert(sizeof(void*)==4 && RAND_MAX==32767);
    check("render_test",0,0);
    digits="2003";check("render_test",0,2003);
    check("pathfinder",0,0);
    check("render_test",0,2003);
    check("training",0,0);check("render_test2",0,0);
    g_actorBenchmarkActive=1;check("actor_benchmark",0,0);g_actorBenchmarkActive=0;
    check("render_test",1,0);
    loading=1;check("render_test",0,0);loading=0;
    g_gametype.integer=0;check("render_test",0,0);g_gametype.integer=GT_SINGLE_PLAYER;
    batch="";check("render_test",0,0);batch="10";check("render_test",0,0);batch="1";
    exitMode="0";check("render_test",0,0);exitMode="1x";check("render_test",0,0);exitMode="1";
    for(i=0;i<sizeof(invalid)/sizeof(*invalid);++i){digits=invalid[i];check("render_test",0,0);}
    digits="1";check("render_test",0,1);
    digits="2147483647";check("render_test",0,2147483647u);
    digits="";check("render_test",0,0);
    printf("PASS %d GAME seed cases, %d timed landings\n",cases,cases*2);
    return 0;
}
"""


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--asan", action="store_true")
    args = parser.parse_args()
    with tempfile.TemporaryDirectory() as work:
        (Path(work) / "check.c").write_text(source(), encoding="utf-8")
        flags = ["/Zi", "/Od", "/fsanitize=address"] if args.asan else ["/O2"]
        subprocess.run(["cl", "/nologo", "/W3", "/std:c11", "/MT", *flags,
                        "/I"+str(ROOT/"src/game"), "check.c", "/link",
                        "/incremental:no"], cwd=work, check=True)
        subprocess.run([str(Path(work) / "check.exe")], cwd=work, check=True)


if __name__ == "__main__":
    main()
