/* Actual private storage capture, live task, classic frame, results and
 * the ordinary post-cohort reader. Inputs are synthetic, not map assets. */
#include "gsc_fixture.c"
#include <assert.h>

static GscRuntime *testVM;
static GscProgram *testP;
static PlacedLateScope testLate;
static unsigned long long bytesStorage,bytesTasks;
static int (*realRead)(void*);
extern void receiveVM(GscProgram*,GscRuntime*,void*,int(*)(void*),unsigned long long,unsigned long long);
void changeVM(int what){
    GscRuntime *r=testVM;
    Task*t=task_at(r,0);
    switch(what){
    case 1:((unsigned char*)r->array_entries)[sizeof(r->array_entries)-1]^=1;break;
    case 2:((unsigned char*)r->arrays)[sizeof(r->arrays)-1]^=1;break;
    case 3:((unsigned char*)r->state_fields)[(size_t)r->state_field_capacity*sizeof(StateField)-1]^=1;break;
    case 4:((unsigned char*)&r->game_array_root)[sizeof(Value)-1]^=1;break;
    case 5:t->serial^=4;break;
    case 6:((unsigned char*)t->frames->classic)[sizeof(ClassicFrameStorage)-1]^=1;break;
    case 7:((unsigned char*)t->results)[sizeof(ResultsTask)-1]^=1;break;
    case 8:r->r237_next_insertion^=4;break;
    case 9:r->next_serial^=4;break;
    case 10:r->now_ms^=4;break;
    case 11:r->node_script_cache^=4;break;
    case 12:r->node_scripts[0].identity.runtime^=4;break;
    case 13:r->task_count^=1;break;
    case 14:((unsigned char*)r->placed_cohort->storage->entries)[sizeof(r->array_entries)-1]^=1;break;
    case 15:r->array_token^=4;break;
    case 16:r->placed_cohort->owner^=4;break;
    default:assert(0);
    }
}
int delegateLate(void*p){return realRead(p);}
void makeVM(void*authority,int fields){
    GscEntityExecutionCertificate entity={0};
    GscMapExecutionCertificate map={0};
    GscRuntime*r=testVM=calloc(1,sizeof(*r));
    GscProgram*p=testP=calloc(1,sizeof(*p));
    Task*t;
    PlacedCohortWitness*w;
    assert(p&&r&&authority&&(fields==256||fields==512||fields==8192));
    p->linked=1;p->function_program_token=151;p->module_count=p->func_count=1;
    p->funcs=calloc(1,sizeof(*p->funcs));assert(p->funcs);
    r->program=p;r->array_token=1981;r->next_serial=2;r->r237_next_insertion=2;
    r->state_enabled=r->started=r->lifetime_enabled=1;r->state_field_limit=8192;
    r->node_script_cache=8;r->node_script_count=1;
    r->node_scripts[0].identity.program=151;
    r->node_scripts[0].identity.runtime=r->array_token;
    assert(state_fields_reserve_free(r,fields,0)&&r->state_field_capacity==fields);
    r->task_count=1;
    t=r->lifetime_tasks[0]=calloc(1,sizeof(*t));assert(t);
    t->serial=1;t->depth=1;t->status=TASK_SLEEP;
    t->frames->classic=calloc(1,sizeof(ClassicFrameStorage));
    t->results=calloc(1,sizeof(ResultsTask));
    assert(t->frames->classic&&t->results);
    w=r->placed_cohort=placed_cohort_snapshot(r,41,0,&entity,&map);
    assert(w&&w->count==1);w->phase=PLACED_COHORT_LATE;
    w->storage=cohort_storage_capture(r);assert(w->storage);
    r->entity_certificate_busy=1;w->late_call=1;
    testLate.r=r;testLate.w=w;testLate.authority=authority;testLate.owner=41;testLate.rows=1;
    realRead=placed_late_session_current;
    assert(gsc_placed_postcohort_current(r,41));
    bytesStorage=sizeof(Value)+sizeof(r->arrays)+sizeof(r->array_entries)+(size_t)fields*sizeof(StateField);
    bytesTasks=sizeof(*t)+sizeof(ClassicFrameStorage)+sizeof(ResultsTask);
    receiveVM(p,r,&testLate,realRead,bytesStorage,bytesTasks);
}
void freeVM(void){
    GscRuntime*r=testVM;Task*t=task_at(r,0);
    r->entity_certificate_busy=0;
    placed_cohort_free(r,r->placed_cohort);r->placed_cohort=NULL;
    free(t->frames->classic);free(t->results);free(t);
    r->lifetime_tasks[0]=NULL;r->task_count=0;
    state_fields_release(r);free(testP->funcs);free(testP);free(r);testVM=NULL;testP=NULL;
}
