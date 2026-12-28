#!/usr/bin/env python3
"""Measure the two large DropActorScope equality checks on Windows x86.

Run in an MSVC x86 developer shell after run_campaign_actor_drop_reader_test.py
has passed with and without --asan. Use --out FILE for a new JSON result.

This is a CPU microbenchmark. It uses the actual DropActorScope, the production
comparison header and the controlled lease, weapon and eight-entity world of
the functional test. It does not measure a server tick or a GSC call chain.
The third implementation invokes SSE2 directly for comparison on the current
CPU. It does not emulate a different CPU or a translation layer.
"""
import argparse
import hashlib
import json
import math
import os
from pathlib import Path
import shutil
import statistics
import subprocess
import tempfile

import run_campaign_actor_drop_reader_test as fixture
from run_actor_eye_query_test import function
from run_campaign_vehicle_event_test import CAMPAIGN, ROOT


FACTORY = CAMPAIGN / "src/game/gsc_host/g_cod1_actor_drop_factory.inc"
HEADER = ROOT / "src/qcommon/cod1_exact_bytes_r242.h"
FLAGS = ["/nologo", "/std:c11", "/W3", "/O2", "/Ob2", "/MT", "/arch:SSE2", "/Oy-", "/fp:precise"]
CASES = ("equal", "record-first", "record-middle", "record-last",
         "body-first", "body-middle", "body-last")


def require(ok, message):
    if not ok:
        raise ValueError(message)


def once(text, key, replacement):
    require(text.count(key) == 1, "source changed at " + key)
    return text.replace(key, replacement)


def reference(scope):
    # Reconstruct the old single short-circuit expression over the same
    # spans. Refuse an unexpected lease or reader layout.
    first = scope.index(" if(cod1ActorDrop.cancelled||")
    stop = scope.index(" if(!ActorGoalBuffers(cod1ActorDrop.borrowed,", first)
    limit = scope[first:stop]
    for member in ("record", "body"):
        limit = once(limit, "!R242ExactATRBytesEqual(&cod1ActorDrop." + member,
                     "memcmp(&cod1ActorDrop." + member)
    limit = "".join(line.strip() for line in limit.splitlines() if not line.strip().startswith("/*"))
    limit = once(limit, ")return 0;if(memcmp(", "||memcmp(")
    require(limit.count("return 0;") == 1 and limit.count("memcmp(") == 3, "unexpected reference checks")
    return scope[:first] + " " + limit + "\n" + scope[stop:]


def variant(scope, name):
    return once(scope, "static int DropActorScope(", "__declspec(noinline) static int " + name + "(")


def sha(text):
    return hashlib.sha256(text.encode("utf-8")).hexdigest()


def source():
    code = FACTORY.read_text(encoding="utf-8")
    # Specialize the exact reader to its regular standalone, no-coverage call.
    actual = once(function(code, "static int DropActorScopeRead("),
                  "static int DropActorScopeRead(int *covered){",
                  "static int DropActorScope(void){int *covered=NULL;")
    require(actual.count("R242ExactATRBytesEqual(") == 2, "expected two vector comparisons")
    previous = reference(actual)
    sse = actual.replace("R242ExactATRBytesEqual(", "R242ExactSSEBytesEqual(")
    # Consecutive Actor and entity images vary alignment by their actual
    # strides. Place the one queued weapon beyond the four tested owners.
    world = fixture.GAME[:fixture.GAME.index("static int G_Cod1EntityCollectionReady(")]
    world = once(world, "cod1Actors[1]", "cod1Actors[4]")
    world = once(world, "lease->entity=*owner;lease->serial=4;",
                 "lease->entity=*owner;lease->actorIndex=indexNow;lease->serial=4;")
    world = once(world, "owner->slot==3&&G_Cod1EntitySameAllocation(owner)",
                 "G_Cod1EntitySameAllocation(owner)")
    world = once(world, "row->ref.slot==5", "row->ref.slot==6")
    world += code[code.index("static struct {\n int(*callerCurrent)"):code.index("static int DropActorStorage(")]
    world += function(code, "static int DropActorQueueCovered(")
    world += variant(previous, "scope_old") + variant(actual, "scope_new") + variant(sse, "scope_sse")
    harness = PREFIX + world + BENCH
    inputs = dict(factory=sha(code), fixture=sha(fixture.GAME), scope=sha(actual), reference=sha(previous),
                  header=hashlib.sha256(HEADER.read_bytes()).hexdigest(), harness=sha(harness))
    return harness, inputs


PREFIX = r'''
#define WIN32_LEAN_AND_MEAN
#define _CRT_SECURE_NO_WARNINGS
#include <windows.h>
#include <stdint.h>
#include <stdio.h>
#include <stdlib.h>
#include <assert.h>
#include <string.h>
#include "cod1_exact_bytes_r242.h"

#if !defined(_M_IX86) || !C1EXACT242_VECTOR_PATH || defined(NDEBUG)
#error checked x86 SSE2 build required
#endif
enum {MAX_GENTITIES=32};
typedef struct {uint64_t epoch;uint32_t slot,generation;} GscEntityRef;
static uint32_t cod1EntityGeneration[MAX_GENTITIES];
static unsigned indexNow;
static int G_Cod1EntitySameAllocation(const GscEntityRef *ref){
    return ref->epoch==7&&ref->slot<MAX_GENTITIES&&ref->generation==cod1EntityGeneration[ref->slot];
}
static int state_ref_equal(const GscEntityRef *a,const GscEntityRef *b){
    return a->epoch==b->epoch&&a->slot==b->slot&&a->generation==b->generation;
}
'''

BENCH = r'''
typedef int (*ScopeFn)(void);
enum { ROUNDS=18, REPEATS=384 };
static int current(void *u){return !!u;}
static const unsigned slots[4]={2,3,4,5};
static GscEntityRef owner;
static void prepare(unsigned lane){
    unsigned i,slot=slots[lane];
    static const char name[]="active_weapon",hand[]="right";
    unsigned char *body;
    level.time=4100;level.num_entities=8;
    memset(g_entities,0,sizeof(g_entities));memset(&cod1ActorDrop,0,sizeof(cod1ActorDrop));
    g_entities[6].inuse=g_entities[6].cod1DroppedAmmo=1;
    bg_numItems=MAX_ITEMS;g_entities[6].item=bg_itemlist;g_entities[6].s.eType=ET_ITEM;
    cod1EntityGeneration[6]=12;cod1Drops.rows[6].ref=(GscEntityRef){7,6,12};
    cod1ActorDrop.active=1;cod1ActorDrop.now=level.time;
    cod1ActorDrop.epoch=cod1Drops.epoch=7;
    cod1ActorDrop.key=cod1Drops.key=5;
    cod1ActorDrop.current=cod1Drops.current=current;
    cod1ActorDrop.user=cod1Drops.user=&owner;
    indexNow=lane;owner=(GscEntityRef){7,slot,8};cod1EntityGeneration[slot]=8;
    cod1ActorDrop.actor=owner;cod1ActorDrop.borrowed=&owner;
    cod1ActorDrop.lease.entity=owner;cod1ActorDrop.lease.actorIndex=lane;cod1ActorDrop.lease.serial=4;
    cod1ActorDrop.cwIndex=1;cod1ActorDrop.definitionHash=weapon.hash=11;
    cod1ActorDrop.nameSource=name;cod1ActorDrop.handSource=hand;
    strcpy(cod1ActorDrop.name,name);cod1ActorDrop.nameBytes=sizeof(name);
    strcpy(cod1ActorDrop.hand,hand);cod1ActorDrop.handBytes=sizeof(hand);
    for(i=0;i<sizeof(cod1Actors[lane]);++i)cod1Actors[lane].image[i]=(unsigned char)(149*i+lane+31);
    body=(unsigned char*)&g_entities[slot];
    for(i=sizeof(gentity_t)-sizeof(g_entities[slot].tail);i<sizeof(gentity_t);++i)
        body[i]=(unsigned char)(i*97+53);
    cod1ActorDrop.body=g_entities[slot];cod1ActorDrop.record=cod1Actors[lane];
}
static unsigned char *change(unsigned which){
    size_t i,n=which<4?sizeof(cod1ActorRecord_t):sizeof(gentity_t);
    unsigned char *p;
    if(!which)return NULL;
    p=which<4?(unsigned char*)&cod1Actors[indexNow]:(unsigned char*)&g_entities[slots[indexNow]];
    i=(which-1)%3;
    return p+(i==0?0:i==1?n/2:n-1);
}
static __declspec(noinline) long long timed(ScopeFn fn,int expect){
    int i,actors,queues;unsigned sum=0;
    LARGE_INTEGER a,b;
    ScopeFn volatile dispatch=fn;
    for(i=0;i<12;i++)assert(dispatch()==expect);
    actors=actor_reads;queues=queue_reads;
    assert(QueryPerformanceCounter(&a));
    for(i=0;i<REPEATS;i++)sum+=dispatch();
    assert(QueryPerformanceCounter(&b));
    assert(sum==REPEATS*(unsigned)expect&&actor_reads-actors==REPEATS);
    assert(queue_reads-queues==REPEATS*expect&&b.QuadPart>a.QuadPart);
    return b.QuadPart-a.QuadPart;
}
int main(void){
    static const unsigned order[6][3]={{0,1,2},{1,2,0},{2,0,1},{2,1,0},{1,0,2},{0,2,1}};
    ScopeFn functions[3]={scope_old,scope_new,scope_sse};
    LARGE_INTEGER fq;
    unsigned r,k,l,j,which;
    _set_abort_behavior(0,_WRITE_ABORT_MSG|_CALL_REPORTFAULT);_set_error_mode(_OUT_TO_STDERR);
    assert(QueryPerformanceFrequency(&fq));
    printf("setup %lld %d %d %d %u %u\n",fq.QuadPart,R325_HasAvx2(),ROUNDS,REPEATS,
           (unsigned)sizeof(cod1ActorRecord_t),(unsigned)sizeof(gentity_t));
    for(l=0;l<4;l++){
        prepare(l);
        printf("align %u %u %u %u %u\n",l,(uintptr_t)&cod1ActorDrop.record&31u,
              (uintptr_t)&cod1Actors[l]&31u,(uintptr_t)&cod1ActorDrop.body&31u,(uintptr_t)&g_entities[slots[l]]&31u);
    }
    for(r=0;r<ROUNDS;r++)for(k=0;k<7;k++)for(l=0;l<4;l++){
        long long clocks[3]={0};
        unsigned char *p;
        unsigned lane=(l+r)%4;which=(k+r)%7;
        prepare(lane);p=change(which);
        if(p)*p^=0x80;
        for(j=0;j<3;j++){
            unsigned index=order[(r+which+lane)%6][j];
            clocks[index]=timed(functions[index],!which);
        }
        if(p)*p^=0x80;
        for(j=0;j<3;j++)assert(functions[j]()==1);
        printf("row %u %u %u %lld %lld %lld\n",r,which,lane,clocks[0],clocks[1],clocks[2]);
    }
    printf("checked %d %d\n",actor_reads,queue_reads);return 0;
}
'''


def receipt(output):
    lines = output.splitlines()
    require(len(lines) >= 6 and lines[0].startswith("setup ") and lines[-1].startswith("checked "),
            "incomplete measurement")
    hz, avx, rounds, count, record, entity = map(int, lines[0].split()[1:])
    require(hz > 0 and avx in (0, 1) and rounds == 18 and count == 384 and
            (record, entity) == (14536, 3128), "unexpected timing shape")
    layout = []
    for lane, line in enumerate(lines[1:5]):
        tag, index, *addresses = line.split()
        row = list(map(int, addresses))
        require(tag == "align" and int(index) == lane and len(row) == 4 and
                all(0 <= v < 32 for v in row), "invalid image alignment")
        layout.append(row)
    require(all(len({a[k] for a in layout}) == 4 for k in (1, 3)), "incomplete live image alignments")
    rows = {}
    for line in lines[5:-1]:
        tag, *values = line.split()
        r, case, lane, a, b, c = map(int, values)
        key = (r, case, lane)
        require(tag == "row" and key not in rows and 0 <= r < rounds and 0 <= case < len(CASES)
                and 0 <= lane < 4 and min(a, b, c) > 0, "invalid or repeated measurement")
        rows[key] = (a, b, c)
    require(len(rows) == len(CASES) * rounds * 4, "incomplete measurement matrix")
    leases, queued = map(int, lines[-1].split()[1:])
    # Twelve warm-up calls and a restoration check per lane. Only a
    # completely equal image reaches the live weapon queue in a timed batch.
    require(leases == rounds * len(CASES) * 4 * 3 * (count + 13) and
            queued == rounds * 4 * 3 * (count + 12 + len(CASES)), "unexpected owner or queue coverage")
    return dict(hz=hz, backend="AVX2" if avx else "SSE2", rounds=rounds, iterations_per_lane=count,
                record_bytes=record, entity_bytes=entity, image_alignments_mod32=layout), rows


def summary(outputs):
    def stats(values):
        return dict(median_ns=round(statistics.median(values), 3),
                    p95_ns=round(sorted(values)[math.ceil(.95 * len(values)) - 1], 3))

    setup = None
    samples = {key: [] for key in CASES}
    raw = []
    for trial, output in enumerate(outputs):
        info, rows = receipt(output)
        require(not setup or setup == info, "configuration changed between trials")
        setup = info
        raw.extend([trial, *key, *row] for key, row in sorted(rows.items()))
        divisor = setup["hz"] * setup["iterations_per_lane"] * 4
        for r in range(info["rounds"]):
            for case, key in enumerate(CASES):
                lanes = [rows[r, case, lane] for lane in range(4)]
                samples[key].append([sum(column) * 1e9 / divisor for column in zip(*lanes)])
    require(setup, "empty timing series")
    results = {}
    for key, pairs in samples.items():
        old, selected, sse = zip(*pairs)
        delta = [a - b for a, b, _ in pairs]
        pct = [100 * (a - b) / a for a, b, _ in pairs]
        results[key] = dict(pairs=len(pairs), memcmp=stats(old), exact=stats(selected), sse2_direct=stats(sse),
                            median_ns_saved=round(statistics.median(delta), 3),
                            median_pct_saved=round(statistics.median(pct), 3),
                            faster_pairs=sum(n > 0 for n in delta))
    return dict(schema="actor-drop-scope-qpc-v1", setup=setup, cases=CASES,
                sample="Mean ns per call across four alignments per round. All six orders, three rounds per order.",
                raw_columns=["trial", "round", "case", "lane", "memcmp_ticks", "exact_ticks", "sse2_ticks"],
                raw_qpc=raw, results=results)


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--out", type=Path, required=True, help="new JSON report")
    parser.add_argument("--trials", type=int, default=3, help="number of separate runs of the same executable")
    args = parser.parse_args()
    require(args.trials > 0 and not args.out.exists(), "positive trial count and new report path required")
    compiler = shutil.which("cl")
    require(compiler and os.environ.get("VSCMD_ARG_TGT_ARCH") == "x86", "use an MSVC x86 shell")
    require(not any(os.environ.get(k) for k in ("CL", "_CL_", "LINK", "_LINK_")), "unexpected build flags")
    harness, hashes = source()
    hashes["compiler"] = hashlib.sha256(Path(compiler).read_bytes()).hexdigest()
    with tempfile.TemporaryDirectory() as work:
        directory = Path(work)
        (directory / "scope.c").write_bytes(harness.encode("utf-8"))
        subprocess.run([compiler, *FLAGS, "/I" + str(HEADER.parent), "scope.c", "/link", "/incremental:no"],
                       check=True, cwd=directory)
        exe = directory / "scope.exe"
        hashes["executable"] = hashlib.sha256(exe.read_bytes()).hexdigest()
        report = summary(subprocess.check_output([exe], cwd=directory, timeout=60).decode("ascii")
                         for _ in range(args.trials))
    report.update(platform="windows-x86", flags=FLAGS, sha256=hashes, trials=args.trials,
                  scope="Controlled DropActorScope CPU fixture. No campaign, GSC, frame or server timing.")
    with args.out.open("x", encoding="utf-8") as f:
        json.dump(report, f, indent=2, allow_nan=False)
        f.write("\n")
    for case, row in report["results"].items():
        print(case, row["memcmp"]["median_ns"], "->", row["exact"]["median_ns"], "ns,",
              row["median_pct_saved"], "% paired reduction,", row["faster_pairs"], "/", row["pairs"])


if __name__ == "__main__":
    main()
