"""Cross-check suspended bytecode task roots with an independent physical scan."""
import argparse
from pathlib import Path
import subprocess
import tempfile
from run_campaign_vehicle_event_test import stage

CHECK = r"""
#include <assert.h>
#include <stdio.h>
#include <stdlib.h>
#include "gsc_fixture.c"

void __cdecl G_Printf(const char *fmt,...){(void)fmt;}
static unsigned rounds, visits, omitted, physical, tail, aliases;
static GscRuntime *vm;
static GscProgram *program;
static unsigned seed=2003;
static unsigned random_value(void){return seed=1664525u*seed+1013904223u;}

static Task *born(int n){
 Task *t=task_acquire(vm,1);
 Frame *f;
 const StackLocalLayout *layout=vm->stack_program.locals;
 assert(t&&t==task_at(vm,n)&&t->directory_slot==(unsigned)n+1);
 assert(!t->wait_without_arrays&&array_task_next(vm,n)==n);
 assert(layout->count>=3);
 t->status=TASK_READY;t->serial=vm->next_serial++;
 t->stack=calloc(1,sizeof(*t->stack));assert(t->stack);
 t->stack->strings=&vm->stack_strings;
 t->stack->values=calloc(4,sizeof(StackValue));
 assert(t->stack->values);t->stack->capacity=4;
 t->stack->count=3;
 t->depth=2;
 for(int k=0;k<t->depth;k++){
  f=t->frames+k;
  f->compact=calloc(1,stack_local_storage_bytes(layout));assert(f->compact);
  stack_local_init_storage(f->compact,layout,&vm->stack_strings);
  f->local_count=3;f->allocation=k+1;
 }
 t->event_filter_count=1;
 return t;
}
static void suspend(Task *t,int status){
 vm->executing_task=t;
 t->status=status;
 array_task_suspend(vm,t);
 vm->executing_task=NULL;
}
static void expect_handle(uint32_t *id,const uint64_t *token,int *counts,ArrayRootLog *ordered){
 assert(!*token&&*id&&*id<=(unsigned)vm->array_count);
 counts[*id-1]++;
 if(ordered->count<ARRAY_ROOT_LOG_CAPACITY){
  ordered->slots[ordered->count].id=id;
  ordered->slots[ordered->count].token=token;
 }
 ++ordered->count;
}
/* Read all live cells, including slots which claim they can be omitted.
 * Compare identities, multiplicity and exact mutable cell addresses. */
static void crosscheck(void){
 int n,k,i,selected=0;
 static int expected[GSC_ARRAY_CONTAINER_STORAGE],actual[GSC_ARRAY_CONTAINER_STORAGE],classic[GSC_ARRAY_CONTAINER_STORAGE];
 static ArrayRootLog ordered,seen;
 static ArrayCollection c;
 memset(expected,0,sizeof(expected));ordered.count=0;seen.count=0;memset(&c,0,sizeof(c));
#define FULL(x) do{if((x).kind==V_ARRAY)expect_handle(&(x).array,&(x).object_token,expected,&ordered);}while(0)
#define CELL(x) do{if((x).kind==V_ARRAY)expect_handle(&(x).u.reference.id,&(x).u.reference.token,expected,&ordered);}while(0)
 for(n=0;n<vm->task_count;n++){
  Task *t=task_at(vm,n);
  int before=ordered.count;
  if(t->status==TASK_DEAD)continue;
  FULL(t->initial_self);
  for(k=0;k<t->event_filter_count;k++)FULL(t->event_filters[k]);
  for(i=0;i<t->depth;i++){
   Frame *f=t->frames+i;
   FULL(f->self);
   for(k=0;k<f->local_count;k++)CELL(f->compact->values[k]);
  }
  for(k=0;k<t->stack->count;k++)CELL(t->stack->values[k]);
  if(ordered.count>before)assert(!array_task_wait_empty(t)&&array_task_next(vm,n)==n);
  if(n>=NOTIFY_SLOTS){assert(array_task_next(vm,n)==n);++tail;}
 }
#undef FULL
#undef CELL
 for(n=array_task_next(vm,0);n<vm->task_count;n=array_task_next(vm,n+1))++selected;
 visits+=selected;physical+=vm->task_count;omitted+=vm->task_count-selected;
 c.record=&seen;array_collect_roots(vm,&c);assert(!c.failed);
 assert(seen.count==(ordered.count>ARRAY_ROOT_LOG_CAPACITY?-1:ordered.count));
 for(k=0;k<seen.count;k++)assert(seen.slots[k].id==ordered.slots[k].id&&
                              seen.slots[k].token==ordered.slots[k].token);
 assert(r238_cow_references_reference(vm,NULL,classic,1));
 assert(r238_cow_references(vm,NULL,actual,1));
 /* Both COW paths encode absent, unique and shared as 0, 1 and 2.
  * Keep full multiplicities above for the independent GC walk. */
 assert(!memcmp(classic,actual,sizeof(actual)));
 unsigned full=0;
 for(n=0;n<GSC_ARRAY_CONTAINER_STORAGE;++n){
  assert(actual[n]==(expected[n]<2?expected[n]:2));
  full+=expected[n];
 }
 assert(full==(unsigned)ordered.count);
 aliases+=ordered.count;
 ++rounds;
}
static Value reference(int index){
 Value v={0};
 v.kind=V_ARRAY;v.array=(unsigned)vm->array_count-index%5;
 return v;
}
static void populate(Task *t,int place,int index){
 Value v=reference(index);
 array_task_ready(vm,t);
 memset(&t->initial_self,0,sizeof(Value));
 memset(t->event_filters,0,sizeof(Value));
 for(int i=0;i<2;i++){
  memset(&t->frames[i].self,0,sizeof(Value));
  memset(t->frames[i].compact->values,0,3*sizeof(StackValue));
 }
 memset(t->stack->values,0,3*sizeof(StackValue));
 switch(place){
  case 0:break;
  case 1:t->initial_self=v;break;
  case 2:t->event_filters[0]=v;break;
  case 3:t->frames[1].self=v;break;
  case 4:assert(frame_local_store(vm,t->frames+1,2,&v,1));break;
  case 5:assert(stack_value_pack(&vm->stack_strings,&v,t->stack->values+2));break;
  case 6:
   assert(frame_local_store(vm,t->frames,0,&v,1));
   assert(frame_local_store(vm,t->frames+1,1,&v,1));
   assert(stack_value_pack(&vm->stack_strings,&v,t->stack->values+1));break;
  default:assert(0);
 }
 suspend(t,index&1?TASK_SLEEP:TASK_EVENT);
 assert(!!array_task_wait_empty(t)==!place);
}
static void exercise(void){
 int n;
 static int failed[GSC_ARRAY_CONTAINER_STORAGE];
 Value v;
 vm->lifetime_enabled=vm->expand_map_tasks=vm->r237_frame_buckets_enabled=1;
 vm->r238_array_value_cow_enabled=vm->arrays_enabled=vm->r243_thread_start_enabled=1;
 vm->native_readonly_scan=vm->map_actor_animations_enabled=1;
 for(n=0;n<GSC_ARRAY_CONTAINER_CAPACITY;n++)assert(array_new(vm,1,&v));
 for(n=0;n<NOTIFY_SLOTS+7;n++)populate(born(n),0,n);
 crosscheck();assert(omitted==NOTIFY_SLOTS);
 /* Before a foreign write the bit must be revoked. A local holding an
  * array is now the sole root. A complete remap must rewrite that cell. */
 Task *t=task_at(vm,31);
 vm->executing_task=task_at(vm,33);
 assert(frame_local_store(vm,t->frames+1,0,&v,1));vm->executing_task=NULL;
 crosscheck();
 assert(array_collect_safe_point(vm)&&vm->array_count==1);
 assert(t->frames[1].compact->values[0].u.reference.id==1);
 crosscheck();
 for(n=1;n<GSC_ARRAY_CONTAINER_CAPACITY;n++)assert(array_new(vm,1,&v));
 for(n=0;n<vm->task_count;n++)populate(task_at(vm,n),1+n%6,n);
 crosscheck();
 assert(array_collect_safe_point(vm)&&vm->array_count==5);
 crosscheck();
 for(n=0;n<vm->task_count;n++)populate(task_at(vm,n),n%11==0?1+n%6:0,n);
 crosscheck();
 for(n=0;n<140;n++){
  unsigned k=random_value()%vm->task_count;
  int p=random_value()%7;
  t=task_at(vm,k);
  if(!(n%3)){
   t->status=TASK_DEAD;
   task_retire_frames(t);
   t=born(k);
  }
  populate(t,p,n);
  crosscheck();
 }
 t=task_at(vm,67);populate(t,0,1);
 array_task_ready(vm,t);
 assert(!t->wait_without_arrays&&array_task_next(vm,67)==67);
 vm->stack_wait_queue_enabled=1;suspend(t,TASK_SLEEP);
 assert(!array_task_wait_empty(t));
 vm->stack_wait_queue_enabled=0;
 vm->native_readonly_scan=0;suspend(t,TASK_EVENT);
 assert(!array_task_wait_empty(t));
 vm->native_readonly_scan=1;
 vm->r55_breakdown_scope=1;suspend(t,TASK_SLEEP);vm->r55_breakdown_scope=0;
 assert(!array_task_wait_empty(t));
 populate(t,5,0);
 t->stack->values[2].u.reference.token=77;
 suspend(t,TASK_EVENT);
 assert(!array_task_wait_empty(t));
 assert(!r238_cow_references(vm,NULL,failed,1));
 assert(vm->error[0]);
}
int main(void){
 char why[256]={0};
 _set_abort_behavior(0,_WRITE_ABORT_MSG|_CALL_REPORTFAULT);_set_error_mode(_OUT_TO_STDERR);
 program=gsc_program_create();assert(program);
 assert(gsc_module_compile(program,"animscripts/stop","main(){a=1;b=2;c=3;wait .05;}",why,sizeof(why)));
 assert(gsc_program_link(program,"animscripts/stop",why,sizeof(why)));
 vm=gsc_runtime_new(program,NULL,NULL,why,sizeof(why));assert(vm);
 assert(gsc_runtime_select_stack_vm(vm,why,sizeof(why)));
 exercise();
 printf("PASS %u ordered walks, %u roots, %u visited of %u physical slots, %u omitted, %u tail\n",
           rounds,aliases,visits,physical,omitted,tail);
 gsc_runtime_free(vm);gsc_program_free(program);return 0;
}
"""


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--asan", action="store_true")
    args = parser.parse_args()
    with tempfile.TemporaryDirectory() as temp:
        path = Path(temp)
        stage(path)
        (path / "roots.c").write_text(CHECK, encoding="utf-8")
        flags = ["/Od", "/Zi", "/fsanitize=address"] if args.asan else ["/O2"]
        subprocess.run(["cl", "/nologo", "/W3", "/std:c11", "/MT", "/Gy", "/Gw", *flags,
                        "/D_CRT_SECURE_NO_WARNINGS", "/Isrc/game", "/Isrc/game/cod1_gsc",
                        "roots.c", "src/game/cod1_gsc/gsc_native_imports.c",
                        "src/game/cod1_gsc/gsc_session.c", "/link", "/opt:ref", "/incremental:no"],
                       cwd=path, check=True)
        subprocess.run([path / "roots.exe"], cwd=path, check=True)


if __name__ == "__main__":
    main()
