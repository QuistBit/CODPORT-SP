"""Differential checks for calls, animation data and local COW within Results.

Exercise the actual interpreter and Session selection with the same controlled
GAME providers as run_campaign_eval_scope_test.py. The phase profile and the
native GAME tests remain separate requirements.
"""
import argparse
from pathlib import Path
import subprocess
import tempfile

import run_campaign_eval_scope_test as scope
from run_campaign_vehicle_event_test import ROOT, stage


DRIVER = r"""
enum {
    EX_FIELD, EX_ATOM, EX_TREE, EX_MISSING, EX_METHOD, EX_WRONG,
    EX_ARRAY, EX_BAD_ARRAY, EX_COW, EX_PAIR, EX_ALIAS, EX_CORRUPT, EX_ENTITY,
    EX_LAST
};
static StateField vm_cell;
static R238ArrayStage cow_stage;
static int scenario,with_provider;
static void program_for(Task *t){
    Frame *f=&t->frames[0];
    Value value={0};
    /* setup uses a stable task. The COW root walk reads the lifetime
     * directory even for a single active caller. */
    v.lifetime_tasks[0]=t;t->directory_slot=1;
    assert(v.lifetime_enabled&&v.task_count==1&&task_at(&v,0)==t);
    v.arrays_enabled=v.owned_numeric_delete_enabled=v.sparse_numeric_arrays_enabled=1;
    p.owned_numeric_delete_selected=p.r238_array_value_cow_selected=1;
    v.array_count=v.array_entry_count=0;array_index_rebuild55(&v);
    v.r329_cow_scratch=&cow_stage;
    v.r329_cow_scratch_bytes=sizeof(cow_stage)-(scenario==EX_CORRUPT);
    memset(&vm_cell,0,sizeof(vm_cell));
    vm_cell.used=vm_cell.struct_owner=1;vm_cell.owner_kind=V_ANIM;
    strcpy(vm_cell.name,"sample");vm_cell.value.kind=V_NUMBER;vm_cell.value.number=17.25f;
    v.state_fields=&vm_cell;v.state_field_capacity=1;v.state_field_scan_end_plus1=0;
    p.map_animation_names.count=1;
    v.animation_namespace.entry_count=1;v.animation_namespace.atom_count=scenario!=EX_MISSING;
    v.animation_namespace.atoms[0].expr=12;
    v.animation_namespace.atoms[0].kind=scenario==EX_TREE?V_ANIMATION_TREE:V_NAMESPACED_ANIMATION;
    v.animation_namespace.atoms[0].object=1;
    p.expr_count=16;
    var(10,"anim");expressions[11].kind=E_FIELD;expressions[11].a=10;
    strcpy(expressions[11].name,"sample");
    expressions[12].kind=scenario==EX_TREE?E_ANIMTREE_VALUE:E_ANIM_REF;
    var(13,"table");var(14,"discard");expressions[15].kind=E_NUMBER;expressions[15].number=31.5f;
    for(int k=0;k<4;k++){
        memset(&instructions[k],0,sizeof(instructions[k]));
        instructions[k].kind=I_EMPTY;instructions[k].line=10+k;
    }
    if(with_provider)set(0,"probe",5);
    instructions[4].expr=14;
    if(scenario==EX_FIELD){set(1,"discard",11);return;}
    if(scenario<=EX_MISSING){instructions[4].expr=12;return;}
    if(scenario<=EX_BAD_ARRAY){
        set(1,"discard",15);
        expressions[6]=expressions[15];
        memset(expressions+15,0,sizeof(expressions[15]));
        expressions[15].kind=E_METHOD_CALL;expressions[15].a=4;
        expressions[15].receiver_binding_kind=GSC_RECEIVER_TARGET_LOCAL_SCRIPT;
        expressions[15].receiver_script_target=1;expressions[15].receiver_native_target=-1;
        expressions[15].receiver_event_target=-1;
        instructions[5].expr=6;
        if(scenario==EX_WRONG){
            value=t->initial_self;++value.entity.generation;
            assert(assignment(&v,f,"other",value,17));
            var(13,"other");expressions[15].a=13;
        }
        if(scenario==EX_ARRAY||scenario==EX_BAD_ARRAY){
            assert(array_new(&v,17,&value));
            if(scenario==EX_BAD_ARRAY)++value.array;
            assert(assignment(&v,f,"table",value,17));
            expressions[15].argc=functions[1].argc=1;expressions[15].args[0]=13;
            static char param[1][64]={"table"};functions[1].params=param;functions[1].params_capacity=1;instructions[5].expr=13;
        }
        return;
    }
    if(scenario==EX_ALIAS){
        assert(array_new(&v,17,&value));
        assert(assignment(&v,f,"table",value,17)&&assignment(&v,f,"alias",value,17));
    }
    /* The AST enforces earlier operands for each index. */
    var(10,"table");memset(expressions+11,0,2*sizeof(expressions[11]));
    expressions[11].kind=E_INDEX;expressions[11].a=10;expressions[11].b=9;
    expressions[12].kind=E_INDEX;expressions[12].a=11;expressions[12].b=9;
    instructions[1].kind=I_GAME_SET;instructions[1].dest=scenario==EX_PAIR?12:11;
    instructions[1].expr=scenario==EX_ENTITY?4:15;
    instructions[4].expr=10;
}
typedef struct {
    Outcome out;
    uint64_t frame_sequence,token;
    uint32_t array,object;
    int containers,entries;
    int key[3],owner[3],kind[3];
    uint32_t sub[3];
    float scalar[3];
} Observation;
static Observation inspect(int activation,int steps){
    Observation o;
    Task*t;Value result={0};
    memset(&o,0,sizeof(o));
    shape=ARITHMETIC;mode=activation;anim_reads=0;
    t=setup(&result);program_for(t);o.out.budget=steps;
    o.out.ok=run_task_results(&v,t,&o.out.budget);
    assert(!v.entity_certificate_busy&&!v.entity_field_busy&&!v.entity_method_busy&&!v.state_scratch);
    o.out.status=t->status;o.out.retired=t->context_retired;o.out.depth=t->depth;
    o.out.sequence=sequence;o.out.reads=reads;o.out.writes=writes;o.out.foreign=foreign;
    o.out.resultKind=result.kind;o.out.result=result.number;o.out.sink=sink;
    o.frame_sequence=t->frame_sequence;
    o.array=result.array;o.object=result.object;o.token=result.object_token;
    o.containers=v.array_count;o.entries=v.array_entry_count;
    assert(o.entries>=0&&o.entries<=3);
    for(int i=0;i<o.entries;i++){
        const ArrayEntry *e=v.array_entries+i;
        o.key[i]=e->key.number;o.owner[i]=e->owner;o.kind[i]=e->value.kind;
        o.sub[i]=e->value.array;o.scalar[i]=e->value.number;
    }
    snprintf(o.out.error,sizeof(o.out.error),"%s",v.error);
    finish(t);
    return o;
}
static int compared,savings;
static void compare(int steps){
    Observation before=inspect(0,steps);
    int prior=setting_reads,anim=anim_reads;
    assert(!issued&&!attempts);
    Observation now=inspect(1,steps);
    if(memcmp(&before,&now,sizeof(now))){
        fprintf(stderr,"mismatch scenario=%d action=%d spare=%d provider=%d budget=%d ok=%d/%d depth=%d/%d reads=%d/%d %s / %s\n",
            scenario,action,reserve_spare,with_provider,steps,before.out.ok,now.out.ok,
            before.out.depth,now.out.depth,prior,setting_reads,before.out.error,now.out.error);
        assert(0);
    }
    ++compared;
    if(!issued)assert(prior==setting_reads&&anim==anim_reads);
    if(steps!=1000)return;
    if(action==SAME&&!with_provider){
        assert(issued);
        if(scenario==EX_MISSING||scenario==EX_WRONG||scenario==EX_BAD_ARRAY||scenario==EX_CORRUPT){
            assert(!now.out.ok&&now.out.error[0]);return;
        }
        if(!now.out.ok)fprintf(stderr,"unexpected refusal scenario=%d %s\n",scenario,now.out.error);
        assert(now.out.ok&&!now.out.retired&&!now.out.error[0]);
        if(scenario==EX_FIELD)assert(now.out.resultKind==V_NUMBER&&now.out.result==17.25f);
        if(scenario==EX_ATOM||scenario==EX_TREE){
            assert(now.out.resultKind==(scenario==EX_TREE?V_ANIMATION_TREE:V_NAMESPACED_ANIMATION));
            assert(now.token==51&&now.object==1);
        }
        if(scenario==EX_METHOD)assert(now.out.resultKind==V_NUMBER&&now.out.result==31.5f&&now.frame_sequence==2);
        if(scenario==EX_ARRAY)assert(now.out.resultKind==V_ARRAY&&now.array==1&&now.frame_sequence==2);
        if(scenario>=EX_COW){
            assert(now.out.resultKind==V_ARRAY&&now.entries==1+(scenario==EX_PAIR));
            assert(now.containers==1+(scenario==EX_PAIR||scenario==EX_ALIAS));
            assert(now.array==1+(scenario==EX_ALIAS));
            if(scenario==EX_ENTITY)assert(now.kind[0]==V_ENTITY);
            else assert(now.scalar[now.entries-1]==31.5f&&now.kind[now.entries-1]==V_NUMBER);
        }
#if GSC_EVAL_VERIFY
        assert(prior==setting_reads&&anim==anim_reads);
#else
        if(scenario!=EX_ENTITY){
            assert(prior>setting_reads);
            if(scenario<=EX_TREE)assert(anim>anim_reads);
            ++savings;
        }
#endif
        printf("scenario=%d spare=%d developer=%d/%d animation=%d/%d\n",
            scenario,reserve_spare,prior,setting_reads,anim,anim_reads);
    }
    if(with_provider&&(action==RETIRE_ACTOR||action==REUSE_SLOT||action==STOP_CLOCK||
       action==ALTER_TOKEN||action==CHANGE_CONTROL||action==READ_REFUSED||action==BAD_FIELD))
        assert(!now.out.ok||now.out.retired||now.out.error[0]);
}
static void new_entry(void){
    Value result={0};int steps=2000;
    mode=1;action=SAME;shape=ARITHMETIC;scenario=EX_FIELD;with_provider=0;
    Task *t=setup(&result);program_for(t);
    t->results->active[0]=1;t->results->written_frames=1;
    assert(results_eval_checked(&v,t,&t->frames[0],11,&result,19,&steps,0)&&result.number==17.25f);
    vm_cell.value.number=55.25f;
    assert(results_eval_checked(&v,t,&t->frames[0],11,&result,19,&steps,0)&&result.number==55.25f);
    generation++;
    assert(!results_eval_checked(&v,t,&t->frames[0],11,&result,19,&steps,0));
    assert(t->context_retired&&t->status==TASK_DEAD);
    finish(t);
}
int main(void){
    v.program=&p;p.linked=1;
    v.r243_controller_enabled=v.r237_frame_buckets_enabled=v.advancing=v.entity_sequence_busy=1;
    assert(r243_time_root_construct(&v)&&v.r243_time_root);v.entity_sequence_busy=0;
    for(reserve_spare=0;reserve_spare<2;reserve_spare++){
        for(scenario=0;scenario<EX_LAST;scenario++){
            with_provider=0;action=SAME;
            for(int steps=0;steps<=48;steps++)compare(steps);
            for(action=SAME;action<=DISABLED;action++)compare(1000);
            with_provider=1;
            for(action=CHANGE_CONTROL;action<END_CASES;action++)compare(1000);
        }
        new_entry();
    }
#if GSC_EVAL_VERIFY
    scenario=EX_FIELD;action=SAME;with_provider=0;reject_anim=1;
    Observation denied=inspect(1,1000);
    assert(!denied.out.ok&&denied.out.retired&&anim_reads==1);
#else
    assert(savings>=16);
#endif
    v.r243_time_root->closing=0;v.error[0]=0;
    v.executing_task=NULL;v.task_count=0;v.advancing=0;
    assert(r243_time_root_free_begin(&v));r243_time_root_release_mains(&v);
    r243_time_root_free_end(&v);assert(!v.r243_time_root&&!r243_time_root_find(&v));
    printf("Internal Results comparisons=%d reduced groups=%d checked=%d\n",compared,savings,GSC_EVAL_VERIFY);
    return 0;
}
"""


def body(game):
    code = scope.body(game).split("static Outcome run(", 1)[0]
    site = "static int animation(uint64_t id){return id==5;}"
    assert code.count(site) == 1
    code = code.replace(site, "static int anim_reads,reject_anim;\n"
                        "static int animation(uint64_t id){++anim_reads;return id==5&&!reject_anim;}")
    return code + DRIVER


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--asan", action="store_true")
    args = parser.parse_args()
    with tempfile.TemporaryDirectory() as work:
        path = Path(work)
        stage(path)
        (path / "internal.c").write_text(body(path / "src/game"), encoding="utf-8")
        flags = ["/Od", "/fsanitize=address", "/Zi"] if args.asan else ["/O2", "/Ob2", "/GL"]
        for verify in (0, 1):
            exe = f"internal_{verify}.exe"
            subprocess.run(["cl", "/nologo", "/W3", "/MT", "/std:c11", "/Gy", "/Gw", "/Oy-", *flags,
                            "/D_CRT_SECURE_NO_WARNINGS", "/DCOD1_GSC_EVAL_SCOPE=1",
                            "/DCOD1_GSC_EXEC_VALUES=1", "/DCOD1_GSC_EXEC_ARRAYS=1",
                            f"/DCOD1_VERIFY_EVAL_SCOPE={verify}", "/Isrc/game", "/Isrc/game/cod1_gsc",
                            "/I", ROOT / "src/game", "/I", ROOT / "src/qcommon", "/arch:SSE2",
                            "/Fe:" + exe, "internal.c", "src/game/cod1_gsc/gsc_native_imports.c",
                            "src/game/cod1_gsc/gsc_session.c", "/link", "/opt:ref", "/incremental:no", "/stack:8388608"],
                           cwd=path, check=True)
            subprocess.run([path / exe], cwd=path, check=True)


if __name__ == "__main__":
    main()
