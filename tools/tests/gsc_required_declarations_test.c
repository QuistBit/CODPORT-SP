/* Extend the existing namespace harness: whole real Program/Session/VM only. */
#define main inherited_namespace_main
#include "gsc_declaration_namespace_test.c"
#undef main

typedef struct {
 Trial t;GscDeclarationNamespaceProvider provider;
 int mode,reads,acquired,released,nested,mutated;
 char bytes[16],names[8][64];
} Automatic;
static Automatic *automatic;
static int automatic_read(void*u,const char*tree,GscSessionSource*out,char*e,size_t cap){
 Automatic*a=u;(void)e;(void)cap;check(a==automatic&&tree&&strlen(tree)<64,"provider request owner/name");
 check(a->reads<8,"bounded provider requests");strcpy(a->names[a->reads++],tree);
 if(a->mode==7)return 0;
 strcpy(a->bytes,a->mode==8&&a->reads==2?"{":"leaf0\n");
 out->data=a->bytes;out->size=a->mode==9?131073:strlen(a->bytes);out->token=a;
 a->acquired++;
 if(a->mode==11)a->t.live=0;
 if(a->mode==20)((char*)tree)[0]='x';
 return a->mode==10?2:1;
}
static void automatic_release(void*u,const GscSessionSource*in){
 Automatic*a=u;char why[512];check(a==automatic&&in->token==a&&in->data==a->bytes,"exact acquired provider lease");
 a->released++;memset(a->bytes,'x',sizeof(a->bytes));
 if(a->mode==12)a->nested=gsc_session_unload(a->t.session,a->t.id,why,sizeof(why));
}
static int automatic_certificate(uint64_t receipt){
 Automatic*a=automatic;int result=certificate(receipt);
 if(a->mode==17&&a->t.phase==0&&!a->mutated){a->mutated=1;a->provider.read=NULL;}
 return result;
}
static void automatic_graph(Trial*t,int count){
 size_t at=0;int i;
 for(i=0;i<count;i++)at+=(size_t)snprintf(t->source+at,sizeof(t->source)-at,
  "#using_animtree(\"fixture_%c\"); f%d(){return %%leaf0;} ",'a'+i,i);
 snprintf(t->source+at,sizeof(t->source)-at,"main(){report(f0()!=f7());}%s",sink);
}
static void automatic_pending_guard(Automatic*a){
 GscProgram*g=gsc_program_create_with_dynamic_randomfloat();GscRuntime*r;
 GscMapAnimationNames names,unchanged;char why[512]={0};
 GscEntityHost entities={&a->t,lookup,record,validate};GscEntityAccessHost access={0};GscEntityControlHost controls={0};
 controls.user=&a->t;controls.setorigin=record;
 check(g&&gsc_program_select_anim_data(g),"independent real Program anim-data prerequisites");
 a->t.first=gsc_program_capture_required_declarations(g);check(a->t.first,"precompile metadata capture");
 memset(&names,0xa5,sizeof(names));unchanged=names;
 a->t.second=gsc_program_required_declarations(g,&names);
 check(!a->t.second&&!memcmp(&names,&unchanged,sizeof(names)),"prelink output refusal is atomic");
 check(gsc_module_compile(g,"probe","#using_animtree(\"fixture_a\"); main(){}",why,sizeof(why)),"actual pending Program compile");
 a->t.prepared=gsc_program_link_with_dynamic_randomfloat(g,"probe",why,sizeof(why));check(a->t.prepared,"actual pending Program link");
 r=gsc_runtime_new_with_dynamic_randomfloat(g,NULL,NULL,&entities,&access,&controls,NULL,NULL,NULL,NULL,NULL,NULL,NULL,NULL,NULL,NULL,NULL,NULL,NULL,NULL,NULL,NULL,NULL,NULL,NULL,NULL,NULL,NULL,NULL,NULL,NULL,NULL,NULL,why,sizeof(why));
 a->t.runtime=r?1:0;check(!r&&strstr(why,"required declaration catalogs pending"),"pending metadata cannot create Runtime");
 check(!gsc_program_required_declarations(g,(GscMapAnimationNames*)g),"Program-overlapping output refuses");
 check(gsc_program_required_declarations(g,&names)&&names.count==1&&!strcmp(names.names[0],"fixture_a"),"postlink owned names");
 unchanged=names;strcpy(names.names[0],"fixture_b");
 check(!gsc_program_publish_required_declarations(g,&names)&&gsc_program_required_declarations(g,&names)&&!memcmp(&names,&unchanged,sizeof(names)),"mismatched publication leaves pending metadata unchanged");
 check(gsc_program_publish_required_declarations(g,&names),"exact metadata publication");gsc_program_free(g);
}
static const char*const automatic_names[]={
 "two_catalogs_owned_copy","duplicate_directives","unused_declaration_required","eight_catalogs","ninth_catalog_refused",
 "noncanonical_refused","zero_declarations_refused","provider_failure_no_lease","malformed_catalog_release","oversize_catalog_release",
 "nonboolean_read_release","retirement_read_release","release_reentry_poison","reload_reacquires","retired_wait",
 "root_map_exclusion","explicit_namespace_exclusion","descriptor_mutation_retry","pending_Runtime_guard","explicit_before_automatic",
 "request_mutation_release","missing_leaf_Runtime_refusal"};
static void automatic_cases(int stack){
 unsigned k;
 for(k=0;k<sizeof(automatic_names)/sizeof(automatic_names[0]);k++){
  Automatic a;GscSessionSnapshot snap;unsigned i;int success;
  memset(&a,0,sizeof(a));a.mode=(int)k;a.nested=-1;automatic=&a;
  init(&a.t,automatic_names[k],stack?"stack":"legacy","automatic");
  a.provider.user=&a;a.provider.read=automatic_read;a.provider.release=automatic_release;
  a.provider.certificate=a.t.input.map_certificate;a.provider.certificate.current=automatic_certificate;
  source(&a.t,"#using_animtree(\"fixture_a\"); main(){report(%leaf0==%leaf0);}");
  if(k==0)source(&a.t,"#using_animtree(\"fixture_a\"); fa(){return %leaf0;} #using_animtree(\"fixture_b\"); fb(){return %leaf0;} main(){report(fa()!=fb());report(fa()==fa());report(#animtree==#animtree);}");
  if(k==1)source(&a.t,"#using_animtree(\"fixture_a\"); fa(){return %leaf0;} #using_animtree(\"fixture_a\"); main(){report(fa()==%leaf0);}");
  if(k==2||k==8)source(&a.t,"#using_animtree(\"fixture_a\"); #using_animtree(\"fixture_b\"); main(){report(%leaf0==%leaf0);}");
  if(k==3||k==4)automatic_graph(&a.t,k==3?8:9);
  if(k==5)source(&a.t,"#using_animtree(\"fixture-a\"); main(){report(%leaf0==%leaf0);}");
  if(k==6)source(&a.t,"main(){report(1);}");
  if(k==14)source(&a.t,"#using_animtree(\"fixture_a\"); main(){wait 0.05;report(%leaf0==%leaf0);}");
  if(k==21)source(&a.t,"#using_animtree(\"fixture_a\"); main(){report(%missing==%missing);}");
  if(k==18)automatic_pending_guard(&a);
  else if(k==19){
   a.t.first=select_new(&a.t,&a.t.input,a.t.error,sizeof(a.t.error));
   a.t.second=gsc_session_select_required_declarations(a.t.session,&a.provider,a.t.error,sizeof(a.t.error));
   check(a.t.first&&!a.t.second&&run(&a.t,stack),"explicit selection survives automatic refusal");
  }else{
   a.t.first=gsc_session_select_required_declarations(a.t.session,&a.provider,a.t.error,sizeof(a.t.error));
   if(k==17){check(!a.t.first,"mutated provider descriptor refused atomically");a.provider.read=automatic_read;
    a.t.second=gsc_session_select_required_declarations(a.t.session,&a.provider,a.t.error,sizeof(a.t.error));check(a.t.second,"selector retry after descriptor refusal");}
   else check(a.t.first,"independent automatic metadata provider selected");
   if(k==15){a.t.second=gsc_session_select_root_map(a.t.session,&a.provider.certificate,a.t.error,sizeof(a.t.error));check(!a.t.second,"no root-map authority");}
   if(k==16){a.t.second=select_new(&a.t,&a.t.input,a.t.error,sizeof(a.t.error));check(!a.t.second,"automatic/existing selector exclusion");}
   success=run(&a.t,stack);
   check(success==(k<=3||k==13||k==14||k==15||k==16||k==17),"automatic prepare/start success or exact refusal");
   if(k==13){check(gsc_session_unload(a.t.session,a.t.id,a.t.error,sizeof(a.t.error)),"public unload");a.t.phase=1;source(&a.t,"#using_animtree(\"fixture_b\"); main(){report(%leaf0==%leaf0);}");check(run(&a.t,stack),"same selected provider reacquires changed graph for reload");}
   if(k==14){a.t.live=0;a.t.phase=4;a.t.advanced=gsc_session_advance(a.t.session,a.t.id,50,a.t.error,sizeof(a.t.error));check(!a.t.advanced,"retired metadata refuses wait continuation");}
  }
  check(a.acquired==a.released&&a.t.reads==a.t.releases&&!a.t.queries,"every acquired provider/script lease released and no native query");
  if(k==0||k==2)check(a.reads==2&&!strcmp(a.names[0],"fixture_a")&&!strcmp(a.names[1],"fixture_b"),"declaration order incl unused directive");
  if(k==1)check(a.reads==1,"exact duplicate names deduplicated");
  if(k==3)check(a.reads==8,"eight real requested catalogs");
  if(k==4||k==5||k==6||k==18||k==19)check(a.reads==0,"refusal/old profile never calls resource provider");
  if(k==7)check(a.reads==1&&!a.acquired&&!a.released,"failed read owns no lease");
  if(k==13)check(a.reads==2&&a.released==2&&a.t.outputs==2&&!strcmp(a.names[0],"fixture_a")&&!strcmp(a.names[1],"fixture_b"),"reload reacquires changed catalog and executes twice");
  if(k==8)check(a.reads==2&&a.acquired==2&&a.released==2,"partial catalog failure releases both leases");
  if(k==12)check(a.nested==0,"provider release reentry refuses");
  if(k==21)check(a.t.prepared==1&&a.t.runtime==0,"catalog presence is not leaf/runtime readiness");
  for(i=0;i<(unsigned)a.t.outputs;i++)check(a.t.values[i]==UINT32_C(0x3f800000),"actual VM equality result");
  check(gsc_session_snapshot(a.t.session,&snap),"public automatic snapshot");
  printf("NA_CASE {\"schema\":1,\"case\":%u,\"backend\":\"%s\",\"name\":\"%s\",\"first\":%d,\"second\":%d,\"prepared\":%d,\"runtime\":%d,\"started\":%d,\"provider_reads\":%d,\"acquired\":%d,\"released\":%d,\"outputs\":%d,\"state\":%d,\"has_runtime\":%s,\"sticky_error\":%s,\"query_calls\":0}\n",k,stack?"stack":"legacy",automatic_names[k],a.t.first,a.t.second,a.t.prepared,a.t.runtime,a.t.started,a.reads,a.acquired,a.released,a.t.outputs,snap.state,snap.has_runtime?"true":"false",snap.error[0]?"true":"false");
  a.t.phase=5;check(gsc_session_destroy(a.t.session,a.t.error,sizeof(a.t.error)),"automatic Session teardown");active=NULL;automatic=NULL;
 }
}
int main(void){
 printf("NA_SOURCE {\"schema\":1,\"build_id\":\"%s\",\"configuration\":\"%s\",\"pointer_bytes\":%u,\"original_resources\":false,\"GAME_authority\":false}\n",NS_BUILD_ID,NS_CONFIGURATION,(unsigned)sizeof(void*));
 automatic_cases(0);automatic_cases(1);
 puts("NA_RESULT {\"schema\":1,\"status\":\"passed\",\"groups\":44,\"native_queries\":0,\"GAME_or_Actor_start\":false,\"performance_claim\":false}");return 0;
}
