"""Verify the benchmark user-command source independently of the real map runs."""
import argparse
from pathlib import Path
import subprocess
import tempfile

GAME = Path(__file__).resolve().parents[2] / "tools/source-revisions/campaign/src/game"

CHECK = r"""
#include <assert.h>
#include <stdio.h>
#include <string.h>
#include <stdarg.h>
#include "bg_cod1_stance.h"
typedef struct {
    int serverTime,buttons,wbuttons,weapon,angles[3],cld;
    signed char forwardmove,rightmove,upmove;
} usercmd_t;
typedef struct {struct {usercmd_t cmd;} pers;struct {float origin[3];int weapon;} ps;} gclient_t;
typedef struct {gclient_t *client;} gentity_t;
static struct {int time;} level;
static int g_actorBenchmarkStart,batch,stop,sync,block,calls,logged,fixed,neutral;
static int trap_Cvar_VariableIntegerValue(const char *k){
    if(!strcmp(k,"ab_batch"))return batch;
    if(!strcmp(k,"ab_exit"))return stop;
    if(!strcmp(k,"ab_fixed"))return fixed;
    assert(!strcmp(k,"g_syncronousClients"));
    return sync;
}
#define GT_SINGLE_PLAYER 2
static struct { int integer; } type = {GT_SINGLE_PLAYER}, *sv_gametype = &type;
static int loading;
static const char *clockValue;
static int Cvar_VariableIntegerValue(const char *k){
    return !strcmp(k,"savegame_loading")?loading:trap_Cvar_VariableIntegerValue(k);
}
static const char *Cvar_VariableString(const char *k){
    assert(!strcmp(k,"ab_clockOffset"));
    return clockValue;
}
/* CLOCK */
static void clockTests(void){
    const char *bad[]={NULL,"","-50","50 ","+50"," 50","1","3600050","00000050","4294967346","0x32"};
    unsigned i;
    const char *m="actor_benchmark";
    batch=stop=1;
    for(i=0;i<sizeof(bad)/sizeof(*bad);i++){
        clockValue=bad[i];assert(!SV_ActorBenchmarkClock(m,0));
    }
    clockValue="3600000";assert(SV_ActorBenchmarkClock(m,0)==3600000);
    clockValue="117300";assert(SV_ActorBenchmarkClock(m,0)==117300);
    assert(!SV_ActorBenchmarkClock(m,50)&&!SV_ActorBenchmarkClock(m,-1));
    assert(!SV_ActorBenchmarkClock("pathfinder",0)&&!SV_ActorBenchmarkClock(NULL,0));
    for(i=0;i<16;i++){
        batch=i&1;stop=(i>>1)&1;loading=(i>>2)&1;type.integer=(i&8)?GT_SINGLE_PLAYER:0;
        assert(SV_ActorBenchmarkClock(m,0)==(i==11?117300:0));
    }
    loading=0;sv_gametype=NULL;assert(!SV_ActorBenchmarkClock(m,0));
}
static void G_Printf(const char *fmt,...){
    assert(strstr(fmt,"[ActorBench] leader "));
    ++logged;
}
/* Only a command consumer for the unit test. The real map additionally
 * has to prove movement using ps.origin and the acquired follower path. */
static void G_RunClient(gentity_t *e){
    usercmd_t *c=&e->client->pers.cmd;
    int tick=++calls;
    assert(c->weapon==5&&!c->rightmove&&!c->upmove&&!c->buttons&&c->wbuttons==WBUTTON_COD1_STANCE);
    assert(c->forwardmove==((neutral||tick<=30||tick>120)?0:tick<=60||tick>90?127:-127));
    if(!block)e->client->ps.origin[0]+=(float)c->forwardmove;
    if(neutral&&tick==28)e->client->ps.origin[0]+=3.5f;
}
#include "g_cod1_actor_benchmark_input.inc"
static unsigned play(int blocked,int epoch){
    gclient_t cl={0};
    gentity_t e={&cl};
    int i;
    calls=logged=0;block=blocked;g_actorBenchmarkStart=epoch;
    cl.ps.weapon=5;
    ActorBenchmarkLeaderInit("follow");
    for(i=1;i<=140;i++){
        memset(&cl.pers.cmd,0x6a,sizeof(cl.pers.cmd));
        level.time=epoch+i*50;
        ActorBenchmarkRunLeader(&e);
    }
    assert(calls==140&&abLeader.steps==140&&abLeader.inputs==90);
    assert(abLeader.moved==(block?0:90)&&abLeader.turns==(block?0:2));
    ActorBenchmarkLeaderReport();
    assert(logged==1);
    return abLeader.hash;
}
int main(void){
    int i,j;
    clockTests();
    for(i=0;i<8;i++){
        batch=i&1;stop=(i>>1)&1;sync=(i>>2)&1;
        for(j=0;j<3;j++){
            ActorBenchmarkLeaderInit(j==0?NULL:j==1?"move":"follow");
            assert(abLeader.enabled==(i==7&&j==2));
        }
    }
    {
        unsigned normal=play(0,1050);
        unsigned repeated=play(0,201050);
        unsigned blocked=play(1,1050);
        assert(normal==repeated&&normal!=blocked);
    }
    ActorBenchmarkLeaderInit("standing");
    assert(!abLeader.enabled&&!abLeader.steps&&!abLeader.hash);
    fixed=1;
    for(i=0;i<8;i++){
        batch=i&1;stop=(i>>1)&1;sync=(i>>2)&1;
        for(j=0;j<4;j++){
            ActorBenchmarkLeaderInit(j==0?NULL:j==1?"":j==2?"combat":"follow");
            assert(abLeader.enabled==(i==7&&j>=2));
            assert(abLeader.follow==(i==7&&j==3));
        }
    }
    {
        gclient_t cl={0};gentity_t e={&cl};
        cl.ps.weapon=5;calls=logged=block=0;neutral=1;
        ActorBenchmarkLeaderInit("combat");
        for(i=1;i<=240;i++){
            memset(&cl.pers.cmd,0x6a,sizeof(cl.pers.cmd));
            level.time=g_actorBenchmarkStart+i*50;ActorBenchmarkRunLeader(&e);
        }
        assert(calls==240&&abLeader.steps==240&&!abLeader.inputs&&abLeader.moved==1);
        assert(cl.ps.origin[0]==3.5f&&!abLeader.turns);
        ActorBenchmarkLeaderReport();assert(logged==1);
        fixed=2;calls=logged=0;g_actorBenchmarkStart=118350;cl.ps.origin[0]=0;
        ActorBenchmarkLeaderInit("follow");
        assert(abLeader.enabled&&!abLeader.follow);
        for(i=1;i<=640;i++){
            memset(&cl.pers.cmd,0x6a,sizeof(cl.pers.cmd));
            level.time=g_actorBenchmarkStart+i*50;ActorBenchmarkRunLeader(&e);
        }
        assert(calls==640&&abLeader.steps==640&&!abLeader.inputs&&abLeader.moved==1);
        assert(abLeader.hash&&cl.ps.origin[0]==3.5f&&!abLeader.turns);
        ActorBenchmarkLeaderReport();assert(logged==1);
        fixed=0;ActorBenchmarkLeaderInit("combat");assert(!abLeader.enabled&&!abLeader.hash);
    }
    puts("PASS clock guards, 56 playback admission cases and 1300 movement, obstruction and neutral commands");
    return 0;
}
"""


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--asan", action="store_true")
    args = parser.parse_args()
    flags = ["/Od", "/Zi", "/fsanitize=address"] if args.asan else ["/O2"]
    with tempfile.TemporaryDirectory() as temp:
        path = Path(temp)
        server = (GAME.parents[4] / "src/server/sv_init.c").read_text(encoding="utf-8")
        start = server.index("static int SV_ActorBenchmarkClock(")
        func = server[start:server.index("\n}", start)+2]
        (path / "play.c").write_text(CHECK.replace("/* CLOCK */", func), encoding="utf-8")
        subprocess.run(["cl", "/nologo", "/std:c11", "/MT", "/W3", "/fp:strict",
                        "/I" + str(GAME), "/I" + str(GAME.parents[4]/"src/game"), *flags, "play.c", "/link", "/incremental:no"],
                       cwd=path, check=True)
        subprocess.run([path / "play.exe"], cwd=path, check=True)


if __name__ == "__main__":
    main()
