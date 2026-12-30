"""Check both private GSC value layouts through the real stack and host codecs."""
import argparse
from pathlib import Path
import subprocess
import tempfile

from run_campaign_vehicle_event_test import ROOT, stage


CHECK = r"""
#include <assert.h>
#include <stdio.h>
#include "gsc_fixture.c"

void __cdecl G_Printf(const char *fmt,...){(void)fmt;}

static StackStrings pool;
static unsigned rounds;
static void roundtrip(const Value *v){
    StackValue s,t;
    Value read;
    memset(&s,0,sizeof(s));
    memset(&t,0,sizeof(t));
    assert(stack_value_pack(&pool,v,&s));
    assert(stack_value_copy(&pool,&t,&s));
    stack_value_clear(&pool,&s);
    memset(&read,0xa5,sizeof(read));
    assert(stack_value_read(&pool,&t,&read));
    stack_value_clear(&pool,&t);
    /* Inactive bytes are not public data. A freshly decoded cell must
     * still have the same complete image as a zero-constructed cell. */
    assert(!memcmp(v,&read,sizeof(*v)));
    if(v->kind==V_UNDEFINED||v->kind==V_STRING||v->kind==V_LOCALIZED_STRING||
       v->kind==V_NUMBER||v->kind==V_VECTOR){
        GscStringCastValue bridge;
        memset(&bridge,0xcb,sizeof(bridge));
        assert(entity_field_export(v,&bridge));
        memset(&read,0x33,sizeof(read));
        assert(entity_field_import(&bridge,&read));
        assert(!memcmp(v,&read,sizeof(*v)));
    }
    ++rounds;
}
int main(void){
    Value v;
    for(int k=0;k<=V_VEHICLE_NODE;k++){
        memset(&v,0,sizeof(v));
        v.kind=k;
        switch(k){
        case V_NUMBER:
            v.number=-0.0f;
            roundtrip(&v);
            scalar_integer(&v,INT32_MIN);
            roundtrip(&v);
            scalar_integer(&v,16777217);
            break;
        case V_STRING:case V_LOCALIZED_STRING:
            for(int j=0;j<127;++j){
                roundtrip(&v);
                v.str[j]=(char)(1+((j*193u+187u)%255u));
            }
            break;
        case V_ENTITY:
            v.entity.epoch=UINT64_MAX;v.entity.slot=0x7890u;v.entity.generation=0xabcdef03u;
            break;
        case V_NODE:
            v.node.epoch=UINT64_MAX-1;v.node.index=902;v.node.generation=0x89abcdefu;
            break;
        case V_VEHICLE_NODE:
            v.vehicle_node.epoch=UINT64_MAX-2;v.vehicle_node.index=601;v.vehicle_node.generation=63;
            break;
        case V_HUDELEM:
            v.hud.epoch=UINT64_MAX-3;v.hud.owner=54;v.hud.index=301;v.hud.generation=85;
            break;
        case V_VECTOR:
            v.vector[0]=0.175f;v.vector[1]=-0.0f;v.vector[2]=-16777216.0f;
            break;
        case V_FUNCTION:
            v.function.program=UINT64_MAX;v.function.runtime=128;
            v.function.module=192;v.function.function=1982;
            break;
        case V_ARRAY:
            v.array=556;v.object_token=UINT64_MAX;
            {
                ResultsAncestor saved=results_capture_ancestor(&v);
                assert(saved.array==556&&saved.object_token==UINT64_MAX&&results_same_ancestor(&v,&saved));
            }
            break;
        case V_STRUCT:case V_ANIM:case V_ANIMATION:case V_ANIMATION_TREE:case V_NAMESPACED_ANIMATION:
            v.object=0x1234;v.object_token=UINT64_MAX-5;
            break;
        default:assert(k==V_UNDEFINED||k==V_LEVEL);
        }
        roundtrip(&v);
        /* Values in live task nodes and arguments retain the same tag. */
        static ResultsTask suspended;
        suspended.pending[MAX_FRAMES-1].args[MAX_PARAMS-1]=v;
        suspended.nodes[RESULTS_EXPR_CAPACITY-1].a=v;
        assert(!memcmp(&suspended.pending[MAX_FRAMES-1].args[MAX_PARAMS-1],&v,sizeof(v)));
        assert(!memcmp(&suspended.nodes[RESULTS_EXPR_CAPACITY-1].a,&v,sizeof(v)));
    }
    memset(&v,0,sizeof(v));v.kind=V_LOCALIZED_STRING;
    memset(v.str,0xa5,sizeof(v.str));
    StackValue s;
    GscStringCastValue b;
    assert(!stack_value_pack(&pool,&v,&s)&&!entity_field_export(&v,&b));
    memset(&v,0,sizeof(v));v.kind=V_VECTOR;v.vector[1]=INFINITY;
    assert(!entity_field_export(&v,&b));
    stack_strings_destroy(&pool);
    printf("%u %u %u %u %u\n",rounds,(unsigned)sizeof(v),(unsigned)sizeof(ClassicFrameStorage),
           (unsigned)sizeof(ResultsTask),(unsigned)sizeof(ResultsNode));
    return 0;
}
"""


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--asan", action="store_true")
    args = parser.parse_args()
    with tempfile.TemporaryDirectory() as work:
        path = Path(work)
        stage(path)
        (path / "payload.c").write_text(CHECK, encoding="utf-8")
        flags = ["/Od", "/fsanitize=address", "/Zi"] if args.asan else ["/O2", "/Ob2"]
        results = []
        for compact in (0, 1):
            exe = f"payload{compact}.exe"
            subprocess.run(["cl", "/nologo", "/W3", "/MT", "/std:c11", "/Gy", "/Gw", *flags,
                            "/D_CRT_SECURE_NO_WARNINGS", f"/DCOD1_GSC_COMPACT_VALUE={compact}",
                            "/Isrc/game", "/Isrc/game/cod1_gsc", "/I", ROOT / "src/game",
                            "/I", ROOT / "src/qcommon", "/arch:SSE2", "/Fe:" + exe, "payload.c",
                            "src/game/cod1_gsc/gsc_native_imports.c", "src/game/cod1_gsc/gsc_session.c",
                            "/link", "/opt:ref", "/incremental:no", "/stack:8388608"], cwd=path, check=True)
            data = subprocess.check_output([path / exe], cwd=path)
            results.append(tuple(map(int, data.split())))
        first, second = results
        assert first[0] == second[0] and first[0] >= 270
        assert len(first) == len(second) == 5 and all(a > b for a, b in zip(first[1:], second[1:]))
        print("PASS", first[0], "round trips per layout, Value, ClassicFrameStorage, ResultsTask, ResultsNode")
        print("wide", first[1:], "compact", second[1:])


if __name__ == "__main__":
    main()
