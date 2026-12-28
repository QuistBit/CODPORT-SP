"""Exercise the placed script_origin and script_model receiver lifetime."""
import argparse
from pathlib import Path
import subprocess
import tempfile

ROOT = Path(__file__).resolve().parents[2]
GAME = ROOT / "tools/source-revisions/campaign/src/game"
CHECK = r"""
#include <assert.h>
#include <limits.h>
#include <math.h>
#include <stdint.h>
#include <stdio.h>
#include <string.h>
#define MAX_CLIENTS 2
#define MAX_GENTITIES 32
#define ENTITYNUM_MAX_NORMAL (MAX_GENTITIES-2)
#define ET_GENERAL 0
#define SVF_BOT 8
#define SVF_CASTAI 16
#include "bg_cod1_script_entity.h"
typedef struct {unsigned slot,generation;uint64_t epoch;} GscEntityRef;
typedef struct {int client,aiCharacter,neverFree,touch,use;
 struct {int bmodel,contents,linked,svFlags;float mins[3],maxs[3];}r;
 struct {int eType,modelindex,density,eFlags,solid;}s;
 const char *classname,*model;
}gentity_t;
typedef struct {GscEntityRef entity;int birth,present,kind,flags,modelThread;} C1PathEntityRecord;
typedef struct {int born,kind;GscEntityRef owner;struct {struct {int lease;}key;}tree;} ScriptModelThreadOwner;
static struct {int spawning,restarted;} level;
static int g_cod1MapEntities=1;
static gentity_t g_entities[MAX_GENTITIES];
static ScriptModelThreadOwner scriptModelThreads[MAX_GENTITIES];
static C1PathEntityRecord cod1PathEntities[MAX_GENTITIES];
static GscEntityRef live={6,2,4};
static int G_Cod1EntitySameAllocation(const GscEntityRef*r){
 return r&&!memcmp(r,&live,sizeof(live));
}
static int ActorOwnerAllowed(const GscEntityRef*r,int policy){
 return !level.spawning&&!policy&&G_Cod1EntitySameAllocation(r);
}
@CODE@
int main(void){
 GscEntityRef previous=live,stale;
 C1PathEntityRecord*r=cod1PathEntities+live.slot;
 gentity_t*e=g_entities+live.slot;
 ScriptModelThreadOwner*d=scriptModelThreads+live.slot;
 e->classname="script_origin";e->r.linked=1;
 assert(!G_Cod1PlacedModelThreadCurrent(&live,2));
 level.spawning=1;r->entity=live;r->kind=1;r->birth=2;
 assert(!G_Cod1PlacedModelThreadCurrent(&live,2));
 e->r.linked=0;Cod1PathEntityOriginBorn(e,&live);assert(!r->modelThread);
 e->r.linked=1;Cod1PathEntityOriginBorn(e,&live);
 assert(r->present&&r->birth==3&&r->modelThread==2);
 assert(!G_Cod1PlacedModelThreadCurrent(&live,2));level.spawning=0;
 assert(G_Cod1PlacedModelThreadCurrent(&live,2));
 assert(!G_Cod1PlacedModelThreadCurrent(NULL,2));
 stale=live;stale.epoch++;assert(!G_Cod1PlacedModelThreadCurrent(&stale,2));
 assert(!G_Cod1PlacedModelThreadCurrent(&live,1));
 assert(G_Cod1PlacedModelThreadCurrent(&live,2));
 e->classname="script_model";e->s.density=COD1_SCRIPT_MODEL_NET_MARKER;
 assert(!G_Cod1PlacedModelThreadCurrent(&live,2)&&r->modelThread==-1);
 e->classname="script_origin";e->s.density=0;
 assert(!G_Cod1PlacedModelThreadCurrent(&live,2));
 ++live.generation;assert(!G_Cod1PlacedModelThreadCurrent(&live,3));
 r->entity=live;r->kind=7;r->birth=2;r->modelThread=1;
 e->classname="script_model";e->s.density=COD1_SCRIPT_MODEL_NET_MARKER;
 assert(G_Cod1PlacedModelThreadCurrent(&live,3));
 e->s.modelindex=17;assert(G_Cod1PlacedModelThreadCurrent(&live,3));
 assert(!G_Cod1PlacedModelThreadCurrent(&previous,2));
 assert(G_Cod1PlacedModelThreadCurrent(&live,3));
 d->born=1;d->owner=live;
 assert(!G_Cod1PlacedModelThreadCurrent(&live,3));
 puts("PASS placed origins and models, constructor, waits, retag, reuse and dynamic exclusion");
 return 0;
}
"""


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--asan", action="store_true")
    args = parser.parse_args()
    models = (GAME / "gsc_host/g_cod1_script_model_thread.inc").read_text(encoding="utf-8")
    registry = (GAME / "g_cod1_path_entity_registry.inc").read_text(encoding="utf-8")
    code = CHECK.replace("@CODE@", "\n".join((
        models[models.index("static int ScriptModelThreadKind("):models.index("static int ScriptBlendBody(")],
        registry[registry.index("static C1PathEntityRecord*Cod1PathEntityPending("):registry.index("/* These real typed constructors")],
        registry[registry.index("int G_Cod1PlacedModelThreadCurrent("):registry.index("static int Cod1PathEntityModelCurrent(")]
    )))
    with tempfile.TemporaryDirectory() as work:
        path = Path(work)
        (path / "bridge.c").write_text(code, encoding="utf-8")
        flags = ["/Od", "/fsanitize=address", "/Zi"] if args.asan else ["/O2"]
        subprocess.run(["cl", "/nologo", "/W3", "/MT", "/std:c11", "/fp:precise", *flags,
                        "/I" + str(GAME / "cod1_gsc"), "/I" + str(ROOT / "src/game/cod1_gsc"),
                        "/I" + str(GAME), "/I" + str(ROOT / "src/game"), "/I" + str(ROOT / "src/qcommon"),
                        "bridge.c", "/link", "/incremental:no"], check=True, cwd=path)
        subprocess.run([path / "bridge.exe"], check=True, cwd=path)


if __name__ == "__main__":
    main()
