"""Run the production placed-actor cohort checks over sparse BSP record indices.

The optional archives contribute only record counts and placement order.
Live GAME leases, deletion state and field seals are controlled test inputs.
"""
import argparse
from pathlib import Path
import shutil
import subprocess
import tempfile

from campaign_bsp_census import campaign_index, entity_rows

ROOT = Path(__file__).resolve().parents[2]
HOST = ROOT / "tools/source-revisions/campaign/src/game/gsc_host"
TEST = r"""
#include <assert.h>
#include <stdio.h>
#include <stdlib.h>
#undef assert
#define assert(x) ((x)?(void)0:(fprintf(stderr,"FAIL line %d: %s\n",__LINE__,#x),exit(3)))
#include <stdint.h>
#include <string.h>
#include "cod1_exact_bytes_r242.h"
#define COD1_ACTOR_CAPACITY 32
#define COD1_ACTOR_RECORD_CAPACITY 1024
enum {COD1_ACTOR_ENTRY_LINKED=1,COD1_ACTOR_ENTRY_ENTERED,COD1_ACTOR_DELETE_FAILED};
typedef struct {uint64_t epoch;unsigned slot,generation;} GscEntityRef;
typedef struct {GscEntityRef entity;unsigned serial;} cod1ActorLease_t;
typedef struct {uint64_t receipt;int (*current)(uint64_t);} GscMapExecutionCertificate;
typedef struct {
    unsigned actorRecord,bspOrdinal,accounted,startupConsumed,stage,retired;
    uint64_t allocationReceipt;
    GscEntityRef entity;
    cod1ActorLease_t lease;
} cod1ActorBootstrapRow_t;
typedef struct {
    cod1ActorLease_t lease;
    const char *bytes;
    unsigned size,pairs;
    const unsigned short *keys,*values;
} cod1BspLiveRow_t;
typedef struct {
    unsigned bytes,pairs;
    char text[32];
    unsigned short keyOffset[2],valueOffset[2];
} Cod1ActorPrepassRecord;
static struct {unsigned actors;Cod1ActorPrepassRecord rows[COD1_ACTOR_RECORD_CAPACITY];} cod1ActorPrepassRecords;
static struct {
    unsigned placedRows,accountedRows,prepassReady,prepassRows;
    unsigned runComplete;
    uint64_t epoch,receipt;
    cod1ActorBootstrapRow_t rows[COD1_ACTOR_CAPACITY];
} cod1ActorPrefix;
static struct {unsigned invalid,sealed,unaccountedRows,constructorRows;} cod1AiDomain;
static struct {unsigned state;} cod1ActorDeletes[COD1_ACTOR_CAPACITY];
static unsigned char cod1PrepassFieldSealed[COD1_ACTOR_RECORD_CAPACITY];

/* RECORDS */
static unsigned fullReads,liveReads,invalidSlot;
static int Cod1ActorPrefixHeaderCurrent(uint64_t receipt){return receipt==39;}
static int Cod1NodeScriptMapCurrent(uint64_t id){return id==87;}
static int Cod1ActorProgramCurrent(void *p,uint64_t id,uint64_t key){(void)p;return id==key;}
static int Cod1AiRefEqual(const GscEntityRef *a,const GscEntityRef *b){return !memcmp(a,b,sizeof(*a));}
static int Cod1ActorDeleteAuthorized(unsigned i){(void)i;return 0;}
static int Cod1BspSpawnerCohort(uint64_t id,uint64_t key){(void)id;(void)key;assert(0);return 0;}
static int G_Cod1BspLinkedOwner(const cod1ActorLease_t *lease){return lease->entity.slot!=invalidSlot;}
static int G_Cod1BspBodyOwner(const cod1ActorLease_t *lease){(void)lease;return 0;}
static int G_Cod1BspBodyEvicted(const cod1ActorLease_t *lease){(void)lease;return 0;}
static int Cod1ActorBspRecordRetained(const Cod1ActorRecordOwner *r,const cod1ActorBootstrapRow_t *row){
    ++fullReads;
    return r->ordinal==row->bspOrdinal && r->index==row->actorRecord;
}
static int G_Cod1BspLiveRows(const cod1BspLiveRow_t *live,unsigned count,uint64_t receipt){
    unsigned i;
    ++liveReads;
    assert(count==cod1ActorPrefix.placedRows && receipt==39);
    for(i=0;i<count;i++){
        const cod1ActorBootstrapRow_t *row=cod1ActorPrefix.rows+i;
        const Cod1ActorPrepassRecord *fields=cod1ActorPrepassRecords.rows+row->actorRecord;
        if(!G_Cod1BspLinkedOwner(&live[i].lease))return 0;
        assert(live[i].bytes==fields->text && live[i].keys==fields->keyOffset);
        assert(live[i].values==fields->valueOffset && live[i].size==fields->bytes);
        assert(live[i].pairs==fields->pairs && live[i].lease.serial==row->lease.serial);
    }
    return 1;
}
/* This host exposes only the identity and row fields read by the
 * production selector below. None of its callbacks may be invoked. */
typedef struct {
    unsigned placed_count,spawner_count,module_count;
    int placed_cohort;
    uint64_t bsp_epoch;
    int (*construct)(uint64_t),(*run)(uint64_t);
    GscMapExecutionCertificate map_certificate;
    GscEntityRef placed[COD1_ACTOR_CAPACITY];
} GscSessionActorBootstrapHost;
static GscSessionActorBootstrapHost cod1ActorPrefixHost;
/* CHECKS */
static int construct(uint64_t unused){(void)unused;abort();}
static int run(uint64_t unused){(void)unused;abort();}
static GscSessionActorBootstrapHost placedHost(void){
    GscSessionActorBootstrapHost h={0};
    h.placed_count=cod1ActorPrefix.placedRows;
    h.spawner_count=7;h.module_count=3;h.placed_cohort=1;h.bsp_epoch=cod1ActorPrefix.epoch;
    h.construct=construct;h.run=run;
    h.map_certificate.current=Cod1ActorBspCohortCurrent;
    h.map_certificate.receipt=cod1ActorPrefix.receipt;
    for(unsigned i=0;i<h.placed_count;++i)h.placed[i]=cod1ActorPrefix.rows[i].entity;
    return h;
}
static void checkSelection(void){
    GscSessionActorBootstrapHost copy=cod1ActorPrefixHost;
    unsigned n=fullReads;
    assert(!G_Cod1PlacedExpressionCohort(NULL));
    assert(G_Cod1PlacedExpressionCohort(&copy));
#define MISMATCH(field,value) do { \
    copy.field=(value); \
    assert(!G_Cod1PlacedExpressionCohort(&copy)); \
    copy=cod1ActorPrefixHost; \
} while(0)
    MISMATCH(bsp_epoch,88);
    MISMATCH(placed_cohort,0);
    MISMATCH(placed_count,0);
    MISMATCH(placed_count,COD1_ACTOR_CAPACITY+1);
    MISMATCH(spawner_count,8);
    MISMATCH(module_count,4);
    MISMATCH(construct,NULL);
    MISMATCH(run,NULL);
    MISMATCH(map_certificate.current,Cod1NodeScriptMapCurrent);
    MISMATCH(map_certificate.receipt,41);
    for(unsigned i=0;i<copy.placed_count;++i){
        MISMATCH(placed[i].epoch,88);
        MISMATCH(placed[i].generation,4);
        MISMATCH(placed[i].slot,copy.placed[i].slot+1);
    }
#undef MISMATCH
    cod1ActorPrefix.runComplete=0;
    assert(!G_Cod1PlacedExpressionCohort(&copy));
    cod1ActorPrefix.runComplete=1;
    assert(G_Cod1PlacedExpressionCohort(&copy));
    assert(n==fullReads);
}
static int readers(void){
    GscMapExecutionCertificate a={39,Cod1ActorBspCohortCurrent}, n={87,Cod1NodeScriptMapCurrent};
    assert(!G_Cod1PostCohortReaders(a,n,NULL,Cod1ActorProgramCurrent));
    return G_Cod1PostCohortReaders(a,n,Cod1ActorProgramCurrent,Cod1ActorProgramCurrent);
}

int main(void){
    unsigned records,count,i,first,last,k,tests=0,placed=0,sparse=0;
    while(scanf("%u %u",&records,&count)==2){
        assert(count && count<=COD1_ACTOR_CAPACITY && records>=count && records<=COD1_ACTOR_RECORD_CAPACITY);
        Cod1ClearCohortPlan();
        memset(&cod1ActorPrefix,0,sizeof(cod1ActorPrefix));
        memset(cod1ActorRecordOwners,0,sizeof(cod1ActorRecordOwners));
        memset(cod1PrepassFieldSealed,0,sizeof(cod1PrepassFieldSealed));
        {
            GscMapExecutionCertificate active={39,Cod1ActorBspCohortCurrent};
            cod1ActorPrefix.receipt=39;
            assert(!G_Cod1NativeAnimationCohort(active));
            cod1ActorPrefix.runComplete=1;
            assert(G_Cod1NativeAnimationCohort(active));
            active.current=Cod1NodeScriptMapCurrent;
            assert(!G_Cod1NativeAnimationCohort(active));
            active.current=Cod1ActorBspCohortCurrent;
            active.receipt=40;
            assert(!G_Cod1NativeAnimationCohort(active));
            active.receipt=cod1ActorPrefix.receipt=0;
            assert(!G_Cod1NativeAnimationCohort(active));
            active.receipt=cod1ActorPrefix.receipt=39;
            cod1ActorPrefix.placedRows=cod1ActorPrefix.accountedRows=count;
            assert(!G_Cod1NativeAnimationCohort(active));
        }
        cod1ActorPrefix.prepassReady=cod1AiDomain.sealed=1;
        cod1ActorPrefix.epoch=87;
        cod1ActorPrepassRecords.actors=cod1ActorPrefix.prepassRows=cod1AiDomain.constructorRows=records;
        for(k=0;k<records;++k)cod1ActorRecordOwners[k].state=COD1_RECORD_SPAWNER;
        first=records;last=0;
        for(i=0;i<count;i++){
            cod1ActorBootstrapRow_t *row=cod1ActorPrefix.rows+i;
            Cod1ActorRecordOwner *r;
            assert(scanf("%u",&k)==1 && k<records && !cod1PrepassFieldSealed[k]);
            if(k<first)first=k;
            if(k>last)last=k;
            r=cod1ActorRecordOwners+k;
            cod1PrepassFieldSealed[k]=1;
            r->index=row->actorRecord=k;
            r->ordinal=row->bspOrdinal=11*k+2;
            r->allocation=row->allocationReceipt=103+k;
            r->program=57;r->epoch=87;r->receipt=39;
            r->state=COD1_RECORD_BSP_CONSTRUCTED;
            r->entity=(GscEntityRef){87,136+i,3};
            row->entity=row->lease.entity=r->entity;
            row->lease.serial=42+i;
            row->accounted=row->startupConsumed=1;
            row->stage=COD1_ACTOR_ENTRY_ENTERED;
        }
        cod1ActorPrefixHost=placedHost();
        fullReads=liveReads=0;
        assert(!G_Cod1PlacedExpressionCohort(&cod1ActorPrefixHost));
        assert(!fullReads&&!liveReads);
        assert(Cod1ActorBspCohortCurrent(39) && fullReads==count);
        assert(readers() && liveReads==2);
        for(i=0;i<64;i++)assert(Cod1ActorBspCohortCurrent(39));
        assert(fullReads==count && liveReads==66);
        checkSelection();
        GscMapExecutionCertificate current={39,Cod1ActorBspCohortCurrent}, other={39,Cod1NodeScriptMapCurrent};
        assert(G_Cod1PlacedMapRead(current) && !G_Cod1PlacedMapRead(other));
        current.receipt=40;assert(!G_Cod1PlacedMapRead(current));current.receipt=39;
        assert(!Cod1ActorBspCohortCurrent(40));
        /* A spawner between two placed records also invalidates the saved span. */
        for(k=first;k<=last;k++){
            cod1ActorRecordOwners[k].program++;
            assert(!Cod1CohortPlanCurrent(39));
            assert(!G_Cod1PlacedExpressionCohort(&cod1ActorPrefixHost));
            cod1ActorRecordOwners[k].program--;
            assert(readers());
        }
        for(i=0;i<count;i++){
            cod1ActorBootstrapRow_t *row=cod1ActorPrefix.rows+i;
            k=row->actorRecord;
            cod1ActorRecordOwners[k].allocation++;
            assert(!readers() && !Cod1ActorBspCohortCurrent(39));
            cod1ActorRecordOwners[k].allocation--;
            ++row->entity.generation;
            assert(!readers() && !Cod1ActorBspCohortCurrent(39));
            --row->entity.generation;
            cod1ActorDeletes[i].state=COD1_ACTOR_DELETE_FAILED;
            assert(!G_Cod1PlacedExpressionCohort(&cod1ActorPrefixHost));
            assert(!readers() && !Cod1ActorBspCohortCurrent(39));
            cod1ActorDeletes[i].state=0;
            cod1PrepassFieldSealed[k]=0;
            assert(!G_Cod1PlacedExpressionCohort(&cod1ActorPrefixHost));
            assert(!G_Cod1PlacedMapRead(current));
            assert(!readers() && Cod1ActorBspCohortCurrent(39) && !readers());
            cod1PrepassFieldSealed[k]=1;
            assert(Cod1ActorBspCohortCurrent(39) && readers());
            invalidSlot=row->entity.slot;
            assert(!G_Cod1PlacedExpressionCohort(&cod1ActorPrefixHost));
            assert(!G_Cod1PlacedMapRead(current));
            assert(!readers() && !Cod1ActorBspCohortCurrent(39));
            invalidSlot=0;
            assert(G_Cod1PlacedExpressionCohort(&cod1ActorPrefixHost));
            assert(readers());
        }
        cod1ActorPrefix.epoch++;
        assert(!readers() && !Cod1ActorBspCohortCurrent(39));
        ++tests;
        sparse+=(last-first>=COD1_ACTOR_CAPACITY);
        placed+=count;
    }
    assert(tests);
    printf("PASS COHORT layouts=%u placed=%u spans_over_32=%u reads_per_layout=64\n",tests,placed,sparse);
    return 0;
}
"""


def source():
    records = (ROOT / "src/game/gsc_host/g_cod1_actor_record_owner.inc").read_text(encoding="utf-8")
    records = records[records.index("enum { COD1_RECORD_ALLOCATED"):records.index("static uint64_t cod1ActorRecordSerial")]
    src = (HOST / "g_cod1_actor_bootstrap_host.inc").read_text(encoding="utf-8")
    begin = src.rindex("typedef struct {", 0, src.index("} Cod1CohortPlan;"))
    end = src.index("static int Cod1CohortPlanPrivate(", begin)
    start = src.index("static int Cod1CohortHeader(", end)
    finish = src.index("static int Cod1ActorPrefixAdoptBsp(", start)
    return TEST.replace("/* RECORDS */", records).replace("/* CHECKS */", src[begin:end] + src[start:finish])


def layouts(paths):
    if not paths:
        yield 1, [0]
        yield 91, [2, 33, 35, 44]
        yield 1024, [1023, 0]
        yield 1024, [i * 33 for i in range(32)]
        return
    maps, lookup = campaign_index(paths)
    for name in maps:
        rows = [v for _, v in entity_rows(lookup, name) if v.get(b"classname", b"").lower().startswith(b"actor_")]
        positions = [i for i, row in enumerate(rows) if not int(row.get(b"spawnflags", b"0")) & 1]
        if positions:
            yield len(rows), positions


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--asan", action="store_true")
    parser.add_argument("archives", type=Path, nargs="*")
    args = parser.parse_args()
    jobs = list(layouts(args.archives))
    payload = "".join(" ".join(map(str, (n, len(indices), *indices))) + "\n" for n, indices in jobs)
    cc = Path(shutil.which("cl.exe"))
    with tempfile.TemporaryDirectory(prefix="cohort_") as name:
        work = Path(name)
        (work / "test.c").write_text(source(), encoding="utf-8")
        if args.asan:
            dll = "clang_rt.asan_dynamic-i386.dll"
            shutil.copyfile(cc.parent / dll, work / dll)
        subprocess.run([str(cc), "/nologo", "/O2", "/MT", "/std:c11", "/W3", "/we4013",
                        "/D_CRT_SECURE_NO_WARNINGS", "/I" + str(ROOT / "src/qcommon"),
                        *(["/fsanitize=address", "/Zi"] if args.asan else []),
                        "test.c", "/Fe:test.exe"], cwd=work, check=True, timeout=60)
        result = subprocess.run([work / "test.exe"], cwd=work, input=payload, text=True,
                                stdout=subprocess.PIPE, check=True, timeout=60)
        assert f"PASS COHORT layouts={len(jobs)} placed={sum(len(rows) for _, rows in jobs)} " in result.stdout
        print(result.stdout.strip())


if __name__ == "__main__":
    main()
