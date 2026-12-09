#include <stdlib.h>
static void before_refusal(void);static void maybe_reenter(void);
static int scenario,archive_failures,fault_observed,reentry_fired;static void before_child_capture(void);static size_t observe_size,refuse_size;
static void *root_alloc(size_t n,size_t bytes){if(observe_size&&n==1&&bytes==observe_size){observe_size=0;before_child_capture();}if(refuse_size&&n==1&&bytes==refuse_size){before_refusal();refuse_size=0;++archive_failures;return NULL;}return calloc(n,bytes);}
#define GSC_RUNTIME_CALLOC root_alloc
#include "gsc_fixture.c"
#include "archive_trial.inc"
#include "gsc_session.h"
extern GscSession*session_factory(const GscSessionHost*,const GscEntityHost*,const GscEntityAccessHost*,const GscEntityControlHost*,const GscSessionConsoleHost*,char*,size_t);
extern GscRuntime*session_vm(GscSession*);
extern const char*session_root_name(unsigned);
#define CHECK(x) do{if(!(x)){fprintf(stderr,"physical root line %d: %s\n",__LINE__,#x);exit(1);}}while(0)
static GscRuntime *observed;static int map_live=1,pre_root,post_root,actor_services;
static int map_current(uint64_t id){if(observed&&r243_time_root_find(observed))++post_root;else ++pre_root;maybe_reenter();return id==77&&map_live;}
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
static unsigned role_steps;
static int step(void*u,const GscActorControllerRequest*q,const GscActorControllerAnimationServices*api,char*why,size_t cap,int(*current)(void*),void*ctx){(void)u;(void)why;(void)cap;CHECK(q->locomotion_source==1&&current(ctx)&&api&&api->current(api->context));CHECK(api->run_current(api->context));++role_steps;return current(ctx)&&api->current(api->context);}
static int update(void*u,const GscActorControllerRequest*q,int*out,char*why,size_t cap,int(*current)(void*),void*ctx){(void)u;(void)q;(void)out;(void)why;(void)cap;(void)current;(void)ctx;UNUSED_FAIL();}
static GscAnimationCatalog *catalog(const char*name){char path[80],why[384];snprintf(path,sizeof(path),"%s.atr",name);FILE*f=fopen(path,"rb");CHECK(f&&!fseek(f,0,SEEK_END));long bytes=ftell(f);CHECK(bytes>0&&!fseek(f,0,SEEK_SET));void*raw=malloc((size_t)bytes);CHECK(raw&&fread(raw,1,(size_t)bytes,f)==(size_t)bytes&&!fclose(f));GscAnimationCatalog*c=gsc_animation_catalog_parse(name,raw,(size_t)bytes,why,sizeof(why));if(!c)fprintf(stderr,"catalog: %s\n",why);CHECK(c);free(raw);return c;}
static const GscMapExecutionCertificate map={77,map_current};

static GscSession *active;static uint64_t active_id;static GscEntityExecutionCertificate actor;static unsigned committed,prepared,reads,releases,selects,cleanup0,cleanup1;static uint64_t selection;static int selected_profile,expect_separate,observed_refs;
static int actor_current(const GscEntityRef*e,uint64_t serial){return map_live&&committed&&serial==9&&archive_trial_validate(NULL,e);}
static int roots_current(void*u,uint64_t epoch,uint64_t receipt){(void)u;return epoch==1&&receipt==77&&map_live;}
static int commit(void*u,const GscEntityScriptEntry*e,char*why,size_t cap){(void)u;(void)why;(void)cap;CHECK(archive_trial_validate(NULL,&e->entity)&&!strcmp(e->module,"actors/probe")&&!strcmp(e->function,"main")&&!committed);committed=1;return 1;}
static int prepare_actor(void*u,const GscEntityScriptEntry*e,GscEntityExecutionCertificate*out,char*why,size_t cap){(void)u;(void)why;(void)cap;CHECK(committed&&archive_trial_validate(NULL,&e->entity));actor.owner=e->entity;actor.serial=9;actor.current=actor_current;*out=actor;++prepared;return 1;}
static int bootstrap_run(void*u,const GscActorBootstrapServices*api,char*why,size_t cap){(void)u;CHECK(api&&api->current(api->context));GscEntityHookBootstrapEntry root={0};GscEntityHookBootstrapResult result={0};root.kind=GSC_HOOK_ROOT_GLOBAL;root.map_certificate=map;strcpy(root.module,"maps/session_probe");strcpy(root.function,"seed");if(!api->start_entity_hooks(api->context,&root,1,NULL,&result,why,cap))return 0;CHECK(result.attempted==1&&result.runs[0].status==GSC_ENTITY_ENTRY_RETURNED);GscPreparedEntityEntry entry={0};entry.entry.entity=archive_trial_owner;strcpy(entry.entry.module,"actors/probe");strcpy(entry.entry.function,"main");GscPreparedEntityEntryHost native={NULL,commit,prepare_actor};GscPreparedEntityEntryRun run={0};CHECK(api->execute_prepared_entity_entry(api->context,&entry,&native,&run,why,cap)&&run.stage==GSC_PREPARED_ENTRY_ENTERED&&run.entry.status==GSC_ENTITY_ENTRY_RETURNED);return api->current(api->context);}
static int player(void*u,const GscPlayerNativeRequest*q,GscPlayerNativeResult*out,char*why,size_t cap,int(*current)(void*),void*ctx){(void)u;(void)q;(void)out;(void)why;(void)cap;(void)current;(void)ctx;UNUSED_FAIL();}
static int setmodel(void*u,const GscEntityRef*e,const char*m,char*why,size_t cap){(void)u;(void)e;(void)m;(void)why;(void)cap;UNUSED_FAIL();}
static int getvec(void*u,const GscEntityRef*e,float out[3],char*why,size_t cap){(void)u;(void)e;(void)out;(void)why;(void)cap;UNUSED_FAIL();}
static int setvec(void*u,const GscEntityRef*e,const float in[3],char*why,size_t cap){(void)u;(void)e;(void)in;(void)why;(void)cap;UNUSED_FAIL();}
static int classify(void*u,const GscEntityRef*e,const char*n,char*why,size_t cap){(void)u;(void)e;(void)n;(void)why;(void)cap;return 0;}
static int field_read(void*u,const GscEntityRef*e,const char*n,GscStringCastValue*out,char*why,size_t cap){(void)u;(void)e;(void)n;(void)out;(void)why;(void)cap;UNUSED_FAIL();}
static int field_write(void*u,const GscEntityRef*e,const char*n,const GscStringCastValue*in,char*why,size_t cap){(void)u;(void)e;(void)n;(void)in;(void)why;(void)cap;UNUSED_FAIL();}
static int method(void*u,const GscEntityRef*e,uint32_t m,const GscStringCastValue*args,int argc,char*why,size_t cap){(void)u;(void)e;(void)m;(void)args;(void)argc;(void)why;(void)cap;UNUSED_FAIL();}
static int team_valid(void*u,const GscEntityRef*e,char*why,size_t cap){(void)u;(void)e;(void)why;(void)cap;UNUSED_FAIL();}
static int team_set(void*u,const GscEntityRef*e,const char*n,char*why,size_t cap){(void)u;(void)e;(void)n;(void)why;(void)cap;UNUSED_FAIL();}
static int attachment(void*u,const GscAttachmentQueryRequest*q,GscAttachmentQueryResult*out,char*why,size_t cap,int(*current)(void*),void*ctx){(void)u;(void)q;(void)out;(void)why;(void)cap;(void)current;(void)ctx;UNUSED_FAIL();}
static const char dead_parent_source[]="main(){self endon(\"parent_stop\");report(100+(self thread immediate()));v=self thread child(7);report(999);}immediate(){return 3;}child(x){report(x);self notify(\"parent_stop\");report(x+inner());wait .10;}inner(){wait .05;return 1;}report(v){ent=getent(\"probe\",\"targetname\");ent setorigin((v,0,0));}";
static const char actor_source[]="main(){self endon(\"killanimscript\");report(100+(self thread immediate()));v=self thread child(7);if(isdefined(v))report(901);else report(20);self thread child(9);report(21);wait .10;}immediate(){return 3;}child(x){self endon(\"killanimscript\");report(x);report(x+inner());wait .10;}inner(){wait .05;return 1;}report(v){ent=getent(\"probe\",\"targetname\");ent setorigin((v,0,0));}";
static int read_source(void*u,const char*path,GscSessionSource*out,char*why,size_t cap){(void)u;const char*text=NULL;static char registration[64][120];
 if(!strcmp(path,"maps/session_probe.gsc"))text="main(){level waittill(\"hold\");}seed(){level.seed=31;}";
 else if(!strcmp(path,"actors/probe.gsc"))text="main(){level.constructed=level.seed+1;}";
 else if(!strcmp(path,"animscripts/init.gsc"))text="main(){level.seed=31;}";
 else if(!strcmp(path,"animscripts/scripted.gsc"))text="init(a,b,c,d,e,f){return a+b+c+d+e+f;}main(){level.scriptMarker=1;}";
 else if(!strcmp(path,"animscripts/stop.gsc")||!strcmp(path,"animscripts/run.gsc"))text=scenario==4?dead_parent_source:actor_source;
 else for(unsigned n=0;n<64&&session_root_name(n);n++){char name[160];snprintf(name,sizeof(name),"animscripts/%s.gsc",session_root_name(n));if(!strcmp(path,name)){snprintf(registration[n],sizeof(registration[n]),"main(){level.diagnostic_registry_%u=%u;}",n,n+1);text=registration[n];break;}}
 if(!text){snprintf(why,cap,"unexpected diagnostic module %s",path);return 0;}out->data=text;out->size=strlen(text);out->token=NULL;++reads;return 1;}
static void release_source(void*u,const GscSessionSource*in){(void)u;CHECK(in&&in->data);++releases;}
static int console_gate(void*u,uint64_t id,int now,int kind,int phase,int*out,char*why,size_t cap){(void)u;(void)id;(void)now;(void)kind;(void)phase;(void)out;(void)why;(void)cap;UNUSED_FAIL();}
static int console_emit(void*u,uint64_t id,int now,const GscConsoleEvent*event,char*why,size_t cap){(void)u;(void)id;(void)now;(void)event;(void)why;(void)cap;UNUSED_FAIL();}
static int fog_session(void*u,uint64_t id,int now,const GscFogEvent*q){(void)u;(void)id;(void)now;(void)q;UNUSED_FAIL();}
static unsigned char*raw(const char*name,size_t*bytes){FILE*f=fopen(name,"rb");CHECK(f&&!fseek(f,0,SEEK_END));long n=ftell(f);CHECK(n>0&&!fseek(f,0,SEEK_SET));unsigned char*p=malloc((size_t)n);CHECK(p&&fread(p,1,(size_t)n,f)==(size_t)n&&!fclose(f));*bytes=(size_t)n;return p;}
static R243ControllerMainOwner*main_owner(GscRuntime*r){for(int n=0;n<32;n++)if(r->r243_controller_main[n].used)return r->r243_controller_main+n;return NULL;}
static Task*parent_task,*children[2];static StackTask*parent_stack;static uint64_t parent_serial,child_serials[2];static Value*borrowed_result;static unsigned births,observed_releases;static int select_queue;
static unsigned dead_parent_capture,dead_child_seen,dead_parent_stack_present;
static void maybe_reenter(void){if(scenario==4&&dead_parent_capture&&observed&&r243_time_root_find(observed)&&parent_task&&parent_task->status==TASK_DEAD&&children[0]->wait_archive)++dead_child_seen;}
static void before_child_capture(void){Task*t=children[0];CHECK(scenario==4&&births==1&&t&&parent_task->status==TASK_DEAD&&parent_task->host_entry_pins==1&&observed->executing_task==parent_task&&t->status==TASK_SLEEP&&!t->host_entry_pins&&!t->initial_thread_result&&borrowed_result&&borrowed_result->kind==V_UNDEFINED&&t->stack&&t->stack->count==1&&!t->wait_archive&&!t->retained_archive_refs&&t->wake_ms==100&&!observed->r243_thread_start_depth);dead_parent_stack_present=parent_task->stack!=NULL;++dead_parent_capture;}

static void child_released(unsigned n){Task*t=children[n];CHECK(t&&task_member(observed,t)&&t->serial==child_serials[n]&&t->status==TASK_SLEEP&&t->depth==2&&!t->host_entry_pins&&!t->initial_thread_result&&!t->results&&t->retained_owner_refs==0&&t->wake_ms==100&&t->r237_enqueued&&t->r243_time_root_incarnation==r237_owner_stamp(observed));
#ifdef TEST_CHILD_ARCHIVE
 CHECK(select_queue?(t->wait_archive&&!t->stack&&t->retained_archive_refs==1):(!t->wait_archive&&t->stack&&!t->retained_archive_refs));
#else
 CHECK(!t->wait_archive&&t->stack&&!t->retained_archive_refs);
#endif
 ++observed_releases;}
static int thread_record(void*u,const GscEntityRef*e,const float in[3],char*why,size_t cap){
 int tag=(int)in[0];Task*t=observed->executing_task;CHECK(t&&t->status==TASK_READY);
 if(tag==103){CHECK(!parent_task);parent_task=t;parent_serial=t->serial;parent_stack=t->stack;CHECK(parent_stack&&t->host_entry_pins==1&&!observed->r243_thread_start_depth);}
 if(tag==7||tag==9){unsigned n=tag==7?0:1;CHECK(parent_task&&t!=parent_task&&births==n&&parent_task->serial==parent_serial&&parent_task->stack==parent_stack&&parent_task->host_entry_pins==2&&t->host_entry_pins==1&&observed->r243_thread_start_depth==1&&observed->entity_entry_depth==1);CHECK((t->initial_thread_result!=NULL)==(tag==7));children[n]=t;child_serials[n]=t->serial;if(tag==7)borrowed_result=t->initial_thread_result;++births;}
 if(tag==20||tag==21){CHECK(t==parent_task&&t->serial==parent_serial&&t->stack==parent_stack&&t->host_entry_pins==1&&!observed->r243_thread_start_depth);child_released(tag==20?0:1);if(scenario==3&&tag==20){char error[384];CHECK(children[0]->wait_archive&&!reentry_fired);++reentry_fired;CHECK(!gsc_session_initial_stop_main(active,active_id,&actor,error,sizeof(error)));}}
 return archive_trial_record(u,e,in,why,cap);
}
static void before_refusal(void){Task*t=children[0];CHECK(scenario==2&&births==1&&t&&observed->executing_task==parent_task&&parent_task->serial==parent_serial&&parent_task->stack==parent_stack&&parent_task->host_entry_pins==1&&t->host_entry_pins==0&&!t->initial_thread_result&&borrowed_result&&borrowed_result->kind==V_UNDEFINED&&t->stack&&t->stack->count==1&&!t->wait_archive&&!t->retained_archive_refs&&!t->retained_owner_refs&&t->wake_ms==100&&t->r237_enqueued&&!observed->r243_thread_start_depth&&observed->entity_entry_depth==1&&observed->advancing&&observed->execution_budget);++fault_observed;}
static int select_cleanup(void*u,const GscActorControllerRequest*q,GscActorControllerSelection*out,char*why,size_t cap,int(*current)(void*),void*ctx,const GscMainReplacementService*service){(void)u;CHECK(current(ctx)&&q->locomotion_source==1&&q->now_ms>=1050&&actor_current(&q->entity,q->actor_serial));++selects;memset(out,0,sizeof(*out));out->certificate=actor;out->source_changed=1;
 if(service){R243ControllerMainOwner*o=main_owner(observed);CHECK(o&&o->selection==selection&&o->task->status==TASK_SLEEP);observed_refs=(int)o->task->retained_owner_refs;++cleanup0;if(!service->run(service->context,0,selection,current,ctx)){snprintf(why,cap,"phase0 refused refs=%d",observed_refs);return 0;}CHECK(service->run(service->context,1,selection,current,ctx));++cleanup1;}
 out->selection_serial=++selection;return current(ctx);}
static void frame(Trial*t,int host){uint64_t gen;CHECK(gsc_session_r237_frame_begin(active,active_id,host,&gen,t->why,sizeof(t->why))&&gsc_session_r237_run_current_bucket(active,active_id,gen,t->why,sizeof(t->why))&&gsc_session_r237_advance_exclusive(active,active_id,gen,t->why,sizeof(t->why)));}
static void run(int selected){dead_parent_capture=dead_child_seen=dead_parent_stack_present=0;observe_size=0;parent_task=NULL;parent_stack=NULL;borrowed_result=NULL;memset(children,0,sizeof(children));births=observed_releases=0;select_queue=selected;archive_failures=fault_observed=reentry_fired=0;refuse_size=0;Trial t={0};selected_profile=selected;map_live=1;committed=prepared=reads=releases=selects=cleanup0=cleanup1=role_steps=0;selection=0;observed_refs=0;observed=NULL;actor_services=0;
 GscSessionHost host={1,NULL,read_source,release_source,fog_session};GscEntityHost entities={&t,archive_trial_lookup,archive_trial_record,archive_trial_validate};GscEntityAccessHost access={NULL,setmodel,getvec,getvec,setvec};GscEntityControlHost controls={0};controls.user=&t;controls.setorigin=thread_record;GscSessionConsoleHost console={NULL,console_gate,console_emit,console_emit};active=session_factory(&host,&entities,&access,&controls,&console,t.why,sizeof(t.why));CHECK(active);
#define S(x) do{if(!(x)){fprintf(stderr,"Session setup %s: %s\n",#x,t.why);exit(1);}}while(0)
 GscPlayerNativeHost player_host={NULL,player};S(gsc_session_select_r198_execution(active,&player_host,t.why,sizeof(t.why)));
 GscSessionActorBootstrapHost boot={0};boot.module_count=1;strcpy(boot.module_roots[0],"actors/probe");boot.placed_count=1;boot.placed[0]=archive_trial_owner;boot.map_certificate=map;boot.access=access;boot.fields=(GscEntityFieldHost){NULL,classify,field_read,field_write};boot.methods=(GscEntityMethodHost){NULL,method};boot.attachments=(GscAttachmentQueryHost){NULL,attachment};boot.spawner_team=(GscSpawnerTeamMethodHost){NULL,team_valid,team_set};boot.run=bootstrap_run;S(gsc_session_select_r203_actor_bootstrap(active,&boot,t.why,sizeof(t.why)));
 GscSessionScriptRootsPlan roots={1,77,NULL,roots_current,"session_probe"};S(gsc_session_select_script_roots(active,&roots,t.why,sizeof(t.why)));
 GscSessionTurretAnimationSelection trees={0};trees.map_certificate=map;trees.host=(GscTurretAnimationHost){NULL,animation_validate,turret};unsigned char*h=raw("generic_human.atr",&trees.catalogs[0].atr_size),*m=raw("mg42.atr",&trees.catalogs[1].atr_size);trees.catalogs[0].atr_bytes=h;trees.catalogs[1].atr_bytes=m;S(gsc_session_select_r232_turret_animations(active,&trees,t.why,sizeof(t.why)));free(h);free(m);
 GscActorAnimationHost ah={NULL,animation_validate,animation};GscActorScriptStateHost sh={NULL,tracking,field_read};GscActorScriptedPrefixHost ph={NULL,prefix};GscActorScriptedStartHost st={NULL,start};GscThreadEntityAuthorityHost th={NULL,resolve};GscActorScriptedControllerHost ch={NULL,init_return,select_main,step,update};
 S(gsc_session_select_r232_function_admission(active,t.why,sizeof(t.why)));S(gsc_session_select_r232_actor_animations(active,&ah,t.why,sizeof(t.why)));S(gsc_session_select_r237_frame_buckets(active,t.why,sizeof(t.why)));S(gsc_session_select_r243_thread_start(active,t.why,sizeof(t.why)));S(gsc_session_select_r243_thread_entities(active,&th,t.why,sizeof(t.why)));S(gsc_session_select_r243_script_state(active,&sh,t.why,sizeof(t.why)));S(gsc_session_select_r243_scripted_init_dependency(active,t.why,sizeof(t.why)));S(gsc_session_select_r243_scripted_prefix(active,&ph,t.why,sizeof(t.why)));S(gsc_session_select_r243_scripted_start(active,&st,t.why,sizeof(t.why)));S(gsc_session_select_r243_controller_with_cleanup(active,&ch,select_cleanup,t.why,sizeof(t.why)));S(gsc_session_select_sparse_numeric_arrays(active,t.why,sizeof(t.why)));S(gsc_session_select_r238_array_value_cow(active,t.why,sizeof(t.why)));
 S(gsc_session_prepare_program(active,"maps/session_probe.gsc",1,&active_id,t.why,sizeof(t.why)));S(gsc_session_prepare_runtime(active,active_id,t.why,sizeof(t.why)));t.vm=observed=session_vm(active);CHECK(t.vm);S(gsc_session_select_stack_vm(active,active_id,t.why,sizeof(t.why)));if(selected)CHECK(stack_wait_queue_select(t.vm));S(gsc_session_start(active,active_id,1000,t.why,sizeof(t.why)));CHECK(committed==1&&prepared==1&&reads==releases&&r243_time_root_find(t.vm)&&!t.count);


 frame(&t,1050);if(scenario==2)refuse_size=sizeof(StackWaitArchive)+sizeof(StackValue);if(scenario==4)observe_size=sizeof(StackWaitArchive)+sizeof(StackValue);
 int ok=gsc_session_initial_stop_main(active,active_id,&actor,t.why,sizeof(t.why));
 if(scenario==2||scenario==3||scenario==4){CHECK(!ok&&!session_vm(active)&&!r243_time_root_find(t.vm));if(scenario==2)CHECK(archive_failures==1&&fault_observed==1&&births==1);else if(scenario==3)CHECK(reentry_fired==1&&observed_releases>=1);else CHECK(dead_parent_capture==1&&dead_child_seen>0&&births==1&&t.count==2&&!archive_failures);S(gsc_session_destroy(active,t.why,sizeof(t.why)));active=NULL;observed=NULL;printf("NESTED_CHILD scenario=%d terminal_drop=PASS dead_parent_stack=%u\n",scenario,dead_parent_stack_present);return;}
 if(!ok)fprintf(stderr,"nested thread: %s\n",t.why);CHECK(ok&&births==2&&observed_releases==2&&!selects&&!role_steps&&!actor_services&&t.count==5);int first[]={103,7,20,9,21};for(int n=0;n<5;n++)archive_trial_expect(&t,n,first[n]);
 R243ControllerMainOwner*o=main_owner(t.vm);CHECK(o&&o->task==parent_task&&o->task_serial==parent_serial&&o->task->wake_ms==150&&o->task->retained_owner_refs==1);
 if(scenario==1){int matched=-1;S(gsc_session_notify_entity(active,active_id,&actor.owner,"killanimscript",&matched,t.why,sizeof(t.why)));CHECK(matched==0&&!t.vm->stack_wait_archives&&parent_task->status==TASK_DEAD);for(unsigned n=0;n<2;n++)CHECK(children[n]->status==TASK_DEAD&&!children[n]->wait_archive&&!children[n]->retained_archive_refs&&!children[n]->retained_owner_refs);}
 else {frame(&t,1100);CHECK(t.count==5);frame(&t,1150);CHECK(t.count==7);archive_trial_expect(&t,5,10);archive_trial_expect(&t,6,8);for(unsigned n=0;n<2;n++)CHECK(children[n]->wake_ms==200&&(selected?(children[n]->wait_archive&&!children[n]->stack):(!children[n]->wait_archive&&children[n]->stack)));}
 GscRuntime*retired=t.vm;S(gsc_session_destroy(active,t.why,sizeof(t.why)));CHECK(!r243_time_root_find(retired));active=NULL;observed=NULL;printf("NESTED_CHILD selected=%d scenario=%d real_births=2 expr_statement=PASS parent_borrows=PASS release=PASS\n",selected,scenario);
#undef S
}
int main(void){run(0);run(1);
#ifdef TEST_CHILD_ARCHIVE
 for(scenario=1;scenario<=4;scenario++)run(1);
#endif
 CHECK(!r243_time_root_registry);printf("PASS session_nested_child normal_pair=2 extra_scenarios=%d results=103_7_20_9_21_10_8 actual_child_birth=1\n",scenario?4:0);return 0;}
