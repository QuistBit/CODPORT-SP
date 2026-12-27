"""Exercise campaign VM array validation and identity compaction on Win32."""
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
static int rootPasses;
#include "gsc_fixture.c"
void G_Printf(const char*fmt,...) {(void)fmt;}

enum { N=128 };
static GscRuntime v;
static GscProgram program;
static StateField states[N];
static ResultsTask result;
static ArrayEntry saved[2*N];

static void reference(Value *p,unsigned id){
    p->kind=V_ARRAY;p->array=id;p->object_token=v.array_token;
}
static void reset(void){
    int i;
    rootPasses=0;
    memset(&v,0,sizeof(v));memset(states,0,sizeof(states));memset(&result,0,sizeof(result));
    v.program=&program;
    v.arrays_enabled=v.r238_array_value_cow_enabled=v.game_array_enabled=1;v.array_token=17;
    v.state_fields=states;v.state_field_capacity=N;
    v.array_count=N;v.array_entry_count=2*N;
    for(i=0;i<N;i++){
        v.arrays[i].count=2;v.arrays[i].numeric_count=2;
        v.array_entries[i].owner=v.array_entries[i+N].owner=i+1;
        v.array_entries[i].key.kind=v.array_entries[i+N].key.kind=V_NUMBER;
        v.array_entries[i+N].key.number=1;
        reference(&v.array_entries[i].value,i+1);
        v.array_entries[i+N].value.kind=V_NUMBER;v.array_entries[i+N].value.number=(float)(i+1);
    }
    array_index_rebuild55(&v);
}
static void check_identity(void){
    int i;
    reset();
    reference(&v.game_array_root,1);
    for(i=0;i<N;i++)reference(&v.array_entries[i].value,1+(i+1)%N);
    memcpy(saved,v.array_entries,sizeof(saved));
    v.array_lookup_entries=0;v.array_lookup_head[0]=0;
    assert(array_collect_safe_point(&v));
    assert(rootPasses==1&&v.array_count==N&&v.array_entry_count==2*N);
    assert(v.array_lookup_entries==2*N&&v.array_lookup_head[0]==1);
    assert(!memcmp(saved,v.array_entries,sizeof(saved)));
    assert(array_collect_safe_point(&v)&&rootPasses==2);
}
static void check_tail(void){
    int i;
    reset();
    for(i=0;i<5;i++){states[i].used=1;reference(&states[i].value,i+1);}
    assert(array_collect_safe_point(&v));
    assert(rootPasses==1&&v.array_count==5&&v.array_entry_count==10);
    for(i=0;i<5;i++){
        assert(states[i].value.array==(unsigned)i+1);
        assert(v.array_entries[i].value.array==(unsigned)i+1);
        assert(v.array_entries[5+i].value.number==i+1);
        assert(v.array_lookup_head[i]==i+1&&v.array_lookup_tail[i]==i+6);
    }
    assert(!v.array_entries[10].owner&&!v.arrays[5].count);
    reset();assert(array_collect_safe_point(&v)&&rootPasses==1);
    assert(!v.array_count&&!v.array_entry_count&&!v.array_lookup_entries);
}
static void check_move(void){
    Task*t;
    reset();t=v.tasks;
    v.task_count=1;t->status=TASK_SLEEP;t->depth=1;t->results=&result;
    states[0].used=1;reference(&states[0].value,4);
    reference(&v.game_array_root,4);
    reference(&t->frames[0].self,9);
    result.pending[0].active=1;reference(&result.pending[0].args[0],N);
    reference(&v.array_entries[3].value,9);
    assert(array_collect_safe_point(&v));
    assert(rootPasses==2&&v.array_count==3&&v.array_entry_count==6);
    assert(v.game_array_root.array==1&&states[0].value.array==1);
    assert(t->frames[0].self.array==2&&result.pending[0].args[0].array==3);
    assert(v.array_entries[0].owner==1&&v.array_entries[0].value.array==2);
    assert(v.array_entries[5].owner==3&&v.array_entries[5].value.number==N);
}
static void check_invalid(void){
    int i;
    for(i=0;i<4;i++){
        reset();
        if(i!=3)reference(&v.game_array_root,1);
        if(i==0)v.game_array_root.object_token++;
        if(i==1)v.array_entries[0].value.object_token++;
        if(i>=2)v.array_entries[N-1].owner=N+1;
        memcpy(saved,v.array_entries,sizeof(saved));
        assert(!array_collect_safe_point(&v)&&v.error[0]);
        assert(strstr(v.error,i==3?"entry owner invalid":"root invalid"));
        assert(rootPasses==1&&v.array_count==N&&v.array_entry_count==2*N);
        assert(!memcmp(saved,v.array_entries,sizeof(saved)));
    }
    reset();v.task_count=1;v.tasks[0].host_entry_pins=1;
    assert(array_collect_safe_point(&v)&&!rootPasses&&v.array_count==N);
}
int main(void){
    check_identity();check_tail();check_move();check_invalid();
    puts("PASS array roots identity tail compaction sparse remap validation pins");return 0;
}
"""


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--asan", action="store_true")
    args = parser.parse_args()
    with tempfile.TemporaryDirectory() as work:
        path = Path(work)
        stage(path)
        # Observe actual root walks in this temporary test translation unit.
        unit = path / "src/game/cod1_gsc/gsc_vm_array_collect.inc"
        code = unit.read_text(encoding="utf-8")
        site = "static void array_collect_roots(GscRuntime *r,ArrayCollection *c) {"
        if code.count(site) != 1:
            raise RuntimeError("array root walker changed")
        unit.write_text(code.replace(site, site + "\n    ++rootPasses;"), encoding="utf-8")
        (path / "arrays.c").write_text(TEST, encoding="utf-8")
        flags = ["/Od", "/Zi", "/fsanitize=address"] if args.asan else ["/O2"]
        subprocess.run(["cl", "/nologo", "/W3", "/MT", "/std:c11", "/Gy", "/Gw", *flags,
                        "/D_CRT_SECURE_NO_WARNINGS", "/Isrc/game", "/Isrc/game/cod1_gsc",
                        "arrays.c", "src/game/cod1_gsc/gsc_session.c", "src/game/cod1_gsc/gsc_native_imports.c",
                        "/link", "/opt:ref", "/incremental:no", "/stack:8388608"], cwd=path, check=True)
        subprocess.run([path / "arrays.exe"], cwd=path, check=True)


if __name__ == "__main__":
    main()
