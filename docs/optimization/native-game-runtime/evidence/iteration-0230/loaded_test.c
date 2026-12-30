#include "game/q_shared.h"
#include "qcommon/qcommon.h"
#include <windows.h>
#include <stdint.h>
#include <stdio.h>
#include <stdlib.h>
#define CHECK(x) do{if(!(x)){fprintf(stderr,"FAIL %u %s\n",__LINE__,#x);exit(2);}}while(0)
/* GENERATED_LIMIT */
static int fs_numServerPaks,fs_serverPaks[MAX_SEARCH_PATHS];static char*fs_serverPakNames[MAX_SEARCH_PATHS];
static unsigned char*image;static void*native_clear,*native_loaded,*native_probe;static unsigned backend,allocs[2],frees[2],live[2],groups,retirements,diagnostics;static char trace[4096];
typedef struct{void*p;unsigned owner;}Allocation;static Allocation ledger[4096];static unsigned allocation_count;
static uint32_t get32(void*p){uint32_t x;memcpy(&x,p,4);return x;}
static void put32(void*p,uintptr_t x){uint32_t n=(uint32_t)x;memcpy(p,&n,4);}
static void*owned_alloc(size_t n){void*p=malloc(n?n:1);CHECK(p&&allocation_count<4096);ledger[allocation_count].p=p;ledger[allocation_count++].owner=backend;allocs[backend]++;live[backend]++;memset(p,0xcd,n);return p;}
void*Z_Malloc(int n){void*p;CHECK(n>=0);p=owned_alloc((size_t)n);memset(p,0,(size_t)n);return p;}
void Z_Free(void*p){unsigned i;CHECK(p);for(i=0;i<allocation_count;i++)if(ledger[i].p==p){CHECK(ledger[i].owner==backend);ledger[i].p=NULL;free(p);frees[backend]++;CHECK(live[backend]);live[backend]--;return;}CHECK(0);}
char*CopyString(const char*s){char*p=Z_Malloc((int)strlen(s)+1);strcpy(p,s);return p;}
void QDECL Com_Printf(const char*fmt,...){CHECK(fmt);}
void QDECL Com_DPrintf(const char*fmt,...){CHECK(fmt);diagnostics++;}
void QDECL Com_Error(int code,const char*fmt,...){(void)code;(void)fmt;CHECK(0);}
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
static void retirement_boundary(int flags){CHECK(flags==8&&backend==1);retirements++;}
static void allocation_failure(void){CHECK(0);}
static uintptr_t external(unsigned a){switch(a){case 0x421260:return(uintptr_t)tokenize_call;case 0x51b768:return(uintptr_t)Z_Free;case 0x51a945:return(uintptr_t)atoi;case 0x51bba7:return(uintptr_t)owned_alloc;case 0x42b1d0:return(uintptr_t)memset;case 0x42b0a0:return(uintptr_t)memcpy;case 0x451990:return(uintptr_t)allocation_failure;case 0x42e660:return(uintptr_t)Com_Error;case 0x4458a0:return(uintptr_t)retirement_boundary;case 0x42e370:return(uintptr_t)Com_DPrintf;default:CHECK(0);return 0;}}
/* GENERATED_NATIVE_LOADER */
static void clear(void){backend=1;((void(__cdecl*)(void))native_clear)();CHECK(!get32(image+0x10d7944)&&!live[1]);}
static void seed(unsigned n,const int*s,const char*const*names){unsigned i;clear();put32(image+0x10d7944,n);for(i=0;i<n;i++){put32(image+0x10dbaa0+4*i,(uint32_t)s[i]);put32(image+0x10cf820+4*i,(uintptr_t)CopyString(names[i]));}}
static void run(const char*label,const char*s,const char*n,unsigned expected_count,unsigned expected_retire,int first_sum,const char*first_name,int keep_pointer){unsigned before=retirements,oldcount=get32(image+0x10d7944);uint32_t oldp=get32(image+0x10cf820);backend=1;((void(__cdecl*)(const char*,const char*))native_loaded)(s,n);if(get32(image+0x10d7944)!=expected_count||retirements-before!=expected_retire||live[1]!=expected_count)fprintf(stderr,"case=%s count=%u expected=%u retire=%u expected=%u live=%u\n",label,get32(image+0x10d7944),expected_count,retirements-before,expected_retire,live[1]);CHECK(get32(image+0x10d7944)==expected_count&&retirements-before==expected_retire&&live[1]==expected_count);if(expected_count){CHECK((int)get32(image+0x10dbaa0)==first_sum);CHECK(!strcmp((char*)(uintptr_t)get32(image+0x10cf820),first_name));if(keep_pointer)CHECK(get32(image+0x10cf820)==oldp);}snprintf(trace+strlen(trace),sizeof(trace)-strlen(trace),"%s:%u>%u:r%u;",label,oldcount,expected_count,expected_retire);groups++;}
int main(int argc,char**argv){unsigned i;int sums[]={10,20};const char*names[]={"main/a","main/b"};CHECK(argc==2);load_original(argv[1]);put32(image+0x10d7944,0);for(i=0;i<64;i++){put32(image+0x10cf820+4*i,0);put32(image+0x10dbaa0+4*i,0);}run("cold-admission","10 20","main/a main/b",0,0,0,"",0);run("empty","","",0,0,0,"",0);seed(1,sums,names);run("same","10","main/a",1,0,10,"main/a",1);run("case-only","10","MAIN/A",1,0,10,"main/a",1);run("grow-ignored","10 20","main/a main/b",1,0,10,"main/a",1);run("empty-ignored","","",1,0,10,"main/a",1);run("changed-checksum","11","main/a",1,1,11,"main/a",0);run("changed-name","11","main/other",1,1,11,"main/other",0);run("slash-distinct","11","main\\other",1,1,11,"main\\other",0);seed(2,sums,names);run("same-two","10 20","main/a main/b",2,0,10,"main/a",1);run("shrink-ignored","10","main/a",2,0,10,"main/a",1);run("reorder-reused","20 10","main/b main/a",2,0,10,"main/a",1);seed(2,sums,names);run("duplicate-incoming","10 10","main/a main/a",2,0,10,"main/a",1);clear();backend=0;FS_PureServerSetLoadedPaks("10 20","main/a main/b");CHECK(fs_numServerPaks==2&&live[0]==2&&get32(image+0x10d7944)==0);for(i=0;i<2;i++){Z_Free(fs_serverPakNames[i]);fs_serverPakNames[i]=NULL;}fs_numServerPaks=0;CHECK(!live[0]&&!live[1]);printf("TRACE %s\nPASS native_loaded_groups=%u retirements=%u stack_probe=ORIGINAL_61B cold_transplant=REJECTED current_port_guard_count=2 native_count=0 live=0\n",trace,groups,retirements);return 0;}
