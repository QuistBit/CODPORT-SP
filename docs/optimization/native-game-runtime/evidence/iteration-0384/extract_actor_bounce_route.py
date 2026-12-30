"""Extract the production cursor, bounce, Actor, route and Session bridge bodies."""
from pathlib import Path
import re

work=Path(__file__).resolve().parent
game=work/"candidate-src/src/game"
host=game/"gsc_host"
registry=host/"g_cod1_actor_registry.inc"
entity=host/"g_cod1_entity_host.c"
entity_links=host/"g_cod1_entity_links.inc"
path_contents=host/"g_cod1_actor_path_contents.inc"
route=host/"g_cod1_actor_route.inc"
actor=host/"g_cod1_actor_grenade.inc"
gsc=host/"g_cod1_gsc_test.c"
main=game/"g_main.c"
missile=game/"g_missile.c"
forecast=game/"g_cod1_native_grenade_forecast.inc"
terminal=game/"g_cod1_native_grenade_terminal.inc"
step=game/"g_cod1_native_grenade_step.inc"

def read(path):
    return path.read_bytes().replace(b"\r\n",b"\n").decode("latin1")

def span(path,start,end):
    source=read(path)
    a=source.index(start)
    return source[a:source.index(end,a)]

def extract(path,name):
    text=read(path)
    a=text.index(name)
    start=text.index("{",a)
    depth=0
    for token in re.finditer(r'/\*.*?\*/|//[^\n]*|"(?:(?:\\.)|[^"\\])*"|[{}]',text[start:],re.S):
        if token[0]=="{":
            depth+=1
        elif token[0]=="}":
            depth-=1
            if depth==0:
                return text[a:start+token.end()]
    raise ValueError(name)

records=read(registry)
position=records.index("\nstatic cod1ActorCriticalState_t ActorStateQueueKernel")
a=records.index("typedef struct {\n    int32_t activation;",position)
b=records.index("\nstatic int32_t cod1ActorCounter",a)
definitions=records[:position]+"\n"+records[a:b]
definitions=re.sub(r'#include "\.\./\.\./qcommon/', '#include "../qcommon/',definitions)
definitions=re.sub(r'#include "\.\./(g_cod1_)',r'#include "\1',definitions)
definitions=definitions.replace('#include "cod1_training_run_entry.h"','#include "gsc_host/cod1_training_run_entry.h"')
parts=[definitions,span(entity_links,"typedef struct {GscEntityRef owner,parent;","static int EntityLinkPrivate"),
    span(main,"enum { G_FRAME_CLOSED,","void G_ShutdownGame( int restart );"),
    span(forecast,"typedef struct {\n    GscEntityRef ref,launcher,secondary;","int G_Cod1NativeGrenadeStorageProtected("),
    span(terminal,"typedef struct {","static int NativeGrenadeTerminalCurrent("),
    span(actor,"typedef struct {\n    cod1ActorLease_t actor, target;","static int ActorGrenadeSentient("),
]
base=[
    (entity,"uint64_t G_Cod1EntityMapEpoch("),
    (entity,"int G_Cod1EntitySameAllocation("),
    (entity,"int G_Cod1EntityCapture("),
    (game/"g_spawn.c","qboolean G_Cod1MapEntities("),
    (game/"q_math.c","int VectorCompare("),
    (registry,"static int ActorRefEqual("),
    (registry,"static inline int ActorOverlap("),
    (registry,"static int ActorMapAvailable("),
    (registry,"static int ActorLeaseRecordsValid("),
    (registry,"static int ActorLeaseValid("),
    (path_contents,"static int ActorPathOutputPrivate("),
    (path_contents,"int G_Cod1ActorPathRead("),
    (entity_links,"static int EntityLinkSame("),
    (entity_links,"static int EntityLinkOwner("),
    (game/"g_cod1_native_grenade.inc","static int NativeGrenadeOverlap("),
    (main,"static int G_OpenFrame(int levelTime) {"),
]
parts.extend(extract(p,n) for p,n in base)
parts.append(span(main,"struct cod1NativeGrenadeTurn {","#endif\n\nstatic void G_RunFrameEntity("))
def section(path,*names):
    parts.extend(extract(path,n) for n in names)
section(forecast,"static C1GrenadeForecastOwner *NativeGrenadeForecastOwner(","static int NativeGrenadeRefEqual(",
    "static C1GrenadeForecastOwner *NativeGrenadeBounceTurnOwner(","const GscEntityRef *G_Cod1NativeGrenadeBounceCurrent(",
    "int G_Cod1NativeGrenadeBounceSecondary(","int G_Cod1NativeGrenadeBounceClaim(",
    "void G_Cod1NativeGrenadeForgetSecondary(","static int NativeGrenadeRegistered(",
    "int G_Cod1NativeGrenadeFrameRef(","static void NativeGrenadeRegister(","static void NativeGrenadeRecordLauncher(",
    "static C1GrenadeForecastOwner *NativeGrenadeObservationOwner(","int G_Cod1NativeGrenadeNotifyObservers(",
    "static int NativeGrenadeLauncherMatches(","int G_Cod1NativeGrenadeReadRetaskSource(")
section(actor,"static int ActorGrenadeSentient(","static int ActorGrenadeTargetPoint(",
    "static int ActorGrenadeBegin(","static int ActorGrenadeCurrentLocal(","static int ActorGrenadeCurrent(",
    "static int ActorGrenadeWorldTeam(",
    "static void ActorGrenadeEnd(","static int ActorGrenadeObserverLease(")
parts.append(span(actor,"typedef struct {\n    cod1ActorGrenadeCall_t actor;","static int ActorGrenadeObservationCurrent("))
parts.append(read(route).replace('#include "../g_cod1_navigation_route.h"','#include "g_cod1_navigation_route.h"'))
section(gsc,"static int GscTestEnter( void ) {","static void GscTestLeave( void ) {")
parts.append(span(gsc,"typedef struct {\n    GscSession *session;\n    uint64_t id;\n    const cod1NativeGrenadeBounceTurn_t *turn;",
    "int G_Cod1GscTestEntityTouchEvent("))
parts.append(read(actor)[read(actor).index("/* With the actual secondary assignment"):])
section(terminal,"static int NativeGrenadeTerminalCurrent(","static int NativeGrenadeLauncherCurrent(")
parts.extend(["static int NativeGrenadeBounce(const GscEntityRef*,const cod1LocationTraceResult_t*,const GscEntityRef*,cod1NativeGrenadeBounce_t*);",
             "static int NativeGrenadeTerminalMaterial(const trace_t*);",
             "static int NativeGrenadeStep(const cod1NativeGrenadeTurn_t*,cod1GrenadeTerminal_t*);"])
section(step,"static int NativeGrenadeStepBounce(","int G_Cod1NativeGrenadeFlightStep(")
section(missile,"void G_RunMissile( gentity_t *ent ) {")
section(main,"static void G_RunFrameEntity(","static int G_RunFrameSliceImpl(")
(work/"actor_bounce_route_bodies.inc").write_text("\n\n".join(parts)+"\n",encoding="utf-8",newline="\n")
