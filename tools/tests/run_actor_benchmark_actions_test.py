"""Verify GAME benchmark witnesses with the native records and actual sample function."""
import argparse
from pathlib import Path
import posixpath
import re
import subprocess
import tempfile
import sys


ROOT = Path(__file__).resolve().parents[2]
MAIN = "game/g_main.c"
HOST = "game/gsc_host/g_cod1_entity_host.c"
A = "game/gsc_host/g_cod1_actor_"
SHOOT = A + "shoot.inc"
COMBAT = A + "map_combat.inc"


def active(name):
    overlay = ROOT / "tools/source-revisions/campaign/src" / name
    return overlay if overlay.is_file() else ROOT / "src" / name


def read(name):
    return active(name).read_text(encoding="utf-8")


def stage(folder):
    todo = [HOST]
    seen = set()
    while todo:
        name = todo.pop()
        if name in seen:
            continue
        seen.add(name)
        data = active(name).read_bytes()
        destination = folder / "src" / name
        destination.parent.mkdir(parents=True, exist_ok=True)
        destination.write_bytes(data)
        for rel in re.findall(r'(?m)^\s*#\s*include\s*"([^"]+)"', data.decode("latin1")):
            child = posixpath.normpath(posixpath.join(posixpath.dirname(name), rel.replace("\\", "/")))
            if child.startswith(("..", "/")) or ":" in child:
                continue
            if active(child).is_file():
                todo.append(child)
            elif active("game/" + rel).is_file():
                todo.append("game/" + rel)


def body(text, header):
    i = text.index(header)
    return text[i:text.index("\n}", i) + 2]


def parts(source):
    """Compile the real records, identity checks and sampling code.

    Only export committed event sites to the test driver. Separate GAME
    tests exercise the production cover controller and bullet pipeline.
    """
    host = source[HOST]
    registry = read(A + "registry.inc")
    reset = "G_Cod1ActorBenchmarkReset(g_actorBenchmarkActive);"
    assert source[MAIN].count(reset) == 1
    assert (source[MAIN].index("g_actorBenchmarkActive = qtrue;") <
            source[MAIN].index(reset) < source[MAIN].index("srand( randomSeed );"))

    def hooks(name):
        return re.findall(r"#ifdef C1_ACTOR_BENCH_EVENTS\n(.*?)\n#endif", source[name], re.S)

    fire, event = hooks(SHOOT)
    shoot = source[SHOOT]
    assert (shoot.index("ActorBulletContactCommit(&contact,") < shoot.index(fire) <
            shoot.index("trap_LinkEntity(shotEvent);") < shoot.index(event))
    claim, arrival, hold = hooks(COMBAT)
    combat = source[COMBAT]
    assert (combat.index("!ActorClaimChange(c->owner,c->now,n)") < combat.index(claim) <
            combat.index("static int ActorMapCoverArrive("))
    assert (combat.index("ActorMapCombatTimer(&a->scriptedController,now,101);") <
            combat.index(arrival) < combat.index("static int ActorMapCoverHold("))
    assert combat.index("a->mapPath.source=source;a->mapPath.kind=1;") < combat.index(hold)
    lines = [
        host[:host.index('#include "g_cod1_damage_table.inc"')],
        '#include "../cod1_gsc/stance-profile.h"',
        registry[:registry.index("static int ActorSpatialUnlinkLease(")],
        body(registry, "static int ActorRefEqual("),
        body(host, "int G_Cod1EntitySameAllocation("),
        '#include "../bg_cod1_path_follow.h"',
        host[host.index("/* The benchmark observes"):host.index('#include "../g_cod1_actor_read_phase.h"')],
        host[host.index("static void C1AB_First"):host.index("\n}", host.index("void G_Cod1ActorBenchmarkSample(")) + 2],
        "#endif",
        "static void fire(void){", fire, "}",
        "static void emit(gentity_t *shotEvent,const GscEntityRef*events){", event, "}",
    ]
    for name, fragment in (("claim", claim), ("arrival", arrival), ("hold", hold)):
        lines += ["static void " + name + "(const cod1ActorRecord_t*a,const C1AC14Node*n){", fragment, "}"]
    return "\n".join(lines) + "\n" + CASE


CASE = r'''
#include <assert.h>
#include <stdarg.h>
level_locals_t level;
gentity_t g_entities[MAX_GENTITIES];
static gclient_t client;
vmCvar_t g_syncronousClients;
static const char *trace_request;
static int requests;
void trap_Cvar_VariableStringBuffer(const char *name,char *out,int n){
 assert(!strcmp(name,"ab_trace")&&n>1);
 ++requests;
 snprintf(out,n,"%s",trace_request?trace_request:"");
}
static int lines;
static char action[1024];
void QDECL G_Printf(const char*fmt,...){
 if(trace_request){
    char row[1024];va_list ap;int count;
    va_start(ap,fmt);count=vsnprintf(row,sizeof(row),fmt,ap);va_end(ap);
    assert(count>=0&&count<(int)sizeof(row));fputs(row,stdout);
 }
 if(strstr(fmt,"[ActorBench] actions")){
    va_list ap;va_start(ap,fmt);++lines;
    vsnprintf(action,sizeof(action),fmt,ap);va_end(ap);
 }
}
static cod1ActorRecord_t *const a=cod1Actors;
static cod1SentientRecord_t *const s=cod1Sentients,*const t=cod1Sentients+1;
static gentity_t *const e=g_entities+1;
static cod1ActorRecord_t prior;
static cod1SentientRecord_t sprior,tprior;
static gentity_t eprior;
static C1AC14Node node;
static GscEntityRef ref(unsigned i){
 GscEntityRef r={0};r.slot=i;r.epoch=cod1EntityEpoch;r.generation=cod1EntityGeneration[i];return r;
}
static void setup(void){
 level.num_entities=3;cod1EntityEpoch=13;cod1EntityActive=1;
 for(unsigned i=0;i<3;i++){
    cod1EntityGeneration[i]=47;g_entities[i].inuse=1;g_entities[i].s.number=i;
 }
 g_entities[0].client=&client;
 cod1ActorByEntity[1]=1;cod1SentientByEntity[1]=1;cod1SentientByEntity[0]=2;
 a->serial=s->serial=9001;a->owner=s->owner=ref(1);a->alive=a->nativeDataInitialized=a->spatial.linked=1;
 a->goalGraphReceipt=s->claimGraph=t->chainGraph=s->chainGraph=a->pathGraphReceipt=64;
 s->rawGoal.entityGoal=t->owner=ref(0);t->node0044=121;t->kind=COD1_ACTOR_LEASE_PLAYER;
 t->serial=s->followSerial=10023;s->followPending=1;
 a->goal.assignment=a->mapPath.goal=79;a->mapPath.frame=5;e->s.cod1TurretActorVersion=1;e->r.linked=1;
}
static void present(unsigned n){
 node.index=n;s->rawGoal.node0040=n+1;
}
static void keep(unsigned n){
 present(n);claim(a,&node);arrival(a,&node);hold(a,&node);
}
static void step(int tick,int x,int last){
 level.time=s->followTime=e->s.cod1TurretActorTick=tick;
 e->r.currentOrigin[0]=x;
 memcpy(&prior,a,sizeof(prior));memcpy(&sprior,s,sizeof(sprior));memcpy(&tprior,t,sizeof(tprior));memcpy(&eprior,e,sizeof(eprior));
 G_Cod1ActorBenchmarkSample(tick-1000,last);
 assert(!memcmp(&prior,a,sizeof(prior))&&!memcmp(&sprior,s,sizeof(sprior))&&!memcmp(&tprior,t,sizeof(tprior))&&!memcmp(&eprior,e,sizeof(eprior)));
}
static int trace_case(const char*request,int variant){
 setup();G_Cod1ActorBenchmarkReset(1);trace_request=request;
 puts("[ActorBench] begin time=1000 seed=2003");
 for(int n=0;n<=40;n++){
    int ms=50*n;
    uint32_t bank[98]={0};
    gclient_t old;
    e->s.cod1TurretActorVersion=n==2?0:29;
    bank[0]=0x3f800000u;bank[97]=0x80000000u;
    if(n==3)for(int j=0;j<98;j++)bank[j]=0x3e000000u+j;
    client.ps.commandTime=ms+1000+(variant==1&&n==21);
    client.pers.cmd.wbuttons=(variant==1&&n==22)?64:0;
    client.ps.origin[0]=variant==1&&n==23?5:0;
    if(n==24&&variant==2)bank[59]^=1;
    if(n==24&&variant==3)bank[97]=0;
    if(n==24&&variant==4)e->r.currentAngles[2]=30;
    if(n==24&&variant==5)e->health=11;
    memcpy(e->s.cod1TurretActorGenericCurrent,bank,sizeof(bank));
    memcpy(&old,&client,sizeof(old));
    step(1000+ms,(variant==1&&n==24)?3:0,n==40);
    assert(!memcmp(&old,&client,sizeof(old)));
 }
 assert(requests==1);return 0;
}
int main(int argc,char **argv){
 if(argc==3)return trace_case(argv[1],atoi(argv[2]));
 int16_t one=1;float target=20;
 unsigned char *p=(unsigned char*)a->defaults.pathWords;
 gentity_t *event=g_entities+2;
 GscEntityRef ev;
 setup();ev=ref(2);
 G_Cod1ActorBenchmarkReset(0);
 keep(2);fire();step(1000,0,1);assert(!c1ab.claims&&!c1ab.shots&&!lines);
 G_Cod1ActorBenchmarkReset(1);
 fire();event->s.eType=ET_EVENTS+EV_FIRE_WEAPON;emit(event,&ev);assert(!c1ab.fireEvents);
 event->r.linked=1;event->s.eType++;emit(event,&ev);assert(!c1ab.fireEvents);
 event->s.eType--;ev.generation++;emit(event,&ev);assert(!c1ab.fireEvents);ev.generation--;emit(event,&ev);
 fire();assert(c1ab.fireEvents==1&&c1ab.shots==2);
 present(2);arrival(a,&node);hold(a,&node);assert(!c1ab.arrivals&&!c1ab.holds);
 claim(a,&node);hold(a,&node);assert(c1ab.claims==1&&!c1ab.holds);
 arrival(a,&node);hold(a,&node);keep(2);assert(c1ab.arrivals==1&&c1ab.holds==1&&!c1ab.switches);
 present(7);claim(a,&node);arrival(a,&node);assert(c1ab.arrivals==2&&!c1ab.switches);
 hold(a,&node);keep(7);assert(c1ab.holds==2&&c1ab.switches==1);
 s->rawGoal.node0040=0;
 t->serial++;step(1000,0,0);assert(!c1ab.bound);t->serial--;
 cod1EntityGeneration[0]++;step(1050,0,0);assert(!c1ab.bound);cod1EntityGeneration[0]--;
 cod1EntityGeneration[1]++;step(1100,0,0);assert(!c1ab.bound);cod1EntityGeneration[1]--;
 e->r.linked=0;step(1150,0,0);assert(!c1ab.bound);e->r.linked=1;
 a->alive=0;step(1200,0,0);assert(!c1ab.bound);a->alive=1;
 step(1250,0,0);assert(c1ab.bound==1&&c1ab.pending==1&&!c1ab.goals);
 s->followPending=0;s->rawGoal.node004c=23;
 a->goal.position[0]=s->rawGoal.position[0]=target;memcpy(p+0x380,&one,2);
 step(1300,0,0);assert(c1ab.goals==1&&!c1ab.routes);
 memcpy(p+0x38c,&target,4);step(1300,0,0);assert(!c1ab.routes);
 memcpy(p+0x382,&one,2);step(1350,0,0);assert(c1ab.routes==1&&!c1ab.moved);
 a->rawGoalCell078f=1;step(1400,-5,0);assert(!c1ab.arrived&&!c1ab.moved);
 step(1500,1,0);assert(!c1ab.arrived&&!c1ab.moved);
 a->rawGoalCell078f=0;step(1550,9,0);assert(c1ab.moved==1&&!c1ab.arrived);
 a->rawGoalCell078f=1;step(1600,20,0);assert(c1ab.arrived==1);
 s->rawGoal.node004c++;step(1650,20,1);assert(c1ab.changes==1);
 assert(lines==1&&!c1ab.active);
 assert(!strcmp(action,"[ActorBench] actions shots=2 fireevents=1 cover_claim=2 cover_arrive=2 cover_hold=2 cover_switch=1 follow_bound=1 follow_pending=1 follow_goal=1 follow_route=1 follow_moved=1 follow_arrive=1 follow_switch=1\n"));
 fire();keep(9);step(1700,20,1);assert(lines==1&&c1ab.shots==2&&c1ab.switches==1);
 G_Cod1ActorBenchmarkReset(1);
 keep(2);a->serial=s->serial=9002;keep(4);assert(!c1ab.switches&&c1ab.holds==2);
 a->goalGraphReceipt=s->claimGraph=70;keep(9);assert(!c1ab.switches&&c1ab.holds==3);
 a->owner.generation=s->owner.generation=++cod1EntityGeneration[1];keep(10);assert(!c1ab.switches&&c1ab.holds==4);
 G_Cod1ActorBenchmarkReset(0);assert(!c1ab.holds&&!c1ab.active);
 G_Cod1ActorBenchmarkReset(1);assert(!c1ab.bound&&!c1ab.shots&&!c1ab.switches);
 puts(action);puts("PASS actions, resets, generations, read-only, real GAME data types");
}
'''


def test_trace(path):
    sys.path.insert(0, str(ROOT / "tools/actor_benchmark"))
    from first_delta import difference, verify

    def capture(window, variant=0):
        raw = subprocess.check_output([path / "case.exe", window, str(variant)], cwd=path)
        return raw.decode("ascii").replace("\r\n", "\n")

    baseline = capture("0")
    assert "[ABTrace]" not in baseline
    for invalid in ("25-100", "100-50", "0-2050", "0-50x", "600000-600050", "0-"+"9"*60):
        assert "[ABTrace] invalid" in capture(invalid)
    full = capture("0-2000")
    assert [s for s in full.splitlines() if not s.startswith("[ABTrace]")] == baseline.splitlines()
    base = verify(full)
    assert len(base["ticks"]) == 41 and len(verify(capture("50-50"))["ticks"]) == 1
    assert not base["ticks"][100][0][0][2]
    assert all(base["ticks"][150][0][0][2])
    assert base["ticks"][200][0][0][2][97] == 0x80000000
    control = capture("1050-2000")
    t = verify(control)
    assert not difference(t, t)
    for i, label in enumerate(("origin.x", "weight[59]", "phase[37]", "angles.z", "health"), 1):
        diff = difference(t, verify(capture("1050-2000", i)))
        assert "elapsed=1200 GAME=2200" in diff["actor"] and label in diff["actor"]
        if i == 1:
            assert all(diff[key].startswith(f"elapsed={ms} ") for key, ms in
                       (("timing",1050), ("input",1100), ("player",1150)))
    for bad in (control.replace("[ABTrace] a 1050", "[ABTrace] a 1100", 1),
                control.replace("80000000", "00000000", 1),
                control.replace("[ABTrace] s 1050 2050 1 ", "[ABTrace] s 1050 2050 2 ", 1),
                "\n".join(s for s in control.splitlines() if not s.startswith("[ABTrace] s 2000"))):
        try:
            verify(bad)
        except ValueError:
            continue
        raise AssertionError("altered trace passed")
    print("PASS bounded trace, unchanged samples, sparse + dense wire and first differing tick")


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--asan", action="store_true")
    args = parser.parse_args()
    sources = {key: read(key) for key in (MAIN, HOST, SHOOT, COMBAT)}
    with tempfile.TemporaryDirectory() as work:
        path = Path(work)
        stage(path)
        (path / "case.c").write_text(parts(sources), encoding="utf-8")
        flags = ["/Od", "/Zi", "/fsanitize=address"] if args.asan else ["/O2"]
        subprocess.run(["cl", "/nologo", "/std:c11", "/TC", "/MT", "/W1", "/Gy", "/Gw", "/GS",
                        "/fp:precise", "/DWIN32", "/D_WINDOWS", "/D_CRT_SECURE_NO_WARNINGS", "/DGAMEDLL",
                        "/DCOD1_GSC_TEST_WIP=1", "/DCOD1_GSC_R216_GAMEPLAY_WIP=1",
                        "/Isrc/game", "/Isrc/game/gsc_host", *flags, "case.c", "/link",
                        "/incremental:no", "/OPT:REF", "/stack:8388608"], cwd=path, check=True)
        subprocess.run([path / "case.exe"], cwd=path, check=True)
        test_trace(path)


if __name__ == "__main__":
    main()
