#include <stdlib.h>
static int fail_after,attempts;static size_t fail_bytes;
static void *queue_alloc(size_t n,size_t bytes){++attempts;if(fail_bytes&&n==1&&bytes==fail_bytes){fail_bytes=0;return NULL;}if(fail_after&&!--fail_after)return NULL;return calloc(n,bytes);}
#define GSC_RUNTIME_CALLOC queue_alloc
#include "gsc_fixture.c"
#include "archive_trial.inc"
#define CHECK(x) do{if(!(x)){fprintf(stderr,"queue archive line %d: %s\n",__LINE__,#x);exit(1);}}while(0)
static const char simple[]="main(){level endon(\"stop\");report(7+leaf());}leaf(){wait .05;return 1;}reuse(){}";
static void prepare(Trial*t,const char *script,int selected,int cookie){
 archive_trial_prepare_profile(t,script,1,1);if(cookie)CHECK(gsc_runtime_select_game_array(t->vm));if(selected)CHECK(stack_wait_queue_select(t->vm));
}
static void entry(Trial *t,const char *name){GscEntityScriptEntry e={0};GscEntityScriptRun run={0};e.entity=archive_trial_owner;strcpy(e.module,"probe");strcpy(e.function,name);archive_trial_require(t,gsc_execute_entity_entry(t->vm,&e,&run),name);}
static void pressure(GscRuntime*r){while(r->array_count<GSC_ARRAY_CONTAINER_CAPACITY/2+8){Value garbage;CHECK(array_new(r,1,&garbage));}}
static void natural(int selected,int cookie){
 Trial tr;char script[2200];snprintf(script,sizeof(script),
 "main(){level endon(\"stop\");for(i=0;i<%d;i++){trash=[];}trash=0;row=[];row[0]=17;level.source[0]=row;level.source[1]=row;row=0;"
 "report(pair(leaf(),level.source));report(level.source[0][0]);report(level.source[1][0]);report(10+leaf());level waittill(\"go\");report(99);}"
 "leaf(){wait .05;return 1;}pair(value,a){return a[0][0]+value;}mutate(){level.source[0][0]=42;}",GSC_ARRAY_CONTAINER_CAPACITY/4);
 prepare(&tr,script,selected,cookie);CHECK(gsc_start(tr.vm));GscRuntime*r=tr.vm;Task*t=task_at(r,0);StackWaitArchive*a=t->wait_archive;uint64_t identity=a?a->identity:0;
 CHECK(t->status==TASK_SLEEP&&t->wake_ms==50&&t->depth==2&&t->r237_enqueued);
 CHECK(selected?(a&&!t->stack&&t->retained_archive_refs==1):(!a&&t->stack));
 if(selected){StackWaitArchiveHandle h={a,a->identity};CHECK(!stack_wait_archive_restore(r,h)&&!stack_wait_archive_free(r,h));}
 entry(&tr,"mutate");pressure(r);CHECK(array_collect_safe_point(r));CHECK(t->wait_archive==a);
 CHECK(gsc_notify(r,"unrelated"));archive_trial_frame(&tr,50);CHECK(tr.count==0&&t->wait_archive==a);
 archive_trial_frame(&tr,51);CHECK(tr.count==3);archive_trial_expect(&tr,0,18);archive_trial_expect(&tr,1,42);archive_trial_expect(&tr,2,17);
 CHECK(t->status==TASK_SLEEP&&t->wake_ms==100);if(selected)CHECK(t->wait_archive&&t->wait_archive->identity!=identity&&!t->stack);
 pressure(r);CHECK(array_collect_safe_point(r));archive_trial_frame(&tr,101);CHECK(tr.count==4);archive_trial_expect(&tr,3,11);
 CHECK(t->status==TASK_EVENT&&!t->wait_archive&&t->stack);CHECK(gsc_notify(r,"go"));CHECK(tr.count==4);archive_trial_frame(&tr,102);CHECK(tr.count==5);archive_trial_expect(&tr,4,99);CHECK(!r->stack_wait_archives);archive_trial_finish(&tr);
}
static void cancelled_and_teardown(int cookie){
 Trial tr;prepare(&tr,simple,1,cookie);CHECK(gsc_start(tr.vm));GscRuntime*r=tr.vm;Task*t=task_at(r,0);CHECK(t->wait_archive&&!t->stack&&t->retained_archive_refs==1);
 uint64_t serial=t->serial;CHECK(gsc_notify(r,"stop"));CHECK(t->status==TASK_DEAD&&!t->wait_archive&&!r->stack_wait_archives&&!t->retained_archive_refs);
 entry(&tr,"reuse");CHECK(task_at(r,0)==t&&t->serial!=serial&&t->status==TASK_DEAD);gsc_runtime_free(r);gsc_program_free(tr.program);
 prepare(&tr,simple,1,cookie);CHECK(gsc_start(tr.vm));CHECK(task_at(tr.vm,0)->wait_archive);gsc_runtime_free(tr.vm);gsc_program_free(tr.program);
}
static void resume_faults(int nth,int stale){
 Trial tr;prepare(&tr,simple,1,0);CHECK(gsc_start(tr.vm));GscRuntime*r=tr.vm;Task*t=task_at(r,0);StackWaitArchive*a=t->wait_archive;uint64_t insertion=t->r237_insertion,generation;
 archive_trial_frame(&tr,50);CHECK(gsc_r237_frame_begin(r,51,&generation));
 if(stale)t->r237_insertion++;else fail_after=nth;
 CHECK(!gsc_r237_run_current_bucket(r,generation));fail_after=0;CHECK(!tr.count&&t->wait_archive==a&&!t->stack&&t->r237_enqueued&&t->retained_archive_refs==1);
 CHECK(t->r237_insertion==insertion+stale);t->r237_insertion=insertion;r->error[0]=0;
 CHECK(gsc_r237_run_current_bucket(r,generation)&&gsc_r237_advance_exclusive(r,generation));CHECK(tr.count==1);archive_trial_expect(&tr,0,8);CHECK(!t->wait_archive&&!r->stack_wait_archives);archive_trial_finish(&tr);
}
static void capture_fault(void){
 Trial control,tr;prepare(&control,simple,0,0);CHECK(gsc_start(control.vm));Task*t=task_at(control.vm,0);size_t bytes=sizeof(StackWaitArchive)+(size_t)t->depth*sizeof(StackArchiveFrame)+(size_t)t->stack->count*sizeof(StackValue);
 gsc_runtime_free(control.vm);gsc_program_free(control.program);prepare(&tr,simple,1,0);fail_bytes=bytes;CHECK(!gsc_start(tr.vm)&&!fail_bytes);
 t=task_at(tr.vm,0);CHECK(t->status==TASK_SLEEP&&t->stack&&!t->wait_archive&&!tr.vm->stack_wait_archives&&!t->retained_archive_refs&&t->r237_enqueued);
 tr.vm->error[0]=0;archive_trial_frame(&tr,51);CHECK(tr.count==1);archive_trial_expect(&tr,0,8);archive_trial_finish(&tr);
}
static void event_cancel_reuse(void){
 Trial tr;const char*script="main(){level endon(\"stop\");report(7+waiter());}waiter(){level waittill(\"go\",v);return 1;}reuse(){}";
 prepare(&tr,script,1,0);CHECK(!stack_wait_archive_task(tr.vm,(const Task*)(uintptr_t)1)&&!stack_event_archive_task(tr.vm,(const Task*)(uintptr_t)1));CHECK(stack_event_queue_select(tr.vm));CHECK(gsc_start(tr.vm));GscRuntime*r=tr.vm;Task*t=task_at(r,0);uint64_t birth=t->serial;
 CHECK(t->status==TASK_EVENT&&t->wait_archive&&t->wait_archive->event_kind&&!t->stack&&t->retained_archive_refs==1);
 CHECK(gsc_notify(r,"stop"));CHECK(t->status==TASK_DEAD&&!t->wait_archive&&!r->stack_wait_archives&&!t->retained_archive_refs);
 entry(&tr,"reuse");CHECK(task_at(r,0)==t&&t->serial!=birth&&t->status==TASK_DEAD);gsc_runtime_free(r);gsc_program_free(tr.program);
 puts("PASS event_archive_endon_real_Task_slot_reuse_new_birth_exact_pin_release");
}
int main(void){event_cancel_reuse();for(int cookie=0;cookie<2;cookie++){natural(0,cookie);natural(1,cookie);cancelled_and_teardown(cookie);}resume_faults(1,0);resume_faults(2,0);resume_faults(0,1);capture_fault();puts("PASS queue_archive profiles=2 control_candidate=4 natural_ticks=50_51_101_102 results=18_42_17_11_99 GC_COW=PASS event_wait=PASS endon_reuse_teardown=2 capture_OOM=atomic resume_OOM=2 stale_insertion=refused checkpoint_API=separate");return 0;}
