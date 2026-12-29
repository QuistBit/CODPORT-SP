/* Exercise private ownership transitions on the same VM implementation
 * used by the campaign overlay. The allocator can fail a selected call. */
#include <stdlib.h>
#include <stdio.h>
static int fail_allocation,allocation_attempt;
static void *test_calloc(size_t count,size_t size){
    if(fail_allocation&&++allocation_attempt==fail_allocation)return NULL;
    return calloc(count,size);
}
#define GSC_RUNTIME_CALLOC test_calloc
#include "gsc_fixture.c"
void G_Printf(const char *fmt,...){(void)fmt;}
static void check(int ok,int line){
    if(!ok){fprintf(stderr,"Cohort storage test failed at %d\n",line);exit(1);}
}
#define CHECK(x) check(!!(x),__LINE__)

/* Register real event and cancellation subscriptions before map::main.
 * Their order deliberately differs from slot order. Deliver the first
 * event before any of the sleepers can execute another instruction. */
static void cohort_notifications(int indexed){
    GscRuntime *r=calloc(1,sizeof(*r));
    GscProgram *g=calloc(1,sizeof(*g));
    GscEntityRef owner={0};
    Task *q[4];
    int i;
    const int order[]={1,0,2};
    const int args[]={0,0};
    Value payload={0};
    Expr name={0};
    VmEventSource source;
    CHECK(r&&g);
    owner.epoch=74;owner.slot=27;owner.generation=3;
    source=event_source(&owner,0);
    r->program=g;g->expr=&name;g->expr_count=1;str_copy(name.name,sizeof(name.name),"value");
    r->lifetime_enabled=r->endon_enabled=r->r237_frame_buckets_enabled=1;
    r->next_serial=r->r237_next_insertion=r->next_blast_wait_serial=1;
    for(i=0;i<4;i++){
        Frame *f;
        q[i]=task_acquire(r,1);CHECK(q[i]&&!q[i]->notify_slot);
        q[i]->status=TASK_READY;q[i]->serial=r->next_serial++;
        q[i]->depth=1;f=q[i]->frames;f->allocation=++q[i]->frame_sequence;
        f->classic=calloc(1,sizeof(*f->classic));CHECK(f->classic);
        r->executing_task=q[i];
        if(i>1)CHECK(endon_register(r,q[i],NULL,"close",1,0));
        r->executing_task=NULL;
    }
    q[3]->status=TASK_SLEEP;
    for(i=0;i<3;i++){
        Task *t=q[order[i]];
        CHECK(payload_register(r,t,t->frames,&source,"open",args,2,1));
    }
    r->expand_map_tasks=1;
    if(indexed)notify_index_cohort(r);else r->notify_untracked=1;
    CHECK(!!r->notify_untracked==!indexed);
    if(indexed)CHECK(q[0]->notify_slot==1&&q[3]->notify_slot==4);
    payload.kind=V_NUMBER;payload.number=17;
    CHECK(payload_deliver(r,&owner,"open",&payload,1,1)==3);
    for(i=0;i<3;i++){
        Task *t=q[order[i]];
        CHECK(t->status==TASK_READY&&t->r237_enqueued&&t->r237_insertion==(uint64_t)(3-i));
        CHECK(t->frames->classic->locals[0].value.number==17&&!t->delivery_next);
    }
    CHECK(payload_deliver(r,NULL,"close",NULL,0,1)==0);
    CHECK(q[0]->status==TASK_READY&&q[1]->status==TASK_READY);
    CHECK(q[2]->status==TASK_DEAD&&q[3]->status==TASK_DEAD&&!r->error[0]);
    for(i=0;i<4;i++){task_results_clear(q[i]);free(q[i]);}
    free(g);free(r);
}

int main(void){
    cohort_notifications(0);
    cohort_notifications(1);
    puts("PASS initial event subscriptions, registration order, payload and endon");
    return 0;
}
