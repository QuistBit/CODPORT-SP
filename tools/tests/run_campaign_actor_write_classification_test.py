"""Verify the Actor write classifier and the fresh guard after a setter.

Use the actual receiver checks, classification, entity writer and pose binding.
The test exercises the V_ENTITY arm of state_field_write with an exported
operand. Scene lifetimes, dispatch effects and the VM table remain controlled.
"""
import argparse
from pathlib import Path
import subprocess
import tempfile

import run_campaign_actor_classification_test as fields
from run_actor_eye_query_test import function
from run_campaign_vehicle_event_test import stage


PREFIX = r"""
enum { MAX_FRAMES=3,V_HUDELEM,V_LEVEL,V_ANIM,V_STRUCT,V_VEHICLE_NODE,V_NODE,V_ENTITY };
typedef struct {int kind,object;GscEntityRef entity;} Value;
static int effect,writes,referenceWrites,dynamicStores,scansAfterEntry;
static int task_member(const GscRuntime *v,const Task *t){return v==&r&&t==&task;}
static int unavailable(void){assert(0);return 0;}
#define hud_receiver(a,b,c) unavailable()
#define anim_data_value_valid(a,b) unavailable()
#define anim_data_current(a,b) unavailable()
#define world_handle(a,b) unavailable()
#define struct_value_valid(a,b) unavailable()
#define vehicle_node_value_live(a,b,c,d) (*(d)=0,unavailable())
#define node_value_live(a,b,c,d) (*(d)=0,unavailable())
#define control_field_equal(a,b) unavailable()
static int readonly_receivers_live(GscRuntime *v,Task *t,int *read){
    assert(v==&r&&t==&task);*read=1;++scansAfterEntry;return 1;
}
static int entity_certificate_current(GscRuntime *v,Task *t){
    assert(t==&task);return entity_task_current(v);
}
static int state_entity_live(GscRuntime *v,const GscEntityRef *q){
    return v->entities.validate(v->entities.user,q);
}
static int refresh_state_context(GscRuntime *v,Task *t){return entity_certificate_current(v,t);}
static void r54_dirty_mark_task(GscRuntime *v,Task *t){(void)v;(void)t;assert(0);}
static void entity_task_retire(GscRuntime*v,Task*t){r54_dirty_mark_task(v,t);t->status=TASK_DEAD;}
static int animation_value_exportable(GscRuntime *v,const Value *value){return v==&r&&value!=NULL;}
static int entity_field_export(const Value *v,GscStringCastValue *out){
    assert(v);memset(out,0,sizeof(*out));out->type=1;strcpy(out->string,"prone");return 1;
}
static int entity_field_write_reference(GscRuntime *v,const Value *q,const char *name,const Value *value,int line){
    assert(v==&r&&q&&name&&value&&line);++referenceWrites;
    return entity_task_current(v);
}
"""
CASES = r"""
static int setter(void *u,const GscEntityRef *ref,const char *name,const GscStringCastValue *in,
                  char *error,size_t n){
    (void)error;(void)n;
    assert(u==&s&&ref&&in&&in->type==1&&!strcmp(in->string,"prone")&&r.entity_field_busy);
    if(!strcmp(name,"anim_pose")){
        const R243PoseField *p=r243PoseField;
        assert(p&&p->task==&task&&p->r==&r&&p->entity==ref&&p->value==in);
        assert(p->fn==2&&p->pc==12&&p->allocation==22&&p->serial==43);
    }else assert(!r243PoseField);
    ++writes;
    if(effect==1)return 0;
    if(effect==2)retired=1;
    if(effect==3)r.error[0]=1;
    if(effect==4){retired=1;return 0;}
    return 1;
}
static int retireClass(void *u,const GscEntityRef *q,const char *name,char *err,size_t cap){
    (void)u;(void)q;(void)name;(void)err;(void)cap;
    ++foreign;retired=1;
    s.actor_bootstrap.fields.classify=EntityRuntimeFieldClassify;
    return GSC_ENTITY_FIELD_VALUE;
}
typedef struct {
    int accepted,failure,dead,stores,reference,dynamic,maps,foreign,items,scans,receiver,checks;
} Results;
static Results invoke(int previous,int variant,const char *name,int fault,int action){
    Results z={0};
    Value receiver={0},input={0};
    reset(variant);
    effect=action;writes=referenceWrites=dynamicStores=scansAfterEntry=0;
    receiver.kind=V_ENTITY;receiver.entity=task.certificate.owner;
    task.depth=1;task.serial=43;
    task.frames[0].fn=2;task.frames[0].pc=12;task.frames[0].allocation=22;
    r.entity_fields.write=setter;
    switch(fault){
    case 0:break;
    case 1:task.certificate.current=observer;break;
    case 2:task.returned_body.serial=4;break;
    case 3:cod1EntityGeneration[3]++;break;
    case 4:s.actor_bootstrap.placed_count=1;break;
    case 5:s.actor_bootstrap.fields.classify=external;break;
    case 6:s.actor_bootstrap.fields.classify=retireClass;break;
    case 7:s.actor_bootstrap.map_certificate.current=r.readonly_context.map.current=foreign_map;break;
    case 8:s.entities.validate=other_validator;break;
    case 9:cod1ScriptReservation[3]=8;break;
    case 10:task.context_retired=1;break;
    case 11:r.entity_fields.classify=retireClass;break;
    case 12:selected=0;break;
    case 13:r.readonly_context.developer_after_program=NULL;break;
    case 14:r.r55_breakdown_scope=1;break;
    case 15:s.actor_bootstrap.fields.classify=external;changed=1;break;
    case 16:r.entity_fields.user=NULL;break;
    case 17:r.state_enabled=0;break;
    case 18:r.map_actor_animations_enabled=0;break;
    case 19:program.developer_value_only=1;break;
    case 20:task.map_certificate.receipt++;break;
    case 21:task.certificate.owner.slot++;break;
    case 22:expired=1;break;
    case 23:retired=1;break;
    case 24:task.certificate.serial=0;break;
    case 25:r.native_readonly_scan=0;break;
    case 26:s.declaration_items_enabled=1;break;
    case 27:controls=0;break;
    case 28:s.actor_map_busy=1;break;
    case 29:r.entity_fields.read_reference=NULL;break;
    case 30:r.readonly_context.frame_active=classify_expire;break;
    default:assert(0);
    }
    z.accepted=(previous?old_write:new_write)(&r,&receiver,name,&input,19);
    z.failure=!!r.error[0];z.dead=task.status==TASK_DEAD;
    z.stores=writes;z.reference=referenceWrites;z.dynamic=dynamicStores;
    z.maps=maps;z.foreign=foreign;z.items=items;z.scans=scans;z.receiver=scansAfterEntry;
    z.checks=checks;
    assert(!r.entity_field_busy&&!r243PoseField);
    return z;
}
static void compareCase(int variant,const char *name,int fault,int action,int expected){
    Results prior=invoke(1,variant,name,fault,action),next=invoke(0,variant,name,fault,action);
    if(!fault&&!strcmp(name,"anim_pose")){
        assert(next.stores==1&&next.dead==(action==2||action==4));
        assert(next.failure==(action==1||action==3));
        assert(prior.checks==(action==3?2:3));
    }
    if(fault==6||fault==11||fault==30)assert(next.foreign==1&&next.dead&&!next.stores);
    if(COD1_GSC_TEST_WIP)prior.checks-=expected;
    if(memcmp(&prior,&next,sizeof(prior))){
        printf("%d %s %d %d expected=%d checks=%d/%d\n",variant,name,fault,action,expected,
               prior.checks,next.checks);fflush(stdout);assert(0);
    }
    ++cases;
}
int main(void){
    int i,k;
    for(k=0;k<2;k++){
        for(i=0;i<5;i++){
            compareCase(k,"anim_pose",0,i,1);
            compareCase(k,"target",0,i,1);
        }
        compareCase(k,"enemy",0,0,1);
        compareCase(k,"FavoriteEnemy",0,0,1);
        compareCase(k,"other_field",0,0,1);
        compareCase(k,"count",0,0,0);
        for(i=1;i<=30;i++)compareCase(k,i==29?"enemy":"anim_pose",i,0,0);
    }
    printf("PASS %u Actor write classification cases, campaign=%d\n",cases,COD1_GSC_TEST_WIP);
    return 0;
}
"""


def body(game):
    cod=game / "cod1_gsc"
    vm=(cod/"gsc_vm_entity_fields.inc").read_text(encoding="utf-8")
    state=(cod/"gsc_vm_state.inc").read_text(encoding="utf-8")
    base=fields.body(game)
    code=base[:base.index("static void run(const char *name,int entry,")]
    code=code.replace("    int status,context_retired;",
        "    int status,context_retired,depth; uint64_t serial; Frame frames[3];")
    code="typedef struct {int fn,pc;unsigned long long allocation;} Frame;\n"+code+PREFIX
    code+=fields.actor_only_bsp_reader(state)
    code+=function(state,"static int readonly_context_selected(const GscRuntime *r,")
    for name in ("state_receiver_after_entry","state_receiver","state_field_owner","state_field_receiver"):
        code+=function(state,"static int "+name+"(")
    code+=vm[vm.index("typedef struct {\n const GscRuntime*r;const Task*task;uint64_t serial,allocation;"):
             vm.index("/* Reference operands are values")]
    # Exercise the ordinary external write, including the receiver dispatch.
    public=function(state,"static int state_field_write(")
    assert "state_field_commit(r,receiver,name,value,line,0)" in public
    implementation=function(state,"static int state_field_commit(")
    start=implementation.index("    if(eval_run(entry)")
    end=implementation.index("    if(r->controls_enabled",start)
    segment="    int entry=0;\n"+implementation[start:end]
    call="entity_field_classify_read(r,&receiver->entity,name,line,NULL,1)"
    assert segment.count(call)==1
    declaration="(GscRuntime *r,const Value *receiver,const char *name,const Value *value,int line){\n"
    code+="static int new_write"+declaration+segment+"    ++dynamicStores;return 1;\n}\n"
    old=segment.replace(call,"entity_field_classify(r,&receiver->entity,name,line)")
    code+="static int old_write"+declaration+old+"    ++dynamicStores;return 1;\n}\n"
    return code+CASES


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--asan", action="store_true")
    args=parser.parse_args()
    with tempfile.TemporaryDirectory() as work:
        path=Path(work)
        stage(path)
        (path/"writer.c").write_text(body(path/"src/game"), encoding="utf-8")
        flags=["/Od","/fsanitize=address","/Zi"] if args.asan else ["/O2"]
        for campaign in (0,1):
            subprocess.run(["cl","/nologo","/W3","/MT","/std:c11",*flags,
                            "/D_CRT_SECURE_NO_WARNINGS","/Isrc/game","/Isrc/game/cod1_gsc",
                            f"/DCOD1_GSC_TEST_WIP={campaign}","writer.c","/link","/incremental:no"],
                           check=True,cwd=path)
            subprocess.run([path/"writer.exe"],check=True,cwd=path)


if __name__=="__main__":
    main()
