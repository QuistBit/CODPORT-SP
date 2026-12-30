#include "gsc_fixture.c"
#include <stdio.h>
#define REQUIRE(c) do { if(!(c)){printf("vm inspection %d %s\n",__LINE__,#c);exit(3);} }while(0)

int detail(GscRuntime *r,const char *name,int op){
    Value levelValue={0},v={0};int n;
    levelValue.kind=V_LEVEL;
    if(op==13)return damage_vm_call&&damage_vm_call->r==r&&damage_vm_call->posted==DD_DAMAGE&&
                 r->world_issued&&r->entity_certificate_busy;
    if(op==14)return damage_vm_call&&damage_vm_call->r==r&&damage_vm_call->posted==DD_DAMAGE;
    if(op==15){
        DamageVm *b=damage_vm_call;
        if(!b||b->r!=r)return 0;
        ++b->frame->allocation;return 1;
    }
    if(op==16)return damage_vm_call&&damage_vm_call->r==r&&damage_vm_call->serial==0;
    if(op==12){
        DamageVm *b=damage_vm_call;
        return b&&b->r==r&&damage_vm_scope(b)&&b->task->status==TASK_READY&&
            b->frame->allocation&&b->generation==2&&b->bucket==50&&b->seal.now_ms==100;
    }
    if(op==11){
        int nready=0;
        for(n=0;n<r->task_count;n++){
            Task *t=task_at(r,n);
            REQUIRE(!t->delivery_next);
            if(t->status==TASK_READY&&t->r237_enqueued)++nready;
        }
        return nready;
    }
    if(op==10){
        int dead=0;
        for(n=0;n<r->task_count;n++){
            Task *t=task_at(r,n);
            if(t->status==TASK_DEAD&&!t->endon_count)++dead;
        }
        return dead;
    }
    if(op==8)return stack_wait_queue_select(r)&&stack_event_queue_select(r);
    if(op==6)return (int)r->world_issued;
    if(op==5){
        StackWaitArchive *a=r->stack_wait_archives;n=0;
        for(;a;a=a->next)++n;
        return n;
    }
    n=state_field_index(r,&levelValue,name);
    if(n<0)return -1;
    v=r->state_fields[n].value;
    if(op==1)return struct_value_valid(r,&v)&&world_handle(r,v.object);
    return v.kind==V_NUMBER?(v.integer_exact?v.integer_value:(int)v.number):-2;
}
