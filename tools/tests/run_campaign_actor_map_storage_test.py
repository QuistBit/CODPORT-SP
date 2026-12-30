"""Verify the campaign Actor storage ranges on the x86 resource fixture.

Use the actual map directory and all native XAnim tests. The unrelated review
and reserve ranges are separate controlled leaves, as in the storage fixture.
No map, campaign or original asset is loaded.
"""
import argparse
from pathlib import Path
import subprocess
import tempfile

import run_actor_resource_storage_test as fixture


def campaign(name):
    return (fixture.ROOT / "tools/source-revisions/campaign/src/game/gsc_host" / name).read_text("utf-8")


SOURCES = r"""
static unsigned char scanReview[5],scanReserve[5];
static int ActorMapReviewPrivate(const void *p,size_t n){
    return ActorOverlap(p,n,scanReview,sizeof(scanReview));
}
static int ActorReservePrivate(const void *p,size_t n){
    return ActorOverlap(p,n,scanReserve,sizeof(scanReserve));
}
"""

CHECKS = r"""
static unsigned cases;

static void Spans(const void *p,size_t n,int expected){
    resourceCounts.xanim=0;
    CHECK(ActorGenericPrivate(p,n)==expected);
    CHECK(resourceCounts.xanim<=COD1_ACTOR_CAPACITY);
    ++cases;
}

static void Ends(const void *p,size_t n,int expected){
    CHECK(n>0&&p);
    Spans(p,1,expected);
    Spans((const unsigned char*)p+n-1,1,expected);
    Spans(p,n,expected);
    if(expected)Spans((const void*)((uintptr_t)p-1),2,1);
    Spans(p,0,0);
}

static void FixedOwners(void){
    uint64_t saved=cod1GenericLookEpoch;
    const void *low=(const void *)(uintptr_t)1;
    unsigned char external[8]={0};
    cod1GenericLookEpoch=0;
    cod1GenericFixedExtent.lo=UINTPTR_MAX;cod1GenericFixedExtent.hi=0;
    ActorGenericFixedRanges(NULL,0,&cod1GenericFixedExtent);
    CHECK(cod1GenericFixedExtent.lo>1&&cod1GenericFixedExtent.hi>=cod1GenericFixedExtent.lo);
    resourceCounts.clipRange=0;
    CHECK(!ActorGenericFixedRanges(low,1,NULL)&&resourceCounts.clipRange==20);
    cod1GenericLookEpoch=77;
    resourceCounts.clipRange=0;
    CHECK(!ActorGenericFixedRanges(low,1,NULL)&&!resourceCounts.clipRange);
    CHECK(!ActorGenericFixedRanges((const void*)(UINTPTR_MAX-2),4,NULL)&&resourceCounts.clipRange==20);
    CHECK(!ActorGenericFixedRanges(low,cod1GenericFixedExtent.lo-1,NULL));
    CHECK(ActorGenericFixedRanges(low,cod1GenericFixedExtent.lo,NULL));
    CHECK(ActorGenericFixedRanges((void*)cod1GenericFixedExtent.hi,1,NULL));
    Ends(&cod1GenericMGMap,sizeof(cod1GenericMGMap),1);
    Ends(&cod1GenericClipExtent,sizeof(cod1GenericClipExtent),1);
    Ends(&cod1GenericActors,sizeof(cod1GenericActors),1);
    Ends(&cod1ActorXAnim,sizeof(cod1ActorXAnim),1);
    Ends(&cod1GenericUnmountedBank,sizeof(cod1GenericUnmountedBank),1);
    Ends(&cod1GenericLookEpoch,sizeof(cod1GenericLookEpoch),1);
    Ends(&cod1GenericLookBusy,sizeof(cod1GenericLookBusy),1);
    Ends(&cod1GenericLookRevision,sizeof(cod1GenericLookRevision),1);
    Ends(&cod1GenericSourceOrder,sizeof(cod1GenericSourceOrder),1);
    Ends(&cod1GenericTopology,sizeof(cod1GenericTopology),1);
    Ends(&cod1GenericDefinitions,sizeof(cod1GenericDefinitions),1);
    Ends(&cod1GenericNames,sizeof(cod1GenericNames),1);
    Ends(&cod1GenericEpoch,sizeof(cod1GenericEpoch),1);
    Ends(&cod1GenericMapOwner,sizeof(cod1GenericMapOwner),1);
    Ends(&cod1GenericMapPeer,sizeof(cod1GenericMapPeer),1);
    Ends(&cod1PlacedBankBusy,sizeof(cod1PlacedBankBusy),1);
    Ends(&cod1GenericReceipt,sizeof(cod1GenericReceipt),1);
    Ends(&cod1GenericNotifyIdentity,sizeof(cod1GenericNotifyIdentity),1);
    Ends(&cod1GenericOperation,sizeof(cod1GenericOperation),1);
    Ends(&cod1GenericFixedExtent,sizeof(cod1GenericFixedExtent),1);
    /* The operation structure has a fixed address. Its active span changes. */
    CHECK(!cod1GenericOperation.stage&&!cod1GenericOperation.bytes);
    Spans(external,1,0);
    cod1GenericOperation.stage=external;cod1GenericOperation.bytes=2;
    Spans(external,1,1);Spans(external+2,1,0);
    cod1GenericOperation.stage=external+2;
    Spans(external,1,0);Spans(external+2,1,1);
    cod1GenericOperation.stage=NULL;cod1GenericOperation.bytes=0;
    Spans(external+2,1,0);
    cod1GenericLookEpoch=saved;
}

int main(void){
    static ActorCloneBlock45 retained,deferred;
    static uint16_t extraSlots[9];
    static c1XAnimRow_t extraRows[7];
    static uint16_t replacement[9];
    unsigned ready,native,i;
    int external=0;
    c1XAnimTree_t *other=cod1MapTrees.other+C1MAP_OTHER_COUNT-1;
    ResourceSetup(COD1_ACTOR_CAPACITY,0,0);
    resourceObserve=0;
    FixedOwners();
    other->count=9;other->capacity=6;
    other->slots=extraSlots;other->rows=extraRows;
    cod1MapTrees.deferred[COD1_ACTOR_CAPACITY-1].nodes=deferred.nodes;
    cod1MapTrees.body[C1MAP_BODY_COUNT-1].nodes=retained.nodes;
    for(ready=0;ready<2;++ready){
        cod1MapTrees.ready=ready;
        for(native=0;native<2;++native){
            int covered=ready||native;
            cod1NativeAnimEnabled=native;
            resourceCounts.names=0;
            Spans(&external,1,0);
            CHECK(resourceCounts.xanim==covered*COD1_ACTOR_CAPACITY);
            CHECK(resourceCounts.names==COD1_ACTOR_CAPACITY);
            Spans(NULL,0,0);
            Spans(NULL,1,0);
            Spans((const void*)UINTPTR_MAX,3,0);
            Spans((const void*)1,SIZE_MAX,1);
            Ends(&cod1MapTrees,sizeof(cod1MapTrees),ready);
            Ends(cod1ActorXAnim,sizeof(cod1ActorXAnim),1);
            Ends(&deferred,sizeof(deferred),ready);
            cod1MapTrees.retained=0;Ends(&retained,sizeof(retained),0);
            cod1MapTrees.retained=1;Ends(&retained,sizeof(retained),ready);
            Ends(extraSlots,sizeof(extraSlots),ready);
            Ends(extraRows,sizeof(extraRows),ready);
            Ends(scanReview,sizeof(scanReview),1);
            Ends(scanReserve,sizeof(scanReserve),1);
            for(i=0;i<COD1_ACTOR_CAPACITY;++i){
                C1GARecord *r=cod1GenericActors+i;
                c1XAnimTree_t *t=&cod1ActorXAnim[i].tree;
                uint16_t *old=t->slots;
                unsigned count=t->count;
                r->used=0;
                Ends(t->slots,t->count*sizeof(*t->slots),covered);
                Ends(t->rows,(t->capacity+1)*sizeof(*t->rows),covered);
                t->slots=NULL;Spans(t->rows,1,0);
                t->slots=replacement;t->count=5;
                Spans(old,1,0);Spans(replacement,1,covered);
                t->count=count;t->slots=old;
                Spans(replacement,1,0);Spans(t->slots,1,covered);
                Ends(r->nodes,C1GA_COUNT*sizeof(*r->nodes),1);
                Ends(r->names,C1GA_COUNT*sizeof(*r->names),1);
                Ends(r->notify,sizeof(*r->notify),1);
                r->used=1;
            }
        }
    }
    memset(&cod1MapTrees,0,sizeof(cod1MapTrees));
    ResourceCleanup();
    printf("PASS %u campaign storage checks, map readiness, changed slots, retained bodies and overflow\n",cases);
    return 0;
}
"""


def build(directory, asan):
    command = fixture.build_command(directory)
    source = campaign("g_cod1_actor_generic_host.inc")
    # Keep real Record, clone, XAnim and overlap semantics from the shared fixture.
    for name, signature in (("g_cod1_actor_xanim.inc", "static int ActorXAnimStoragePrivate("),
                            ("g_cod1_actor_registry.inc", "static inline int ActorOverlap(")):
        common = (fixture.HOST / name).read_text("utf-8")
        assert fixture.function(common, signature) == fixture.function(campaign(name), signature)
    directory_text = source[source.index("enum { C1MAP_BODY_COUNT="):source.index("static void ActorMapTreesReset(")]
    header = (fixture.ROOT / "tools/source-revisions/campaign/src/game/g_cod1_actor_bootstrap.h").read_text("utf-8")
    owner = next(line for line in header.splitlines() if line.endswith("} cod1ActorBankOwner_t;"))
    globals_ = [line for line in source.splitlines() if line.startswith((
        "static cod1ActorBankOwner_t cod1GenericMapOwner;", "static uint64_t cod1GenericMapPeer;",
        "static int cod1PlacedBankBusy;"))]
    assert len(globals_) == 3
    first = source.index("static TurretClipExtent cod1GenericFixedExtent;")
    last = source.index("static int ActorMapReviewPrivate(", first)
    bounds = source[first:last]
    assert "ActorGenericFixedRanges(NULL,0,&cod1GenericFixedExtent);" in source
    predicate = bounds + fixture.function(source, "static int ActorGenericPrivate(")
    (directory / "resource_storage_generic_private.inc").write_text(
        "\n".join([owner, *globals_, SOURCES, directory_text, predicate]), encoding="utf-8")
    test = fixture.ROOT / "tools/tests/actor_resource_storage_test.c"
    code = test.read_text("utf-8").split("int main(int argc,char **argv){")[0]
    for include in ("actor_float_query_test.c", "../../src/game/bg_cod1_turret_resources.h"):
        code = code.replace('"' + include + '"', '"' + (test.parent / include).resolve().as_posix() + '"')
    target = directory / "campaign-storage.c"
    target.write_text(code + CHECKS, encoding="utf-8")
    command[command.index(str(test))] = str(target)
    if asan:
        command.remove("/Ob2")
        command[command.index("/O2")] = "/Od"
        command[1:1] = ["/Zi", "/fsanitize=address"]
    return command


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--asan", action="store_true")
    args = parser.parse_args()
    with tempfile.TemporaryDirectory() as temporary:
        directory = Path(temporary)
        subprocess.run(build(directory, args.asan), cwd=directory, check=True)
        subprocess.run([directory / "actor-resource-storage.exe"], cwd=directory, check=True)


if __name__ == "__main__":
    main()
