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
static int lookup(void*u,const char*name,const char*field,GscEntityRef*out,int*found,char*why,size_t cap){
 if(!strcmp(name,"checkpoint")){
  Task*t=observed->executing_task;CHECK(!source_task&&t&&t->status==TASK_READY&&t->depth==2);
  {Value level={0};level.kind=V_LEVEL;int i=state_field_index(observed,&level,"ref");CHECK(i>=0);actual=observed->state_fields[i].value;}
  if(selected_profile>=0){int aliases=0,distinct=0;CHECK(t->stack&&t->stack->count>=3);for(int i=0;i<3;i++){Value v={0};CHECK(t->stack->values[i].kind==V_ANIMATION&&stack_value_read(&observed->stack_strings,&t->stack->values[i],&v)&&animation_value_valid(observed,&v));if(v.object==actual.object&&v.object_token==actual.object_token)++aliases;else ++distinct;}CHECK(aliases==2&&distinct==1);}
  CHECK(animation_value_valid(observed,&actual));source_task=t;source_birth=t->serial;++checkpoints;*found=0;return 1;
 }
 return archive_trial_lookup(u,name,field,out,found,why,cap);
}
static void*root_alloc(size_t n,size_t bytes){
 if(probe_armed&&observed&&source_task&&source_task->stack&&n==1&&bytes==sizeof(StackWaitArchive)+(size_t)source_task->stack->count*sizeof(StackValue)){probe_armed=0;++archive_allocations;}
 return calloc(n,bytes);
}
static int source(void*u,const char*path,GscSessionSource*out,char*why,size_t cap){(void)u;(void)why;(void)cap;CHECK(!strcmp(path,"maps/clip_probe.gsc"));out->data=script;out->size=strlen(script);out->token=script;++reads;return 1;}
static void release_source(void*u,const GscSessionSource*in){(void)u;CHECK(in->data==script&&in->token==script);++releases;}
static unsigned char*raw(const char*name,size_t*bytes){FILE*f=fopen(name,"rb");CHECK(f&&!fseek(f,0,SEEK_END));long n=ftell(f);CHECK(n>0&&!fseek(f,0,SEEK_SET));unsigned char*p=malloc((size_t)n);CHECK(p&&fread(p,1,(size_t)n,f)==(size_t)n&&!fclose(f));*bytes=(size_t)n;return p;}
static Value field(const char*name){Value level={0};level.kind=V_LEVEL;int i=state_field_index(observed,&level,name);CHECK(i>=0);return observed->state_fields[i].value;}
static int visit_count;static int visit(GscRuntime*r,uint32_t*id,const uint64_t*token,void*ctx){(void)r;(void)id;(void)token;(void)ctx;++visit_count;return 1;}
static void identity_checks(void){
 StackValue cell={0};CHECK(stack_value_pack(&observed->stack_strings,&actual,&cell));int before=certificate_calls;
#ifdef TEST_CLIP_ARCHIVE
 CHECK(stack_wait_archive_value_valid(observed,&cell));StackValue bad=cell;bad.u.reference.id=0;CHECK(!stack_wait_archive_value_valid(observed,&bad));bad=cell;bad.u.reference.token^=UINT64_C(0x8000000000000000);CHECK(!stack_wait_archive_value_valid(observed,&bad));
 bad=cell;bad.u.reference.id=UINT32_MAX;CHECK(!stack_wait_archive_value_valid(observed,&bad));
 GscRuntime*copy=malloc(sizeof(*copy));CHECK(copy);memcpy(copy,observed,sizeof(*copy));copy->animation_refs_enabled=0;CHECK(!stack_wait_archive_value_valid(copy,&cell));free(copy);
 if(scenario==5){CHECK(previous_valid&&previous.u.reference.token!=cell.u.reference.token&&!stack_wait_archive_value_valid(observed,&previous));Value old={0};CHECK(stack_value_read(&observed->stack_strings,&previous,&old));CHECK(!animation_value_valid(observed,&old));}
#endif
 CHECK(certificate_calls==before&&!provider_calls);previous=cell;previous_valid=1;puts("CLIP actual_R209_Session_copied_binding=PASS pure_identity_no_callback=PASS");
}
static int frame(Trial*t,int host){uint64_t generation;return gsc_session_r237_frame_begin(active,active_id,host,&generation,t->why,sizeof(t->why))&&gsc_session_r237_run_current_bucket(active,active_id,generation,t->why,sizeof(t->why))&&gsc_session_r237_advance_exclusive(active,active_id,generation,t->why,sizeof(t->why));}
static void run(int selected,int which){
 Trial t={0};selected_profile=selected;scenario=which;observed=NULL;source_task=NULL;checkpoints=reads=releases=provider_calls=archive_allocations=probe_armed=reentered=reenter_next=0;memset(&actual,0,sizeof(actual));
 size_t bytes;unsigned char*atr=raw("generic_human.atr",&bytes);char why[512];GscAnimationCatalog*catalog=gsc_animation_catalog_parse("generic_human",atr,bytes,why,sizeof(why));CHECK(catalog);GscAnimationCatalogEntry entry;other_name[0]=0;
 for(size_t n=0;n<gsc_animation_catalog_count(catalog);n++){CHECK(gsc_animation_catalog_entry(catalog,n,&entry));if(strcmp(entry.name,"training_guy_practicejump")){strcpy(other_name,entry.name);break;}}
 CHECK(other_name[0]);gsc_animation_catalog_free(catalog);
 int n=snprintf(script,sizeof(script),"#using_animtree(\"generic_human\");\nmain(){level endon(\"cancel\");a=%%training_guy_practicejump;level.ref=a;consume(waiter(),a,a,%%%s);wait 100;}\nwaiter(){p=getent(\"checkpoint\",\"targetname\");wait .05;return 7;}\nconsume(v,a,b,c){if(isdefined(a)&&a==b&&a!=c)report(88);else report(998);report(v);}\nreport(v){ent=getent(\"probe\",\"targetname\");ent setorigin((v,0,0));}",other_name);CHECK(n>0&&n<sizeof(script));
 GscSessionHost host={1,NULL,source,release_source,fog};GscEntityHost entities={&t,lookup,archive_trial_record,archive_trial_validate};GscEntityAccessHost access={NULL,forbidden_model,forbidden_vec,forbidden_vec,forbidden_set};GscEntityControlHost controls={0};controls.user=&t;controls.setorigin=archive_trial_record;GscSessionConsoleHost console={NULL,console_gate,console_emit,console_emit};active=session_factory(&host,&entities,&access,&controls,&console,t.why,sizeof(t.why));CHECK(active);
#define S(x) do{if(!(x)){fprintf(stderr,"clip Session %s: %s\n",#x,t.why);exit(1);}}while(0)
 GscPlayerNativeHost player={NULL,forbidden_player};S(gsc_session_select_r198_execution(active,&player,t.why,sizeof(t.why)));
 GscSessionStartOriginSelection selection={0};selection.generic_human_atr=atr;selection.generic_human_atr_size=bytes;selection.map_certificate=(GscMapExecutionCertificate){game_clip_epoch(),current};selection.host=(GscStartOriginHost){NULL,forbidden_start};S(gsc_session_select_r209_start_origin(active,&selection,t.why,sizeof(t.why)));free(atr);
 S(gsc_session_select_r237_frame_buckets(active,t.why,sizeof(t.why)));S(gsc_session_select_r243_thread_start(active,t.why,sizeof(t.why)));S(gsc_session_select_sparse_numeric_arrays(active,t.why,sizeof(t.why)));S(gsc_session_select_r238_array_value_cow(active,t.why,sizeof(t.why)));
 S(gsc_session_prepare_program(active,"maps/clip_probe.gsc",1,&active_id,t.why,sizeof(t.why)));S(gsc_session_prepare_runtime(active,active_id,t.why,sizeof(t.why)));observed=t.vm=session_vm(active);CHECK(observed&&observed->animation_refs_enabled&&!observed->animation_namespace_enabled);if(selected>=0)S(gsc_session_select_stack_vm(active,active_id,t.why,sizeof(t.why)));if(selected>0)CHECK(stack_wait_queue_select(observed));
 probe_armed=1;int ok=gsc_session_start(active,active_id,1000,t.why,sizeof(t.why));probe_armed=0;
#ifndef TEST_CLIP_ARCHIVE
 if(selected>0){CHECK(!ok&&!session_vm(active)&&checkpoints==1&&!archive_allocations);S(gsc_session_destroy(active,t.why,sizeof(t.why)));active=NULL;observed=NULL;puts("CLIP baseline selected refused before archive allocation=0");return;}
#endif
 if(!ok)fprintf(stderr,"clip start: %s\n",t.why);CHECK(ok&&source_task&&checkpoints==1&&!t.count&&source_task->serial==source_birth);identity_checks();
 if(selected>=0){if(selected){CHECK(source_task->wait_archive&&!source_task->stack&&source_task->wait_archive->count==3);visit_count=0;CHECK(stack_wait_archive_handles(observed,visit,NULL)&&!visit_count);}else CHECK(source_task->stack&&!source_task->wait_archive);}
 GscRuntime*old=observed;
 if(scenario==1){game_clip_end();CHECK(!frame(&t,1050)&&!session_vm(active)&&!r243_time_root_find(old)&&!t.count);}
 else if(scenario==2){S(gsc_session_notify(active,active_id,"cancel",t.why,sizeof(t.why)));CHECK(frame(&t,1050)&&frame(&t,1100)&&!t.count&&source_task->status==TASK_DEAD&&!source_task->wait_archive);}
 else if(scenario==4){reenter_next=1;CHECK(!frame(&t,1050)&&reentered==1&&!t.count&&!session_vm(active));}
 else if(scenario!=3){CHECK(frame(&t,1050)&&frame(&t,1100));CHECK(t.count==2&&t.output[0]==88&&t.output[1]==7);Value saved=field("ref");CHECK(saved.kind==V_ANIMATION&&saved.object==actual.object&&saved.object_token==actual.object_token);}
 S(gsc_session_destroy(active,t.why,sizeof(t.why)));CHECK(!r243_time_root_find(old)&&reads==releases&&!provider_calls);active=NULL;observed=NULL;
 printf("CLIP selected=%d scenario=%d aliases_distinct=PASS map_cancel_reentry_teardown=PASS\n",selected,scenario);
#undef S
}
int main(int argc,char**argv){setvbuf(stdout,NULL,_IONBF,0);CHECK(argc==3);game_clip_boot();int selected=atoi(argv[1]),which=atoi(argv[2]);if(which==5)run(0,0);run(selected,which);CHECK(!r243_time_root_registry);game_clip_finish();puts("PASS clip_archive");return 0;}
