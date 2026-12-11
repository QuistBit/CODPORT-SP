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


def extract(path,name):
    text=path.read_text(encoding="utf-8")
    a=text.index(name)
    return text[a:text.index("\n}\n",a)+3]


bodies=[
    (entity,"static void EntityError("),
    (entity,"int G_Cod1EntitySameAllocation("),
    (entity,"int G_Cod1EntityCapture("),
    (game/"g_spawn.c","qboolean G_Cod1MapEntities("),
    (registry,"static int ActorRefEqual("),
    (registry,"static inline int ActorOverlap("),
    (registry,"static int ActorArguments("),
    (registry,"static int ActorMapAvailable("),
    (registry,"static int ActorLeaseRecordsValid("),
    (registry,"static int ActorLeaseValid("),
    (actor,"static int ActorGrenadeSentient("),
    (actor,"static int ActorScriptReadReference("),
    (game/"g_cod1_native_grenade.inc","static int NativeGrenadeOverlap("),
    (game/"q_math.c","int VectorCompare("),
    (host/"g_cod1_actor_grenade_arc.h","static int C1AG_FiniteVector("),
    (forecast,"int G_Cod1NativeGrenadeStorageProtected("),
    (forecast,"static C1GrenadeForecastOwner *NativeGrenadeForecastOwner("),
    (forecast,"static void NativeGrenadeRegister("),
    (forecast,"static void NativeGrenadeRecordLauncher("),
    (forecast,"static C1GrenadeForecastOwner *NativeGrenadeObservationOwner("),
    (forecast,"int G_Cod1NativeGrenadeNotifyObservers("),
    (forecast,"int G_Cod1NativeGrenadeObservationSource("),
    (forecast,"int G_Cod1NativeGrenadeMarkObserved("),
    (forecast,"void G_Cod1NativeGrenadeBeforeFree("),
    (forecast,"void G_Cod1NativeGrenadeRetire("),
    (forecast,"static int NativeGrenadeCachedForecast("),
    (forecast,"int G_Cod1NativeGrenadeCachedForecast("),
    (actor,"static int ActorGrenadeObservationCurrent("),
    (actor,"static cod1ActorGrenadeResult_t ActorGrenadePositionDanger("),
    (actor,"static cod1ActorGrenadeResult_t ActorGrenadeObserve("),
    (actor,"int G_Cod1ActorGrenadeBroadcast("),
    (actor,"static int ActorGrenadeObserverCurrent("),
    (actor,"void G_Cod1ActorGrenadeForgetObservers("),
    (actor,"int G_Cod1ActorGrenadeClearObserved("),
    (actor,"int G_Cod1ActorGrenadeHasBounceObservers("),
    (host/"g_cod1_gsc_test.c","static int GscTestEnter( void )"),
    (host/"g_cod1_gsc_test.c","static void GscTestLeave( void )"),
    (host/"g_cod1_gsc_test.c","int G_Cod1GscActorGrenadeDanger("),
    (game/"g_utils.c","void G_FreeEntity( gentity_t *ed )"),
]
includes=definitions+"\n"+"\n".join(extract(p,n) for p,n in bodies)
(work/"actor_notice_bodies.inc").write_text(includes,encoding="utf-8",newline="\n")
