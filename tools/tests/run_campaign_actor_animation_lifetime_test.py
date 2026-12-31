"""Exercise ordinary Actor animation dispatch through the VM's real lifetime checks.

Use the same concrete native bindings as the entry test. The host, namespace,
stack queue and dirty bookkeeping remain controlled fixtures. The opening
and closing checks run against the same physical time-root registration.
"""
import argparse
from pathlib import Path
import subprocess
import tempfile

import run_campaign_actor_animation_entry_test as entry
from run_campaign_actor_animation_entry_test import edit, function, stage


TASK = r"""
    GscEntityExecutionCertificate returned_body;
    uint64_t returned_serial;
    int event_scope,retired_depth;
    GscEntityRef event_owner;
    char event[2];
"""
RUNTIME = r"""
    struct R243TimeRoot *r243_time_root;
    int r243_time_root_teardown,r243_controller_enabled;
    struct { int enabled; } r243s_profile;
"""
SERVICES = r"""
enum { EVENT_LEVEL=1 };
static unsigned ownerCalls,devCalls,dirtyCalls,stackCalls;
static int lifetime;
static int entity_task_current(GscRuntime *);
static int read_developer(uint64_t);
static int read_owner(const GscEntityRef *,uint64_t);
static void revoke(int);
static void prepare(int);
static void task_retirement_mark(GscRuntime *v,Task *t){assert(v==&r&&t==&task&&t->context_retired&&t->status==TASK_DEAD);}
static void stack_wait_queue_retire(Task *t){assert(t==&task);++stackCalls;}
static void r54_dirty_mark_task(GscRuntime *v,Task *t){assert(v==&r&&t==&task);++dirtyCalls;}
"""

LIFETIME = r"""
static R243TimeRoot allocation;
static void prepare(int fault){
    memset(&allocation,0,sizeof(allocation));
    r.r243_controller_enabled=1;
    allocation.runtime=&r;allocation.program=&program;
    r243_time_root_registry=r.r243_time_root=&allocation;
    allocation.incarnation=20;
    task.event[0]='x';task.event_owner=task.certificate.owner;task.frames[0].allocation=42;
    lifetime=fault;ownerCalls=devCalls=dirtyCalls=stackCalls=0;
}
static void revoke(int fault){
    switch(fault){
    case 1:r243_time_root_registry=NULL;break;
    case 2:r.r243_time_root=NULL;break;
    case 3:allocation.closing=1;break;
    case 4:r.r243_time_root_teardown=1;break;
    case 5:allocation.incarnation=0;break;
    case 6:allocation.incarnation=UINT64_MAX;break;
    case 7:r.r243_controller_enabled=0;break;
    case 8:allocation.program=NULL;break;
    case 9:r.array_token++;break;
    case 10:task.serial++;break;
    case 11:task.status=TASK_DEAD;break;
    case 12:r.executing_task=NULL;break;
    case 13:r.animation_namespace.identity++;break;
    case 14:r.now_ms++;break;
    case 15:cod1EntityGeneration[3]++;break;
    case 16:task.certificate.owner.generation++;break;
    case 17:task.certificate.serial++;break;
    case 18:program.developer.certificate.receipt++;break;
    case 19:task.map_certificate.receipt++;break;
    case 20:task.returned_body=task.certificate;break;
    case 21:r.error[0]=1;break;
    }
}
static int read_developer(uint64_t receipt){
    assert(r.entity_certificate_busy);++devCalls;
    if(dispatches==1){
        switch(lifetime){
        case 22:allocation.incarnation++;break;
        case 23:r.array_token++;break;
        case 24:r.now_ms++;break;
        case 25:program.developer_selected=0;break;
        case 26:program.developer.certificate.receipt++;break;
        case 27:return 0;
        case 28:return -1;
        case 29:return entity_task_current(&r);
        }
    }
    return receipt==9;
}
static int read_owner(const GscEntityRef *q,uint64_t serial){
    assert(r.entity_certificate_busy);++ownerCalls;
    if(dispatches==1){
        switch(lifetime){
        case 30:allocation.incarnation++;break;
        case 31:return 0;
        case 32:return 2;
        case 33:return entity_task_current(&r);
        }
    }
    return q->slot==3&&q->generation==8&&serial==4;
}
"""


PROBE = r"""
static void validate(int fault){
    Outcome prior=run(1,0,16,fault);
    int priorDev=devCalls,priorOwn=ownerCalls,priorDirty=dirtyCalls,priorStack=stackCalls;
    assert(!r.entity_certificate_busy&&!r.entity_prepare_busy);
    Outcome now=run(0,0,16,fault);
    assert(!r.entity_certificate_busy&&!r.entity_prepare_busy);
#if COD1_VERIFY_ACTOR_FRAME && !COD1_ACTOR_FRAME_REFERENCE
    /* The shadow command rechecks both VM owners once per hit. */
    priorDev+=savedResources;priorOwn+=savedResources;
#endif
    assert(priorDev==devCalls&&priorOwn==ownerCalls&&priorDirty==dirtyCalls&&priorStack==stackCalls);
    assert(devCalls>0&&ownerCalls>0);
    if(now.dispatched!=1)fprintf(stderr,"lifetime %d dev=%u owner=%u\n",fault,devCalls,ownerCalls);
    assert(now.dispatched==1);
    if(now.result!=(fault==0)){
        printf("admission %d %d dev=%u owner=%u\n",fault,now.result,devCalls,ownerCalls);fflush(stdout);
        assert(0);
    }
    if(fault>=22)assert(devCalls>=2);
    if(fault>=30)assert(ownerCalls>=2);
    if(fault==31||fault==17||fault==19||fault==16){
        assert(dirtyCalls==1&&stackCalls==1&&now.dead&&task.context_retired);
        assert(task.depth==0&&task.retired_depth==1&&!task.frames[0].allocation);
        assert(!task.event[0]&&!task.event_owner.epoch);
    }
    if((fault>=1&&fault<=8)||fault==20||(fault>=22&&fault!=31))assert(now.error);
    if(COD1_GSC_TEST_WIP){
        assert(savedResources==(fault?1:2));
#if COD1_VERIFY_ACTOR_FRAME && !COD1_ACTOR_FRAME_REFERENCE
        prior.mapReads+=savedResources;
#else
        prior.resources-=savedResources;prior.programReads-=savedResources;prior.mapReads-=savedResources*2;
#endif
    }else assert(!savedResources);
    if(memcmp(&prior,&now,sizeof(prior))){
        printf("outcomes differ fault %d, resource checks %d/%d\n",fault,prior.resources,now.resources);
        fflush(stdout);assert(0);
    }
    ++cases;
}
int main(void){
    int i;
    for(i=0;i<=33;++i)validate(i);
    printf("PASS %u Actor animation lifetime cases, campaign=%d\n",cases,COD1_GSC_TEST_WIP);
    return 0;
}
"""


def body(game):
    cod=game/"cod1_gsc"
    read=lambda name: (cod/f"gsc_vm_{name}.inc").read_text(encoding="utf-8")
    code=entry.body(game)
    code=code[:code.index("static void compare(int fault,")]
    code=edit(code,"struct {uint64_t serial;} returned_body;",TASK)
    code=edit(code,"struct {int pc,fn;} frames[3];","struct {int pc,fn; uint64_t allocation;} frames[3];")
    code=edit(code,"struct GscRuntime {","struct GscRuntime {"+RUNTIME)
    start=code.index("static int entity_task_current(GscRuntime *rt){")
    end=code.index("static int entity_field_finish(",start)
    code=code[:start]+SERVICES+code[end:]
    code=edit(code,"return serial==4&&ref->slot==3;","return read_owner(ref,serial);")
    code=edit(code,"GscMapDeveloperCurrent(uint64_t receipt){return receipt==9;}",
              "GscMapDeveloperCurrent(uint64_t receipt){return read_developer(receipt);}")
    code=edit(code,"++dispatches;l->taken=2;","++dispatches;l->taken=2;\n    if(action==16)revoke(lifetime);")
    # Distinguish the prior resource check from the older command-entry change.
    code=edit(code,"(prior?previous_invoke:session_map_actor_animation_invoke)",
              "session_map_actor_animation_invoke")
    code=edit(code,"    switch(fault){","    prepare(extra);\n    switch(fault){")
    time=read("r243_time_root")
    storage=read("frame_storage")
    state=read("state")
    implementation="typedef struct R243TimeRoot R243TimeRoot;\n"
    implementation+=function(read("r243_staged_descriptor"),"static int r243_controller_lane_selected(")
    implementation+=time[time.index("struct R243TimeRoot {"):time.index("static int r237_bucket(")]
    implementation+=function(storage,"static void task_retire_frames(")
    implementation+=function(read("r232_developer"),"static int developer_runtime_read(")
    implementation+=function(read("r232_developer"),"static int developer_runtime_current(")
    implementation+=state[state.index("static void task_retire_context("):state.index("static int readonly_context_selected(const GscRuntime *,const Task *);")]
    start=code.index("static Outcome run(")
    return code[:start]+implementation+LIFETIME+code[start:]+PROBE


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--asan", action="store_true")
    args=parser.parse_args()
    with tempfile.TemporaryDirectory() as work:
        path=Path(work)
        stage(path)
        (path/"lifetime.c").write_text(body(path/"src/game"), encoding="utf-8")
        flags=["/Od","/fsanitize=address","/Zi"] if args.asan else ["/O2"]
        for campaign,verify in ((0,0),(1,0),(1,1)):
            # Windows may retain an image mapping briefly after a sanitized
            # process exits. Each build configuration owns its executable.
            binary=f"lifetime_{campaign}_{verify}.exe"
            subprocess.run(["cl","/nologo","/W3","/MT","/std:c11",*flags,
                            "/D_CRT_SECURE_NO_WARNINGS","/Isrc/game","/Isrc/game/cod1_gsc",
                            f"/DCOD1_VERIFY_ACTOR_FRAME={verify}",
                            f"/DCOD1_GSC_TEST_WIP={campaign}",f"/Fe{binary}","lifetime.c","/link","/incremental:no","/stack:8388608"],
                           check=True,cwd=path)
            subprocess.run([path/binary],check=True,cwd=path)


if __name__=="__main__":
    main()
