#include "gsc_fixture.c"
#include <stdio.h>
#define REQUIRE(c) do { if(!(c)){printf("vm inspection %d %s\n",__LINE__,#c);exit(3);} }while(0)
static Value held;
int detail(GscRuntime *r,const char *name,int op){
    Value levelValue={0},v={0};int n;
    levelValue.kind=V_LEVEL;
    if(op==10){
        int dead=0;
        for(n=0;n<r->task_count;n++){
            Task *t=task_at(r,n);
            if(t->status==TASK_DEAD&&!t->endon_count)++dead;
        }
        return dead;
    }
    if(op==8)return stack_wait_queue_select(r)&&stack_event_queue_select(r);
    if(op==7){world_directory_retire(r);return 1;}
    if(op==6)return (int)r->world_issued;
    if(op==5){
        StackWaitArchive *a=r->stack_wait_archives;n=0;
        for(;a;a=a->next)++n;
        return n;
    }
    if(op==4)return !struct_value_valid(r,&held);
    n=state_field_index(r,&levelValue,name);
    if(n<0)return -1;
    v=r->state_fields[n].value;
    if(!op)return v.kind==V_NUMBER?(v.integer_exact?v.integer_value:(int)v.number):-2;
    if(op==9)return v.kind==V_NUMBER&&v.integer_exact;
    if(op==1){
        StackValue cell={0};Value copy;
        REQUIRE(struct_value_valid(r,&v)&&world_handle(r,v.object));
        REQUIRE(stack_value_pack(&r->stack_strings,&v,&cell)&&stack_wait_archive_value_valid(r,&cell));
        REQUIRE(stack_value_read(&r->stack_strings,&cell,&copy)&&struct_value_valid(r,&copy)&&copy.object==v.object);
        cell.u.reference.token^=1;REQUIRE(!stack_wait_archive_value_valid(r,&cell));
        cell.u.reference.token^=1;stack_value_clear(&r->stack_strings,&cell);
        held=v;return 1;
    }
    if(op==2)return struct_value_valid(r,&held)&&v.object==held.object&&v.object_token==held.object_token;
    if(op==3)return struct_value_valid(r,&held)&&struct_value_valid(r,&v)&&world_handle(r,v.object)&&held.object!=v.object;
    return -1;
}
