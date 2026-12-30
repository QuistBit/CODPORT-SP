/* Actual server name caller + actual GSC compiler; no GAME authority/execution. */
#include "gsc_session.h"
#include "bg_cod1_entity_limits.h"
#include <stdio.h>
#include <stdlib.h>
#include <stdarg.h>
#include <stdint.h>
#include <stddef.h>
#include <string.h>
#include "actor_module_identity_build.h"
#if AM_CANDIDATE
#include "g_cod1_actor_module_name.h"
#endif
#include "actual_spawner_class.inc"
#include "actual_add_module_name.inc"
#define CHECK(x) do{if(!(x)){fprintf(stderr,"FAIL actor-module%d: %s (%s)\n",__LINE__,#x,why);exit(1);}}while(0)
static char why[512];
static GscSessionActorBootstrapHost host,before,expectedHost;
static unsigned edgeCases,stockCases,stockAdmitted,sequenceCalls,sequenceAdmitted,sequenceMaps,capacityCalls,helperCases;
static unsigned vmStock,vmWire,vmDuplicates,vmCaseRefusals,vmFoldMatches,rawClassCases,suffixByteCases,suffixHelperCases;
static char *stockSource;static size_t stockBytes;static uint64_t stockHash;
void G_Printf(const char*format,...){va_list v;va_start(v,format);vfprintf(stderr,format,v);va_end(v);}
static int AMAdd(const char*name,int admitted,const char*canonical,int fresh){int result;uint32_t i;size_t rawBytes=name?strlen(name)+1:0;char rawBefore[129];CHECK(rawBytes<=sizeof(rawBefore));if(rawBytes)memcpy(rawBefore,name,rawBytes);if(fresh)memset(&host,0,sizeof(host));memcpy(&before,&host,sizeof(host));memcpy(&expectedHost,&host,sizeof(host));result=Cod1ActorPrefixAddModuleName(&host,name);CHECK(result==admitted);if(rawBytes)CHECK(!memcmp(rawBefore,name,rawBytes));
 if(admitted){for(i=0;i<expectedHost.module_count;i++)if(!strcmp(expectedHost.module_roots[i],canonical))break;if(i==expectedHost.module_count){CHECK(i<GSC_ACTOR_BOOTSTRAP_MODULE_CAPACITY);strcpy(expectedHost.module_roots[expectedHost.module_count++],canonical);}}
 CHECK(!memcmp(&host,&expectedHost,sizeof(host)));if(!admitted)CHECK(!memcmp(&before,&host,sizeof(host)));return result;
}
static void AMEdges(void){static const struct{const char*name;int control,candidate;const char*module;} cases[]={
 {NULL,0,0,""},{"",0,0,""},{"actor_",0,0,""},{"Actor_a",0,0,""},{"ACTOR_a",0,0,""},{"actor_a",1,1,"aitype/a"},{"actor_abc_123",1,1,"aitype/abc_123"},{"actor_BaR",0,1,"aitype/bar"},{"actor_123",1,1,"aitype/123"},{"actor__",1,1,"aitype/_"},{"actor_a/b",0,0,""},{"actor_a\\b",0,0,""},{"actor_a.b",0,0,""},{"actor_a b",0,0,""},{"actor_a-b",0,0,""},{"actor_a:bad",0,0,""},{"actor_a..b",0,0,""},{"actor_\200",0,0,""}};
 unsigned i;char name[129],module[128];for(i=0;i<sizeof(cases)/sizeof(cases[0]);i++){AMAdd(cases[i].name,AM_CANDIDATE?cases[i].candidate:cases[i].control,cases[i].module,1);++edgeCases;}
 memcpy(name,"actor_",6);memset(name+6,'a',120);name[126]=0;memcpy(module,"aitype/",7);memset(module+7,'a',120);module[127]=0;AMAdd(name,1,module,1);++edgeCases;name[126]='a';name[127]=0;AMAdd(name,0,"",1);++edgeCases;
 memset(&host,0,sizeof(host));for(i=0;i<32;i++){snprintf(name,sizeof(name),"actor_probe_%u",i);snprintf(module,sizeof(module),"aitype/probe_%u",i);AMAdd(name,1,module,0);++capacityCalls;}AMAdd("actor_new",0,"",0);++capacityCalls;AMAdd("actor_probe_17",1,"aitype/probe_17",0);++capacityCalls;AMAdd("actor_PrObE_17",AM_CANDIDATE,"aitype/probe_17",0);++capacityCalls;AMAdd(NULL,0,"",0);++capacityCalls;
}
static void AMBytes(void){unsigned b;char name[8]="actor_",module[9]="aitype/";for(b=0;b<256;b++){int control=b&&strchr("abcdefghijklmnopqrstuvwxyz0123456789_",(int)b)!=NULL;int upper=b&&strchr("ABCDEFGHIJKLMNOPQRSTUVWXYZ",(int)b)!=NULL;int admitted=control||(AM_CANDIDATE&&upper);name[6]=(char)b;name[7]=0;module[7]=(char)(upper?b+32:b);module[8]=0;AMAdd(name,admitted,admitted?module:"",1);++suffixByteCases;
#if AM_CANDIDATE
 {char out[128],saved[128];memset(out,0xa5,sizeof(out));memcpy(saved,out,sizeof(out));CHECK(C1ActorModuleName(name,out,sizeof(out))==admitted);if(admitted)CHECK(!strcmp(out,module)&&!memcmp(out+9,saved+9,119));else CHECK(!memcmp(out,saved,sizeof(out)));++suffixHelperCases;}
#endif
}}
static void AMHelper(void){
#if AM_CANDIDATE
 char out[128],saved[128],name[129],alias[128];memset(out,0xa5,sizeof(out));memcpy(saved,out,sizeof(out));
 CHECK(!C1ActorModuleName(NULL,out,sizeof(out))&&!memcmp(out,saved,sizeof(out)));++helperCases;
 CHECK(!C1ActorModuleName("actor_a",NULL,128));++helperCases;
 CHECK(!C1ActorModuleName("actor_a",out,0)&&!memcmp(out,saved,sizeof(out)));++helperCases;
 CHECK(!C1ActorModuleName("actor_a",out,8)&&!memcmp(out,saved,sizeof(out)));++helperCases;
 CHECK(C1ActorModuleName("actor_a",out,9)&&!strcmp(out,"aitype/a")&&!memcmp(out+9,saved+9,119));++helperCases;
 memcpy(out,saved,sizeof(out));CHECK(!C1ActorModuleName("actor_a/b",out,sizeof(out))&&!memcmp(out,saved,sizeof(out)));++helperCases;
 memcpy(name,"actor_",6);memset(name+6,'a',120);name[126]=0;CHECK(!C1ActorModuleName(name,out,127)&&!memcmp(out,saved,sizeof(out)));++helperCases;
 CHECK(C1ActorModuleName(name,out,128)&&strlen(out)==127);++helperCases;
 strcpy(alias,"actor_BaR");CHECK(C1ActorModuleName(alias,alias,sizeof(alias))&&!strcmp(alias,"aitype/bar"));++helperCases;
#endif
}
static void AMRawClass(void){
#if AM_CANDIDATE
 ActorSpawnerHookHistory h,replacement;char current[128],one[128],two[128];memset(&h,0,sizeof(h));strcpy(h.classname,"actor_ally_airborne_BAR_82nd");strcpy(current,h.classname);CHECK(ActorSpawnerHookClassMatches(&h,current));++rawClassCases;
 strcpy(current,"actor_ally_airborne_bar_82nd");CHECK(C1ActorModuleName(h.classname,one,sizeof(one))&&C1ActorModuleName(current,two,sizeof(two))&&!strcmp(one,two)&&!ActorSpawnerHookClassMatches(&h,current));++rawClassCases;
 strcpy(current,h.classname);CHECK(ActorSpawnerHookClassMatches(&h,current));++rawClassCases;
 memcpy(&replacement,&h,sizeof(h));strcpy(replacement.classname,"actor_ally_airborne_bar_82nd");CHECK(!ActorSpawnerHookClassMatches(&replacement,current));++rawClassCases;
 memset(&replacement,0,sizeof(replacement));CHECK(!ActorSpawnerHookClassMatches(&replacement,current));++rawClassCases;
 memcpy(&replacement,&h,sizeof(h));replacement.serial=9;CHECK(ActorSpawnerHookClassMatches(&replacement,current));++rawClassCases; /* equality alone is NOT an ownership/serial certificate */
 CHECK(!ActorSpawnerHookClassMatches(NULL,current));++rawClassCases;CHECK(!ActorSpawnerHookClassMatches(&h,NULL));++rawClassCases;
 memset(h.classname,'a',sizeof(h.classname));memset(current,'a',sizeof(current));CHECK(!ActorSpawnerHookClassMatches(&h,current));++rawClassCases;
#endif
}
static void AMCensus(void){FILE*f;char name[127],module[128],kind;int control,candidate;unsigned index,expectedControl,expectedCandidate;
 f=fopen("stock-classnames.tsv","rb");CHECK(f);while(fscanf(f,"%126s %127s %d %d",name,module,&control,&candidate)==4){CHECK((control==0||control==1)&&(candidate==0||candidate==1));stockAdmitted+=(unsigned)AMAdd(name,AM_CANDIDATE?candidate:control,module,1);++stockCases;}CHECK(feof(f)&&fclose(f)==0&&stockCases==90);
 f=fopen("map-sequences.tsv","rb");CHECK(f);while(fscanf(f," %c",&kind)==1){if(kind=='M'){CHECK(fscanf(f,"%u",&index)==1&&index==sequenceMaps);memset(&host,0,sizeof(host));++sequenceMaps;}else if(kind=='C'){CHECK(fscanf(f,"%126s %127s %d %d",name,module,&control,&candidate)==4);sequenceAdmitted+=(unsigned)AMAdd(name,AM_CANDIDATE?candidate:control,module,0);++sequenceCalls;}else if(kind=='E'){CHECK(fscanf(f,"%u %u",&expectedControl,&expectedCandidate)==2);CHECK(host.module_count==(AM_CANDIDATE?expectedCandidate:expectedControl));}else CHECK(0);}CHECK(feof(f)&&fclose(f)==0&&sequenceMaps==49&&sequenceCalls==2117);
}
static void AMReadStock(void){FILE*f=fopen("stock_actor.gsc","rb");long n;size_t i;CHECK(f&&fseek(f,0,SEEK_END)==0);n=ftell(f);CHECK(n==2101&&fseek(f,0,SEEK_SET)==0);stockBytes=(size_t)n;stockSource=malloc(stockBytes+1);CHECK(stockSource&&fread(stockSource,1,stockBytes,f)==stockBytes&&fclose(f)==0);stockSource[stockBytes]=0;CHECK(!memchr(stockSource,0,stockBytes));stockHash=UINT64_C(14695981039346656037);for(i=0;i<stockBytes;i++)stockHash=(stockHash^(unsigned char)stockSource[i])*UINT64_C(1099511628211);}
static const char*rawModule="aitype/ally_airborne_BAR_82nd";
static const char*lowerModule="aitype/ally_airborne_bar_82nd";
static const char*wireSource="main(){} precache(){} spawner(){}";
static const char*const labels[3]={"main","precache","spawner"};
static char dependencies[64][128];static unsigned dependencyCount;
static int AMAudit(void*u,const GscLinkAuditSite*site){unsigned i;(void)u;if(!site->requested_module[0])return 1;for(i=0;i<dependencyCount;i++)if(!strcmp(dependencies[i],site->requested_module))return 1;CHECK(dependencyCount<64);strcpy(dependencies[dependencyCount++],site->requested_module);return 1;}
static void AMStock(const char*path){GscProgram*p=gsc_program_create_with_precache_item();GscLinkModuleInfo info;GscLinkAuditSummary audit;unsigned k;CHECK(p&&gsc_module_compile(p,path,stockSource,why,sizeof(why)));CHECK(gsc_program_link_module_count(p)==1&&gsc_program_link_module_get(p,0,&info)&&!strcmp(info.path,lowerModule));CHECK(gsc_program_link_function_count(p)==3);for(k=0;k<3;k++){GscNameCandidateSummary names;CHECK(gsc_program_name_candidates(p,0,path,labels[k],GSC_NAME_MODULE_ASCII,NULL,NULL,&names,why,sizeof(why))&&names.status==GSC_NAME_UNIQUE&&names.function_matches==1&&names.module_matches==1);}dependencyCount=0;CHECK(gsc_program_audit_links(p,path,AMAudit,NULL,&audit,why,sizeof(why))&&dependencyCount==12&&audit.missing_modules>0);CHECK(!gsc_program_link_with_precache_item(p,path,why,sizeof(why)));gsc_program_free(p);++vmStock;}
static void AMWire(int wide,int names){GscProgram*p=names?gsc_program_create_with_names():gsc_program_create_with_function_refs();uint32_t base[3],other[3];uint64_t token;unsigned k;const char*variants[3]={"aitype/ally_airborne_bar_82nd","aitype/ally_airborne_BAR_82nd","AITYPe\\ALLY_AIRBORNE_BAR_82ND"};CHECK(p);if(wide){CHECK(gsc_module_compile(p,"wire/one","main(){}",why,sizeof(why)));CHECK(gsc_module_compile(p,"wire/two","main(){}",why,sizeof(why)));}CHECK(gsc_module_compile(p,rawModule,wireSource,why,sizeof(why))&&(names?gsc_program_link_with_names(p,rawModule,why,sizeof(why)):gsc_program_link_with_function_refs(p,rawModule,why,sizeof(why))));token=gsc_program_identity(p);CHECK(token);gsc_program_script_function_handles(p,lowerModule,labels,base,3);CHECK(base[0]&&base[1]&&base[2]&&base[0]!=base[1]&&base[1]!=base[2]&&base[0]!=base[2]);for(k=0;k<3;k++){gsc_program_script_function_handles(p,variants[k],labels,other,3);CHECK(!memcmp(base,other,sizeof(base)));}if(names){CHECK(gsc_program_script_function_handle(p,rawModule,"MAIN")==base[0]);++vmFoldMatches;CHECK(gsc_program_script_function_handle(p,rawModule,"Precache")==base[1]);++vmFoldMatches;CHECK(gsc_program_script_function_handle(p,rawModule,"SPAWNER")==base[2]);++vmFoldMatches;}else{CHECK(!gsc_program_script_function_handle(p,rawModule,"MAIN"));++vmCaseRefusals;CHECK(!gsc_program_script_function_handle(p,rawModule,"Precache"));++vmCaseRefusals;CHECK(!gsc_program_script_function_handle(p,rawModule,"SPAWNER"));++vmCaseRefusals;}CHECK(gsc_program_identity(p)==token);gsc_program_free(p);++vmWire;}
static void AMDuplicate(int wide,int reverse){GscProgram*p=gsc_program_create_with_modules();CHECK(p);if(wide){CHECK(gsc_module_compile(p,"wire/one","main(){}",why,sizeof(why)));CHECK(gsc_module_compile(p,"wire/two","main(){}",why,sizeof(why)));}CHECK(gsc_module_compile(p,reverse?rawModule:lowerModule,wireSource,why,sizeof(why)));CHECK(gsc_program_link_module_count(p)==(wide?3:1));CHECK(!gsc_module_compile(p,reverse?lowerModule:rawModule,wireSource,why,sizeof(why)));gsc_program_free(p);++vmDuplicates;}
int main(int argc,char**argv){GscProgram*p;unsigned i,j;(void)argv;if(argc!=1)return 2;AMEdges();AMBytes();AMHelper();AMRawClass();AMCensus();AMReadStock();AMStock(rawModule);AMStock(lowerModule);for(i=0;i<2;i++){AMWire((int)i,0);AMWire((int)i,1);for(j=0;j<2;j++)AMDuplicate((int)i,(int)j);}p=gsc_program_create_with_modules();CHECK(p&&!gsc_module_compile(p,"aitype/123",wireSource,why,sizeof(why)));gsc_program_free(p);free(stockSource);
 printf("ACTOR_MODULE_SOURCE {\"schema\":1,\"build_id\":\"%s\",\"configuration\":\"%s\",\"candidate\":%s,\"stock_bytes\":%u,\"stock_fnv64\":%llu,\"stock_execution\":false,\"GAME_authority\":false}\n",AM_BUILD_ID,AM_CONFIGURATION,AM_CANDIDATE?"true":"false",(unsigned)stockBytes,(unsigned long long)stockHash);
 printf("ACTOR_MODULE_LAYOUT {\"schema\":1,\"pointer_bytes\":%u,\"host_bytes\":%u,\"capacity\":%u,\"root_bytes\":%u,\"module_count_offset\":%u,\"module_roots_offset\":%u,\"history_bytes\":%u,\"parent_history_bytes\":%u,\"history_delta\":%u,\"history_capacity_source\":%u,\"history_static_delta\":%u,\"phase_hook_serial_bytes_source\":%u}\n",(unsigned)sizeof(void*),(unsigned)sizeof(host),(unsigned)GSC_ACTOR_BOOTSTRAP_MODULE_CAPACITY,(unsigned)sizeof(host.module_roots[0]),(unsigned)offsetof(GscSessionActorBootstrapHost,module_count),(unsigned)offsetof(GscSessionActorBootstrapHost,module_roots),(unsigned)sizeof(ActorSpawnerHookHistory),(unsigned)sizeof(AMParentSpawnerHookHistory),(unsigned)(sizeof(ActorSpawnerHookHistory)-sizeof(AMParentSpawnerHookHistory)),(unsigned)COD1_ENTITY_SLOTS,(unsigned)(COD1_ENTITY_SLOTS*(sizeof(ActorSpawnerHookHistory)-sizeof(AMParentSpawnerHookHistory))),(unsigned)(AM_CANDIDATE?32*sizeof(uint64_t):0));
 printf("ACTOR_MODULE_SERVER {\"schema\":1,\"edge_cases\":%u,\"suffix_byte_cases\":%u,\"suffix_helper_cases\":%u,\"capacity_calls\":%u,\"unique_stock_cases\":%u,\"stock_admitted\":%u,\"stock_refused\":%u,\"metadata_sequence_maps\":%u,\"metadata_sequence_calls\":%u,\"metadata_sequence_admitted\":%u,\"metadata_sequence_refused\":%u,\"direct_helper_cases\":%u,\"raw_class_comparison_cases\":%u,\"raw_comparator_is_not_certificate\":true,\"refusal_state_preserved\":true,\"raw_classnames_preserved\":true,\"full_capacity_alias_checked\":true}\n",edgeCases,suffixByteCases,suffixHelperCases,capacityCalls,stockCases,stockAdmitted,stockCases-stockAdmitted,sequenceMaps,sequenceCalls,sequenceAdmitted,sequenceCalls-sequenceAdmitted,helperCases,rawClassCases);
 printf("ACTOR_MODULE_VM {\"schema\":1,\"stock_compile_profiles\":%u,\"stock_function_labels\":3,\"stock_dependency_modules\":12,\"stock_link_refused_missing_dependencies\":true,\"wire_link_profiles\":%u,\"duplicate_refusals\":%u,\"strict_function_case_refusals\":%u,\"names_function_case_matches\":%u,\"factory_function_policy_unchanged\":true,\"canonical_module_identity\":true,\"server_digit_first_preserved\":true,\"VM_digit_first_refused\":true}\n",vmStock,vmWire,vmDuplicates,vmCaseRefusals,vmFoldMatches);
 printf("ACTOR_MODULE_RESULT {\"schema\":1,\"status\":\"passed\",\"GAME_bootstrap_execution\":false,\"stock_GSC_execution\":false,\"stock_GSC_modified\":false}\n");return 0;}
