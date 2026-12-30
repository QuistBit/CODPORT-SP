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
static const char field_source[]="main(){level endon(\"cancel\");s=spawnstruct();s.data[0]=401;level.saved=s.data;level.ref=s;consume(waiter(),s,s);report(level.saved[0]);wait .10;}\nseed(){level.seed=31;e=getent(\"foreign\",\"targetname\");e.earlier[0]=501;}\nwaiter(){checkpoint=getent(\"checkpoint\",\"targetname\");wait .05;return 7;}\nconsume(v,a,b){if(a==b)report(88);else report(998);c=spawnstruct();if(a!=c)report(89);else report(999);e=getent(\"probe\",\"targetname\");if(a!=e)report(91);else report(996);if(e==a)report(995);else report(92);if(isdefined(a))report(90);else report(997);a.data[0]=402;report(b.data[0]);report(level.saved[0]);a.note=\"after\";}\nreport(v){ent=getent(\"probe\",\"targetname\");ent setorigin((v,0,0));}";
static const char event_source[]="main(){level endon(\"cancel\");s=spawnstruct();s.data[0]=401;level.saved=s.data;level.ref=s;consume(waiter(),s,s);report(level.saved[0]);wait .10;}\nseed(){level.seed=31;e=getent(\"foreign\",\"targetname\");e.earlier[0]=501;}\nwaiter(){checkpoint=getent(\"checkpoint\",\"targetname\");level waittill(\"go\");return 7;}\nconsume(v,a,b){if(a==b)report(88);else report(998);c=spawnstruct();if(a!=c)report(89);else report(999);e=getent(\"probe\",\"targetname\");if(a!=e)report(91);else report(996);if(e==a)report(995);else report(92);if(isdefined(a))report(90);else report(997);a.data[0]=402;report(b.data[0]);report(level.saved[0]);a.note=\"after\";}\nreport(v){ent=getent(\"probe\",\"targetname\");ent setorigin((v,0,0));}";
static GscEntityRef foreign_ref,deleted_ref,previous_ref;static int foreign_live,delete_phase;static unsigned deletes,checks_before_commit;static Task*source_task;static uint64_t source_birth;static unsigned checkpoints;static int old_slots[3],orphan_id,shared_id,saved_slot;static StateField*before_fields;static int before_capacity;
static int owned_fields(const GscEntityRef*e){int count=0;for(int n=0;n<state_fields_scan_end(observed);n++){StateField*f=observed->state_fields+n;if(f->used&&f->owner_kind==V_ENTITY&&state_ref_equal(&f->owner,e))++count;}return count;}
/* A real seed hook created the previous incarnation's field. Host allocator
 * birth occurs only after that hook has returned; no VM state is fabricated. */
static void retire_prior_provider(void){CHECK(foreign_live&&foreign_ref.generation==1&&owned_fields(&foreign_ref)==1);previous_ref=foreign_ref;++foreign_ref.generation;}
static void unrelated_intact(void){CHECK(observed->state_field_capacity==before_capacity);for(int n=0;n<before_capacity;n++){StateField*f=before_fields+n;if(f->used&&!(f->owner_kind==V_ENTITY&&state_ref_equal(&f->owner,&deleted_ref)))CHECK(!memcmp(f,observed->state_fields+n,sizeof(*f)));}}
static int entity_valid(void*u,const GscEntityRef*e){(void)u;if(observed&&delete_phase&&observed->delete_transaction_scope){CHECK(owned_fields(&deleted_ref)==3);++checks_before_commit;}if(e->slot==8)return foreign_live&&state_ref_equal(e,&foreign_ref);return archive_trial_validate(NULL,e);}
static int entity_lookup(void*u,const char*name,const char*key,GscEntityRef*out,int*found,char*why,size_t cap){if(!strcmp(name,"checkpoint")){Task*t=observed->executing_task;CHECK(!source_task&&t&&t->status==TASK_READY&&t->depth==2);if(selected_profile>=0){CHECK(t->stack&&t->stack->count>=2);for(int n=0;n<2;n++)CHECK(t->stack->values[n].kind==V_STRUCT&&t->stack->values[n].u.reference.id&&t->stack->values[n].u.reference.token==observed->array_token);}source_task=t;source_birth=t->serial;++checkpoints;*found=0;return 1;}if(!strcmp(name,"foreign")&&!strcmp(key,"targetname")){*found=foreign_live;if(*found)*out=foreign_ref;return 1;}return archive_trial_lookup(u,name,key,out,found,why,cap);}
static int entity_record(void*u,const GscEntityRef*e,const float in[3],char*why,size_t cap){(void)why;(void)cap;Trial*t=u;CHECK(entity_valid(NULL,e)&&t->count<16);t->output[t->count++]=(int)in[0];return 1;}
static int legacy_delete(void*u,const GscEntityRef*e,int now,char*why,size_t cap,int(*current)(void*),void*ctx){(void)u;(void)e;(void)now;(void)why;(void)cap;(void)current;(void)ctx;UNUSED_FAIL();}
static void snapshot_fields(void){CHECK(!before_fields&&owned_fields(&foreign_ref)==3);deleted_ref=foreign_ref;before_capacity=observed->state_field_capacity;before_fields=malloc((size_t)before_capacity*sizeof(*before_fields));CHECK(before_fields);memcpy(before_fields,observed->state_fields,(size_t)before_capacity*sizeof(*before_fields));Value receiver={0};receiver.kind=V_ENTITY;receiver.entity=foreign_ref;const char*names[]={"orphan","shared","note"};for(int n=0;n<3;n++){old_slots[n]=state_field_index(observed,&receiver,names[n]);CHECK(old_slots[n]>=0);}orphan_id=observed->state_fields[old_slots[0]].value.array;shared_id=observed->state_fields[old_slots[1]].value.array;Value level_value={0};level_value.kind=V_LEVEL;saved_slot=state_field_index(observed,&level_value,"saved");CHECK(saved_slot>=0&&orphan_id&&shared_id&&orphan_id!=shared_id&&observed->state_fields[saved_slot].value.kind==V_ARRAY&&observed->state_fields[saved_slot].value.array==(uint32_t)shared_id);}
static int delete_host(void*u,const GscDeleteTransactionRequest*q,const GscDeleteTransactionServices*api,char*why,size_t cap){(void)u;CHECK(source_task&&source_task->status==TASK_SLEEP&&source_task->serial==source_birth&&observed->executing_task!=source_task&&q->now_ms==observed->now_ms&&state_ref_equal(&q->entity,&foreign_ref)&&entity_valid(NULL,&q->entity)&&api->current(api->context));snapshot_fields();delete_phase=1;CHECK(owned_fields(&deleted_ref)==3);if(scenario==1){strcpy(why,"authored pre-commit refusal");return 0;}CHECK(api->notify_death(api->context,why,cap)&&api->current(api->context)&&owned_fields(&deleted_ref)==3);unrelated_intact();if(scenario==3){char error[384];CHECK(!gsc_session_notify(active,active_id,"forbidden_reentry",error,sizeof(error)));CHECK(owned_fields(&deleted_ref)==3);return 0;}if(scenario==2)return 1;foreign_live=0;delete_phase=2;++deletes;if(scenario==4)fail_next=1;return 1;}
static unsigned archive_allocations;static int archive_probe_armed;
static void allocation_fault_probe(void){}
static void*root_alloc(size_t n,size_t bytes){
 if(archive_probe_armed&&observed&&active&&session_vm(active)==observed&&source_task&&source_task->stack&&n==1&&bytes==sizeof(StackWaitArchive)+(size_t)source_task->stack->count*sizeof(StackValue)){
  archive_probe_armed=0;++archive_allocations;if(scenario==3){++allocation_faults;return NULL;}}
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
static void maybe_reenter(void){if(scenario==4&&!reentered&&active&&observed&&source_task&&source_task->wait_archive){GscSessionSnapshot snap;char why[256];CHECK(gsc_session_snapshot(active,&snap)&&snap.busy);reentered=1;CHECK(!gsc_session_notify(active,active_id,"forbidden",why,sizeof(why)));}}

static int select_cleanup(void*u,const GscActorControllerRequest*q,GscActorControllerSelection*out,char*why,size_t cap,int(*current)(void*),void*ctx,const GscMainReplacementService*service){(void)u;CHECK(current(ctx)&&q->locomotion_source==1&&q->now_ms>=1050&&actor_current(&q->entity,q->actor_serial));++selects;memset(out,0,sizeof(*out));out->certificate=actor;out->source_changed=1;
 if(service){R243ControllerMainOwner*o=main_owner(observed);CHECK(o&&o->selection==selection&&o->task->status==TASK_SLEEP);observed_refs=(int)o->task->retained_owner_refs;++cleanup0;if(!service->run(service->context,0,selection,current,ctx)){snprintf(why,cap,"phase0 refused refs=%d",observed_refs);return 0;}CHECK(service->run(service->context,1,selection,current,ctx));++cleanup1;}
 out->selection_serial=++selection;return current(ctx);}
static void frame(Trial*t,int host){uint64_t gen;int ok=gsc_session_r237_frame_begin(active,active_id,host,&gen,t->why,sizeof(t->why))&&gsc_session_r237_run_current_bucket(active,active_id,gen,t->why,sizeof(t->why))&&gsc_session_r237_advance_exclusive(active,active_id,gen,t->why,sizeof(t->why));if(!ok)fprintf(stderr,"STRUCT frame host=%d: %s\n",host,t->why);CHECK(ok);}
static void root_proof(int retired){ArrayCollection c;int refs[GSC_ARRAY_CONTAINER_CAPACITY];memset(&c,0,sizeof(c));array_collect_roots(observed,&c);array_collect_mark_graph(observed,&c);CHECK(!c.failed&&c.marked[shared_id-1]&&c.marked[orphan_id-1]==!retired);CHECK(r238_cow_references(observed,NULL,refs,0)&&refs[orphan_id-1]==!retired&&refs[shared_id-1]==(retired?1:2));}
static StackValue last_struct;
static int archive_array_visits;
static int count_archive_array(GscRuntime*r,uint32_t*id,const uint64_t*token,void*context){(void)r;(void)id;(void)token;(void)context;++archive_array_visits;return 1;}
static Value level_field(const char*name){Value level={0};level.kind=V_LEVEL;int i=state_field_index(observed,&level,name);CHECK(i>=0);return observed->state_fields[i].value;}
static void data_roots(int expected){Value ref=level_field("ref");CHECK(struct_value_valid(observed,&ref));int index=state_field_index(observed,&ref,"data");CHECK(index>=0);Value data=observed->state_fields[index].value;int refs[GSC_ARRAY_CONTAINER_CAPACITY];ArrayCollection c;memset(&c,0,sizeof(c));CHECK(data.kind==V_ARRAY&&r238_cow_references(observed,NULL,refs,0)&&refs[data.array-1]==expected);array_collect_roots(observed,&c);array_collect_mark_graph(observed,&c);CHECK(!c.failed&&c.marked[data.array-1]);}
static Value previous_struct;
static void leaf_checks(const Value*real){
 GscRuntime *r=malloc(sizeof(*r));CHECK(r);memcpy(r,observed,sizeof(*r));r->executing_task=NULL;
 Value a=*real,b=*real,out,before;Expr e={0};e.kind=E_BINARY;e.op=T_EQ;
 CHECK(object_reference_compare(r,T_EQ,&a,&b,0,&out)&&out.kind==V_NUMBER&&out.integer&&out.number==1);
 b.object=2;CHECK(struct_value_valid(r,&b)&&object_reference_compare(r,T_NE,&a,&b,0,&out)&&out.number==1);
 Value ent={0};ent.kind=V_ENTITY;ent.entity=archive_trial_owner;
 CHECK(r->event_payloads_enabled&&object_reference_compare(r,T_EQ,&a,&ent,0,&out)&&out.number==0);
 CHECK(object_reference_compare(r,T_NE,&ent,&a,0,&out)&&out.number==1);
 CHECK(results_operator(r,&e,ent,ent,0,&out)&&out.number==1);b=ent;b.entity.generation++;
 CHECK(results_operator(r,&e,ent,b,0,&out)&&out.number==0);b=ent;b.entity.epoch++;
 CHECK(results_operator(r,&e,ent,b,0,&out)&&out.number==0);
 /* Evaluate the actual parser-produced a==b expression through the
  * classic producer, using a local Frame with genuine issued Values. */
 Frame f={0};f.fn=-1;int expr=-1;
 for(int n=0;n<r->program->func_count;n++)if(!strcmp(r->program->funcs[n].name,"consume")){f.fn=n;break;}
 CHECK(f.fn>=0);Func*fn=r->program->funcs+f.fn;
 for(int n=fn->expr_start;n<fn->expr_end;n++){Expr*x=r->program->expr+n;if(x->kind==E_BINARY&&x->op==T_EQ&&r->program->expr[x->a].kind==E_VAR&&r->program->expr[x->b].kind==E_VAR&&!strcmp(r->program->expr[x->a].name,"a")&&!strcmp(r->program->expr[x->b].name,"b")){expr=n;break;}}
 CHECK(expr>=0);f.classic=calloc(1,sizeof(*f.classic));CHECK(f.classic);f.local_count=2;
 strcpy(f.classic->locals[0].name,"a");strcpy(f.classic->locals[1].name,"b");
 f.classic->locals[0].value=a;f.classic->locals[1].value=a;
 CHECK(eval(r,&f,expr,0,&out,0)&&out.number==1);f.classic->locals[1].value.object=2;
 CHECK(eval(r,&f,expr,0,&out,0)&&out.number==0);
 f.classic->locals[1].value=ent;CHECK(eval(r,&f,expr,0,&out,0)&&out.number==0);
 scalar_integer(&f.classic->locals[0].value,37);scalar_integer(&f.classic->locals[1].value,37);
 CHECK(eval(r,&f,expr,0,&out,0)&&out.number==1);CHECK(results_operator(r,&e,f.classic->locals[0].value,f.classic->locals[1].value,0,&out)&&out.number==1);
 free(f.classic);
 if(previous_struct.kind==V_STRUCT){CHECK(previous_struct.object==a.object&&previous_struct.object_token!=a.object_token);CHECK(!object_reference_compare(r,T_EQ,&a,&previous_struct,0,&out)&&r->error[0]);r->error[0]=0;}
 previous_struct=a;
 puts("COMPARE classic_parser_expression=PASS scalar_regression=PASS prior_Runtime_same_ID_refused=PASS");
 /* Each refusal gets a fresh error buffer, in this non-owning leaf copy. */
 for(int n=0;n<9;n++){
  b=a;int op=T_EQ;r->error[0]=0;
  switch(n){case 0:b.object=0;break;case 1:b.object=(uint32_t)r->struct_count+1;break;case 2:b.object_token=0;break;case 3:b.object_token++;break;
   case 4:b.kind=V_ARRAY;break;case 5:b.kind=V_FUNCTION;break;case 6:b.kind=V_NUMBER;break;case 7:op=T_AND;break;case 8:b=ent;b.entity.generation=0;break;}
  memset(&out,0x5a,sizeof(out));before=out;CHECK(!object_reference_compare(r,op,&a,&b,0,&out)&&r->error[0]&&!memcmp(&out,&before,sizeof(out)));
 }
 free(r);puts("COMPARE leaf actual_structs=2 alias_distinct=PASS cross_namespace=PASS entity_epoch_generation=PASS malformed_foreign_token_operator_type_refusals=9");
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
#ifndef TEST_STRUCT_ARCHIVE
 if(selected){CHECK(!ok&&!session_vm(active)&&!r243_time_root_find(t.vm)&&checkpoints==1&&archive_allocations==0);CHECK(gsc_session_destroy(active,t.why,sizeof(t.why)));active=NULL;observed=NULL;puts("STRUCT baseline selected refused before archive allocation=0");return;}
#endif
 if(scenario==3||scenario==4){CHECK(!ok&&!session_vm(active)&&!r243_time_root_find(t.vm));if(scenario==3)CHECK(allocation_faults==1&&archive_allocations==1);else CHECK(reentered==1);CHECK(gsc_session_destroy(active,t.why,sizeof(t.why)));active=NULL;observed=NULL;printf("STRUCT fault=%d terminal_release=PASS\n",scenario);return;}
 if(!ok)fprintf(stderr,"struct start: %s\n",t.why);CHECK(ok&&source_task&&source_task->serial==source_birth&&checkpoints==1&&!t.count);
 Value owner=level_field("ref");CHECK(owner.kind==V_STRUCT&&struct_value_valid(observed,&owner)&&owner.object==1&&owner.object_token==observed->array_token);data_roots(2);
 if(selected>=0){
 int archived=source_task->wait_archive!=NULL;CHECK(selected?(scenario==6?!archived&&source_task->stack:archived&&!source_task->stack):!archived&&source_task->stack);StackValue cell=archived?source_task->wait_archive->values[0]:source_task->stack->values[0];CHECK(cell.kind==V_STRUCT&&cell.u.reference.id==owner.object&&cell.u.reference.token==owner.object_token);
 if(last_struct.kind==V_STRUCT)CHECK(last_struct.u.reference.id==cell.u.reference.id&&last_struct.u.reference.token!=cell.u.reference.token&&!stack_wait_archive_value_valid(observed,&last_struct));last_struct=cell;
#ifdef TEST_STRUCT_ARCHIVE
 CHECK(stack_wait_archive_value_valid(observed,&cell));StackValue bad=cell;bad.u.reference.token++;CHECK(!stack_wait_archive_value_valid(observed,&bad));bad=cell;bad.u.reference.id=0;CHECK(!stack_wait_archive_value_valid(observed,&bad));bad=cell;bad.u.reference.id=observed->struct_count+1;CHECK(!stack_wait_archive_value_valid(observed,&bad));
#endif
 if(archived){CHECK(source_task->wait_archive&&!source_task->stack&&source_task->wait_archive->count==2&&source_task->wait_archive->held==2);archive_array_visits=0;CHECK(stack_wait_archive_handles(observed,count_archive_array,NULL)&&archive_array_visits==0);}
 }
 if(scenario==2){CHECK(gsc_session_notify(active,active_id,"cancel",t.why,sizeof(t.why)));frame(&t,1050);frame(&t,1100);CHECK(source_task->status==TASK_DEAD&&!source_task->wait_archive&&source_task->retained_archive_refs==0);data_roots(2);}
 else if(scenario!=5){if(scenario==6)CHECK(gsc_session_notify(active,active_id,"go",t.why,sizeof(t.why)));frame(&t,1050);frame(&t,1100);int expected[]={88,89,91,92,90,402,401,401};CHECK(t.count==8);for(int n=0;n<8;n++)CHECK(t.output[n]==expected[n]);data_roots(1);CHECK(level_field("saved").array!=observed->state_fields[state_field_index(observed,&owner,"data")].value.array);}
 leaf_checks(&owner);GscRuntime*old=t.vm;CHECK(gsc_session_destroy(active,t.why,sizeof(t.why))&&!r243_time_root_find(old)&&reads==releases);active=NULL;observed=NULL;printf("STRUCT selected=%d scenario=%d identity_alias=PASS field_GC_COW=PASS owner_token=PASS roots_released=PASS\n",selected,scenario);
#undef S
}
int main(void){setvbuf(stdout,NULL,_IONBF,0);run(0,0);
#ifdef TEST_STRUCT_ARCHIVE
 run(1,0);run(-1,0);puts("PASS struct_compare Sessions=3");
#else
 puts("UNEXPECTED baseline equality success");return 2;
#endif
 CHECK(!r243_time_root_registry);return 0;}
