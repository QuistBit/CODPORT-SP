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
static void*allocations[30000];static unsigned allocation_count,live,temp_live,groups;
static void*owned_alloc(size_t n){void*p=calloc(1,n?n:1);CHECK(p&&allocation_count<30000);allocations[allocation_count++]=p;live++;return p;}
void Z_Free(void*p){unsigned i;CHECK(p);for(i=0;i<allocation_count;i++)if(allocations[i]==p){allocations[i]=NULL;free(p);live--;return;}CHECK(0);}
void*Z_Malloc(int n){CHECK(n>=0);return owned_alloc((size_t)n);}
char*CopyString(const char*s){char*p=owned_alloc(strlen(s)+1);strcpy(p,s);return p;}
void*Hunk_AllocateTempMemory(int n){temp_live++;return Z_Malloc(n);}
void Hunk_FreeTempMemory(void*p){CHECK(temp_live);temp_live--;Z_Free(p);}
void Hunk_ClearTempMemory(void){CHECK(!temp_live);}
void QDECL Com_Printf(const char*fmt,...){CHECK(fmt);CHECK(!strstr(fmt,"overflow"));}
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

static unsigned char *image,*native_insert,*native_eligible,*native_token,*native_sort,*native_pathcmp,*native_compare;
static void put32(void*p,uintptr_t v){memcpy(p,&v,4);}
static unsigned get32(const void*p){unsigned v;memcpy(&v,p,4);return v;}
/* GENERATED_NATIVE_LOADER */
static void insert_native(searchpath_t*n){__asm {
 mov edx,n
 call native_insert
 }}
static unsigned eligible_native(searchpath_t*n){unsigned result;__asm {
 mov ecx,n
 call native_eligible
 mov result,eax
 }return result;}
static char*token_native(const char*n){char*result;__asm {
 push ebx
 mov ebx,n
 call native_token
 pop ebx
 mov result,eax
 }return result;}
static void same_chain(void){searchpath_t*a=(void*)(uintptr_t)get32(image+0xff9e3c),*b=fs_searchpaths;unsigned count=0;while(a&&b){CHECK(a->pack==b->pack&&a->localized==b->localized&&a->language==b->language);a=a->next;b=b->next;CHECK(++count<16);}CHECK(!a&&!b);groups++;}
int main(int argc,char**argv){searchpath_t a[10],b[10];unsigned i,j;int cases[8][4]={{0,7,0,1},{1,0,0,0},{1,1,0,0},{1,1,1,0},{1,0,1,0},{1,13,13,0},{1,0,0,1},{1,-1,-1,0}};const char*tokens[]={"a","localized_english_pak0.pk3","          french_pak0.pk3","localized_ENGLISH-x","localized_unknown0.pk3","localized_9empty.pk3","localized_","localized_abcdefghijklmnopqrstuvwxyzabcdefghijklmnopqrstuvwxyzabcdefgh"};const char*names[]={"          english_pak0.pk3","          french_pak0.pk3","pak0.pk3","          ENGLISH_pak1.pk3","          british_pak0.pk3","sp_pak0.pk3"};CHECK(argc==2&&sizeof(searchpath_t)==20);Cbuf_Init();Cmd_Init();Cvar_Init();FS_InitLocalizedSearch();load_original(argv[1]);put32(image+0xff9e3c,0);put32(image+0xff9e4c,0);put32(image+0x10dba84,(uintptr_t)fs_ignoreLocalized);put32(image+0x10bd624,(uintptr_t)fs_language);memset(a,0,sizeof(a));memset(b,0,sizeof(b));for(i=0;i<10;i++){a[i].pack=b[i].pack=(pack_t*)(uintptr_t)(i+1);a[i].language=b[i].language=(int)i;a[i].localized=b[i].localized=(i==1||i==2||i==4||i==6||i==7||i==9);if(i==6){put32(image+0xff9e3c,0);fs_searchpaths=NULL;}insert_native(a+i);FS_InsertSearchPath(b+i);same_chain();}fs_searchpaths=NULL;for(i=0;i<8;i++){char text[32];a[0].localized=cases[i][0];a[0].language=cases[i][1];snprintf(text,sizeof(text),"%d",cases[i][2]);Cvar_Set("cl_language",text);snprintf(text,sizeof(text),"%d",cases[i][3]);Cvar_Set("fs_ignoreLozalized",text);CHECK((unsigned)FS_SearchPathEligible(a)==eligible_native(a));groups++;}for(i=0;i<sizeof(tokens)/sizeof(tokens[0]);i++){char text[64];FS_PakLanguageToken(tokens[i],text);CHECK(!strcmp(text,token_native(tokens[i])));groups++;}for(i=0;i<6;i++)for(j=0;j<6;j++){int native=((int(*)(const void*,const void*))native_sort)(names+i,names+j);CHECK(native==FS_LocalizedPakSort(names+i,names+j));groups++;}printf("PASS OWNERS groups=%u insertion=10 eligibility=8 tokens=8 sort_pairs=36 complete_native_functions=6 actual_production_helpers=1\n",groups);for(i=0;i<allocation_count;i++)if(allocations[i])free(allocations[i]);return 0;}
