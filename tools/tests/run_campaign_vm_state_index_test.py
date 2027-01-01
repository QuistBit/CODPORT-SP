"""Check ordered VM state lookups against the linear rule on the Win32 campaign source."""
import argparse
from pathlib import Path
import subprocess
import tempfile

from run_campaign_vehicle_event_test import stage


TEST = r"""
#include <assert.h>
#include <stdio.h>
#include <stdint.h>
#include <string.h>
#include "gsc_fixture.c"

void G_Printf(const char*fmt,...) {(void)fmt;}

static GscRuntime vm;
static GscProgram program;
static unsigned seed=7363,checks,hits;
static unsigned sample(void){
    seed=1664525u*seed+1013904223u;
    return seed>>8;
}

static void fresh(void){
    memset(&vm,0,sizeof(vm));
    vm.program=&program;
    vm.structs_enabled=vm.arrays_enabled=vm.state_enabled=1;
    vm.array_token=17;
    vm.state_field_limit=GSC_STATE_FIELD_OWNED_LIMIT;
    assert(state_fields_reserve_free(&vm,1,1));
    assert(!state_fields_indexed(&vm)&&state_fields_scan_end(&vm)==0);
}

static int reference(const Value *v,const char *name){
    int i;
    for(i=0;i<vm.state_field_capacity;i++){
        const StateField *f=vm.state_fields+i;
        if(!f->used||f->owner_kind!=v->kind)continue;
        if(vm.controls_enabled?!control_field_equal(f->name,name):strcmp(f->name,name))continue;
        switch(v->kind){
        case V_LEVEL:return i;
        case V_STRUCT:case V_ANIM:if(f->struct_owner==v->object)return i;break;
        case V_VEHICLE_NODE:if(vehicle_node_ref_equal(&f->vehicle_owner,&v->vehicle_node))return i;break;
        case V_NODE:if(node_ref_equal(&f->node_owner,&v->node))return i;break;
        default:if(state_ref_equal(&f->owner,&v->entity))return i;break;
        }
    }
    return -1;
}
static int check(const Value *v,const char *name){
    int i=reference(v,name);
    assert(i==state_field_index(&vm,v,name));
    checks++;hits+=i>=0;
    return i;
}

static void publish(int slot,Value owner,const char *name,int used){
    StateField f={0};
    f.used=used;f.owner_kind=owner.kind;
    f.struct_owner=owner.object;f.owner=owner.entity;f.vehicle_owner=owner.vehicle_node;
    if(owner.kind==V_NODE)f.node_owner=owner.node;
    strcpy(f.name,name);f.value.kind=V_NUMBER;f.value.number=(float)slot;
    state_field_publish(&vm,slot,&f);
    assert(state_fields_indexed(&vm));
}
static int current_entity(void *arg,const GscEntityRef *e){
    (void)arg;
    return e->epoch==7&&e->slot==77&&e->generation==3;
}
static void result_size(void){
    Value owner={0},out;
    fresh();vm.entities.validate=current_entity;
    owner.kind=V_ENTITY;owner.entity.epoch=7;owner.entity.slot=77;owner.entity.generation=3;
    assert(state_field_read(&vm,&owner,"SiZe",1,&out));
    assert(out.kind==V_NUMBER&&out.integer&&out.number==1&&out.integer_exact&&out.integer_value==1);
    assert(state_field_read(&vm,&owner,"absent",1,&out)&&out.kind==V_UNDEFINED);
    vm.arrays_enabled=0;
    assert(state_field_read(&vm,&owner,"size",1,&out)&&out.kind==V_UNDEFINED);
    vm.arrays_enabled=vm.controls_enabled=1;
    publish(4,owner,"SIZE",1);
    assert(state_field_read(&vm,&owner,"size",1,&out)&&out.kind==V_NUMBER&&out.number==4);
    owner.entity.generation++;
    assert(!state_field_read(&vm,&owner,"size",1,&out)&&vm.error[0]);
    state_fields_release(&vm);
}
static void chains(void){
    unsigned char seen[GSC_STATE_FIELD_OWNED_LIMIT]={0};
    int i,end=state_fields_scan_end(&vm);
    for(i=0;i<GSC_STATE_FIELD_BUCKET_COUNT;i++){
        int slot=vm.field_heads[i],prior=0;
        while(slot){
            int n=slot-1;
            assert(slot>prior&&slot<=end&&!seen[n]);
            assert(vm.state_fields[n].used&&state_field_slot_bucket(vm.state_fields+n)==(unsigned)i);
            seen[n]=1;prior=slot;slot=vm.field_next[n];
        }
    }
    for(i=0;i<vm.state_field_capacity;i++)assert(!!vm.state_fields[i].used==!!seen[i]);
}

static void arena(void){
    Value owner={0},reused,world,number={0},unset={0},out;
    int encoded,capacity;
    fresh();capacity=vm.state_field_capacity;
    assert(runtime_private_overlap(&vm,&vm.field_heads[0],1));
    assert(runtime_private_overlap(&vm,&vm.field_next[GSC_STATE_FIELD_OWNED_LIMIT-1],1));
    assert(runtime_private_overlap(&vm,&vm.field_index_end_plus1,sizeof(int)));
    owner.kind=V_ENTITY;owner.entity.epoch=7;owner.entity.slot=77;owner.entity.generation=3;
    reused=owner;reused.entity.generation++;
    publish(240,owner,"signal",1);
    publish(4,owner,"SIGNAL",1);
    publish(2,reused,"signal",1);
    assert(check(&owner,"signal")==240);
    vm.controls_enabled=1;
    assert(check(&owner,"signal")==4&&check(&reused,"signal")==2);
    assert(state_fields_reserve_free(&vm,capacity,1));
    assert(vm.state_field_capacity>capacity&&check(&owner,"signal")==4);
    publish(1,owner,"signal",1);
    assert(check(&owner,"Signal")==1);
    publish(1,reused,"other",1);
    assert(check(&owner,"Signal")==4&&check(&reused,"other")==1);
    state_fields_retire_entity(&vm,&owner.entity);
    assert(check(&owner,"signal")==-1&&check(&reused,"signature")==-1&&check(&reused,"signal")==2);
    owner=reused;owner.entity.epoch++;
    assert(check(&owner,"signal")==-1);
    assert(world_object(&vm,67,&world));
    number.kind=V_NUMBER;number.number=8;
    assert(state_field_write(&vm,&world,"signal",&number,1)&&check(&world,"signal")==0);
    assert(state_field_read(&vm,&world,"signal",1,&out)&&out.kind==V_NUMBER&&out.number==8);
    assert(state_field_write(&vm,&world,"signal",&unset,1)&&check(&world,"signal")==-1);
    assert(state_field_write(&vm,&world,"replacement",&number,1)&&check(&world,"replacement")==0);
    chains();
    encoded=vm.state_field_scan_end_plus1;
    vm.state_field_scan_end_plus1=0;
    assert(!state_fields_indexed(&vm)&&check(&reused,"other")==1);
    vm.state_field_scan_end_plus1=vm.state_field_capacity+2;
    assert(!state_fields_indexed(&vm)&&check(&reused,"other")==1);
    vm.state_field_scan_end_plus1=encoded;
    assert(state_fields_indexed(&vm)&&check(&reused,"other")==1);
    state_fields_release(&vm);
    assert(!state_fields_indexed(&vm)&&check(&reused,"other")==-1);
    assert(state_fields_reserve_free(&vm,1,1));
    assert(check(&reused,"signal")==-1);
    publish(9,reused,"signal",1);chains();
    assert(check(&reused,"signal")==9);
    vm.state_field_scan_end_plus1=0;
    assert(state_field_write(&vm,&world,"signal",&number,1));
    assert(!state_fields_indexed(&vm)&&check(&world,"signal")==0);
    state_fields_release(&vm);
}

static void collect(void){
    Value level={0},array={0},out;
    fresh();
    vm.game_array_enabled=vm.r238_array_value_cow_enabled=1;
    vm.array_count=GSC_ARRAY_CONTAINER_CAPACITY/2;
    array.kind=V_ARRAY;array.array=3;array.object_token=vm.array_token;
    level.kind=V_LEVEL;
    assert(state_field_write(&vm,&level,"waves",&array,1)&&check(&level,"waves")==0);
    assert(array_collect_safe_point(&vm)&&vm.array_count==1);
    assert(state_field_read(&vm,&level,"waves",1,&out)&&out.kind==V_ARRAY&&out.array==1);
    assert(check(&level,"waves")==0);chains();
    vm.struct_count=1;array.kind=V_STRUCT;array.object=1;array.object_token++;
    assert(!state_field_write(&vm,&level,"waves",&array,1)&&vm.error[0]);
    assert(check(&level,"waves")==0&&vm.state_fields[0].value.array==1);
    chains();state_fields_release(&vm);
}

static Value random_owner(void){
    const int kind[]={V_LEVEL,V_ENTITY,V_VEHICLE_NODE,V_NODE,V_STRUCT,V_ANIM};
    Value v={0};
    v.kind=kind[sample()%(sizeof(kind)/sizeof(kind[0]))];
    v.entity.epoch=sample()%2;v.entity.slot=sample()%6;v.entity.generation=sample()%3;
    v.vehicle_node.epoch=sample()%2;v.vehicle_node.index=sample()%6;v.vehicle_node.generation=sample()%3;
    v.node.epoch=sample()%2;v.node.index=sample()%6;v.node.generation=sample()%3;
    v.object=sample()%8;
    return v;
}
static void differential(void){
    const char *names[]={"aa","aA","a","A","coordinategroup_1","coordinategroup_2","\xc0","\xe0",""};
    unsigned n;
    fresh();
    for(n=0;n<50000;n++){
        Value owner=random_owner();
        const char *name=names[sample()%9];
        int slot=(int)(sample()%(unsigned)vm.state_field_capacity);
        vm.controls_enabled=sample()&1;
        publish(slot,owner,name,n%7!=0);
        if(n%4==0)publish((int)(sample()%(unsigned)vm.state_field_capacity),owner,name,1);
        if(n%13==0)state_fields_retire_entity(&vm,&owner.entity);
        if(n%3==0)owner=random_owner();
        if(n%5==0)name=names[sample()%9];
        check(&owner,name);
        if(n%1000==0)chains();
    }
    chains();
    state_fields_release(&vm);fresh();
    assert(state_fields_reserve_free(&vm,GSC_STATE_FIELD_OWNED_LIMIT,1));
    for(n=0;n<GSC_STATE_FIELD_OWNED_LIMIT;n++){
        Value owner=random_owner();
        owner.kind=V_STRUCT;owner.object=n+1;
        publish((int)n,owner,"same",1);
    }
    chains();
    for(n=0;n<1024;n++){
        Value q={0};
        q.kind=V_STRUCT;q.object=GSC_STATE_FIELD_OWNED_LIMIT-n;
        assert(check(&q,"same")==GSC_STATE_FIELD_OWNED_LIMIT-1-(int)n);
        assert(check(&q,"other")==-1);
    }
    assert(!state_fields_reserve_free(&vm,1,1)&&vm.error[0]);
    chains();state_fields_release(&vm);
}
static void respawn(void){
    Value a={0},neighbor,other,future,level={0};
    fresh();
    a.kind=V_ENTITY;a.entity.epoch=8;a.entity.slot=375;a.entity.generation=1;
    neighbor=other=future=a;
    neighbor.entity.slot++;
    other.entity.epoch++;
    future.entity.generation=UINT32_MAX;
    level.kind=V_LEVEL;
    publish(0,neighbor,"ally",1);publish(1,other,"ally",1);publish(2,future,"ally",1);
    publish(3,level,"ally",1);vm.state_fields[3].value=a;
    for(unsigned i=1;i<=2048;++i){
        Value previous=a;
        a.entity.generation=i;
        int base=(i&1)?4:12;
        for(int j=0;j<8;++j){
            char key[24];
            snprintf(key,sizeof(key),"property%d",j);
            publish(base+j,a,key,1);
        }
        state_fields_retire_predecessors(&vm,&a.entity);
        assert(check(&a,"property0")==base&&check(&a,"property7")==base+7);
        if(i>1)assert(check(&previous,"property0")==-1&&check(&previous,"property7")==-1);
        assert(state_fields_used(&vm)==12&&check(&level,"ally")==3);
        assert(vm.state_fields[3].value.entity.generation==1);
        assert(check(&neighbor,"ally")==0&&check(&other,"ally")==1&&check(&future,"ally")==2);
        if(!(i%128))chains();
    }
    state_fields_release(&vm);
}
int main(void){
    result_size();arena();collect();differential();respawn();
    assert(hits>0&&checks>hits);
    printf("PASS state index checks=%u hits=%u misses=%u slot limit=%d\n",
           checks,hits,checks-hits,GSC_STATE_FIELD_OWNED_LIMIT);
    return 0;
}
"""


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--asan", action="store_true")
    args = parser.parse_args()
    with tempfile.TemporaryDirectory() as work:
        path = Path(work)
        stage(path)
        (path / "state_index.c").write_text(TEST, encoding="utf-8")
        flags = ["/Od", "/Zi", "/fsanitize=address"] if args.asan else ["/O2"]
        subprocess.run(["cl", "/nologo", "/W3", "/MT", "/std:c11", "/Gy", "/Gw", *flags,
                        "/D_CRT_SECURE_NO_WARNINGS", "/Isrc/game", "/Isrc/game/cod1_gsc",
                        "state_index.c", "src/game/cod1_gsc/gsc_session.c", "src/game/cod1_gsc/gsc_native_imports.c",
                        "/link", "/opt:ref", "/incremental:no", "/stack:8388608"], cwd=path, check=True)
        subprocess.run([path / "state_index.exe"], cwd=path, check=True)


if __name__ == "__main__":
    main()
