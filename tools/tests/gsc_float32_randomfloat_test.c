/* Whole production VM/Session, declared diagnostic entity and draw hosts. */
#include "gsc_fixture.h"
#include "gsc_session.h"
#include "gsc_float32_randomfloat_build.h"
#if RF32_AVAILABLE
#include "gsc_float32_randomfloat.h"
#endif
#include <stdio.h>
#include <stdlib.h>
#include <stdint.h>
#include <stdarg.h>
#include <string.h>

typedef struct {
 GscProgram *program;GscRuntime *runtime;GscSession *session;
 GscModuleFloatArithmeticProfile profile,program_input,runtime_input;
 uint32_t query_bits,output_bits,request_bound,draw;
 uint64_t request_operation,id;
 int query_integer,draw_calls,commits,outputs,fault,reads,releases,current_seen,reentry_return;
 char source[1024],error[512];
} Trial;
static int caseNumber;
int RF32_TestSetNextOp(GscRuntime *,uint64_t);
static const GscEntityRef ref={1,3,7};
static const char sink[]="report(v){e=getent(\"probe\",\"targetname\");e setorigin((v,0,0));}";
void G_Printf(const char *format,...) { (void)format;abort(); }
static void check(int ok,const char *what) {if(!ok){fprintf(stderr,"RF32_CHECK %s\n",what);exit(1);}}
static int fog(void*u,const GscFogEvent*v){(void)u;(void)v;return 0;}
static int sessionFog(void*u,uint64_t id,int now,const GscFogEvent*v){(void)id;(void)now;return fog(u,v);}
static int validate(void*u,const GscEntityRef*r){(void)u;return r&&r->epoch==ref.epoch&&r->slot==ref.slot&&r->generation==ref.generation;}
static int lookup(void*u,const char*n,const char*k,GscEntityRef*r,int*found,char*e,size_t c){
 (void)u;(void)e;(void)c;*found=!strcmp(n,"probe")&&!strcmp(k,"targetname");if(*found)*r=ref;return 1;
}
static int record(void*u,const GscEntityRef*r,const float xyz[3],char*e,size_t c){
 Trial*t=u;(void)e;(void)c;check(validate(u,r)&&t->outputs==0,"diagnostic sink identity/count");
 memcpy(&t->output_bits,xyz,4);t->outputs++;return 1;
}
static int query(void*u,int now,GscNativeQuery*q,char*e,size_t c){
 Trial*t=u;(void)now;(void)e;(void)c;check(!strcmp(q->name,"bound"),"typed query name");
 if(q->kind==GSC_QUERY_CVAR_FLOAT){memcpy(&q->float_value,&t->query_bits,4);return 1;}
 if(q->kind==GSC_QUERY_CVAR_INTEGER){q->integer_value=t->query_integer;return 1;}
 if(q->kind==GSC_QUERY_CVAR_STRING){strcpy(q->string_value,"diagnostic");return 1;}
 return 0;
}
static int sessionQuery(void*u,uint64_t id,int now,GscNativeQuery*q,char*e,size_t c){(void)id;return query(u,now,q,e,c);}
static int draw(void*u,int now,GscRandomFloatRequest*q,char*e,size_t c){
 Trial*t=u;GscSessionSnapshot snap;char why[256];(void)e;(void)c;
 t->draw_calls++;t->request_bound=q->bound_bits;t->request_operation=q->operation_id;
 check(now==0||now==50,"draw actual logical clock");check(q->operation_id&&q->draw15==UINT32_MAX,"draw operation intent");
 if(t->session){
  check(gsc_session_snapshot(t->session,&snap),"public Session snapshot");
  check(snap.state==GSC_SESSION_RUNNING&&snap.session_id==t->id&&snap.logical_ms==now&&snap.busy,"actual running Session witness");t->current_seen++;
 }
 /* Diagnostic owner commits before deliberate post-draw refusal, never rolls back. */
 t->commits++;q->draw15=t->draw;
 if(t->fault==1)return 0;
 if(t->fault==2)q->operation_id++;
 if(t->fault==3)q->bound_bits^=1;
 if(t->fault==4)q->draw15=32768;
 if(t->fault==5)t->reentry_return=gsc_advance(t->runtime,now+1);
 if(t->fault==6)t->reentry_return=gsc_session_unload(t->session,t->id,why,sizeof(why));
#if RF32_AVAILABLE
 if(t->fault==7)t->reentry_return=gsc_session_select_float32_randomfloat(t->session,&t->profile,why,sizeof(why));
#endif
 return 1;
}
static int sessionDraw(void*u,uint64_t id,int now,GscRandomFloatRequest*q,char*e,size_t c){Trial*t=u;check(t->id==id,"borrowed Session identity");return draw(u,now,q,e,c);}
static int readSource(void*u,const char*path,GscSessionSource*out,char*e,size_t c){
 Trial*t=u;char why[256];GscSessionSnapshot snap;(void)e;(void)c;
 check(!strcmp(path,"diagnostic/probe.gsc"),"authored source path");t->reads++;
 out->data=t->source;out->size=strlen(t->source);out->token=t;
 if(t->fault==8){check(gsc_session_snapshot(t->session,&snap),"read Session snapshot");t->reentry_return=gsc_session_unload(t->session,snap.session_id,why,sizeof(why));}
 return 1;
}
static void releaseSource(void*u,const GscSessionSource*source){Trial*t=u;check(source->token==t&&source->data==t->source&&source->size==strlen(t->source),"source lease unchanged");t->releases++;}
/* Generated argument wiring follows exact current public factory signatures. */
#include "gsc_float32_randomfloat_factory.inc"

static void init(Trial*t,const char*body){memset(t,0,sizeof(*t));t->profile.precision_bits=53;t->profile.rounding=0;t->query_bits=UINT32_C(0x3e4ccccd);t->query_integer=511;t->draw=16383;t->output_bits=UINT32_C(0xdeadbeef);t->reentry_return=-1;check(snprintf(t->source,sizeof(t->source),"%s%s",body,sink)>0,"source construction");}
static void emit(Trial*t,const char*name,int stack,int typed,int link,int start,int advance){
 printf("RF32_CASE {\"schema\":1,\"case\":%d,\"name\":\"%s\",\"backend\":\"%s\",\"typed\":%s,\"precision_bits\":%u,\"rounding\":%u,\"link\":%s,\"start\":%s,\"advance\":%s,\"outputs\":%d,\"output_bits\":%u,\"draw_calls\":%d,\"commits\":%d,\"request_bound\":%u,\"request_operation\":%llu,\"reads\":%d,\"releases\":%d,\"current_seen\":%d,\"reentry_return\":%d}\n",caseNumber++,name,stack?"stack":"legacy",typed?"true":"false",t->profile.precision_bits,t->profile.rounding,link?"true":"false",start?"true":"false",advance?"true":"false",t->outputs,t->output_bits,t->draw_calls,t->commits,t->request_bound,(unsigned long long)t->request_operation,t->reads,t->releases,t->current_seen,t->reentry_return);
}
static int prepare(Trial*t,int stack,int typed,int runtimeMode,int drawHost){
 t->program=gsc_program_create_with_dynamic_randomfloat();check(t->program!=NULL,"Program create");
#if RF32_AVAILABLE
 if(typed){t->program_input=t->profile;check(gsc_program_select_float32_randomfloat(t->program,&t->program_input),"Program typed select");t->program_input.precision_bits=25;t->program_input.rounding=4;}
#else
 check(!typed,"control has no new capability");
#endif
 check(gsc_module_compile(t->program,"diagnostic/probe",t->source,t->error,sizeof(t->error)),"whole authored compile");
 if(!gsc_program_link_with_dynamic_randomfloat(t->program,"diagnostic/probe",t->error,sizeof(t->error)))return 0;
 t->runtime=makeRuntime(t,drawHost);if(!t->runtime)return 1;
#if RF32_AVAILABLE
 if(typed&&runtimeMode){t->runtime_input=t->profile;if(runtimeMode==2)t->runtime_input.rounding=(t->runtime_input.rounding+1)%4;check(gsc_runtime_select_float32_randomfloat(t->runtime,&t->runtime_input)==(runtimeMode==1),"Runtime exact copied-profile selection");t->runtime_input.precision_bits=25;t->runtime_input.rounding=4;}
#endif
 if(stack)check(gsc_runtime_select_stack_vm(t->runtime,t->error,sizeof(t->error)),"actual stack selection");return 1;
}
static void cleanup(Trial*t){if(t->runtime)gsc_runtime_free(t->runtime);if(t->program)gsc_program_free(t->program);if(t->session)check(gsc_session_destroy(t->session,t->error,sizeof(t->error)),"Session destroy");}
static void runRuntime(Trial*t,const char*name,int stack,int typed,int runtimeMode,int drawHost){int link,start=0;link=prepare(t,stack,typed,runtimeMode,drawHost);if(t->runtime)start=gsc_start(t->runtime);emit(t,name,stack,typed,link,start,0);cleanup(t);}
static void defaults(int stack){
 Trial t;
 init(&t,"main(){report(randomfloat(0.25));}");runRuntime(&t,"default_exact",stack,0,0,1);
 init(&t,"main(){b=getcvarfloat(\"bound\");report(randomfloat(b));}");runRuntime(&t,"default_decimal_refused",stack,0,0,1);
 init(&t,"main(){b=getcvarint(\"bound\");report(randomfloat(b));}");runRuntime(&t,"default_integer511",stack,0,0,1);
 init(&t,"main(){b=getcvarint(\"bound\");report(randomfloat(b));}");t.query_integer=513;runRuntime(&t,"default_integer513_refused",stack,0,0,1);
 init(&t,"main(){report(randomfloat());}");runRuntime(&t,"default_missing",stack,0,0,1);
 init(&t,"main(){b=getcvar(\"bound\");report(randomfloat(b));}");runRuntime(&t,"default_string_refused",stack,0,0,1);
 init(&t,"main(){report(randomfloat(0.25));}");t.fault=1;runRuntime(&t,"default_host_refused",stack,0,0,1);
 init(&t,"main(){report(randomfloat(0.25));}");t.fault=2;runRuntime(&t,"default_reply_changed",stack,0,0,1);
}
static void exhaustion(int stack,int typed){
 Trial t;int start;
 init(&t,"main(){randomfloat(0.25);randomfloat(0.25);}");
 check(prepare(&t,stack,typed,typed,1)&&t.runtime,"exhaustion actual runtime");
 check(RF32_TestSetNextOp(t.runtime,UINT64_MAX),"declared owned Runtime counter fault seam");start=gsc_start(t.runtime);
 check(!start&&t.draw_calls==1&&t.commits==1&&!t.outputs&&t.request_operation==UINT64_MAX&&strstr(gsc_runtime_error(t.runtime),"randomfloat operation token exhausted"),"MAX reserves once then exhaustion refuses without rollback");
 printf("RF32_EXHAUSTION {\"schema\":1,\"backend\":\"%s\",\"typed\":%s,\"owned_Runtime_counter_fault_seam\":true,\"first_operation\":%llu,\"draw_calls\":1,\"commits\":1,\"outputs\":0,\"start\":false,\"GAME_owner_writes\":0}\n",stack?"stack":"legacy",typed?"true":"false",(unsigned long long)t.request_operation);cleanup(&t);
}
#if RF32_AVAILABLE
static void typedCases(int stack){
 Trial t;unsigned p,rc;char name[64];
 for(p=0;p<3;p++)for(rc=0;rc<4;rc++){
  init(&t,"main(){report(randomfloat(0.2,99));}");t.profile.precision_bits=p==0?24:p==1?53:64;t.profile.rounding=rc;
  snprintf(name,sizeof(name),"typed_pc%u_rc%u",t.profile.precision_bits,rc);runRuntime(&t,name,stack,1,1,1);
 }
 for(p=0;p<3;p++)for(rc=0;rc<4;rc++){
  init(&t,"main(){b=getcvarint(\"bound\");report(randomfloat(b));}");t.query_integer=16777217;t.profile.precision_bits=p==0?24:p==1?53:64;t.profile.rounding=rc;
  snprintf(name,sizeof(name),"typed_int_pc%u_rc%u",t.profile.precision_bits,rc);runRuntime(&t,name,stack,1,1,1);
 }
 init(&t,"main(){report(randomfloat(513));}");runRuntime(&t,"typed_literal_integer513",stack,1,1,1);
 init(&t,"main(){b=getcvarfloat(\"bound\");report(randomfloat(b));}");runRuntime(&t,"typed_dynamic_decimal",stack,1,1,1);
 init(&t,"main(){report(randomfloat(-0.2));}");runRuntime(&t,"typed_negative_decimal",stack,1,1,1);
 init(&t,"main(){b=getcvarfloat(\"bound\");report(randomfloat(b));}");t.query_bits=UINT32_C(0x80000000);runRuntime(&t,"typed_negative_zero",stack,1,1,1);
 init(&t,"main(){b=getcvarfloat(\"bound\");report(randomfloat(b));}");t.query_bits=UINT32_C(0x08000000);runRuntime(&t,"typed_min_admitted",stack,1,1,1);
 init(&t,"main(){b=getcvarfloat(\"bound\");report(randomfloat(b));}");t.query_bits=UINT32_C(0x07ffffff);runRuntime(&t,"typed_subthreshold_refused",stack,1,1,1);
 init(&t,"main(){report(randomfloat(513.0));}");runRuntime(&t,"typed_float513",stack,1,1,1);
 init(&t,"main(){b=getcvarint(\"bound\");report(randomfloat(b));}");t.query_integer=513;runRuntime(&t,"typed_integer513",stack,1,1,1);
 init(&t,"main(){report(randomfloat(0.2));}");runRuntime(&t,"typed_runtime_unselected",stack,1,0,1);
 init(&t,"main(){report(randomfloat(0.2));}");runRuntime(&t,"typed_runtime_mismatch",stack,1,2,1);
 init(&t,"main(){report(randomfloat(0.2));}");runRuntime(&t,"typed_draw_host_missing",stack,1,0,0);
 init(&t,"main(){report(randomfloat(0.2));}");t.fault=5;runRuntime(&t,"typed_runtime_reentry",stack,1,1,1);
 init(&t,"main(){report(randomfloat(0.2));}");t.fault=3;runRuntime(&t,"typed_reply_changed",stack,1,1,1);
}
static void sessionCase(int stack,int k){
 static const char*names[]={"session_current","session_profile_copy_wait","session_invalid_then_valid","session_late_selector","session_unload_reentry","session_selector_reentry","session_read_reentry","session_bad_operation","session_bad_bound","session_draw_overflow","session_reset_stale_id","session_missing_draw","session_integer513"};
 Trial t;GscModuleFloatArithmeticProfile input;GscSessionSnapshot snap;uint64_t oldId=0;int selected,loaded,start=0,advance=0;
 init(&t,k==1?"main(){wait 0.05;report(randomfloat(0.2));}":"main(){report(randomfloat(0.2));}");
 if(k==12)init(&t,"main(){wait 0.05;report(randomfloat(513));}");
 if(k==4)t.fault=6;if(k==5)t.fault=7;if(k==6)t.fault=8;if(k==7)t.fault=2;if(k==8)t.fault=3;if(k==9)t.fault=4;
 t.session=makeSession(&t,k!=11);check(t.session!=NULL,"Session factory");input=t.profile;
 if(k==2){input.precision_bits=25;check(!gsc_session_select_float32_randomfloat(t.session,&input,t.error,sizeof(t.error)),"invalid Session profile refusal");input=t.profile;}
 selected=gsc_session_select_float32_randomfloat(t.session,&input,t.error,sizeof(t.error));check(selected==(k!=11),"Session selector result");
 if(k==1){input.precision_bits=24;input.rounding=3;}
 loaded=gsc_session_load(t.session,"diagnostic/probe.gsc",1,&t.id,t.error,sizeof(t.error));
 if(k==6)check(!loaded&&t.reads==1&&t.releases==1,"source callback abort releases once");
 if(loaded){
  if(k==3)check(!gsc_session_select_float32_randomfloat(t.session,&input,t.error,sizeof(t.error)),"late Session profile refusal");
  if(stack)check(gsc_session_select_stack_vm(t.session,t.id,t.error,sizeof(t.error)),"Session actual stack VM");
  if(k==10){
   oldId=t.id;check(gsc_session_unload(t.session,t.id,t.error,sizeof(t.error)),"actual Session unload");
   check(gsc_session_load(t.session,"diagnostic/probe.gsc",1,&t.id,t.error,sizeof(t.error))&&t.id!=oldId,"fresh Session identity/profile");
   check(!gsc_session_start(t.session,oldId,100,t.error,sizeof(t.error)),"stale start refused");
   if(stack)check(gsc_session_select_stack_vm(t.session,t.id,t.error,sizeof(t.error)),"replacement actual stack");
  }
  start=gsc_session_start(t.session,t.id,100,t.error,sizeof(t.error));
  if((k==1||k==12)&&start)advance=gsc_session_advance(t.session,t.id,150,t.error,sizeof(t.error));
 }
 check(gsc_session_snapshot(t.session,&snap),"Session final snapshot");
 if(k==11)check(!loaded&&!t.draw_calls,"missing host refuses before draw");
 emit(&t,names[k],stack,1,loaded,start,advance);cleanup(&t);
}
static void selectors(void){
 GscProgram*g;GscModuleFloatArithmeticProfile p={53,0},bad={25,0};int n=0,a,b;
 g=gsc_program_create_with_dynamic_randomfloat();check(g!=NULL,"selector Program");
 check(!gsc_program_select_float32_randomfloat(g,&bad),"invalid Program profile atomic");
 check(gsc_program_select_float32_randomfloat(g,&p),"valid after invalid");
 check(!gsc_program_select_float32_randomfloat(g,&p),"duplicate Program refusal");
 check(!gsc_program_select_module_float_arithmetic(g,"diagnostic/probe",&p),"typed then module refusal");
 check(!gsc_program_select_map_source_float(g),"typed then map refusal");
 check(gsc_program_select_anim_data(g)&&gsc_program_select_r232_turret_animations(g),"typed then actual Program namespace prerequisites");
 check(!gsc_program_select_r232_randomfloat_range(g),"typed then range refusal");
 check(!gsc_program_select_r232_source_float_arithmetic(g),"typed then R232 refusal");n+=7;gsc_program_free(g);
 g=gsc_program_create_with_dynamic_randomfloat();a=gsc_program_select_module_float_arithmetic(g,"diagnostic/probe",&p);b=gsc_program_select_float32_randomfloat(g,&p);check(a&&!b,"module then typed refusal");n++;gsc_program_free(g);
 g=gsc_program_create_with_dynamic_randomfloat();a=gsc_program_select_map_source_float(g);b=gsc_program_select_float32_randomfloat(g,&p);check(a&&!b,"map then typed refusal");n++;gsc_program_free(g);
 g=gsc_program_create_with_dynamic_randomfloat();check(gsc_program_select_anim_data(g)&&gsc_program_select_r232_turret_animations(g),"actual Program declared namespace setup");a=gsc_program_select_r232_randomfloat_range(g);b=gsc_program_select_float32_randomfloat(g,&p);check(a&&!b,"range then typed refusal");n++;a=gsc_program_select_r232_source_float_arithmetic(g);b=gsc_program_select_float32_randomfloat(g,&p);check(a&&!b,"R232 then typed refusal");n++;gsc_program_free(g);
 printf("RF32_SELECTORS {\"schema\":1,\"public_Program_checks\":%d,\"GAME_authority\":false,\"Session_reverse_resource_guard_source_only\":true}\n",n);
}
static void domains(int stack){
 static const uint32_t bits[]={UINT32_C(0x7f800000),UINT32_C(0xff800000),UINT32_C(0x7fc00000),UINT32_C(0x00000001),UINT32_C(0x00800000),UINT32_C(0x07ffffff)};
 Trial t;int k,link,start;const char*error;
 for(k=0;k<6;k++){
  init(&t,"main(){b=getcvarfloat(\"bound\");report(randomfloat(b));}");t.query_bits=bits[k];link=prepare(&t,stack,1,1,1);check(link&&t.runtime,"domain authored linked runtime");start=gsc_start(t.runtime);error=gsc_runtime_error(t.runtime);
  check(!start&&!t.outputs&&!t.draw_calls&&!t.commits,"domain refusal before RNG draw");
  check(strstr(error,k<3?"native cvar query host changed intent or returned invalid value":"randomfloat argument 0 outside selected exact-dyadic domain")!=NULL,"source-qualified domain refusal stage");
  printf("RF32_DOMAIN {\"schema\":1,\"backend\":\"%s\",\"index\":%d,\"bits\":%u,\"stage\":\"%s\",\"link\":true,\"start\":false,\"draw_calls\":0,\"commits\":0,\"outputs\":0}\n",stack?"stack":"legacy",k,bits[k],k<3?"upstream_finite_native_query":"typed_randomfloat_bound");cleanup(&t);
 }
}
#endif
int main(int argc,char**argv){int stack,k;(void)argv;if(argc!=1)return 2;
 printf("RF32_SOURCE {\"schema\":1,\"build_id\":\"%s\",\"configuration\":\"%s\",\"candidate\":%s,\"pointer_bytes\":%u,\"profile_bytes\":%u,\"whole_production_VM\":true,\"diagnostic_hosts\":true,\"GAME_authority\":false,\"original_DLL_calls\":0}\n",RF32_BUILD_ID,RF32_CONFIGURATION,RF32_AVAILABLE?"true":"false",(unsigned)sizeof(void*),(unsigned)sizeof(GscModuleFloatArithmeticProfile));
 for(stack=0;stack<2;stack++){defaults(stack);
#if RF32_AVAILABLE
 typedCases(stack);for(k=0;k<13;k++)sessionCase(stack,k);
#else
 (void)k;
#endif
 }
 for(stack=0;stack<2;stack++){
  exhaustion(stack,0);
#if RF32_AVAILABLE
  exhaustion(stack,1);
#endif
 }
#if RF32_AVAILABLE
 for(stack=0;stack<2;stack++)domains(stack);
 selectors();
#endif
 check(caseNumber==(RF32_AVAILABLE?116:16),"finite case count");
 printf("RF32_RESULT {\"schema\":1,\"status\":\"passed\",\"cases\":%d,\"legacy_stack_backends\":2,\"GAME_authority\":false,\"original_DLL_calls\":0}\n",caseNumber);return 0;
}
