#include "game/q_shared.h"
#include "qcommon/qcommon.h"
#include <windows.h>
#include <stdint.h>
#include <stdio.h>
#include <stdlib.h>
#include <setjmp.h>
#define CHECK(x) do{if(!(x)){fprintf(stderr,"FAIL %u %s\n",__LINE__,#x);exit(2);}}while(0)
/* GENERATED_LIMIT */
static int fs_numServerReferencedPaks,fs_serverReferencedPaks[MAX_SEARCH_PATHS];static char*fs_serverReferencedPakNames[MAX_SEARCH_PATHS];
static unsigned char*image;static void*native_clear,*native_referenced;static unsigned backend,allocs[2],frees[2],live[2],error_code,trap_active,groups;static jmp_buf error_env;static char error_text[128];
typedef struct{void*p;unsigned owner;}Allocation;static Allocation ledger[4096];static unsigned allocation_count;
static uint32_t get32(void*p){uint32_t x;memcpy(&x,p,4);return x;}
static void put32(void*p,uintptr_t x){uint32_t n=(uint32_t)x;memcpy(p,&n,4);}
static void*owned_alloc(size_t n){void*p=malloc(n?n:1);CHECK(p&&allocation_count<4096);ledger[allocation_count].p=p;ledger[allocation_count++].owner=backend;allocs[backend]++;live[backend]++;memset(p,0xcd,n);return p;}
void*Z_Malloc(int n){void*p;CHECK(n>=0);p=owned_alloc((size_t)n);memset(p,0,(size_t)n);return p;}
void Z_Free(void*p){unsigned i;CHECK(p);for(i=0;i<allocation_count;i++)if(ledger[i].p==p){CHECK(ledger[i].owner==backend);ledger[i].p=NULL;free(p);frees[backend]++;CHECK(live[backend]);live[backend]--;return;}CHECK(0);}
char*CopyString(const char*s){char*p=Z_Malloc((int)strlen(s)+1);strcpy(p,s);return p;}
void QDECL Com_Printf(const char*fmt,...){CHECK(fmt);}
void QDECL Com_DPrintf(const char*fmt,...){CHECK(fmt);}
void QDECL Com_Error(int code,const char*fmt,...){CHECK(trap_active&&code==ERR_DROP&&fmt);error_code=(unsigned)code;strcpy(error_text,fmt);longjmp(error_env,1);}
/* Link-only command-dispatch dependencies; tokenization must never call these. */
cvar_t*com_sv_running,*com_cl_running;
char*Cvar_VariableString(const char*n){(void)n;CHECK(0);return NULL;}
qboolean Cvar_Command(void){CHECK(0);return qfalse;}
int FS_ReadFile(const char*n,void**p){(void)n;(void)p;CHECK(0);return -1;}
void FS_FreeFile(void*p){(void)p;CHECK(0);}
int Com_Filter(char*f,char*n,int c){(void)f;(void)n;(void)c;CHECK(0);return 0;}
qboolean CL_GameCommand(void){CHECK(0);return qfalse;}
qboolean SV_GameCommand(void){CHECK(0);return qfalse;}
qboolean UI_GameCommand(void){CHECK(0);return qfalse;}
void CL_ForwardCommandToServer(const char*s){(void)s;CHECK(0);}
/* GENERATED_PRODUCTION_OWNER */
static void tokenize(const char*s){int i;Cmd_TokenizeString(s);CHECK(Cmd_Argc()<=64);put32(image+0x485db8,(uintptr_t)Cmd_Argc());for(i=0;i<64;i++)put32(image+0x4838b8+i*4,(uintptr_t)Cmd_Argv(i));}
__declspec(naked)static void tokenize_call(void){__asm{push eax
 call tokenize
 add esp,4
 ret}}
static void allocation_failure(void){CHECK(0);}
static uintptr_t external(unsigned a){switch(a){case 0x421260:return(uintptr_t)tokenize_call;case 0x51b768:return(uintptr_t)Z_Free;case 0x51a945:return(uintptr_t)atoi;case 0x51bba7:return(uintptr_t)owned_alloc;case 0x42b1d0:return(uintptr_t)memset;case 0x451990:return(uintptr_t)allocation_failure;case 0x42e660:return(uintptr_t)Com_Error;default:CHECK(0);return 0;}}
/* GENERATED_NATIVE_LOADER */
__declspec(naked)static void referenced_call(const char*s,const char*n){__asm{mov eax,dword ptr[esp+4]
 mov ecx,dword ptr[esp+8]
 jmp native_referenced}}
static unsigned invoke(unsigned which,const char*s,const char*n){backend=which;error_code=0;error_text[0]=0;trap_active=1;if(!setjmp(error_env)){if(which)referenced_call(s,n);else FS_PureServerSetReferencedPaks(s,n);}trap_active=0;return error_code;}
static void compare(const char*s,const char*n,unsigned expected_error){unsigned a,b,i;char error[128],tokens[64][128];int argc;a=invoke(1,s,n);strcpy(error,error_text);argc=Cmd_Argc();for(i=0;i<(unsigned)argc;i++){CHECK(strlen(Cmd_Argv((int)i))<128);strcpy(tokens[i],Cmd_Argv((int)i));}b=invoke(0,s,n);CHECK(a==b&&a==expected_error&&!strcmp(error,error_text));CHECK(Cmd_Argc()==argc);for(i=0;i<(unsigned)argc;i++)CHECK(!strcmp(tokens[i],Cmd_Argv((int)i)));CHECK((unsigned)fs_numServerReferencedPaks==get32(image+0x10dfaa4));for(i=0;i<64;i++){char*original=(char*)(uintptr_t)get32(image+0x10d7960+i*4);CHECK((uint32_t)fs_serverReferencedPaks[i]==get32(image+0x10d3940+i*4));CHECK((original==NULL)==(fs_serverReferencedPakNames[i]==NULL));if(original)CHECK(!strcmp(original,fs_serverReferencedPakNames[i]));}CHECK(allocs[0]==allocs[1]&&frees[0]==frees[1]&&live[0]==live[1]&&live[0]==(unsigned)fs_numServerReferencedPaks);groups++;}
int main(int argc,char**argv){unsigned i;CHECK(argc==2);load_original(argv[1]);put32(image+0x10dfaa4,0);for(i=0;i<64;i++){put32(image+0x10d7960+i*4,0);put32(image+0x10d3940+i*4,0);}compare("","",0);compare("11 22 33","mod/a mod/b mod/c",0);compare("44","mod/new",0);compare("44","mod/new",0);compare("",NULL,0);compare("-1 2147483647 -2147483648 0","main/a main/b main/c main/d",0);compare("3 4","\"mod/with space\" MOD\\case",0);compare("","   ",0);compare(NULL,NULL,0);compare("1 2","mod/a mod/b",0);compare("9",NULL,ERR_DROP);compare("1 2","mod/a mod/b",0);compare("9","",ERR_DROP);compare("1 2","mod/a mod/b",0);compare("9","mod/a mod/b",ERR_DROP);compare("1 2","mod/a mod/b",0);compare("9 10","mod/a",ERR_DROP);compare("1 2","mod/a mod/b",0);compare("","mod/a",ERR_DROP);compare("","",0);CHECK(!live[0]&&!live[1]&&allocs[0]==frees[0]);printf("PASS referenced_owner_groups=%u allocations_per_backend=%u frees_per_backend=%u live=0 native_functions=2 candidate_mismatches=0 error_category=1\n",groups,allocs[0],frees[0]);return 0;}
