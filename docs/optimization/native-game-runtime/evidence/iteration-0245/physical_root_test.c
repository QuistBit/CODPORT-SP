#include <stdlib.h>
static size_t refuse_size;
static void *root_alloc(size_t n,size_t bytes){if(refuse_size&&n==1&&bytes==refuse_size){refuse_size=0;return NULL;}return calloc(n,bytes);}
#define GSC_RUNTIME_CALLOC root_alloc
#include "gsc_fixture.c"
#include "archive_trial.inc"
#include "root_factory.inc"
#define CHECK(x) do{if(!(x)){fprintf(stderr,"physical root line %d: %s\n",__LINE__,#x);exit(1);}}while(0)
static GscRuntime *observed;static int map_live=1,pre_root,post_root,actor_services;
static int map_current(uint64_t id){if(observed&&r243_time_root_find(observed))++post_root;else ++pre_root;return id==77&&map_live;}
#define UNUSED_FAIL() do{++actor_services;CHECK(0);return 0;}while(0)
static int animation_validate(void*u,const GscEntityRef*e,uint64_t serial,int32_t now,char*why,size_t cap,int(*current)(void*),void*ctx){(void)u;(void)e;(void)serial;(void)now;(void)why;(void)cap;(void)current;(void)ctx;UNUSED_FAIL();}
static int turret(void*u,const GscTurretAnimationRequest*q,char*why,size_t cap,int(*current)(void*),void*ctx){(void)u;(void)q;(void)why;(void)cap;(void)current;(void)ctx;UNUSED_FAIL();}
static int animation(void*u,const GscActorAnimationRequest*q,char*why,size_t cap,int(*current)(void*),void*ctx){(void)u;(void)q;(void)why;(void)cap;(void)current;(void)ctx;UNUSED_FAIL();}
static int tracking(void*u,const GscEntityRef*e,const GscActorScriptStateCall*q,char*why,size_t cap){(void)u;(void)e;(void)q;(void)why;(void)cap;UNUSED_FAIL();}
static int prefix(void*u,const GscActorScriptedPrefixRequest*q,GscEntityExecutionCertificate*cert,int*value,char*why,size_t cap,int(*current)(void*),void*ctx){(void)u;(void)q;(void)cert;(void)value;(void)why;(void)cap;(void)current;(void)ctx;UNUSED_FAIL();}
static int start(void*u,const GscActorScriptedPrefixRequest*q,char*why,size_t cap,int(*current)(void*),void*ctx){(void)u;(void)q;(void)why;(void)cap;(void)current;(void)ctx;UNUSED_FAIL();}
static int resolve(void*u,const GscEntityRef*e,GscEntityExecutionCertificate*cert,char*why,size_t cap){(void)u;(void)e;(void)cert;(void)why;(void)cap;UNUSED_FAIL();}
static int init_return(void*u,const GscActorInitReturnRequest*q,char*why,size_t cap,int(*current)(void*),void*ctx){(void)u;(void)q;(void)why;(void)cap;(void)current;(void)ctx;UNUSED_FAIL();}
static int select_main(void*u,const GscActorControllerRequest*q,GscActorControllerSelection*out,char*why,size_t cap,int(*current)(void*),void*ctx){(void)u;(void)q;(void)out;(void)why;(void)cap;(void)current;(void)ctx;UNUSED_FAIL();}
static int step(void*u,const GscActorControllerRequest*q,const GscActorControllerAnimationServices*api,char*why,size_t cap,int(*current)(void*),void*ctx){(void)u;(void)q;(void)api;(void)why;(void)cap;(void)current;(void)ctx;UNUSED_FAIL();}
static int update(void*u,const GscActorControllerRequest*q,int*out,char*why,size_t cap,int(*current)(void*),void*ctx){(void)u;(void)q;(void)out;(void)why;(void)cap;(void)current;(void)ctx;UNUSED_FAIL();}
static GscAnimationCatalog *catalog(const char*name){char path[80],why[384];snprintf(path,sizeof(path),"%s.atr",name);FILE*f=fopen(path,"rb");CHECK(f&&!fseek(f,0,SEEK_END));long bytes=ftell(f);CHECK(bytes>0&&!fseek(f,0,SEEK_SET));void*raw=malloc((size_t)bytes);CHECK(raw&&fread(raw,1,(size_t)bytes,f)==(size_t)bytes&&!fclose(f));GscAnimationCatalog*c=gsc_animation_catalog_parse(name,raw,(size_t)bytes,why,sizeof(why));if(!c)fprintf(stderr,"catalog: %s\n",why);CHECK(c);free(raw);return c;}
static const GscMapExecutionCertificate map={77,map_current};
static void prepare(Trial*t,int selected){
 memset(t,0,sizeof(*t));map_live=1;observed=NULL;t->program=gsc_program_create_with_dynamic_randomfloat();CHECK(t->program);
#define P(x) archive_trial_require(t,(x),#x)
 P(gsc_program_select_anim_data(t->program));P(gsc_program_select_r232_turret_animations(t->program));P(gsc_program_select_r232_function_admission(t->program));P(gsc_program_select_r232_actor_animations(t->program));
 P(gsc_program_select_r243_script_state(t->program));P(gsc_program_select_r243_scripted_prefix(t->program));P(gsc_program_select_r243_scripted_start(t->program));P(gsc_program_select_r237_frame_buckets(t->program));P(gsc_program_select_r243_thread_start(t->program));P(gsc_program_select_endon(t->program));P(gsc_program_select_r238_array_value_cow(t->program));
 char source[1800];snprintf(source,sizeof(source),"main(){level endon(\"stop\");level.fn=::target;report(use(pause(),level.fn,level));report(9+pause());}seed(){level.seed=31;}pause(){wait .05;return 1;}target(v){return v+6;}use(v,fn,scope){scope.result=[[fn]](v);return scope.result;}%s",archive_trial_sink);
 P(gsc_module_compile(t->program,"probe",source,t->why,sizeof(t->why)));
 /* Authored meaningful diagnostic dependency, not original scripted::init. */
 P(gsc_module_compile(t->program,"animscripts/scripted","init(a,b,c,d,e,f){return a+b+c+d+e+f;}",t->why,sizeof(t->why)));
 P(gsc_program_link_with_dynamic_randomfloat(t->program,"probe",t->why,sizeof(t->why)));t->vm=root_factory(t);P(t->vm!=NULL);observed=t->vm;
 P(gsc_runtime_select_sparse_numeric_arrays(t->vm));P(gsc_runtime_select_r238_array_value_cow(t->vm));P(gsc_runtime_select_endon(t->vm));P(gsc_runtime_select_r237_frame_buckets(t->vm));P(gsc_runtime_select_r243_thread_start(t->vm));P(gsc_runtime_select_anim_data(t->vm,&map));
 GscAnimationCatalog *human=catalog("generic_human"),*mg=catalog("mg42");GscTurretAnimationSelection trees={{human,mg},map,{NULL,animation_validate,turret}};
 P(gsc_runtime_select_r232_turret_animations(t->vm,&trees));gsc_animation_catalog_free(human);gsc_animation_catalog_free(mg);
 GscActorAnimationHost ah={NULL,animation_validate,animation};GscActorScriptStateHost sh={NULL,tracking,NULL};GscActorScriptedPrefixHost ph={NULL,prefix};GscActorScriptedStartHost st={NULL,start};GscThreadEntityAuthorityHost th={NULL,resolve};GscActorScriptedControllerHost ch={NULL,init_return,select_main,step,update};
 P(gsc_runtime_select_r232_actor_animations(t->vm,&ah));P(gsc_runtime_select_r243_script_state(t->vm,&sh));P(gsc_runtime_select_r243_scripted_prefix(t->vm,&ph));P(gsc_runtime_select_r243_scripted_start(t->vm,&st));P(gsc_runtime_select_r243_thread_entities(t->vm,&th));P(gsc_runtime_select_r243_scripted_controller(t->vm,&ch));P(gsc_runtime_select_stack_vm(t->vm,t->why,sizeof(t->why)));if(selected)P(stack_wait_queue_select(t->vm));
 CHECK(!r243_time_root_find(t->vm)&&r243_time_root_required(t->vm)&&!r237_owner_current(t->vm,0));
#undef P
}
static int bootstrap(Trial*t){GscEntityHookBootstrapEntry entry={0};GscEntityHookBootstrapResult result={0};entry.kind=GSC_HOOK_ROOT_GLOBAL;entry.map_certificate=map;strcpy(entry.module,"probe");strcpy(entry.function,"seed");int ok=gsc_start_entity_hooks(t->vm,&entry,1,NULL,&result,t->why,sizeof(t->why));if(ok)CHECK(result.attempted==1&&result.runs[0].status==GSC_ENTITY_ENTRY_RETURNED);return ok;}
static uint64_t natural(int selected,int teardown){Trial t;prepare(&t,selected);CHECK(bootstrap(&t));GscRuntime*r=t.vm;R243TimeRoot*root=r243_time_root_find(r);CHECK(root&&root==r->r243_time_root&&root->runtime==r&&root->program==t.program&&root->incarnation&&r237_owner_current(r,root->incarnation));uint64_t incarnation=root->incarnation;
 CHECK(gsc_start_configured_main_after_bootstrap(r,&map));Task*task=NULL;for(int n=0;n<r->task_count;n++)if(task_at(r,n)->status==TASK_SLEEP)task=task_at(r,n);CHECK(task&&task->r243_time_root_incarnation==incarnation&&task->wake_ms==50&&task->r237_insertion);
 CHECK(selected?(task->wait_archive&&!task->stack&&task->wait_archive->time_root==incarnation):(!task->wait_archive&&task->stack));
 if(teardown){if(teardown==2){CHECK(gsc_notify(r,"stop"));CHECK(task->status==TASK_DEAD&&!task->wait_archive&&!r->stack_wait_archives&&!task->retained_owner_refs&&r237_owner_current(r,incarnation));}gsc_runtime_free(r);CHECK(!r243_time_root_find(r));gsc_program_free(t.program);observed=NULL;return incarnation;}
 while(r->array_count<GSC_ARRAY_CONTAINER_CAPACITY/2+8){Value garbage;CHECK(array_new(r,1,&garbage));}CHECK(array_collect_safe_point(r));archive_trial_frame(&t,50);CHECK(!t.count);if(selected){StackWaitArchive *a=task->wait_archive;uint64_t insertion=task->r237_insertion,generation;CHECK(a&&gsc_r237_frame_begin(r,51,&generation));a->time_root^=1;CHECK(!gsc_r237_run_current_bucket(r,generation)&&!t.count&&!task->stack&&task->wait_archive==a&&task->r237_enqueued&&task->r237_insertion==insertion&&r237_owner_current(r,incarnation));a->time_root=incarnation;r->error[0]=0;CHECK(gsc_r237_run_current_bucket(r,generation)&&gsc_r237_advance_exclusive(r,generation));}else archive_trial_frame(&t,51);CHECK(t.count==1);archive_trial_expect(&t,0,7);CHECK(task->wake_ms==100&&task->r243_time_root_incarnation==incarnation);archive_trial_frame(&t,101);CHECK(t.count==2);archive_trial_expect(&t,1,10);CHECK(!r->stack_wait_archives);archive_trial_finish(&t);CHECK(!r243_time_root_find(r));observed=NULL;return incarnation;}
static void refused_birth(void){Trial t;prepare(&t,1);refuse_size=sizeof(R243TimeRoot);CHECK(!bootstrap(&t)&&!refuse_size&&!t.vm->started&&!t.vm->task_count&&!r243_time_root_find(t.vm)&&r243_time_root_required(t.vm)&&!r237_owner_current(t.vm,0));gsc_runtime_free(t.vm);gsc_program_free(t.program);observed=NULL;}
int main(void){uint64_t a=natural(0,0),b=natural(1,0),c=natural(1,1),d=natural(1,2);CHECK(a&&b>a&&c>b&&d>c);refused_birth();CHECK(!actor_services&&pre_root&&post_root&&!r243_time_root_registry);puts("PASS physical_root public_factories=5 actual_hook_birth=4 control_candidate=2 nested_results=7_10 nonzero_queue_archive=PASS GC=PASS monotonic_incarnations=PASS queued_teardown=PASS birth_OOM_no_legacy=PASS actual_root_endon=PASS stale_root_stamp=refused_before_dequeue actor_services=0 Session_controller_execution=PENDING");return 0;}
