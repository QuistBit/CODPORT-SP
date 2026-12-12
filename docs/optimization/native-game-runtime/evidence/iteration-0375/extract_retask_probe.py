from pathlib import Path
import re

work=Path(__file__).resolve().parent
game=work/"candidate-src/src/game"
host=game/"gsc_host"
registry=host/"g_cod1_actor_registry.inc"
entity=host/"g_cod1_entity_host.c"
actor=host/"g_cod1_actor_grenade.inc"
forecast=game/"g_cod1_native_grenade_forecast.inc"
records=registry.read_text(encoding="utf-8")
definitions=records[:records.index("\nstatic cod1ActorCriticalState_t ActorStateQueueKernel")]
a=records.index("typedef struct {\n    int32_t activation;",records.index("\nstatic cod1ActorCriticalState_t ActorStateQueueKernel"))
b=records.index("\nstatic int32_t cod1ActorCounter",a)
definitions+="\n"+records[a:b]
definitions=re.sub(r'#include "\.\./\.\./qcommon/', '#include "../qcommon/',definitions)
definitions=re.sub(r'#include "\.\./(g_cod1_)',r'#include "\1',definitions)
definitions=definitions.replace('#include "cod1_training_run_entry.h"','#include "gsc_host/cod1_training_run_entry.h"')
native=forecast.read_text(encoding="utf-8")
a=native.index("typedef struct {\n    GscEntityRef ref,launcher;")
b=native.index("\nint G_Cod1NativeGrenadeStorageProtected",a)
definitions+="\n"+native[a:b]
act=actor.read_text(encoding="utf-8")
a=act.index("typedef struct {\n    cod1ActorLease_t actor, target;")
b=act.index("\nstatic int ActorGrenadeSentient",a)
definitions+="\n"+act[a:b]
a=act.index("typedef struct {\n    cod1ActorGrenadeCall_t actor;")
b=act.index("\nstatic int ActorGrenadeRetaskCurrent",a)
definitions+="\n"+act[a:b]


def extract(path,name):
    text=path.read_text(encoding="utf-8")
    a=text.index(name)
    return text[a:text.index("\n}\n",a)+3]


bodies=[
    (entity,"uint64_t G_Cod1EntityMapEpoch("),
    (entity,"int G_Cod1EntitySameAllocation("),
    (entity,"int G_Cod1EntityCapture("),
    (game/"g_spawn.c","qboolean G_Cod1MapEntities("),
    (registry,"static int ActorRefEqual("),
    (registry,"static inline int ActorOverlap("),
    (registry,"static int ActorMapAvailable("),
    (registry,"static int ActorLeaseRecordsValid("),
    (registry,"static int ActorLeaseValid("),
    (game/"g_cod1_native_grenade.inc","static int NativeGrenadeOverlap("),
    (game/"q_math.c","int VectorCompare("),
    (forecast,"static C1GrenadeForecastOwner *NativeGrenadeForecastOwner("),
    (forecast,"static void NativeGrenadeRegister("),
    (forecast,"static void NativeGrenadeRecordLauncher("),
    (forecast,"static int NativeGrenadeLauncherMatches("),
    (forecast,"static int NativeGrenadeCachedForecast("),
    (forecast,"int G_Cod1NativeGrenadeReadRetaskSource("),
    (forecast,"int G_Cod1NativeGrenadeCachedForecast("),
    (actor,"static int ActorGrenadeSentient("),
    (actor,"static int ActorGrenadeTargetPoint("),
    (actor,"static int ActorGrenadeBegin("),
    (actor,"static int ActorGrenadeCurrent("),
    (actor,"static int ActorGrenadeWorldTeam("),
    (actor,"static void ActorGrenadeEnd("),
    (actor,"static int ActorGrenadeRetaskCurrent("),
    (actor,"static int ActorGrenadeRetaskPoints("),
    (actor,"cod1ActorGrenadeResult_t G_Cod1ActorGrenadePlanRetask("),
]
includes=definitions+"\n"+"\n".join(extract(p,n) for p,n in bodies)
(work/"actor_retask_bodies.inc").write_text(includes,encoding="utf-8",newline="\n")
