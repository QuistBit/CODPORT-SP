"""Exercise the profiled map admission fragment with the GAME RNG owner on Win32."""
import argparse
from pathlib import Path
import subprocess
import sys
import tempfile

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "tools/actor_benchmark"))
import instrument


HARNESS = r"""
#include <assert.h>
#include <stdint.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#define MAX_QPATH 64
#define COD1_GSC_TEST_WIP 1
typedef int qboolean;
enum { GT_SINGLE_PLAYER=2, COD1_RNG_POLICY_FRESH_SP=1, COD1_RNG_POLICY_LEGACY=0 };
static struct { int time, restarted; } level;
static struct { int integer; } g_gametype = {2};
static int g_actorBenchmarkActive, loading, clocks, lines, cases;
static unsigned g_actorBenchmarkSeed=17;
static uint64_t epoch;
static const char *mapname, *requested, *digits, *mode;
static uint64_t G_Cod1EntityMapEpoch(void){return epoch;}
static int trap_Milliseconds(void){++clocks; return 7654;}
static int trap_Cvar_VariableIntegerValue(const char *name){
    if (!strcmp(name,"g_gametype")) return g_gametype.integer;
    assert(!strcmp(name,"savegame_loading")); return loading;
}
static void trap_Cvar_VariableStringBuffer(const char *key,char *dst,int count){
    const char *s = !strcmp(key,"ab_replay") ? requested :
        !strcmp(key,"mapname") ? mapname : !strcmp(key,"ab_profile") ? mode : digits;
    snprintf(dst,count,"%s",s);
}
static void G_Printf(const char *fmt,unsigned value){
    assert(!strcmp(fmt,"[ActorReplay] seed=%u\n") && value);
    ++lines;
}
/* gate */
/* owner */
static void admit(const char* map,int restart,unsigned expect) {
    int randomSeed=7919;
    lines=clocks=0; ++epoch; ++cases;
    /* init */
    assert(lines==!!expect && g_profileMapSeed==expect);
    assert(randomSeed==(int)(expect?expect:7919));
    G_Cod1RngOwnerBegin(restart);
    if(g_gametype.integer!=GT_SINGLE_PLAYER || loading){
        assert(!G_Cod1RngOwnerReady() && !clocks);
    }else{
        unsigned wanted=g_actorBenchmarkActive?g_actorBenchmarkSeed:expect?expect:7654;
        assert(G_Cod1RngOwnerReady() && clocks==1 && cod1RngOwner.state==wanted);
        ++cod1RngOwner.state;
        G_Cod1RngOwnerBegin(restart);
        assert(G_Cod1RngOwnerReady() && clocks==1 && cod1RngOwner.state==wanted+1);
    }
}
int main(void){
    static const char *const invalid[] = {"","0","00","02","+4","-1","1 "," 12","8.0",
        "2147483648","21474836470","98765432109","4294967296","2003xyz"};
    static const char *const modes[]={"","0","-1","4","01","2x","1234"};
    char tooLong[MAX_QPATH+1], prefix[MAX_QPATH];
    unsigned i;
    assert(sizeof(void*)==4);
    requested=mapname="dawnville"; mode="1"; digits="2003";
    admit(mapname,0,2003);
    requested="";admit(mapname,0,0);
    requested="Dawnville";admit(mapname,0,0);
    requested=mapname;admit(mapname,1,0);
    loading=1;admit(mapname,0,0);loading=0;
    g_gametype.integer=0;admit(mapname,0,0);g_gametype.integer=2;
    for(i=0;i<sizeof(invalid)/sizeof(*invalid);++i){digits=invalid[i];admit(mapname,0,0);}
    digits="2147483647";mode="3";admit(mapname,0,2147483647u);
    digits="1";mode="2";admit(mapname,0,1);
    for(i=0;i<sizeof(modes)/sizeof(*modes);++i){mode=modes[i];admit(mapname,0,0);}
    mode="1";requested=mapname="";admit("",0,0);
    requested=mapname="render_test";admit(mapname,0,0);
    requested=mapname="actor_benchmark";admit(mapname,0,0);
    g_actorBenchmarkActive=1;admit(mapname,0,0);g_actorBenchmarkActive=0;
    memset(tooLong,'a',MAX_QPATH);tooLong[MAX_QPATH]=0;
    memcpy(prefix,tooLong,MAX_QPATH-1);prefix[MAX_QPATH-1]=0;
    requested=tooLong;mapname=prefix;admit(prefix,0,0);
    requested=prefix;mapname=tooLong;admit(prefix,0,0);
    printf("%d profiled admissions including real GAME owner\n",cases);
    return 0;
}
"""


def fixture():
    name = "game/g_main.c"
    raw = instrument.active(ROOT, name).read_text(encoding="utf-8")
    staged = instrument.boundaries(name, raw)
    assert "g_profileMapSeed" not in raw
    assert staged.count(instrument.REPLAY_SOURCE) == staged.count(instrument.REPLAY_INIT) == 1
    assert (staged.index(instrument.REPLAY_SOURCE) < staged.index('#include "g_cod1_rng_owner.inc"')
            < staged.index(instrument.REPLAY_INIT) < staged.index("srand( randomSeed );")
            < staged.index("G_Cod1RngOwnerBegin( restart );"))
    owner = instrument.active(ROOT, "game/g_cod1_rng_owner.inc").read_text(encoding="utf-8")
    end = owner.index("\n}", owner.index("void G_Cod1RngOwnerBegin(")) + 2
    return (HARNESS.replace("/* gate */", instrument.REPLAY_SOURCE)
            .replace("/* owner */", owner[:end]).replace("/* init */", instrument.REPLAY_INIT))


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--asan", action="store_true")
    args = parser.parse_args()
    with tempfile.TemporaryDirectory() as work:
        (Path(work) / "check.c").write_text(fixture(), encoding="utf-8")
        flags = ["/Zi", "/Od", "/fsanitize=address"] if args.asan else ["/O2"]
        subprocess.run(["cl", "/nologo", "/W3", *flags, "check.c"], cwd=work, check=True)
        subprocess.run([str(Path(work) / "check.exe")], cwd=work, check=True)


if __name__ == "__main__":
    main()
