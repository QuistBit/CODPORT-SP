"""Check a non-Actor tree from VM operands to real flagged node clock output."""
import argparse
from pathlib import Path
import subprocess
import tempfile

ROOT = Path(__file__).resolve().parents[2]
GAME = ROOT / "tools/source-revisions/campaign/src/game"
VM = GAME / "cod1_gsc"
SERVER = ROOT / "src/server"


def extract(path, first, after):
    text = path.read_text(encoding="utf-8")
    start = text.index(first)
    return text[start:text.index(after, start)] + "\n"


def routine(path, first):
    return extract(path, first, "\n}") + "\n}\n"


PREFIX = r"""
#include <assert.h>
#include <stdint.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <math.h>
#include "game/cod1_entity_knob.h"
#include "qcommon/cod1_actor_generic_clock14.h"
#define Z_Malloc(n) calloc(1,n)
#define Z_Free free
typedef struct {uint64_t epoch; unsigned slot,generation;} GscEntityRef;
typedef struct {uint64_t epoch; unsigned slot,generation; uint64_t lease;} cod1SpatialActorKey_t;
typedef struct cdPlayback_s cdPlayback_t;
typedef struct cdAssets_s cdAssets_t;
typedef struct { unsigned nodes; cdPlayback_t *playback; cdAssets_t *assets; unsigned inheritedClip; } cdTree_t;
typedef struct c1ab14Clip_s c1ab14Clip_t;
enum {V_NAMESPACED_ANIMATION=1,V_STRING,V_NUMBER};
typedef struct {int kind; unsigned object; char str[128]; float number;} Value;
"""

VM_ENV = r"""
typedef struct {struct {unsigned count;} map_animation_names;} TestProgram;
typedef struct {
    int actor_animations_enabled,map_actor_animations_enabled,flagged_all_enabled,flagged_all_restart_enabled,r243_source_step_active;
    TestProgram *program;
    struct {AnimationNamespaceEntry entries[4]; AnimationNamespaceCatalog catalogs[3];} animation_namespace;
} GscRuntime;
static int animation_namespace_value_valid(const GscRuntime *r,const Value *v){
    return v->object>=1&&v->object<=4;
}
static int rfail(GscRuntime *r,int line,const char *error,...){return 0;}
static int float_arithmetic_number_bits(GscRuntime *r,const Value *v,int line,uint32_t *out){
    if(v->kind!=V_NUMBER)return 0;
    memcpy(out,&v->number,4);
    return 1;
}
"""

ORDER = r"""
typedef struct {uint64_t treeCursor;GscEntityRef owner;int present;} GscVehicleRow;
static GscVehicleRow gscVehicles[32];
static struct {int num_entities;} level={100};
static int G_Cod1ScriptPlayingNext(unsigned first,GscEntityRef *out){
    if(first>33)return 0;
    out->slot=33;
    return 1;
}
"""

CHECK = r"""
static cdAssets_t assets;
static c1anm14Metadata_t meta[2];
static cod1PlayBatch_t batch;
static void check_order(void) {
    GscEntityRef owner;
    GscVehicleRow *row;
    gscVehicles[0]=(GscVehicleRow){1,{1,38,1},1};
    gscVehicles[1]=(GscVehicleRow){2,{1,27,1},1};
    assert(GscPlaybackNext(4,&owner,&row)==1 && owner.slot==27 && row==gscVehicles+1);
    assert(GscPlaybackNext(28,&owner,&row)==1 && owner.slot==33 && !row);
    assert(GscPlaybackNext(34,&owner,&row)==1 && owner.slot==38 && row==gscVehicles);
    gscVehicles[0].treeCursor=0;
    assert(!GscPlaybackNext(38,&owner,&row));
    gscVehicles[1].owner.slot=33;
    assert(GscPlaybackNext(33,&owner,&row)==-1);
    gscVehicles[1].owner.slot=100;
    assert(GscPlaybackNext(34,&owner,&row)==-1);
}
static void check_goals(void){
    cdTree_t tree={3,NULL,&assets};
    cdScriptSpace_t space={1,2,3,2};
    cod1PlayRequest_t q={0},bad;
    cdPlayback_t *p,prior;
    cod1PlayResult_t result={0};
    unsigned i,events=0;
    assert(!Cod1EntityGoalOperation(1404)&&!Cod1EntityGoalOperation(1405));
    for (i=COD1_PLAY_FLAGGED_KNOB_ALL;i<=COD1_PLAY_LAST_GOAL;i++)
        assert(Cod1EntityGoalOperation(GSC_ENTITY_GOAL_OFFSET+i)==i);
    assert(!Cod1EntityGoalOperation(GSC_ENTITY_GOAL_OFFSET+i));
    q.clip=0x20001;q.operation=COD1_PLAY_FLAGGED_ANIM;
    q.origin[0]=1;q.origin[2]=1;
    strcpy(q.notify,"body");
    tree.inheritedClip=q.clip;
    assert(!CDPA_AnimGoal(&tree,&q,&space)&&!tree.playback);
    tree.inheritedClip=0;
    assert(CDPA_AnimGoal(&tree,&q,&space));
    p=tree.playback;
    assert(p&&p->state.nodes[0].goalWeight==1&&!p->activeClip);
    p->activeClip=q.clip;p->startTime=17; /* Existing normal record. */
    q.clip=0x20002;strcpy(q.notify,"face");
    q.operation=COD1_PLAY_FLAGGED_ANIM_RESTART;
    assert(CDPA_AnimGoal(&tree,&q,&space));
    assert(p->state.nodes[1].goalWeight==1&&p->state.nodes[2].goalWeight==1&&
        p->state.flags[1].token==1&&p->state.flags[2].token==2);
    prior=*p;
    bad=q;bad.clip=0x10002;assert(!CDPA_AnimGoal(&tree,&bad,&space));
    bad=q;bad.clip=0x20000;assert(!CDPA_AnimGoal(&tree,&bad,&space));
    bad=q;bad.clip=0x20003;assert(!CDPA_AnimGoal(&tree,&bad,&space));
    bad=q;bad.root=0x20000;assert(!CDPA_AnimGoal(&tree,&bad,&space));
    bad=q;bad.origin[0]=0;assert(!CDPA_AnimGoal(&tree,&bad,&space));
    bad=q;bad.origin[1]=-1;assert(!CDPA_AnimGoal(&tree,&bad,&space));
    bad=q;bad.origin[2]=NAN;assert(!CDPA_AnimGoal(&tree,&bad,&space));
    bad=q;bad.notify[0]=0;assert(!CDPA_AnimGoal(&tree,&bad,&space));
    bad=q;bad.operation=COD1_PLAY_SET_ANIM;assert(!CDPA_AnimGoal(&tree,&bad,&space));
    bad=q;bad.operation=COD1_PLAY_STEP;assert(!CDPA_AnimGoal(&tree,&bad,&space));
    space.catalog++;
    assert(!CDPA_AnimGoal(&tree,&q,&space));space.catalog--;
    assert(!memcmp(p,&prior,sizeof(prior))&&p->startTime==17);
    q.gameTime=50;q.operation=COD1_PLAY_PREPARE;
    assert(CDPA_Clock(&tree,&q,&space,&result,NULL));
    q.operation=COD1_PLAY_STEP;
    assert(CDPA_Clock(&tree,&q,&space,&result,&batch)&&!result.count);
    assert(p->state.nodes[2].phase>0&&p->state.nodes[1].phase==p->state.nodes[2].phase);
    q.operation=COD1_PLAY_FLAGGED_ANIM;
    assert(CDPA_AnimGoal(&tree,&q,&space));
    assert(p->state.nodes[2].phase==p->state.nodes[1].phase);
    q.operation=COD1_PLAY_FLAGGED_ANIM_RESTART;
    assert(CDPA_AnimGoal(&tree,&q,&space));
    assert(!p->state.nodes[2].phase&&p->state.nodes[1].phase>0);
    for(i=2;i<=14;i++){
        q.gameTime=i*50;q.operation=COD1_PLAY_PREPARE;
        assert(CDPA_Clock(&tree,&q,&space,&result,NULL));
        q.operation=COD1_PLAY_STEP;
        do {
            assert(CDPA_Clock(&tree,&q,&space,&result,&batch));
            /* The existing clock emits end again for an active flag
             * whose old phase is one. The second terminal batch must
             * still precede the face end in sibling order. */
            assert(!result.resume);
            if(i<10)assert(!result.count);
            else if(i==10){
                assert(result.count==1&&batch.events[0].node==1&&!strcmp(batch.events[0].name,"body"));
            }else if(i==11){
                assert(result.count==2&&batch.events[0].node==1&&!strcmp(batch.events[0].name,"body"));
                assert(batch.events[1].node==2&&!strcmp(batch.events[1].name,"face"));
                assert(!strcmp(batch.events[1].payload,"end"));
                q.operation=COD1_PLAY_FLAGGED_KNOB;
                assert(CDPA_AnimGoal(&tree,&q,&space));
            }else{
                assert(result.count==1&&batch.events[0].node==2&&!strcmp(batch.events[0].name,"face"));
            }
            if(result.count)assert(!strcmp(batch.events[0].payload,"end"));
            events+=result.count;
            q.operation=COD1_PLAY_RESUME;
        } while(result.resume);
    }
    assert(events==6&&p->activeClip==0x20001&&p->startTime==17);
    q.operation=COD1_PLAY_FLAGGED_KNOB;
    assert(CDPA_AnimGoal(&tree,&q,&space));
    assert(!p->state.nodes[1].goalWeight&&!p->state.flags[1].token&&!p->names[0]&&p->names[1]);
    q.operation=COD1_PLAY_FLAGGED_KNOB_RESTART;
    assert(CDPA_AnimGoal(&tree,&q,&space)&&!p->state.nodes[2].phase);
    q.notify[0]=0;q.operation=COD1_PLAY_SET_ANIM;q.clip=0x20001;
    assert(CDPA_AnimGoal(&tree,&q,&space)&&p->state.flags[2].token);
    q.operation=COD1_PLAY_SET_KNOB;
    assert(CDPA_AnimGoal(&tree,&q,&space)&&!p->state.flags[2].token&&!p->names[1]);
    q.operation=COD1_PLAY_SET_KNOB_RESTART;
    assert(CDPA_AnimGoal(&tree,&q,&space)&&!p->state.nodes[1].phase);
    q.operation=COD1_PLAY_FLAGGED_KNOB_ALL_RESTART;
    q.root=0x20000;strcpy(q.notify,"repeat");
    assert(CDPA_FlaggedKnob(&tree,&q,&space));
    assert(p->state.flags[1].token&&!p->state.nodes[1].phase);
    CDP_Destroy(p);
}
int main(void){
    GscRuntime r={0};
    TestProgram program={{3}};
    GscEntityTreeRequest call={0};
    Value args[6]={{V_STRING,0,"finished"},{V_NAMESPACED_ANIMATION,1},{V_NAMESPACED_ANIMATION,2}};
    AnimationNamespaceCatalog *c=r.animation_namespace.catalogs+1;
    AnimationNamespaceEntry *e=r.animation_namespace.entries;
    cdTree_t tree={3,NULL,&assets};
    cdScriptSpace_t space={1,2,3,2};
    cod1PlayRequest_t q={0},bad;
    unsigned order[3]={0,1,2},i,events=0;
    cdPlayback_t prior;
    check_order();
    r.program=&program;
    r.actor_animations_enabled=r.map_actor_animations_enabled=r.flagged_all_enabled=1;
    strcpy(c->tree,"aircraft");
    c->definition.identity=17;c->definition.count=3;c->declared_count=9;
    c->definition.rows[0]=(DynamicTreeNode){0,0,1,2};
    c->definition.rows[1]=(DynamicTreeNode){9,0,0,0};
    c->definition.rows[2]=(DynamicTreeNode){7,0,0,0};
    e[0].catalog=e[1].catalog=1;e[0].declaration.ordinal=7;
    strcpy(e[0].declaration.name,"bank");
    e[1].declaration.flags=GSC_ANIMATION_NODE_BRANCH|GSC_ANIMATION_NODE_IMPLICIT_ROOT;
    assert(entity_knob_operands(&r,args,3,1,&call));
    assert(call.tree_index==2 && call.definition_identity==17 && call.compiled_count==3);
    assert(call.clip==0x20002 && call.root==0x20000 && !strcmp(call.animation,"bank"));
    assert(call.origin_bits[0]==0x3f800000 && call.origin_bits[1]==0x3e4ccccd && call.origin_bits[2]==0x3f800000);
    q.clip=call.clip;q.root=call.root;
    strcpy(q.notify,call.notify);memcpy(q.origin,call.origin_bits,12);
    e[1].catalog=2;r.animation_namespace.catalogs[2]=*c;
    assert(!entity_knob_operands(&r,args,3,1,&call));
    e[1].catalog=1;
    e[0].declaration.ordinal=6;
    assert(!entity_knob_operands(&r,args,3,1,&call));
    e[0].declaration.ordinal=7;
    args[3].kind=args[4].kind=args[5].kind=V_NUMBER;
    assert(!entity_knob_operands(&r,args,4,1,&call));
    args[3].number=.75f;args[4].number=.1f;args[5].number=-1;
    assert(!entity_knob_operands(&r,args,6,1,&call));
    args[5].number=2;
    assert(entity_knob_operands(&r,args,6,1,&call)&&call.origin_bits[2]==0x40000000);
    r.r243_source_step_active=1;
    assert(!entity_knob_operands(&r,args,3,1,&call));
    assets.def[0].children=2;
    assert(C1AGF14_Build(assets.def,3,order,&assets.topology));
    for(i=1;i<=2;++i){
        c1anm14Metadata_t *m=meta+i-1;
        m->magic=C1ANM14_MAGIC;m->count=1;m->frequency=2;
        m->notes[0].token=1;m->notes[0].phase=1;strcpy(m->payload[0],"end");
        assets.meta[i]=m;assets.hz[i]=m->frequency;
    }
    bad=q;bad.root=0x10000;
    assert(!CDPA_FlaggedKnob(&tree,&bad,&space)&&!tree.playback);
    assert(CDPA_FlaggedKnob(&tree,&q,&space));
    assert(tree.playback && !tree.playback->activeClip && !strcmp(tree.playback->names[0],"finished"));
    assert(tree.playback->state.nodes[0].currentWeight==1 &&
           tree.playback->state.nodes[0].goalWeight==1 && tree.playback->state.nodes[0].rate==1);
    prior=*tree.playback;
    bad=q;bad.clip=0x20003;assert(!CDPA_FlaggedKnob(&tree,&bad,&space));
    bad=q;bad.clip=0x10002;assert(!CDPA_FlaggedKnob(&tree,&bad,&space));
    bad=q;bad.root=0x20001;assert(!CDPA_FlaggedKnob(&tree,&bad,&space));
    bad=q;bad.notify[0]=0;assert(!CDPA_FlaggedKnob(&tree,&bad,&space));
    bad=q;bad.origin[0]=0;assert(!CDPA_FlaggedKnob(&tree,&bad,&space));
    assert(!memcmp(&prior,tree.playback,sizeof(prior)));
    for(i=1;i<=15&&!events;i++){
        cod1PlayResult_t result={0};
        q.gameTime=i*50;q.operation=COD1_PLAY_PREPARE;
        assert(CDPA_Clock(&tree,&q,&space,&result,NULL));
        assert(!CDPA_Clock(&tree,&q,&space,&result,NULL));
        q.operation=COD1_PLAY_STEP;
        assert(CDPA_Clock(&tree,&q,&space,&result,&batch));
        assert(!CDPA_Clock(&tree,&q,&space,&result,&batch));
        if(result.count){
            assert(result.count==1 && i>=10 && batch.events[0].node==2);
            assert(!strcmp(batch.events[0].name,"finished")&&!strcmp(batch.events[0].payload,"end"));
            events++;
        }
    }
    assert(events==1);
    q.clip=0x20001;strcpy(q.notify,"second");
    assert(CDPA_FlaggedKnob(&tree,&q,&space));
    assert(!tree.playback->state.flags[2].token && tree.playback->state.flags[1].token);
    assert(!tree.playback->names[0]&&!strcmp(tree.playback->names[1],"second"));
    CDP_Destroy(tree.playback);
    check_goals();
    puts("PASS 9 goal operations, body/face events, restart and sibling flags, entity tree rows, ordering, scalar bounds, rejected requests, real clock end and flag replacement");
    return 0;
}
"""


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--asan", action="store_true")
    args = parser.parse_args()
    fixture = VM / "gsc_fixture.c"
    header = VM / "gsc_fixture.h"
    anim = VM / "gsc_vm_r232_actor_animations.inc"
    shared = GAME / "cod1_dobj.h"
    api = SERVER / "sv_cod1_play_api.inc"
    storage = SERVER / "sv_cod1_script_playback.inc"
    play = ROOT / "src/game/gsc_host/g_cod1_entity_playback.inc"
    text = "".join([
        PREFIX,
        extract(shared, "#define COD1_PLAYBACK_VERSION", "/* Paired ABI83"),
        extract(header, "enum { GSC_ANIMATION_NODE_BRANCH", "typedef struct { uint32_t ordinal"),
        extract(header, "typedef struct { uint32_t ordinal,parent,flags;", "} GscAnimationCatalogEntry;"),
        "} GscAnimationCatalogEntry;\n",
        extract(header, "typedef struct {\n    GscEntityRef entity;\n    uint64_t runtime_identity,catalog_identity,definition_identity,program_identity;", "} GscEntityTreeRequest;"),
        "} GscEntityTreeRequest;\n",
        extract(fixture, "enum { DYNAMIC_TREE_MAX=", "typedef struct {int expr,kind;uint32_t object;}"),
        VM_ENV,
        routine(fixture, "static int entity_scripted_operand("),
        routine(anim, "static int actor_animation_float("),
        routine(anim, "static int flagged_knob_scalars("),
        routine(anim, "static int entity_knob_operands("),
        extract(storage, "typedef struct {", "/* Private synchronous access"),
        "static void CDP_Read(" + storage.read_text(encoding="utf-8").split("static void CDP_Read(", 1)[1] + "\n",
        extract(api, "struct cdAssets_s {", "static cdAssets_t *cdAssetList;"),
        routine(api, "static int CDPA_FlaggedKnob("),
        routine(api, "static int CDPA_AnimGoal("),
        routine(api, "static int CDPA_Clock("),
        ORDER,
        routine(play, "static int GscPlaybackNext("),
        CHECK,
    ])
    flags = ["/Od", "/Zi", "/fsanitize=address"] if args.asan else ["/O2"]
    with tempfile.TemporaryDirectory() as temp:
        path = Path(temp)
        (path / "knob.c").write_text(text, encoding="utf-8")
        subprocess.run(["cl", "/nologo", "/std:c11", "/MT", "/W3", "/I", ROOT / "src",
                        *flags, "knob.c", "/link", "/incremental:no"], cwd=path, check=True)
        subprocess.run([path / "knob.exe"], cwd=path, check=True)


if __name__ == "__main__":
    main()
