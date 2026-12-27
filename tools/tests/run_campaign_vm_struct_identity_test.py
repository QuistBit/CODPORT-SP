"""Check campaign spawnstruct identity, event routing and WORLD on the x86 VM."""
import argparse
from pathlib import Path
import subprocess
import tempfile

from run_campaign_vehicle_event_test import stage


TEST = r"""
#include <assert.h>
#include <stdio.h>
#include <stdint.h>
#include <string.h>
#include "gsc_fixture.c"

void G_Printf(const char*fmt,...) {(void)fmt;}

static GscRuntime v;
static GscProgram program;
static StateField states[4];
static Task waiter;

static void reset(int flags) {
    memset(&v,0,sizeof(v));
    memset(&waiter,0,sizeof(waiter));
    memset(states,0,sizeof(states));
    program.carbine_items_selected=0;
    v.program=&program;
    v.structs_enabled=v.arrays_enabled=v.state_enabled=1;
    v.array_token=17;
    v.expand_map_tasks=!!(flags&1);
    v.lifetime_enabled=!!(flags&2);
    v.r237_frame_buckets_enabled=!!(flags&4);
    v.r243_thread_start_enabled=!!(flags&8);
    v.r238_array_value_cow_enabled=!!(flags&16);
    v.state_fields=states;
    v.state_field_capacity=v.state_field_limit=4;
}

static int issue(Value *p) {
    return struct_call(&v,NULL,0,264,p);
}

static void profiles(void) {
    Value value,unchanged;
    int mask;
    for(mask=0;mask<31;mask++) {
        reset(mask);
        v.struct_count=GSC_STRUCT_CAPACITY-1;
        assert(issue(&value) && value.object==GSC_STRUCT_CAPACITY);
        unchanged=value;
        assert(!issue(&value) && v.struct_count==GSC_STRUCT_CAPACITY);
        assert(!memcmp(&value,&unchanged,sizeof(value)));
        assert(strstr(v.error,"structure object limit"));
    }
    reset(4);
    program.carbine_items_selected=1;
    v.struct_count=GSC_STRUCT_CAPACITY;
    assert(issue(&value) && value.object==GSC_STRUCT_CAPACITY+1);
}

static void long_map(void) {
    Value early,wrapped,latest,out,world,replacement,foreign;
    VmEventSource first,other;
    unsigned n;
    reset(31);
    assert(issue(&early) && early.object==1);
    first=event_source(NULL,early.object);
    event_store_waiter(&waiter,&first);
    strcpy(waiter.event,"finish");
    waiter.status=TASK_EVENT;
    for(n=2;n<=65537;n++) {
        if(!issue(&latest)) {
            fprintf(stderr,"issue=%u failed: %s\n",n,v.error);
            assert(0);
        }
        assert(latest.object==n && struct_value_valid(&v,&latest));
        other=event_source(NULL,n);
        assert(!payload_matches_source(&waiter,&other,"finish"));
        if(n==257)wrapped=latest;
    }
    assert(payload_matches_source(&waiter,&first,"finish"));
    assert(v.state_fields==states && !states[0].used && v.state_field_capacity==4);
    assert(struct_value_valid(&v,&early));
    assert(object_reference_compare(&v,T_EQ,&early,&wrapped,1,&out)&&!out.number);
    foreign=wrapped;foreign.object_token++;
    assert(!struct_value_valid(&v,&foreign));
    assert(!struct_identity_valid(&v,65538,v.array_token));
    assert(state_field_write(&v,&early,"signal",&latest,1));
    assert(state_field_write(&v,&wrapped,"signal",&early,1));
    assert(state_field_write(&v,&latest,"signal",&wrapped,1));
    assert(state_field_read(&v,&early,"signal",1,&out)&&out.object==65537);
    assert(state_field_read(&v,&wrapped,"signal",1,&out)&&out.object==1);
    assert(state_field_read(&v,&latest,"signal",1,&out)&&out.object==257);
    assert(world_object(&v,67,&world) && world.object==UINT32_MAX);
    world_directory_retire(&v);
    assert(world_object(&v,67,&replacement) && replacement.object==UINT32_MAX-1);
    assert(struct_value_valid(&v,&world) && world_handle(&v,world.object));
    assert(!world_handle(&v,latest.object));
    assert(state_field_write(&v,&latest,"last",&early,1));
    assert(!state_field_write(&v,&latest,"overflow",&early,1));
    assert(v.state_field_capacity==4 && v.state_fields==states);
}

static void collision(void) {
    Value front,back,prior;
    reset(31);
    v.struct_count=UINT32_MAX-2;
    assert(world_object(&v,123,&back) && back.object==UINT32_MAX);
    assert(issue(&front) && front.object==UINT32_MAX-1);
    assert(!world_handle(&v,front.object) && world_handle(&v,back.object));
    assert(world_object(&v,123,&prior) && prior.object==back.object);
    world_directory_retire(&v);
    assert(!world_object(&v,123,&prior) && v.world_issued==1 && prior.object==back.object);
    assert(!issue(&prior) && prior.object==back.object && v.struct_count==UINT32_MAX-1);
    reset(31);
    v.struct_count=UINT32_MAX-1;
    assert(issue(&front) && front.object==UINT32_MAX);
    assert(!issue(&front) && v.struct_count==UINT32_MAX && front.object==UINT32_MAX);
}

int main(void) {
    profiles();long_map();collision();
    puts("PASS 65537 identities, waiter, token, fields, 31 bounded profiles, legacy campaign and WORLD");
    return 0;
}
"""


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--asan", action="store_true")
    args = parser.parse_args()
    with tempfile.TemporaryDirectory() as work:
        path = Path(work)
        stage(path)
        (path / "structures.c").write_text(TEST, encoding="utf-8")
        flags = ["/Od", "/Zi", "/fsanitize=address"] if args.asan else ["/O2"]
        subprocess.run(["cl", "/nologo", "/W3", "/MT", "/std:c11", "/Gy", "/Gw", *flags,
                        "/D_CRT_SECURE_NO_WARNINGS", "/Isrc/game", "/Isrc/game/cod1_gsc",
                        "structures.c", "src/game/cod1_gsc/gsc_session.c", "src/game/cod1_gsc/gsc_native_imports.c",
                        "/link", "/opt:ref", "/incremental:no", "/stack:8388608"], cwd=path, check=True)
        subprocess.run([path / "structures.exe"], cwd=path, check=True)


if __name__ == "__main__":
    main()
