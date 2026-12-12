from pathlib import Path
w=Path(__file__).resolve().parent
game=w/"candidate-src/src/game"
host=game/"gsc_host"
source=(Path.cwd()/"docs/optimization/native-game-runtime/evidence/iteration-0386/extract_native_held.py").read_text(encoding="utf-8")
helper=source[source.index("def read("):source.index("\nrecords=read(")]
import re
scope={'re':re}
exec(helper,scope)
extract,span,read=(scope[k] for k in ("extract","span","read"))
registry=host/"g_cod1_actor_registry.inc"
entity=host/"g_cod1_entity_host.c"
records=read(registry)
position=records.index("\nstatic cod1ActorCriticalState_t ActorStateQueueKernel")
a=records.index("typedef struct {\n    int32_t activation;",position)
b=records.index("\nstatic int32_t cod1ActorCounter",a)
definitions=records[:position]+"\n"+records[a:b]
import re
definitions=re.sub(r'#include "\.\./\.\./qcommon/', '#include "../qcommon/',definitions)
definitions=re.sub(r'#include "\.\./(g_cod1_)',r'#include "\1',definitions)
definitions=definitions.replace('#include "cod1_training_run_entry.h"','#include "gsc_host/cod1_training_run_entry.h"')
parts=[definitions]
for path,names in (
    (entity,("uint64_t G_Cod1EntityMapEpoch(","int G_Cod1EntitySameAllocation(","int G_Cod1EntityCapture(")),
    (game/"g_spawn.c",("qboolean G_Cod1MapEntities(",)),
    (registry,("static int ActorRefEqual(","static int ActorMapAvailable(",
               "static int ActorLeaseRecordsValid(","static int ActorLeaseValid(")),
    (host/"g_cod1_actor_goal.inc",("static int ActorGoalLease(",)),
    (game/"g_utils.c",("void G_SetOrigin(","void G_SetAngle(")),
    (game/"q_math.c",("int VectorCompare(","void AngleVectors(")),
):
    parts.extend(extract(path,n) for n in names)
(w/"actor_teleport_bodies.inc").write_text("\n\n".join(parts)+"\n",encoding="utf-8",newline="\n")
