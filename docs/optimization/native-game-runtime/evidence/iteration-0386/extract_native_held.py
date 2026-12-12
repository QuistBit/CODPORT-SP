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
model_methods=host/"g_cod1_actor_model_methods.inc"
registrations=host/"g_cod1_actor_registered_attachments.inc"
model_apply=host/"g_cod1_actor_model_apply.inc"
model_registry=host/"g_cod1_actor_model_registry.inc"
dobj=host/"g_cod1_actor_dobj.inc"
parts=[definitions,
    span(forecast,"typedef struct {\n    GscEntityRef ref,launcher,secondary;","int G_Cod1NativeGrenadeStorageProtected("),
    span(terminal,"typedef struct {","static int NativeGrenadeTerminalCurrent("),
    span(actor,"typedef struct {\n    cod1ActorLease_t actor, target;","static int ActorGrenadeSentient("),
]
def section(path,*names):
    parts.extend(extract(path,n) for n in names)
section(entity,"uint64_t G_Cod1EntityMapEpoch(","int G_Cod1EntitySameAllocation(","int G_Cod1EntityCapture(")
section(game/"g_spawn.c","qboolean G_Cod1MapEntities(")
section(game/"q_math.c","int VectorCompare(")
section(registry,"static int ActorRefEqual(","static inline int ActorOverlap(","static int ActorMapAvailable(",
    "static int ActorLeaseRecordsValid(","static int ActorLeaseValid(")
section(game/"g_cod1_native_grenade.inc","static int NativeGrenadeOverlap(")
section(forecast,"static C1GrenadeForecastOwner *NativeGrenadeForecastOwner(","static int NativeGrenadeRefEqual(",
    "static void NativeGrenadeRegister(","static void NativeGrenadeRecordLauncher(","static void NativeGrenadeRememberWeapon(",
    "static int NativeGrenadeLauncherMatches(")
section(game/"g_cod1_native_grenade_ray.inc","static int NativeGrenadeVector(")
section(terminal,"static int NativeGrenadeLauncherCurrent(")
parts.append(read(game/"g_cod1_native_grenade_held.inc"))
section(dobj,"static int ActorTopologyStageValid(","static int ActorModelTopologyStageValid(")
section(model_registry,"static int ActorModelBeginOwned(","static void ActorModelEnd(")
section(model_methods,"static int ActorMethodCurrent(","static int ActorMethodLookup(","static void ActorMethodRemove(")
section(registrations,"static int ActorRegisteredEditOwned(","static int ActorRegisteredEdit(")
section(model_apply,"static void ActorApplyPath(")
section(actor,"static int ActorGrenadeSentient(")
parts.append(span(actor,"/* The native DObj operator distinguishes absent/capacity","static int ActorGrenadeTargetPoint("))
section(actor,"static int ActorGrenadeTargetPoint(","static int ActorGrenadeBegin(","static int ActorGrenadeCurrentLocal(",
    "static int ActorGrenadeCurrent(","static int ActorGrenadeWeapon(","static int ActorGrenadeRadius(",
    "static int ActorGrenadeSafety(","static int ActorGrenadeWorldTeam(","static cod1ActorGrenadeResult_t ActorGrenadeCalculate(",
    "static void ActorGrenadeEnd(","static cod1ActorGrenadeResult_t ActorGrenadeThrowOwned(",
    "static int ActorGrenadeOutput(", "static cod1ActorGrenadeResult_t ActorGrenadeCheck(",
    "static cod1ActorArcMode_t ActorGrenadeMode(", "const char *G_Cod1ActorGrenadeInvoke(",
    "cod1ActorGrenadeResult_t G_Cod1ActorGrenadeThrowNew(","cod1ActorGrenadeResult_t G_Cod1ActorGrenadeThrow(")
(work/"native_held_bodies.inc").write_text("\n\n".join(parts)+"\n",encoding="utf-8",newline="\n")
