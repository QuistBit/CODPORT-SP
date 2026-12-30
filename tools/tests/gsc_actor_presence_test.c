/* Actual VM/Session isAI transport. Diagnostic typed leaves, no GAME authority. */
#include "gsc_fixture.h"
#include "gsc_session.h"
#include "gsc_declaration_namespace.h"
#include "gsc_declaration_namespace_build.h"
#if NS_AVAILABLE
#include "gsc_actor_presence.h"
#endif
#include <stdio.h>
#include <stdlib.h>
#include <stdint.h>
#include <stdarg.h>
#include <string.h>

typedef struct {
 GscSession*session;uint64_t id,program,old_id,old_program,serial;
 GscActorPresenceHost host;GscSessionMapAnimationSelection metadata;
 char source[4096],error[512],events[64];int event_count;
 unsigned generation;int action,live,phase,certificates[4];
 int selected,second,namespaced,prepared,runtime,started,advanced,reloaded,nested;
 int invalid_refusals,reads,releases,presence_reads,presence_current,outputs,values[16];
 int times[16],time_count,id_fresh,program_fresh,reference_checked;
} Trial;
static Trial*active;static unsigned ordinal;static const char*row_name;static const char*row_backend;
static const char*const common_names[]={"default_isai_unresolved","old_r233_requires_turret","old_map_requires_root","namespace_is_not_presence","local_isai_script_shadow","ordinary_scalar_preserved"};
static const char*const selected_names[]={"invalid_selector_atomic_retry","copied_provider_duplicate_reload","late_selector_preserves_runtime","missing_argument_held","arity_and_argument_order","nonentities_are_false","diagnostic_serial_true","diagnostic_serial_zero_false","diagnostic_current_false","read_refusal","read_invalid_status","current_invalid_status","read_borrowed_identity_mutation","current_borrowed_identity_mutation","stale_after_wait","reuse_during_read","reuse_during_current","namespace_before_presence","presence_before_namespace_retirement","unload_reentry_during_read","unload_reentry_during_current","wait_resume_stable"};
static const char sink[]="report(v){s=getent(\"sink\",\"targetname\");s setorigin((v,0,0));}";
static const GscEntityRef sink_ref={1,4,9};
static void check(int ok,const char*what){if(!ok){fprintf(stderr,"AP_CHECK %s row=%s backend=%s\n",what,row_name?row_name:"setup",row_backend?row_backend:"setup");if(active){GscSessionSnapshot s;memset(&s,0,sizeof(s));if(active->session)gsc_session_snapshot(active->session,&s);fprintf(stderr,"AP_DIAG selected=%d prepared=%d runtime=%d started=%d advanced=%d read=%d current=%d events=%s error=\"%.240s\" state=%d session_error=\"%.240s\"\n",active->selected,active->prepared,active->runtime,active->started,active->advanced,active->presence_reads,active->presence_current,active->events,active->error,s.state,s.error);}exit(1);}}
void G_Printf(const char*format,...){(void)format;check(0,"unexpected standalone GAME console");}
static int same_ref(const GscEntityRef*a,const GscEntityRef*b){return a&&b&&a->epoch==b->epoch&&a->slot==b->slot&&a->generation==b->generation;}
static void event(Trial*t,char c){check(t->event_count<63,"bounded event order");t->events[t->event_count++]=c;t->events[t->event_count]=0;}
static void witness(Trial*t){GscSessionSnapshot s;check(gsc_session_snapshot(t->session,&s)&&s.busy&&s.state==GSC_SESSION_RUNNING&&s.session_id==t->id&&t->time_count<16,"actual running Session callback witness");check(s.logical_ms==0||s.logical_ms==50,"original logical wait step");t->times[t->time_count++]=s.logical_ms;}
static int validate(void*u,const GscEntityRef*r){Trial*t=u;GscEntityRef target={1,3,t->generation};return same_ref(r,&target)||same_ref(r,&sink_ref);}
static int lookup(void*u,const char*name,const char*field,GscEntityRef*out,int*found,char*error,size_t cap){Trial*t=u;(void)error;(void)cap;check(!strcmp(field,"targetname"),"authored diagnostic lookup key");*found=1;if(!strcmp(name,"target")){GscEntityRef ref={1,3,t->generation};*out=ref;}else{check(!strcmp(name,"sink"),"authored diagnostic lookup name");*out=sink_ref;}return 1;}
static int record(void*u,const GscEntityRef*r,const float xyz[3],char*error,size_t cap){Trial*t=u;(void)error;(void)cap;check(same_ref(r,&sink_ref)&&t->outputs<16&&xyz[0]>=-100.0f&&xyz[0]<=100.0f&&xyz[1]==0&&xyz[2]==0,"diagnostic sink identity/domain");check(xyz[0]==(float)(int)xyz[0],"exact diagnostic integer result");event(t,'O');t->values[t->outputs++]=(int)xyz[0];return 1;}
static int fog(void*u,uint64_t id,int now,const GscFogEvent*v){(void)u;(void)id;(void)now;(void)v;check(0,"unexpected fog");return 0;}
static int query(void*u,uint64_t id,int now,GscNativeQuery*q,char*error,size_t cap){(void)u;(void)id;(void)now;(void)q;(void)error;(void)cap;check(0,"unexpected scalar native query");return 0;}
static int draw(void*u,uint64_t id,int now,GscRandomFloatRequest*q,char*error,size_t cap){(void)u;(void)id;(void)now;(void)q;(void)error;(void)cap;check(0,"no RNG capability exercised");return 0;}
static int console_gate(void*u,uint64_t id,int now,int kind,int phase,int*enabled,char*error,size_t cap){(void)u;(void)id;(void)now;(void)kind;(void)phase;(void)enabled;(void)error;(void)cap;check(0,"unexpected console gate");return 0;}
static int console_emit(void*u,uint64_t id,int now,const GscConsoleEvent*v,char*error,size_t cap){(void)u;(void)id;(void)now;(void)v;(void)error;(void)cap;check(0,"unexpected console output");return 0;}
static int read_source(void*u,const char*path,GscSessionSource*out,char*error,size_t cap){Trial*t=u;(void)error;(void)cap;check(!strcmp(path,"diagnostic/presence.gsc"),"one authored module only");t->reads++;out->data=t->source;out->size=strlen(t->source);out->token=t->source;return 1;}
static void release_source(void*u,const GscSessionSource*s){Trial*t=u;check(s->data==t->source&&s->token==t->source&&s->size==strlen(t->source),"exact authored source lease");t->releases++;}
#include "gsc_declaration_namespace_factory.inc"
static int certificate(uint64_t receipt){Trial*t=active;check(t&&receipt==UINT64_C(0xd46)&&t->phase>=0&&t->phase<4,"owned authored declaration metadata only");t->certificates[t->phase]++;return t->live;}
static int presence_read(void*u,const GscEntityRef*r,uint64_t*out,char*error,size_t cap){Trial*t=u;char why[256];(void)error;(void)cap;check(t==active&&r&&r->epoch==1&&r->slot==3&&r->generation==7,"typed diagnostic target read identity");t->reference_checked++;witness(t);event(t,'R');t->presence_reads++;*out=t->serial;
 if(t->action==1)return 0;if(t->action==2)return 2;
 if(t->action==4)((GscEntityRef*)r)->generation++;
 if(t->action==6)t->generation++;
 if(t->action==8&&t->presence_reads==2)t->live=0;
 if(t->action==9)t->nested=gsc_session_unload(t->session,t->id,why,sizeof(why));
 return 1;
}
static int presence_current(void*u,const GscEntityRef*r,uint64_t serial){Trial*t=u;char why[256];check(t==active&&r&&r->epoch==1&&r->slot==3&&r->generation==7&&serial==t->serial,"same diagnostic observation serial/current identity");t->reference_checked++;witness(t);event(t,'C');t->presence_current++;
 if(t->action==3)return 2;if(t->action==5)((GscEntityRef*)r)->generation++;
 if(t->action==7)t->generation++;
 if(t->action==10)t->nested=gsc_session_unload(t->session,t->id,why,sizeof(why));
 return t->action==11?0:1;
}
static int select_presence(Trial*t,const GscActorPresenceHost*h,char*error,size_t cap){
#if NS_AVAILABLE
 return gsc_session_select_actor_presence(t->session,h,error,cap);
#else
 (void)t;(void)h;(void)error;(void)cap;return 0;
#endif
}
static void source(Trial*t,const char*body){int n=snprintf(t->source,sizeof(t->source),"%s%s",body,sink);check(n>0&&(size_t)n<sizeof(t->source),"bounded authored source");}
static void init(Trial*t,const char*name,int stack){int metadata;memset(t,0,sizeof(*t));active=t;row_name=name;row_backend=stack?"stack":"legacy";t->generation=7;t->serial=UINT64_C(0xad46);t->live=1;t->selected=t->second=t->namespaced=t->prepared=t->runtime=t->started=t->advanced=t->reloaded=t->nested=-1;t->host.user=t;t->host.read=presence_read;t->host.current=presence_current;metadata=!strcmp(name,common_names[3])||!strcmp(name,selected_names[17])||!strcmp(name,selected_names[18]);t->session=metadata?make_dynamic_session(t):make_session(t);check(t->session!=NULL,"actual public names Session; dynamic factory only for metadata");}
static int namespace_select(Trial*t){memset(&t->metadata,0,sizeof(t->metadata));t->metadata.names.count=1;strcpy(t->metadata.names.names[0],"fixture_presence");t->metadata.catalogs[0].atr_bytes="leaf0\n";t->metadata.catalogs[0].atr_size=6;t->metadata.map_certificate.receipt=UINT64_C(0xd46);t->metadata.map_certificate.current=certificate;return gsc_session_select_declaration_namespace(t->session,&t->metadata,t->error,sizeof(t->error));}
static int prepare(Trial*t,int stack){t->phase=1;t->prepared=gsc_session_prepare_program(t->session,"diagnostic/presence.gsc",1,&t->id,t->error,sizeof(t->error));if(!t->prepared)return 0;t->program=gsc_session_prepared_program_identity(t->session,t->id);check(t->program!=0,"actual public prepared Program identity");t->phase=2;t->runtime=gsc_session_prepare_runtime(t->session,t->id,t->error,sizeof(t->error));if(!t->runtime)return 0;if(stack)check(gsc_session_select_stack_vm(t->session,t->id,t->error,sizeof(t->error)),"actual stack selection");return 1;}
static void run(Trial*t,int stack){if(prepare(t,stack)){t->phase=3;t->started=gsc_session_start(t->session,t->id,0,t->error,sizeof(t->error));}}
static void emit(Trial*t){GscSessionSnapshot s;int i;check(gsc_session_snapshot(t->session,&s)&&t->reads==t->releases&&t->reference_checked==t->presence_reads+t->presence_current,"public terminal snapshot/source lifetime");
 printf("AP_CASE {\"schema\":1,\"case\":%u,\"name\":\"%s\",\"backend\":\"%s\",\"selected\":%d,\"second\":%d,\"namespace\":%d,\"prepared\":%d,\"runtime\":%d,\"started\":%d,\"advanced\":%d,\"reloaded\":%d,\"nested\":%d,\"invalid_refusals\":%d,\"reads\":%d,\"releases\":%d,\"presence_reads\":%d,\"presence_current\":%d,\"reference_checked\":%d,\"generation\":%u,\"id_fresh\":%s,\"program_fresh\":%s,\"events\":\"%s\",\"outputs\":[",ordinal++,row_name,row_backend,t->selected,t->second,t->namespaced,t->prepared,t->runtime,t->started,t->advanced,t->reloaded,t->nested,t->invalid_refusals,t->reads,t->releases,t->presence_reads,t->presence_current,t->reference_checked,t->generation,t->id_fresh?"true":"false",t->program_fresh?"true":"false",t->events);
 for(i=0;i<t->outputs;i++)printf("%s%d",i?",":"",t->values[i]);printf("],\"times\":[");for(i=0;i<t->time_count;i++)printf("%s%d",i?",":"",t->times[i]);printf("],\"certificates\":[%d,%d,%d,%d],\"state\":%d,\"has_program\":%s,\"has_runtime\":%s,\"active_threads\":%d,\"sticky_error\":%s}\n",t->certificates[0],t->certificates[1],t->certificates[2],t->certificates[3],s.state,s.has_program?"true":"false",s.has_runtime?"true":"false",s.active_threads,s.error[0]?"true":"false");check(gsc_session_destroy(t->session,t->error,sizeof(t->error)),"public Session destruction");active=NULL;
}
static void common(int k,int stack){Trial t;init(&t,common_names[k],stack);source(&t,k==0||k==3?"main(){report(isAI(undefined));}":k==4?"main(){report(isAI(0));}isAI(v){return 9;}":"main(){report(7);}");
 if(k==1)t.selected=gsc_session_select_r233_actor_presence(t.session,&t.host,t.error,sizeof(t.error));
 if(k==2)t.selected=gsc_session_select_map_actor_presence(t.session,&t.host,t.error,sizeof(t.error));
 if(k==3){t.namespaced=namespace_select(&t);check(t.namespaced,"metadata alone has no presence grant");}
 run(&t,stack);check(t.prepared==(k!=0&&k!=3)&&!t.presence_reads&&!t.presence_current,"unchanged common capability boundary");emit(&t);
}
#if NS_AVAILABLE
static void selected(int k,int stack){Trial t;GscActorPresenceHost h,before;int i,n;init(&t,selected_names[k],stack);source(&t,"main(){e=getent(\"target\",\"targetname\");report(isAI(e));}");
 if(k==0){check(!gsc_session_select_actor_presence(NULL,&t.host,t.error,sizeof(t.error)),"NULL Session refused");t.invalid_refusals++;check(!select_presence(&t,NULL,t.error,sizeof(t.error)),"NULL provider refused");t.invalid_refusals++;h=t.host;h.read=NULL;check(!select_presence(&t,&h,t.error,sizeof(t.error)),"missing read refused");t.invalid_refusals++;h=t.host;h.current=NULL;check(!select_presence(&t,&h,t.error,sizeof(t.error)),"missing current refused");t.invalid_refusals++;h=t.host;before=h;check(!select_presence(&t,&h,(char*)&h,sizeof(h))&&!memcmp(&h,&before,sizeof(h)),"descriptor/error overlap atomic refusal");t.invalid_refusals++;}
 if(k==2){source(&t,"main(){report(7);}");check(prepare(&t,stack),"plain runtime prepared before late selector");t.selected=select_presence(&t,&t.host,t.error,sizeof(t.error));check(!t.selected,"late selector refused");t.phase=3;t.started=gsc_session_start(t.session,t.id,0,t.error,sizeof(t.error));emit(&t);return;}
 if(k==17){t.namespaced=namespace_select(&t);check(t.namespaced,"diagnostic namespace before explicit presence");}
 t.selected=select_presence(&t,&t.host,t.error,sizeof(t.error));check(t.selected,"explicit independent presence selection");
 if(k==18){t.namespaced=namespace_select(&t);check(t.namespaced,"explicit presence before diagnostic namespace");}
 if(k==1){h=t.host;memset(&t.host,0,sizeof(t.host));t.second=select_presence(&t,&h,t.error,sizeof(t.error));check(!t.second,"duplicate refuses without replacing copied provider");}
 if(k==3)source(&t,"main(){report(isAI());}");
 if(k==4){n=snprintf(t.source,sizeof(t.source),"main(){e=getent(\"target\",\"targetname\");report(isAI(e));report(IsAI(e,extra(11),extra(12)");check(n>0,"arity source prefix");for(i=3;i<16;i++){int added=snprintf(t.source+n,sizeof(t.source)-(size_t)n,",0");check(added>0&&(size_t)added<sizeof(t.source)-(size_t)n,"16 argument source bound");n+=added;}check(snprintf(t.source+n,sizeof(t.source)-(size_t)n,"));}extra(v){report(v);return 99;}%s",sink)>0,"argument side effects source");}
 if(k==5)source(&t,"main(){report(isAI(undefined));report(isAI(7));report(isAI(\"x\"));report(isAI((1,2,3)));report(isAI(level));}");
 if(k==7)t.serial=0;if(k==8)t.action=11;if(k>=9&&k<=13)t.action=k-8;
 if(k==14)source(&t,"main(){e=getent(\"target\",\"targetname\");wait 0.05;report(isAI(e));}");
 if(k==15)t.action=6;if(k==16)t.action=7;
 if(k==18||k==21)source(&t,"main(){e=getent(\"target\",\"targetname\");report(isAI(e));wait 0.05;report(isAI(e));}");
 if(k==18)t.action=8;if(k==19)t.action=9;if(k==20)t.action=10;
 run(&t,stack);
 if(k==14||k==18||k==21){check(t.started,"actual start waits before advance");if(k==14)t.generation++;t.advanced=gsc_session_advance(t.session,t.id,50,t.error,sizeof(t.error));}
 if(k==1){check(t.started,"copied provider first run");t.old_id=t.id;t.old_program=t.program;check(gsc_session_unload(t.session,t.id,t.error,sizeof(t.error)),"public unload retains provider");run(&t,stack);t.reloaded=t.started;t.id_fresh=t.id!=t.old_id;t.program_fresh=t.program!=t.old_program;check(t.reloaded&&t.id_fresh&&t.program_fresh,"new Session id/Program after retained-provider reload");}
 emit(&t);
}
#endif
int main(int argc,char**argv){int stack,k;if(argc!=2||strcmp(argv[1],"run"))return 2;printf("AP_SOURCE {\"schema\":1,\"build_id\":\"%s\",\"configuration\":\"%s\",\"candidate\":%s,\"pointer_bytes\":%u,\"whole_production_VM_Session\":true,\"diagnostic_typed_hosts\":true,\"primary_constructor\":\"R107_names_no_RNG_or_resources\",\"GAME_authority\":false,\"Actor_or_MapReady_authority\":false,\"original_asset_access\":false,\"GameInit_calls\":0,\"fresh_Runtime_identity_source_only\":true}\n",NS_BUILD_ID,NS_CONFIGURATION,NS_AVAILABLE?"true":"false",(unsigned)sizeof(void*));
 for(stack=0;stack<2;stack++){for(k=0;k<6;k++)common(k,stack);
#if NS_AVAILABLE
 for(k=0;k<22;k++)selected(k,stack);
#endif
 }
 check(ordinal==(NS_AVAILABLE?56u:12u),"finite accepted case count");printf("AP_RESULT {\"schema\":1,\"status\":\"passed\",\"groups\":%u,\"GAME_authority\":false,\"genuine_Actor_presence_acceptance\":false,\"full_GAME_tick_claim\":false,\"production_speed_claim\":false}\n",ordinal);return 0;}
