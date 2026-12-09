#include <stdlib.h>
static int attempts;
static void *function_alloc(size_t n,size_t bytes){++attempts;return calloc(n,bytes);}
#define GSC_RUNTIME_CALLOC function_alloc
#include "gsc_fixture.c"
#include "archive_trial.inc"
#define CHECK(x) do{if(!(x)){fprintf(stderr,"function archive line %d: %s\n",__LINE__,#x);exit(1);}}while(0)
static const char script[]=
 "main(){level endon(\"stop\");level.fn=::target;report(consume(pause(),level.fn,level));report([[level.fn]](1));report(level.answer);}"
 "pause(){wait .05;return 1;}consume(value,fn,scope){scope.answer=[[fn]](value);return scope.answer;}"
 "target(value){return value+6;}other(value){return value+90;}replace(){level.fn=::other;}";
static Task *setup(Trial *tr,int selected,int cookie){
 archive_trial_prepare_profile(tr,script,1,1);if(cookie)CHECK(gsc_runtime_select_game_array(tr->vm));if(selected)CHECK(stack_wait_queue_select(tr->vm));
 CHECK(gsc_start(tr->vm));Task*t=task_at(tr->vm,0);CHECK(t->status==TASK_SLEEP&&t->depth==2&&t->wake_ms==50);return t;
}
static StackValue *function_cell(StackValue *v,int count){StackValue*out=NULL;int levels=0;for(int n=0;n<count;n++){if(v[n].kind==V_FUNCTION){CHECK(!out);out=v+n;}if(v[n].kind==V_LEVEL)++levels;}CHECK(out&&levels==1);return out;}
static void entry(Trial *tr,const char *name){GscEntityScriptEntry e={0};GscEntityScriptRun run={0};e.entity=archive_trial_owner;strcpy(e.module,"probe");strcpy(e.function,name);archive_trial_require(tr,gsc_execute_entity_entry(tr->vm,&e,&run),name);}
static FunctionIdentity invalid(FunctionIdentity id,const GscRuntime *r,int which){switch(which){case 0:id.program^=1;break;case 1:id.runtime^=1;break;case 2:id.module=r->program->module_count;break;case 3:id.function=r->program->func_count;break;}return id;}
static void complete(Trial*tr){CHECK(tr->count==3);archive_trial_expect(tr,0,7);archive_trial_expect(tr,1,91);archive_trial_expect(tr,2,7);CHECK(!tr->vm->stack_wait_archives);archive_trial_finish(tr);}
static void natural(int mode,int cookie){
 Trial tr;Task*t=setup(&tr,mode==2,cookie);GscRuntime*r=tr.vm;StackWaitArchiveHandle h={0};StackValue *v;FunctionIdentity id;
 if(mode==2){CHECK(t->wait_archive&&!t->stack);v=function_cell(t->wait_archive->values,t->wait_archive->count);}else{CHECK(t->stack&&!t->wait_archive);v=function_cell(t->stack->values,t->stack->count);}
 id=v->u.function;CHECK(function_identity_valid(r,&id));Value expanded={0};CHECK(stack_value_read(&r->stack_strings,v,&expanded)&&function_value_valid(r,&expanded));
 if(mode==1){
  for(int n=0;n<4;n++){v->u.function=invalid(id,r,n);int before=attempts;CHECK(!function_identity_valid(r,&v->u.function)&&!stack_wait_archive_capture(r,t,&h)&&attempts==before&&!r->stack_wait_archives);v->u.function=id;}
  CHECK(stack_wait_archive_capture(r,t,&h));stack_task_free(t);v=function_cell(h.owner->values,h.owner->count);
  for(int n=0;n<4;n++){v->u.function=invalid(id,r,n);int before=attempts;CHECK(!stack_wait_archive_restore(r,h)&&attempts==before&&!t->stack&&r->stack_wait_archives==h.owner);v->u.function=id;}
 }
 entry(&tr,"replace");while(r->array_count<GSC_ARRAY_CONTAINER_CAPACITY/2+8){Value garbage;CHECK(array_new(r,1,&garbage));}CHECK(array_collect_safe_point(r));CHECK(!memcmp(&id,&v->u.function,sizeof(id)));
 if(mode==1)CHECK(stack_wait_archive_restore(r,h));archive_trial_frame(&tr,51);complete(&tr);
}
static void queue_invalid(int which){
 Trial tr;Task*t=setup(&tr,1,0);GscRuntime*r=tr.vm;StackWaitArchive*a=t->wait_archive;CHECK(a);StackValue*v=function_cell(a->values,a->count);FunctionIdentity id=v->u.function;
 entry(&tr,"replace");archive_trial_frame(&tr,50);uint64_t frame,insertion=t->r237_insertion;CHECK(gsc_r237_frame_begin(r,51,&frame));v->u.function=invalid(id,r,which);int before=attempts;
 CHECK(!gsc_r237_run_current_bucket(r,frame)&&attempts==before&&!tr.count&&!t->stack&&t->wait_archive==a&&t->r237_enqueued&&t->r237_insertion==insertion);
 v->u.function=id;r->error[0]=0;CHECK(gsc_r237_run_current_bucket(r,frame)&&gsc_r237_advance_exclusive(r,frame));complete(&tr);
}
static void cancelled_and_teardown(void){
 Trial tr;Task*t=setup(&tr,1,0);GscRuntime*r=tr.vm;CHECK(t->wait_archive&&t->retained_owner_refs==1);CHECK(gsc_notify(r,"stop"));CHECK(t->status==TASK_DEAD&&!t->wait_archive&&!r->stack_wait_archives&&!t->retained_owner_refs);archive_trial_finish(&tr);
 t=setup(&tr,1,1);CHECK(t->wait_archive);gsc_runtime_free(tr.vm);gsc_program_free(tr.program);
}
int main(void){for(int cookie=0;cookie<2;cookie++)for(int mode=0;mode<3;mode++)natural(mode,cookie);for(int n=0;n<4;n++)queue_invalid(n);cancelled_and_teardown();puts("PASS function_archive profiles=2 control_checkpoint_queue=6 results=7_91_7 full_identity=PASS capture_invalid=8 restore_invalid=8 queue_invalid=4 preallocation_refusal=PASS level_receiver=PASS GC_identity=PASS cancel_teardown=PASS");return 0;}
