"""Differential campaign storage checks using the real x86 tree and clone allocation sites."""
import argparse
from pathlib import Path
import subprocess
import tempfile

import run_campaign_actor_map_storage_test as storage
import run_campaign_actor_pose_buffers_test as pose


PROLOGUE = r"""
#include "@HEADER@"
#ifndef C1_ACTOR_STORAGE_ISSUED
#error Run the campaign storage page test in the x86 environment
#endif
static unsigned issued;
static const void *issuedBase;
static size_t issuedBytes;
static void ObservedIssue(const void *p,size_t n){
    ++issued;issuedBase=p;issuedBytes=n;
    ActorStorageIssued(p,n);
}
#undef C1_ACTOR_STORAGE_ISSUED
#define C1_ACTOR_STORAGE_ISSUED(p,n) ObservedIssue((p),(n))
"""

CHECKS = r"""
static unsigned probes;
static void Match(const void *p,size_t n,int expected){
    int actual=ActorGenericPrivate(p,n);
    CHECK(actual==ExactStorage(p,n));
    if(expected>=0)CHECK(actual==expected);
    ++probes;
}
static void Covered(const void *p,size_t n){
    uintptr_t a=(uintptr_t)p,last=a+n-1;
    CHECK(p&&n&&last>=a);
    Match(p,1,1);Match((const void *)last,1,1);
    Match(p,n,1);Match((const void *)(a-1),2,1);
    Match(p,0,0);
    for(;a<last && last-a>=65536u;a+=65536u)Match((const void *)(a+65536u),1,1);
}
static void Fresh(c1XAnimTree_t *t){
    unsigned before=issued;
    CHECK(C1XAnimInit(t,cod1GenericDefinitions,&cod1GenericTopology));
    CHECK(issued==before+1&&issuedBase==t->slots&&issuedBytes==t->count*sizeof(*t->slots));
    Covered(t->slots,t->count*sizeof(*t->slots));
}
static void Grow(c1XAnimTree_t *t,unsigned count){
    unsigned n;
    for(n=t->live;n<count;n++){
        c1XAnimTxn_t tx;
        unsigned capacity=t->capacity,before=issued;
        CHECK(C1XAnimStart(&tx,t));
        CHECK(C1XAnimEnsure(&tx,n,C1XANIM_SERVER,C1XANIM_ZERO_ANCESTORS));
        CHECK(C1XAnimCommit(&tx));
        if(t->capacity!=capacity){
            CHECK(issued==before+1&&issuedBase==t->rows);
            CHECK(issuedBytes==(t->capacity+1)*sizeof(*t->rows));
            Covered(t->rows,issuedBytes);
        }else CHECK(issued==before);
    }
}
static void Dense(C1GARecord *r){
    unsigned before=issued;
    CHECK(ActorGenericAllocateBlock45(r,1));
    CHECK(issued==before+1&&issuedBase==r->nodes&&issuedBytes==sizeof(ActorCloneBlock45));
    Covered(r->nodes,sizeof(ActorCloneBlock45));
    Covered(r->names,C1GA_COUNT*sizeof(*r->names));
    Covered(r->notify,sizeof(*r->notify));
}
static int Replace(void *context){
    c1XAnimTree_t *t=context;
    uintptr_t slots=(uintptr_t)t->slots,rows=(uintptr_t)t->rows;
    C1XAnimDestroy(t);
    Match((const void *)slots,1,0);Match((const void *)rows,1,0);
    CHECK(ActorStorageMayOverlap((const void *)rows,1));
    Fresh(t);Grow(t,33);
    return 1;
}
static void AcrossProvider(c1XAnimTree_t *t,int(*current)(void *)){
    CHECK(!ActorGenericPrivate(&t,sizeof(t)));
    CHECK(current(t));
    Covered(t->slots,t->count*sizeof(*t->slots));
    Covered(t->rows,(t->capacity+1)*sizeof(*t->rows));
}
int main(void){
    unsigned i,k;
    c1XAnimTree_t *t=&cod1ActorXAnim[COD1_ACTOR_CAPACITY-1].tree;
    c1XAnimTree_t *body=cod1MapTrees.other+C1MAP_OTHER_COUNT-1;
    c1XAnimTree_t swap;
    C1GARecord *r=cod1GenericActors+COD1_ACTOR_CAPACITY-1;
    C1GARecord *d=cod1MapTrees.deferred+COD1_ACTOR_CAPACITY-1;
    C1GARecord *b=cod1MapTrees.body+C1MAP_BODY_COUNT-1;
    uintptr_t old;
    void *clear=(void *)(uintptr_t)0x40001000u;
    resourceObserve=0;
    CHECK(sizeof(cod1ActorStoragePages)==8192);
    CHECK(ActorStorageMayOverlap(NULL,1)&&ActorStorageMayOverlap(clear,0));
    CHECK(ActorStorageMayOverlap((void *)UINTPTR_MAX,3));
    CHECK(!ActorStorageMayOverlap((void *)UINTPTR_MAX,1));
    CHECK(!ActorStorageMayOverlap((void *)0x001fffffu,1));
    CHECK(ActorStorageMayOverlap((void *)0x001fffffu,2));
    ActorStorageIssued((void *)0x001fffffu,65538u);
    CHECK(ActorStorageMayOverlap((void *)0x001f0000u,1));
    CHECK(ActorStorageMayOverlap((void *)0x00200000u,1));
    CHECK(ActorStorageMayOverlap((void *)0x00210000u,1));
    CHECK(!ActorStorageMayOverlap((void *)0x00220000u,1));
    ActorStorageIssued((void *)0xfffeffffu,65537u);
    CHECK(ActorStorageMayOverlap((void *)UINTPTR_MAX,1));
    cod1MapTrees.ready=1;
    for(k=0;k<200;++k){
        clear=(void *)(uintptr_t)(0x40001000u+k*65536u);
        if(!ActorStorageMayOverlap(clear,1)&&!ExactStorage(clear,1))break;
    }
    CHECK(k<200);
    resourceCounts.names=resourceCounts.xanim=0;
    CHECK(!ActorGenericPrivate(clear,1));
    CHECK(!resourceCounts.names&&!resourceCounts.xanim);
    CHECK(!ExactStorage(clear,1));
    CHECK(resourceCounts.names==COD1_ACTOR_CAPACITY&&resourceCounts.xanim==COD1_ACTOR_CAPACITY);
    /* Untracked ranges can appear and disappear at the same address. */
    resourceLeaves[RF_FACE].p=clear;resourceLeaves[RF_FACE].n=1;
    Match(clear,1,1);resourceLeaves[RF_FACE].p=NULL;Match(clear,1,0);
    cod1GenericOperation.stage=clear;cod1GenericOperation.bytes=1;
    Match(clear,1,1);cod1GenericOperation.stage=NULL;Match(clear,1,0);
    /* Registry admission keeps the unfiltered two-argument API even for
     * an artificial directory entry outside the three production allocators. */
    CHECK(ActorMapTreeStorage(cod1ActorStoragePages,1));
    CHECK(!ActorMapTreeStorage(clear,1));
    body->slots=clear;body->count=1;
    CHECK(ActorMapTreeStorage(clear,1));
    body->slots=NULL;body->count=0;
    CHECK(!ActorMapTreeStorage(clear,1));
    Covered(cod1ActorStoragePages,sizeof(cod1ActorStoragePages));
    Covered(cod1GenericActors,sizeof(cod1GenericActors));
    Covered(&cod1MapTrees,sizeof(cod1MapTrees));
    Covered(&cod1ActorXAnim,sizeof(cod1ActorXAnim));
    Covered(scanReview,sizeof(scanReview));Covered(scanReserve,sizeof(scanReserve));
    cod1GenericTopology.count=C1GA_COUNT;
    for(i=0;i<C1GA_COUNT;++i)cod1GenericTopology.order[i]=i;
    Fresh(t);Grow(t,1025);AcrossProvider(t,Replace);
    Fresh(body);Grow(body,12);
    Dense(r);cod1MapTrees.retained=1;Dense(b);
    *d=*b;*b=*r;memset(r,0,sizeof(*r));
    swap=*t;*t=*body;*body=swap;
    Covered(d->nodes,sizeof(ActorCloneBlock45));
    Covered(b->nodes,sizeof(ActorCloneBlock45));
    Grow(body,65);Grow(t,32);
    cod1MapTrees.ready=0;cod1NativeAnimEnabled=0;
    CHECK(ActorMapTreeStorage(cod1ActorStoragePages,1));
    CHECK(!ActorMapTreeStorage(d->nodes,1));
    Match(d->nodes,1,0);Match(b->nodes,1,0);Match(t->slots,1,0);Match(body->rows,1,0);
    cod1NativeAnimEnabled=1;
    Match(t->slots,1,1);Match(body->rows,1,0);
    cod1MapTrees.ready=1;cod1NativeAnimEnabled=0;
    Match(body->rows,1,1);
    old=(uintptr_t)d->nodes;
    ActorGenericFreeOwned(d);
    Match((void *)old,1,1);
    k=issued;
    CHECK(ActorGenericClone(r,b)&&issued==k&&(uintptr_t)r->nodes==old);
    Covered(r->nodes,sizeof(ActorCloneBlock45));
    ActorGenericFreeOwned(r);ActorClonePoolClear();
    Match((void *)old,1,0);
    CHECK(ActorStorageMayOverlap((void *)old,1));
    ActorGenericFreeOwned(b);ActorClonePoolClear();
    C1XAnimDestroy(body);C1XAnimDestroy(t);
    Match(NULL,0,0);Match(NULL,1,0);Match((void *)UINTPTR_MAX,3,0);
    Match((void *)1,SIZE_MAX,1);
    for(i=1;i<65536;i+=13){
        uintptr_t edge=((uintptr_t)i<<16);
        Match((const void *)(edge-1),2,-1);
        Match((const void *)edge,1,-1);
    }
    cod1MapTrees.ready=0;
    ResourceCleanup();
    printf("PASS %u storage comparisons, %u observed allocations\n",probes,issued);
    return 0;
}
"""


def setup(folder, asan, field):
    cmd = (pose if field else storage).build(folder, asan)
    header = storage.fixture.ROOT / "tools/source-revisions/campaign/src/game/gsc_host/g_cod1_actor_storage_pages.h"
    host = storage.campaign("g_cod1_entity_host.c")
    assert host.index('#include "g_cod1_actor_storage_pages.h"') < host.index('#include "../g_local.h"')
    file = folder / "campaign-storage.c"
    code = file.read_text(encoding="utf-8")
    if field:
        # ResourceSetup supplies raw storage, bypassing Init/Apply. Register
        # only those fixture allocations. Its dense clones use the real site.
        anchor = "CHECK(t->slots&&t->rows);"
        assert code.count(anchor) == 1
        code = code.replace(anchor, anchor +
                            "ActorStorageIssued(t->slots,t->count*sizeof(*t->slots));"
                            "ActorStorageIssued(t->rows,(t->capacity+1)*sizeof(*t->rows));")
    else:
        body = folder / "resource_storage_generic_private.inc"
        predicate = storage.fixture.function(body.read_text("utf-8"), "static int ActorGenericPrivate(")
        assert predicate.count("scan=ActorStorageMayOverlap(p,n);") == 1
        exact = predicate.replace("ActorGenericPrivate(", "ExactStorage(").replace("scan=ActorStorageMayOverlap(p,n);", "scan=1;")
        # Use the same owners and force all directory checks for the reference.
        assert code.endswith(storage.CHECKS)
        code = code[:-len(storage.CHECKS)] + exact + CHECKS
    file.write_text(PROLOGUE.replace("@HEADER@", header.as_posix()) + code, encoding="utf-8")
    return cmd


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--asan", action="store_true")
    args = parser.parse_args()
    for field in (False, True):
        with tempfile.TemporaryDirectory() as temp:
            folder = Path(temp)
            subprocess.run(setup(folder, args.asan, field), cwd=folder, check=True)
            subprocess.run([folder / "actor-resource-storage.exe"], cwd=folder, check=True)


if __name__ == "__main__":
    main()
