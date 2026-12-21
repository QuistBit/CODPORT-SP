"""Check the real VM and Session gates for setLookAtAnimNodes during a spawn."""
import argparse
from pathlib import Path
import subprocess
import tempfile

ROOT = Path(__file__).resolve().parents[2]
GAME = ROOT / "tools/source-revisions/campaign/src/game"
VM = GAME / "cod1_gsc"

FIXTURE = r"""
#include <assert.h>
#include <stdio.h>
#include <string.h>
#include "gsc_fixture.h"
typedef struct {uint64_t serial;} Task;
typedef struct {uint64_t serial;} MapValidationInput;
struct GscRuntime {
    const GscEntityScriptEntry *factory_init_entry;
    uint64_t factory_init_serial,actor_spawn_preparing_serial;
    Task *actor_spawn_preparing;
    int entity_sequence_busy,actor_spawn_init_used;
    GscEntityExecutionCertificate actor_spawn_issued;
    GscR237FrameView v;
};
typedef struct {
    int actor_construct_complete,r237_frame_buckets_enabled,actor_spawn_preparing;
    const GscActorSpawnRequest *actor_spawn_prepare_request;
} GscSession;
typedef struct {
    GscRuntime*r; GscSession*s;
    int committed,taken,checking,now;
    const GscActorLookRequest *borrowed;
    const GscEntityRef*input;
    GscActorLookRequest q;
    int (*current)(void*);
    uintptr_t nonce;
    void *context;
} SessionMapActorLookLease;
static MapValidationInput map, *mapValidationInput=&map;
static SessionMapActorLookLease l, *sessionMapLookValidation=&l;
static int session_map_look_nodes_current(void *p){return (uintptr_t)p==l.nonce;}
static int owner_current(const GscEntityRef*ref,uint64_t serial){return ref&&serial!=0;}
static int state_ref_equal(const GscEntityRef*a,const GscEntityRef*b){
    return a->slot==b->slot && a->generation==b->generation && a->epoch==b->epoch;
}
static int session_map_actor_look_scope(const SessionMapActorLookLease*p){return p==&l;}
int gsc_runtime_r237_frame_view(const GscRuntime*r,GscR237FrameView*out){*out=r->v;return 1;}
static int R232MapLookMethod(const GscRuntime*r,const GscEntityRef*input,
 int(*cur)(void*),void*ctx,const GscActorLookRequest*q){
    return r==l.r && q==l.borrowed && input==&q->entity && cur==l.current && ctx==&map && map.serial ? q->method : 0;
}
@VM_FUNCTION@
@SESSION_FUNCTION@

static int claim(int take){return MapSessionInitialLook(&l.q,session_map_look_nodes_current,(void*)l.nonce,take);}
int main(void){
    GscEntityRef dst={7,19,3};
    GscActorLookRequest q={0};
    GscEntityScriptEntry init={0};
    GscActorSpawnRequest request={0};
    GscRuntime r={0};
    GscSession s={0};
    Task task={13};
    q.method=GSC_ACTOR_LOOK_NODES;q.entity=dst;
    s.actor_construct_complete=s.r237_frame_buckets_enabled=1;
    l.taken=2;l.q=q;l.r=&r;l.s=&s;l.input=&q.entity;l.borrowed=&q;
    l.nonce=55;l.context=&map;l.current=session_map_look_nodes_current;
    assert(claim(0) && !l.committed);
    r.v.frame_open=1;assert(!claim(1));
    r.v.frame_open=0;assert(claim(1) && !claim(0));
    for(int i=0;i<24;i++){
        l.committed=0;l.now=r.v.host_now_ms=700;
        r.v.frame_open=1;r.v.frame_generation=14;r.v.vm_bucket_ms=670;
        s.actor_spawn_preparing=1;s.actor_spawn_prepare_request=&request;
        init.entity=dst;r.factory_init_entry=&init;r.factory_init_serial=17;
        r.actor_spawn_preparing=&task;r.actor_spawn_preparing_serial=task.serial;
        r.actor_spawn_init_used=r.entity_sequence_busy=1;
        r.actor_spawn_issued.current=owner_current;r.actor_spawn_issued.owner=dst;
        r.actor_spawn_issued.serial=map.serial=77;l.taken=2;l.checking=0;l.context=&map;
        switch(i){
            case 0:r.v.frame_open=0;break;
            case 1:r.v.frame_generation=0;break;
            case 2:r.v.vm_bucket_ms=701;break;
            case 3:r.v.vm_bucket_ms=-1;break;
            case 4:r.v.host_now_ms++;break;
            case 5:s.actor_spawn_preparing=0;break;
            case 6:s.actor_spawn_prepare_request=NULL;break;
            case 7:r.factory_init_entry=NULL;break;
            case 8:r.factory_init_serial=0;break;
            case 9:r.actor_spawn_preparing=NULL;break;
            case 10:r.actor_spawn_preparing_serial++;break;
            case 11:r.actor_spawn_init_used=0;break;
            case 12:r.entity_sequence_busy=0;break;
            case 13:r.actor_spawn_issued.current=NULL;break;
            case 14:r.actor_spawn_issued.serial++;break;
            case 15:r.actor_spawn_issued.owner.slot++;break;
            case 16:r.actor_spawn_issued.owner.generation++;break;
            case 17:r.actor_spawn_issued.owner.epoch++;break;
            case 18:init.entity.generation++;break;
            case 19:l.taken=1;break;
            case 20:l.checking=1;break;
            case 21:l.context=NULL;break;
            case 22:map.serial=0;break;
            default:assert(claim(0)&&claim(0)&&!l.committed&&claim(1)&&l.committed&&!claim(1));continue;
        }
        assert(!claim(0)&&!claim(1)&&!l.committed);
    }
    puts("PASS startup and live spawn look, 23 rejected contexts, allocation reuse and single commit");
    return 0;
}
"""

def function(file, name):
    text = (VM / file).read_text(encoding="utf-8")
    start = text.index("int " + name + "(")
    return text[start:text.index("\n}", start) + 2]

def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--asan", action="store_true")
    args = parser.parse_args()
    flags = ["/Od", "/Zi", "/fsanitize=address"] if args.asan else ["/O2"]
    code = FIXTURE.replace("@VM_FUNCTION@", function("gsc_vm_r232_actor_look.inc", "R232MapSpawnLook"))
    code = code.replace("@SESSION_FUNCTION@", function("gsc_session_map_actor_look.inc", "MapSessionInitialLook"))
    with tempfile.TemporaryDirectory() as temp:
        path = Path(temp)
        (path / "spawnlook.c").write_text(code, encoding="utf-8")
        subprocess.run(["cl", "/nologo", "/std:c11", "/MT", "/W3", "/fp:precise",
                        "/I" + str(VM), "/I" + str(ROOT / "src/game/cod1_gsc"),
                        *flags, "spawnlook.c", "/link", "/incremental:no"], cwd=path, check=True)
        subprocess.run([path / "spawnlook.exe"], cwd=path, check=True)

if __name__ == "__main__":
    main()
