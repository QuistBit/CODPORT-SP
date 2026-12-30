/* Whole GSC TUs plus actual CW adapter/GAME model lookup. Map endpoints
 * are fixtures; no genuine Actor or GAME startup authority is claimed. */
#include "../../src/game/q_shared.h"
#include "q_stricmpn_actual.inc"
#define COD1_WEAPONDEF_IMPLEMENTATION
#include "../../src/game/bg_cod1_weapondef.h"
#define GSC_GAME_DECLARATION_PROVIDER_MAIN inherited_provider_main
#define FS_READ WM_FIXTURE_FS_READ
#include "gsc_game_declaration_provider_test.c"
#undef FS_READ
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
static void EntityError(char*e,size_t n,const char*s){GscTestError(e,n,s);}
static int wmFault,wmCalls,wmWarnings,wmNested;
static void WMPrint(const char*f,...){(void)f;wmWarnings++;}
#define G_Printf WMPrint
#include "../../src/game/gsc_host/g_cod1_weapon_model.inc"
#undef G_Printf
#include "../../src/game/g_cod1_weapon_model_cw.h"
static int WMQuery(void*u,const char*name,char model[128],char*error,size_t cap,int(*current)(void*),void*ctx){
 int ok;(void)u;wmCalls++;
 if(wmFault==6)CW_ResetRegistry();
 if(wmFault==7)wmNested=gsc_session_unload(active->session,active->id,error,cap);
 if(wmFault==8)((char*)name)[0]='X';
 if(wmFault==11)active->live=0;
 ok=G_Cod1WeaponModelHost()->query(NULL,name,model,error,cap,current,ctx);
 if(wmFault==9)memset(model,'X',128);
 return wmFault==10?2:ok;
}
static const GscWeaponModelHost*WMHost(void){static const GscWeaponModelHost h={NULL,WMQuery};return &h;}
#define G_Cod1WeaponModelHost WMHost
#include "../../src/game/gsc_host/g_cod1_declaration_weapon_model.inc"
#undef G_Cod1WeaponModelHost
static int WMCurrent(void*u){(void)u;return 1;}
static int WMList(void*u,char*out,int cap){FILE*f;size_t n,i;int count=0,bad;(void)u;f=fopen("weapons-list.bin","rb");if(!f)return -1;n=fread(out,1,(size_t)cap,f);bad=ferror(f)||!feof(f);if(fclose(f))bad=1;if(bad||!n||n>=(size_t)cap||out[n-1])return -1;for(i=0;i<n;i++)if(!out[i])count++;return count;}
static int WMRead(void*u,const char*path,char*out,int cap){FILE*f;size_t n;int bad;(void)u;f=fopen(path,"rb");if(!f)return -1;n=fread(out,1,(size_t)cap,f);bad=ferror(f)||!feof(f);if(fclose(f))bad=1;return bad||n>=(size_t)cap?-1:(int)n;}
static void WMCase(int stack,int k){
 Trial t;cwTableHost_t bank={NULL,WMCurrent,WMList,WMRead};GscDeclarationSelectionSeal seal;char body[1024],name[128],model[128];const cwDef_t*definition;const char*value;int ok=0,i,selected=0,good=k<6||k>=12;
 check(CW_LoadOriginalTable(&bank)==48&&CW_Count()==48,"actual complete original ordered weapon bank");WeaponModelsReset();
 init(&t,"weapon_model",stack?"stack":"control","weapon");wmFault=k;wmCalls=wmWarnings=0;wmNested=-1;
 gscTestSession=t.session;gscTestId=0;gscTestMapEpoch=cod1EntityEpoch;gscTestBusy=gscTestPreparingEarly=1;gscTestStopRequested=0;gscTestEntityMode=43;cod1EntityReady=0;
 memset(&level,0,sizeof(level));level.spawning=1;level.num_entities=MAX_CLIENTS;g_gametype.integer=GT_SINGLE_PLAYER;
 memset(&gscTestEarlyProgram,0,sizeof(gscTestEarlyProgram));gscTestEarlyProgram.epoch=cod1EntityEpoch;gscTestEarlyProgram.receipt=7;gscTestEarlyProgram.user=&t;gscTestEarlyProgram.current=actor_current;gscTestEarlyProgram.attempted=1;strcpy(gp_expected,"*");strcpy(gscTestEarlyProgram.declarationTrees,gp_expected);
 strcpy(name,k==1?"M1GARAND":k==2?"none":k==3?"__unknown_fixture__":k==4?"":"m1garand");
 if(k==5){for(i=0;i<CW_Count();i++){definition=CW_Get(i);value=CW_String(definition,"worldModel");if(!value||!value[0]){strcpy(name,definition->name);break;}}check(i<CW_Count(),"actual present semantic-empty model");}
 definition=CW_Get(CW_Find(name));value=definition?CW_String(definition,"worldModel"):NULL;memset(model,0,sizeof(model));if(value){check(strlen(value)<128,"bounded expected original model");strcpy(model,value);}
 if(k!=15)check(select_new(&t,&t.input,t.error,sizeof(t.error)),"independent declaration metadata");
 if(k==14||k==15){GscWeaponModelHost invalid={NULL,k==14?NULL:WMQuery};check(!gsc_session_select_declaration_weapon_model(t.session,&invalid,t.error,sizeof(t.error)),"invalid/missing declaration selector preserves state");}
 if(k!=15){GscDeclarationSelectionCapture(&seal);selected=GscTestSelectDeclarationWeaponModels(&seal,t.error,sizeof(t.error));check(selected,"actual GAME CW table/Session bridge");}
 if(k==15)strcpy(body,"main(){report(1);}");
 else if(k==16)strcpy(body,"main(){report(getWeaponModel(7));}");
 else if(k==17)strcpy(body,"main(){report(getWeaponModel());}");
 else snprintf(body,sizeof(body),"main(){%sm=getWeaponModel(\"%s\");report(m==\"%s\");}",k==12?"wait 0.05;":"",name,model);
 source(&t,body);if(prepare(&t,stack)){
  gscTestId=t.id;gscTestPreparingEarly=0;level.spawning=0;cod1EntityReady=1;t.phase=3;ok=gsc_session_start(t.session,t.id,0,t.error,sizeof(t.error));
  if(k==12&&ok){t.phase=4;level.time=50;ok=gsc_session_advance(t.session,t.id,50,t.error,sizeof(t.error));}
  if(k==13&&ok){uint64_t old=t.id;check(gsc_session_unload(t.session,t.id,t.error,sizeof(t.error)),"unload selected model owner");check(!gsc_session_advance(t.session,old,50,t.error,sizeof(t.error)),"stale session refused");check(prepare(&t,stack),"reload selected model profile");gscTestId=t.id;t.phase=3;ok=gsc_session_start(t.session,t.id,0,t.error,sizeof(t.error));}
 }
 if(k>=16)good=0;
 check(ok==good&&t.outputs==(good?(k==13?2:1):0),"native model completion/refusal");if(good)for(i=0;i<t.outputs;i++)check(t.values[i]==UINT32_C(0x3f800000),"actual model equals original CW metadata");
 check(t.reads==t.releases&&t.draws==0,"source leases and no RNG draws");if(k==7)check(wmNested==0,"Session reentry denied");
 printf("WEAPON_CASE {\"backend\":\"%s\",\"case\":%d,\"selected\":%s,\"success\":%s,\"outputs\":%d,\"queries\":%d,\"warnings\":%d}\n",stack?"stack":"control",k,selected?"true":"false",ok?"true":"false",t.outputs,wmCalls,wmWarnings);
 check(gsc_session_destroy(t.session,t.error,sizeof(t.error)),"Session destroyed");active=NULL;
}
int main(void){int stack,k;for(stack=0;stack<2;stack++)for(k=0;k<18;k++)WMCase(stack,k);CW_ResetRegistry();printf("WEAPON_RESULT {\"status\":\"passed\",\"cases\":36,\"actual_CW_GAME_query\":true,\"genuine_GAME_authority\":false}\n");return 0;}
