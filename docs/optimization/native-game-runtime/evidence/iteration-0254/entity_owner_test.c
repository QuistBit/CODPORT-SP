#include <stdlib.h>
static void maybe_reenter(void);
static int scenario,selected_profile;static size_t archive_size;static unsigned archive_allocations,faults;static int fail_archive,fail_restore;static size_t restore_size;static void before_alloc_failure(int);
static void *root_alloc(size_t n,size_t bytes){if(archive_size&&n==1&&bytes==archive_size){++archive_allocations;if(fail_archive){fail_archive=0;before_alloc_failure(0);++faults;return NULL;}}if(fail_restore&&n==1&&bytes==restore_size){fail_restore=0;before_alloc_failure(1);++faults;return NULL;}return calloc(n,bytes);}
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

static GscSession *active;static uint64_t active_id;static GscEntityExecutionCertificate actor;static unsigned committed,prepared,reads,releases,selects,cleanup0,cleanup1;static uint64_t selection;static int observed_refs;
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
/* Authored diagnostic sources, never original game-script replacements. */
static const char actor_source[]="main(){self endon(\"killanimscript\");consume(waiter(),self);wait .10;}waiter(){checkpoint=getent(\"checkpoint\",\"targetname\");wait .05;return 7;}consume(v,e){e setorigin((v,0,0));}";
static const char map_source[]="main(){a=getent(\"foreign\",\"targetname\");consume(waiter(),a,a);wait .10;}seed(){level.seed=31;}waiter(){checkpoint=getent(\"checkpoint\",\"targetname\");wait .05;return 7;}consume(v,e,a){if(e==a)report(88);else report(998);if(isdefined(e)){e setorigin((v,0,0));}else{report(90);}fresh=getent(\"foreign\",\"targetname\");if(isdefined(fresh)){if(fresh!=e)report(89);fresh setorigin((91,0,0));}}report(v){ent=getent(\"probe\",\"targetname\");ent setorigin((v,0,0));}";
static GscEntityRef foreign_ref;static int foreign_live;static unsigned foreign_writes,old_foreign_checks,deletes;static Task*source_task;static uint64_t source_birth;static unsigned checkpoints;
static int entity_valid(void*u,const GscEntityRef*e){(void)u;if(e->slot==8){if(e->generation!=foreign_ref.generation||!foreign_live)++old_foreign_checks;return foreign_live&&state_ref_equal(e,&foreign_ref);}return archive_trial_validate(NULL,e);}
static int entity_lookup(void*u,const char*name,const char*key,GscEntityRef*out,int*found,char*why,size_t cap){if(!strcmp(name,"checkpoint")&&!strcmp(key,"targetname")){Task*t=observed->executing_task;GscEntityRef expected=scenario>=3?foreign_ref:actor.owner;CHECK(!source_task&&t&&t->status==TASK_READY&&t->depth==2&&t->stack&&t->stack->count>=1&&t->stack->values[0].kind==V_ENTITY&&state_ref_equal(&t->stack->values[0].u.entity,&expected));source_task=t;source_birth=t->serial;++checkpoints;*found=0;return 1;}if(!strcmp(name,"foreign")&&!strcmp(key,"targetname")){*found=foreign_live;if(*found)*out=foreign_ref;return 1;}return archive_trial_lookup(u,name,key,out,found,why,cap);}
static int entity_record(void*u,const GscEntityRef*e,const float in[3],char*why,size_t cap){Trial*t=u;CHECK(entity_valid(NULL,e)&&t->count<16);if(e->slot==8){CHECK(e->generation==foreign_ref.generation);++foreign_writes;}t->output[t->count++]=(int)in[0];return 1;}
static int legacy_delete(void*u,const GscEntityRef*e,int now,char*why,size_t cap,int(*current)(void*),void*ctx){(void)u;(void)e;(void)now;(void)why;(void)cap;(void)current;(void)ctx;UNUSED_FAIL();}
static int delete_host(void*u,const GscDeleteTransactionRequest*q,const GscDeleteTransactionServices*api,char*why,size_t cap){(void)u;printf("ENTITY_DELETE selected=%d request_ms=%d bucket_ms=%d owner_status=%d\n",selected_profile,q->now_ms,r237_bucket(observed),source_task?source_task->status:-1);CHECK(scenario==9&&source_task&&source_task->status==TASK_SLEEP&&observed->executing_task!=source_task&&q->now_ms==observed->now_ms&&state_ref_equal(&q->entity,&foreign_ref)&&entity_valid(NULL,&q->entity)&&api->current(api->context));if(selected_profile)CHECK(source_task->wait_archive&&source_task->wait_archive->held==2&&!source_task->stack);else CHECK(source_task->stack&&!source_task->wait_archive);CHECK(api->notify_death(api->context,why,cap)&&api->current(api->context));foreign_live=0;++deletes;return 1;}
static int read_source(void*u,const char*path,GscSessionSource*out,char*why,size_t cap){(void)u;const char*text=NULL;static char registration[64][120];
 if(!strcmp(path,"maps/session_probe.gsc")&&scenario==9){static char deletion[4096];snprintf(deletion,sizeof(deletion),"main(){thread remover();%s remover(){wait .025;ent=getent(\"foreign\",\"targetname\");ent delete();}",map_source+7);text=deletion;}else if(!strcmp(path,"maps/session_probe.gsc"))text=scenario>=3?map_source:"main(){level waittill(\"hold\");}seed(){level.seed=31;}";
 else if(!strcmp(path,"actors/probe.gsc"))text="main(){level.constructed=level.seed+1;}";
 else if(!strcmp(path,"animscripts/init.gsc"))text="main(){level.seed=31;}";
 else if(!strcmp(path,"animscripts/scripted.gsc"))text="init(a,b,c,d,e,f){return a+b+c+d+e+f;}main(){level.scriptMarker=1;}";
 else if(!strcmp(path,"animscripts/stop.gsc")||!strcmp(path,"animscripts/run.gsc"))text=actor_source;
 else for(unsigned n=0;n<64&&session_root_name(n);n++){char name[160];snprintf(name,sizeof(name),"animscripts/%s.gsc",session_root_name(n));if(!strcmp(path,name)){snprintf(registration[n],sizeof(registration[n]),"main(){level.diagnostic_registry_%u=%u;}",n,n+1);text=registration[n];break;}}
 if(!text){snprintf(why,cap,"unexpected diagnostic module %s",path);return 0;}out->data=text;out->size=strlen(text);out->token=NULL;++reads;return 1;}
static void release_source(void*u,const GscSessionSource*in){(void)u;CHECK(in&&in->data);++releases;}
static int console_gate(void*u,uint64_t id,int now,int kind,int phase,int*out,char*why,size_t cap){(void)u;(void)id;(void)now;(void)kind;(void)phase;(void)out;(void)why;(void)cap;UNUSED_FAIL();}
static int console_emit(void*u,uint64_t id,int now,const GscConsoleEvent*event,char*why,size_t cap){(void)u;(void)id;(void)now;(void)event;(void)why;(void)cap;UNUSED_FAIL();}
static int fog_session(void*u,uint64_t id,int now,const GscFogEvent*q){(void)u;(void)id;(void)now;(void)q;UNUSED_FAIL();}
static unsigned char*raw(const char*name,size_t*bytes){FILE*f=fopen(name,"rb");CHECK(f&&!fseek(f,0,SEEK_END));long n=ftell(f);CHECK(n>0&&!fseek(f,0,SEEK_SET));unsigned char*p=malloc((size_t)n);CHECK(p&&fread(p,1,(size_t)n,f)==(size_t)n&&!fclose(f));*bytes=(size_t)n;return p;}
static R243ControllerMainOwner*main_owner(GscRuntime*r){for(int n=0;n<32;n++)if(r->r243_controller_main[n].used)return r->r243_controller_main+n;return NULL;}
static void maybe_reenter(void){}
static int select_cleanup(void*u,const GscActorControllerRequest*q,GscActorControllerSelection*out,char*why,size_t cap,int(*current)(void*),void*ctx,const GscMainReplacementService*service){(void)u;CHECK(current(ctx)&&q->locomotion_source==1&&q->now_ms>=1050&&actor_current(&q->entity,q->actor_serial));++selects;memset(out,0,sizeof(*out));out->certificate=actor;out->source_changed=1;
 if(service){R243ControllerMainOwner*o=main_owner(observed);CHECK(o&&o->selection==selection&&o->task->status==TASK_SLEEP);observed_refs=(int)o->task->retained_owner_refs;++cleanup0;if(!service->run(service->context,0,selection,current,ctx)){snprintf(why,cap,"phase0 refused refs=%d",observed_refs);return 0;}CHECK(service->run(service->context,1,selection,current,ctx));++cleanup1;}
 out->selection_serial=++selection;return current(ctx);}
static void frame(Trial*t,int host){uint64_t gen;CHECK(gsc_session_r237_frame_begin(active,active_id,host,&gen,t->why,sizeof(t->why))&&gsc_session_r237_run_current_bucket(active,active_id,gen,t->why,sizeof(t->why))&&gsc_session_r237_advance_exclusive(active,active_id,gen,t->why,sizeof(t->why)));}
static void before_alloc_failure(int restoring){
 CHECK(source_task&&source_task->serial==source_birth&&source_task->status==TASK_SLEEP&&source_task->depth==2&&!source_task->host_entry_pins&&!source_task->results&&!source_task->initial_thread_result&&source_task->r237_enqueued&&source_task->wake_ms==50);
 if(restoring){StackWaitArchive*a=source_task->wait_archive;CHECK(a&&a->count==2&&a->held==2&&source_task->retained_archive_refs==1&&!source_task->stack&&r237_bucket(observed)==50);for(int n=0;n<2;n++)CHECK(a->values[n].kind==V_ENTITY&&state_ref_equal(&a->values[n].u.entity,&foreign_ref));}
 else {CHECK(!source_task->wait_archive&&!source_task->retained_archive_refs&&source_task->stack&&source_task->stack->count==2);for(int n=0;n<2;n++)CHECK(source_task->stack->values[n].kind==V_ENTITY&&state_ref_equal(&source_task->stack->values[n].u.entity,&foreign_ref));}
}
static void run(int selected,int which){scenario=which;archive_allocations=faults=0;archive_size=0;fail_archive=fail_restore=0;restore_size=sizeof(StackTask);Trial t={0};selected_profile=selected;map_live=1;committed=prepared=reads=releases=selects=cleanup0=cleanup1=role_steps=0;selection=0;observed_refs=0;observed=NULL;actor_services=0;foreign_ref=(GscEntityRef){1,8,2};foreign_live=1;foreign_writes=old_foreign_checks=checkpoints=deletes=0;source_task=NULL;source_birth=0;
 GscSessionHost host={1,NULL,read_source,release_source,fog_session};GscEntityHost entities={&t,entity_lookup,entity_record,entity_valid};GscEntityAccessHost access={NULL,setmodel,getvec,getvec,setvec};GscEntityControlHost controls={0};controls.user=&t;controls.setorigin=entity_record;GscSessionConsoleHost console={NULL,console_gate,console_emit,console_emit};active=session_factory(&host,&entities,&access,&controls,&console,t.why,sizeof(t.why));CHECK(active);
#define S(x) do{if(!(x)){fprintf(stderr,"Session setup %s: %s\n",#x,t.why);exit(1);}}while(0)
 GscPlayerNativeHost player_host={NULL,player};S(gsc_session_select_r198_execution(active,&player_host,t.why,sizeof(t.why)));if(scenario==9){GscEntityDeleteHost legacy={NULL,legacy_delete};S(gsc_session_select_r198_entity_operations(active,&legacy,t.why,sizeof(t.why)));GscDeleteTransactionHost dh={NULL,delete_host};S(gsc_session_select_r204_delete_transactions(active,&dh,t.why,sizeof(t.why)));}
 GscSessionActorBootstrapHost boot={0};boot.module_count=1;strcpy(boot.module_roots[0],"actors/probe");boot.placed_count=1;boot.placed[0]=archive_trial_owner;boot.map_certificate=map;boot.access=access;boot.fields=(GscEntityFieldHost){NULL,classify,field_read,field_write};boot.methods=(GscEntityMethodHost){NULL,method};boot.attachments=(GscAttachmentQueryHost){NULL,attachment};boot.spawner_team=(GscSpawnerTeamMethodHost){NULL,team_valid,team_set};boot.run=bootstrap_run;S(gsc_session_select_r203_actor_bootstrap(active,&boot,t.why,sizeof(t.why)));
 GscSessionScriptRootsPlan roots={1,77,NULL,roots_current,"session_probe"};S(gsc_session_select_script_roots(active,&roots,t.why,sizeof(t.why)));
 GscSessionTurretAnimationSelection trees={0};trees.map_certificate=map;trees.host=(GscTurretAnimationHost){NULL,animation_validate,turret};unsigned char*h=raw("generic_human.atr",&trees.catalogs[0].atr_size),*m=raw("mg42.atr",&trees.catalogs[1].atr_size);trees.catalogs[0].atr_bytes=h;trees.catalogs[1].atr_bytes=m;S(gsc_session_select_r232_turret_animations(active,&trees,t.why,sizeof(t.why)));free(h);free(m);
 GscActorAnimationHost ah={NULL,animation_validate,animation};GscActorScriptStateHost sh={NULL,tracking,field_read};GscActorScriptedPrefixHost ph={NULL,prefix};GscActorScriptedStartHost st={NULL,start};GscThreadEntityAuthorityHost th={NULL,resolve};GscActorScriptedControllerHost ch={NULL,init_return,select_main,step,update};
 S(gsc_session_select_r232_function_admission(active,t.why,sizeof(t.why)));S(gsc_session_select_r232_actor_animations(active,&ah,t.why,sizeof(t.why)));S(gsc_session_select_r237_frame_buckets(active,t.why,sizeof(t.why)));S(gsc_session_select_r243_thread_start(active,t.why,sizeof(t.why)));S(gsc_session_select_r243_thread_entities(active,&th,t.why,sizeof(t.why)));S(gsc_session_select_r243_script_state(active,&sh,t.why,sizeof(t.why)));S(gsc_session_select_r243_scripted_init_dependency(active,t.why,sizeof(t.why)));S(gsc_session_select_r243_scripted_prefix(active,&ph,t.why,sizeof(t.why)));S(gsc_session_select_r243_scripted_start(active,&st,t.why,sizeof(t.why)));S(gsc_session_select_r243_controller_with_cleanup(active,&ch,select_cleanup,t.why,sizeof(t.why)));S(gsc_session_select_sparse_numeric_arrays(active,t.why,sizeof(t.why)));S(gsc_session_select_r238_array_value_cow(active,t.why,sizeof(t.why)));
 S(gsc_session_prepare_program(active,"maps/session_probe.gsc",1,&active_id,t.why,sizeof(t.why)));S(gsc_session_prepare_runtime(active,active_id,t.why,sizeof(t.why)));t.vm=observed=session_vm(active);CHECK(t.vm);S(gsc_session_select_stack_vm(active,active_id,t.why,sizeof(t.why)));if(selected)CHECK(stack_wait_queue_select(t.vm));archive_size=sizeof(StackWaitArchive)+(scenario>=3?2:1)*sizeof(StackValue);
 if(scenario==6)fail_archive=1;
 int ok=gsc_session_start(active,active_id,1000,t.why,sizeof(t.why));
 if(scenario<3){S(ok);CHECK(committed==1&&prepared==1&&reads==releases&&!t.count);frame(&t,1050);ok=gsc_session_initial_stop_main(active,active_id,&actor,t.why,sizeof(t.why));}
#ifndef TEST_ENTITY_ARCHIVE
 if(selected){CHECK(!ok&&strstr(t.why,"timed-wait archive capture refused")&&!session_vm(active)&&!r243_time_root_find(t.vm)&&!archive_allocations&&!t.count&&checkpoints==1&&source_task&&source_birth);S(gsc_session_destroy(active,t.why,sizeof(t.why)));active=NULL;observed=NULL;archive_size=0;printf("ENTITY baseline selected=1 role=%s complete_prefix_refusal=PASS archive_allocations=0\n",scenario>=3?"foreign_alias":"initial_self");return;}
#endif
 if(scenario==6){CHECK(selected&&!ok&&faults==1&&archive_allocations==1&&!session_vm(active)&&!r243_time_root_find(t.vm)&&!t.count);S(gsc_session_destroy(active,t.why,sizeof(t.why)));active=NULL;observed=NULL;archive_size=0;puts("ENTITY capture_OOM=PASS atomicity=PASS terminal_release=PASS");return;}
 if(!ok)fprintf(stderr,"entity source: %s\n",t.why);CHECK(ok&&committed==1&&prepared==1&&reads==releases&&!t.count);
 Task*held=source_task;GscEntityRef expected=scenario>=3?foreign_ref:actor.owner;CHECK(held&&held->serial==source_birth&&checkpoints==1&&held->depth==2&&!held->host_entry_pins&&!held->results&&!held->initial_thread_result&&held->r237_enqueued&&stack_wait_archive_quiet(t.vm));
 if(scenario<3){R243ControllerMainOwner*o=main_owner(t.vm);CHECK(o&&o->initial_stop&&o->task==held&&held->retained_owner_refs==1&&held->certificate.serial==actor.serial&&held->wake_ms==100);}
 else CHECK(!held->certificate.serial&&held->map_certificate.receipt==77&&!held->retained_owner_refs&&held->wake_ms==50);
 int count=scenario>=3?2:1;const StackValue*cells;
 if(selected){StackWaitArchive*a=held->wait_archive;CHECK(a&&!held->stack&&a->count==count&&a->held==count&&held->retained_archive_refs==1&&archive_allocations==1);cells=a->values;}
 else {CHECK(held->stack&&held->stack->count==count&&!held->wait_archive&&!held->retained_archive_refs&&!archive_allocations);cells=held->stack->values;}
 for(int n=0;n<count;n++)CHECK(cells[n].kind==V_ENTITY&&state_ref_equal(&cells[n].u.entity,&expected));
 uint64_t birth=held->serial,root=r237_owner_stamp(t.vm);CHECK(root);
 if(scenario==8){map_live=0;uint64_t gen;CHECK(selected&&!gsc_session_r237_frame_begin(active,active_id,1050,&gen,t.why,sizeof(t.why))&&!session_vm(active)&&!r243_time_root_find(t.vm)&&!t.count);S(gsc_session_destroy(active,t.why,sizeof(t.why)));active=NULL;observed=NULL;archive_size=0;puts("ENTITY map_retirement=PASS archive_root_release=PASS");return;}
 if(scenario==1){int matched=-1;S(gsc_session_notify_entity(active,active_id,&actor.owner,"killanimscript",&matched,t.why,sizeof(t.why)));CHECK(matched==0&&held->status==TASK_DEAD&&!held->stack&&!held->wait_archive&&!held->retained_archive_refs);frame(&t,1100);frame(&t,1150);CHECK(!t.count);}
 else {if(scenario==4||scenario==5){foreign_live=0;CHECK(!entity_valid(NULL,&expected));if(scenario==4){++foreign_ref.generation;foreign_live=1;CHECK(!entity_valid(NULL,&expected)&&entity_valid(NULL,&foreign_ref));}CHECK(held->status==TASK_SLEEP&&held->serial==birth&&r237_owner_stamp(t.vm)==root);if(selected)for(int n=0;n<2;n++)CHECK(state_ref_equal(&held->wait_archive->values[n].u.entity,&expected));}
  frame(&t,scenario>=3?1050:1100);CHECK(!t.count&&held->status==TASK_SLEEP);
  if(scenario==9){CHECK(deletes==1&&!foreign_live&&!entity_valid(NULL,&expected)&&held->serial==birth&&held->status==TASK_SLEEP);++foreign_ref.generation;foreign_live=1;CHECK(!entity_valid(NULL,&expected)&&entity_valid(NULL,&foreign_ref));}
  if(scenario==7){fail_restore=1;uint64_t gen;S(gsc_session_r237_frame_begin(active,active_id,1100,&gen,t.why,sizeof(t.why)));CHECK(!gsc_session_r237_run_current_bucket(active,active_id,gen,t.why,sizeof(t.why))&&faults==1&&!session_vm(active)&&!r243_time_root_find(t.vm)&&!t.count);S(gsc_session_destroy(active,t.why,sizeof(t.why)));active=NULL;observed=NULL;archive_size=0;puts("ENTITY restore_OOM=PASS archive_atomicity=PASS terminal_release=PASS");return;}
  frame(&t,scenario>=3?1100:1150);
  CHECK(held->status==TASK_SLEEP&&held->serial==birth&&r237_owner_stamp(t.vm)==root);
  if(selected)CHECK(held->wait_archive&&!held->stack&&held->retained_archive_refs==1&&held->wait_archive->count==0);
  else CHECK(held->stack&&!held->wait_archive&&!held->retained_archive_refs);
  if(scenario>=3){int normal[]={88,7,91},reuse[]={88,90,89,91},dead[]={88,90};int*want=(scenario==4||scenario==9)?reuse:scenario==5?dead:normal;int want_count=(scenario==4||scenario==9)?4:scenario==5?2:3;CHECK(t.count==want_count&&foreign_writes==(unsigned)((scenario==4||scenario==9)?1:scenario==5?0:2));for(int n=0;n<want_count;n++)CHECK(t.output[n]==want[n]);}
  else CHECK(t.count==1&&t.output[0]==7);
 }
 GscRuntime*retired=t.vm;S(gsc_session_destroy(active,t.why,sizeof(t.why)));CHECK(!r243_time_root_find(retired));active=NULL;observed=NULL;archive_size=0;printf("ENTITY selected=%d scenario=%d held=%d stable_identity=PASS result=%s foreign_writes=%u release=PASS\n",selected,scenario,count,scenario==1?"cancelled":(scenario==4||scenario==9)?"88_90_89_91":scenario==5?"88_90":scenario>=3?"88_7_91":"7",foreign_writes);

#undef S
}
int main(void){run(0,0);run(1,0);run(0,3);run(1,3);
#ifdef TEST_ENTITY_ARCHIVE
 run(1,1);run(0,4);run(1,4);run(1,5);run(1,6);run(1,7);run(1,8);run(0,9);run(1,9);
 puts("PASS session_entity_owner Sessions=13 actual_entity_archives=1 alias_stale_identity=1");
#else
 puts("PASS session_entity_owner baseline_Sessions=4 refusal=2");
#endif
 CHECK(!r243_time_root_registry);return 0;}
