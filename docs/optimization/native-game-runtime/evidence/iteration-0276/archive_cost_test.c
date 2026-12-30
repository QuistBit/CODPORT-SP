#include <stdlib.h>
#include <stdint.h>
static uint64_t measured_alloc_calls,measured_alloc_bytes;
static void before_refusal(void);static void maybe_reenter(void);
static int scenario,archive_failures,fault_observed,reentry_fired,restore_fail_counter;static size_t refuse_size;
static void *root_alloc(size_t n,size_t bytes){++measured_alloc_calls;measured_alloc_bytes+=(uint64_t)n*bytes;if(refuse_size&&n==1&&bytes==refuse_size){before_refusal();refuse_size=0;++archive_failures;return NULL;}if(restore_fail_counter&&!--restore_fail_counter)return NULL;return calloc(n,bytes);}
#define GSC_RUNTIME_CALLOC root_alloc
#include "gsc_fixture.c"
#include "archive_trial.inc"
#include "gsc_session.h"
extern GscSession*session_factory(const GscSessionHost*,const GscEntityHost*,const GscEntityAccessHost*,const GscEntityControlHost*,const GscSessionConsoleHost*,char*,size_t);
extern GscRuntime*session_vm(GscSession*);
extern const char*session_root_name(unsigned);
static int desired_depth=2,quiet;
static uint64_t snapshot_count,child_bytes_sum,peak_execution_bytes;
static size_t sampled_child_bytes,sampled_capacity,sampled_unused,sampled_depth,sampled_cells;
static int bench_printf(const char*fmt,...){if(quiet)return 0;va_list args;va_start(args,fmt);int n=vprintf(fmt,args);va_end(args);return n;}
static int bench_puts(const char*s){return quiet?0:puts(s);}
#define printf bench_printf
#define puts bench_puts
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
static int resolve(void*,const GscEntityRef*,GscEntityExecutionCertificate*,char*,size_t);
static int init_return(void*u,const GscActorInitReturnRequest*q,char*why,size_t cap,int(*current)(void*),void*ctx){(void)u;(void)q;(void)why;(void)cap;(void)current;(void)ctx;UNUSED_FAIL();}
static int select_main(void*u,const GscActorControllerRequest*q,GscActorControllerSelection*out,char*why,size_t cap,int(*current)(void*),void*ctx){(void)u;(void)q;(void)out;(void)why;(void)cap;(void)current;(void)ctx;UNUSED_FAIL();}
static unsigned role_steps;
static int step(void*u,const GscActorControllerRequest*q,const GscActorControllerAnimationServices*api,char*why,size_t cap,int(*current)(void*),void*ctx){(void)u;(void)why;(void)cap;CHECK(q->locomotion_source==1&&current(ctx)&&api&&api->current(api->context));CHECK(api->run_current(api->context));++role_steps;return current(ctx)&&api->current(api->context);}
static int update(void*u,const GscActorControllerRequest*q,int*out,char*why,size_t cap,int(*current)(void*),void*ctx){(void)u;(void)q;(void)out;(void)why;(void)cap;(void)current;(void)ctx;UNUSED_FAIL();}
static GscAnimationCatalog *catalog(const char*name){char path[80],why[384];snprintf(path,sizeof(path),"%s.atr",name);FILE*f=fopen(path,"rb");CHECK(f&&!fseek(f,0,SEEK_END));long bytes=ftell(f);CHECK(bytes>0&&!fseek(f,0,SEEK_SET));void*raw=malloc((size_t)bytes);CHECK(raw&&fread(raw,1,(size_t)bytes,f)==(size_t)bytes&&!fclose(f));GscAnimationCatalog*c=gsc_animation_catalog_parse(name,raw,(size_t)bytes,why,sizeof(why));if(!c)fprintf(stderr,"catalog: %s\n",why);CHECK(c);free(raw);return c;}
static const GscMapExecutionCertificate map={77,map_current};

static GscSession *active;static uint64_t active_id;static GscEntityExecutionCertificate actor;static unsigned committed,prepared,reads,releases,selects,cleanup0,cleanup1;static uint64_t selection;static int selected_profile,expect_separate,observed_refs;
static int actor_current(const GscEntityRef*e,uint64_t serial){return map_live&&committed&&serial==9&&archive_trial_validate(NULL,e);}
static unsigned resolved;
static int resolve(void*u,const GscEntityRef*e,GscEntityExecutionCertificate*out,char*why,size_t cap){(void)u;(void)why;(void)cap;CHECK(state_ref_equal(e,&actor.owner)&&actor_current(e,actor.serial));*out=actor;++resolved;return 1;}
static int roots_current(void*u,uint64_t epoch,uint64_t receipt){(void)u;return epoch==1&&receipt==77&&map_live;}
static int commit(void*u,const GscEntityScriptEntry*e,char*why,size_t cap){(void)u;(void)why;(void)cap;CHECK(archive_trial_validate(NULL,&e->entity)&&!strcmp(e->module,"aitype/probe")&&!strcmp(e->function,"main")&&!committed);committed=1;return 1;}
static int prepare_actor(void*u,const GscEntityScriptEntry*e,GscEntityExecutionCertificate*out,char*why,size_t cap){(void)u;(void)why;(void)cap;CHECK(committed&&archive_trial_validate(NULL,&e->entity));actor.owner=e->entity;actor.serial=9;actor.current=actor_current;*out=actor;++prepared;return 1;}
static int bootstrap_run(void*u,const GscActorBootstrapServices*api,char*why,size_t cap){(void)u;CHECK(api&&api->current(api->context));GscEntityHookBootstrapEntry root={0};GscEntityHookBootstrapResult result={0};root.kind=GSC_HOOK_ROOT_GLOBAL;root.map_certificate=map;strcpy(root.module,"maps/session_probe");strcpy(root.function,"seed");if(!api->start_entity_hooks(api->context,&root,1,NULL,&result,why,cap))return 0;CHECK(result.attempted==1&&result.runs[0].status==GSC_ENTITY_ENTRY_RETURNED);GscPreparedEntityEntry entry={0};entry.entry.entity=archive_trial_owner;strcpy(entry.entry.module,"aitype/probe");strcpy(entry.entry.function,"main");GscPreparedEntityEntryHost native={NULL,commit,prepare_actor};GscPreparedEntityEntryRun run={0};CHECK(api->execute_prepared_entity_entry(api->context,&entry,&native,&run,why,cap)&&run.stage==GSC_PREPARED_ENTRY_ENTERED&&run.entry.status==GSC_ENTITY_ENTRY_RETURNED);return api->current(api->context);}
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

static int match_mode,reenter_next;static uint64_t previous_root;
static int expected_archive(void){
#ifdef TEST_OWNED_EVENT_ARCHIVE
 return selected_profile>0;
#else
 return 0;
#endif
}static char event_source[8192];
static int read_source(void*u,const char*path,GscSessionSource*out,char*why,size_t cap){(void)u;const char*text=NULL;static char registration[64][120];
 if(!strcmp(path,"maps/session_probe.gsc"))text=event_source;
 else if(!strcmp(path,"aitype/probe.gsc"))text="main(){level.constructed=level.seed+1;}precache(){level.owned_precache=1;}spawner(){level.owned_spawner=1;}";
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

static Task *root_parent,*child_task;static uint64_t parent_serial,child_serial,time_root;static StackTask*parent_stack;static Value*parent_result;static unsigned recycled;
static Frame*registered_frame;static StackLocalFrame*registered_locals;static uint64_t registered_allocation;static int registered_pc,registered_index;static Value captured_filters[GSC_EVENT_PAYLOAD_CAPACITY];
static void before_refusal(void){CHECK(scenario==9&&observed->executing_task==root_parent&&root_parent->serial==parent_serial&&root_parent->stack==parent_stack&&!root_parent->host_entry_pins&&!observed->r243_thread_start_depth&&child_task&&child_task->status==TASK_EVENT&&!child_task->host_entry_pins&&!child_task->initial_thread_result&&child_task->stack&&child_task->stack->count==3&&!child_task->wait_archive&&!child_task->retained_archive_refs&&r237_owner_current(observed,time_root)&&observed->owned_wait_delivery_enabled);++fault_observed;}
static void maybe_reenter(void){if(reenter_next){char why[512];reenter_next=0;++reentry_fired;CHECK(active&&!gsc_session_notify(active,active_id,"forbidden_reentry",why,sizeof(why)));}}
static int event_record(void*u,const GscEntityRef*e,const float in[3],char*why,size_t cap){
 Task*t=observed->executing_task;int tag=(int)in[0];CHECK(t&&task_member(observed,t)&&r243_time_root_required(observed)&&r237_owner_current(observed,r237_owner_stamp(observed)));
 if(tag==1){CHECK(!root_parent&&!t->host_entry_pins&&!observed->r243_thread_start_depth);root_parent=t;parent_serial=t->serial;parent_stack=t->stack;time_root=r237_owner_stamp(observed);CHECK(time_root&&r243_time_root_find(observed));}
 if(tag==7){CHECK(t!=root_parent&&root_parent->serial==parent_serial&&root_parent->host_entry_pins==1&&root_parent->stack==parent_stack&&t->host_entry_pins==1&&t->initial_thread_result&&observed->r243_thread_start_depth==1);child_task=t;child_serial=t->serial;parent_result=t->initial_thread_result;}
 if(tag==9){CHECK(t==child_task&&t->serial==child_serial&&t->depth==desired_depth+1&&t->stack&&!t->r237_enqueued&&!t->r237_insertion&&!t->r243_time_root_incarnation);if(scenario==2)CHECK(!t->host_entry_pins&&!t->initial_thread_result&&!observed->r243_thread_start_depth);else CHECK(t->host_entry_pins==1&&t->initial_thread_result==parent_result&&observed->r243_thread_start_depth==1);}
 if(tag==20||tag==21){CHECK(t==root_parent&&t->serial==parent_serial&&t->stack==parent_stack&&!t->host_entry_pins&&!observed->r243_thread_start_depth);CHECK(child_task&&!child_task->host_entry_pins&&!child_task->initial_thread_result);if(scenario!=2)CHECK(child_task->status==TASK_EVENT&&!child_task->r237_enqueued&&!child_task->r243_time_root_incarnation&&(expected_archive()?(child_task->wait_archive&&!child_task->stack):(!child_task->wait_archive&&child_task->stack)));}
 if(tag==30){CHECK(t==root_parent&&t->serial!=parent_serial&&t->host_entry_pins==1&&observed->r243_thread_start_depth==1&&r237_owner_stamp(observed)==time_root);++recycled;}
 return archive_trial_record(u,e,in,why,cap);
}
static int select_cleanup(void*u,const GscActorControllerRequest*q,GscActorControllerSelection*out,char*why,size_t cap,int(*current)(void*),void*ctx,const GscMainReplacementService*service){(void)u;(void)q;(void)out;(void)why;(void)cap;(void)current;(void)ctx;(void)service;UNUSED_FAIL();}
static int frame(Trial*t,int host){uint64_t gen;return gsc_session_r237_frame_begin(active,active_id,host,&gen,t->why,sizeof(t->why))&&gsc_session_r237_run_current_bucket(active,active_id,gen,t->why,sizeof(t->why))&&gsc_session_r237_advance_exclusive(active,active_id,gen,t->why,sizeof(t->why));}
static Value local(const char*name){Frame*f=registered_frame;CHECK(f);int i=frame_local_find55(f,name,0);Value v={0};CHECK(i>=0&&frame_local_read(observed,f,i,&v));return v;}
static void pending(void){
 Task*t=child_task;CHECK(t&&t->serial==child_serial&&t->status==TASK_EVENT&&t->depth==desired_depth&&!t->host_entry_pins&&!t->initial_thread_result&&!t->results&&(expected_archive()?(t->wait_archive&&!t->stack&&t->retained_archive_refs==1&&t->wait_archive->count==3&&t->wait_archive->time_root==time_root&&!t->wait_archive->event_delivered):(!t->wait_archive&&!t->retained_archive_refs&&t->stack&&t->stack->count==3))&&!t->retained_owner_refs&&!t->r237_enqueued&&!t->r237_insertion&&!t->r243_time_root_incarnation&&t->map_certificate.receipt==77&&r237_owner_stamp(observed)==time_root&&time_root&&r237_owner_current(observed,time_root));
 CHECK(observed->owned_wait_delivery_enabled&&!observed->frame_cadence_enabled&&t->event_scope==EVENT_ENTITY&&state_ref_equal(&t->event_owner,&actor.owner)&&!strcmp(t->event,"go")&&t->event_match_active==match_mode&&t->event_filter_count==(match_mode?2:0)&&t->event_count==(match_mode?0:3));
 registered_index=t->event_frame;registered_frame=&t->frames[registered_index];registered_locals=registered_frame->compact;registered_allocation=registered_frame->allocation;registered_pc=expected_archive()?t->wait_archive->frames[t->event_frame].pc:t->stack->frames[t->event_frame].pc;CHECK(previous_root!=time_root&&(!previous_root||!r237_owner_current(observed,previous_root)));CHECK(registered_locals&&registered_allocation);
 Value p=local("payload"),text=local("text"),m=local("missing");CHECK(p.kind==V_NUMBER&&p.number==17&&text.kind==V_STRING&&!strcmp(text.str,"old")&&m.kind==V_NUMBER&&m.number==19);memcpy(captured_filters,t->event_filters,sizeof(captured_filters));
 size_t child_bytes=expected_archive()?t->wait_archive->bytes:sizeof(StackTask)+(size_t)t->stack->capacity*sizeof(StackValue);
 sampled_child_bytes=child_bytes;sampled_capacity=t->stack?(size_t)t->stack->capacity:0;sampled_depth=(size_t)t->depth;sampled_cells=3;
 sampled_unused=(MAX_FRAMES-t->depth)*(sizeof(StackFrame)+sizeof(((StackWaitArchive*)0)->owners[0]));
 uint64_t total=0;for(int z=0;z<observed->task_count;z++){Task*q=task_at(observed,z);if(q->stack)total+=sizeof(StackTask)+(uint64_t)q->stack->capacity*sizeof(StackValue);}
 for(StackWaitArchive*a=observed->stack_wait_archives;a;a=a->next)total+=a->bytes;
 if(total>peak_execution_bytes)peak_execution_bytes=total;++snapshot_count;child_bytes_sum+=child_bytes;
 printf("PHYSICAL pending match=%d profile=%d root=%llu ambient_current=1 row_root=0 insertion=0 enqueued=0 map=77 live_stack=%d archive=%d parent_slot_reused=%u\n",match_mode,selected_profile,(unsigned long long)time_root,t->stack!=NULL,t->wait_archive!=NULL,recycled);
}
static void delivered(void){Task*t=child_task;CHECK(t->serial==child_serial&&t->status==TASK_READY&&t->r237_enqueued&&t->r237_insertion&&t->r243_time_root_incarnation==time_root&&t->wake_ms==r237_bucket(observed)&&(expected_archive()?(t->wait_archive&&!t->stack&&t->retained_archive_refs==1&&t->wait_archive->time_root==time_root&&t->wait_archive->event_delivered&&t->wait_archive->insertion==t->r237_insertion):(!t->wait_archive&&t->stack))&&!t->event_match_active&&!t->event_filter_count);CHECK(&t->frames[registered_index]==registered_frame&&registered_frame->compact==registered_locals&&registered_frame->allocation==registered_allocation&&(expected_archive()?t->wait_archive->frames[registered_index].pc:t->stack->frames[registered_index].pc)==registered_pc);
 CHECK(t->event_scope==EVENT_LEVEL&&!t->event[0]&&!t->event_frame&&!t->event_count&&!t->event_struct_id&&t->initial_self.kind==V_ENTITY&&state_ref_equal(&t->initial_self.entity,&actor.owner)&&t->certificate.serial==actor.serial&&state_ref_equal(&t->certificate.owner,&actor.owner)&&t->map_certificate.receipt==77&&registered_frame->self.kind==V_ENTITY&&state_ref_equal(&registered_frame->self.entity,&actor.owner));puts("OWNED consumed_registration=1 original_Task_Frame_self_map_certificate_preserved=PASS");
 Value p=local("payload"),text=local("text"),m=local("missing");if(match_mode)CHECK(p.kind==V_NUMBER&&p.number==17&&text.kind==V_STRING&&!strcmp(text.str,"old")&&m.kind==V_NUMBER&&m.number==19);else CHECK(p.kind==V_NUMBER&&p.number==67&&text.kind==V_STRING&&!strcmp(text.str,"ok")&&m.kind==V_UNDEFINED);
 printf("PHYSICAL delivered match=%d root=%llu row_root=%llu insertion=%llu READY=1 same_Frame=1 no_execution=1 filters_consumed=1\n",match_mode,(unsigned long long)time_root,(unsigned long long)t->r243_time_root_incarnation,(unsigned long long)t->r237_insertion);
}
static int array_zero(GscRuntime*r){Value level={0};level.kind=V_LEVEL;int i=state_field_index(r,&level,"saved");CHECK(i>=0);Value v=r->state_fields[i].value;CHECK(v.kind==V_ARRAY);for(i=0;i<r->array_entry_count;i++){ArrayEntry*e=r->array_entries+i;if(e->owner==(int)v.array&&e->key.kind==V_NUMBER&&e->key.number==0)return(int)e->value.number;}CHECK(0);return 0;}
static void run(int selected,int matching,int mode){
 scenario=mode;match_mode=matching;selected_profile=selected;root_parent=child_task=NULL;parent_stack=NULL;parent_result=NULL;recycled=0;reentry_fired=reenter_next=archive_failures=fault_observed=restore_fail_counter=0;resolved=0;registered_frame=NULL;refuse_size=0;Trial t={0};map_live=1;committed=prepared=reads=releases=selects=cleanup0=cleanup1=role_steps=0;selection=0;observed_refs=0;observed=NULL;actor_services=0;
 int n=snprintf(event_source,sizeof(event_source),"main(){level endon(\"root_stop\");report(1);a=[];a[0]=41;level.saved=a;thread mutator();e=getent(\"probe\",\"targetname\");v=e thread child(a);if(isdefined(v))report(901);else report(20);report(21);}seed(){level.seed=31;}child(a){level endon(\"children_stop\");report(7);%s consume(%s(),a,a,::id);wait .10;}wait_leaf(){report(9);%s payload=17;text=\"old\";missing=19;%s return 67;}mutator(){wait .05;level.saved[0]=402;z=thread recycle();report(26+z);}recycle(){report(30);return 5;}consume(v,a,b,fn){report(a[0]);report(b[0]);report(v);report([[fn]](v));}id(v){return v+1;}report(v){ent=getent(\"probe\",\"targetname\");ent setorigin((v,0,0));}",mode==2?"wait .05;":"",desired_depth>2?"hop0":"wait_leaf",mode==1?"level notify(\"root_stop\");":"",matching?"self waittillmatch(\"go\",\"ok\",67);":"self waittill(\"go\",payload,text,missing);");CHECK(n>0&&n<sizeof(event_source));for(int k=0;k<desired_depth-2;k++){int added=k==desired_depth-3?snprintf(event_source+n,sizeof(event_source)-n,"hop%d(){return wait_leaf();}",k):snprintf(event_source+n,sizeof(event_source)-n,"hop%d(){return hop%d();}",k,k+1);CHECK(added>0&&(size_t)added<sizeof(event_source)-n);n+=added;}
 GscSessionHost host={1,NULL,read_source,release_source,fog_session};GscEntityHost entities={&t,archive_trial_lookup,archive_trial_record,archive_trial_validate};GscEntityAccessHost access={NULL,setmodel,getvec,getvec,setvec};GscEntityControlHost controls={0};controls.user=&t;controls.setorigin=event_record;GscSessionConsoleHost console={NULL,console_gate,console_emit,console_emit};active=session_factory(&host,&entities,&access,&controls,&console,t.why,sizeof(t.why));CHECK(active);
#define S(x) do{if(!(x)){fprintf(stderr,"Session setup %s: %s\n",#x,t.why);exit(1);}}while(0)
 GscPlayerNativeHost player_host={NULL,player};S(gsc_session_select_r198_execution(active,&player_host,t.why,sizeof(t.why)));
 GscSessionActorBootstrapHost boot={0};boot.module_count=1;strcpy(boot.module_roots[0],"aitype/probe");boot.placed_count=1;boot.placed[0]=archive_trial_owner;boot.map_certificate=map;boot.access=access;boot.fields=(GscEntityFieldHost){NULL,classify,field_read,field_write};boot.methods=(GscEntityMethodHost){NULL,method};boot.attachments=(GscAttachmentQueryHost){NULL,attachment};boot.spawner_team=(GscSpawnerTeamMethodHost){NULL,team_valid,team_set};boot.run=bootstrap_run;GscSessionActorProgramPlan plan={0};plan.epoch=1;plan.receipt=77;plan.current=roots_current;plan.module_count=1;strcpy(plan.module_roots[0],"aitype/probe");S(gsc_session_select_actor_program(active,&plan,t.why,sizeof(t.why)));S(gsc_session_select_owned_wait_delivery(active,t.why,sizeof(t.why)));
 GscSessionScriptRootsPlan roots={1,77,NULL,roots_current,"session_probe"};S(gsc_session_select_script_roots(active,&roots,t.why,sizeof(t.why)));
 GscSessionTurretAnimationSelection trees={0};trees.map_certificate=map;trees.host=(GscTurretAnimationHost){NULL,animation_validate,turret};unsigned char*h=raw("generic_human.atr",&trees.catalogs[0].atr_size),*m=raw("mg42.atr",&trees.catalogs[1].atr_size);trees.catalogs[0].atr_bytes=h;trees.catalogs[1].atr_bytes=m;S(gsc_session_select_r232_turret_animations(active,&trees,t.why,sizeof(t.why)));free(h);free(m);
 GscActorAnimationHost ah={NULL,animation_validate,animation};GscActorScriptStateHost sh={NULL,tracking,field_read};GscActorScriptedPrefixHost ph={NULL,prefix};GscActorScriptedStartHost st={NULL,start};GscThreadEntityAuthorityHost th={NULL,resolve};GscActorScriptedControllerHost ch={NULL,init_return,select_main,step,update};
 S(gsc_session_select_r232_function_admission(active,t.why,sizeof(t.why)));S(gsc_session_select_r232_actor_animations(active,&ah,t.why,sizeof(t.why)));S(gsc_session_select_r237_frame_buckets(active,t.why,sizeof(t.why)));S(gsc_session_select_r243_thread_start(active,t.why,sizeof(t.why)));S(gsc_session_select_r243_thread_entities(active,&th,t.why,sizeof(t.why)));S(gsc_session_select_r243_script_state(active,&sh,t.why,sizeof(t.why)));S(gsc_session_select_r243_scripted_init_dependency(active,t.why,sizeof(t.why)));S(gsc_session_select_r243_scripted_prefix(active,&ph,t.why,sizeof(t.why)));S(gsc_session_select_r243_scripted_start(active,&st,t.why,sizeof(t.why)));S(gsc_session_select_r243_controller_with_cleanup(active,&ch,select_cleanup,t.why,sizeof(t.why)));S(gsc_session_select_sparse_numeric_arrays(active,t.why,sizeof(t.why)));S(gsc_session_select_r238_array_value_cow(active,t.why,sizeof(t.why)));
 S(gsc_session_prepare_program(active,"maps/session_probe.gsc",1,&active_id,t.why,sizeof(t.why)));S(gsc_session_admit_actor_bootstrap(active,active_id,&boot,t.why,sizeof(t.why)));S(gsc_session_prepare_runtime(active,active_id,t.why,sizeof(t.why)));t.vm=observed=session_vm(active);CHECK(t.vm);S(gsc_session_select_stack_vm(active,active_id,t.why,sizeof(t.why)));if(selected){CHECK(stack_wait_queue_select(t.vm));
#ifdef TEST_OWNED_EVENT_ARCHIVE
CHECK(stack_event_queue_select(t.vm)&&t.vm->stack_wait_queue_enabled==(STACK_WAIT_QUEUE_TIMED|STACK_WAIT_QUEUE_EVENTS));
#else
CHECK(!stack_event_queue_select(t.vm)&&t.vm->stack_wait_queue_enabled==STACK_WAIT_QUEUE_TIMED&&!t.vm->error[0]);
#endif
}
 if(scenario==9)refuse_size=sizeof(StackWaitArchive)+3*sizeof(StackValue);
 int ok=gsc_session_start(active,active_id,1000,t.why,sizeof(t.why));if(scenario==9){CHECK(!ok&&archive_failures==1&&fault_observed==1&&!session_vm(active)&&!r243_time_root_find(observed));S(gsc_session_destroy(active,t.why,sizeof(t.why)));active=NULL;observed=NULL;puts("PASS owned_event capture_OOM unchanged_parent_child terminal_cleanup");return;}if(!ok)fprintf(stderr,"physical event start: %s\n",t.why);CHECK(ok&&root_parent&&child_task&&root_parent->status==TASK_DEAD&&committed==1&&prepared==1&&reads==releases&&!actor_services&&resolved>=1&&!selects&&!role_steps&&r237_owner_stamp(observed)==time_root);
 GscRuntime*retired=observed;
 if(scenario==2){CHECK(child_task->status==TASK_SLEEP&&child_task->wake_ms==50&&child_task->r237_enqueued&&child_task->r243_time_root_incarnation==time_root);CHECK(selected?(child_task->wait_archive&&!child_task->stack):(!child_task->wait_archive&&child_task->stack));}
 else pending();
 if(scenario==3){S(gsc_session_notify(active,active_id,"children_stop",t.why,sizeof(t.why)));CHECK(child_task->status==TASK_DEAD&&!child_task->stack&&!child_task->wait_archive&&!child_task->retained_archive_refs);}
 else if(scenario==4){uint64_t gen;map_live=0;CHECK(!gsc_session_r237_frame_begin(active,active_id,1050,&gen,t.why,sizeof(t.why))&&!session_vm(active)&&!r243_time_root_find(retired));}
 else if(scenario==5){int awake=-1;GscEventValue p[2]={{0}};p[0].kind=GSC_EVENT_STRING;strcpy(p[0].string,"ok");p[1].kind=GSC_EVENT_NUMBER;p[1].number=67;reenter_next=1;CHECK(!gsc_session_notify_entity_with_payload(active,active_id,&actor.owner,"go",p,2,&awake,t.why,sizeof(t.why))&&reentry_fired==1&&!session_vm(active)&&!r243_time_root_find(retired));}
 else if(scenario!=6){
  S(frame(&t,1050));S(frame(&t,1100));CHECK(array_zero(observed)==402&&recycled==1&&root_parent->serial!=parent_serial&&r237_owner_stamp(observed)==time_root);pending();int before=t.count;
  GscEventValue values[3]={{0}};if(matching){values[0].kind=GSC_EVENT_STRING;strcpy(values[0].string,"ok");values[1].kind=GSC_EVENT_NUMBER;values[1].number=67;}else{values[0].kind=GSC_EVENT_NUMBER;values[0].number=67;values[1].kind=GSC_EVENT_STRING;strcpy(values[1].string,"ok");}int awake=-1;
  S(gsc_session_notify_entity_with_payload(active,active_id,&actor.owner,"unrelated",values,2,&awake,t.why,sizeof(t.why)));CHECK(!awake&&t.count==before);
  if(matching){for(int k=0;k<4;k++){GscEventValue bad[3];memcpy(bad,values,sizeof(bad));int sent=2;if(k==0)sent=1;else if(k==1)sent=3;else if(k==2)strcpy(bad[0].string,"wrong");else bad[1].number=68;S(gsc_session_notify_entity_with_payload(active,active_id,&actor.owner,"go",bad,sent,&awake,t.why,sizeof(t.why)));CHECK(!awake&&child_task->status==TASK_EVENT&&!child_task->r237_enqueued&&!child_task->r243_time_root_incarnation&&!memcmp(captured_filters,child_task->event_filters,sizeof(captured_filters))&&t.count==before);}}
  S(gsc_session_notify_entity_with_payload(active,active_id,&actor.owner,"go",values,2,&awake,t.why,sizeof(t.why)));CHECK(awake==1&&t.count==before);delivered();if(scenario==7||scenario==8){uint64_t gen;S(gsc_session_r237_frame_begin(active,active_id,1150,&gen,t.why,sizeof(t.why)));StackWaitArchive*arc=child_task->wait_archive;uint64_t insertion=child_task->r237_insertion;CHECK(arc&&arc->time_root==time_root&&arc->event_delivered);restore_fail_counter=scenario-6;CHECK(!gsc_r237_run_current_bucket(observed,gen));restore_fail_counter=0;CHECK(t.count==before&&child_task->wait_archive==arc&&!child_task->stack&&child_task->r237_enqueued&&child_task->r237_insertion==insertion&&child_task->r243_time_root_incarnation==time_root&&child_task->retained_archive_refs==1);delivered();observed->error[0]=0;S(gsc_session_r237_run_current_bucket(active,active_id,gen,t.why,sizeof(t.why)));S(gsc_session_r237_advance_exclusive(active,active_id,gen,t.why,sizeof(t.why)));puts("OWNED restore_OOM consumed_registration_same_Frame_root_queue retry=PASS");}else S(frame(&t,1150));CHECK(t.count==before+4);int expected[]={41,41,67,68};for(int k=0;k<4;k++)archive_trial_expect(&t,before+k,expected[k]);CHECK(child_task->status==TASK_SLEEP&&child_task->r237_enqueued&&child_task->r243_time_root_incarnation==time_root);CHECK(selected?(child_task->wait_archive&&!child_task->stack):(!child_task->wait_archive&&child_task->stack));
 }
 S(gsc_session_destroy(active,t.why,sizeof(t.why)));CHECK(!r243_time_root_find(retired));previous_root=time_root;active=NULL;observed=NULL;printf("PHYSICAL profile=%d match=%d scenario=%d owned_event_transport=PASS destroy_release=PASS\n",selected,matching,mode);
#undef S
}

static uint64_t file_ticks(FILETIME t){return ((uint64_t)t.dwHighDateTime<<32)|t.dwLowDateTime;}
int main(int argc,char**argv){setvbuf(stdout,NULL,_IONBF,0);CHECK(argc==4);int profile=atoi(argv[1]);desired_depth=atoi(argv[2]);int count=atoi(argv[3]);CHECK((profile==0||profile==1)&&desired_depth>=2&&desired_depth<=MAX_FRAMES-2&&count>=1&&count<=1000);quiet=1;
 for(int n=0;n<2;n++)run(profile,0,0);
 measured_alloc_calls=measured_alloc_bytes=snapshot_count=child_bytes_sum=peak_execution_bytes=0;
 FILETIME c,e,k0,u0,k1,u1;LARGE_INTEGER f,beg,end;CHECK(QueryPerformanceFrequency(&f)&&GetProcessTimes(GetCurrentProcess(),&c,&e,&k0,&u0)&&QueryPerformanceCounter(&beg));
 for(int n=0;n<count;n++)run(profile,0,0);
 CHECK(QueryPerformanceCounter(&end)&&GetProcessTimes(GetCurrentProcess(),&c,&e,&k1,&u1)&&!r243_time_root_registry&&snapshot_count==(uint64_t)count*2);
 double wall=(double)(end.QuadPart-beg.QuadPart)/f.QuadPart,cpu=(double)(file_ticks(k1)+file_ticks(u1)-file_ticks(k0)-file_ticks(u0))*1e-7;
 fprintf(stdout,"{\"status\":\"PASS\",\"profile\":%d,\"depth\":%d,\"repetitions\":%d,\"warmup_Sessions\":2,\"MAX_FRAMES\":%d,\"sizeof_archive\":%zu,\"sizeof_StackTask\":%zu,\"sizeof_StackFrame\":%zu,\"sizeof_owner\":%zu,\"sizeof_StackValue\":%zu,\"frame_offset\":%zu,\"owner_offset\":%zu,\"values_offset\":%zu,\"held_cells\":%zu,\"child_storage_bytes\":%zu,\"live_StackTask_capacity\":%zu,\"unused_frame_owner_bytes\":%zu,\"snapshots\":%llu,\"peak_observed_execution_bytes\":%llu,\"VM_calloc_calls\":%llu,\"VM_calloc_requested_bytes\":%llu,\"cpu_seconds\":%.9f,\"wall_seconds\":%.9f,\"outputs_per_Session\":4}\n",profile,desired_depth,count,MAX_FRAMES,sizeof(StackWaitArchive),sizeof(StackTask),sizeof(StackFrame),sizeof(((StackWaitArchive*)0)->owners[0]),sizeof(StackValue),offsetof(StackWaitArchive,frames),offsetof(StackWaitArchive,owners),offsetof(StackWaitArchive,values),sampled_cells,sampled_child_bytes,sampled_capacity,sampled_unused,(unsigned long long)snapshot_count,(unsigned long long)peak_execution_bytes,(unsigned long long)measured_alloc_calls,(unsigned long long)measured_alloc_bytes,cpu,wall);return 0;
}
