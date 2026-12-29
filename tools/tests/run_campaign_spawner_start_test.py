"""Verify the spawner-only constructor, hook, node-owner and map-entry sequence."""
import argparse
from pathlib import Path
import subprocess
import tempfile

from gsc_unexpected_readers import NO_ANIMATION, NO_PLACED_ACTOR
from run_campaign_vehicle_event_test import CAMPAIGN, stage

CHECK = r"""
#include <assert.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include "gsc_session.c"
""" + NO_PLACED_ACTOR + NO_ANIMATION + r"""

void __cdecl G_Printf(const char*fmt,...){(void)fmt;}

enum { STALE_ENTITY=1, SHORT_PLAN, STALE_PROGRAM, BAD_GRAPH, TWICE, WRONG_COUNT, STALE_MAP, INCOMPLETE, ENTRY_VM, ENTRY_WAIT, ENTRY_MISMATCH };
static unsigned fault, spawners, seen, phase;
static GscEntityRef ref={47,15,2};

static int owns(uint64_t receipt){return receipt==113 && !(fault==STALE_MAP&&phase==3);}
/* The spawner-only cohort has a real, foreign map reader. Require
 * the ordinary VM callback and its full post-call checks for this map. */
static unsigned map_queries;
int G_Cod1PlacedMapRead(GscMapExecutionCertificate map){
    assert(map.current==owns&&map.receipt==113);
    ++map_queries;
    return 0;
}
static int current(void*u,uint64_t epoch,uint64_t receipt){return epoch==47&&owns(receipt);}
static int alive(void*u,const GscEntityRef*e){
    return e->epoch==ref.epoch&&e->generation==ref.generation&&e->slot>=15&&e->slot<15+spawners;
}
static int valid(const GscEntityRef*e,uint64_t id){
    return alive(NULL,e)&&id==e->slot+100&&!(fault==STALE_ENTITY&&e->slot==15+spawners-1);
}
static int lookup(void*u,const char*name,const char*key,GscEntityRef*out,int*found,char*err,size_t cap){
    *found=!strcmp(name,"beacon")&&!strcmp(key,"targetname");*out=ref;return 1;
}
static int record(void*u,const GscEntityRef*e,const float xyz[3],char*err,size_t cap){
    assert(alive(NULL,e)&&xyz[1]==0&&xyz[2]==0);
    if(seen<spawners){assert(!phase&&e->slot==15+seen&&xyz[0]==1);}
    else assert(seen==spawners&&phase==3&&e->slot==15&&xyz[0]==42);
    ++seen;return 1;
}
static int fog(void*u,const GscFogEvent*v){abort();return 0;}
static void retire(uint64_t id){assert(id==733);}
static int construct(void*u,const GscActorBootstrapServices*api,char*err,size_t cap){
    assert(api->current(api->context)&&api->program_identity(api->context));
    assert(!phase&&!seen&&api->placed_cohort&&api->adopt_bsp_entity);
    return 1;
}
static int run(void*u,const GscActorBootstrapServices*api,char*err,size_t cap){
    GscEntityHookBootstrapEntry plan[80]={0};GscEntityHookBootstrapResult result;
    unsigned i;
    assert(spawners<80&&api->current(api->context));
    for(i=0;i<=spawners;i++){
        GscEntityHookBootstrapEntry *h=plan+i;
        strcpy(h->module,"aitype/fixture");
        h->map_certificate.receipt=113;h->map_certificate.current=owns;
        if(i==1){strcpy(h->function,"precache");h->kind=GSC_HOOK_ROOT_GLOBAL;continue;}
        strcpy(h->function,"spawner");h->kind=GSC_HOOK_ROOT_ENTITY;
        h->entity_certificate.owner=ref;h->entity_certificate.owner.slot+=i?i-1:0;
        h->entity_certificate.serial=h->entity_certificate.owner.slot+100;h->entity_certificate.current=valid;
    }
    if(fault==INCOMPLETE)return api->postcohort_node_owners(api->context,err,cap);
    if(!api->start_entity_hooks(api->context,plan,spawners+(fault!=SHORT_PLAN),NULL,&result,err,cap))return 0;
    assert(result.attempted==spawners+1&&seen==spawners);
    if(fault>=ENTRY_VM){
        /* Isolate the first placed entry after real hooks, without asking
         * this spawner-only fixture to accept a changed map or start main. */
        SessionActorBootstrapLease *lease=api->context;
        GscEntityScriptEntry entry={0};
        GscEntityExecutionCertificate cert={0};
        GscEntityScriptRun out={0};
        strcpy(entry.module,"aitype/fixture");
        strcpy(entry.function,fault==ENTRY_WAIT?"hold":"bad");
        entry.entity=cert.owner=ref;cert.serial=ref.slot+100;cert.current=valid;
        assert(lease->split&&lease->hooks_returned&&!lease->constructed);
        lease->session->actor_bootstrap.placed_count=lease->constructed=1;
        lease->constructed_entries[0]=entry;
        if(fault==ENTRY_MISMATCH)entry.entity.generation++;
        assert(!api->enter_constructed_entity(api->context,&entry,&cert,&out,err,cap));
        assert(lease->failed&&!lease->service_busy);
        if(fault==ENTRY_VM)assert(strstr(err,"division by zero")&&strstr(err,"aitype/fixture"));
        if(fault==ENTRY_WAIT)assert(strstr(err,"synchronously")&&out.status==GSC_ENTITY_ENTRY_SLEEPING);
        if(fault==ENTRY_MISMATCH)assert(strstr(err,"identity")&&!lease->prepared);
        return 0;
    }
    if(!api->postcohort_node_owners(api->context,err,cap))return 0;
    if(fault==TWICE)return api->postcohort_node_owners(api->context,err,cap);
    return 1;
}
/* Stand in for the physical world only. Session and the VM each check
 * the native scope and retained witness at all three boundaries. */
int G_Cod1ComposedOwnerStep(GscSession*s,uint64_t id,uint64_t receipt,const void*grant,
                            const GscSessionActorBootstrapHost*h,uint32_t count,int step,int keep){abort();return 0;}
int G_Cod1PostCohortReaders(GscMapExecutionCertificate a,GscMapExecutionCertificate b,
                            int(*p)(void*,uint64_t,uint64_t),int(*q)(void*,uint64_t,uint64_t)){return 0;}
int G_Cod1ActorPostCohortNative(GscSession*s,uint64_t id,uint64_t receipt,const void*grant,char*e,size_t cap){
    assert(id==8&&receipt==733&&seen==spawners&&phase==0);
    assert(gsc_session_postcohort_native_scope(s,id,receipt,grant,1));
    assert(gsc_session_postcohort_graph_current(s,id,receipt));
    ++phase;return 1;
}
int G_Cod1ActorPostCohortNativeCheck(GscSession*s,uint64_t id,uint64_t receipt,const void*grant){
    assert(phase==1&&gsc_session_postcohort_native_scope(s,id,receipt,grant,2));
    ++phase;return fault!=BAD_GRAPH;
}
int G_Cod1ActorPostCohortNativeFinish(GscSession*s,uint64_t id,uint64_t receipt,const void*grant,int keep){
    assert(phase==2&&gsc_session_postcohort_native_scope(s,id,receipt,grant,3));
    assert(keep==(fault!=BAD_GRAPH));++phase;return keep;
}
static void check(int ok,GscSession*s,const char*why){
    if(!ok){fprintf(stderr,"fault %u, seen %u, phase %u: %s %s %s\n",fault,seen,phase,why,s->view.error,
                    s->runtime?gsc_runtime_error(s->runtime):"");abort();}
}
static void trial(unsigned count,unsigned mode){
    GscEntityHost entities={NULL,lookup,record,alive};
    GscEntityAccessHost access={0};
    GscEntityControlHost controls={0};
    GscSession *s=calloc(1,sizeof(*s));char err[512]={0};
    GscProgram*g=gsc_program_create_with_structs();GscRuntime*r;int ok;
    GscSessionActorBootstrapHost*h=&s->actor_bootstrap;
    fault=mode;spawners=count;phase=seen=0;
    assert(s&&g);
    GscSessionNodeProgramPlan plan={0};
    GscSessionNodeScriptAdmission admission={0};
    const int named=count==73;
    const char name[64]="vault";
    s->view.state=GSC_SESSION_EMPTY;s->modules_enabled=s->function_refs_enabled=s->lifetime_enabled=1;
    s->actor_program.current=current;s->actor_program.receipt=113;s->actor_program.epoch=47;
    plan.current=current;plan.epoch=47;plan.receipt=113;
    assert(!gsc_session_select_node_program(s,&plan,err,sizeof(err)));
    s->actor_program_enabled=s->root_map_enabled=s->map_actor_program_enabled=1;
    ++plan.epoch;assert(!gsc_session_select_node_program(s,&plan,err,sizeof(err)));--plan.epoch;
    ++plan.receipt;assert(!gsc_session_select_node_program(s,&plan,err,sizeof(err)));--plan.receipt;
    if(named){plan.scripts.count=1;strcpy(plan.scripts.names[0],name);}
    check(gsc_session_select_node_program(s,&plan,err,sizeof(err)),s,err);
    assert(!gsc_session_select_node_program(s,&plan,err,sizeof(err)));
    admission.epoch=47;admission.selection.scripts=plan.scripts;
    admission.selection.map_certificate.receipt=113;admission.selection.map_certificate.current=owns;
    GscNodeScriptNames other={0};other.count=!named;strcpy(other.names[0],name);
    assert(!session_node_names_equal(&admission.selection.scripts,&other));
    assert(session_node_names_equal(&admission.selection.scripts,&plan.scripts));
    controls.setorigin=record;
    assert(gsc_program_select_r237_frame_buckets(g)&&gsc_program_select_r243_thread_start(g));
    assert(gsc_program_select_r233_owned_numeric_delete(g)&&gsc_program_select_r238_array_value_cow(g));
    check(gsc_module_compile(g,"maps/caller",
          "main(){ a=getent(\"beacon\",\"targetname\"); level.copy[0][1]=100;"
          " a setorigin((level.ready+level.alias[0][1]+level.copy[0][1]-107,0,0)); }",err,sizeof(err))&&
          gsc_module_compile(g,"aitype/fixture",
          /* More than 256 temporary arrays over the real bootstrap sequence.
           * The first global hook captures two roots sharing a nested array. */
          "spawner(){ for(i=0;i<6;i++) x=variant(i); self setorigin((x[1]-4,0,0)); }"
          "variant(i){ a=[]; a[1]=i; return a; }"
          "precache(){ level.ready=42; b=[]; b[0]=variant(7); level.alias=b; level.copy=b; }"
          "bad(){ fail(); } fail(){ x=7/(level.ready-42); } hold(){ wait 1; }",err,sizeof(err))&&
          (!named||gsc_module_compile(g,"animscripts/traverse/vault","main(){}",err,sizeof(err)))&&
          gsc_program_link_with_structs(g,"maps/caller",err,sizeof(err)),s,err);
    s->program=g;s->view.state=GSC_SESSION_COMPILED;s->view.session_id=8;s->node_script_phase=2;
    check(gsc_session_admit_node_scripts(s,8,&admission,err,sizeof(err)),s,err);
    assert(!gsc_session_admit_node_scripts(s,8,&admission,err,sizeof(err)));
    s->runtime=r=gsc_runtime_new_with_structs(g,fog,NULL,&entities,&access,&controls,
        NULL,NULL,NULL,NULL,NULL,NULL,NULL,NULL,NULL,NULL,NULL,NULL,NULL,NULL,NULL,NULL,NULL,NULL,NULL,NULL,NULL,NULL,NULL,NULL,NULL,NULL,err,sizeof(err));
    check(r!=NULL,s,err);
    assert(gsc_runtime_select_r237_frame_buckets(r)&&gsc_runtime_select_r243_thread_start(r));
    assert(gsc_runtime_select_sparse_numeric_arrays(r)&&gsc_runtime_select_r233_owned_numeric_delete(r));
    assert(gsc_runtime_select_r238_array_value_cow(r));
    check(gsc_runtime_select_stack_vm(r,err,sizeof(err)),s,err);
    s->actor_bootstrap_enabled=1;
    s->actor_program.module_count=h->module_count=1;
    strcpy(h->module_roots[0],"aitype/fixture");strcpy(s->actor_program.module_roots[0],h->module_roots[0]);
    h->construct=construct;h->run=run;h->placed_cohort=1;h->spawner_count=count;h->bsp_epoch=47;
    h->map_certificate.receipt=113;h->map_certificate.current=owns;
    s->view.state=GSC_SESSION_PREPARED;s->view.session_id=8;
    s->node_graph_id=8;s->node_graph_receipt=733;s->node_graph_retire=retire;
    s->busy=1;
    check(session_node_scripts_publish(s)&&s->node_script_phase==3,s,"publish");
    assert(!gsc_runtime_node_scripts_build(r,&plan.scripts));
    s->busy=0;
    assert(gsc_session_node_script_map_matches(s,8,&admission.selection.map_certificate));
    GscNodeScriptRef cached=gsc_session_node_script_lookup(s,8,name);
    assert(!!cached.cache==named&&!!cached.entry==named);
    assert(gsc_session_node_script_current(s,8,cached)==named);
    assert(session_actor_spawners_only(s,h));
    h->spawner_count=0;assert(!session_actor_spawners_only(s,h));h->spawner_count=count;
    s->bsp_count=1;assert(!session_actor_spawners_only(s,h));s->bsp_count=0;
    s->bsp_promoted=1;assert(!session_actor_spawners_only(s,h));s->bsp_promoted=0;
    if(mode==STALE_PROGRAM)h->bsp_epoch++;
    ok=gsc_session_construct_actors(s,8,err,sizeof(err));
    if(mode==STALE_PROGRAM)assert(!ok&&!s->actor_construct_complete);
    else{
        check(ok&&s->actor_construct_complete&&!s->actor_construct_count,s,err);
        s->view.state=GSC_SESSION_RUNNING;s->busy=1;
        ok=session_actor_prelude(s,err,sizeof(err));
        if(!mode||mode==WRONG_COUNT){
            check(ok&&phase==3&&seen==count&&gsc_placed_cohort_current(r,8),s,err);
            ok=gsc_start_configured_main_after_cohort(r,&h->map_certificate,8,mode==WRONG_COUNT?1:0);
            if(!mode){
                check(ok&&seen==count+1&&!gsc_active_threads(r),s,err);
                assert(!gsc_placed_cohort_current(r,8)&&!gsc_start_configured_main_after_cohort(r,&h->map_certificate,8,0));
            }else assert(!ok&&seen==count);
        }else{
            assert(!ok&&seen<=count);
            if(mode==BAD_GRAPH||mode==TWICE||mode==STALE_MAP)assert(phase==3);
            else if(mode>=ENTRY_VM)assert(!phase&&seen==count);
            else assert(!phase&&!seen);
        }
        assert(!s->node_graph_pin&&!s->node_graph_pin_id);
    }
    gsc_runtime_free(s->runtime);gsc_program_free(s->program);free(s);
}
/* Exercise GAME's actual membership check against a small physical census. */
#define COD1_ACTOR_RECORD_CAPACITY 80
enum {COD1_RECORD_SPAWNER=4};
static struct {unsigned spawnerRows,constructorRows;uint64_t epoch;int complete;} cod1AiDomain;
static struct {uint64_t epoch;unsigned prepassModuleCount,hookCount;int selected,runComplete;} cod1ActorPrefix;
static struct {unsigned actors;struct {unsigned ordinal;} rows[80];} cod1ActorPrepassRecords;
static GscSessionActorBootstrapHost cod1ActorPrefixHost;
static struct {unsigned ordinal;GscEntityRef entity;uint64_t intake;} cod1AiDomainSpawners[80];
static int cod1ActorRecordActive,cod1ActorRecordBusy,cod1AiDomainAccounted;
typedef struct {uint64_t epoch,receipt,allocation,program;unsigned ordinal,index;GscEntityRef entity;int state;} Cod1ActorRecordOwner;
static Cod1ActorRecordOwner cod1ActorRecordOwners[80];
static int Cod1AiOwner(void){return cod1AiDomain.epoch==47;}
static int Cod1AiRefEqual(const GscEntityRef*a,const GscEntityRef*b){
    return a->epoch==b->epoch&&a->generation==b->generation&&a->slot==b->slot;
}
static int G_Cod1EntitySameAllocation(const GscEntityRef*r){return alive(NULL,r);}
static uint64_t G_Cod1SpawnerIntakeIdentity(const GscEntityRef*r){return r->slot+100;}
/* BSP membership */
static void census(void){
    spawners=73;
    assert(!Cod1BspSpawnerCohort(113,0));
    cod1AiDomain.epoch=cod1ActorPrefix.epoch=47;
    cod1AiDomain.spawnerRows=cod1AiDomain.constructorRows=cod1ActorPrepassRecords.actors=spawners;
    cod1ActorPrefix.prepassModuleCount=3;
    for(unsigned i=0;i<spawners;i++){
        Cod1ActorRecordOwner *r=cod1ActorRecordOwners+i;
        r->index=i;r->state=COD1_RECORD_SPAWNER;r->allocation=i+1;r->epoch=47;r->receipt=113;r->program=43;
        r->ordinal=cod1ActorPrepassRecords.rows[i].ordinal=1000+i*2;
        r->entity=ref;r->entity.slot+=i;
        cod1AiDomainSpawners[i].entity=r->entity;
        cod1AiDomainSpawners[i].intake=r->entity.slot+100;
        cod1AiDomainSpawners[i].ordinal=i;
    }
    assert(Cod1BspSpawnerCohort(113,0)&&Cod1BspSpawnerCohort(113,43)&&!Cod1BspSpawnerCohort(113,44));
    assert(!Cod1BspSpawnerCohort(114,0));
    cod1ActorPrefix.selected=1;assert(!Cod1BspSpawnerCohort(113,43));
    cod1ActorPrefixHost.bsp_epoch=47;cod1ActorPrefixHost.spawner_count=spawners;
    cod1ActorPrefixHost.placed_cohort=1;assert(Cod1BspSpawnerCohort(113,43));
#define BAD(x) do{ ++(x);assert(!Cod1BspSpawnerCohort(113,43));--(x); }while(0)
    BAD(cod1AiDomain.constructorRows);BAD(cod1ActorPrepassRecords.actors);BAD(cod1ActorRecordBusy);
    BAD(cod1ActorRecordOwners[72].ordinal);BAD(cod1ActorRecordOwners[50].program);
    BAD(cod1ActorRecordOwners[5].state);BAD(cod1ActorRecordOwners[0].entity.generation);
    BAD(cod1AiDomainSpawners[42].intake);BAD(cod1AiDomainSpawners[11].ordinal);
#undef BAD
    cod1ActorPrefix.runComplete=1;cod1AiDomain.complete=1;
    assert(!Cod1BspSpawnerCohort(113,43));
    cod1ActorPrefix.hookCount=spawners+3;
    spawners=0; /* Later map scripts may remove the spawners. */
    assert(Cod1BspSpawnerCohort(113,0));
    cod1AiDomain.complete=0;assert(!Cod1BspSpawnerCohort(113,0));
}
int main(void){
    census();trial(1,0);trial(13,0);trial(27,0);trial(69,0);trial(73,0);
    for(unsigned i=1;i<=ENTRY_MISMATCH;i++)trial(13,i);
    assert(map_queries);
    puts("PASS transient hook arrays, surviving nested COW roots, entry failures and spawner hooks, shared precache, empty and named traversal caches, graph scopes and one-shot map main with 0 placed actors");
    return 0;
}
"""


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--asan", action="store_true")
    flags = ["/Od", "/Zi", "/fsanitize=address"] if parser.parse_args().asan else ["/O2"]
    with tempfile.TemporaryDirectory() as work:
        path = Path(work)
        stage(path)
        host = (CAMPAIGN / "src/game/gsc_host/g_cod1_actor_bootstrap_host.inc").read_text(encoding="utf-8")
        check = host[host.index("static int Cod1BspSpawnerCohort("):host.index("static int Cod1CohortHeader(")]
        (path / "spawners.c").write_text(CHECK.replace("/* BSP membership */", check), encoding="utf-8")
        subprocess.run(["cl", "/nologo", "/W3", "/MT", "/std:c11", "/Gy", "/Gw", *flags,
                        "/D_CRT_SECURE_NO_WARNINGS", "/DCOD1_GSC_TEST_WIP=1", "/Isrc/game", "/Isrc/game/cod1_gsc",
                        "spawners.c", "src/game/cod1_gsc/gsc_fixture.c", "src/game/cod1_gsc/gsc_native_imports.c",
                        "/link", "/opt:ref", "/incremental:no", "/stack:8388608"], cwd=path, check=True)
        subprocess.run([path / "spawners.exe"], cwd=path, check=True)


if __name__ == "__main__":
    main()
