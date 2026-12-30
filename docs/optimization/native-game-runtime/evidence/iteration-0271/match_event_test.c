#include <stdlib.h>
static void*root_alloc(size_t,size_t);
#define GSC_RUNTIME_CALLOC root_alloc
#include "gsc_fixture.c"
#include "archive_trial.inc"
#include "gsc_session.h"
extern GscSession*session_factory(const GscSessionHost*,const GscEntityHost*,const GscEntityAccessHost*,const GscEntityControlHost*,const GscSessionConsoleHost*,char*,size_t);
extern GscRuntime*session_vm(GscSession*);
extern void game_clip_boot(void),game_clip_end(void),game_clip_finish(void);
extern uint64_t game_clip_epoch(void);
extern int game_clip_current(void);
#define CHECK(x) do{if(!(x)){fprintf(stderr,"clip line%d: %s\n",__LINE__,#x);exit(1);}}while(0)
static GscSession*active;static GscRuntime*observed;static Task*source_task;static uint64_t active_id,source_birth;
static int selected_profile,scenario,checkpoints,reads,releases,provider_calls,certificate_calls,reenter_next,reentered,probe_armed,archive_allocations;
static StackValue previous;static int previous_valid;static Value actual;static char script[8192],other_name[128];
static int current(uint64_t epoch){
 ++certificate_calls;
 if(reenter_next){char why[512];reenter_next=0;++reentered;CHECK(active&&!gsc_session_notify(active,active_id,"forbidden_reentry",why,sizeof(why)));}
 return epoch&&epoch==game_clip_epoch()&&game_clip_current();
}
static int forbidden_start(void*u,const GscStartOriginRequest*q,GscStartOriginReply*out,char*why,size_t cap,int(*live)(void*),void*ctx){(void)u;(void)q;(void)out;(void)why;(void)cap;(void)live;(void)ctx;++provider_calls;CHECK(0);return 0;}
static int forbidden_player(void*u,const GscPlayerNativeRequest*q,GscPlayerNativeResult*out,char*why,size_t cap,int(*live)(void*),void*ctx){(void)u;(void)q;(void)out;(void)why;(void)cap;(void)live;(void)ctx;++provider_calls;CHECK(0);return 0;}
static int console_gate(void*u,uint64_t id,int now,int kind,int phase,int*out,char*why,size_t cap){(void)u;(void)id;(void)now;(void)kind;(void)phase;(void)out;(void)why;(void)cap;++provider_calls;CHECK(0);return 0;}
static int console_emit(void*u,uint64_t id,int now,const GscConsoleEvent*e,char*why,size_t cap){(void)u;(void)id;(void)now;(void)e;(void)why;(void)cap;++provider_calls;CHECK(0);return 0;}
static int forbidden_vec(void*u,const GscEntityRef*e,float out[3],char*w,size_t c){(void)u;(void)e;(void)out;(void)w;(void)c;CHECK(0);return 0;}
static int forbidden_set(void*u,const GscEntityRef*e,const float in[3],char*w,size_t c){(void)u;(void)e;(void)in;(void)w;(void)c;CHECK(0);return 0;}
static int forbidden_model(void*u,const GscEntityRef*e,const char*n,char*w,size_t c){(void)u;(void)e;(void)n;(void)w;(void)c;CHECK(0);return 0;}
static int fog(void*u,uint64_t id,int now,const GscFogEvent*e){(void)u;(void)id;(void)now;(void)e;CHECK(0);return 0;}
extern GscEntityRef game_child_reference(void);
extern int game_child_valid(const GscEntityRef*);
extern void game_child_free(void),game_child_respawn(void);
static int fail_after,fault_seen,parent_seen;static Task*parent_task;static uint64_t parent_birth;static StackTask*parent_stack;static ResultsTask*parent_results;static Value*parent_result;static unsigned parent_pins,parent_depth;
static int expected_archive(void){
#ifdef TEST_MATCH_EVENT_ARCHIVE
 return selected_profile>0;
#else
 return 0;
#endif
}
static int delivery_observed;static Frame*registered_frame;static StackLocalFrame*registered_locals;static uint64_t registered_allocation;static int registered_pc;static GscEntityRef original_owner;
static Value captured_filters[GSC_EVENT_PAYLOAD_CAPACITY];
static void delivered(void);
static int valid(void*u,const GscEntityRef*e){GscEntityRef now=game_child_reference();if(e->slot==now.slot)return game_child_valid(e);return archive_trial_validate(u,e);}
static int lookup(void*u,const char*name,const char*key,GscEntityRef*out,int*found,char*why,size_t cap){
 if(!strcmp(name,"parent_before")){parent_task=observed->executing_task;CHECK(parent_task);parent_birth=parent_task->serial;parent_stack=parent_task->stack;parent_results=parent_task->results;parent_pins=parent_task->host_entry_pins;parent_depth=observed->r243_thread_start_depth;parent_result=parent_task->initial_thread_result;*found=0;return 1;}
 if(!strcmp(name,"parent_after")){CHECK(parent_task&&observed->executing_task==parent_task&&parent_task->serial==parent_birth&&parent_task->stack==parent_stack&&parent_task->results==parent_results&&parent_task->host_entry_pins==parent_pins&&observed->r243_thread_start_depth==parent_depth&&parent_task->initial_thread_result==parent_result);CHECK(source_task&&source_task->status==TASK_EVENT&&!source_task->host_entry_pins&&!source_task->initial_thread_result);CHECK(expected_archive()?(source_task->wait_archive&&!source_task->stack&&source_task->retained_archive_refs==1):(!source_task->wait_archive&&source_task->stack==NULL?selected_profile<0:source_task->wait_archive==NULL));++parent_seen;if(scenario==4){char error[512];++reentered;CHECK(!gsc_session_notify(active,active_id,"forbidden_reentry",error,sizeof(error)));}*found=0;return 1;}
 if(!strcmp(name,"event_owner")){*out=game_child_reference();*found=1;return 1;}
 if(!strcmp(name,"after_delivery")){delivered();++delivery_observed;*found=0;return 1;}
 if(!strcmp(name,"checkpoint")){Task*t=observed->executing_task;CHECK(!source_task&&t&&t->status==TASK_READY&&t->depth==2);if(scenario!=12){CHECK(parent_task&&t!=parent_task&&parent_task->serial==parent_birth&&t->host_entry_pins==1&&observed->r243_thread_start_depth==parent_depth+1);CHECK((t->initial_thread_result!=NULL)==(scenario!=9));}source_task=t;source_birth=t->serial;++checkpoints;*found=0;return 1;}
 return archive_trial_lookup(u,name,key,out,found,why,cap);
}
static void*root_alloc(size_t n,size_t bytes){
 if(scenario==5&&source_task&&observed&&n==1&&bytes==sizeof(StackWaitArchive)+4*sizeof(StackValue)&&source_task->status==TASK_EVENT){CHECK(observed->executing_task==parent_task&&parent_task->serial==parent_birth&&parent_task->stack==parent_stack&&parent_task->initial_thread_result==parent_result&&parent_task->host_entry_pins==parent_pins&&observed->r243_thread_start_depth==parent_depth&&!source_task->host_entry_pins&&!source_task->initial_thread_result&&source_task->stack&&source_task->stack->count==4&&!source_task->wait_archive&&!source_task->retained_archive_refs);++fault_seen;return NULL;}
 if(fail_after&&!--fail_after)return NULL;return calloc(n,bytes);
}
static int source(void*u,const char*path,GscSessionSource*out,char*why,size_t cap){(void)u;(void)why;(void)cap;CHECK(!strcmp(path,"maps/clip_probe.gsc"));out->data=script;out->size=strlen(script);out->token=script;++reads;return 1;}
static void release_source(void*u,const GscSessionSource*in){(void)u;CHECK(in->data==script&&in->token==script);++releases;}
static unsigned char*raw(const char*name,size_t*bytes){FILE*f=fopen(name,"rb");CHECK(f&&!fseek(f,0,SEEK_END));long n=ftell(f);CHECK(n>0&&!fseek(f,0,SEEK_SET));unsigned char*p=malloc((size_t)n);CHECK(p&&fread(p,1,(size_t)n,f)==(size_t)n&&!fclose(f));*bytes=(size_t)n;return p;}
static Value field(const char*name){Value level={0};level.kind=V_LEVEL;int i=state_field_index(observed,&level,name);CHECK(i>=0);return observed->state_fields[i].value;}
static int frame(Trial*t,int host){uint64_t generation;return gsc_session_r237_frame_begin(active,active_id,host,&generation,t->why,sizeof(t->why))&&gsc_session_r237_run_current_bucket(active,active_id,generation,t->why,sizeof(t->why))&&gsc_session_r237_advance_exclusive(active,active_id,generation,t->why,sizeof(t->why));}
static Value waiter_local(const char*name){Frame*f=&source_task->frames[source_task->event_frame];int i=frame_local_find55(f,name,0);Value value={0};CHECK(i>=0&&frame_local_read(observed,f,i,&value));return value;}
static int array_zero(const Value*v){CHECK(v->kind==V_ARRAY&&array_value_valid(observed,v->array));for(int i=0;i<observed->array_entry_count;i++){ArrayEntry*e=observed->array_entries+i;if(e->owner==(int)v->array&&e->key.kind==V_NUMBER&&e->key.number==0){CHECK(e->value.kind==V_NUMBER);return(int)e->value.number;}}CHECK(0);return 0;}
static void pending(void){
 CHECK(source_task->serial==source_birth&&source_task->status==TASK_EVENT&&!source_task->r237_enqueued&&!source_task->r237_insertion&&!source_task->r243_time_root_incarnation&&source_task->event_count==0);
 CHECK(source_task->event_scope==EVENT_LEVEL&&source_task->event_match_active==1&&source_task->event_filter_count==(scenario==12?1:5));
 memcpy(captured_filters,source_task->event_filters,sizeof(captured_filters));

 Frame*f=&source_task->frames[source_task->event_frame];CHECK(f->allocation&&f->local_count>=3);registered_frame=f;registered_locals=f->compact;registered_allocation=f->allocation;registered_pc=selected_profile<0?0:expected_archive()?source_task->wait_archive->frames[source_task->event_frame].pc:source_task->stack->frames[source_task->event_frame].pc;
 Value p=waiter_local("payload"),t=waiter_local("text"),m=waiter_local("missing");CHECK(p.kind==V_NUMBER&&p.number==17&&t.kind==V_STRING&&!strcmp(t.str,"old")&&m.kind==V_NUMBER&&m.number==19);
 if(selected_profile>=0){int arrays=0,animations=0,functions=0;const StackValue*values;
  if(expected_archive()){StackWaitArchive*x=source_task->wait_archive;CHECK(x&&x->event_kind&&!x->event_delivered&&!source_task->stack&&x->count==4&&source_task->retained_archive_refs==1);values=x->values;StackWaitArchiveHandle h={x,x->identity};CHECK(!stack_wait_archive_restore(observed,h)&&!stack_wait_archive_free(observed,h));}
  else{CHECK(source_task->stack&&!source_task->wait_archive&&source_task->stack->count==4);values=source_task->stack->values;}
  for(int i=0;i<4;i++){const StackValue*v=values+i;arrays+=v->kind==V_ARRAY;animations+=v->kind==V_ANIMATION;functions+=v->kind==V_FUNCTION;}CHECK(arrays==2&&animations==1&&functions==1);}

 printf("EVENT pending scope=%d count=%d enqueued=0 insertion=0 time_root=0 live_stack=%d archive=%d frame_map_receipt=%llu root=%llu\n",source_task->event_scope,source_task->event_count,source_task->stack!=NULL,source_task->wait_archive!=NULL,(unsigned long long)source_task->map_certificate.receipt,(unsigned long long)r237_owner_stamp(observed));
}
static void delivered(void){
 CHECK(source_task->serial==source_birth&&source_task->status==TASK_READY&&source_task->r237_enqueued&&source_task->r237_insertion&&source_task->r243_time_root_incarnation==r237_owner_stamp(observed));
 CHECK(&source_task->frames[source_task->event_frame]==registered_frame&&registered_frame->allocation==registered_allocation&&registered_frame->compact==registered_locals);
 Value p=waiter_local("payload"),t=waiter_local("text"),m=waiter_local("missing");CHECK(p.kind==V_NUMBER&&p.number==17&&t.kind==V_STRING&&!strcmp(t.str,"old")&&m.kind==V_NUMBER&&m.number==19);
 if(selected_profile>=0){
  if(expected_archive()){StackWaitArchive*x=source_task->wait_archive;CHECK(x&&x->event_kind&&x->event_delivered&&!source_task->stack&&x->count==4&&x->frames[source_task->event_frame].pc==registered_pc&&x->insertion==source_task->r237_insertion&&x->time_root==source_task->r243_time_root_incarnation&&x->enqueued);}
  else CHECK(source_task->stack&&source_task->stack->count==4&&source_task->stack->frames[source_task->event_frame].pc==registered_pc);
 }
 CHECK(!source_task->event_match_active&&!source_task->event_filter_count&&!observed->owned_wait_delivery_enabled&&source_task->event_count==0&&!strcmp(source_task->event,"go"));
 printf("MATCH delivered locals=17/old/19 filters=consumed frame_owner=unchanged no_execution=PASS insertion=%llu time_root=%llu retained_registration=legacy\n",(unsigned long long)source_task->r237_insertion,(unsigned long long)source_task->r243_time_root_incarnation);
}
static void run(int selected,int which){
 Trial t={0};selected_profile=selected;scenario=which;observed=NULL;source_task=NULL;checkpoints=reads=releases=provider_calls=archive_allocations=probe_armed=reentered=reenter_next=delivery_observed=0;original_owner=game_child_reference();
 size_t bytes;unsigned char*atr=raw("generic_human.atr",&bytes);
 const char*call=which==9?"thread child(a,%training_guy_practicejump,::id);":"v=thread child(a,%training_guy_practicejump,::id);if(isdefined(v))report(999);";
 char invoke[1600];snprintf(invoke,sizeof(invoke),"p=getent(\"parent_before\",\"targetname\");%s p=getent(\"parent_after\",\"targetname\");level.parent_returned=1;%s",call,which==1?"return;":"wait 100;");
 int n=snprintf(script,sizeof(script),"#using_animtree(\"generic_human\");\nmain(){level endon(\"parent_stop\");a=[];a[0]=41;level.saved=a;level.owner=level;level.filter=getent(\"event_owner\",\"targetname\");level.single=%d;level.ref=%%training_guy_practicejump;thread mutator();%s}\nouter(a){p=getent(\"parent_before\",\"targetname\");v=thread child(a,%%training_guy_practicejump,::id);if(isdefined(v))report(999);p=getent(\"parent_after\",\"targetname\");level.parent_returned=1;return;}\nchild(a,clip,fn){level endon(\"cancel\");%s consume(waiter(),a,a,clip,fn);wait 100;}\nwaiter(){p=getent(\"checkpoint\",\"targetname\");payload=17;text=\"old\";missing=19;if(level.single)level waittillmatch(\"go\",\"ok\");else level waittillmatch(\"go\",\"ok\",67,(1,2,3),level.none,level.filter);level.payload=67;level.text=\"ok\";level.missing=level.none;return 67;}\nmutator(){wait .05;level.saved[0]=402;}\nconsume(v,a,b,clip,fn){report(a[0]);report(b[0]);report(v);report([[fn]](v));if(clip==%%training_guy_practicejump)report(88);if(level.text==\"ok\"&&!isdefined(level.missing))report(3);}\nid(v){return v+1;}\nreport(v){ent=getent(\"probe\",\"targetname\");ent setorigin((v,0,0));}",which==12,which==12?"consume(waiter(),a,a,%training_guy_practicejump,::id);wait 100;":which==8?"v=thread outer(a);wait 100;":invoke,which==7?"level notify(\"parent_stop\");":"");CHECK(n>0&&n<sizeof(script));
 GscSessionHost host={1,NULL,source,release_source,fog};GscEntityHost entities={&t,lookup,archive_trial_record,valid};GscEntityAccessHost access={NULL,forbidden_model,forbidden_vec,forbidden_vec,forbidden_set};GscEntityControlHost controls={0};controls.user=&t;controls.setorigin=archive_trial_record;GscSessionConsoleHost console={NULL,console_gate,console_emit,console_emit};active=session_factory(&host,&entities,&access,&controls,&console,t.why,sizeof(t.why));CHECK(active);
#define S(x) do{if(!(x)){fprintf(stderr,"clip Session %s: %s\n",#x,t.why);exit(1);}}while(0)
 GscPlayerNativeHost player={NULL,forbidden_player};S(gsc_session_select_r198_execution(active,&player,t.why,sizeof(t.why)));
 GscSessionStartOriginSelection selection={0};selection.generic_human_atr=atr;selection.generic_human_atr_size=bytes;selection.map_certificate=(GscMapExecutionCertificate){game_clip_epoch(),current};selection.host=(GscStartOriginHost){NULL,forbidden_start};S(gsc_session_select_r209_start_origin(active,&selection,t.why,sizeof(t.why)));free(atr);
 S(gsc_session_select_r237_frame_buckets(active,t.why,sizeof(t.why)));S(gsc_session_select_r243_thread_start(active,t.why,sizeof(t.why)));S(gsc_session_select_sparse_numeric_arrays(active,t.why,sizeof(t.why)));S(gsc_session_select_r238_array_value_cow(active,t.why,sizeof(t.why)));
 S(gsc_session_prepare_program(active,"maps/clip_probe.gsc",1,&active_id,t.why,sizeof(t.why)));S(gsc_session_prepare_runtime(active,active_id,t.why,sizeof(t.why)));observed=t.vm=session_vm(active);CHECK(observed&&observed->animation_refs_enabled&&!observed->animation_namespace_enabled);if(selected>=0)S(gsc_session_select_stack_vm(active,active_id,t.why,sizeof(t.why)));if(selected>0){CHECK(stack_wait_queue_select(observed));CHECK(stack_event_queue_select(observed));}
 int ok=gsc_session_start(active,active_id,1000,t.why,sizeof(t.why));
#ifdef TEST_MATCH_EVENT_ARCHIVE
 if(scenario==5){CHECK(!ok&&fault_seen==1&&!parent_seen&&!session_vm(active));S(gsc_session_destroy(active,t.why,sizeof(t.why)));active=NULL;observed=NULL;puts("PASS match_event capture_OOM unchanged_child_and_borrowed_parent_before_terminal_cleanup");return;}
#endif
 if(scenario==4){CHECK(!ok&&reentered==1&&parent_seen==1&&!session_vm(active));S(gsc_session_destroy(active,t.why,sizeof(t.why)));active=NULL;observed=NULL;puts("PASS match_event parent_source_reentry_after_capture_terminal_cleanup");return;}
 if(!ok)fprintf(stderr,"child event start: %s\n",t.why);CHECK(ok&&source_task&&checkpoints==1&&!t.count);CHECK(scenario==7||scenario==12?!parent_seen:parent_seen==1);pending();GscRuntime*old=observed;
 CHECK(source_task->map_certificate.receipt==(scenario==12?0:game_clip_epoch()));
 if(scenario!=12){if(scenario==1||scenario==7||scenario==8)CHECK(parent_task->status==TASK_DEAD);else CHECK(parent_task->status==TASK_SLEEP);}
 if(scenario==6){game_clip_end();CHECK(!frame(&t,1050)&&!session_vm(active)&&!t.count);}
 else if(scenario==2){S(gsc_session_notify(active,active_id,"cancel",t.why,sizeof(t.why)));CHECK(source_task->status==TASK_DEAD&&!source_task->wait_archive&&!source_task->retained_archive_refs);CHECK(frame(&t,1050)&&frame(&t,1100)&&!t.count);}
 else if(scenario!=3){
  CHECK(frame(&t,1050)&&frame(&t,1100)&&!t.count);Value saved=field("saved");CHECK(array_zero(&saved)==402);pending();
  GscEventValue values[6]={{0}};values[0].kind=GSC_EVENT_STRING;strcpy(values[0].string,"ok");values[1].kind=GSC_EVENT_NUMBER;values[1].number=67;values[2].kind=GSC_EVENT_VECTOR;values[2].vector[0]=1;values[2].vector[1]=2;values[2].vector[2]=3;values[3].kind=GSC_EVENT_UNDEFINED;values[4].kind=GSC_EVENT_ENTITY;values[4].entity=original_owner;int count=scenario==12?1:5,awake=-1;
  StackWaitArchive*parked=source_task->wait_archive;StackTask*live=source_task->stack;uint64_t birth=source_task->serial;
  S(gsc_session_notify_with_payload(active,active_id,"unrelated",values,count,&awake,t.why,sizeof(t.why)));CHECK(!awake);
  for(int mismatch=0;mismatch<7;mismatch++){
   GscEventValue bad[6];memcpy(bad,values,sizeof(bad));int sent=count;
   if(mismatch==0)sent=count-1;else if(mismatch==1)sent=count+1;
   else if(mismatch==2)strcpy(bad[0].string,"wrong");
   else if(mismatch==3){bad[0].kind=GSC_EVENT_NUMBER;bad[0].number=67;}
   else if(scenario==12)continue;
   else if(mismatch==4)bad[1].number=68;
   else if(mismatch==5)bad[2].vector[2]=4;
   else{bad[3].kind=GSC_EVENT_STRING;strcpy(bad[3].string,"undefined");}
   S(gsc_session_notify_with_payload(active,active_id,"go",bad,sent,&awake,t.why,sizeof(t.why)));
   CHECK(!awake&&!t.count&&source_task->status==TASK_EVENT&&source_task->serial==birth&&source_task->wait_archive==parked&&source_task->stack==live&&!source_task->r237_enqueued&&!source_task->r237_insertion&&source_task->event_match_active&&source_task->event_filter_count==count&&!memcmp(captured_filters,source_task->event_filters,sizeof(captured_filters)));
  }
  puts("MATCH unmatched short/extra/type/value retain actual registration/archive/pin/queue=PASS");
  if(scenario==13){game_child_free();game_child_respawn();GscEntityRef fresh=game_child_reference();CHECK(original_owner.slot==fresh.slot&&original_owner.generation!=fresh.generation);values[4].entity=fresh;S(gsc_session_notify_with_payload(active,active_id,"go",values,count,&awake,t.why,sizeof(t.why)));CHECK(!awake&&source_task->status==TASK_EVENT&&!memcmp(captured_filters,source_task->event_filters,sizeof(captured_filters)));S(gsc_session_notify(active,active_id,"cancel",t.why,sizeof(t.why)));CHECK(source_task->status==TASK_DEAD&&!source_task->wait_archive&&!source_task->retained_archive_refs);S(gsc_session_destroy(active,t.why,sizeof(t.why)));active=NULL;observed=NULL;puts("PASS match_event actual_filter_entity_slot_reuse_no_retarget");return;}
  S(gsc_session_notify_with_payload(active,active_id,"go",values,count,&awake,t.why,sizeof(t.why)));CHECK(awake==1&&!t.count);delivered();
  if(scenario==10||scenario==11){uint64_t gen;S(gsc_session_r237_frame_begin(active,active_id,1150,&gen,t.why,sizeof(t.why)));StackWaitArchive*x=source_task->wait_archive;uint64_t insertion=source_task->r237_insertion;CHECK(x&&x->event_delivered);fail_after=scenario-9;CHECK(!gsc_r237_run_current_bucket(observed,gen));fail_after=0;CHECK(!t.count&&source_task->wait_archive==x&&!source_task->stack&&source_task->status==TASK_READY&&source_task->r237_enqueued&&source_task->r237_insertion==insertion&&source_task->retained_archive_refs==1);delivered();observed->error[0]=0;S(gsc_session_r237_run_current_bucket(active,active_id,gen,t.why,sizeof(t.why)));S(gsc_session_r237_advance_exclusive(active,active_id,gen,t.why,sizeof(t.why)));puts("MATCH_EVENT resume_OOM exact_receipt_filters_parent_queue retry=PASS");}
  else S(frame(&t,1150));CHECK(t.count==6);int expected[]={41,41,67,68,88,3};for(int i=0;i<6;i++)CHECK(t.output[i]==expected[i]);
 }
 S(gsc_session_destroy(active,t.why,sizeof(t.why)));CHECK(!r243_time_root_find(old)&&reads==releases&&!provider_calls);active=NULL;observed=NULL;
 printf("EVENT selected=%d scenario=%d real_waittill_owner_payload_COW_lifetime=PASS\n",selected,scenario);
#undef S
}
int main(int argc,char**argv){setvbuf(stdout,NULL,_IONBF,0);CHECK(argc==3);game_clip_boot();run(atoi(argv[1]),atoi(argv[2]));CHECK(!r243_time_root_registry);game_clip_finish();puts("PASS match_event");return 0;}
