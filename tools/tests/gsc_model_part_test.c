/* Existing production GetPartName contract; diagnostic typed leaf, no GAME bank. */
#include "gsc_fixture.h"
#include "gsc_session.h"
#include "gsc_model_part_build.h"
#include <stdio.h>
#include <stdlib.h>
#include <stdint.h>
#include <stdarg.h>
#include <string.h>

typedef struct {GscModelPartRequest request;int current_before,current_after,status,reply_length;} Query;
typedef struct {
 GscSession*session;GscModelPartHost host;uint64_t id,program,old_id,old_program;
 char source[4096],error[512],events[64];Query calls[4];int queries,event_count;
 int action,selected,second,prepared,runtime,started,advanced,reloaded,nested,stale;
 int invalid_refusals,reads,releases,outputs,values[16],id_fresh,program_fresh;
} Trial;
static Trial*active;static unsigned ordinal;static const char*row_name;static const char*row_backend;
static const char*const names[]={"default_unselected","invalid_selector_atomic_retry","copied_provider_duplicate_reload","late_selection_preserves_runtime","expression_and_statement","missing_model_runtime_error","nonstring_model_runtime_error","missing_index_forwarded","fractional_index_forwarded","string_index_forwarded","negative_index_forwarded","int32_max_forwarded","empty_model_forwarded","extra_arguments_order16","two_result_strings_are_owned","wait_preserves_result_and_clock","query_refusal","query_invalid_status","borrowed_request_mutation","empty_result_refused","unterminated_result_refused","max127_result","public_unload_reentry_and_current","local_script_shadow"};
static const char sink[]="report(v){s=getent(\"sink\",\"targetname\");s setorigin((v,0,0));}";
static const GscEntityRef sink_ref={1,4,9};
static void check(int ok,const char*what){if(!ok){fprintf(stderr,"MP_CHECK %s row=%s backend=%s\n",what,row_name?row_name:"setup",row_backend?row_backend:"setup");if(active){GscSessionSnapshot s;memset(&s,0,sizeof(s));if(active->session)gsc_session_snapshot(active->session,&s);fprintf(stderr,"MP_DIAG selected=%d prepared=%d runtime=%d started=%d advanced=%d queries=%d events=%s error=\"%.240s\" state=%d session_error=\"%.240s\"\n",active->selected,active->prepared,active->runtime,active->started,active->advanced,active->queries,active->events,active->error,s.state,s.error);}exit(1);}}
void G_Printf(const char*format,...){(void)format;check(0,"unexpected standalone GAME console");}
static int same_ref(const GscEntityRef*a,const GscEntityRef*b){return a&&b&&a->epoch==b->epoch&&a->slot==b->slot&&a->generation==b->generation;}
static void event(Trial*t,char c){check(t->event_count<63,"bounded event order");t->events[t->event_count++]=c;t->events[t->event_count]=0;}
static int validate(void*u,const GscEntityRef*r){(void)u;return same_ref(r,&sink_ref);}
static int lookup(void*u,const char*name,const char*field,GscEntityRef*out,int*found,char*error,size_t cap){(void)u;(void)error;(void)cap;check(!strcmp(name,"sink")&&!strcmp(field,"targetname"),"one authored diagnostic lookup");*found=1;*out=sink_ref;return 1;}
static int record(void*u,const GscEntityRef*r,const float xyz[3],char*error,size_t cap){Trial*t=u;(void)error;(void)cap;check(same_ref(r,&sink_ref)&&t->outputs<16&&xyz[0]>=-100.0f&&xyz[0]<=100.0f&&xyz[1]==0&&xyz[2]==0,"diagnostic sink identity/domain");check(xyz[0]==(float)(int)xyz[0],"exact diagnostic numeric result");event(t,'O');t->values[t->outputs++]=(int)xyz[0];return 1;}
static int fog(void*u,uint64_t id,int now,const GscFogEvent*v){(void)u;(void)id;(void)now;(void)v;check(0,"unexpected fog");return 0;}
static int read_source(void*u,const char*path,GscSessionSource*out,char*error,size_t cap){Trial*t=u;(void)error;(void)cap;check(!strcmp(path,"diagnostic/modelpart.gsc"),"one authored module only");t->reads++;out->data=t->source;out->size=strlen(t->source);out->token=t->source;return 1;}
static void release_source(void*u,const GscSessionSource*s){Trial*t=u;check(s->data==t->source&&s->token==t->source&&s->size==strlen(t->source),"exact authored source lease");t->releases++;}
#include "gsc_model_part_factory.inc"
static int query(void*u,const GscModelPartRequest*input,char out[128],char*error,size_t cap,int(*current)(void*),void*ctx){
 Trial*t=u;Query*q;GscSessionSnapshot s;char why[256];int n,status=1;
 check(t==active&&t->queries<4&&input&&out&&current&&memchr(input->model,0,128),"bounded typed diagnostic request");check(gsc_session_snapshot(t->session,&s)&&s.state==GSC_SESSION_RUNNING&&s.busy&&s.session_id==t->id&&s.logical_ms==input->now_ms&&(input->now_ms==0||input->now_ms==50),"actual running Session/logical clock witness");
 q=&t->calls[t->queries++];q->request=*input;q->current_before=current(ctx);check(q->current_before==1,"current borrowed query frame before leaf");event(t,'Q');
 if(strcmp(input->model,"fixture")||!input->index_valid||input->index<0||input->index>1)status=0;
 if(t->action==1)status=0;if(t->action==2)status=2;
 if(status==1){memset(out,0,128);strcpy(out,input->index==0?"part_zero":"part_one");}
 if(t->action==3)((GscModelPartRequest*)input)->model[0]='X';
 if(t->action==4)out[0]=0;if(t->action==5)memset(out,'x',128);if(t->action==6){memset(out,'p',127);out[127]=0;}
 if(t->action==7){t->nested=gsc_session_unload(t->session,t->id,why,sizeof(why));status=0;}
 q->current_after=current(ctx);check(q->current_after==(t->action==7?0:1),"actual current query frame after leaf/public cancellation");q->status=status;
 for(n=0;n<128&&out[n];n++){}q->reply_length=n;
 if(status!=1&&error&&cap)snprintf(error,cap,"diagnostic leaf refused; no GAME model resource/order proof");return status;
}
static void source(Trial*t,const char*body){int n=snprintf(t->source,sizeof(t->source),"%s%s",body,sink);check(n>0&&(size_t)n<sizeof(t->source),"bounded authored source");}
static void init(Trial*t,int k,int stack){memset(t,0,sizeof(*t));active=t;row_name=names[k];row_backend=stack?"stack":"legacy";t->selected=t->second=t->prepared=t->runtime=t->started=t->advanced=t->reloaded=t->nested=t->stale=-1;t->host.user=t;t->host.query=query;t->session=make_session(t);check(t->session!=NULL,"actual public R107 names constructor without RNG/resources");source(t,"main(){report(GetPartName(\"fixture\",0)==\"part_zero\");}");}
static int prepare(Trial*t,int stack){t->prepared=gsc_session_prepare_program(t->session,"diagnostic/modelpart.gsc",1,&t->id,t->error,sizeof(t->error));if(!t->prepared)return 0;t->program=gsc_session_prepared_program_identity(t->session,t->id);check(t->program,"public prepared Program identity");t->runtime=gsc_session_prepare_runtime(t->session,t->id,t->error,sizeof(t->error));if(!t->runtime)return 0;if(stack)check(gsc_session_select_stack_vm(t->session,t->id,t->error,sizeof(t->error)),"actual stack selection");return 1;}
static void run(Trial*t,int stack){if(prepare(t,stack))t->started=gsc_session_start(t->session,t->id,0,t->error,sizeof(t->error));}
static void emit(Trial*t){GscSessionSnapshot s;int i;check(gsc_session_snapshot(t->session,&s)&&t->reads==t->releases,"public terminal snapshot/source lifetime");printf("MP_CASE {\"schema\":1,\"case\":%u,\"name\":\"%s\",\"backend\":\"%s\",\"selected\":%d,\"second\":%d,\"prepared\":%d,\"runtime\":%d,\"started\":%d,\"advanced\":%d,\"reloaded\":%d,\"nested\":%d,\"stale\":%d,\"invalid_refusals\":%d,\"reads\":%d,\"releases\":%d,\"id_fresh\":%s,\"program_fresh\":%s,\"events\":\"%s\",\"outputs\":[",ordinal++,row_name,row_backend,t->selected,t->second,t->prepared,t->runtime,t->started,t->advanced,t->reloaded,t->nested,t->stale,t->invalid_refusals,t->reads,t->releases,t->id_fresh?"true":"false",t->program_fresh?"true":"false",t->events);
 for(i=0;i<t->outputs;i++)printf("%s%d",i?",":"",t->values[i]);printf("],\"queries\":[");for(i=0;i<t->queries;i++){Query*q=&t->calls[i];check(!strcmp(q->request.model,"fixture")||!q->request.model[0],"safe authored model name inventory");printf("%s{\"model\":\"%s\",\"index\":%d,\"index_valid\":%d,\"now_ms\":%d,\"current_before\":%d,\"current_after\":%d,\"status\":%d,\"reply_length\":%d}",i?",":"",q->request.model,(int)q->request.index,q->request.index_valid,q->request.now_ms,q->current_before,q->current_after,q->status,q->reply_length);}printf("],\"state\":%d,\"has_program\":%s,\"has_runtime\":%s,\"active_threads\":%d,\"sticky_error\":%s}\n",s.state,s.has_program?"true":"false",s.has_runtime?"true":"false",s.active_threads,s.error[0]?"true":"false");check(gsc_session_destroy(t->session,t->error,sizeof(t->error)),"public Session destruction");active=NULL;}
static void group(int k,int stack){Trial t;GscModelPartHost h,before;int i,n;char large[128];init(&t,k,stack);
 if(k==1){check(!gsc_session_select_model_part(NULL,&t.host,t.error,sizeof(t.error)),"NULL Session refused");t.invalid_refusals++;check(!gsc_session_select_model_part(t.session,NULL,t.error,sizeof(t.error)),"NULL provider refused");t.invalid_refusals++;h=t.host;h.query=NULL;check(!gsc_session_select_model_part(t.session,&h,t.error,sizeof(t.error)),"missing query refused");t.invalid_refusals++;h=t.host;before=h;check(!gsc_session_select_model_part(t.session,&h,(char*)&h,sizeof(h))&&!memcmp(&h,&before,sizeof(h)),"descriptor/error overlap atomic refusal");t.invalid_refusals++;}
 if(k==3){source(&t,"main(){report(7);}");check(prepare(&t,stack),"plain runtime prepared before late selector");t.selected=gsc_session_select_model_part(t.session,&t.host,t.error,sizeof(t.error));check(!t.selected,"late selection refused");t.started=gsc_session_start(t.session,t.id,0,t.error,sizeof(t.error));emit(&t);return;}
 if(k!=0){t.selected=gsc_session_select_model_part(t.session,&t.host,t.error,sizeof(t.error));check(t.selected,"existing model-part selection");}
 if(k==2){h=t.host;memset(&t.host,0,sizeof(t.host));t.second=gsc_session_select_model_part(t.session,&h,t.error,sizeof(t.error));check(!t.second,"duplicate refuses without replacing copied provider");}
 if(k==4)source(&t,"main(){report(GetPartName(\"fixture\",0)==\"part_zero\");GetPartName(\"fixture\",1);report(7);}");
 if(k==5)source(&t,"main(){GetPartName();}");if(k==6)source(&t,"main(){GetPartName(7,0);}");
 if(k==7)source(&t,"main(){GetPartName(\"fixture\");}");if(k==8)source(&t,"main(){GetPartName(\"fixture\",1.5);}");if(k==9)source(&t,"main(){GetPartName(\"fixture\",\"bad\");}");
 if(k==10)source(&t,"main(){GetPartName(\"fixture\",-1);}");if(k==11)source(&t,"main(){GetPartName(\"fixture\",2147483647);}");if(k==12)source(&t,"main(){GetPartName(\"\",0);}");
 if(k==13){n=snprintf(t.source,sizeof(t.source),"main(){report(GetPartName(model(),index(),extra(11),extra(12)");check(n>0,"arity source prefix");for(i=4;i<16;i++){int add=snprintf(t.source+n,sizeof(t.source)-(size_t)n,",0");check(add>0&&(size_t)add<sizeof(t.source)-(size_t)n,"16 argument source bound");n+=add;}check(snprintf(t.source+n,sizeof(t.source)-(size_t)n,")==\"part_zero\");}model(){report(10);return \"fixture\";}index(){report(20);return 0;}extra(v){report(v);return 99;}%s",sink)>0,"ordered string/index/ignored argument source");}
 if(k==14)source(&t,"main(){a=GetPartName(\"fixture\",0);b=GetPartName(\"fixture\",1);report(a==\"part_zero\");report(b==\"part_one\");}");
 if(k==15)source(&t,"main(){a=GetPartName(\"fixture\",0);wait 0.05;b=GetPartName(\"fixture\",1);report(a==\"part_zero\");report(b==\"part_one\");}");
 if(k>=16&&k<=22)t.action=k-15;
 if(k==21){memset(large,'p',127);large[127]=0;check(snprintf(t.source,sizeof(t.source),"main(){report(GetPartName(\"fixture\",0)==\"%s\");}%s",large,sink)>0,"bounded127 byte result comparison source");}
 if(k==23)source(&t,"main(){report(GetPartName(\"fixture\",0)==\"local_part\");}GetPartName(model,index){return \"local_part\";}");
 run(&t,stack);
 if(k==15){check(t.started&&!t.outputs,"actual wait holds first copied result");t.advanced=gsc_session_advance(t.session,t.id,50,t.error,sizeof(t.error));}
 if(k==2){check(t.started,"copied provider first run");t.old_id=t.id;t.old_program=t.program;check(gsc_session_unload(t.session,t.id,t.error,sizeof(t.error)),"public unload retains provider");t.stale=gsc_session_start(t.session,t.old_id,0,t.error,sizeof(t.error));check(!t.stale,"retired Session id refused before reload");run(&t,stack);t.reloaded=t.started;t.id_fresh=t.id!=t.old_id;t.program_fresh=t.program!=t.old_program;check(t.reloaded&&t.id_fresh&&t.program_fresh,"retained provider/new public identities after reload");}
 emit(&t);
}
int main(int argc,char**argv){int stack,k;if(argc!=2||strcmp(argv[1],"run"))return 2;printf("MP_SOURCE {\"schema\":1,\"build_id\":\"%s\",\"configuration\":\"%s\",\"pointer_bytes\":%u,\"existing_contract\":true,\"current_only_build\":true,\"primary_constructor\":\"R107_names_no_RNG_or_resources\",\"whole_production_VM_Session\":true,\"diagnostic_typed_leaf\":true,\"GAME_model_resource_authority\":false,\"GAME_resolution_before_GetInt1_execution_claim\":false,\"original_asset_access\":false,\"GameInit_calls\":0}\n",MP_BUILD_ID,MP_CONFIGURATION,(unsigned)sizeof(void*));for(stack=0;stack<2;stack++)for(k=0;k<24;k++)group(k,stack);check(ordinal==48,"finite48 existing-contract groups");printf("MP_RESULT {\"schema\":1,\"status\":\"passed\",\"groups\":48,\"GAME_authority\":false,\"genuine_model_resource_acceptance\":false,\"INIT_or_Actor_acceptance\":false,\"full_GAME_tick_claim\":false,\"production_speed_claim\":false}\n");return 0;}
