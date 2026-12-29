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

/* Fill the real directory before map::main. The lifetime policy itself must
 * remain bounded without the admitted INIT scope. Retained rows are checked
 * after two reallocations, failure, cancellation and slot reuse. */
static void cohort_directory_limits(void){
    GscRuntime *r=calloc(1,sizeof(*r));
    PlacedInitReturnScope pop={0};
    PlacedCohortWitness grant={0};
    int i;
    CHECK(r);
    for(i=0;i<MAX_THREADS;i++)CHECK(task_acquire(r,1)==r->tasks+i);
    CHECK(!task_acquire(r,1)&&strstr(r->error,"task limit"));
    CHECK(!r->extra_capacity&&!r->extra_tasks);
    r->task_count=0;r->error[0]=0;
    r->lifetime_enabled=1;r->next_serial=1;
    for(i=0;i<GSC_LIFETIME_TASK_CAPACITY;i++){
        Task *t=task_acquire(r,1);CHECK(t&&t==task_at(r,i));
        t->serial=r->next_serial++;t->status=TASK_EVENT;
    }
    CHECK(!task_acquire(r,1)&&strstr(r->error,"task limit"));
    r->error[0]=0;
    r->r237_frame_buckets_enabled=r->r243_thread_start_enabled=1;
    r->placed_return=&pop;pop.r=r;
    r->placed_init_initial_scope=r->entity_sequence_busy=1;
    CHECK(!task_directory_can_grow(r));
    r->placed_cohort=&grant;grant.owner=5;grant.phase=PLACED_COHORT_READY;
    CHECK(!task_directory_can_grow(r));
    grant.phase=PLACED_COHORT_BUSY;grant.pending=&grant;
    CHECK(!task_directory_can_grow(r));
    grant.pending=NULL;grant.checking=1;
    CHECK(!task_directory_can_grow(r));grant.checking=0;
    r->r238_array_value_cow_enabled=1;
    CHECK(task_directory_can_grow(r)&&!map_continuation_storage(r));
    CHECK(array_container_limit(r)==GSC_ARRAY_CONTAINER_CAPACITY);
    allocation_attempt=0;fail_allocation=1;
    CHECK(!task_acquire(r,1)&&strstr(r->error,"task directory allocation failed"));
    fail_allocation=0;r->error[0]=0;
    CHECK(r->task_count==GSC_LIFETIME_TASK_CAPACITY&&!r->extra_capacity&&!r->extra_tasks);
    for(i=0;i<r->task_count;i++){
        CHECK(task_at(r,i)->serial==(uint64_t)i+1);
        free(task_at(r,i));
    }
    free(r);
}

static int active_cohort_map(uint64_t receipt){return receipt==1;}
static void cohort_directory_growth(void){
    enum { BASE=GSC_LIFETIME_TASK_CAPACITY, N=BASE*2+1 };
    GscEntityExecutionCertificate cert={0};
    GscMapExecutionCertificate map={1,active_cohort_map};
    GscRuntime *r=calloc(1,sizeof(*r));
    PlacedInitReturnScope pop={0};
    PlacedCohortWitness *prior,*now;
    Task *q[N],*saved;
    Task **dir;
    int i;
    CHECK(r);
    r->lifetime_enabled=r->endon_enabled=r->r237_frame_buckets_enabled=r->r243_thread_start_enabled=1;
    r->next_serial=1;r->r237_next_insertion=1;r->next_blast_wait_serial=1;
    prior=placed_cohort_snapshot(r,1,0,&cert,&map);CHECK(prior);
    r->placed_cohort=prior;prior->phase=PLACED_COHORT_BUSY;
    r->placed_return=&pop;pop.r=r;
    r->placed_init_initial_scope=r->entity_sequence_busy=1;
    for(i=0;i<N;i++){
        if(i==BASE||i==2*BASE){
            /* A retirement pending on a host pin must follow the directory. */
            Task *held=q[i-1];
            held->host_entry_pins=1;task_retire_context(r,held);
            CHECK(held->status==TASK_DEAD);
            if(i==2*BASE){
                dir=r->extra_tasks;
                allocation_attempt=0;fail_allocation=1;
                CHECK(!task_acquire(r,1)&&strstr(r->error,"task directory allocation failed"));
                fail_allocation=0;r->error[0]=0;
                CHECK(r->extra_tasks==dir&&r->task_count==i&&r->extra_capacity==BASE);
            }
        }
        q[i]=task_acquire(r,1);CHECK(q[i]&&q[i]->directory_slot==(unsigned)i+1);
        q[i]->status=TASK_READY;q[i]->serial=r->next_serial++;
        r->executing_task=q[i];CHECK(endon_register(r,q[i],NULL,"close",1,0));r->executing_task=NULL;
        str_copy(q[i]->event,sizeof(q[i]->event),"open");
        q[i]->blast_wait_serial=r->next_blast_wait_serial++;
        event_wait_commit(r,q[i]);
        if(i==BASE||i==2*BASE){
            unsigned slot=i-1;
            CHECK(task_retirement_bits(r)[slot/32]&(1u<<(slot%32)));
        }
        if(i==BASE){
            now=placed_cohort_snapshot(r,1,1,&cert,&map);CHECK(now&&now->count==BASE);
            r->placed_cohort=now;now->phase=PLACED_COHORT_BUSY;
            placed_cohort_free(r,prior);prior=now;
        }
    }
    CHECK(placed_cohort_same(r,prior,1,0)&&!placed_cohort_same(r,prior,0,1));
    CHECK(!r->expand_map_tasks&&task_directory_limit(r)>=N);
    for(i=0;i<N;i++){
        CHECK(q[i]==task_at(r,i)&&q[i]->serial==(uint64_t)i+1);
    }
    now=placed_cohort_snapshot(r,1,2,&cert,&map);CHECK(now&&now->count==N-2);
    r->placed_cohort=now;now->phase=PLACED_COHORT_READY;
    placed_cohort_free(r,prior);
    r->placed_return=NULL;r->entity_sequence_busy=r->placed_init_initial_scope=0;
    CHECK(!task_directory_can_grow(r)&&placed_cohort_liveness(r,now,0,1));
    CHECK(!gsc_runtime_storage_separate(r,q[N-1],1));
    CHECK(!gsc_runtime_storage_separate(r,now->members[N-3].task_bytes,1));
    q[N-1]->event[0]='x';CHECK(!placed_cohort_same(r,now,0,1));q[N-1]->event[0]='o';
    saved=r->extra_tasks[0];r->extra_tasks[0]=q[N-1];CHECK(!placed_cohort_same(r,now,0,1));
    r->extra_tasks[0]=NULL;CHECK(!placed_cohort_snapshot(r,1,2,&cert,&map));
    r->extra_tasks[0]=saved;CHECK(placed_cohort_same(r,now,0,1));
    r->placed_cohort=NULL;placed_cohort_free(r,now);
    r->expand_map_tasks=1;notify_index_cohort(r);
    CHECK(!r->notify_untracked);
    for(i=0;i<N;i++)if(q[i]->status!=TASK_DEAD){
        VmEventSource src=event_source(NULL,0);
        CHECK(q[i]->notify_slot==i+1&&notify_next(r,&src,i)==i);
    }
    q[BASE-1]->host_entry_pins=q[2*BASE-1]->host_entry_pins=0;
    endon_collect_retired(r);
    CHECK(task_acquire(r,1)==q[BASE-1]);
    CHECK(q[BASE-1]->serial==0&&q[BASE-1]->endon_count==0);
    q[BASE-1]->status=TASK_DEAD;
    CHECK(payload_deliver(r,NULL,"close",NULL,0,1)==0);
    CHECK(!gsc_active_threads(r));endon_collect_retired(r);
    for(i=0;i<N;i++)free(q[i]);
    free(r->extra_tasks);free(r);
}

int main(void){
    cohort_directory_limits();cohort_directory_growth();
    cohort_notifications(0);
    cohort_notifications(1);
    puts("PASS bounded legacy tasks and two growth boundaries");
    puts("PASS initial event subscriptions, registration order, payload and endon");
    return 0;
}
