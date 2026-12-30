#include <stdlib.h>
static void maybe_reenter(void);
static int scenario,selected_profile,fail_next;static unsigned allocation_faults;static void allocation_fault_probe(void);static void retire_prior_provider(void);
static void*root_alloc(size_t,size_t);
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
static int bootstrap_run(void*u,const GscActorBootstrapServices*api,char*why,size_t cap){(void)u;CHECK(api&&api->current(api->context));GscEntityHookBootstrapEntry root={0};GscEntityHookBootstrapResult result={0};root.kind=GSC_HOOK_ROOT_GLOBAL;root.map_certificate=map;strcpy(root.module,"maps/session_probe");strcpy(root.function,"seed");if(!api->start_entity_hooks(api->context,&root,1,NULL,&result,why,cap))return 0;CHECK(result.attempted==1&&result.runs[0].status==GSC_ENTITY_ENTRY_RETURNED);retire_prior_provider();GscPreparedEntityEntry entry={0};entry.entry.entity=archive_trial_owner;strcpy(entry.entry.module,"actors/probe");strcpy(entry.entry.function,"main");GscPreparedEntityEntryHost native={NULL,commit,prepare_actor};GscPreparedEntityEntryRun run={0};CHECK(api->execute_prepared_entity_entry(api->context,&entry,&native,&run,why,cap)&&run.stage==GSC_PREPARED_ENTRY_ENTERED&&run.entry.status==GSC_ENTITY_ENTRY_RETURNED);return api->current(api->context);}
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
static const char field_source[]="main(){level endon(\"cancel\");anim.counter=401;anim.data[0]=10;level.saved=anim.data;anim.counter+=waiter();report(anim.counter);report(anim.data[0]);report(level.saved[0]);report(anim.note);wait .10;}\nseed(){level.seed=31;e=getent(\"foreign\",\"targetname\");e.earlier[0]=501;}\nwaiter(){checkpoint=getent(\"checkpoint\",\"targetname\");wait .05;anim.data[0]=402;anim.note=91;return 7;}\nreport(v){ent=getent(\"probe\",\"targetname\");ent setorigin((v,0,0));}";
static const char event_source[]="main(){level endon(\"cancel\");anim.counter=401;anim.data[0]=10;level.saved=anim.data;anim.counter+=waiter();report(anim.counter);report(anim.data[0]);report(level.saved[0]);report(anim.note);wait .10;}\nseed(){level.seed=31;e=getent(\"foreign\",\"targetname\");e.earlier[0]=501;}\nwaiter(){checkpoint=getent(\"checkpoint\",\"targetname\");wait .05;anim.data[0]=402;anim.note=91;return 7;}\nreport(v){ent=getent(\"probe\",\"targetname\");ent setorigin((v,0,0));}";
static GscEntityRef foreign_ref,deleted_ref,previous_ref;static int foreign_live,delete_phase;static unsigned deletes,checks_before_commit;static Task*source_task;static uint64_t source_birth;static unsigned checkpoints;static int old_slots[3],orphan_id,shared_id,saved_slot;static StateField*before_fields;static int before_capacity;
static int owned_fields(const GscEntityRef*e){int count=0;for(int n=0;n<state_fields_scan_end(observed);n++){StateField*f=observed->state_fields+n;if(f->used&&f->owner_kind==V_ENTITY&&state_ref_equal(&f->owner,e))++count;}return count;}
/* A real seed hook created the previous incarnation's field. Host allocator
 * birth occurs only after that hook has returned; no VM state is fabricated. */
static void retire_prior_provider(void){CHECK(foreign_live&&foreign_ref.generation==1&&owned_fields(&foreign_ref)==1);previous_ref=foreign_ref;++foreign_ref.generation;}
static void unrelated_intact(void){CHECK(observed->state_field_capacity==before_capacity);for(int n=0;n<before_capacity;n++){StateField*f=before_fields+n;if(f->used&&!(f->owner_kind==V_ENTITY&&state_ref_equal(&f->owner,&deleted_ref)))CHECK(!memcmp(f,observed->state_fields+n,sizeof(*f)));}}
static int entity_valid(void*u,const GscEntityRef*e){(void)u;if(observed&&delete_phase&&observed->delete_transaction_scope){CHECK(owned_fields(&deleted_ref)==3);++checks_before_commit;}if(e->slot==8)return foreign_live&&state_ref_equal(e,&foreign_ref);return archive_trial_validate(NULL,e);}
static Value actual_anim;
static int entity_lookup(void*u,const char*name,const char*key,GscEntityRef*out,int*found,char*why,size_t cap){
 if(!strcmp(name,"checkpoint")){Task*t=observed->executing_task;CHECK(!source_task&&t&&t->status==TASK_READY&&t->depth==2);
  if(selected_profile>=0){CHECK(t->stack&&t->stack->count>=2&&t->stack->values[0].kind==V_ANIM&&t->stack->values[1].kind==V_NUMBER);CHECK(stack_value_read(&observed->stack_strings,&t->stack->values[0],&actual_anim));}
  else{CHECK(t->results&&t->results->pending[0].owner_guard);actual_anim=t->results->pending[0].owner;}
  CHECK(anim_data_value_valid(observed,&actual_anim));source_task=t;source_birth=t->serial;++checkpoints;*found=0;return 1;}
 if(!strcmp(name,"foreign")&&!strcmp(key,"targetname")){*found=foreign_live;if(*found)*out=foreign_ref;return 1;}
 return archive_trial_lookup(u,name,key,out,found,why,cap);
}
static int entity_record(void*u,const GscEntityRef*e,const float in[3],char*why,size_t cap){(void)why;(void)cap;Trial*t=u;CHECK(entity_valid(NULL,e)&&t->count<16);t->output[t->count++]=(int)in[0];return 1;}
static int legacy_delete(void*u,const GscEntityRef*e,int now,char*why,size_t cap,int(*current)(void*),void*ctx){(void)u;(void)e;(void)now;(void)why;(void)cap;(void)current;(void)ctx;UNUSED_FAIL();}
static void snapshot_fields(void){CHECK(!before_fields&&owned_fields(&foreign_ref)==3);deleted_ref=foreign_ref;before_capacity=observed->state_field_capacity;before_fields=malloc((size_t)before_capacity*sizeof(*before_fields));CHECK(before_fields);memcpy(before_fields,observed->state_fields,(size_t)before_capacity*sizeof(*before_fields));Value receiver={0};receiver.kind=V_ENTITY;receiver.entity=foreign_ref;const char*names[]={"orphan","shared","note"};for(int n=0;n<3;n++){old_slots[n]=state_field_index(observed,&receiver,names[n]);CHECK(old_slots[n]>=0);}orphan_id=observed->state_fields[old_slots[0]].value.array;shared_id=observed->state_fields[old_slots[1]].value.array;Value level_value={0};level_value.kind=V_LEVEL;saved_slot=state_field_index(observed,&level_value,"saved");CHECK(saved_slot>=0&&orphan_id&&shared_id&&orphan_id!=shared_id&&observed->state_fields[saved_slot].value.kind==V_ARRAY&&observed->state_fields[saved_slot].value.array==(uint32_t)shared_id);}
static int delete_host(void*u,const GscDeleteTransactionRequest*q,const GscDeleteTransactionServices*api,char*why,size_t cap){(void)u;CHECK(source_task&&source_task->status==TASK_SLEEP&&source_task->serial==source_birth&&observed->executing_task!=source_task&&q->now_ms==observed->now_ms&&state_ref_equal(&q->entity,&foreign_ref)&&entity_valid(NULL,&q->entity)&&api->current(api->context));snapshot_fields();delete_phase=1;CHECK(owned_fields(&deleted_ref)==3);if(scenario==1){strcpy(why,"authored pre-commit refusal");return 0;}CHECK(api->notify_death(api->context,why,cap)&&api->current(api->context)&&owned_fields(&deleted_ref)==3);unrelated_intact();if(scenario==3){char error[384];CHECK(!gsc_session_notify(active,active_id,"forbidden_reentry",error,sizeof(error)));CHECK(owned_fields(&deleted_ref)==3);return 0;}if(scenario==2)return 1;foreign_live=0;delete_phase=2;++deletes;if(scenario==4)fail_next=1;return 1;}
static unsigned archive_allocations;static int archive_probe_armed;
static void allocation_fault_probe(void){}
static void*root_alloc(size_t n,size_t bytes){
 if(archive_probe_armed&&observed&&active&&session_vm(active)==observed&&source_task&&source_task->stack&&n==1&&bytes==sizeof(StackWaitArchive)+(size_t)source_task->stack->count*sizeof(StackValue)){
  archive_probe_armed=0;++archive_allocations;}
 return calloc(n,bytes);
}
static int read_source(void*u,const char*path,GscSessionSource*out,char*why,size_t cap){(void)u;const char*text=NULL;static char registration[64][120];
 if(!strcmp(path,"maps/session_probe.gsc"))text=scenario==6?event_source:field_source;
 else if(!strcmp(path,"actors/probe.gsc"))text="main(){level.constructed=level.seed+1;}";
 else if(!strcmp(path,"animscripts/init.gsc"))text="main(){level.seed=31;}";
 else if(!strcmp(path,"animscripts/scripted.gsc"))text="init(a,b,c,d,e,f){return a+b+c+d+e+f;}main(){level.scriptMarker=1;}";
 else if(!strcmp(path,"animscripts/stop.gsc")||!strcmp(path,"animscripts/run.gsc"))text="main(){level.unusedStop=1;}";
 else for(unsigned n=0;n<64&&session_root_name(n);n++){char name[160];snprintf(name,sizeof(name),"animscripts/%s.gsc",session_root_name(n));if(!strcmp(path,name)){snprintf(registration[n],sizeof(registration[n]),"main(){level.diagnostic_registry_%u=%u;}",n,n+1);text=registration[n];break;}}
 if(!text){snprintf(why,cap,"unexpected diagnostic module %s",path);return 0;}out->data=text;out->size=strlen(text);out->token=NULL;++reads;return 1;}
static void release_source(void*u,const GscSessionSource*in){(void)u;CHECK(in&&in->data);++releases;}
static int console_gate(void*u,uint64_t id,int now,int kind,int phase,int*out,char*why,size_t cap){(void)u;(void)id;(void)now;(void)kind;(void)phase;(void)out;(void)why;(void)cap;UNUSED_FAIL();}
static int console_emit(void*u,uint64_t id,int now,const GscConsoleEvent*event,char*why,size_t cap){(void)u;(void)id;(void)now;(void)event;(void)why;(void)cap;UNUSED_FAIL();}
static int fog_session(void*u,uint64_t id,int now,const GscFogEvent*q){(void)u;(void)id;(void)now;(void)q;UNUSED_FAIL();}
static unsigned char*raw(const char*name,size_t*bytes){FILE*f=fopen(name,"rb");CHECK(f&&!fseek(f,0,SEEK_END));long n=ftell(f);CHECK(n>0&&!fseek(f,0,SEEK_SET));unsigned char*p=malloc((size_t)n);CHECK(p&&fread(p,1,(size_t)n,f)==(size_t)n&&!fclose(f));*bytes=(size_t)n;return p;}
static R243ControllerMainOwner*main_owner(GscRuntime*r){for(int n=0;n<32;n++)if(r->r243_controller_main[n].used)return r->r243_controller_main+n;return NULL;}
static unsigned reentered;
static void maybe_reenter(void){}
static int select_cleanup(void*u,const GscActorControllerRequest*q,GscActorControllerSelection*out,char*why,size_t cap,int(*current)(void*),void*ctx,const GscMainReplacementService*service){(void)u;CHECK(current(ctx)&&q->locomotion_source==1&&q->now_ms>=1050&&actor_current(&q->entity,q->actor_serial));++selects;memset(out,0,sizeof(*out));out->certificate=actor;out->source_changed=1;
 if(service){R243ControllerMainOwner*o=main_owner(observed);CHECK(o&&o->selection==selection&&o->task->status==TASK_SLEEP);observed_refs=(int)o->task->retained_owner_refs;++cleanup0;if(!service->run(service->context,0,selection,current,ctx)){snprintf(why,cap,"phase0 refused refs=%d",observed_refs);return 0;}CHECK(service->run(service->context,1,selection,current,ctx));++cleanup1;}
 out->selection_serial=++selection;return current(ctx);}
static void frame(Trial*t,int host){uint64_t gen;int ok=gsc_session_r237_frame_begin(active,active_id,host,&gen,t->why,sizeof(t->why))&&gsc_session_r237_run_current_bucket(active,active_id,gen,t->why,sizeof(t->why))&&gsc_session_r237_advance_exclusive(active,active_id,gen,t->why,sizeof(t->why));if(!ok)fprintf(stderr,"STRUCT frame host=%d: %s\n",host,t->why);CHECK(ok);}
static void root_proof(int retired){ArrayCollection c;int refs[GSC_ARRAY_CONTAINER_CAPACITY];memset(&c,0,sizeof(c));array_collect_roots(observed,&c);array_collect_mark_graph(observed,&c);CHECK(!c.failed&&c.marked[shared_id-1]&&c.marked[orphan_id-1]==!retired);CHECK(r238_cow_references(observed,NULL,refs,0)&&refs[orphan_id-1]==!retired&&refs[shared_id-1]==(retired?1:2));}
static StackValue last_struct;
static int archive_array_visits;
static int count_archive_array(GscRuntime*r,uint32_t*id,const uint64_t*token,void*context){(void)r;(void)id;(void)token;(void)context;++archive_array_visits;return 1;}
static Value level_field(const char*name){Value level={0};level.kind=V_LEVEL;int i=state_field_index(observed,&level,name);CHECK(i>=0);return observed->state_fields[i].value;}
static StackValue previous_anim;
static Value anim_field(const char*name){CHECK(anim_data_value_valid(observed,&actual_anim));int i=state_field_index(observed,&actual_anim,name);CHECK(i>=0);return observed->state_fields[i].value;}
static void anim_roots(int split){
 Value data=anim_field("data"),saved=level_field("saved");CHECK(data.kind==V_ARRAY&&saved.kind==V_ARRAY&&((data.array!=saved.array)==split));
 ArrayCollection c;int refs[GSC_ARRAY_CONTAINER_CAPACITY];memset(&c,0,sizeof(c));CHECK(r238_cow_references(observed,NULL,refs,0));array_collect_roots(observed,&c);array_collect_mark_graph(observed,&c);CHECK(!c.failed&&c.marked[data.array-1]&&c.marked[saved.array-1]&&refs[data.array-1]==(split?1:2)&&refs[saved.array-1]==(split?1:2));
}
static void anim_checks(void){
 CHECK(actual_anim.kind==V_ANIM&&actual_anim.object==1&&actual_anim.object_token==observed->array_token&&anim_data_value_valid(observed,&actual_anim));int before=pre_root+post_root;StackValue cell={0};CHECK(stack_value_pack(&observed->stack_strings,&actual_anim,&cell));
#ifdef TEST_ANIM_ARCHIVE
 CHECK(stack_wait_archive_value_valid(observed,&cell));StackValue bad=cell;bad.u.reference.token++;CHECK(!stack_wait_archive_value_valid(observed,&bad));bad=cell;bad.u.reference.id=0;CHECK(!stack_wait_archive_value_valid(observed,&bad));bad=cell;bad.u.reference.id=2;CHECK(!stack_wait_archive_value_valid(observed,&bad));bad=cell;bad.u.reference.token=0;CHECK(!stack_wait_archive_value_valid(observed,&bad));
 if(previous_anim.kind==V_ANIM)CHECK(previous_anim.u.reference.id==cell.u.reference.id&&previous_anim.u.reference.token!=cell.u.reference.token&&!stack_wait_archive_value_valid(observed,&previous_anim));
 GscRuntime*copy=malloc(sizeof(*copy));CHECK(copy);memcpy(copy,observed,sizeof(*copy));copy->anim_data_enabled=0;CHECK(!stack_wait_archive_value_valid(copy,&cell));free(copy);
#endif
 previous_anim=cell;CHECK(pre_root+post_root==before);puts("ANIM actual_mutation_receiver=PASS Runtime_token=PASS pure_validation_no_provider=PASS");
}
static void run(int selected,int which){scenario=which;selected_profile=selected;fail_next=0;allocation_faults=archive_allocations=reentered=0;Trial t={0};map_live=1;committed=prepared=reads=releases=selects=cleanup0=cleanup1=role_steps=0;selection=0;observed=NULL;actor_services=0;foreign_ref=(GscEntityRef){1,8,1};foreign_live=1;delete_phase=0;deletes=checks_before_commit=checkpoints=0;source_task=NULL;source_birth=0;
 GscSessionHost host={1,NULL,read_source,release_source,fog_session};GscEntityHost entities={&t,entity_lookup,entity_record,entity_valid};GscEntityAccessHost access={NULL,setmodel,getvec,getvec,setvec};GscEntityControlHost controls={0};controls.user=&t;controls.setorigin=entity_record;GscSessionConsoleHost console={NULL,console_gate,console_emit,console_emit};active=session_factory(&host,&entities,&access,&controls,&console,t.why,sizeof(t.why));CHECK(active);
#define S(x) do{if(!(x)){fprintf(stderr,"Session setup %s: %s\n",#x,t.why);exit(1);}}while(0)
 GscPlayerNativeHost player_host={NULL,player};S(gsc_session_select_r198_execution(active,&player_host,t.why,sizeof(t.why)));{GscEntityDeleteHost legacy={NULL,legacy_delete};S(gsc_session_select_r198_entity_operations(active,&legacy,t.why,sizeof(t.why)));GscDeleteTransactionHost dh={NULL,delete_host};S(gsc_session_select_r204_delete_transactions(active,&dh,t.why,sizeof(t.why)));}
 GscSessionActorBootstrapHost boot={0};boot.module_count=1;strcpy(boot.module_roots[0],"actors/probe");boot.placed_count=1;boot.placed[0]=archive_trial_owner;boot.map_certificate=map;boot.access=access;boot.fields=(GscEntityFieldHost){NULL,classify,field_read,field_write};boot.methods=(GscEntityMethodHost){NULL,method};boot.attachments=(GscAttachmentQueryHost){NULL,attachment};boot.spawner_team=(GscSpawnerTeamMethodHost){NULL,team_valid,team_set};boot.run=bootstrap_run;S(gsc_session_select_r203_actor_bootstrap(active,&boot,t.why,sizeof(t.why)));
 GscSessionScriptRootsPlan roots={1,77,NULL,roots_current,"session_probe"};S(gsc_session_select_script_roots(active,&roots,t.why,sizeof(t.why)));
 GscSessionTurretAnimationSelection trees={0};trees.map_certificate=map;trees.host=(GscTurretAnimationHost){NULL,animation_validate,turret};unsigned char*h=raw("generic_human.atr",&trees.catalogs[0].atr_size),*m=raw("mg42.atr",&trees.catalogs[1].atr_size);trees.catalogs[0].atr_bytes=h;trees.catalogs[1].atr_bytes=m;S(gsc_session_select_r232_turret_animations(active,&trees,t.why,sizeof(t.why)));free(h);free(m);
 GscActorAnimationHost ah={NULL,animation_validate,animation};GscActorScriptStateHost sh={NULL,tracking,field_read};GscActorScriptedPrefixHost ph={NULL,prefix};GscActorScriptedStartHost st={NULL,start};GscThreadEntityAuthorityHost th={NULL,resolve};GscActorScriptedControllerHost ch={NULL,init_return,select_main,step,update};
 S(gsc_session_select_r232_function_admission(active,t.why,sizeof(t.why)));S(gsc_session_select_r232_actor_animations(active,&ah,t.why,sizeof(t.why)));S(gsc_session_select_r237_frame_buckets(active,t.why,sizeof(t.why)));S(gsc_session_select_r243_thread_start(active,t.why,sizeof(t.why)));S(gsc_session_select_r243_thread_entities(active,&th,t.why,sizeof(t.why)));S(gsc_session_select_r243_script_state(active,&sh,t.why,sizeof(t.why)));S(gsc_session_select_r243_scripted_init_dependency(active,t.why,sizeof(t.why)));S(gsc_session_select_r243_scripted_prefix(active,&ph,t.why,sizeof(t.why)));S(gsc_session_select_r243_scripted_start(active,&st,t.why,sizeof(t.why)));S(gsc_session_select_r243_controller_with_cleanup(active,&ch,select_cleanup,t.why,sizeof(t.why)));S(gsc_session_select_sparse_numeric_arrays(active,t.why,sizeof(t.why)));S(gsc_session_select_r238_array_value_cow(active,t.why,sizeof(t.why)));
 S(gsc_session_prepare_program(active,"maps/session_probe.gsc",1,&active_id,t.why,sizeof(t.why)));S(gsc_session_prepare_runtime(active,active_id,t.why,sizeof(t.why)));t.vm=observed=session_vm(active);CHECK(t.vm);if(selected>=0)S(gsc_session_select_stack_vm(active,active_id,t.why,sizeof(t.why)));if(selected>0)CHECK(stack_wait_queue_select(t.vm));

 archive_probe_armed=1;int ok=gsc_session_start(active,active_id,1000,t.why,sizeof(t.why));archive_probe_armed=0;
#ifndef TEST_ANIM_ARCHIVE
 if(selected>0){CHECK(!ok&&!session_vm(active)&&!r243_time_root_find(t.vm)&&checkpoints==1&&archive_allocations==0);CHECK(gsc_session_destroy(active,t.why,sizeof(t.why)));active=NULL;observed=NULL;puts("ANIM baseline selected refused before archive allocation=0");return;}
#endif
 if(!ok)fprintf(stderr,"namespace start: %s\n",t.why);CHECK(ok&&source_task&&checkpoints==1&&!t.count);
 anim_checks();anim_roots(0);
 CHECK(observed->animation_namespace_enabled&&!observed->animation_refs_enabled);
 if(selected>=0){int archived=source_task->wait_archive!=NULL;CHECK(selected?archived&&!source_task->stack:!archived&&source_task->stack);if(archived){CHECK(source_task->wait_archive->count==2);archive_array_visits=0;CHECK(stack_wait_archive_handles(observed,count_archive_array,NULL)&&archive_array_visits==0);}}
 GscRuntime*old=t.vm;
 if(scenario==2){CHECK(gsc_session_notify(active,active_id,"cancel",t.why,sizeof(t.why)));frame(&t,1050);frame(&t,1100);CHECK(source_task->status==TASK_DEAD&&!source_task->wait_archive&&!t.count);anim_roots(0);}
 else if(scenario==3){map_live=0;uint64_t generation;ok=gsc_session_r237_frame_begin(active,active_id,1050,&generation,t.why,sizeof(t.why))&&gsc_session_r237_run_current_bucket(active,active_id,generation,t.why,sizeof(t.why))&&gsc_session_r237_advance_exclusive(active,active_id,generation,t.why,sizeof(t.why));CHECK(!ok&&!session_vm(active)&&!r243_time_root_find(old)&&!t.count);}
 else if(scenario!=4){frame(&t,1050);frame(&t,1100);int expected[]={408,402,10,91};CHECK(t.count==4);for(int n=0;n<4;n++)CHECK(t.output[n]==expected[n]);anim_roots(1);}
 CHECK(gsc_session_destroy(active,t.why,sizeof(t.why))&&!r243_time_root_find(old)&&reads==releases);active=NULL;observed=NULL;
 printf("ANIM selected=%d scenario=%d captured_owner_mutable_fields=PASS array_COW_roots=PASS owner_boundary=PASS teardown=PASS\n",selected,scenario);
#undef S
}
int main(void){setvbuf(stdout,NULL,_IONBF,0);run(0,0);run(1,0);
#ifdef TEST_ANIM_ARCHIVE
 run(-1,0);run(1,2);run(1,3);run(1,4);puts("PASS anim_archive Sessions=6");
#else
 puts("PASS anim_archive baseline_Sessions=2");
#endif
 CHECK(!r243_time_root_registry);return 0;}
