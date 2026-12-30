"""Draft component for real Actor/Sentient path publication bodies."""
from pathlib import Path
import re
stage=Path(__file__).resolve().parent
game=stage/"candidate-src/src/game"
host=game/"gsc_host"
registry=host/"g_cod1_actor_registry.inc"
entity=host/"g_cod1_entity_host.c"
entity_links=host/"g_cod1_entity_links.inc"
path_contents=host/"g_cod1_actor_path_contents.inc"
route=host/"g_cod1_actor_route.inc"
records=registry.read_text(encoding="utf-8")
definitions=records[:records.index("\nstatic cod1ActorCriticalState_t ActorStateQueueKernel")]
a=records.index("typedef struct {\n    int32_t activation;",records.index("\nstatic cod1ActorCriticalState_t ActorStateQueueKernel"))
b=records.index("\nstatic int32_t cod1ActorCounter",a)
definitions+="\n"+records[a:b]
definitions=re.sub(r'#include "\.\./\.\./qcommon/', '#include "../qcommon/',definitions)
definitions=re.sub(r'#include "\.\./(g_cod1_)',r'#include "\1',definitions)
definitions=definitions.replace('#include "cod1_training_run_entry.h"','#include "gsc_host/cod1_training_run_entry.h"')
links=entity_links.read_text(encoding="utf-8")
definitions+="\n"+links[links.index("typedef struct {GscEntityRef owner,parent;"):links.index("static int EntityLinkPrivate")]

def extract(path,name):
    text=path.read_text(encoding="utf-8")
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

targets=[
    (entity,"uint64_t G_Cod1EntityMapEpoch("),
    (entity,"int G_Cod1EntitySameAllocation("),
    (entity,"int G_Cod1EntityCapture("),
    (game/"g_spawn.c","qboolean G_Cod1MapEntities("),
    (registry,"static int ActorRefEqual("),
    (registry,"static inline int ActorOverlap("),
    (registry,"static int ActorMapAvailable("),
    (registry,"static int ActorLeaseRecordsValid("),
    (registry,"static int ActorLeaseValid("),
    (path_contents,"static int ActorPathOutputPrivate("),
    (path_contents,"int G_Cod1ActorPathRead("),
    (entity_links,"static int EntityLinkSame("),
    (entity_links,"static int EntityLinkOwner("),
]
includes=definitions+"\n"+"\n".join(extract(*b) for b in targets)
includes+="\n"+route.read_text(encoding="utf-8").replace('#include "../g_cod1_navigation_route.h"','#include "g_cod1_navigation_route.h"')
(stage/"actor_route_owner_bodies.inc").write_text(includes,encoding="utf-8",newline="\n")
