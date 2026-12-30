#include <windows.h>
#include <io.h>
#include <direct.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <stdarg.h>
#include "game/q_shared.h"
#include "qcommon/qcommon.h"
#define CHECK(x) ((x)?(void)0:(fprintf(stderr,"FAIL %d %s\n",__LINE__,#x),ExitProcess(3)))
static unsigned backend,diagnostics[2];
static void*allocations[30000];static unsigned allocation_count,live,temp_live,groups;
static void*owned_alloc(size_t n){void*p=calloc(1,n?n:1);CHECK(p&&allocation_count<30000);allocations[allocation_count++]=p;live++;return p;}
void Z_Free(void*p){unsigned i;CHECK(p);for(i=0;i<allocation_count;i++)if(allocations[i]==p){allocations[i]=NULL;free(p);live--;return;}CHECK(0);}
void*Z_Malloc(int n){CHECK(n>=0);return owned_alloc((size_t)n);}
char*CopyString(const char*s){char*p=owned_alloc(strlen(s)+1);strcpy(p,s);return p;}
void*Hunk_AllocateTempMemory(int n){temp_live++;return Z_Malloc(n);}
void Hunk_FreeTempMemory(void*p){CHECK(temp_live);temp_live--;Z_Free(p);}
void Hunk_ClearTempMemory(void){CHECK(!temp_live);}
void QDECL Com_Printf(const char*fmt,...){CHECK(fmt);CHECK(!strstr(fmt,"overflow"));diagnostics[backend]++;}
void QDECL Com_DPrintf(const char*fmt,...){CHECK(fmt);}
void QDECL Com_Error(int code,const char*fmt,...){(void)code;CHECK(fmt);fprintf(stderr,"unexpected engine error\n");ExitProcess(4);}
void QDECL Sys_Error(const char*fmt,...){CHECK(fmt);ExitProcess(5);}
int Com_Filter(char*f,char*n,int c){(void)f;(void)n;(void)c;CHECK(0);return 0;}
int Com_FilterPath(char*f,char*n,int c){(void)f;(void)n;(void)c;CHECK(0);return 0;}
qboolean CL_GameCommand(void){CHECK(0);return qfalse;}
qboolean SV_GameCommand(void){CHECK(0);return qfalse;}
qboolean UI_GameCommand(void){CHECK(0);return qfalse;}
void CL_ForwardCommandToServer(const char*s){(void)s;CHECK(0);}
void Sys_EndStreamedFile(fileHandle_t f){(void)f;CHECK(0);}
void Sys_StreamSeek(fileHandle_t f,int o,int origin){(void)f;(void)o;(void)origin;CHECK(0);}
qboolean com_fullyInitialized;
cvar_t *com_journal,*com_cl_running,*com_sv_running;fileHandle_t com_journalDataFile;
void Com_Memcpy(void*d,const void*s,const size_t n){memcpy(d,s,n);}
void Com_Memset(void*d,const int v,const size_t n){memset(d,v,n);}
qboolean Com_SafeMode(void){CHECK(0);return qfalse;}
void Com_StartupVariable(const char*s){(void)s;CHECK(0);}
void Sys_Print(const char*s){CHECK(s);CHECK(0);}
char*Sys_DefaultCDPath(void){CHECK(0);return NULL;}
char*Sys_DefaultInstallPath(void){CHECK(0);return NULL;}
char*Sys_DefaultHomePath(void){CHECK(0);return NULL;}
void Com_AppendCDKey(const char*s){(void)s;CHECK(0);}
void Com_ReadCDKey(const char*s){(void)s;CHECK(0);}
/* GENERATED_OS_LIST */
#include "qcommon/cod1_log_win.inc"
#include "qcommon/files.c"
#include "qcommon/cod1_user_config_owner.h"

cvar_t *Cvar_Set2(const char*,const char*,qboolean);
static unsigned char *image,*native_bootstrap,*native_gate;
static void put32(void*p,uintptr_t v){memcpy(p,&v,4);}
static unsigned get32(const void*p){unsigned v;memcpy(&v,p,4);return v;}
static int attempts[32],attempt_count,success_at;
static int record_catalog(int language){CHECK(attempt_count<32);attempts[attempt_count++]=language;return attempt_count==success_at;}
__declspec(naked)static void native_catalog(void){__asm{push eax
 call record_catalog
 add esp,4
 ret}}
__declspec(naked)static void native_set(void){__asm{push eax
 push dword ptr[esp+12]
 push dword ptr[esp+12]
 call Cvar_Set2
 add esp,12
 ret}}
__declspec(naked)static void native_lookup(void){__asm{push dword ptr[esp+4]
 push edx
 call FS_StringEdGet
 add esp,8
 ret}}
static uintptr_t external(unsigned a){switch(a){case 0x4a1300:return(uintptr_t)native_lookup;case 0x4319f0:return(uintptr_t)Cvar_Get;case 0x431cf0:return(uintptr_t)native_set;case 0x440940:return(uintptr_t)va;case 0x42e300:return(uintptr_t)Com_Printf;case 0x49ef30:return(uintptr_t)native_catalog;default:CHECK(0);return 0;}}
/* GENERATED_NATIVE_LOADER */
static int record_current_attempt(void){return record_catalog(fs_language->integer);}
/* GENERATED_C_POLICY */
static searchpath_t nodes[32];static unsigned native_groups;
static void mount(const int*ids,const int*localized,unsigned n){unsigned i;CHECK(n<=32);memset(nodes,0,sizeof(nodes));for(i=0;i<n;i++){nodes[i].next=i+1<n?nodes+i+1:NULL;nodes[i].localized=localized?localized[i]:1;nodes[i].language=ids[i];if(i&1)nodes[i].pack=(void*)1;else nodes[i].dir=(void*)1;}fs_searchpaths=n?nodes:NULL;put32(image+0xff9e3c,(uintptr_t)fs_searchpaths);}
static void start(int language,int success){char b[32];snprintf(b,sizeof(b),"%d",language);Cvar_Set("cl_language",b);put32(image+0x10bd624,(uintptr_t)Cvar_Get("cl_language","0",33));attempt_count=0;success_at=success;memset(attempts,0,sizeof(attempts));}
static void compare_count(int selected,int expected){unsigned d;start(selected,1);diagnostics[0]=diagnostics[1]=0;backend=1;((void(__cdecl*)(void))native_bootstrap)();CHECK(Cvar_VariableIntegerValue("cl_languagesavailable")==expected&&attempt_count==1&&attempts[0]==selected);d=diagnostics[1];Cvar_Set("cl_languagesavailable","0");start(selected,1);backend=0;CandidatePolicy();CHECK(Cvar_VariableIntegerValue("cl_languagesavailable")==expected&&diagnostics[0]==d&&Cvar_VariableIntegerValue("cl_language")==selected);groups++;}
static void trace(int selected,int success,const int*expected,unsigned n,int final,int asian){unsigned i;start(selected,success);((void(__cdecl*)(void))native_bootstrap)();CHECK(attempt_count==(int)n);for(i=0;i<n;i++)CHECK(attempts[i]==expected[i]);CHECK(Cvar_VariableIntegerValue("cl_language")==final&&(int)get32(image+0x8950b0)==asian);start(selected,success);CandidatePolicy();CHECK(attempt_count==(int)n);for(i=0;i<n;i++)CHECK(attempts[i]==expected[i]);CHECK(Cvar_VariableIntegerValue("cl_language")==final);native_groups++;}
__declspec(naked)static const char*gate_call(const char*p){__asm{mov eax,dword ptr[esp+4]
 jmp native_gate}}
static unsigned gate_groups;
static void check_gate(const char*p){const char*a=gate_call(p),*b=FS_StringEdTranslate(p);CHECK(a==b);gate_groups++;}
int main(int argc,char**argv){unsigned i;int all[16],ids[]={0,0,3,-1,99,13},flags[]={1,1,1,1,1,0};int sparse[]={1,8};int a[]={7,0,3},b[]={3,0,3},c[]={12,1,8},d[]={8},e[]={12},f[]={13};CHECK(argc==2&&sizeof(searchpath_t)==20);Cbuf_Init();Cmd_Init();Cvar_Init();FS_InitLocalizedSearch();Cvar_Get("cl_languagesavailable","0",0);load_original(argv[1]);mount(NULL,NULL,0);compare_count(7,0);mount(ids,flags,6);compare_count(8,2);mount(ids,NULL,6);compare_count(13,3);for(i=0;i<14;i++)all[i]=(int)i;all[14]=13;all[15]=0;mount(all,NULL,16);compare_count(12,14);Cvar_Set("fs_ignoreLozalized","1");compare_count(99,14);Cvar_Set("fs_ignoreLozalized","0");compare_count(0,14);Cbuf_AddText("set cl_languagesavailable 0\n");Cbuf_Execute();CHECK(!Cvar_VariableIntegerValue("cl_languagesavailable"));CandidatePolicy();CHECK(Cvar_VariableIntegerValue("cl_languagesavailable")==14);groups++;mount(ids,flags,6);trace(7,3,a,3,3,0);trace(3,3,b,3,3,0);mount(sparse,NULL,2);trace(12,0,c,3,0,0);mount(NULL,NULL,0);trace(8,0,d,1,0,0);trace(12,1,e,1,12,1);trace(13,1,f,1,13,0);CHECK(Cvar_Get("cl_languagesavailable","0",0)->flags==0);SE_BeginFile("localizedstrings/english/gate.str",1);SE_Reference("VALUE");SE_Store("VALUE","translated",0);CHECK(fs_languageTranslate&&fs_languageTranslate->flags==CVAR_LATCH);put32(image+0x1026e54,(uintptr_t)fs_languageTranslate);{int mode;const char*inputs[]={"","A","GATE_VALUE","MISSING","@GATE_VALUE"};for(mode=-1;mode<=1;mode++){Cvar_Set("cl_languagetranslate",va("%d",mode));for(i=0;i<5;i++)check_gate(inputs[i]);}Cvar_Set("cl_languagetranslate","1");Cvar_Set2("cl_languagetranslate","0",qfalse);CHECK(fs_languageTranslate->integer==1&&fs_languageTranslate->latchedString);check_gate("GATE_VALUE");{cvar_t*saved=fs_languageTranslate;fs_languageTranslate=NULL;put32(image+0x1026e54,0);check_gate("GATE_VALUE");fs_languageTranslate=saved;put32(image+0x1026e54,(uintptr_t)saved);}CHECK(FS_StringEdTranslate(NULL)==NULL);}
for(i=0;i<allocation_count;i++)if(allocations[i])free(allocations[i]);printf("PASS AVAILABILITY count_groups=%u native_reference_traces=%u original_bootstrap=1 catalog_leaf=RECORDED_ONLY candidate_selection=PASS translation_gate_groups=%u Asian_consumer=NOT_BOUND\n",groups,native_groups,gate_groups);return 0;}
