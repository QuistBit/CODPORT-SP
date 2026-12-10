#include <stdlib.h>
static int attempts,fail_after;
static void *archive_alloc(size_t n,size_t bytes){++attempts;if(fail_after&&!--fail_after)return NULL;return calloc(n,bytes);}
#define GSC_RUNTIME_CALLOC archive_alloc
#include "gsc_fixture.c"
#include "archive_trial.inc"
#define CHECK(x) do{if(!(x)){fprintf(stderr,"archive array line %d: %s\n",__LINE__,#x);exit(1);}}while(0)
static Task *setup(Trial *t,int cookie){
 char source[2048];
 snprintf(source,sizeof(source),
 "main(){level endon(\"stop\");for(i=0;i<%d;i++){trash=[];}trash=0;"
 "row=[];row[0]=17;level.source[0]=row;level.source[1]=row;row=0;"
 "report(pair(leaf(),level.source));report(level.source[0][0]);report(level.source[1][0]);}"
 "leaf(){wait .05;return 1;}pair(value,a){return a[0][0]+value;}"
 "mutate(){level.source[0][0]=42;}clear(){level.source=0;}",GSC_ARRAY_CONTAINER_CAPACITY/4);
 archive_trial_prepare_profile(t,source,1,1);
 if(cookie)CHECK(gsc_runtime_select_game_array(t->vm));
 CHECK(gsc_start(t->vm));CHECK(t->count==0);
 Task *task=task_at(t->vm,0);CHECK(task->status==TASK_SLEEP&&task->depth==2&&task->stack);
 return task;
}
static StackValue *array_cell(StackWaitArchiveHandle h){
 StackValue *v=NULL;for(int n=0;n<h.owner->count;n++)if(stack_archive_values(h.owner)[n].kind==V_ARRAY){CHECK(!v);v=stack_archive_values(h.owner)+n;}CHECK(v);return v;
}
static Value read_index(GscRuntime *r,const Value *a,int i){Value out,key={0};key.kind=V_NUMBER;key.number=i;CHECK(array_index_read(r,a,&key,1,&out));return out;}
static void dag(GscRuntime*r,StackValue*v,int expected){
 Value a={0};CHECK(stack_value_read(&r->stack_strings,v,&a));Value x=read_index(r,&a,0),y=read_index(r,&a,1);
 CHECK(x.kind==V_ARRAY&&y.kind==V_ARRAY&&x.array==y.array&&x.object_token==y.object_token);
 Value z=read_index(r,&x,0);CHECK(z.kind==V_NUMBER&&z.number==expected);
}
static void entry(Trial *t,const char *name){
 GscEntityScriptEntry e={0};GscEntityScriptRun run={0};e.entity=archive_trial_owner;
 strcpy(e.module,"probe");strcpy(e.function,name);
 archive_trial_require(t,gsc_execute_entity_entry(t->vm,&e,&run),name);
}
static void pressure(GscRuntime*r){while(r->array_count<GSC_ARRAY_CONTAINER_CAPACITY/2+8){Value garbage;CHECK(array_new(r,1,&garbage));}}
static void refs(GscRuntime*r,StackValue*v,int expected){
 int a[GSC_ARRAY_CONTAINER_CAPACITY],b[GSC_ARRAY_CONTAINER_CAPACITY];
 CHECK(r238_cow_references(r,NULL,a,1));CHECK(r238_cow_references_reference(r,NULL,b,1));CHECK(!memcmp(a,b,sizeof(a)));
 CHECK(a[v->u.reference.id-1]==expected);
}
static void natural(int cookie){
 Trial tr;Task*t=setup(&tr,cookie);GscRuntime*r=tr.vm;StackWaitArchiveHandle h={0};
 StackValue *live=NULL;for(int n=0;n<t->stack->count;n++)if(t->stack->values[n].kind==V_ARRAY)live=t->stack->values+n;CHECK(live);
 uint64_t original_token=live->u.reference.token;int capture_attempts=attempts;
 live->u.reference.token^=1;CHECK(!stack_wait_archive_capture(r,t,&h)&&attempts==capture_attempts&&!r->stack_wait_archives);
 live->u.reference.token=original_token;
 CHECK(stack_wait_archive_capture(r,t,&h));StackValue*v=array_cell(h);uint64_t token=v->u.reference.token;
 CHECK(cookie?(token==r->array_token&&token!=0):token==0);dag(r,v,17);
 stack_task_free(t);CHECK(!t->stack);refs(r,v,2);CHECK(!array_sparse_unshared(r,v->u.reference.id,NULL));
 entry(&tr,"mutate");dag(r,v,17);refs(r,v,1);
 pressure(r);int count=r->array_count,entries=r->array_entry_count,prior=attempts;
 ArrayContainer *containers=malloc(sizeof(r->arrays));ArrayEntry *members=malloc(sizeof(r->array_entries));CHECK(containers&&members);
 memcpy(containers,r->arrays,sizeof(r->arrays));memcpy(members,r->array_entries,sizeof(r->array_entries));
 uint32_t old=v->u.reference.id;v->u.reference.token=token^1;
 CHECK(!stack_wait_archive_restore(r,h)&&attempts==prior&&!t->stack&&r->stack_wait_archives==h.owner);
 CHECK(!array_collect_safe_point(r));CHECK(r->array_count==count&&r->array_entry_count==entries&&v->u.reference.id==old);
 CHECK(!memcmp(containers,r->arrays,sizeof(r->arrays))&&!memcmp(members,r->array_entries,sizeof(r->array_entries)));
 r->error[0]=0;
 int badrefs[GSC_ARRAY_CONTAINER_CAPACITY];CHECK(!r238_cow_references_reference(r,NULL,badrefs,1));char why[sizeof(r->error)];memcpy(why,r->error,sizeof(why));r->error[0]=0;
 CHECK(!r238_cow_references(r,NULL,badrefs,1)&&!strcmp(why,r->error));r->error[0]=0;
 CHECK(r->array_count==count&&r->array_entry_count==entries&&v->u.reference.id==old&&!memcmp(containers,r->arrays,sizeof(r->arrays))&&!memcmp(members,r->array_entries,sizeof(r->array_entries)));
 v->u.reference.token=token;free(containers);free(members);
 CHECK(array_collect_safe_point(r));CHECK(r->array_count<count&&v->u.reference.id!=old&&v->u.reference.token==token);dag(r,v,17);refs(r,v,1);
 for(int n=1;n<=2;n++){fail_after=n;CHECK(!stack_wait_archive_restore(r,h));fail_after=0;CHECK(!t->stack&&r->stack_wait_archives==h.owner);dag(r,v,17);}
 CHECK(stack_wait_archive_restore(r,h)&&!r->stack_wait_archives);archive_trial_frame(&tr,51);
 CHECK(tr.count==3);archive_trial_expect(&tr,0,18);archive_trial_expect(&tr,1,42);archive_trial_expect(&tr,2,17);archive_trial_finish(&tr);
}
static void cancelled(int cookie){
 Trial tr;Task*t=setup(&tr,cookie);GscRuntime*r=tr.vm;StackWaitArchiveHandle h={0};CHECK(stack_wait_archive_capture(r,t,&h));
 StackWaitArchiveHandle h2={0};CHECK(stack_wait_archive_capture(r,t,&h2));
 StackValue*v=array_cell(h);uint64_t token=v->u.reference.token;
 CHECK(gsc_notify(r,"stop")&&t->status==TASK_DEAD&&!t->stack);CHECK(t->depth==0&&h.owner->depth==2&&stack_archive_shape(h.owner));entry(&tr,"clear");
 refs(r,v,2);CHECK(!array_sparse_unshared(r,v->u.reference.id,NULL));pressure(r);uint32_t old=v->u.reference.id;
 CHECK(array_collect_safe_point(r));CHECK(v->u.reference.id!=old&&v->u.reference.token==token);dag(r,v,17);dag(r,array_cell(h2),17);CHECK(array_cell(h2)->u.reference.id==v->u.reference.id);refs(r,v,2);CHECK(stack_wait_archive_free(r,h2));refs(r,v,1);CHECK(array_sparse_unshared(r,v->u.reference.id,NULL));
 CHECK(r->array_count==2+cookie);CHECK(!stack_wait_archive_restore(r,h));CHECK(stack_wait_archive_free(r,h)&&!r->stack_wait_archives);
 pressure(r);CHECK(array_collect_safe_point(r));CHECK(r->array_count==cookie);archive_trial_finish(&tr);
}
int main(void){for(int cookie=0;cookie<2;cookie++){natural(cookie);cancelled(cookie);}puts("PASS archive_array profiles=2 natural_COW_remap=2 cancelled_sole_owner=2 invalid_token_atomic=2 capture_refusal=2 COW_invalid_refusal=4 dual_archive=2 restore_OOM=4");return 0;}
