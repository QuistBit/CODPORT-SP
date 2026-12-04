/* Actual VM/Session/R243 transport; diagnostic metadata only, every query refuses. */
#include "gsc_fixture.h"
#include "gsc_session.h"
#include "gsc_declaration_namespace.h"
#include "move-delta-profile.h"
#include "gsc_declaration_namespace_build.h"
#include <stdio.h>
#include <stdlib.h>
#include <stdint.h>
#include <stdarg.h>
#include <string.h>

typedef struct {
 GscSession*session;uint64_t id;char error[512],source[512],atr[8][96],leaf[64];
 GscSessionMapAnimationSelection input;GscAnimationCatalog*good,*equal,*probe;
 R243MoveDeltaRequest saved,*probe_copy;int live,phase,certs[4],action,armed,fired,nested;
 int index,target,legacy_names,first,selected,prepared,runtime,started,queries,reads,releases;
 int baseline,independent,metadata,mismatch,null_catalog,copy_after,buffers_before,buffers_after;
 int outside_before,outside_after,origin,request_unchanged,reply_unchanged,storage;
} Trial;
static Trial*active;static unsigned ordinal;static const char*row_name;static const char*row_backend;
static const char*const old_names[]={"generic_human","animation_rig_gear_trainingjump","animation_rig_wire_trainingjump"};
static const char*const names[]={"r211_generic","r211_gear","r211_wire","one_generic","one_new","two_generic_last","two_new_last","eight_slot0","eight_slot1","eight_slot2","eight_slot3","eight_slot4","eight_slot5","eight_slot6","eight_slot7_generic","changed_count","changed_nonrequested_entry","changed_entry_order","changed_source_offset","wrong_slot_witness","request_copy_wrong_tree_before","request_copy_tree_changed_during_current","certificate_retired_during_current","selector_reentry_during_current"};
static void check(int ok,const char*what){if(!ok){fprintf(stderr,"MD_CHECK %s row=%s backend=%s\n",what,row_name?row_name:"setup",row_backend?row_backend:"setup");if(active)fprintf(stderr,"MD_DIAG first=%d selected=%d prepared=%d runtime=%d started=%d queries=%d error=\"%.240s\"\n",active->first,active->selected,active->prepared,active->runtime,active->started,active->queries,active->error);exit(1);}}
void G_Printf(const char*format,...){(void)format;check(0,"unexpected standalone GAME console");}
static int validate(void*u,const GscEntityRef*r){(void)u;(void)r;check(0,"no entity authority exercised");return 0;}
static int lookup(void*u,const char*n,const char*k,GscEntityRef*r,int*found,char*e,size_t cap){(void)u;(void)n;(void)k;(void)r;(void)found;(void)e;(void)cap;check(0,"unexpected entity lookup");return 0;}
static int record(void*u,const GscEntityRef*r,const float xyz[3],char*e,size_t cap){(void)u;(void)r;(void)xyz;(void)e;(void)cap;check(0,"no numeric output or entity effect accepted");return 0;}
static int fog(void*u,uint64_t id,int now,const GscFogEvent*v){(void)u;(void)id;(void)now;(void)v;check(0,"unexpected fog");return 0;}
static int query(void*u,uint64_t id,int now,GscNativeQuery*q,char*e,size_t cap){(void)u;(void)id;(void)now;(void)q;(void)e;(void)cap;check(0,"unexpected scalar query");return 0;}
static int draw(void*u,uint64_t id,int now,GscRandomFloatRequest*q,char*e,size_t cap){(void)u;(void)id;(void)now;(void)q;(void)e;(void)cap;check(0,"unexpected random draw");return 0;}
static int console_gate(void*u,uint64_t id,int now,int kind,int phase,int*enabled,char*e,size_t cap){(void)u;(void)id;(void)now;(void)kind;(void)phase;(void)enabled;(void)e;(void)cap;check(0,"unexpected diagnostic console gate");return 0;}
static int console_emit(void*u,uint64_t id,int now,const GscConsoleEvent*v,char*e,size_t cap){(void)u;(void)id;(void)now;(void)v;(void)e;(void)cap;check(0,"unexpected diagnostic console output");return 0;}
static int player(void*u,const GscPlayerNativeRequest*q,GscPlayerNativeResult*out,char*e,size_t cap,int(*current)(void*),void*ctx){(void)u;(void)q;(void)out;(void)e;(void)cap;(void)current;(void)ctx;check(0,"no player/Actor execution");return 0;}
static int read_source(void*u,const char*path,GscSessionSource*out,char*e,size_t cap){Trial*t=u;(void)e;(void)cap;check(!strcmp(path,"diagnostic/catalog.gsc"),"one authored module only");t->reads++;out->data=t->source;out->size=strlen(t->source);out->token=t->source;return 1;}
static void release_source(void*u,const GscSessionSource*s){Trial*t=u;check(s->data==t->source&&s->token==t->source&&s->size==strlen(t->source),"exact authored source lease");t->releases++;}
#include "gsc_declaration_namespace_factory.inc"
static int certificate(uint64_t receipt){Trial*t=active;check(t&&receipt==UINT64_C(0xd44)&&t->phase>=0&&t->phase<4,"diagnostic authored metadata certificate");t->certs[t->phase]++;
 if(t->armed&&!t->fired){t->fired=1;if(t->action==1){check(t->probe_copy!=NULL,"public copied request mutation target");strcpy(t->probe_copy->tree,old_names[1]);}if(t->action==2)t->live=0;if(t->action==3){char why[256];t->nested=gsc_session_select_declaration_namespace(t->session,&t->input,why,sizeof(why));}}
 return t->live;
}
static uint32_t bits(float v){uint32_t out;memcpy(&out,&v,4);return out;}
static int provider(void*u,const R243MoveDeltaRequest*q,R243MoveDeltaReply*out,char*error,size_t cap,int(*current)(void*),void*context){Trial*t=u;R243MoveDeltaRequest copy,bad,original;uint32_t before[3],after[3];int i;
 check(t==active&&t->queries++==0,"one actual typed MoveDelta query");original=*q;t->saved=*q;memcpy(before,out->vector,sizeof(before));
 t->origin=q->runtime&&q->catalog&&q->program&&q->task==UINT64_C(0)&&q->call&&q->resource_owner==UINT64_C(0x4d44)&&q->now==0&&q->argc==1&&bits(q->start)==0&&bits(q->end)==UINT32_C(0x3f800000)&&q->ordinal==1&&!q->flags&&!strcmp(q->tree,t->input.names.names[t->target])&&!strcmp(q->name,t->leaf);
 t->buffers_before=R243MoveDeltaSessionBuffersCurrent(q,out,error,cap,current,context)&&R243MoveDeltaNativeBuffersCurrent(q,out,error,cap,current,context);
 bad=*q;bad.ordinal++;t->mismatch=R243MoveDeltaSessionCatalogCurrent(&bad,t->good);t->null_catalog=R243MoveDeltaSessionCatalogCurrent(q,NULL);
 t->baseline=R243MoveDeltaSessionCatalogCurrent(q,t->good);t->independent=R243MoveDeltaSessionCatalogCurrent(q,t->equal);
 copy=*q;if(t->index==20)strcpy(copy.tree,"not_selected");
 if(t->index>=21){t->action=t->index-20;t->probe_copy=&copy;t->armed=1;}
 t->metadata=R243MoveDeltaSessionCatalogCurrent(&copy,t->probe);
 t->armed=0;t->probe_copy=NULL;if(t->index==21)t->copy_after=R243MoveDeltaSessionCatalogCurrent(&copy,t->good);
 t->buffers_after=R243MoveDeltaSessionBuffersCurrent(q,out,error,cap,current,context);
 t->request_unchanged=!memcmp(q,&original,sizeof(original));memcpy(after,out->vector,sizeof(after));t->reply_unchanged=!memcmp(before,after,sizeof(before));for(i=0;i<3;i++)t->reply_unchanged=t->reply_unchanged&&before[i]==UINT32_C(0x7fc00001);
 if(error&&cap)snprintf(error,cap,"diagnostic metadata inspection only; no owned clip/delta");
 return 0;
}
static GscAnimationCatalog*parse(Trial*t,const char*bytes){GscAnimationCatalog*c=gsc_animation_catalog_parse(t->input.names.names[t->target],bytes,strlen(bytes),t->error,sizeof(t->error));check(c!=NULL,"actual public authored catalog parse");return c;}
static void fixture(Trial*t,int k){int i;unsigned count=1;memset(t,0,sizeof(*t));active=t;t->index=k;t->live=1;t->nested=t->copy_after=-1;t->first=t->selected=t->prepared=t->runtime=t->started=-1;
 if(k<3){t->legacy_names=1;count=3;t->target=k;}else if(k==5||k==6||k==19||k==21){count=2;t->target=(k==21?0:1);}else if(k>=7&&k<=14){count=8;t->target=k-7;}
 t->input.names.count=count;for(i=0;i<8;i++){snprintf(t->input.names.names[i],64,"fixture_%c",'a'+i);snprintf(t->atr[i],sizeof(t->atr[i]),"leaf%d\nextra%d\n",i,i);t->input.catalogs[i].atr_bytes=t->atr[i];t->input.catalogs[i].atr_size=strlen(t->atr[i]);}
 if(k<3)for(i=0;i<3;i++)strcpy(t->input.names.names[i],old_names[i]);
 else if(k==5||k==19)strcpy(t->input.names.names[1],old_names[0]);
 else if(k==6){strcpy(t->input.names.names[0],old_names[0]);strcpy(t->input.names.names[1],"fixture_b");}
 else if(k>=7&&k<=14)strcpy(t->input.names.names[7],old_names[0]);
 else if(k!=4){strcpy(t->input.names.names[0],old_names[0]);if(k==21)strcpy(t->input.names.names[1],old_names[1]);}
 if(k==17){strcpy(t->atr[0],"leaf0\nalpha0\nbeta0\n");t->input.catalogs[0].atr_size=strlen(t->atr[0]);}
 t->input.map_certificate.receipt=UINT64_C(0xd44);t->input.map_certificate.current=certificate;snprintf(t->leaf,sizeof(t->leaf),"leaf%d",t->target);
 snprintf(t->source,sizeof(t->source),"#using_animtree(\"%s\"); main(){x=GetMoveDelta(%%%s);}",t->input.names.names[t->target],t->leaf);
 t->good=parse(t,t->atr[t->target]);t->equal=parse(t,t->atr[t->target]);t->storage=t->good!=t->equal&&!gsc_animation_catalog_storage_overlap(t->good,t->equal,1)&&!gsc_animation_catalog_storage_overlap(t->equal,t->good,1);
 t->probe=t->good;if(k==15)t->probe=parse(t,"leaf0\nextra0\nadded0\n");if(k==16)t->probe=parse(t,"leaf0\nother0\n");if(k==17)t->probe=parse(t,"leaf0\nbeta0\nalpha0\n");if(k==18)t->probe=parse(t," leaf0\nextra0\n");if(k==19)t->probe=parse(t,t->atr[0]);
 t->session=make_session(t);check(t->session!=NULL,"actual public dynamic-float factory");
}
static void group(int k,int stack){Trial t;GscSessionSnapshot s;GscPlayerNativeHost p;R243MoveDeltaHost h;int i;fixture(&t,k);row_name=names[k];row_backend=stack?"stack":"legacy";p.user=&t;p.invoke=player;h.user=&t;h.query=provider;h.resource_owner=UINT64_C(0x4d44);
 check(gsc_session_select_r198_execution(t.session,&p,t.error,sizeof(t.error)),"public R198 syntax prerequisites");
 if(t.legacy_names){GscSessionAnimationNamespaceSelection in;memset(&in,0,sizeof(in));for(i=0;i<3;i++)in.catalogs[i]=t.input.catalogs[i];in.map_certificate=t.input.map_certificate;t.first=gsc_session_select_r211_animation_namespace(t.session,&in,t.error,sizeof(t.error));}
 else t.first=gsc_session_select_declaration_namespace(t.session,&t.input,t.error,sizeof(t.error));
 t.selected=gsc_session_select_r243_move_delta(t.session,&h,t.error,sizeof(t.error));check(t.first&&t.selected,"actual metadata and typed rejecting provider selection");
 t.outside_before=R243MoveDeltaSessionCatalogCurrent(&t.saved,t.good);
 t.phase=1;t.prepared=gsc_session_prepare_program(t.session,"diagnostic/catalog.gsc",1,&t.id,t.error,sizeof(t.error));check(t.prepared,"whole actual Program compile");t.phase=2;t.runtime=gsc_session_prepare_runtime(t.session,t.id,t.error,sizeof(t.error));check(t.runtime,"whole actual Runtime preparation");if(stack)check(gsc_session_select_stack_vm(t.session,t.id,t.error,sizeof(t.error)),"actual stack selection");
 t.phase=3;t.started=gsc_session_start(t.session,t.id,0,t.error,sizeof(t.error));t.outside_after=R243MoveDeltaSessionCatalogCurrent(&t.saved,t.good);check(!t.started&&t.queries==1,"deliberately refused actual query returns no delta");check(gsc_session_snapshot(t.session,&s)&&t.reads==t.releases,"public terminal snapshot and source lease");
 printf("MD_CASE {\"schema\":1,\"case\":%u,\"name\":\"%s\",\"backend\":\"%s\",\"legacy_names\":%s,\"catalogs\":%u,\"target\":%d,\"first\":%d,\"selected\":%d,\"prepared\":%d,\"runtime\":%d,\"started\":%d,\"queries\":%d,\"reads\":%d,\"releases\":%d,\"nested\":%d,\"callback_fired\":%d,\"baseline\":%d,\"independent\":%d,\"metadata\":%d,\"mismatch\":%d,\"null_catalog\":%d,\"copy_after\":%d,\"buffers_before\":%d,\"buffers_after\":%d,\"outside_before\":%d,\"outside_after\":%d,\"origin\":%s,\"request_unchanged\":%s,\"reply_unchanged\":%s,\"independent_storage\":%s,\"state\":%d,\"has_program\":%s,\"has_runtime\":%s,\"active_threads\":%d,\"sticky_error\":%s,\"outputs\":[],\"certificates\":[%d,%d,%d,%d]}\n",ordinal++,row_name,row_backend,t.legacy_names?"true":"false",t.input.names.count,t.target,t.first,t.selected,t.prepared,t.runtime,t.started,t.queries,t.reads,t.releases,t.nested,t.fired,t.baseline,t.independent,t.metadata,t.mismatch,t.null_catalog,t.copy_after,t.buffers_before,t.buffers_after,t.outside_before,t.outside_after,t.origin?"true":"false",t.request_unchanged?"true":"false",t.reply_unchanged?"true":"false",t.storage?"true":"false",s.state,s.has_program?"true":"false",s.has_runtime?"true":"false",s.active_threads,s.error[0]?"true":"false",t.certs[0],t.certs[1],t.certs[2],t.certs[3]);
 check(gsc_session_destroy(t.session,t.error,sizeof(t.error)),"public destruction");if(t.probe!=t.good)gsc_animation_catalog_free(t.probe);gsc_animation_catalog_free(t.good);gsc_animation_catalog_free(t.equal);active=NULL;
}
int main(int argc,char**argv){int stack,k;if(argc!=2||strcmp(argv[1],"run"))return 2;printf("MD_SOURCE {\"schema\":1,\"build_id\":\"%s\",\"configuration\":\"%s\",\"candidate\":%s,\"pointer_bytes\":%u,\"diagnostic_metadata_only\":true,\"GameInit_calls\":0,\"Actor_or_MapReady_authority\":false,\"original_asset_access\":false,\"accepted_delta_queries\":0}\n",NS_BUILD_ID,NS_CONFIGURATION,NS_AVAILABLE?"true":"false",(unsigned)sizeof(void*));for(stack=0;stack<2;stack++)for(k=0;k<24;k++)group(k,stack);check(ordinal==48,"finite48 groups");printf("MD_RESULT {\"schema\":1,\"status\":\"passed\",\"groups\":48,\"query_callbacks\":48,\"accepted_queries\":0,\"numeric_outputs\":0,\"full_GAME_tick_claim\":false,\"production_speed_claim\":false}\n");return 0;}
