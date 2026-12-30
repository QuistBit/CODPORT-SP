#include <stdlib.h>
static void before_refusal(void);
static size_t refuse_size;static int scenario,first_archive_refused;
static void *root_alloc(size_t n,size_t bytes){if(refuse_size&&n==1&&bytes==refuse_size){before_refusal();refuse_size=0;++first_archive_refused;return NULL;}return calloc(n,bytes);}
#define GSC_RUNTIME_CALLOC root_alloc
#include "gsc_fixture.c"
#include "archive_trial.inc"
#include "gsc_session.h"
extern GscSession*session_factory(const GscSessionHost*,const GscEntityHost*,const GscEntityAccessHost*,const GscEntityControlHost*,const GscSessionConsoleHost*,char*,size_t);
extern GscRuntime*session_vm(GscSession*);
extern const char*session_root_name(unsigned);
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
static unsigned role_steps;static int entry_archives;
static int phase6_observe(const GscActorControllerAnimationServices*);
static int step(void*u,const GscActorControllerRequest*q,const GscActorControllerAnimationServices*api,char*why,size_t cap,int(*current)(void*),void*ctx){(void)u;(void)why;(void)cap;CHECK(q->locomotion_source==1&&current(ctx)&&api&&api->current(api->context));CHECK(phase6_observe(api));if(scenario==2){++role_steps;return 0;}CHECK(api->run_current(api->context));++role_steps;return current(ctx)&&api->current(api->context);}
static int update(void*u,const GscActorControllerRequest*q,int*out,char*why,size_t cap,int(*current)(void*),void*ctx){(void)u;(void)q;(void)out;(void)why;(void)cap;(void)current;(void)ctx;UNUSED_FAIL();}
static GscAnimationCatalog *catalog(const char*name){char path[80],why[384];snprintf(path,sizeof(path),"%s.atr",name);FILE*f=fopen(path,"rb");CHECK(f&&!fseek(f,0,SEEK_END));long bytes=ftell(f);CHECK(bytes>0&&!fseek(f,0,SEEK_SET));void*raw=malloc((size_t)bytes);CHECK(raw&&fread(raw,1,(size_t)bytes,f)==(size_t)bytes&&!fclose(f));GscAnimationCatalog*c=gsc_animation_catalog_parse(name,raw,(size_t)bytes,why,sizeof(why));if(!c)fprintf(stderr,"catalog: %s\n",why);CHECK(c);free(raw);return c;}
static const GscMapExecutionCertificate map={77,map_current};

static GscSession *active;static uint64_t active_id;static GscEntityExecutionCertificate actor;static unsigned committed,prepared,reads,releases,selects,cleanup0,cleanup1;static uint64_t selection;static int selected_profile,expect_separate,expect_initial,observed_refs;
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
static const char actor_source[]="main(){self endon(\"killanimscript\");report(7+waiter());wait .05;}waiter(){wait .05;return 1;}report(v){ent=getent(\"probe\",\"targetname\");ent setorigin((v,0,0));}";
static int read_source(void*u,const char*path,GscSessionSource*out,char*why,size_t cap){(void)u;const char*text=NULL;static char registration[64][120];
 if(!strcmp(path,"maps/session_probe.gsc"))text="main(){level waittill(\"hold\");}seed(){level.seed=31;}";
 else if(!strcmp(path,"actors/probe.gsc"))text="main(){level.constructed=level.seed+1;}";
 else if(!strcmp(path,"animscripts/init.gsc"))text="main(){level.seed=31;}";
 else if(!strcmp(path,"animscripts/scripted.gsc"))text="init(a,b,c,d,e,f){return a+b+c+d+e+f;}main(){level.scriptMarker=1;}";
 else if(!strcmp(path,"animscripts/stop.gsc")||!strcmp(path,"animscripts/run.gsc"))text=scenario==4?"main(){self endon(\"killanimscript\");report(7+waiter());wait .05;}waiter(){wait .025;return 1;}report(v){ent=getent(\"probe\",\"targetname\");ent setorigin((v,0,0));}":actor_source;
 else for(unsigned n=0;n<64&&session_root_name(n);n++){char name[160];snprintf(name,sizeof(name),"animscripts/%s.gsc",session_root_name(n));if(!strcmp(path,name)){snprintf(registration[n],sizeof(registration[n]),"main(){level.diagnostic_registry_%u=%u;}",n,n+1);text=registration[n];break;}}
 if(!text){snprintf(why,cap,"unexpected diagnostic module %s",path);return 0;}out->data=text;out->size=strlen(text);out->token=NULL;++reads;return 1;}
static void release_source(void*u,const GscSessionSource*in){(void)u;CHECK(in&&in->data);++releases;}
static int console_gate(void*u,uint64_t id,int now,int kind,int phase,int*out,char*why,size_t cap){(void)u;(void)id;(void)now;(void)kind;(void)phase;(void)out;(void)why;(void)cap;UNUSED_FAIL();}
static int console_emit(void*u,uint64_t id,int now,const GscConsoleEvent*event,char*why,size_t cap){(void)u;(void)id;(void)now;(void)event;(void)why;(void)cap;UNUSED_FAIL();}
static int fog_session(void*u,uint64_t id,int now,const GscFogEvent*q){(void)u;(void)id;(void)now;(void)q;UNUSED_FAIL();}
static unsigned char*raw(const char*name,size_t*bytes){FILE*f=fopen(name,"rb");CHECK(f&&!fseek(f,0,SEEK_END));long n=ftell(f);CHECK(n>0&&!fseek(f,0,SEEK_SET));unsigned char*p=malloc((size_t)n);CHECK(p&&fread(p,1,(size_t)n,f)==(size_t)n&&!fclose(f));*bytes=(size_t)n;return p;}
static R243ControllerMainOwner*main_owner(GscRuntime*r){for(int n=0;n<32;n++)if(r->r243_controller_main[n].used)return r->r243_controller_main+n;return NULL;}
static int fault_saw_live_stack;
static void before_refusal(void){
 CHECK(scenario==3&&observed);R243ControllerMainOwner*o=main_owner(observed);CHECK(o&&o->task&&o->task->status==TASK_SLEEP);Task*t=o->task;
 CHECK(t->stack&&t->stack->count==1&&!t->wait_archive&&!t->retained_archive_refs&&t->retained_owner_refs==1&&!t->host_entry_pins&&!t->initial_thread_result&&!t->results&&t->r237_enqueued&&t->wake_ms==50&&r237_bucket(observed)==0&&!observed->executing_task&&!observed->entity_entry_depth);++fault_saw_live_stack;
}
/* Observe only real Task/source/clock outputs; no VM/Session readiness writes. */
static int phase6_observe(const GscActorControllerAnimationServices*api){
 R243ControllerMainOwner*o=main_owner(observed);CHECK(o&&o->task&&o->task->status==TASK_SLEEP);
 Task*t=o->task;CHECK(!t->host_entry_pins&&!t->initial_thread_result&&!t->results&&!observed->entity_entry_depth&&!observed->executing_task&&!observed->r243_thread_start_depth&&observed->execution_budget==&observed->r237_frame_budget);
 CHECK(r237_bucket(observed)==observed->r243_previous_host_ms&&observed->r243_actor_script_scope&&o->task_serial==t->serial&&t->retained_owner_refs==1);
#ifdef TEST_INITIAL_ARCHIVE
 CHECK(selected_profile?(t->wait_archive&&!t->stack&&t->retained_archive_refs==1):(!t->wait_archive&&t->stack&&!t->retained_archive_refs));
 if(selected_profile){CHECK(t->wait_archive->count==1&&t->wait_archive->wake_ms==r237_bucket(observed)+(scenario==4?25:50));++entry_archives;}
#else
 CHECK(!t->wait_archive&&t->stack&&t->stack->count==1&&!t->retained_archive_refs);
#endif
 if(scenario==1){CHECK(api->notify(api->context,&actor.owner,"killanimscript","diagnostic"));CHECK(t->status==TASK_DEAD&&!t->wait_archive&&!t->retained_archive_refs&&t->retained_owner_refs==1);}
 if(scenario==2){GscLocomotionMainResult nested=gsc_session_owned_locomotion_main(active,active_id,actor,1);CHECK(!nested.ok);}
 return 1;
}
static int select_cleanup(void*u,const GscActorControllerRequest*q,GscActorControllerSelection*out,char*why,size_t cap,int(*current)(void*),void*ctx,const GscMainReplacementService*service){(void)u;CHECK(current(ctx)&&q->locomotion_source==1&&q->now_ms>=1050&&actor_current(&q->entity,q->actor_serial));++selects;if(scenario==3)refuse_size=sizeof(StackWaitArchive)+sizeof(StackValue);memset(out,0,sizeof(*out));out->certificate=actor;out->source_changed=1;
 if(service){R243ControllerMainOwner*o=main_owner(observed);CHECK(o&&o->selection==selection&&o->task->status==TASK_SLEEP);observed_refs=(int)o->task->retained_owner_refs;++cleanup0;if(!service->run(service->context,0,selection,current,ctx)){snprintf(why,cap,"phase0 refused refs=%d",observed_refs);return 0;}CHECK(service->run(service->context,1,selection,current,ctx));++cleanup1;}
 out->selection_serial=++selection;return current(ctx);}
static void frame(Trial*t,int host){uint64_t gen;CHECK(gsc_session_r237_frame_begin(active,active_id,host,&gen,t->why,sizeof(t->why))&&gsc_session_r237_run_current_bucket(active,active_id,gen,t->why,sizeof(t->why))&&gsc_session_r237_advance_exclusive(active,active_id,gen,t->why,sizeof(t->why)));}
static void run(int selected){entry_archives=0;first_archive_refused=0;fault_saw_live_stack=0;refuse_size=0;Trial t={0};selected_profile=selected;map_live=1;committed=prepared=reads=releases=selects=cleanup0=cleanup1=role_steps=0;selection=0;observed_refs=0;observed=NULL;actor_services=0;
 GscSessionHost host={1,NULL,read_source,release_source,fog_session};GscEntityHost entities={&t,archive_trial_lookup,archive_trial_record,archive_trial_validate};GscEntityAccessHost access={NULL,setmodel,getvec,getvec,setvec};GscEntityControlHost controls={0};controls.user=&t;controls.setorigin=archive_trial_record;GscSessionConsoleHost console={NULL,console_gate,console_emit,console_emit};active=session_factory(&host,&entities,&access,&controls,&console,t.why,sizeof(t.why));CHECK(active);
#define S(x) do{if(!(x)){fprintf(stderr,"Session setup %s: %s\n",#x,t.why);exit(1);}}while(0)
 GscPlayerNativeHost player_host={NULL,player};S(gsc_session_select_r198_execution(active,&player_host,t.why,sizeof(t.why)));
 GscSessionActorBootstrapHost boot={0};boot.module_count=1;strcpy(boot.module_roots[0],"actors/probe");boot.placed_count=1;boot.placed[0]=archive_trial_owner;boot.map_certificate=map;boot.access=access;boot.fields=(GscEntityFieldHost){NULL,classify,field_read,field_write};boot.methods=(GscEntityMethodHost){NULL,method};boot.attachments=(GscAttachmentQueryHost){NULL,attachment};boot.spawner_team=(GscSpawnerTeamMethodHost){NULL,team_valid,team_set};boot.run=bootstrap_run;S(gsc_session_select_r203_actor_bootstrap(active,&boot,t.why,sizeof(t.why)));
 GscSessionScriptRootsPlan roots={1,77,NULL,roots_current,"session_probe"};S(gsc_session_select_script_roots(active,&roots,t.why,sizeof(t.why)));
 GscSessionTurretAnimationSelection trees={0};trees.map_certificate=map;trees.host=(GscTurretAnimationHost){NULL,animation_validate,turret};unsigned char*h=raw("generic_human.atr",&trees.catalogs[0].atr_size),*m=raw("mg42.atr",&trees.catalogs[1].atr_size);trees.catalogs[0].atr_bytes=h;trees.catalogs[1].atr_bytes=m;S(gsc_session_select_r232_turret_animations(active,&trees,t.why,sizeof(t.why)));free(h);free(m);
 GscActorAnimationHost ah={NULL,animation_validate,animation};GscActorScriptStateHost sh={NULL,tracking,field_read};GscActorScriptedPrefixHost ph={NULL,prefix};GscActorScriptedStartHost st={NULL,start};GscThreadEntityAuthorityHost th={NULL,resolve};GscActorScriptedControllerHost ch={NULL,init_return,select_main,step,update};
 S(gsc_session_select_r232_function_admission(active,t.why,sizeof(t.why)));S(gsc_session_select_r232_actor_animations(active,&ah,t.why,sizeof(t.why)));S(gsc_session_select_r237_frame_buckets(active,t.why,sizeof(t.why)));S(gsc_session_select_r243_thread_start(active,t.why,sizeof(t.why)));S(gsc_session_select_r243_thread_entities(active,&th,t.why,sizeof(t.why)));S(gsc_session_select_r243_script_state(active,&sh,t.why,sizeof(t.why)));S(gsc_session_select_r243_scripted_init_dependency(active,t.why,sizeof(t.why)));S(gsc_session_select_r243_scripted_prefix(active,&ph,t.why,sizeof(t.why)));S(gsc_session_select_r243_scripted_start(active,&st,t.why,sizeof(t.why)));S(gsc_session_select_r243_controller_with_cleanup(active,&ch,select_cleanup,t.why,sizeof(t.why)));S(gsc_session_select_sparse_numeric_arrays(active,t.why,sizeof(t.why)));S(gsc_session_select_r238_array_value_cow(active,t.why,sizeof(t.why)));
 S(gsc_session_prepare_program(active,"maps/session_probe.gsc",1,&active_id,t.why,sizeof(t.why)));S(gsc_session_prepare_runtime(active,active_id,t.why,sizeof(t.why)));t.vm=observed=session_vm(active);CHECK(t.vm);S(gsc_session_select_stack_vm(active,active_id,t.why,sizeof(t.why)));if(selected)CHECK(stack_wait_queue_select(t.vm));S(gsc_session_start(active,active_id,1000,t.why,sizeof(t.why)));CHECK(committed==1&&prepared==1&&reads==releases&&r243_time_root_find(t.vm)&&!t.count);
 frame(&t,1050);GscLocomotionMainResult first=gsc_session_owned_locomotion_main(active,active_id,actor,1);if(scenario==2||scenario==3){CHECK(!first.ok);CHECK(!session_vm(active)&&!r243_time_root_find(t.vm));if(scenario==3)CHECK(first_archive_refused==1&&!role_steps&&fault_saw_live_stack==1);else CHECK(role_steps==1&&entry_archives==1);GscRuntime*retired=t.vm;S(gsc_session_destroy(active,t.why,sizeof(t.why)));CHECK(!r243_time_root_find(retired));active=NULL;observed=NULL;printf("INITIAL_BOUNDARY scenario=%d refused=PASS root_release=PASS\n",scenario);return;}
 if(!first.ok)fprintf(stderr,"first MAIN: %s\n",first.error);CHECK(first.ok&&selects==1&&role_steps==1);
 if(scenario==1||scenario==4){R243ControllerMainOwner*o=main_owner(t.vm);CHECK(o&&entry_archives==1);if(scenario==1)CHECK(!t.count&&o->task->status==TASK_DEAD&&!o->task->retained_archive_refs&&!t.vm->stack_wait_archives);else {CHECK(t.count==1&&o->task->wake_ms==75&&o->task->wait_archive&&r237_bucket(t.vm)==50);archive_trial_expect(&t,0,8);}GscRuntime*retired=t.vm;S(gsc_session_destroy(active,t.why,sizeof(t.why)));CHECK(!r243_time_root_find(retired));active=NULL;observed=NULL;printf("INITIAL_BOUNDARY scenario=%d natural_effect=PASS root_release=PASS\n",scenario);return;}
R243ControllerMainOwner*owner=main_owner(t.vm);CHECK(owner&&owner->task->retained_owner_refs==1&&owner->task->status==TASK_SLEEP);uint64_t old_serial=owner->task_serial,old_receipt=owner->receipt;
 CHECK(entry_archives==(selected&&expect_initial?1:0));frame(&t,1100);CHECK(t.count==1);archive_trial_expect(&t,0,8);owner=main_owner(t.vm);CHECK(owner&&owner->task_serial==old_serial&&owner->task->wake_ms==100);CHECK(selected?(owner->task->wait_archive&&!owner->task->stack):(!owner->task->wait_archive&&owner->task->stack));
#ifdef TEST_SEPARATE_ARCHIVE_REFS
 CHECK(owner->task->retained_archive_refs==(unsigned)selected);
#endif
 GscLocomotionMainResult replaced=gsc_session_owned_locomotion_main(active,active_id,actor,1);CHECK(cleanup0==1&&observed_refs==(selected&&!expect_separate?2:1));
 if(selected&&!expect_separate){CHECK(!replaced.ok&&!cleanup1);printf("SESSION_MAIN selected=1 replacement=REFUSED external_refs=2 queue_archive=1\n");}
 else {if(!replaced.ok)fprintf(stderr,"replacement MAIN: %s\n",replaced.error);CHECK(replaced.ok&&cleanup1==1&&role_steps==2);owner=main_owner(t.vm);CHECK(owner&&owner->task_serial!=old_serial&&owner->receipt>old_receipt&&owner->task->retained_owner_refs==1);frame(&t,1150);CHECK(t.count==2);archive_trial_expect(&t,1,8);printf("SESSION_MAIN selected=%d replacement=PASS external_refs=%u queue_archive=%d\n",selected,owner->task->retained_owner_refs,owner->task->wait_archive!=NULL);}
 GscRuntime*retired=t.vm;S(gsc_session_destroy(active,t.why,sizeof(t.why)));CHECK(!r243_time_root_find(retired)&&!actor_services);active=NULL;observed=NULL;
#undef S
}
int main(int argc,char**argv){CHECK(argc==2);expect_separate=!strcmp(argv[1],"--candidate");expect_separate=1;
#ifdef TEST_INITIAL_ARCHIVE
 expect_initial=1;
#endif
 run(0);run(1);
#ifdef TEST_INITIAL_ARCHIVE
 for(scenario=1;scenario<=4;scenario++)run(1);
#endif
 CHECK(!r243_time_root_registry);printf("PASS session_initial_archive mode=%s public_Session=2 bootstrap_actor=2 retained_MAIN=real phase6=real replacement=%s\n",expect_separate?"candidate":"baseline",expect_separate?"2_PASS":"control_PASS_selected_REFUSED");return 0;}
