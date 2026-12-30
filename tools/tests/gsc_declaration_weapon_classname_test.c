/* Actual VM/Session, original CW data and production GAME query/selector.
 * Map/private-storage leaves are diagnostic, not genuine GAME authority. */
#include "../../src/game/q_shared.h"
#include "q_stricmpn_actual.inc"
#define COD1_WEAPONDEF_IMPLEMENTATION
#include "../../src/game/bg_cod1_weapondef.h"
#include "../../src/game/bg_cod1_item_precache.h"
#define GSC_GAME_DECLARATION_PROVIDER_MAIN inherited_provider_main
#define FS_READ WC_FIXTURE_FS_READ
#include "gsc_game_declaration_provider_test.c"
#undef FS_READ
#include "../../src/game/g_cod1_entity_host.h"
static uint64_t cod1EntityEpoch=UINT64_C(0xd43);
static int cod1EntityActive=1,cod1EntityReady;
static void*G_Cod1MapEntities(void){static int fixture;return &fixture;}
#ifndef MAX_CLIENTS
#define MAX_CLIENTS 64
#endif
#ifndef MAX_GENTITIES
#define MAX_GENTITIES 1024
#endif
#include "weapon_model_actor_support.inc"
vmCvar_t g_developer;
const GscWeaponClassnameHost*G_Cod1WeaponClassnameHost(void);
static int WeaponClassnamePrivate(const void*,size_t);
static int ActorGoalPrivate(const void*p,size_t n){return (n&&(!p||n>UINTPTR_MAX-(uintptr_t)p))||WeaponClassnamePrivate(p,n);}
static int ActorGoalBuffers(const void*p,size_t n,void*out,size_t bytes,char*error,size_t cap){return !ActorGoalPrivate(p,n)&&!ActorGoalPrivate(out,bytes)&&!ActorGoalPrivate(error,cap)&&!ActorOverlap(p,n,out,bytes)&&ActorArguments(p,n,out,bytes,error,cap);}
static void EntityError(char*e,size_t n,const char*s){GscTestError(e,n,s);}
static int wcFault,wcCalls,wcWarnings,wcNested;
static void WCPrint(const char*f,...){(void)f;wcWarnings++;}
#define G_Printf WCPrint
#define G_DPrintf WCPrint
#include "../../src/game/gsc_host/g_cod1_weapon_classname.inc"
#undef G_Printf
#undef G_DPrintf
static int WCQuery(void*u,const char*name,int now,GscWeaponClassnameResult*out,char*error,size_t cap,int(*current)(void*),void*ctx){
 int ok;char why[256];(void)u;wcCalls++;
 if(wcFault==6)CW_ResetRegistry();
 if(wcFault==7)wcNested=gsc_session_unload(active->session,active->id,why,sizeof(why));
 if(wcFault==8)((char*)name)[0]='X';
 if(wcFault==10)active->live=0;
 if(wcFault==11)level.time++;
 if(wcFault==17)gscTestId++;
 ok=G_Cod1WeaponClassnameHost()->query(NULL,name,now,out,error,cap,current,ctx);
 if(wcFault==9){out->defined=2;out->classname[0]=0;}
 return ok;
}
static const GscWeaponClassnameHost*WCHost(void){static const GscWeaponClassnameHost h={NULL,WCQuery};return &h;}
#define G_Cod1WeaponClassnameHost WCHost
#include "../../src/game/gsc_host/g_cod1_declaration_weapon_classname.inc"
#undef G_Cod1WeaponClassnameHost
static int WCList(void*u,char*out,int cap){FILE*f;size_t n,i;int count=0,bad;(void)u;f=fopen("weapons-list.bin","rb");if(!f)return -1;n=fread(out,1,(size_t)cap,f);bad=ferror(f)||!feof(f);if(fclose(f))bad=1;if(bad||!n||n>=(size_t)cap||out[n-1])return -1;for(i=0;i<n;i++)if(!out[i])count++;return count;}
static int WCRead(void*u,const char*path,char*out,int cap){FILE*f;size_t n;int bad;(void)u;f=fopen(path,"rb");if(!f)return -1;n=fread(out,1,(size_t)cap,f);bad=ferror(f)||!feof(f);if(fclose(f))bad=1;return bad||n>=(size_t)cap?-1:(int)n;}
static int WCLoaded(void*u){(void)u;return 1;}
static void WCCase(int stack,int k){
 Trial t;cwTableHost_t bank={NULL,WCLoaded,WCList,WCRead};GscDeclarationSelectionSeal seal;GscSessionActorProgramPlan plan;char name[128],expected[128],body[768];const cwDef_t*definition;const char*radiant;int selected=0,ok=0,good,i;
 check(CW_LoadOriginalTable(&bank)==48&&CW_Count()==48,"actual ordered original48 definitions");
 init(&t,"weapon_classname",stack?"stack":"control","classname");wcFault=wcCalls=wcWarnings=0;wcNested=-1;
 gscTestSession=t.session;gscTestId=0;gscTestMapEpoch=cod1EntityEpoch;gscTestBusy=gscTestPreparingEarly=1;gscTestStopRequested=0;gscTestEntityMode=43;cod1EntityReady=0;
 memset(&level,0,sizeof(level));level.spawning=1;level.num_entities=MAX_CLIENTS;g_gametype.integer=GT_SINGLE_PLAYER;
 memset(&gscTestEarlyProgram,0,sizeof(gscTestEarlyProgram));gscTestEarlyProgram.epoch=cod1EntityEpoch;gscTestEarlyProgram.receipt=7;gscTestEarlyProgram.user=&t;gscTestEarlyProgram.current=actor_current;gscTestEarlyProgram.attempted=1;strcpy(gp_expected,"*");strcpy(gscTestEarlyProgram.declarationTrees,gp_expected);
 strcpy(name,k==1?"M1GARAND":k==2?"none":k==3?"":k==4?"__unknown_fixture__":k==5?"__unknown%fixture__":"m1garand");
 definition=CW_Get(CW_Find("m1garand"));radiant=CW_String(definition,"radiantName");check(radiant&&radiant[0]&&strlen(radiant)<128,"original nonempty Radiant name witness");strcpy(expected,radiant);
 if(k!=15)check(select_new(&t,&t.input,t.error,sizeof(t.error)),"independent declaration owner");
 if(k==20){check(execution(&t),"Actor execution selected separately");plan=actor_plan(&t);check(gsc_session_select_actor_program(t.session,&plan,t.error,sizeof(t.error)),"Actor plan before classname capability");}
 if(k==15)gscTestEarlyProgram.cancelled=1;
 GscDeclarationSelectionCapture(&seal);selected=GscTestSelectDeclarationWeaponClassnames(&seal,t.error,sizeof(t.error));check(selected==(k!=15),"actual GAME selector admission");
 if(k==15)gscTestEarlyProgram.cancelled=0;
 if(k==14)check(!GscTestSelectDeclarationWeaponClassnames(&seal,t.error,sizeof(t.error)),"duplicate preserves existing classname provider");
 if(k==21){check(execution(&t),"independent Actor execution selection");plan=actor_plan(&t);check(gsc_session_select_actor_program(t.session,&plan,t.error,sizeof(t.error)),"classname capability before Actor plan");}
 if(k==20||k==21){ok=1;goto done;}
 wcFault=k;
 if(k==15)strcpy(body,"main(){report(1);}");
 else if(k==18)strcpy(body,"main(){report(getWeaponClassname(7));}");
 else if(k==19)strcpy(body,"main(){report(getWeaponClassname());}");
 else if(k>=2&&k<=4)snprintf(body,sizeof(body),"main(){c=getWeaponClassname(\"%s\");report(!isDefined(c));}",name);
 else snprintf(body,sizeof(body),"main(){%sc=getWeaponClassname(\"%s\");report(c==\"%s\");}",k==12?"wait 0.05;":"",name,expected);
 source(&t,body);
 if(prepare(&t,stack)){
  gscTestId=t.id;gscTestPreparingEarly=0;level.spawning=k==16;cod1EntityReady=1;gscTestEarlyProgram.prepared=gscTestEarlyProgram.consumed=1;t.phase=3;
  ok=gsc_session_start(t.session,t.id,0,t.error,sizeof(t.error));
  if(k==12&&ok){t.phase=4;level.time=50;ok=gsc_session_advance(t.session,t.id,50,t.error,sizeof(t.error));}
  if(k==13&&ok){uint64_t old=t.id;check(gsc_session_unload(t.session,t.id,t.error,sizeof(t.error)),"unload classname owner");check(!gsc_session_advance(t.session,old,50,t.error,sizeof(t.error)),"stale classname Session refuses");check(prepare(&t,stack),"reload same copied capability");gscTestId=t.id;t.phase=3;ok=gsc_session_start(t.session,t.id,0,t.error,sizeof(t.error));}
 }
 good=k<=4||(k>=12&&k<=15);check(ok==good,"classname completion/refusal");check(t.outputs==(good?(k==13?2:1):0),"no invalid/retired publication");
 for(i=0;i<t.outputs;i++)check(t.values[i]==UINT32_C(0x3f800000),"actual native classname/undefined result matches witness");
 if(k==7)check(wcNested==0,"Session reentry refuses");check(t.reads==t.releases&&t.draws==0,"source leases/no RNG");
done:
 printf("CLASS_CASE {\"backend\":\"%s\",\"case\":%d,\"selected\":%s,\"success\":%s,\"outputs\":%d,\"queries\":%d}\n",stack?"stack":"control",k,selected?"true":"false",ok?"true":"false",t.outputs,wcCalls);
 check(gsc_session_destroy(t.session,t.error,sizeof(t.error)),"classname Session destroyed");active=NULL;
}
int main(void){int stack,k;for(stack=0;stack<2;stack++)for(k=0;k<22;k++)WCCase(stack,k);CW_ResetRegistry();puts("CLASS_RESULT {\"status\":\"passed\",\"cases\":44,\"actual_CW_GAME_query\":true,\"genuine_GAME_authority\":false}");return 0;}
