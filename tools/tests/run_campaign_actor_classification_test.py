"""Read the same Actor fields through the VM, Session and GAME predicates.

Use the actual native dispatchers and allocation selector. The execution
certificate, map membership, grenade items, registration and retirement are
controlled services so the test can count each fence and revoke each grant.
"""
import argparse
from pathlib import Path
import subprocess
import tempfile

from run_actor_eye_query_test import function
from run_campaign_vehicle_event_test import CAMPAIGN, stage


PRE = r"""
#include "gsc_session.h"
#include <assert.h>
#include <stdio.h>
#include <string.h>
#define Q_stricmp _stricmp
enum { TASK_READY=1,TASK_DEAD=2,MAX_GENTITIES=32 };
typedef struct {
    int status,context_retired;
    GscMapExecutionCertificate map_certificate;
    GscEntityExecutionCertificate certificate;
    struct {uint64_t serial;} returned_body;
} Task;
struct GscProgram {
    int developer_value_only,developer_selected,map_developer_selected;
    GscDeveloperScriptSelection developer;
};
struct GscRuntime {
    GscEntityHost entities;
    GscEntityFieldHost entity_fields;
    int anim_data_enabled,animation_namespace_enabled,animation_refs_enabled,developer_admitted;
    GscMapExecutionCertificate anim_data;
    GscDeveloperScriptSelection developer_admission;
    GscReadOnlyContext readonly_context;
    GscProgram *program;
    Task *executing_task;
    void *readonly_entity_user;
    int (*readonly_entity_validate)(void *,const GscEntityRef *);
    int native_readonly_scan,map_actor_animations_enabled,r55_breakdown_scope;
    int state_enabled,state_arena_busy,entities_enabled,entity_fields_enabled;
    int entity_prepare_busy,entity_certificate_busy,entity_field_busy,entity_method_busy;
    char error[64];
};
struct GscSession {
    GscRuntime *runtime;
    GscProgram *program;
    int start_origin_enabled,turret_program_enabled,actor_program_busy,animation_namespace_map_busy;
    GscSessionSnapshot view;
    int busy,abort_requested,actor_map_busy,entities_enabled,actor_construct_running,actor_bootstrap_running;
    int map_actor_program_enabled,actor_program_enabled,actor_bootstrap_enabled,root_map_enabled;
    int composed_map_items_enabled,grenade_items_enabled,declaration_items_enabled;
    int turret_program_admitted,map_developer_selected,developer_selected,animation_namespace_enabled;
    struct {unsigned count;} map_animation_names;
    GscMapExecutionCertificate root_map,animation_namespace_map;
    GscDeveloperScriptSelection developer;
    GscSessionActorBootstrapHost actor_bootstrap;
    GscEntityFieldHost grenade_item_fields;
    GscEntityHost entities;
};
static GscRuntime r;
static GscSession s;
static GscProgram program;
static Task task;
static struct { uint64_t receipt; int runComplete,placedRows; } cod1ActorPrefix;
static uint32_t cod1ScriptReservation[MAX_GENTITIES],cod1EntityGeneration[MAX_GENTITIES];
static int cod1EntityReady,expired,removeRef,retired,maps,reserved,items,checks,scans,malformed,changed,foreign;
static unsigned cases;
static int rfail(GscRuntime *rt,int line,const char *msg,...){
    (void)line;(void)msg;rt->error[0]=1;return 0;
}
static int str_copy(char *out,size_t bytes,const char *name){
    assert(strlen(name)<bytes);strcpy(out,name);return 1;
}
static void EntityError(char *error,size_t n,const char *msg){
    if(n){assert(strlen(msg)<n);strcpy(error,msg);}
}
static int state_ref_equal(const GscEntityRef *a,const GscEntityRef *b){
    return a->epoch==b->epoch&&a->slot==b->slot&&a->generation==b->generation;
}
/* Foreign frame observer. At the second map read it can retire the
 * issuing task even after the classifier itself returned a valid type. */
static int classify_expire(void){
    if(maps>=2){++foreign;retired=1;}
    return 1;
}
static int entity_task_current(GscRuntime *rt){
    assert(!rt->entity_field_busy);checks++;
    if(rt->readonly_context.frame_active==classify_expire)(void)rt->readonly_context.frame_active();
    if(removeRef)rt->entity_fields.read_reference=NULL;
    if(retired){task.status=TASK_DEAD;return 0;}
    return 1;
}
static int entity_field_finish(GscRuntime *rt,const GscEntityRef *owner,int line,int *checked){
    (void)line;assert(rt==&r&&owner&&!r.entity_field_busy);scans++;
    if(checked)*checked=1;
    return 1;
}
static int G_Cod1EntitySameAllocation(const GscEntityRef *ref){
    return ref->epoch==7&&ref->slot<MAX_GENTITIES&&ref->generation==cod1EntityGeneration[ref->slot];
}
static int G_Cod1VehicleBodyPublished(const GscEntityRef *ref){reserved++;return ref->generation==8;}
static int session_entity_validate(void *user,const GscEntityRef *q){
    return user==&s&&s.entities.validate(s.entities.user,q);
}
static int other_validator(void *user,const GscEntityRef *q){(void)user;return q->epoch!=0;}
static int active(void){return !retired;}
static int ActorInheritedCertificate(const GscEntityRef *ref,uint64_t serial){return serial==4&&ref->slot==3;}
static int observer(const GscEntityRef *ref,uint64_t serial){return serial==3&&ref->slot==5;}
static int controls,selected;
static GscSession *gscTestSession=&s;
static uint64_t gscTestId=11;
static struct {uint64_t epoch;}gscNativeProgram={7};
static struct {uint64_t token;}gscMapDeveloper={9};
static int GscCampaignProgramCurrent(uint64_t receipt){return receipt==7;}
static int GscMapDeveloperCurrent(uint64_t receipt){return receipt==9;}
static int GscMapDeveloperAfterProgram(uint64_t a,uint64_t b,uint64_t c){return a&&b&&c;}
static int G_Cod1ProgramControlsActive(void){return controls;}
static int GscNativeProgramControlsSelected(void){return selected;}
static int GscCampaignScanActive(void){return 1;}
static int Cod1ActorBspCohortCurrent(uint64_t receipt){++maps;return receipt==12&&!expired;}
static int foreign_map(uint64_t receipt){foreign++;retired=1;return receipt==12;}
static void session_terminal(GscSession *ss,const char *reason){
    (void)reason;ss->view.error[0]=1;
}
static int session_grenade_item_classify(void *u,const GscEntityRef *e,const char *name,char *err,size_t cap){
    (void)err;(void)cap;items++;assert(u==&s&&e&&!strcmp(name,"count"));return GSC_ENTITY_FIELD_VALUE;
}
static int read_ref(void *u,const GscEntityRef *q,const char *name,GscEntityRef *out,char *err,size_t n){
    (void)u;(void)q;(void)out;(void)name;(void)err;(void)n;return 1;
}
static int external(void *u,const GscEntityRef *q,const char *name,char *err,size_t n){
    (void)u;(void)name;(void)err;(void)n;foreign++;
    if(changed)((GscEntityRef*)q)->slot++;
    return malformed?77:GSC_ENTITY_FIELD_REFERENCE;
}
"""


CASES = r"""
static void reset(int composed){
    GscMapExecutionCertificate map={12,Cod1ActorBspCohortCurrent};
    GscMapExecutionCertificate animation={7,GscCampaignProgramCurrent},developer={9,GscMapDeveloperCurrent};
    GscEntityRef owner={7,3,8};
    memset(&s,0,sizeof(s));memset(&r,0,sizeof(r));memset(&task,0,sizeof(task));
    memset(&program,0,sizeof(program));memset(cod1ScriptReservation,0,sizeof(cod1ScriptReservation));
    cod1EntityReady=1;cod1EntityGeneration[3]=cod1EntityGeneration[4]=8;
    cod1ActorPrefix.receipt=12;cod1ActorPrefix.runComplete=1;cod1ActorPrefix.placedRows=0;
    expired=removeRef=retired=maps=reserved=items=checks=scans=malformed=changed=foreign=0;
    s.busy=1;s.view.state=GSC_SESSION_RUNNING;s.view.session_id=11;s.view.logical_ms=1200;
    s.actor_bootstrap_enabled=s.entities_enabled=s.actor_program_enabled=s.map_actor_program_enabled=1;
    s.composed_map_items_enabled=s.grenade_items_enabled=composed;
    s.map_developer_selected=s.developer_selected=s.animation_namespace_enabled=s.root_map_enabled=1;
    s.animation_namespace_map=s.root_map=animation;s.developer.certificate=developer;
    s.map_animation_names.count=2;s.actor_bootstrap.map_certificate=map;
    s.actor_bootstrap.spawner_count=2;s.actor_bootstrap.fields.classify=EntityRuntimeFieldClassify;
    s.entities.validate=EntityValidate;s.runtime=&r;s.program=&program;
    program.developer_selected=program.map_developer_selected=1;program.developer.certificate=developer;
    r.anim_data_enabled=r.animation_namespace_enabled=1;r.anim_data=animation;
    r.readonly_context.developer_after_program=GscMapDeveloperAfterProgram;
    r.readonly_context.developer_program=animation;task.map_certificate=map;
    controls=selected=1;
    r.program=&program;r.state_enabled=r.entities_enabled=r.entity_fields_enabled=1;
    r.entity_fields.classify=composed?session_map_item_actor_classify:session_actor_classify;
    r.entity_fields.read_reference=read_ref;r.entity_fields.user=r.readonly_entity_user=r.entities.user=&s;
    r.readonly_entity_validate=r.entities.validate=session_entity_validate;
    r.readonly_context.actor_current=ActorInheritedCertificate;r.readonly_context.frame_active=GscCampaignScanActive;
    r.readonly_context.animation=animation;r.readonly_context.developer=developer;r.readonly_context.map=map;
    r.native_readonly_scan=r.map_actor_animations_enabled=1;r.executing_task=&task;
    task.status=TASK_READY;task.certificate.owner=owner;task.certificate.serial=4;task.certificate.current=ActorInheritedCertificate;
}
static void run(const char *name,int entry,int result,int fences,int expectedScans){
    int checked=0;
    GscEntityRef input={7,3,8},before=input;
    int got=entity_field_classify_read(&r,&input,name,21,&checked,entry);
#if !defined(COD1_GSC_TEST_WIP) || !COD1_GSC_TEST_WIP
    if(!fences&&expectedScans)fences=1;
#endif
    assert(got==result&&checks==fences&&scans==expectedScans&&checked==expectedScans);
    assert(!r.entity_field_busy&&!memcmp(&input,&before,sizeof(input)));
    ++cases;
}
int main(void){
    int c;
    for(c=0;c<=1;++c){
        /* Only the real allocation and frame readers can cover this capture. */
        for(int variant=0;variant<14;variant++){
            reset(c);
            if(variant==1)s.entities.validate=other_validator;
            if(variant==2)s.entities.user=&s;
            if(variant==3)r.readonly_context.actor_current=observer;
            if(variant==4)r.readonly_context.frame_active=classify_expire;
            if(variant==5)r.readonly_context.frame_active=active;
            if(variant==6)cod1ScriptReservation[3]=8;
            if(variant==7)r.entities.validate=other_validator;
            if(variant==8)s.abort_requested=1;
            if(variant==9)s.entities_enabled=0;
            if(variant==10)s.runtime=NULL;
            if(variant==11)s.busy=0;
            if(variant==12)r.readonly_context.map.receipt++;
            if(variant==13)r.entities.user=NULL;
            assert(gsc_session_actor_receiver_read(&r,&r.readonly_context,r.entities.user,
                r.entities.validate,&task.certificate.owner)==(variant==0));
            assert(!checks&&!scans&&!foreign&&!maps);
            ++cases;
        }
        static const char *names[]={"anim_pose","ANIM_POSE","other_field","enemy","grenade","FavoriteEnemy","target","targetname"};
        static const int types[]={1,1,0,2,2,3,1,1};
        unsigned n;
        for(n=0;n<sizeof(types)/sizeof(types[0]);++n){
            reset(c);run(names[n],1,types[n],0,1);assert(maps==2);
            reset(c);run(names[n],0,types[n],1,1);assert(maps==2);
            reset(c);assert(entity_field_classify(&r,&task.certificate.owner,names[n],21)==types[n]);
            assert(maps==2&&checks==1&&scans==1);++cases;
        }
#define COLD(statement) do { reset(c);statement;run("anim_pose",1,1,1,1); } while(0)
        COLD(task.certificate.owner.slot=4);
        COLD(task.context_retired=1);
        COLD(task.map_certificate.receipt++);
        COLD(task.map_certificate.current=foreign_map);
        COLD(task.certificate.current=r.readonly_context.actor_current=observer);
        COLD(r.readonly_context.developer_after_program=NULL);
        COLD(r.readonly_context.developer_program.receipt++);
        COLD(r.anim_data.receipt++);
        COLD(r.developer_admitted=1);
        COLD(r.animation_refs_enabled=1);
        COLD(s.start_origin_enabled=1);
        COLD(s.turret_program_enabled=1);
        COLD(s.actor_program_busy=1);
        COLD(controls=0);
        COLD(selected=0);
        reset(c);task.map_certificate=s.root_map;run("anim_pose",1,1,0,1);
        reset(c);task.map_certificate.receipt=0;run("anim_pose",1,1,0,1);
        COLD(task.certificate.serial=0);
        COLD(task.certificate.current=observer);
        COLD(task.returned_body.serial=1);
        COLD(task.status=TASK_DEAD);
        COLD(program.developer_value_only=1);
        COLD(r.native_readonly_scan=0);
        COLD(r.r55_breakdown_scope=1);
        COLD(r.readonly_context.frame_active=NULL);
        COLD(r.readonly_context.frame_active=active);
        reset(c);r.readonly_context.frame_active=classify_expire;
        run("anim_pose",1,-2,1,0);assert(maps==2&&foreign==1&&task.status==TASK_DEAD&&!r.error[0]);
        COLD(r.readonly_context.map.receipt++);
        COLD(r.readonly_entity_validate=other_validator);
        COLD(r.entities.validate=r.readonly_entity_validate=other_validator);
        COLD(r.readonly_entity_user=NULL);
        COLD(r.map_actor_animations_enabled=0);
        COLD(s.turret_program_admitted=1);
        COLD(s.actor_bootstrap.placed_count=1);
        COLD(s.actor_bootstrap.spawner_count=0);
        COLD(s.actor_bootstrap.fields.user=&s);
        COLD(s.declaration_items_enabled=1);
        COLD(s.entities.validate=other_validator);
        COLD(s.entities.user=&s);
        COLD(cod1ActorPrefix.receipt++);
        COLD(cod1ActorPrefix.runComplete=0);
        COLD(cod1ActorPrefix.placedRows=1);
        COLD(cod1ScriptReservation[3]=8);assert(reserved==1);
        reset(c);run("CoUnT",1,1,1,1);assert(items==c&&maps==(c?0:2));
        reset(c);r.entity_fields.read_reference=NULL;run("enemy",1,-1,1,0);assert(r.error[0]);
        reset(c);expired=1;run("anim_pose",1,-1,1,0);assert(maps==1&&r.error[0]);
        reset(c);cod1EntityGeneration[3]++;run("anim_pose",1,-1,1,0);assert(maps==2&&r.error[0]);
        reset(c);s.actor_map_busy=1;run("anim_pose",1,-1,1,0);assert(s.abort_requested);
        reset(c);s.actor_bootstrap.fields.classify=external;run("enemy",1,2,1,1);assert(foreign==1);
        reset(c);s.actor_bootstrap.fields.classify=external;changed=1;run("enemy",1,-1,1,0);
        reset(c);s.actor_bootstrap.fields.classify=external;malformed=1;run("enemy",1,-1,1,0);
        reset(c);r.entity_fields.classify=external;removeRef=1;run("enemy",1,-1,1,0);
        reset(c);s.actor_bootstrap.map_certificate.current=r.readonly_context.map.current=foreign_map;
        run("anim_pose",1,-2,1,0);assert(foreign==2&&task.status==TASK_DEAD&&!r.error[0]);
        reset(c);r.entity_method_busy=1;run("enemy",1,-1,0,0);assert(!maps&&r.error[0]);
        reset(c);r.entity_prepare_busy=1;run("enemy",1,-1,0,0);assert(!maps&&r.error[0]);
    }
    printf("PASS %u Actor classification cases, campaign=%d\n",cases,COD1_GSC_TEST_WIP);
    return 0;
}
"""

def actor_only_bsp_reader(state):
    """Use the production provider check. An Actor fixture must never bind a BSP reader."""
    reader = function(state, "static int readonly_bsp_thread(")
    boundary = reader.index("    if(r->executing_task!=task")
    # Scheduling and pinned main-entry tasks are exercised in vm_local_read.
    return reader[:boundary] + '    assert(0 && "unexpected BSP provider in Actor fixture");\n    return 0;\n}\n'


def body(game):
    cod = game / "cod1_gsc"
    def source(name):
        return (cod / name).read_text(encoding="utf-8")
    def host(name):
        return (CAMPAIGN / "src/game/gsc_host" / name).read_text(encoding="utf-8")
    vm = source("gsc_vm_entity_fields.inc")
    boot = source("gsc_session_actor_bootstrap.inc")
    item = source("gsc_session_map_item_actor_fields.inc")
    session = source("gsc_session.c")
    native = host("g_cod1_entity_host.c")
    script = host("g_cod1_actor_script_fields.inc")
    prefix = host("g_cod1_actor_bootstrap_host.inc")
    classify = function(script, "static int ActorScriptClassify(")
    # The classifier consumes a VM expression read. Pull the actual enum
    # and predicate into this fixture and the callers that share its body.
    developer = source("gsc_vm_r232_developer.inc")
    fragments = [PRE, developer[:developer.index("static int developer_runtime_read(")],
                 function(native, "static int EntityValidate( void *user,"),
                 classify.replace("../cod1_gsc/", ""),
                 function(native, "static const char *EntityTargetName("),
                 function(native, "static int EntityRuntimeFieldClassify("),
                 function(native, "int G_Cod1NativeActorReader("),
                 function(native, "int G_Cod1NativeActorClassifier("),
                 function(prefix, "int G_Cod1NativeAnimationCohort("),
                 function(boot, "static int session_actor_map_current("),
                 function(boot, "static int session_actor_ready("),
                 function(boot, "static int session_actor_name("),
                 function(boot, "static int session_actor_ref_same("),
                 function(boot, "static int session_actor_classify("),
                 item[item.index("typedef struct {uint64_t id;"):item.index("static int session_map_item_actor_read(")],
                 function(session, "static int session_map_scan_matches("),
                 function(host("g_cod1_gsc_test.c"), "int G_Cod1NativeAnimationFrame("),
                 function(host("g_cod1_gsc_test.c"), "int G_Cod1NativeAnimationPair("),
                 function(source("gsc_vm_state.inc"), "static int readonly_certificate_matches("),
                 function(source("gsc_vm_state.inc"), "static int readonly_developer_selected("),
                 function(source("gsc_vm_state.inc"), "GscDeveloperAfterProgram gsc_runtime_namespace_developer("),
                 function(boot, "static int session_actor_native_pair("),
                 function(session, "int gsc_session_actor_receiver_read("),
                 function(session, "int gsc_session_actor_classification("),
                 function(vm, "static int entity_field_begin("),
                 function(vm, "static int entity_field_actor_classification("),
                 function(vm, "static int entity_field_classification_known("),
                 function(vm, "static int entity_field_classify_read("),
                 function(vm, "static int entity_field_classify("),
                 CASES]
    return "\n".join(fragments)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--asan", action="store_true")
    args = parser.parse_args()
    with tempfile.TemporaryDirectory() as work:
        path = Path(work)
        stage(path)
        code = body(path / "src/game")
        (path / "classify.c").write_text(code, encoding="utf-8")
        flags = ["/Od", "/fsanitize=address", "/Zi"] if args.asan else ["/O2"]
        for campaign in (0, 1):
            subprocess.run(["cl", "/nologo", "/W3", "/MT", "/std:c11", *flags,
                            "/D_CRT_SECURE_NO_WARNINGS", "/Isrc/game", "/Isrc/game/cod1_gsc",
                            f"/DCOD1_GSC_TEST_WIP={campaign}", "classify.c", "/link",
                            "/incremental:no"], check=True, cwd=path)
            subprocess.run([path / "classify.exe"], check=True, cwd=path)


if __name__ == "__main__":
    main()
