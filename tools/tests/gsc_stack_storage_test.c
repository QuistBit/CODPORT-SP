/* White-box coverage for the private callback fence. Build in an x86 Native
 * Tools prompt with /std:c11 /O2 /Gy, gsc_session.c, gsc_native_imports.c,
 * /link /OPT:REF /STACK:8388608. The script-level GC/COW case is in
 * gsc_stack_roots.inc and also runs on the control executor. */
#include <stdlib.h>
static int fail_allocation,allocation_attempt;
static void *test_calloc(size_t count,size_t size){
    if(fail_allocation&&++allocation_attempt==fail_allocation)return NULL;
    return calloc(count,size);
}
#define GSC_RUNTIME_CALLOC test_calloc
#include "../../src/game/cod1_gsc/gsc_fixture.c"
#include <stdio.h>

void G_Printf(const char *fmt,...){(void)fmt;}

static void check(int ok,int line){
    if(!ok){fprintf(stderr,"GSC owner test failed at %d\n",line);exit(1);}
}
#define CHECK(x) check(!!(x),__LINE__)

enum { KEEP, LOCAL, OPERAND, KEY_MAP, CLASSIC_LOOP, POP, GENERATION };
static GscRuntime *test_runtime;
static int action;
static Value test_string(const char *text){
    Value v={0};v.kind=V_STRING;str_copy(v.str,sizeof(v.str),text);return v;
}
static int certificate_callback(uint64_t receipt){
    Task *t=task_at(test_runtime,0);
    Frame *f=t->frames;
    Value v=test_string("other");
    if(receipt!=1)return 0;
    switch(action){
    case LOCAL: CHECK(frame_local_store(test_runtime,f,0,&v,0));break;
    case OPERAND:
        stack_value_clear(t->stack->strings,t->stack->values);
        CHECK(stack_value_pack(t->stack->strings,&v,t->stack->values));break;
    case KEY_MAP: f->compact->slots[0]=0;break;
    case CLASSIC_LOOP: f->classic->loops[0].index++;break;
    case POP: task_frames_clear(t);break;
    case GENERATION: f->allocation=++t->frame_sequence;break;
    }
    return 1;
}
static void private_ranges_and_callbacks(int compact,int mutation){
    GscRuntime *r=calloc(1,sizeof(*r));
    GscEntityExecutionCertificate certificate={0};
    GscMapExecutionCertificate map={1,certificate_callback};
    const char *names[]={"observed"};
    StackLocalLayout layout={names,1,1};
    Task *t;
    Frame *f;
    Value v=test_string("original");
    PlacedCohortWitness *w;
    int slot;
    CHECK(r);r->task_count=1;r->next_serial=2;t=task_at(r,0);t->serial=1;
    t->depth=1;t->frame_sequence=1;t->status=TASK_EVENT;f=t->frames;f->allocation=1;
    if(compact){
        size_t bytes=stack_local_storage_bytes(&layout);
        f->compact=calloc(1,bytes);CHECK(f->compact);
        stack_local_init_storage(f->compact,&layout,&r->stack_strings);
        stack_owners_track(r,f->compact,bytes);
        t->stack=calloc(1,sizeof(*t->stack));CHECK(t->stack);
        t->stack->capacity=8;t->stack->count=1;t->stack->strings=&r->stack_strings;
        t->stack->values=calloc(8,sizeof(*t->stack->values));CHECK(t->stack->values);
        stack_owners_track(r,t->stack,sizeof(*t->stack));
        stack_owners_track(r,t->stack->values,8*sizeof(*t->stack->values));
        CHECK(stack_value_pack(&r->stack_strings,&v,t->stack->values));
    }else{
        f->classic=calloc(1,sizeof(*f->classic));CHECK(f->classic);
        stack_owners_track(r,f->classic,sizeof(*f->classic));
    }
    slot=frame_local_reserve(r,f,names[0],0);
    CHECK(slot==0&&frame_local_store(r,f,slot,&v,0));
    /* Cover the general front door before any witness exists. A cancelled
     * task pinned by a host call still owns its physically allocated frame. */
    t->depth=0;t->retired_depth=1;
    if(compact){
        CHECK(!gsc_runtime_storage_separate(r,f->compact->slots,1));
        CHECK(!gsc_runtime_storage_separate(r,t->stack->values+7,sizeof(StackValue)));
    }else CHECK(!gsc_runtime_storage_separate(r,&f->classic->locals[MAX_LOCALS-1],1));
    t->depth=1;t->retired_depth=0;
    if(mutation==KEEP){
        int n;
        /* Fail each allocation once, including failures after a frame image
         * already owns an atom. A rejected snapshot must release each pin. */
        for(n=1;n<16;n++){
            fail_allocation=n;allocation_attempt=0;
            w=placed_cohort_snapshot(r,1,0,&certificate,&map);
            fail_allocation=0;
            if(w){placed_cohort_free(r,w);break;}
            if(compact)CHECK(r->stack_strings.atoms[0].refs==2);
        }
        CHECK(n>2&&n<16);
        if(compact){
            uint32_t saved=t->stack->values[0].u.string;
            t->stack->values[0].u.string=UINT32_MAX;
            CHECK(!placed_cohort_snapshot(r,1,0,&certificate,&map));
            t->stack->values[0].u.string=saved;CHECK(r->stack_strings.atoms[0].refs==2);
        }
    }
    w=placed_cohort_snapshot(r,1,0,&certificate,&map);CHECK(w);r->placed_cohort=w;
    CHECK(!gsc_runtime_storage_separate(r,w->members[0].frames[0].bytes,1));
    CHECK(gsc_runtime_storage_separate(r,&v,sizeof(v)));
    if(compact){
        CHECK(!gsc_runtime_storage_separate(r,f->compact->slots,1));
        CHECK(!gsc_runtime_storage_separate(r,t->stack->values+7,sizeof(StackValue)));
        CHECK(!gsc_runtime_storage_separate(r,r->stack_strings.atoms+r->stack_strings.capacity-1,1));
        CHECK(!gsc_runtime_storage_separate(r,r->stack_strings.buckets+r->stack_strings.capacity-1,1));
        CHECK(!gsc_runtime_storage_separate(r,w->members[0].operands,sizeof(StackValue)));
        CHECK(r->stack_strings.atoms[0].refs==4);
    }else CHECK(!gsc_runtime_storage_separate(r,&f->classic->locals[MAX_LOCALS-1],1));
    action=mutation;test_runtime=r;
    CHECK(placed_cohort_liveness(r,w,0,1)==(mutation==KEEP));
    if(compact&&mutation==LOCAL){
        CHECK(f->compact->values[0].u.string!=((StackLocalFrame*)w->members[0].frames[0].bytes)->values[0].u.string);
        CHECK(r->stack_strings.atoms[0].refs==3);
    }
    placed_cohort_free(r,w);r->placed_cohort=NULL;
    task_frames_clear(t);
    if(t->stack){stack_value_clear(&r->stack_strings,t->stack->values);free(t->stack->values);free(t->stack);}
    CHECK(r->stack_strings.live==0);
    stack_strings_destroy(&r->stack_strings);free(r);
}
/* Verify physical remap and failure atomicity independently of the result of
 * a script. Both roots survive solely as a compact local + saved operand. */
static void physical_array_ids(void){
    const int high=GSC_ARRAY_CONTAINER_CAPACITY/2+1;
    GscRuntime *r=calloc(1,sizeof(*r));
    GscProgram *p=calloc(1,sizeof(*p));
    const char *names[]={"a"};
    StackLocalLayout layout={names,1,1};
    StackTask stack={0};StackValue operand={0};Value v={0};
    Frame *f;Task *t;
    CHECK(r&&p);r->program=p;r->task_count=1;t=task_at(r,0);t->depth=1;t->status=TASK_EVENT;
    f=t->frames;f->compact=calloc(1,stack_local_storage_bytes(&layout));CHECK(f->compact);
    stack_local_init_storage(f->compact,&layout,&r->stack_strings);
    t->stack=&stack;stack.values=&operand;stack.count=stack.capacity=1;stack.strings=&r->stack_strings;
    r->r238_array_value_cow_enabled=r->game_array_enabled=r->arrays_enabled=1;
    r->array_token=103;r->array_count=high;v.kind=V_ARRAY;v.object_token=103;
    v.array=1;r->game_array_root=v;
    v.array=(uint32_t)high;CHECK(frame_local_reserve(r,f,"a",0)==0&&frame_local_store(r,f,0,&v,0));
    CHECK(stack_value_pack(stack.strings,&v,&operand));
    r->array_entry_count=1;r->array_entries[0].owner=high;r->array_entries[0].value=v;
    r->array_entries[0].value.array=high-1;r->arrays[high-1].count=1;
    operand.u.reference.token++;
    CHECK(!array_collect_safe_point(r)&&r->array_count==high&&f->compact->values[0].u.reference.id==(uint32_t)high);
    CHECK(operand.u.reference.id==(uint32_t)high&&r->array_entries[0].owner==high);
    r->error[0]=0;operand.u.reference.token--;
    CHECK(array_collect_safe_point(r)&&r->array_count==3&&r->array_entry_count==1);
    CHECK(f->compact->values[0].u.reference.id==3&&operand.u.reference.id==3&&operand.u.reference.token==103);
    CHECK(r->array_entries[0].owner==3&&r->array_entries[0].value.array==2);
    task_frames_clear(t);free(p);free(r);
}
static void private_program_ranges(void){
    GscRuntime *r=calloc(1,sizeof(*r));
    GscProgram *g=calloc(1,sizeof(*g));
    uint32_t words[]={0};int entries[]={0,1};Func fn={0};
    const char *names[3]={"bound",NULL,NULL};
    StackLocalLayout layout={names,1,3};int output;
    CHECK(r&&g);r->program=g;g->func_count=g->func_capacity=1;g->funcs=&fn;
    r->stack_program.words=words;r->stack_program.capacity=1;r->stack_program.entry=entries;
    r->stack_program.locals=&layout;r->stack_program.function_count=1;
    CHECK(!gsc_runtime_r243_controller_storage_separate(r,&layout.capacity,1));
    CHECK(!gsc_runtime_r243_controller_storage_separate(r,names+2,sizeof(char*)));
    CHECK(gsc_runtime_r243_controller_storage_separate(r,&output,sizeof(output)));
    free(g);free(r);
}
int main(void){
    const int compact[]={KEEP,LOCAL,OPERAND,KEY_MAP,POP,GENERATION};
    const int classic[]={KEEP,LOCAL,CLASSIC_LOOP,POP,GENERATION};
    unsigned n;
    for(n=0;n<sizeof(compact)/sizeof(compact[0]);n++)private_ranges_and_callbacks(1,compact[n]);
    for(n=0;n<sizeof(classic)/sizeof(classic[0]);n++)private_ranges_and_callbacks(0,classic[n]);
    physical_array_ids();private_program_ranges();
    puts("11 classic/compact callback fences, output boundaries and atomic physical array remap passed");
    return 0;
}
