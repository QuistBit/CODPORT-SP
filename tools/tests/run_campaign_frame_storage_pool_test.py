"""Exercise private classic frame reuse on return, retirement and injected allocators."""
import argparse
from pathlib import Path
import subprocess
import tempfile

from run_campaign_vehicle_event_test import ROOT, stage


CHECK = r"""
#include <assert.h>
#ifdef FRAME_HOOK
#include <stdlib.h>
static void *hook_calloc(size_t count,size_t size){return calloc(count,size);}
#define GSC_RUNTIME_CALLOC hook_calloc
#endif
#include "gsc_fixture.c"

void __cdecl G_Printf(const char *fmt,...){(void)fmt;}

static void selection(GscRuntime *r,Task *t){
    r->expand_map_tasks=r->lifetime_enabled=r->r237_frame_buckets_enabled=1;
    r->r243_thread_start_enabled=r->r238_array_value_cow_enabled=1;
    r->native_readonly_scan=r->map_actor_animations_enabled=1;
    r->executing_task=t;
    t->serial=1;t->status=TASK_READY;
    assert(classic_frame_lane(r,t));
}
static void exercise(GscRuntime *r,Task *t,int pass){
    ClassicFrameStorage *base[MAX_FRAMES+1];
    static const ClassicFrameStorage zero;
    int i,k;
#ifdef FRAME_HOOK
    const int limit=1;
#else
    const int limit=MAX_FRAMES;
#endif
    assert(!r->classic_extra_count&&!r->classic_spare);
    for(i=0;i<=limit;i++){
        Frame *f=&t->frames[0];
        base[i]=calloc(1,sizeof(*base[i]));
        assert(base[i]);
        f->classic=base[i];
        f->allocation=(uint64_t)i+1;
        f->local_count=pass?(i+pass)%(MAX_LOCALS+1):MAX_LOCALS;
        f->loop_count=pass?0:MAX_CONTROL_DEPTH;
        memset(base[i]->locals,0x6a,f->local_count*sizeof(base[i]->locals[0]));
        memset(base[i]->loops,0x7d,sizeof(base[i]->loops));
        assert(classic_frame_full(r)==(i==limit));
        classic_frame_finish(r,t,f);
        if(i==limit){
            assert(f->classic==base[i]&&!classic_frames_private(r,base[i],sizeof(*base[i])));
            f->classic=NULL;
            free(base[i]);
            break;
        }
        assert(!f->classic&&r->classic_spare==base[i]&&(int)r->classic_extra_count==i);
        for(k=0;k<=i;k++){
            assert(!memcmp(base[k],&zero,sizeof(zero)));
            assert(classic_frames_private(r,base[k],1));
            assert(classic_frames_private(r,(const char*)base[k]+sizeof(*base[k])-1,1));
            assert(runtime_private_before_stack(r,base[k],1));
        }
    }
    for(i=limit-1;i>=0;i--){
        ClassicFrameStorage *slot=classic_frame_take(r);
        assert(slot==base[i]&&!memcmp(slot,&zero,sizeof(zero)));
        assert(!classic_frames_private(r,slot,sizeof(*slot)));
        for(k=0;k<i;k++)assert(classic_frames_private(r,base[k],sizeof(*slot)));
        free(slot);
    }
    assert(!r->classic_spare&&!r->classic_extra_count);
    for(i=0;i<MAX_FRAMES-1;i++)assert(!r->classic_extra[i]);
}
int main(void){
    GscRuntime *r=calloc(1,sizeof(*r));Task *t=calloc(1,sizeof(*t));
    int pass;
    assert(r&&t);
    t->results=calloc(1,sizeof(*t->results));assert(t->results);
    selection(r,t);
    for(pass=0;pass<72;pass++)exercise(r,t,pass);
    Frame *f=&t->frames[0];
    ClassicFrameStorage *b=calloc(1,sizeof(*b));assert(b);
    memset(f,0,sizeof(*f));f->classic=b;f->allocation=33;
    t->context_retired=1;
    classic_frame_finish(r,t,f);assert(f->classic==b&&!r->classic_spare);
    t->context_retired=0;t->status=TASK_SLEEP;
    classic_frame_finish(r,t,f);assert(f->classic==b&&!r->classic_spare);
    t->status=TASK_READY;r->lifetime_enabled=0;
    classic_frame_finish(r,t,f);assert(f->classic==b&&!r->classic_spare);
    r->lifetime_enabled=1;f->local_count=MAX_LOCALS+1;
    classic_frame_finish(r,t,f);assert(f->classic==b&&!r->classic_spare);
    f->local_count=0;f->loop_count=MAX_CONTROL_DEPTH+1;
    classic_frame_finish(r,t,f);assert(f->classic==b&&!r->classic_spare);
    f->loop_count=0;f->allocation=0;
    classic_frame_finish(r,t,f);assert(f->classic==b&&!r->classic_spare);
    f->allocation=47;
    classic_frame_finish(r,t,f);assert(!f->classic&&r->classic_spare==b);
    assert(classic_frame_take(r)==b);
    free(b);free(t->results);free(t);free(r);
    printf("PASS %u bytes per block, %d rounds\n",(unsigned)sizeof(*b),pass);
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
        (path / "classic.c").write_text(CHECK, encoding="utf-8")
        flags = ["/Od", "/Zi", "/fsanitize=address"] if args.asan else ["/O2"]
        for hook in ([], ["/DFRAME_HOOK=1"]):
            subprocess.run(["cl", "/nologo", "/W3", "/std:c11", "/MT", "/Gy", "/Gw", *flags, *hook,
                        "/D_CRT_SECURE_NO_WARNINGS", "/Isrc/game", "/Isrc/game/cod1_gsc",
                        "/I", ROOT / "src/game", "/I", ROOT / "src/qcommon",
                        "classic.c", "src/game/cod1_gsc/gsc_native_imports.c",
                        "src/game/cod1_gsc/gsc_session.c", "/link", "/opt:ref", "/incremental:no",
                        "/stack:8388608"], cwd=path, check=True)
            subprocess.run([path / "classic.exe"], cwd=path, check=True)


if __name__ == "__main__":
    main()
