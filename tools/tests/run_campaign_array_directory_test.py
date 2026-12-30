"""Compare the indexed and physical VM graph walks with stale links and dead edges."""
import argparse
from pathlib import Path
import subprocess
import tempfile

from run_campaign_vehicle_event_test import ROOT, stage


CHECK = r"""
#include <assert.h>
#include "gsc_fixture.c"

void __cdecl G_Printf(const char *fmt,...){(void)fmt;}
static unsigned seed=2003,checks,hits,stale;
static unsigned sample(void){
    seed=1664525u*seed+1013904223u;
    return seed>>8;
}

typedef struct {
    uint16_t head[GSC_ARRAY_CONTAINER_STORAGE],tail[GSC_ARRAY_CONTAINER_STORAGE];
    uint16_t next[GSC_ARRAY_ENTRY_CAPACITY];
    int owners,entries;
} Directory;
static void capture(Directory *d,const GscRuntime *r){
    memcpy(d->head,r->array_lookup_head,sizeof(d->head));
    memcpy(d->tail,r->array_lookup_tail,sizeof(d->tail));
    memcpy(d->next,r->array_lookup_next,sizeof(d->next));
    d->owners=r->array_lookup_owners;
    d->entries=r->array_lookup_entries;
}
static void verify(GscRuntime*r,int id,int want,int fail){
    ArrayCollection a={0},b;
    Directory d={0},e={0};
    uint32_t root=(uint32_t)id;
    int fast;
    array_collect_reference(r,&a,&root,&r->array_token);
    assert(!a.failed&&a.count==1);
    b=a;
    capture(&d,r);
    fast=array_collect_existing_graph(r,&a);
    capture(&e,r);
    assert(!memcmp(&d,&e,sizeof(d)));
    assert(want<0||fast==want);
    if(fast)hits++;
    else {
        assert(a.count==1&&!a.failed&&a.queue[0]==root&&
               !memcmp(a.marked,b.marked,sizeof(a.marked)));
        array_collect_mark_graph(r,&a);
        capture(&d,r);
        stale++;
    }
    array_collect_mark_graph(r,&b);
    capture(&e,r);
    assert(!memcmp(&d,&e,sizeof(d)));
    assert(a.count==b.count&&a.failed==b.failed&&(!fast||!b.failed));
    assert(fail<0||a.failed==fail);
    assert(!memcmp(a.marked,b.marked,sizeof(a.marked)));
    assert(!memcmp(a.queue,b.queue,(size_t)b.count*sizeof(b.queue[0])));
    checks++;
}
static void entry(GscRuntime*r,int n,int owner,int child){
    ArrayEntry*e=r->array_entries+n;
    e->owner=owner;
    e->value.kind=child?V_ARRAY:V_NUMBER;
    e->value.array=(uint32_t)child;
    e->value.object_token=r->array_token;
}
static void directory(GscRuntime*r,int owners,int entries){
    r->array_count=owners;
    r->array_entry_count=entries;
    array_index_rebuild55(r);
    assert(r->array_lookup_entries==entries&&r->array_lookup_owners==GSC_ARRAY_CONTAINER_STORAGE);
    /* Dense publication narrows this bound while retaining the same head and tail prefix. */
    r->array_lookup_owners=owners;
}
int main(void){
    int n,i;
    GscRuntime*r=calloc(1,sizeof(*r));
    assert(r);
    r->arrays_enabled=r->r238_array_value_cow_enabled=1;
    r->game_array_enabled=1;r->array_token=313;
    directory(r,1,0);verify(r,1,1,0);
    entry(r,0,1,2);entry(r,1,3,1);entry(r,2,2,3);
    entry(r,3,1,2);entry(r,4,1,1);
    directory(r,3,5);
    verify(r,1,1,0);verify(r,2,1,0);
    array_index_rebuild55(r);verify(r,2,0,0);
    verify(r,1,1,0);
    r->array_lookup_next[0]=1;verify(r,1,0,0);
    r->array_lookup_next[3]=3;verify(r,1,0,0);
    r->array_lookup_head[1]=0;verify(r,1,0,0);
    r->array_lookup_head[1]=UINT16_MAX;verify(r,1,0,0);
    r->array_lookup_tail[2]=0;verify(r,3,0,0);
    r->array_lookup_next[0]=5;verify(r,1,0,0);
    r->array_lookup_next[4]=4;verify(r,1,0,0);
    r->array_lookup_entries--;verify(r,2,0,0);
    r->array_lookup_owners--;verify(r,2,0,0);
    r->array_entries[4].owner=3;verify(r,2,0,0);
    r->array_entries[3].value.object_token++;verify(r,1,0,1);
    r->array_entries[3].value.object_token--;
    r->array_entries[4].owner=0;verify(r,2,0,1);
    entry(r,0,1,0);entry(r,1,2,8);
    directory(r,2,2);verify(r,1,1,0);verify(r,2,0,1);
    r->array_lookup_tail[1]=1;verify(r,1,0,0);
    directory(r,2,2);r->array_entries[1].owner=3;verify(r,1,0,1);
    for(n=0;n<4096;n++){
        const int owners=1+(int)(sample()%47);
        const int count=(int)(sample()%201);
        const int id=1+(int)(sample()%owners);
        r->r238_array_value_cow_enabled=(n&1);
        r->game_array_enabled=(n>>1)&1;r->array_token=r->game_array_enabled?17:0;
        for(i=0;i<count;i++)entry(r,i,1+(int)(sample()%owners),
                                   sample()%4?1+(int)(sample()%owners):0);
        directory(r,owners,count);
        verify(r,id,1,0);
        if(!count)continue;
        i=(int)(sample()%count);
        switch(n%7){
        case 0:r->array_lookup_head[id-1]=(uint16_t)(count+1);break;
        case 1:r->array_lookup_next[i]=(uint16_t)(sample()%(count+2));break;
        case 2:r->array_lookup_tail[id-1]=0;break;
        case 3:r->array_entries[i].owner=0;break;
        case 4:r->array_entries[i].owner=1+(int)(sample()%owners);break;
        case 5:r->array_entries[i].value.object_token^=1;break;
        default:r->array_entries[i].value.array=owners+1;break;
        }
        verify(r,id,-1,-1);
    }
    r->r238_array_value_cow_enabled=r->game_array_enabled=1;r->array_token=115;
    for(i=0;i<GSC_ARRAY_ENTRY_CAPACITY;i++)entry(r,i,i%17+1,(i+1)%17+1);
    directory(r,17,GSC_ARRAY_ENTRY_CAPACITY);
    verify(r,17,1,0);
    r->array_lookup_next[GSC_ARRAY_ENTRY_CAPACITY-1]=1;verify(r,17,0,0);
    free(r);
    printf("PASS %u graph checks, %u current and %u fallback\n",checks,hits,stale);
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
        (path / "graph.c").write_text(CHECK, encoding="utf-8")
        flags = ["/Od", "/Zi", "/fsanitize=address"] if args.asan else ["/O2"]
        subprocess.run(["cl", "/nologo", "/W3", "/std:c11", "/MT", "/Gy", "/Gw", *flags,
                        "/D_CRT_SECURE_NO_WARNINGS", "/Isrc/game", "/Isrc/game/cod1_gsc",
                        "/I", ROOT / "src/game", "/I", ROOT / "src/qcommon",
                        "graph.c", "src/game/cod1_gsc/gsc_native_imports.c",
                        "src/game/cod1_gsc/gsc_session.c", "/link", "/opt:ref", "/incremental:no",
                        "/stack:8388608"], cwd=path, check=True)
        subprocess.run([path / "graph.exe"], cwd=path, check=True)


if __name__ == "__main__":
    main()
