/* Actual VM/Session/catalog implementations; diagnostic metadata/entity leaves only. */
#include "gsc_fixture.h"
#include "gsc_session.h"
#include "gsc_float32_randomfloat.h"
#include "move-delta-profile.h"
#include "gsc_declaration_namespace_build.h"
#if NS_AVAILABLE
#include "gsc_declaration_namespace.h"
#endif
#include <stdio.h>
#include <stdlib.h>
#include <stdint.h>
#include <stdarg.h>
#include <string.h>

typedef struct {
 GscSession *session;uint64_t id,program,previous_program;
 GscSessionMapAnimationSelection input;
 char atr[8][96],source[8192],error[512];
 int live,result,action,fired,nested,phase,certs[6],plan_calls;
 int first,second,prepared,runtime,started,advanced,reloaded,plan_selected,map_float,root_map;
 int reads,releases,draws,queries,outputs;uint32_t values[16];
} Trial;
static Trial *active;static unsigned ordinal;static const char*row_name;static const char*row_backend;static const char*row_kind;
static unsigned char *original_atr;static size_t original_size;static size_t original_entries;
static const GscEntityRef diagnostic_ref={1,3,7};
static const char sink[]="report(v){e=getent(\"probe\",\"targetname\");e setorigin((v,0,0));}";
static void check(int ok,const char*what){if(!ok){fprintf(stderr,"NS_CHECK %s row=%s\n",what,row_name?row_name:"setup");if(active){GscSessionSnapshot s;int snap;memset(&s,0,sizeof(s));snap=active->session?gsc_session_snapshot(active->session,&s):0;fprintf(stderr,"NS_DIAG first=%d prepared=%d runtime=%d started=%d nested=%d snapshot=%d state=%d has_program=%d has_runtime=%d error=\"%.240s\" session_error=\"%.240s\"\n",active->first,active->prepared,active->runtime,active->started,active->nested,snap,s.state,s.has_program,s.has_runtime,active->error,s.error);}exit(1);}}
void G_Printf(const char*format,...){(void)format;check(0,"unexpected standalone GAME console");}
static int actor_current(void*,uint64_t,uint64_t);
static int select_new(Trial*t,const GscSessionMapAnimationSelection*input,char*error,size_t cap){
#if NS_AVAILABLE
 return gsc_session_select_declaration_namespace(t->session,input,error,cap);
#else
 (void)t;(void)input;(void)error;(void)cap;return 0;
#endif
}
static GscSessionActorProgramPlan actor_plan(Trial*t){GscSessionActorProgramPlan p;memset(&p,0,sizeof(p));p.epoch=UINT64_C(0xd43);p.receipt=UINT64_C(0xad43);p.user=t;p.current=actor_current;p.module_count=1;strcpy(p.module_roots[0],"aitype/fixture");return p;}
static int certificate(uint64_t receipt){Trial*t=active;char why[256];check(t&&receipt==UINT64_C(0xd43),"diagnostic metadata bank ticket");check(t->phase>=0&&t->phase<6,"certificate phase");t->certs[t->phase]++;
 if(t->action&&!t->fired){t->fired=1;
  if(t->action==1)t->input.names.names[0][0]='x';
  if(t->action==2)t->atr[0][0]='x';
  if(t->action==3)t->nested=select_new(t,&t->input,why,sizeof(why));
  if(t->action==4){GscSessionActorProgramPlan p=actor_plan(t);t->nested=gsc_session_select_actor_program(t->session,&p,why,sizeof(why));}
  if(t->action==5)t->live=0;
 }
 return t->live?t->result:0;
}
static int actor_current(void*u,uint64_t epoch,uint64_t receipt){Trial*t=u;check(t==active&&epoch==UINT64_C(0xd43)&&receipt==UINT64_C(0xad43),"diagnostic declaration plan ticket");t->plan_calls++;return t->live;}
static int validate(void*u,const GscEntityRef*r){(void)u;return r&&r->epoch==diagnostic_ref.epoch&&r->slot==diagnostic_ref.slot&&r->generation==diagnostic_ref.generation;}
static int lookup(void*u,const char*n,const char*k,GscEntityRef*r,int*found,char*e,size_t cap){(void)u;(void)e;(void)cap;*found=!strcmp(n,"probe")&&!strcmp(k,"targetname");if(*found)*r=diagnostic_ref;return 1;}
static int record(void*u,const GscEntityRef*r,const float xyz[3],char*e,size_t cap){Trial*t=u;(void)e;(void)cap;check(validate(u,r)&&t->outputs<16,"diagnostic sink identity/capacity");memcpy(&t->values[t->outputs++],xyz,4);return 1;}
static int fog(void*u,uint64_t id,int now,const GscFogEvent*v){(void)u;(void)id;(void)now;(void)v;check(0,"unexpected fog");return 0;}
static int query(void*u,uint64_t id,int now,GscNativeQuery*q,char*e,size_t cap){(void)u;(void)id;(void)now;(void)q;(void)e;(void)cap;check(0,"unexpected native query");return 0;}
static int console_gate(void*u,uint64_t id,int now,int kind,int phase,int*enabled,char*e,size_t cap){(void)u;(void)id;(void)now;(void)kind;(void)phase;(void)enabled;(void)e;(void)cap;check(0,"unexpected diagnostic console gate");return 0;}
static int console_emit(void*u,uint64_t id,int now,const GscConsoleEvent*event,char*e,size_t cap){(void)u;(void)id;(void)now;(void)event;(void)e;(void)cap;check(0,"unexpected diagnostic console output");return 0;}
static int draw(void*u,uint64_t id,int now,GscRandomFloatRequest*q,char*e,size_t cap){Trial*t=u;(void)e;(void)cap;check(id==t->id&&now==0&&q->bound_bits==UINT32_C(0x3f800000)&&q->draw15==UINT32_MAX&&q->operation_id==1,"explicit scalar neutral diagnostic intent");t->draws++;q->draw15=16383;return 1;}
static int player(void*u,const GscPlayerNativeRequest*q,GscPlayerNativeResult*out,char*e,size_t cap,int(*current)(void*),void*ctx){(void)u;(void)q;(void)out;(void)e;(void)cap;(void)current;(void)ctx;check(0,"no player/Actor execution capability exercised");return 0;}
static int move_delta(void*u,const R243MoveDeltaRequest*q,R243MoveDeltaReply*out,char*e,size_t cap,int(*current)(void*),void*ctx){Trial*t=u;(void)q;(void)out;(void)e;(void)cap;(void)current;(void)ctx;t->queries++;check(0,"MoveDelta is preflight only; no fabricated delta");return 0;}
static int read_source(void*u,const char*path,GscSessionSource*out,char*e,size_t cap){Trial*t=u;static const char actor[]="main(){} precache(){} spawner(){}";(void)e;(void)cap;t->reads++;if(!strcmp(path,"diagnostic/ns.gsc")){out->data=t->source;out->size=strlen(t->source);}else{check(!strcmp(path,"aitype/fixture.gsc"),"authored bounded source path");out->data=actor;out->size=sizeof(actor)-1;}out->token=(void*)out->data;return 1;}
static void release_source(void*u,const GscSessionSource*s){Trial*t=u;check(s->token==s->data&&s->size,"exact authored source lease");t->releases++;}
#include "gsc_declaration_namespace_factory.inc"
static void fill(Trial*t,unsigned count){unsigned i;memset(&t->input,0,sizeof(t->input));t->input.names.count=count;for(i=0;i<8;i++){snprintf(t->input.names.names[i],64,"fixture_%c",'a'+i);snprintf(t->atr[i],sizeof(t->atr[i]),"leaf%u\n",i);t->input.catalogs[i].atr_bytes=t->atr[i];t->input.catalogs[i].atr_size=strlen(t->atr[i]);}t->input.map_certificate.receipt=UINT64_C(0xd43);t->input.map_certificate.current=certificate;}
static void init(Trial*t,const char*name,const char*backend,const char*kind){memset(t,0,sizeof(*t));active=t;row_name=name;row_backend=backend;row_kind=kind;t->live=t->result=1;t->nested=-1;t->first=t->second=t->prepared=t->runtime=t->started=t->advanced=t->reloaded=t->plan_selected=t->map_float=t->root_map=-1;fill(t,1);t->session=make_session(t);check(t->session!=NULL,"actual public dynamic-float Session factory");}
static void source(Trial*t,const char*body){int n=snprintf(t->source,sizeof(t->source),"%s%s",body,sink);check(n>0&&(size_t)n<sizeof(t->source),"bounded authored module");}
static int execution(Trial*t){GscPlayerNativeHost p={t,player};return gsc_session_select_r198_execution(t->session,&p,t->error,sizeof(t->error));}
static int prepare(Trial*t,int stack){t->phase=1;t->prepared=gsc_session_prepare_program(t->session,"diagnostic/ns.gsc",1,&t->id,t->error,sizeof(t->error));if(!t->prepared)return 0;t->program=gsc_session_prepared_program_identity(t->session,t->id);check(t->program,"public compiled program identity");t->phase=2;t->runtime=gsc_session_prepare_runtime(t->session,t->id,t->error,sizeof(t->error));if(!t->runtime)return 0;if(stack)check(gsc_session_select_stack_vm(t->session,t->id,t->error,sizeof(t->error)),"actual stack selection");return 1;}
static int run(Trial*t,int stack){if(!prepare(t,stack))return 0;t->phase=3;t->started=gsc_session_start(t->session,t->id,0,t->error,sizeof(t->error));return t->started;}
static void emit(Trial*t){GscSessionSnapshot s;int i;check(gsc_session_snapshot(t->session,&s)&&t->reads==t->releases&&!t->queries,"public snapshot/source lifetime and no query");printf("NS_CASE {\"schema\":1,\"case\":%u,\"name\":\"%s\",\"backend\":\"%s\",\"group\":\"%s\",\"first\":%d,\"second\":%d,\"prepared\":%d,\"runtime\":%d,\"started\":%d,\"advanced\":%d,\"reloaded\":%d,\"plan_selected\":%d,\"map_float\":%d,\"root_map\":%d,\"reads\":%d,\"releases\":%d,\"draws\":%d,\"query_calls\":%d,\"callback_fired\":%d,\"nested\":%d,\"plan_calls\":%d,\"program_present\":%s,\"program_fresh\":%s,\"state\":%d,\"has_program\":%s,\"has_runtime\":%s,\"active_threads\":%d,\"sticky_error\":%s,\"certificates\":[",ordinal++,row_name,row_backend,row_kind,t->first,t->second,t->prepared,t->runtime,t->started,t->advanced,t->reloaded,t->plan_selected,t->map_float,t->root_map,t->reads,t->releases,t->draws,t->queries,t->fired,t->nested,t->plan_calls,t->program?"true":"false",t->previous_program&&t->program&&t->program!=t->previous_program?"true":"false",s.state,s.has_program?"true":"false",s.has_runtime?"true":"false",s.active_threads,s.error[0]?"true":"false");for(i=0;i<6;i++)printf("%s%d",i?",":"",t->certs[i]);printf("],\"outputs\":[");for(i=0;i<t->outputs;i++)printf("%s%u",i?",":"",t->values[i]);printf("]}\n");check(gsc_session_destroy(t->session,t->error,sizeof(t->error)),"public Session destruction");active=NULL;}
static int old_namespace(Trial*t){GscSessionAnimationNamespaceSelection in;int i;memset(&in,0,sizeof(in));for(i=0;i<3;i++){in.catalogs[i].atr_bytes="leaf0\n";in.catalogs[i].atr_size=6;}in.map_certificate=t->input.map_certificate;return gsc_session_select_r211_animation_namespace(t->session,&in,t->error,sizeof(t->error));}
static void common(int stack){static const char*names[]={"default_integer","default_namespace_refused","r211_metadata","r211_missing_leaf_refused","r211_retired_before_load","default_float_math_preserved"};int k;for(k=0;k<6;k++){Trial t;int ok;init(&t,names[k],stack?"stack":"legacy","common");source(&t,k==0?"main(){report(7);}":k==5?"main(){report(0.25+0.25);}":k==3?"#using_animtree(\"generic_human\"); main(){report(%missing==%missing);}":"#using_animtree(\"generic_human\"); main(){report(%leaf0==%leaf0);}");if(k>=2&&k<=4){t.first=old_namespace(&t);check(t.first,"unchanged old R211 selection");}if(k==4)t.live=0;ok=run(&t,stack);check(ok==(k==0||k==2||k==5),"unchanged default/old namespace completion or refusal");check(t.outputs==((k==0||k==2||k==5)?1:0),"unchanged diagnostic result count");emit(&t);}}
#if NS_AVAILABLE
static void selectors(void){static const char*names[]={"zero_count_retry","over_count_retry","duplicate_names_retry","invalid_name_retry","unterminated_name_retry","malformed_ATR_retry","empty_ATR_retry","missing_certificate_retry","retired_certificate_retry","callback_descriptor_mutation_retry","callback_payload_owned_copy","callback_selector_reentry","error_descriptor_overlap_retry","payload_descriptor_overlap_retry","duplicate_selection_preserves","r211_before_new","new_before_r211","late_selection_preserves","actor_plan_before_namespace","namespace_before_actor_plan","callback_actor_plan_nonfatal","callback_result_two_retry"};int k;for(k=0;k<22;k++){Trial t;GscSessionMapAnimationSelection before;init(&t,names[k],"legacy","selector");source(&t,"#using_animtree(\"fixture_a\"); main(){report(%leaf0==%leaf0);}");
 if(k==0)t.input.names.count=0;if(k==1)t.input.names.count=9;if(k==2){fill(&t,2);strcpy(t.input.names.names[1],t.input.names.names[0]);}if(k==3)t.input.names.names[0][0]='F';if(k==4)memset(t.input.names.names[0],'a',64);if(k==5){strcpy(t.atr[0],"leaf0 {\n");t.input.catalogs[0].atr_size=strlen(t.atr[0]);}if(k==6)t.input.catalogs[0].atr_size=0;if(k==7)t.input.map_certificate.current=NULL;if(k==8)t.live=0;if(k==9)t.action=1;if(k==10)t.action=2;if(k==11)t.action=3;if(k==20)t.action=4;if(k==21)t.result=2;if(k==20)check(execution(&t),"nested Actor declaration prerequisites before busy refusal");
 if(k==12){strcpy(t.input.names.names[6],"untouched_error_sentinel");before=t.input;t.first=select_new(&t,&t.input,t.input.names.names[6],32);check(!memcmp(&before,&t.input,sizeof(before)),"descriptor/error overlap changes no caller bytes");}
 else if(k==13){strcpy(t.input.names.names[7],"leaf0\n");t.input.catalogs[0].atr_bytes=t.input.names.names[7];t.input.catalogs[0].atr_size=6;before=t.input;t.first=select_new(&t,&t.input,t.error,sizeof(t.error));check(!memcmp(&before,&t.input,sizeof(before)),"valid ATR inside descriptor is refused without mutation");}
 else if(k==15){t.first=old_namespace(&t);check(t.first,"old metadata selection");t.second=select_new(&t,&t.input,t.error,sizeof(t.error));source(&t,"#using_animtree(\"generic_human\"); main(){report(%leaf0==%leaf0);}");check(!t.second&&run(&t,0),"new refusal preserves R211 metadata");}
 else if(k==17){source(&t,"main(){report(7);}");check(prepare(&t,0),"plain runtime prepared before late selector");t.first=select_new(&t,&t.input,t.error,sizeof(t.error));t.phase=3;t.started=gsc_session_start(t.session,t.id,0,t.error,sizeof(t.error));check(!t.first&&t.started,"late refusal preserves previous runtime");}
 else if(k==18||k==19){GscSessionActorProgramPlan p=actor_plan(&t);check(execution(&t),"public declaration prerequisites");if(k==18)t.plan_selected=gsc_session_select_actor_program(t.session,&p,t.error,sizeof(t.error));t.first=select_new(&t,&t.input,t.error,sizeof(t.error));if(k==19)t.plan_selected=gsc_session_select_actor_program(t.session,&p,t.error,sizeof(t.error));check(t.first&&t.plan_selected,"metadata declaration plans co-select without Actor references");check(!prepare(&t,0)&&t.prepared&&!t.runtime,"real cohort admission still required before runtime");}
 else t.first=select_new(&t,&t.input,t.error,sizeof(t.error));
 if(k<10||k==12||k==13||k==21){check(!t.first,"invalid metadata selection refused");fill(&t,1);t.live=t.result=1;t.action=0;t.second=select_new(&t,&t.input,t.error,sizeof(t.error));check(t.second,"refusal leaves EMPTY selection available");}
 else if(k==10||k==20){check(t.first&&run(&t,0),"owned payload/nonfatal Actor-plan attempt preserves namespace");if(k==20)check(t.nested==0,"nested declaration plan busy refusal is nonfatal");}
 else if(k==11){check(!t.first&&t.nested==0,"nested selector poisons outer metadata operation");}
 else if(k==14){check(t.first,"first exclusive selection");fill(&t,2);t.second=select_new(&t,&t.input,t.error,sizeof(t.error));check(!t.second&&run(&t,0),"duplicate selection preserves original owned metadata");}
 else if(k==16){check(t.first,"new metadata selection");t.second=old_namespace(&t);check(!t.second&&run(&t,0),"R211 refusal preserves new metadata");}
 emit(&t);}}
static void runtime_cases(int stack){static const char*names[]={"one_copy_reload","two_context_wait","eight_catalogs","real_generic_human","retired_runtime_preparation","retired_wait","move_delta_preflight","scalar_profile_coexist","no_root_or_module_float_grant"};int k;for(k=0;k<9;k++){Trial t;int i;init(&t,names[k],stack?"stack":"legacy","runtime");source(&t,"#using_animtree(\"fixture_a\"); main(){report(%leaf0==%leaf0);}");
 if(k==1){fill(&t,2);strcpy(t.atr[1],"leaf0\n");t.input.catalogs[1].atr_size=6;source(&t,"#using_animtree(\"fixture_a\"); fa(){return %leaf0;} #using_animtree(\"fixture_b\"); fb(){return %leaf0;} main(){wait 0.05;report(fa()!=fb());report(fa()==fa());report(fb()==fb());}");}
 if(k==2){size_t at=0;fill(&t,8);for(i=0;i<8;i++)at+=(size_t)snprintf(t.source+at,sizeof(t.source)-at,"#using_animtree(\"fixture_%c\"); f%d(){return %%leaf%d;} ",'a'+i,i,i);at+=(size_t)snprintf(t.source+at,sizeof(t.source)-at,"main(){");for(i=0;i<8;i++)at+=(size_t)snprintf(t.source+at,sizeof(t.source)-at,"report(f%d()==f%d());",i,i);snprintf(t.source+at,sizeof(t.source)-at,"}%s",sink);}
 if(k==3){strcpy(t.input.names.names[0],"generic_human");t.input.catalogs[0].atr_bytes=original_atr;t.input.catalogs[0].atr_size=original_size;source(&t,"#using_animtree(\"generic_human\"); main(){report(%stand_shoot_run_back==%stand_shoot_run_back);}");}
 if(k==5)source(&t,"#using_animtree(\"fixture_a\"); main(){wait 0.05;report(%leaf0==%leaf0);}");
 if(k==6){R243MoveDeltaHost h={&t,move_delta,UINT64_C(0x4d43)};check(execution(&t),"public MoveDelta preflight execution syntax prerequisites");t.first=select_new(&t,&t.input,t.error,sizeof(t.error));check(t.first&&gsc_session_select_r243_move_delta(t.session,&h,t.error,sizeof(t.error)),"typed rejecting diagnostic provider selection");source(&t,"#using_animtree(\"fixture_a\"); main(){x=GetMoveDelta(%leaf0);}");check(prepare(&t,stack)&&t.queries==0,"MoveDelta complete preflight/binding without a query or delta");emit(&t);continue;}
 if(k==7){GscModuleFloatArithmeticProfile p={53,GSC_FLOAT_ROUND_NEAREST};check(gsc_session_select_float32_randomfloat(t.session,&p,t.error,sizeof(t.error)),"explicit scalar capability selected separately");source(&t,"#using_animtree(\"fixture_a\"); main(){report(randomfloat(0.2));report(%leaf0==%leaf0);}");}
 if(k==8){check(execution(&t),"downstream map arithmetic other preconditions");source(&t,"#using_animtree(\"fixture_a\"); main(){report(0.25+0.25);}");}
 t.first=select_new(&t,&t.input,t.error,sizeof(t.error));check(t.first,"independent declaration selection");
 if(k==0){memset(&t.input,0,sizeof(t.input));memset(t.atr,'?',sizeof(t.atr));check(run(&t,stack),"copied descriptor and ATR survive caller overwrite");t.previous_program=t.program;check(gsc_session_unload(t.session,t.id,t.error,sizeof(t.error)),"public unload retains owned namespace");fill(&t,1);t.second=select_new(&t,&t.input,t.error,sizeof(t.error));check(!t.second,"selection remains exclusive after unload");t.reloaded=run(&t,stack);check(t.reloaded&&t.program!=t.previous_program,"new program after reload uses retained namespace");}
 else if(k==4){t.phase=1;t.prepared=gsc_session_prepare_program(t.session,"diagnostic/ns.gsc",1,&t.id,t.error,sizeof(t.error));check(t.prepared,"program before resource retirement");t.program=gsc_session_prepared_program_identity(t.session,t.id);t.live=0;t.phase=2;t.runtime=gsc_session_prepare_runtime(t.session,t.id,t.error,sizeof(t.error));check(!t.runtime,"retirement refuses runtime preparation");}
 else if(k==8){t.root_map=gsc_session_select_root_map(t.session,&t.input.map_certificate,t.error,sizeof(t.error));check(!t.root_map,"metadata certificate cannot become root execution authority");t.second=gsc_session_select_map_animation_namespace(t.session,&t.input,t.error,sizeof(t.error));t.map_float=gsc_session_select_map_source_float(t.session,t.error,sizeof(t.error));check(!t.second&&!t.map_float&&run(&t,stack)&&t.outputs==1&&!t.draws,"metadata grants no root/map-float profile and preserves ordinary scalar math");}
 else{check(run(&t,stack),"actual namespaced VM start");if(k==1||k==5){if(k==5)t.live=0;t.phase=4;t.advanced=gsc_session_advance(t.session,t.id,50,t.error,sizeof(t.error));check(t.advanced==(k==1),"actual wait/resume resource-currentness outcome");}}
 emit(&t);}}
#endif
int main(int argc,char**argv){int stack;
#if NS_AVAILABLE
 FILE*f;long n;GscAnimationCatalog*catalog;char why[256];if(argc!=3||strcmp(argv[1],"run"))return 2;f=fopen(argv[2],"rb");check(f&&!fseek(f,0,SEEK_END)&&(n=ftell(f))>0&&n<=131072&&!fseek(f,0,SEEK_SET),"bounded private original ATR");original_atr=malloc((size_t)n);check(original_atr&&fread(original_atr,1,(size_t)n,f)==(size_t)n&&!fclose(f),"private original ATR read");original_size=(size_t)n;catalog=gsc_animation_catalog_parse("generic_human",original_atr,original_size,why,sizeof(why));check(catalog!=NULL,"actual production parser accepts winning original ATR");original_entries=gsc_animation_catalog_count(catalog);check(original_entries>0&&original_entries<=4096,"observed original declaration count");gsc_animation_catalog_free(catalog);
#else
 if(argc!=2||strcmp(argv[1],"run"))return 2;
#endif
 printf("NS_SOURCE {\"schema\":1,\"build_id\":\"%s\",\"configuration\":\"%s\",\"candidate\":%s,\"pointer_bytes\":%u,\"original_ATR_bytes\":%u,\"original_catalog_entries\":%u,\"diagnostic_metadata_certificate\":true,\"GAME_bank_authority\":false,\"Actor_or_MapReady_authority\":false,\"original_clip_decoder\":false}\n",NS_BUILD_ID,NS_CONFIGURATION,NS_AVAILABLE?"true":"false",(unsigned)sizeof(void*),(unsigned)original_size,(unsigned)original_entries);for(stack=0;stack<2;stack++)common(stack);
#if NS_AVAILABLE
 selectors();for(stack=0;stack<2;stack++)runtime_cases(stack);check(ordinal==52,"finite candidate group count");
#else
 check(ordinal==12,"finite unchanged control group count");
#endif
 free(original_atr);printf("NS_RESULT {\"schema\":1,\"status\":\"passed\",\"groups\":%u,\"query_calls\":0,\"genuine_Actor_start\":false,\"full_GAME_tick_claim\":false,\"production_speed_claim\":false}\n",ordinal);return 0;}
