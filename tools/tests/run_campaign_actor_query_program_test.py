"""Verify the program fence on one native Actor float or stance read.

Use the actual VM developer, task, receiver and call guards and Session
validators. The GAME leases, campaign controls and animation resources are
controlled services to count each boundary and exercise revocation.
"""
import argparse
from pathlib import Path
import subprocess
import tempfile

import run_campaign_actor_classification_test as fields
from run_actor_eye_query_test import function
from run_campaign_vehicle_event_test import stage


def edit(text, old, new):
    assert text.count(old) == 1, old
    return text.replace(old, new)


RUNTIME = r"""
    int started,advancing,now_ms,stance_enabled,stance_busy,actor_float_enabled,actor_float_busy;
    uint64_t array_token;
    unsigned actor_float_mask;
    struct {uint64_t identity;} animation_namespace;
    R243StanceHost stance_host;
    R243ActorFloatHost actor_float_host;
"""

SESSION = r"""
    int actor_float_query_enabled,stance_query_enabled;
    unsigned actor_float_profile_mask;
    const void *animation_namespace_catalogs[GSC_MAP_ANIMATION_CATALOGS];
    R243StanceHost stance_provider;
    R243ActorFloatHost actor_float_provider;
"""

SERVICES = r"""
static int values,resources,leases,refuse,mutations;
static int G_Cod1ProgramValuesActive(void){return values;}
static int r237_owner_enter(GscRuntime*rt,uint64_t*root){*root=77;return rt==&r;}
static int r237_owner_current(GscRuntime*rt,uint64_t root){return root==77&&rt==&r;}
static int animation_namespace_scope(GscRuntime*rt){return rt==&r&&rt->animation_namespace_enabled;}
static int anim_data_current(GscRuntime*rt,Task*t){return t==&task&&rt->anim_data.current(rt->anim_data.receipt);}
static void r54_dirty_mark_task(GscRuntime*rt,Task*t){assert(rt==&r&&t==&task);}
static void entity_task_retire(GscRuntime*v,Task*t){r54_dirty_mark_task(v,t);t->status=TASK_DEAD;}
static int returning_body_current(GscRuntime*rt,Task*t,uint64_t root){assert(0);return 0;}
static int returning_self(GscRuntime*rt,Task*t,const GscEntityRef*e){assert(0);return 0;}
static int actor_query_member(GscRuntime*rt,Task*t,unsigned slot){return rt==&r&&t==&task&&slot==1;}
static int session_animation_resources_current(GscSession*ss){
    resources++;assert(ss==&s);
    return live&&!ss->animation_namespace_map_busy&&ss->animation_namespace_catalogs[1]!=NULL;
}
static int game_validate(void*user,const GscEntityRef*owner){
    leases++;assert(owner->slot==3||owner->slot==4);return !refuse;
}
static int foreign_validate(void*user,const GscEntityRef*owner){
    ++mutations;live=0;return game_validate(user,owner);
}
static int replacing_map(uint64_t id){
    ++mutations;live=0;task.map_certificate=r.readonly_context.map;return id==12;
}
static int replacing_allocation(void*user,const GscEntityRef*owner){
    ++mutations;live=0;s.entities.validate=EntityValidate;return EntityValidate(user,owner);
}
static int replacing_frame(void){
    ++mutations;live=0;r.readonly_context.frame_active=GscCampaignScanActive;return 1;
}
static int replacing_actor(const GscEntityRef*owner,uint64_t serial){
    ++mutations;live=0;task.certificate.current=ActorInheritedCertificate;
    return ActorInheritedCertificate(owner,serial);
}
static int outer_validate(void*user,const GscEntityRef*owner){
    ++mutations;assert(user==&s&&owner->slot==3);return 0;
}
static const R243StanceHost gameStance={NULL,game_validate,NULL,1};
static const R243ActorFloatHost gameFloat={NULL,game_validate,NULL};
const R243StanceHost*R243GameStanceHost(void){return &gameStance;}
const R243ActorFloatHost*R243GameActorFloatHost(void){return &gameFloat;}
"""

CASES = r"""
#include <stdlib.h>
static R243StanceCall sc;
static R243ActorFloatCall fc;
static void prepare(void){
    reset(0);
    memset(&sc,0,sizeof(sc));memset(&fc,0,sizeof(fc));
    values=live=1;resources=leases=refuse=mutations=0;
    s.animation_namespace_catalogs[0]=s.animation_namespace_catalogs[1]=&s;
    s.actor_float_provider=gameFloat;s.stance_provider=gameStance;
    s.actor_float_query_enabled=s.stance_query_enabled=s.actor_float_profile_mask=1;
    r.started=r.advancing=r.actor_float_enabled=r.actor_float_mask=r.actor_float_busy=1;
    r.stance_enabled=r.stance_busy=r.entity_method_busy=1;
    program.actor_float_selected=program.stance_selected=1;
    r.stance_host.user=&s;r.stance_host.validate=r243_stance_session_validate;
    r.actor_float_host.user=&s;r.actor_float_host.validate=r243_actor_float_session_validate;
    task.depth=1;task.serial=1;
    sc.id.r=fc.id.r=&r;sc.id.g=fc.id.g=&program;sc.id.t=fc.id.t=&task;
    sc.id.depth=fc.id.depth=1;sc.id.serial=fc.id.serial=1;sc.id.slot=fc.id.slot=1;
    sc.id.f=fc.id.f=&task.frames[0];sc.id.timeRoot=fc.id.timeRoot=77;sc.id.call=fc.id.call=8;
    sc.id.map=fc.id.map=r.anim_data;sc.q.entity=fc.q.entity=task.certificate.owner;
    fc.q.method=R243_ACTOR_FLOAT_PATH;fc.id.profile_mask=1;
    r243StanceActive=&sc;r243ActorFloatActive=&fc;
}
static int check(int stance){
    if(stance){
        sc.id.host=r.stance_host;sc.expected=sc.q;sc.seal=sc.id;
        return r243_stance_current_validated(&sc);
    }
    fc.id.host=r.actor_float_host;fc.expected=fc.q;fc.seal=fc.id;
    return r243_actor_float_current((void*)(uintptr_t)8);
}
static void expect(int stance,int ok,int pairs,int calls){
    int got=check(stance);
    if(got!=ok||resources!=pairs||leases!=calls)
        fprintf(stderr,"case %u stance=%d ok=%d pairs=%d validate=%d\n",cases,stance,got,resources,leases);
    assert(got==ok&&resources==pairs&&leases==calls);
    assert((stance?sc.cancelled:fc.cancelled)==!ok&&!sc.checking&&!fc.checking);
    assert(!r243ActorFloatValidationActive);
    ++cases;
}
static void exercise(int stance){
    const int ordinary=COD1_GSC_TEST_WIP?0:2;
    prepare();expect(stance,1,ordinary,1);
    /* A second current() on the same host call must observe retirement. */
    live=0;expect(stance,0,ordinary,1);assert(r.error[0]);
    prepare();refuse=1;expect(stance,0,COD1_GSC_TEST_WIP?0:1,1);
    prepare();task.certificate.serial=3;expect(stance,0,0,0);assert(task.status==TASK_DEAD);
    prepare();cod1EntityGeneration[3]++;expect(stance,0,0,0);
    prepare();live=0;expect(stance,0,0,0);assert(r.error[0]);
    prepare();s.animation_namespace_map_busy=1;expect(stance,0,1,0);
    prepare();s.animation_namespace_catalogs[1]=NULL;expect(stance,0,1,0);
    prepare();s.actor_bootstrap.placed_count=1;expect(stance,1,2,1);
    prepare();s.start_origin_enabled=1;expect(stance,1,2,1);
    prepare();s.actor_map_busy=1;expect(stance,1,2,1);
    prepare();s.actor_program_busy=1;expect(stance,1,2,1);
    prepare();cod1ScriptReservation[3]=8;expect(stance,1,2,1);
    prepare();controls=0;expect(stance,1,2,1);
    prepare();values=0;expect(stance,1,2,1);
    prepare();selected=0;expect(stance,1,2,1);
    prepare();r.readonly_context.frame_active=active;expect(stance,1,2,1);
    prepare();s.entities.validate=other_validator;expect(stance,1,2,1);
    prepare();r.readonly_context.developer_after_program=NULL;expect(stance,1,2,1);
    prepare();r.native_readonly_scan=0;expect(stance,1,2,1);
    prepare();r.r55_breakdown_scope=1;expect(stance,1,2,1);
    prepare();s.root_map.receipt++;expect(stance,1,2,1);
    prepare();s.actor_bootstrap.map_certificate.receipt++;expect(stance,1,2,1);
    prepare();sc.q.entity.slot=fc.q.entity.slot=4;expect(stance,1,2,1);
    prepare();s.actor_float_provider.user=s.stance_provider.user=&s;expect(stance,1,2,1);
    /* Callback restores the native identity before returning. Recognising
     * only the final pointers would hide the lost program certificate. */
    prepare();task.map_certificate.current=replacing_map;expect(stance,0,1,0);assert(mutations==1);
    prepare();s.entities.validate=replacing_allocation;expect(stance,0,1,0);assert(mutations==1);
    prepare();r.readonly_context.frame_active=replacing_frame;expect(stance,0,1,0);assert(mutations==1);
    prepare();task.certificate.current=replacing_actor;expect(stance,0,1,0);assert(mutations==1);
    prepare();s.actor_float_provider.validate=s.stance_provider.validate=foreign_validate;
    expect(stance,0,2,1);assert(mutations==1);
    prepare();r.stance_host.validate=r.actor_float_host.validate=outer_validate;
    expect(stance,0,0,0);assert(mutations==1);
    if(stance){
        prepare();sc.q.writeCount=1;expect(1,1,2,1);
        prepare();s.stance_provider.allowWrite=0;expect(1,1,2,1);
    }
}
int main(void){
    _set_abort_behavior(0,_WRITE_ABORT_MSG|_CALL_REPORTFAULT);
    _set_error_mode(_OUT_TO_STDERR);
    exercise(0);exercise(1);
    printf("Actor query program WIP=%d: %u checks passed\n",COD1_GSC_TEST_WIP,cases);
    return 0;
}
"""


def body(game):
    def source(name):
        return (game / "cod1_gsc" / name).read_text(encoding="utf-8")
    fields_code = fields.body(game)
    code = fields_code[:fields_code.index("static void run(const char *name,int entry,")]
    code = edit(code, '#include "gsc_session.h"', '#include "gsc_session.h"\n'
                '#include "stance-profile.h"\n#include "actor-float-profile.h"\n'
                'typedef struct {int pc,fn;} Frame;\nenum {MAX_FRAMES=2};')
    code = edit(code, "    int status,context_retired;",
                "    int status,context_retired,depth; uint64_t serial; Frame frames[MAX_FRAMES];")
    code = edit(code, "struct GscProgram {", "struct GscProgram {\n"
                "    int stance_selected; unsigned actor_float_selected; uint64_t function_program_token;")
    code = edit(code, "struct GscRuntime {", "struct GscRuntime {" + RUNTIME)
    code = edit(code, "struct GscSession {", "struct GscSession {" + SESSION)
    code = edit(code, "static int controls,selected;", "static int controls,selected,live;")
    code = edit(code, "return receipt==9;", "return live&&receipt==9;")
    code = edit(code, function(code,"static int entity_task_current(GscRuntime *rt)"),
                "static int entity_task_current(GscRuntime *);\n")
    code += SERVICES
    state = source("gsc_vm_state.inc")
    anim = source("gsc_vm_r232_actor_animations.inc")
    code += function(source("gsc_vm_r232_developer.inc"), "static int developer_runtime_read(")
    code += function(source("gsc_vm_r232_developer.inc"), "static int developer_runtime_current(")
    code += fields.actor_only_bsp_reader(state)
    code += function(state, "static int readonly_context_selected(const GscRuntime *r,")
    code += function(anim, "static int actor_same_native_reader(")
    for name in ("entity_owner_current", "entity_certificate_read", "entity_certificate_current", "entity_task_current", "entity_validate_read",
                 "state_entity_live_read", "actor_query_entry"):
        code += function(state, "static int " + name + "(")
    code += state[state.index("typedef int (*ActorQueryValidator)"):state.index("/* The selected Session validator")]
    for name, prefix in (("actor-float", "r243_actor_float"), ("stance", "r243_stance")):
        vm = source(name+"-vm.inc")
        code += vm[:vm.index("static int " + prefix + "_vm_private(")]
        code += function(vm, "static int " + prefix + "_scope(")
        if name == "actor-float":
            code += function(vm, "int R243ActorFloatRuntimeMaskCurrent(")
            code += function(vm, "static int r243_actor_float_current(")
        else:
            code += function(vm, "static int r243_stance_current_validated(")
        session = source(name+"-session.inc")
        if name == "actor-float":
            code += session[:session.index("static int r243_actor_float_session_private(")]
            code += function(session, "static int r243_actor_float_validation_scope(")
        code += session[session.index("static int "+prefix+"_session_validate_core("):
                        session.index("static int "+prefix+"_session_query(")]
    session = source("gsc_session.c")
    code += "#if COD1_GSC_TEST_WIP\n"
    code += session[session.index("typedef int (*SessionActorQueryValidator)"):
                    session.index("/* Recognize the actual native classifier")]
    return code + "#endif\n" + CASES


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--asan", action="store_true")
    args = parser.parse_args()
    with tempfile.TemporaryDirectory() as work:
        path = Path(work)
        stage(path)
        fixture = body(path / "src/game")
        (path / "query_program.c").write_text(fixture, encoding="utf-8")
        flags = ["/Od", "/fsanitize=address", "/Zi"] if args.asan else ["/O2"]
        for campaign in (0, 1):
            subprocess.run(["cl", "/nologo", "/W3", "/MT", "/std:c11", *flags,
                            "/D_CRT_SECURE_NO_WARNINGS", "/Isrc/game", "/Isrc/game/cod1_gsc",
                            f"/DCOD1_GSC_TEST_WIP={campaign}", f"/Fequery_program_{campaign}.exe",
                            "query_program.c", "/link",
                            "/incremental:no"], check=True, cwd=path)
            subprocess.run([path / f"query_program_{campaign}.exe"], check=True, cwd=path)


if __name__ == "__main__":
    main()
