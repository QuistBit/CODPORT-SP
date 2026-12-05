/* Whole production VM/Session and shared draw interface, no GAME authority. */
#define main inherited_randomfloat_main
#include "gsc_float32_randomfloat_test.c"
#undef main
static int rangeCases;
static void rangeSession(int stack,int k,int unsupported,unsigned pc,unsigned rc){
 Trial t;int selected,loaded,start=0,advance=0,good,expectedDraws;uint32_t first;const char*body;
 body=k==1?"main(){b=getcvarint(\"bound\");report(randomFloatRange(b,514));}":k==2?"main(){b=getcvarint(\"bound\");report(randomFloatRange(16777215,b));}":k==3?"main(){report(randomFloatRange(-1,1));}":k==4?"main(){report(randomFloatRange(1,1));}":k==5?"main(){report(randomFloatRange(1,0));}":k==6?"main(){report(randomFloatRange(0,16777218));}":k==7?"main(){report(randomFloatRange(1));}":k==8?"main(){report(randomFloatRange(\"bad\",1));}":k==14?"main(){wait 0.05; report(randomFloatRange(0.2,0.8));}":k==15?"main(){randomfloat(1.0);report(randomFloatRange(0.2,0.8));}":k==16?"main(){randomFloatRange(0.2,0.8);report(randomfloat(0.2));}":k==18?"main(){b=getcvarint(\"bound\");report(randomFloatRange(16777216,b));}":k==19?"main(){b=getcvarfloat(\"bound\");report(randomFloatRange(0,b));}":k==22?"main(){b=getcvarint(\"bound\");report(randomFloatRange(b,0));}":"main(){report(randomFloatRange(0.2,0.8));}";
 if(unsupported)body="main(){report(randomfloat(0.2));}";
 init(&t,body);t.profile.precision_bits=pc;t.profile.rounding=rc;
 if(k==1)t.query_integer=513;if(k==2||k==18)t.query_integer=16777217;if(k==19)t.query_bits=1;if(k==20)t.draw=0;if(k==21)t.draw=32767;if(k==22)t.query_integer=INT32_MIN;
 if(k==9)t.fault=2;if(k==10)t.fault=3;if(k==11)t.fault=4;if(k==12)t.fault=6;if(k==13)t.fault=1;
 t.session=makeSession(&t,1);check(t.session!=NULL,"actual Session");check(!gsc_session_select_float32_random_range(t.session,t.error,sizeof(t.error)),"range requires explicitly selected typed payload first");
 check(gsc_session_select_float32_randomfloat(t.session,&t.profile,t.error,sizeof(t.error)),"copied explicit payload profile");
 selected=gsc_session_select_float32_random_range(t.session,t.error,sizeof(t.error));check(selected==!unsupported,"range profile admission");
 if(selected){check(!gsc_session_select_float32_random_range(t.session,t.error,sizeof(t.error)),"duplicate range refused");check(!gsc_session_select_r232_randomfloat_range(t.session,t.error,sizeof(t.error)),"old R232 profile remains separate");}
 loaded=gsc_session_prepare_program(t.session,"diagnostic/probe.gsc",1,&t.id,t.error,sizeof(t.error));
 if(loaded){check(gsc_session_prepare_runtime(t.session,t.id,t.error,sizeof(t.error)),"actual Runtime prepared");if(stack)check(gsc_session_select_stack_vm(t.session,t.id,t.error,sizeof(t.error)),"actual stack selection");check(!gsc_session_select_float32_random_range(t.session,t.error,sizeof(t.error)),"late profile refused");start=gsc_session_start(t.session,t.id,0,t.error,sizeof(t.error));
  if(k==14&&start)advance=gsc_session_advance(t.session,t.id,50,t.error,sizeof(t.error));
  if(k==17&&start){uint64_t old=t.id;first=t.output_bits;check(gsc_session_unload(t.session,t.id,t.error,sizeof(t.error)),"unload selected profile");check(!gsc_session_advance(t.session,old,50,t.error,sizeof(t.error)),"stale Session refused");t.outputs=0;check(gsc_session_prepare_program(t.session,"diagnostic/probe.gsc",1,&t.id,t.error,sizeof(t.error))&&gsc_session_prepare_runtime(t.session,t.id,t.error,sizeof(t.error)),"reload selected profile");if(stack)check(gsc_session_select_stack_vm(t.session,t.id,t.error,sizeof(t.error)),"reload stack");start=gsc_session_start(t.session,t.id,0,t.error,sizeof(t.error));check(start&&t.output_bits==first,"reloaded profile and fresh operation identity");}
 }
 good=unsupported||k<4||k==14||k==15||k==16||k==17||k==19||k==20||k==21;
 expectedDraws=(k>=4&&k<=8)||k==18||k==22?0:k==15||k==16||k==17?2:1;
 if(unsupported)expectedDraws=1;
 check((k==14?advance:start)==good&&t.outputs==(good?1:0)&&t.draw_calls==expectedDraws&&t.commits==expectedDraws,"actual completion/draw commitment");check(t.reads==t.releases,"source lease lifetime");
 printf("RANGE_CASE {\"case\":%d,\"backend\":\"%s\",\"unsupported\":%s,\"pc\":%u,\"rc\":%u,\"success\":%s,\"bits\":%u,\"draws\":%d,\"operation\":%llu,\"selected\":%s}\n",k,stack?"stack":"control",unsupported?"true":"false",pc,rc,good?"true":"false",t.output_bits,t.draw_calls,(unsigned long long)t.request_operation,selected?"true":"false");rangeCases++;cleanup(&t);
}
static void rangeExhaustion(int stack){Trial t;int start;
 init(&t,"main(){randomFloatRange(0.2,0.8);randomFloatRange(0.2,0.8);}");t.program=gsc_program_create_with_dynamic_randomfloat();check(t.program&&gsc_program_select_float32_randomfloat(t.program,&t.profile)&&gsc_program_select_float32_random_range(t.program),"actual Program selectors");
 check(gsc_module_compile(t.program,"diagnostic/probe",t.source,t.error,sizeof(t.error))&&gsc_program_link_with_dynamic_randomfloat(t.program,"diagnostic/probe",t.error,sizeof(t.error)),"actual Program link");t.runtime=makeRuntime(&t,1);check(t.runtime&&gsc_runtime_select_float32_randomfloat(t.runtime,&t.profile)&&gsc_runtime_select_float32_random_range(t.runtime),"actual Runtime selection");if(stack)check(gsc_runtime_select_stack_vm(t.runtime,t.error,sizeof(t.error)),"stack exhaustion");check(RF32_TestSetNextOp(t.runtime,UINT64_MAX),"owned counter fault seam");start=gsc_start(t.runtime);check(!start&&t.draw_calls==1&&t.commits==1&&t.request_operation==UINT64_MAX&&!t.outputs,"one reservation then exhaustion without second draw or rollback");printf("RANGE_COUNTER {\"backend\":\"%s\",\"draws\":1,\"operation\":%llu}\n",stack?"stack":"control",(unsigned long long)t.request_operation);cleanup(&t);rangeCases++;
}
int main(void){int stack,k,p,rc;static const unsigned pcs[]={24,53,64};for(stack=0;stack<2;stack++){
 for(k=0;k<23;k++)rangeSession(stack,k,0,53,0);
 for(p=0;p<3;p++)for(rc=0;rc<4;rc++)if(pcs[p]!=53||rc)rangeSession(stack,0,1,pcs[p],(unsigned)rc);
 rangeExhaustion(stack);
 }check(rangeCases==70,"finite case count");printf("RANGE_RESULT {\"status\":\"passed\",\"cases\":70,\"GAME_authority\":false}\n");return 0;}
