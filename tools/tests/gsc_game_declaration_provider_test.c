/* Actual GAME adapter and whole GSC TUs. VFS/early authority are bounded
 * fixtures, not a genuine GameInit/owner/retail acceptance. */
#define main inherited_namespace_main
#include "gsc_declaration_namespace_test.c"
#undef main
#include "../../src/game/gsc_host/g_cod1_declaration_trees.h"

typedef int fileHandle_t;
enum { FS_READ=0, GT_SINGLE_PLAYER=2 };
static GscSession *gscTestSession;
static uint64_t gscTestId,gscTestMapEpoch;
static int gscTestBusy,gscTestStopRequested,gscTestPreparingEarly,gscTestEntityMode;
static struct { int spawning,restarted,time,num_entities; } level;
static struct { int integer; } g_gametype;
static struct {uint64_t epoch,receipt;void*user;int(*current)(void*,uint64_t,uint64_t);
 int attempted,prepared,consumed,cancelled;char declarationTrees[C1DT45_READ_CAPACITY];}gscTestEarlyProgram;
static int gp_fault,gp_opens,gp_closes,gp_reads,gp_allocs,gp_frees,gp_file,gp_resources,gp_nested;
static char gp_expected[C1DT45_READ_CAPACITY];
static const char*gp_atr;
static const unsigned char*gp_clip;static size_t gp_clip_bytes;static int gp_clip_open;
static uint64_t G_Cod1EntityMapEpoch(void){return UINT64_C(0xd43);}
static int GscEarlyTrees(char trees[C1DT45_READ_CAPACITY]){
 memcpy(trees,gscTestEarlyProgram.declarationTrees,C1DT45_READ_CAPACITY);
 return 1;
}
static int GscTestEarlyCurrent(void){return active&&active->live&&!strcmp(gp_expected,gscTestEarlyProgram.declarationTrees);}
static int GscCampaignProgramCurrent(uint64_t e){return e==G_Cod1EntityMapEpoch()&&GscTestEarlyCurrent()&&certificate(e);}
static void GscTestError(char*e,size_t n,const char*s){if(e&&n)snprintf(e,n,"%s",s);}
enum {C1CP47_K_DECLARATION_TREES=1};
static void GscConfigString47(unsigned key,char*out,size_t n){check(key==1,"fixture config key");snprintf(out,n,"%s",gp_expected);}
static void*gp_calloc(size_t n,size_t size){void*p;if(gp_fault==9)return NULL;p=calloc(n,size);if(p)gp_allocs++;return p;}
static void gp_free(void*p){if(p){gp_frees++;free(p);}}
static int trap_FS_FOpenFile(const char*path,fileHandle_t*out,int mode){
 gp_clip_open=gp_clip&&!strcmp(path,"xanim/ladder_climbup");
 check(!gp_file&&mode==FS_READ&&(gp_clip_open||(!strncmp(path,"animtrees/",10)&&strstr(path,".atr"))),"bounded canonical VFS request");gp_opens++;
 if(gp_fault==2){*out=0;return -1;}
 *out=gp_file=42;if(gp_fault==6)active->live=0;
 if(gp_fault==21){char e[512];gp_nested=gsc_session_unload(active->session,active->id,e,sizeof(e));}
 return gp_fault==3?0:gp_fault==4?(gp_clip_open?16777217:131073):gp_clip_open?(int)gp_clip_bytes:(int)strlen(gp_atr);
}
static int trap_FS_ReadCount(void*out,int n,fileHandle_t file){
 int got=n;check(file==42&&gp_file==42&&n==(gp_clip_open?(int)gp_clip_bytes:(int)strlen(gp_atr)),"exact VFS read extent");gp_reads++;
 if(gp_fault==5)got--;memcpy(out,gp_clip_open?(const void*)gp_clip:(const void*)gp_atr,(size_t)got);
 if(gp_fault==7)active->live=0;
 if(gp_fault==20)strcpy(gscTestEarlyProgram.declarationTrees,"fixture_b");
 return got;
}
static void trap_FS_FCloseFile(fileHandle_t f){check(f==42&&gp_file==42,"exact owned handle close");gp_file=0;gp_closes++;if(gp_fault==8)active->live=0;}
static unsigned GscTestAnimationNamespaceHash(const void*p,size_t n){const unsigned char*b=p;unsigned h=2166136261u;while(n--)h=(h^*b++)*16777619u;return h;}
static void gp_print(const char*f,...){if(strstr(f,"REQUIRED_RESOURCE")){gp_resources++;if(gp_fault==10)active->live=0;}}
#define COD1_GSC_VFS_CALLOC gp_calloc
#define COD1_GSC_VFS_FREE gp_free
#define Com_sprintf snprintf
#define G_Printf gp_print
#include "../../src/qcommon/cod1_actor_root14.h"
#include "../../src/game/gsc_host/g_cod1_declaration_length.inc"
#include "../../src/game/gsc_host/g_cod1_declaration_namespace.inc"
#undef G_Printf

static const char*const gp_names[]={"one","two","missing","empty","oversize","short_read","retire_open","retire_read","retire_close","allocation_failure","retire_log","retired_selection","wrong_user","unsafe_name","release_after_retirement","malformed","zero_declarations","explicit_preserved","empty_preserved","literal_auto_preserved","configuration_change","Session_reentry"};
#ifndef GSC_GAME_DECLARATION_PROVIDER_MAIN
#define GSC_GAME_DECLARATION_PROVIDER_MAIN main
#endif
int GSC_GAME_DECLARATION_PROVIDER_MAIN(void){
 int stack,k;
 check(C1DT45_Automatic("*",2)&&!C1DT45_Automatic("*",1)&&!C1DT45_Automatic("*x",3)&&!C1DT45_Automatic("*,a",4)&&!C1DT45_Automatic("auto",5)&&!C1DT45_Automatic(" *",3),"reserved opt-in is exact and bounded");
 printf("GP_SOURCE {\"schema\":1,\"build_id\":\"%s\",\"configuration\":\"%s\",\"GAME_authority\":false,\"VFS_fixture\":true}\n",NS_BUILD_ID,NS_CONFIGURATION);
 for(stack=0;stack<2;stack++)for(k=0;k<22;k++){
  Trial t;int selected,ok=0,expected=(k==0||k==1||k==17||k==18||k==19);GscSessionSnapshot snap;
  init(&t,gp_names[k],stack?"stack":"legacy","GAME-adapter");
  gp_fault=k;gp_opens=gp_closes=gp_reads=gp_allocs=gp_frees=gp_file=gp_resources=0;gp_nested=-1;
  gscTestSession=t.session;gscTestId=0;gscTestMapEpoch=G_Cod1EntityMapEpoch();gscTestBusy=gscTestPreparingEarly=1;gscTestStopRequested=0;gscTestEntityMode=43;
  memset(&level,0,sizeof(level));level.spawning=1;level.num_entities=1;g_gametype.integer=GT_SINGLE_PLAYER;
  memset(&gscTestEarlyProgram,0,sizeof(gscTestEarlyProgram));gscTestEarlyProgram.epoch=gscTestMapEpoch;gscTestEarlyProgram.receipt=7;gscTestEarlyProgram.user=&t;gscTestEarlyProgram.current=actor_current;gscTestEarlyProgram.attempted=1;
  strcpy(gp_expected,k==17?"fixture_a":k==18?"":k==19?"auto":"*");strcpy(gscTestEarlyProgram.declarationTrees,gp_expected);
  gp_atr=k==15?"{":"leaf0\n";
  source(&t,k==1?"#using_animtree(\"fixture_a\"); a(){return %leaf0;} #using_animtree(\"fixture_b\"); main(){report(a()!=%leaf0);}":k==16||k==18?"main(){report(1);}":k==19?"#using_animtree(\"auto\"); main(){report(%leaf0==%leaf0);}":"#using_animtree(\"fixture_a\"); main(){report(%leaf0==%leaf0);}");
  if(k==11)t.live=0;
  selected=GscTestSelectDeclarationNamespace(t.error,sizeof(t.error));check(selected==(k!=11),"actual GAME selector outcome");
  if(k==12||k==13||k==14){
   GscSessionSource lease;memset(&lease,0xa5,sizeof(lease));
   ok=GscTestRequiredDeclarationRead(k==12?NULL:t.session,k==13?"../bad":"fixture_a",&lease,t.error,sizeof(t.error));
   check(ok==(k==14),"direct adapter refusal or lease");
   if(ok){t.live=0;GscTestRequiredDeclarationRelease(t.session,&lease);}else check(!lease.data&&!lease.size&&!lease.token,"failure publishes no lease");
  }else if(selected){ok=run(&t,stack);check(ok==expected,"whole production prepare/Runtime result");}
  check(!gp_file&&gp_allocs==gp_frees&&gp_closes==gp_opens-(k==2?1:0),"all file and allocation leases balanced, including retirement");
  check(gsc_session_snapshot(t.session,&snap)&&t.reads==t.releases&&!t.queries,"actual Session state/source leases, no query grant");
  if(expected)check(t.outputs==1&&t.values[0]==UINT32_C(0x3f800000),"actual VM namespaced equality output");
  if(k==21)check(gp_nested==0&&!ok&&snap.error[0],"actual Session busy reentry poisons preparation");
  printf("GP_CASE {\"schema\":1,\"case\":%d,\"name\":\"%s\",\"backend\":\"%s\",\"selected\":%d,\"completed\":%d,\"opens\":%d,\"closes\":%d,\"allocations\":%d,\"frees\":%d,\"resources\":%d,\"outputs\":%d,\"state\":%d}\n",k,gp_names[k],stack?"stack":"legacy",selected,ok,gp_opens,gp_closes,gp_allocs,gp_frees,gp_resources,t.outputs,snap.state);
  check(gsc_session_destroy(t.session,t.error,sizeof(t.error)),"actual Session cleanup");active=NULL;gscTestSession=NULL;
 }
 puts("GP_RESULT {\"schema\":1,\"status\":\"passed\",\"groups\":44,\"GAME_authority\":false,\"performance_claim\":false}");return 0;
}
