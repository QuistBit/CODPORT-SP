"""Differential test for a private CoD SP actor-drop publication.

Build x86 GAME and the entity host as separate translation units. Exercise
the real inventory/registration, Spawn, Link and queue code on local weapons.
Actor callbacks, engine allocation and resource banks are controlled hosts.
The second matrix checks the original zero-speed, no-hand-tag throw from
initial spawn through its actual ammo distribution and final publication.
The independent actor-drop reader test checks native VM authorization.
No game launch. The PK3 is only read and definitions travel over stdin.
"""
import argparse
from pathlib import Path
import subprocess
import tempfile

from run_actor_eye_query_test import function
import run_campaign_weapon_registration_test as registration

HERE = Path(__file__).resolve().parent
BRIDGE = r"""
typedef struct {
    int mode, fail_callback, fault, fail_allocation;
    int calls, covered, allocations, frees, entity_car, spawns, links, rollback;
    int registered, material, effective_weapon, clip, reserve, ammo_draws;
    unsigned car_points, definitions, car_visits[17];
    size_t bytes;
    unsigned order[1024],events;
} DropChecks;
enum { OLD, PUBLISHED, UNKNOWN, ALIASED, LEGACY, WORLD, ADJACENT_DROP };
enum { TAMPER_AFTER_REGISTRATION=100 };
enum {
    SPAWN_BYTES=1, LINK_BYTES, SPAWN_ROOT, LINK_TOKEN, SPAWN_SCENE,
    LINK_SCENE, SPAWN_EPOCH, LINK_SERIAL, LINK_BODY, SPAWN_CANCEL,
    LINK_OWNER, SPAWN_BANK, LINK_TABLE, SPAWN_CACHE, LINK_REPRIME,
    SPAWN_REVOKE, LINK_REVOKE, ALIAS_PRIVATE, REENTER_READ, STALE_READER,
    SESSION_CLOCK, RAW_CHANGED, REENTER_SPAWN, BAD_REQUEST, OWNER_CHANGED,
    QUEUE_CHANGED, LINK_REFUSED, LINK_REALLOCATED, RAW_REVISION, RAW_MODEL, WORLD_PRECACHE, WORLD_RESOLVE, WORLD_REFUSED,
    RESET_REGISTER, RESET_WORLD, RESET_SPAWN, RESET_LINK, UNCOVERED_BEFORE_LINK, UNCOVERED_BEFORE_MODEL
};
extern DropChecks witness;
static void event(unsigned code) {
    CHECK(witness.events<sizeof(witness.order)/sizeof(witness.order[0]));
    witness.order[witness.events++]=code;
}
int run_drop(int selected,int only_row,cod1WeaponRegistrationRow_t *row);
int drop_private(const void *p,size_t n);
int G_Cod1ScriptModelResolve(const char *name,const char **out);
void change_source(int fault);
void snapshot_drop(int compare);
int run_terminal(int selected,int seed,int bad);
void reset_now(void);
void run_reset(int selected,int nonlocal_exit);
"""
def edit(text, source, replacement):
    if text.count(source) != 1:
        raise ValueError(f"source drift at {source[:64]}")
    return text.replace(source, replacement)


def emit_throw(path, items):
    actor = registration.source("gsc_host/g_cod1_actor_drop_factory.inc")
    invoke = function(actor, "static int DropActorInvoke(")
    begin = invoke.index(" memset(&q,0,sizeof(q));q.cwIndex=i;")
    end = invoke.index(' if(!strcmp(cod1ActorDrop.hand,"left"))', begin)
    initial = invoke[begin:end]
    if initial.count("G_Cod1DroppedItemSpawn(") != 1 or initial.count("C1DA_Plan(") != 1:
        raise ValueError("the drop factory changed its initial sequence")
    begin = invoke.index(" if(!DropActorFence(NULL)||!C1DT_Plan(", end)
    end = invoke.index(' stage="final throw publication";', begin)
    provider = function(items, "static int DropModelCurrent(")
    provider += function(actor, "static void DropActorReset(")
    provider += function(actor, "static void DropActorReadEnd(")
    provider += function(actor, "static void DropActorReadBegin(")
    provider += function(actor, "static int DropActorDraw(")
    provider += function(actor, "static int DropActorFinalize(")
    for name, body in (("actor_provider.inc", provider), ("actor_start.inc", initial),
                       ("actor_throw.inc", invoke[begin:end])):
        (path / name).write_text(body, encoding="utf-8")


def emit(path):
    registration.emit(path)
    gateway = registration.source("g_syscalls.c")
    support = path / "host_support.inc"
    with support.open("a", encoding="utf-8") as stream:
        for name in ("AcceptDropRegistrationReads", "DropRegistrationReadsActive"):
            stream.write(function(gateway, "int G_Cod1" + name + "("))
    (path / "bridge.h").write_text(BRIDGE, encoding="utf-8")
    initial = (path / "test.c").read_text(encoding="utf-8").split("int main(void){")[0]
    initial = edit(initial, '#include "host_support.inc"',
                   '#include "host_support.inc"\n#include "bridge.h"\n'
                   '#include "gsc_host/g_cod1_drop_registration.h"')
    initial = edit(initial, "return CAR_Overlap(p,n,&level,sizeof(level));",
                   "return CAR_Overlap(p,n,&level,sizeof(level))||drop_private(p,n);")
    initial = edit(initial, 'CHECK(!in->slot&&!in->scene&&!in->serverId);',
                   'CHECK((witness.mode==WORLD?in->slot==MAX_MODELS-slot:!in->slot)'
                   '&&!in->scene&&!in->serverId);')
    # Keep the original hosts, adding only trace events and a deliberate nested call.
    initial = edit(initial, "++reads;", """++reads;
    if(witness.fault==RESET_REGISTER && reads==1)reset_now();
    if(witness.fault==ALIAS_PRIVATE && reads==1){
        const cod1DropPublication_t *p=G_Cod1PendingDropPublication();
        cod1WeaponRegistrationRow_t test={0};
        CHECK(p && p->table);
        CHECK(!G_Cod1ReadDropWeaponRegistration((cod1WeaponRegistrationRow_t *)p->table,NULL,0));
        CHECK(!G_Cod1ReadDropWeaponRegistration(&test,(char *)p,sizeof(*p)));
    }
    if(witness.fault==REENTER_READ && reads==1){
        cod1WeaponRegistrationRow_t nested={0};
        CHECK(!G_Cod1ReadDropWeaponRegistration(&nested,NULL,0));
    }""")
    for needle, call in (("int v=key==", "event(1000u+key);"),
                         ("CHECK(!strcmp(name,COD1_AMBIENT_MODULE_CVAR))", "event(2);"),
                         ("if(index==CS_COD1_ITEM_PRECACHE)", "event(2000u+(unsigned)index);"),
                         ("if(observe())return MAX_MODELS;", "event(3);"),
                         ("int slot=lookup(in->name);", "event(3000u+(unsigned)in->operation);")):
        initial = edit(initial, needle, call + "\n" + needle)
    (path / "registration.inc").write_text(initial, encoding="utf-8")
    host = registration.source("gsc_host/g_cod1_entity_host.c")
    life = registration.source("gsc_host/g_cod1_item_lifecycle.inc")
    items = registration.source("gsc_host/g_cod1_dropped_item.inc")
    emit_throw(path, items)
    admission = "".join(function(host, "int " + name + "(") for name in
                        ("G_Cod1EntitySameAllocation", "G_Cod1EntityCapture"))
    for name in ("LiveItemBuffers", "LiveItemFinite", "LiveItemMap", "LiveItemRefEqual"):
        admission += function(life, "static int " + name + "(")
    (path / "admission.inc").write_text(admission, encoding="utf-8")
    private = items[items.index("typedef struct {GscEntityRef ref;c1dfState"):
                    items.index("static int DropPickupPlayer(")]
    (path / "state.inc").write_text(private, encoding="utf-8")
    code = items[items.index("int G_Cod1DroppedItemStorageProtected("):
                 items.index("void G_Cod1DroppedItemsReset(")]
    code += function(items, "void G_Cod1DroppedItemsReset(")
    code += items[items.index("static int DropNativeId("):items.index("static int ExchangeBody(")]
    for signature in ("static int DropReadModel(", "static void DropApply(",
                      "static int DropLinkRead(", "static int DropLink(", "static void DropOwnRegistry(",
                      "static int DropReadRegistration(",
                      "static int DropWorldModel(", "static int DropResolveModel(",
                      "int G_Cod1DroppedItemSpawn("):
        code += function(items, signature)
    (path / "drop.inc").write_text(code, encoding="utf-8")
    for unit in ("campaign_drop_ownership.c", "campaign_drop_publication.c"):
        (path / unit).write_bytes((HERE / unit).read_bytes())


def compile_units(work, sanitizer=False):
    image = registration.image
    flags = ["/O1", "/Zi", "/fsanitize=address"] if sanitizer else ["/O2", "/Ob2", "/GL"]
    includes = ["/I" + str(p / item) for p in (image.OVERLAY, image.GAME)
                for item in ("", "gsc_host", "cod1_gsc")]
    subprocess.run(["cl", "/nologo", "/W3", "/MT", "/std:c11", *flags, "/Oy-", "/Gy",
                    "/fp:precise", "/D_CRT_SECURE_NO_WARNINGS", "/DWIN32", "/DGAMEDLL",
                    *includes, "/I" + str(image.ROOT / "src/qcommon"),
                    "campaign_drop_ownership.c", "campaign_drop_publication.c",
                    "/Fe:test.exe", "/link", "/OPT:REF", "/incremental:no"],
                   check=True, cwd=work)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    source = parser.add_mutually_exclusive_group(required=True)
    source.add_argument("--main", type=Path)
    source.add_argument("--manifest", type=Path)
    parser.add_argument("--asan", action="store_true")
    args = parser.parse_args()
    data = registration.image.payload(registration.image.archive_paths(args))
    if not data:
        parser.error("Provide the complete local SP weapon table")
    with tempfile.TemporaryDirectory() as work:
        path = Path(work)
        emit(path)
        compile_units(path, args.asan)
        # ERR_DROP unloads the module before longjmp. Each aborted call
        # therefore runs in a disposable process, never an unlocked mock VM.
        for mode, stage in ((4, 0), (5, 1), (1, 2), (1, 3), (2, 2), (2, 3), (5, 2), (5, 3), (6, 2), (6, 3)):
            subprocess.run([path / "test.exe", str(mode), str(stage)], cwd=path, input=data, check=True)
        subprocess.run([path / "test.exe"], cwd=path, input=data, check=True)


if __name__ == "__main__":
    main()
