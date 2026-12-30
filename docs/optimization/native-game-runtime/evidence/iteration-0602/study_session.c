/* Count complete calls without altering the witness. The entry lease is
 * synthetic. Session, owner callbacks and post-cohort checks are real. */
#define gsc_placed_postcohort_current countCurrent
#include "gsc_session.c"
#undef gsc_placed_postcohort_current
#include <assert.h>
int gsc_placed_postcohort_current(GscRuntime*,uint64_t);
void makeVM(void*,int);
void freeVM(void);
void changeVM(int);
int delegateLate(void*);
static unsigned long long visits,storagePerVisit,taskPerVisit;
static SessionActorBootstrapLease lease;
static GscActorBootstrapServices facade;
static GscSession*testS;
static void testRetire(uint64_t receipt){(void)receipt;assert(0);}
int countCurrent(GscRuntime*r,uint64_t id){
    ++visits;return gsc_placed_postcohort_current(r,id);
}
void receiveVM(GscProgram*p,GscRuntime*r,void*scope,int(*reader)(void*),unsigned long long storage,unsigned long long tasks){
    lease.runtime=testS->runtime=r;testS->program=p;
    lease.late_context=scope;lease.late_current=reader;
    storagePerVisit=storage;taskPerVisit=tasks;
}
GscSession*setupSession(GscMapExecutionCertificate actors,GscMapExecutionCertificate nodes,
    int(*program)(void*,uint64_t,uint64_t),uint64_t epoch,int fields){
    GscSession*s=testS=calloc(1,sizeof(*s));assert(s&&!session_cohort_active);
    memset(&lease,0,sizeof(lease));memset(&facade,0,sizeof(facade));
    session_cohort_active=&lease;lease.session=s;lease.id=s->view.session_id=41;
    lease.active=lease.late_attempted=lease.service_busy=lease.cohort_vm_active=1;
    lease.cohort_vm_kind=3;lease.prepared=lease.constructed=lease.placed_init_attempted=1;
    lease.pop_done=lease.pop_captured=lease.pop_returned=lease.hooks_returned=1;
    lease.facade=&facade;lease.facade_seal=facade;
    lease.late_invoked=lease.late_graph_active=lease.late_native_call=1;
    s->busy=s->actor_bootstrap_running=s->actor_bootstrap_enabled=1;
    s->view.state=GSC_SESSION_RUNNING;
    s->actor_bootstrap.placed_cohort=s->actor_bootstrap.placed_count=1;
    s->actor_bootstrap.map_certificate=actors;
    s->node_graph_id=s->node_graph_pin_id=41;
    s->node_graph_receipt=s->node_graph_pin=lease.late_receipt=917;
    s->node_graph_retire=testRetire;
    s->node_scripts_enabled=s->node_program_enabled=s->node_program_admitted=s->actor_program_enabled=1;
    s->node_script_phase=3;s->node_script_selection.map_certificate=nodes;
    s->node_program.current=s->actor_program.current=program;
    s->node_program.epoch=s->actor_program.epoch=epoch;
    s->node_program.receipt=s->actor_program.receipt=actors.receipt;
    makeVM(&lease,fields);
    visits=0;return s;
}
void releaseSession(void){
    freeVM();session_cohort_active=NULL;free(testS);testS=NULL;
}
void alterSession(int n){
    GscSession*s=testS;
    switch(n){
    case 1:lease.pop_done^=1;break;
    case 2:lease.late_receipt^=4;break;
    case 3:s->node_graph_pin^=4;break;
    case 4:s->actor_program.epoch^=4;break;
    case 5:s->node_program.receipt^=4;break;
    case 6:s->node_script_selection.map_certificate.receipt^=4;break;
    case 7:s->actor_bootstrap.map_certificate.receipt^=4;break;
    case 8:s->abort_requested^=1;break;
    case 9:s->node_program_admitted^=1;break;
    case 10:s->node_script_map_busy^=1;break;
    default:assert(0);
    }
}
void zeroVisits(void){visits=0;}
unsigned long long readVisits(void){return visits;}
unsigned long long readStorage(void){return storagePerVisit;}
unsigned long long readTasks(void){return taskPerVisit;}

static unsigned external,mutator;
static int swappedMap(uint64_t u){
    external++;
    if(mutator==1)changeVM(1);
    return u==73;
}
static int swappedProgram(void*p,uint64_t epoch,uint64_t receipt){
    (void)p;external++;
    if(mutator==2||mutator==3)changeVM(3);
    return epoch&&receipt==73;
}
static int swappedNode(uint64_t u){
    external++;
    if(mutator==4)changeVM(7);
    return u==testS->node_script_selection.map_certificate.receipt;
}
static int swappedLate(void*ctx){
    if(++external==mutator)changeVM(5);
    return delegateLate(ctx);
}
void foreign(int phase,int corrupt){
    GscSession*s=testS;mutator=corrupt?phase:0;external=0;
    switch(phase){
    case 1:s->actor_bootstrap.map_certificate.current=swappedMap;break;
    case 2:s->actor_program.current=swappedProgram;break;
    case 3:s->node_program.current=swappedProgram;break;
    case 4:s->node_script_selection.map_certificate.current=swappedNode;break;
    case 5:lease.late_current=swappedLate;if(corrupt)mutator=3;break;
    default:assert(0);
    }
}
unsigned externalCount(void){return external;}
