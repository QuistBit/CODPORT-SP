from pathlib import Path
import re
import sys

repo = Path.cwd()
stage = Path(__file__).resolve().parent
game = stage / "candidate-src/src/game"
gsc = game / "cod1_gsc"
session = (gsc / "gsc_session.c").read_text(encoding="utf-8")
signature = re.search(r"^GscSession\s*\*gsc_session_create_with_dynamic_randomfloat\((.*?)\)\s*\{",session,re.M|re.S)
assert signature
args = [re.search(r"([A-Za-z_]\w*)\s*$", parameter)[1] for parameter in signature[1].split(",")]
supplied = {"host":"&host","entities":"&entities","access":"&access","controls":"&controls",
            "console":"&console","native_queries":"&native","randomfloat":"&randomfloat",
            "err":"t->error","cap":"sizeof(t->error)"}
factory = """static GscSession *make_session(Trial *t) {
    GscEntityHost entities={t,ReferenceLookup,record,ReferenceValidate};
    GscEntityAccessHost access={0};
    GscEntityControlHost controls={0};
    GscSessionHost host={1,t,read_source,release_source,fog};
    GscSessionConsoleHost console={t,console_gate,console_emit,console_emit};
    GscSessionNativeQueryHost native={t,query};
    GscSessionRandomFloatHost randomfloat={t,draw};
    controls.user=t;controls.setorigin=record;
    return gsc_session_create_with_dynamic_randomfloat(ARGS);
}
"""
factory = """static int ReferenceValidate(void *,const GscEntityRef *);
static int ReferenceLookup(void *,const char *,const char *,GscEntityRef *,int *,char *,size_t);
""" + factory.replace("ARGS",",".join(supplied.get(arg,"NULL") for arg in args))
a = session.index("        GscEntityFieldHost fields={s,session_actor_classify,")
b = session.index("        GscEntityMethodHost methods=",a)
(stage/"select_actor_fields.inc").write_text(session[a:b],encoding="utf-8",newline="\n")
(stage/"gsc_declaration_namespace_factory.inc").write_text(factory,encoding="utf-8",newline="\n")
(stage/"gsc_declaration_namespace_build.h").write_text(
    '#define NS_BUILD_ID "E0375-reference"\n#define NS_CONFIGURATION "field"\n#define NS_AVAILABLE 1\n',encoding="utf-8",newline="\n")

def body(path, opening):
    source = path.read_text(encoding="utf-8")
    a = source.index(opening)
    return source[a:source.index("\n}\n",a)+3]


entity = game / "gsc_host/g_cod1_entity_host.c"
registry = game / "gsc_host/g_cod1_actor_registry.inc"
grenade = game / "gsc_host/g_cod1_actor_grenade.inc"
records = registry.read_text(encoding="utf-8")
definitions = records[:records.index("\nstatic cod1ActorCriticalState_t ActorStateQueueKernel")]
a = records.index("typedef struct {\n    int32_t activation;", records.index("\nstatic cod1ActorCriticalState_t ActorStateQueueKernel"))
b = records.index("\nstatic int32_t cod1ActorCounter",a)
definitions += "\n" + records[a:b]
definitions = re.sub(r'#include "\.\./\.\./qcommon/', '#include "../qcommon/', definitions)
definitions = re.sub(r'#include "\.\./(g_cod1_)',r'#include "\1',definitions)
definitions = definitions.replace('#include "cod1_training_run_entry.h"','#include "gsc_host/cod1_training_run_entry.h"')

origins = (
    (entity,"static void EntityError("),
    (entity,"int G_Cod1EntitySameAllocation("),
    (game/"g_spawn.c","qboolean G_Cod1MapEntities("),
    (registry,"static int ActorRefEqual("),
    (registry,"static inline int ActorOverlap("),
    (registry,"static int ActorArguments("),
    (registry,"static int ActorMapAvailable("),
    (registry,"static int ActorLeaseRecordsValid("),
    (registry,"static int ActorLeaseValid("),
    (grenade,"static int ActorGrenadeSentient("),
    (grenade,"static int ActorScriptReadReference("),
    (grenade,"static int ActorGrenadeObserverCurrent("),
    (grenade,"int G_Cod1ActorGrenadeClearObserved("),
)
(stage/"reference_game_bodies.inc").write_text(definitions+"\n"+"\n".join(body(p,n) for p,n in origins),
                                                encoding="utf-8",newline="\n")
