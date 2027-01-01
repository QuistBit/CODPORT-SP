"""Exercise ordered reservations in the private campaign VM field arena."""
import argparse
from pathlib import Path
import subprocess
import tempfile

from run_campaign_vehicle_event_test import ROOT, stage


CHECK = r"""
#include <assert.h>
#include "gsc_fixture.c"

void __cdecl G_Printf(const char *fmt,...){(void)fmt;}
static unsigned checks,seed=2003,scanned,skipped;

static unsigned sample(void){
    seed=1664525u*seed+1013904223u;
    return seed;
}
static int earliest(const GscRuntime *r){
    int slow=0,begin=state_fields_search_start(r),fast=begin;
    while(slow<r->state_field_capacity&&r->state_fields[slow].used)++slow;
    assert(0<=begin&&begin<=slow);
    while(fast<r->state_field_capacity&&r->state_fields[fast].used)++fast;
    assert(fast==slow);
    if(!state_fields_indexed(r))assert(!begin);
    checks++;
    scanned+=(unsigned)slow;
    skipped+=(unsigned)begin;
    return fast;
}
static void store(GscRuntime*r,int id,unsigned key){
    StateField q={0};
    Value receiver={0};
    int old=earliest(r);
    assert(id>=0&&id<r->state_field_capacity);
    receiver.kind=q.owner_kind=V_LEVEL;
    q.used=1;
    q.value.kind=key&1?V_ARRAY:V_NUMBER;
    if(q.value.kind==V_ARRAY)q.value.array=1;
    snprintf(q.name,sizeof(q.name),"field%d",id);
    state_field_publish(r,id,&q);
    assert(state_field_index(r,&receiver,q.name)==id);
    if(state_fields_indexed(r))
        assert(((r->field_array_bits[id>>5]>>(id&31))&1u)==(key&1u));
    assert(earliest(r)>=old);
}
static void drop(GscRuntime*r,int id){
    int old=earliest(r);
    assert(id>=0&&id<r->state_field_capacity);
    state_field_erase(r,id);
    assert(earliest(r)==(id<old?id:old));
}
int main(void){
    GscRuntime*r=calloc(1,sizeof(*r));
    int n,cap,copy;
    assert(r);
    r->state_field_limit=GSC_STATE_FIELD_OWNED_LIMIT;
    assert(state_fields_reserve_free(r,1,1));
    cap=r->state_field_capacity;
    assert(cap>=32&&cap<=GSC_STATE_FIELD_OWNED_LIMIT);
    for(n=0;n<cap;n++){
        assert(earliest(r)==n&&state_fields_search_start(r)==n);
        store(r,n,n);
    }
    assert(state_fields_search_start(r)==cap&&earliest(r)==cap);
    if(cap<GSC_STATE_FIELD_OWNED_LIMIT){
        assert(state_fields_reserve_free(r,1,1));
        assert(r->state_field_capacity>cap&&earliest(r)==cap);
        store(r,cap,1);
    }
    drop(r,cap-1);drop(r,7);drop(r,0);drop(r,2);
    store(r,2,1);store(r,0,1);store(r,7,0);
    assert(earliest(r)==cap-1);
    /* The scalar assignment path just checked the complete gap. */
    n=earliest(r);
    if(state_fields_indexed(r))r->field_dense_prefix=n;
    store(r,n,1);
    for(n=0;n<12000;n++){
        int id=(int)(sample()%(unsigned)r->state_field_capacity);
        switch(sample()>>29){
        case 0:case 1:case 2:drop(r,id);break;
        case 3:case 4:store(r,id,sample());break;
        default:{
            int gap=earliest(r);
            if(gap==r->state_field_capacity)break;
            if(state_fields_indexed(r))r->field_dense_prefix=gap;
            store(r,gap,sample());break;
        }}
    }
    assert(state_fields_indexed(r));
    copy=r->field_dense_prefix;
    r->field_dense_prefix=-1;assert(!state_fields_search_start(r));
    r->field_dense_prefix=r->state_field_capacity+1;assert(!state_fields_search_start(r));
    r->field_dense_prefix=copy;earliest(r);
    /* Simulate a lost directory, then arena replacement. */
    r->field_index_end_plus1=0;
    drop(r,0);assert(earliest(r)==0&&state_fields_search_start(r)==0);
    store(r,0,0);assert(!state_fields_indexed(r));
    r->state_field_scan_end_plus1=0;
    assert(!state_fields_search_start(r));
    state_fields_release(r);
    assert(!r->state_fields&&!state_fields_search_start(r));
    assert(state_fields_reserve_free(r,3,1));
    assert(!state_fields_search_start(r)&&!earliest(r));
    store(r,2,0);store(r,1,1);store(r,0,0);
    assert(earliest(r)==3&&state_fields_search_start(r)<=3);
    /* Grow past both battle-sized boundaries. Reuse an older slot
     * while keeping the original keys and the highest one intact. */
    {
        Value level={0};level.kind=V_LEVEL;
        assert(r->state_field_capacity==GSC_STATE_FIELD_CAPACITY);
        assert(state_fields_reserve_free(r,8192-3,1)&&r->state_field_capacity==8192);
        store(r,8191,1);
        assert(state_fields_reserve_free(r,8192,1)&&r->state_field_capacity==16384);
        store(r,8192,0);
        assert(state_field_index(r,&level,"field8191")==8191);
        assert(state_fields_reserve_free(r,16384,1)&&r->state_field_capacity==32768);
        store(r,32767,1);
        assert(state_fields_indexed(r)&&state_field_index(r,&level,"field8192")==8192);
        assert(state_field_index(r,&level,"field0")==0);
        assert(state_fields_can_fit(r,32768-6)&&!state_fields_can_fit(r,32768-5));
        drop(r,8191);assert(state_field_index(r,&level,"field8191")==-1);
        store(r,8191,0);
        assert(state_field_index(r,&level,"field32767")==32767&&earliest(r)==3);
    }
    assert(scanned&&skipped&&skipped<=scanned);
    state_fields_release(r);
    assert(!r->error[0]);
    free(r);
    printf("PASS %u ordered checks, %u of %u occupied slots skipped\n",checks,skipped,scanned);
    return 0;
}
"""


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--asan", action="store_true")
    args = parser.parse_args()
    with tempfile.TemporaryDirectory() as temp:
        path = Path(temp)
        stage(path)
        (path / "slots.c").write_text(CHECK, encoding="utf-8")
        flags = ["/Od", "/Zi", "/fsanitize=address"] if args.asan else ["/O2"]
        subprocess.run(["cl", "/nologo", "/W3", "/std:c11", "/MT", "/Gy", "/Gw", *flags,
                        "/D_CRT_SECURE_NO_WARNINGS", "/Isrc/game", "/Isrc/game/cod1_gsc",
                        "/I", ROOT / "src/game", "/I", ROOT / "src/qcommon",
                        "slots.c", "src/game/cod1_gsc/gsc_native_imports.c",
                        "src/game/cod1_gsc/gsc_session.c", "/link", "/opt:ref", "/incremental:no",
                        "/stack:8388608"], cwd=path, check=True)
        subprocess.run([path / "slots.exe"], cwd=path, check=True)


if __name__ == "__main__":
    main()
