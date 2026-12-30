/* Run the exact previous continuation and the candidate in the same VM.
 * The fault injector targets only extension of the Task pointer directory. */
#include <stddef.h>
#include <stdlib.h>
static void *guarded_alloc(size_t,size_t);
#define GSC_RUNTIME_CALLOC guarded_alloc
#include "gsc_fixture.c"
#include "previous.inc"
#include <assert.h>
extern int route,limit,burst,passes;
static GscRuntime *bound;
static Task *pending[512];static uint64_t stamps[512],last;
static int births,resumes,aborted,checkpoints,reused;
static void *guarded_alloc(size_t n,size_t width){
    if((route==4||route==5)&&bound&&width==sizeof(Task*)&&
       n==(size_t)(route==4?128:256)&&bound->task_count==task_directory_limit(bound)){
        aborted++;return NULL;
    }
    return calloc(n,width);
}
static int refused(void*p){(void)p;return 0;}
int trial(GscRuntime*r,const GscMapExecutionCertificate*c,int(*current)(void*),void*ctx){
    int ok;
    assert(r&&!r->started&&r->lifetime_enabled&&!r->expand_map_tasks&&task_directory_limit(r)==128);
    bound=r;births=resumes=checkpoints=reused=aborted=0;last=0;
    memset(pending,0,sizeof(pending));memset(stamps,0,sizeof(stamps));
    if(route){
        GscResourceBootstrapEntry in={0};
        GscResourceBootstrapResult out;
        char buf[192]={0};
        strcpy(in.module,"maps/bounds");strcpy(in.function,"begin");in.certificate=*c;
        ok=gsc_start_resource_hooks(r,&in,1,&out,buf,sizeof(buf));
        if(!ok)fprintf(stderr,"bootstrap refused %s %s\n",buf,r->error);
        assert(ok&&out.attempted==1&&r->bootstrap_returned&&r->bootstrap_started);
        assert(!r->expand_map_tasks&&!r->advancing);
        if(route==1)ok=prior_entry(r,c,current,ctx);
        else if(route==3)ok=gsc_start_configured_main_after_bootstrap(r,c);
        else ok=gsc_start_composed_map_after_bootstrap(r,c,route==6?refused:current,ctx);
    }else ok=gsc_start_with_map(r,c,current,ctx);
    assert(!r->map_start_loop_count&&!r->map_start_loop_limit&&!r->advancing&&!r->execution_budget);
    assert(!r->map_model_start_root&&!r->map_model_start_stamp);
    assert(r->expand_map_tasks==(route==2||route==4||route==5));
    return ok;
}
void observe(const char*line){
    GscRuntime*r=bound;Task*t=r->executing_task;
    assert(r->advancing&&t&&r->execution_budget);
    if(!t->serial)assert(!route&&t==task_at(r,0));
    if(!strcmp(line,"enter")){
        assert(births<limit*passes&&t->serial>last);
        int i=births%limit;
        if(births>=limit){assert(pending[i]==t&&stamps[i]<t->serial);++reused;}
        pending[i]=t;last=stamps[i]=t->serial;++births;
    }else if(!strcmp(line,"ready")){
        assert(births-resumes==limit&&r->task_count==limit+1);
        for(int i=0;i<limit;i++){
            Task*q=task_at(r,i+1);
            assert(q==pending[i]&&stamps[i]==q->serial&&q->depth>0);
            assert(q->status==(i<burst?TASK_SLEEP:TASK_EVENT));
        }
        ++checkpoints;
    }else if(!strcmp(line,"wake")){
        int n=resumes%limit;
        /* Events are signalled before the timer bucket. */
        /* Timer nodes enter at the head. Event listeners emerge in birth order. */
        int i=n<limit-burst?n+burst:limit-n-1;
        if(pending[i]!=t)fprintf(stderr,"wake mismatch n=%d expected index=%d got=%llu expected=%llu\n",n,i,(unsigned long long)t->serial,(unsigned long long)stamps[i]);
        assert(t==pending[i]&&stamps[i]==t->serial);++resumes;
    }else if(!strcmp(line,"done")){
        assert(resumes==limit*passes&&births==resumes&&reused==(passes-1)*limit);
    }else abort();
}
static int lastDir,lastCount;
void observe_free(GscRuntime*r){
    if(r&&r==bound){
        lastDir=task_directory_limit(r);lastCount=r->task_count;
        assert(lastCount<=lastDir);
        for(int i=0;i<births&&i<limit;i++)assert(task_at(r,i+1)==pending[i]&&pending[i]->serial==stamps[i]);
        bound=NULL;
    }
    gsc_runtime_free(r);
}
void audit(int backend,int part,int ok){
    GscRuntime*r=bound;
    printf("vm %d case %d route %d n %d timer %d waves %d ok %d born %d woke %d checkpoints %d reuse %d dir %d allocated %d failed_alloc %d\n",
        backend,part,route,limit,burst,passes,ok,births,resumes,checkpoints,reused,r?task_directory_limit(r):lastDir,r?r->task_count:lastCount,aborted);
    if(ok){
        assert(births==limit*passes&&resumes==births&&checkpoints==passes);
        assert(!gsc_active_threads(r)&&!aborted&&r->task_count==limit+1);
        for(int n=0;n<r->task_count;n++)assert(task_at(r,n)->status==TASK_DEAD);
    }else{
        assert(!resumes&&!reused&&!checkpoints&&births==(route==6?0:route==5?255:127));
        assert(aborted==(route==4||route==5));
        assert(!r);
    }
    if(r)for(int i=0;i<births&&i<limit;i++){
        assert(task_at(r,i+1)==pending[i]&&pending[i]->serial==stamps[i]);
    }
    bound=NULL;
}
