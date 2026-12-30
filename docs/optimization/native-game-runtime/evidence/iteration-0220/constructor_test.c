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

static unsigned char *image,*native_ctor,*native_wrapper,*native_compare;
static void put32(void*p,uintptr_t v){memcpy(p,&v,4);}
static unsigned get32(const void*p){unsigned v;memcpy(&v,p,4);return v;}
static struct{char path[256],game[64];}paks[2][64];static unsigned pak_count[2];
static void record_paks(const char*path,const char*game){unsigned n=pak_count[backend]++;CHECK(n<64);Q_strncpyz(paks[backend][n].path,path,256);Q_strncpyz(paks[backend][n].game,game,64);}
static void*malloc_leaf(unsigned n){return owned_alloc(n);}
static void*clear_leaf(void*p,int v,unsigned n){CHECK(!v);return memset(p,v,n);}
static void __fastcall cookie_leaf(unsigned c){CHECK(c==get32(image+0x163940));}
static void forbidden(void){CHECK(0);}
static void format_write(char*out,int size,const char*fmt,const char*a,const char*b){CHECK(size>0&&_snprintf(out,(size_t)size,fmt,a,b)>=0);}
__declspec(naked)static void native_format(void){__asm{push dword ptr[esp+12]
 push dword ptr[esp+12]
 push dword ptr[esp+12]
 push esi
 push edi
 call format_write
 add esp,20
 ret}}
static void build_write(const char*base,const char*game,const char*qpath,char*out,int flag){CHECK(!flag);Q_strncpyz(out,FS_BuildOSPath(base,game,qpath),256);}
__declspec(naked)static void native_build(void){__asm{push dword ptr[esp+16]
 push dword ptr[esp+16]
 push dword ptr[esp+16]
 push dword ptr[esp+16]
 push eax
 call build_write
 add esp,20
 ret}}
static uintptr_t external(unsigned a){switch(a){case 0x421b10:return(uintptr_t)native_build;case 0x4408c0:return(uintptr_t)native_format;case 0x51aa00:return(uintptr_t)strncpy;case 0x44f7b0:return(uintptr_t)FS_LocalizedDirectoryHasContents;case 0x4248f0:return(uintptr_t)record_paks;case 0x51bba7:return(uintptr_t)malloc_leaf;case 0x42b1d0:return(uintptr_t)clear_leaf;case 0x42e300:return(uintptr_t)Com_Printf;case 0x523cd9:return(uintptr_t)cookie_leaf;case 0x451910:case 0x451240:case 0x51d2b0:return(uintptr_t)forbidden;default:CHECK(0);return 0;}}
/* GENERATED_NATIVE_LOADER */
/* GENERATED_TEST_CONSTRUCTORS */
static void call_ctor(const char*path,const char*game,int localized,int language){__asm{push language
 push localized
 push path
 mov ecx,game
 call native_ctor
 add esp,12}}
static void call_wrapper(const char*path,const char*game){__asm{push ebx
 push edi
 mov ebx,path
 mov edi,game
 call native_wrapper
 pop edi
 pop ebx}}
static void compare_state(void){searchpath_t*a=(void*)(uintptr_t)get32(image+0xff9e3c),*b=fs_searchpaths;unsigned count=0,i;while(a&&b){CHECK(!a->pack&&!b->pack&&a->dir&&b->dir&&a->localized==b->localized&&a->language==b->language&&!strcmp(a->dir->path,b->dir->path)&&!strcmp(a->dir->gamedir,b->dir->gamedir));a=a->next;b=b->next;CHECK(++count<32);}CHECK(!a&&!b&&!strcmp((char*)image+0x10d3840,fs_gamedir));CHECK(pak_count[0]==pak_count[1]&&diagnostics[0]==diagnostics[1]);for(i=0;i<pak_count[0];i++)CHECK(!strcmp(paks[0][i].path,paks[1][i].path)&&!strcmp(paks[0][i].game,paks[1][i].game));groups++;}
int main(int argc,char**argv){unsigned i,n,c;DWORD handles0,handles1;char path[512],longgame[71];const char*names[]={"main","main","main","main","main","main_french","main","main","MAIN"};int local[]={0,1,1,1,1,0,1,1,0},lang[]={0,1,1,2,7,0,99,-1,0};CHECK(argc==3&&sizeof(searchpath_t)==20&&sizeof(directory_t)==512);Cbuf_Init();Cmd_Init();Cvar_Init();FS_InitLocalizedSearch();load_original(argv[1]);put32(image+0xff9e3c,0);put32(image+0x1332d4,(uintptr_t)forbidden);strcpy((char*)image+0x10d3840,"seed");strcpy(fs_gamedir,"seed");memset(longgame,'x',70);longgame[70]=0;for(i=0;i<10;i++){const char*game=i<9?names[i]:longgame;int loc=i<9?local[i]:0,l=i<9?lang[i]:0;backend=1;n=live;call_ctor(argv[2],game,loc,l);n=live-n;backend=0;c=live;TestDirectoryOwner(argv[2],game,(qboolean)loc,l);c=live-c;CHECK(n==c);compare_state();}put32(image+0xff9e3c,0);fs_searchpaths=NULL;strcpy((char*)image+0x10d3840,"seed");strcpy(fs_gamedir,"seed");memset(pak_count,0,sizeof(pak_count));memset(diagnostics,0,sizeof(diagnostics));backend=1;call_wrapper(argv[2],"main");backend=0;TestAddGameDirectory(argv[2],"main");compare_state();CHECK(pak_count[0]==5&&!strcmp(fs_gamedir,"main"));snprintf(path,sizeof(path),"%s/main_german",argv[2]);CHECK(!FS_LocalizedDirectoryHasContents(path));snprintf(path,sizeof(path),"%s/main_polish",argv[2]);CHECK(!FS_LocalizedDirectoryHasContents(path));snprintf(path,sizeof(path),"%s/main_italian",argv[2]);CHECK(FS_LocalizedDirectoryHasContents(path));snprintf(path,sizeof(path),"%s/main_spanish",argv[2]);CHECK(FS_LocalizedDirectoryHasContents(path));CHECK(GetProcessHandleCount(GetCurrentProcess(),&handles0));for(i=0;i<64;i++)CHECK(FS_LocalizedDirectoryHasContents(path));CHECK(GetProcessHandleCount(GetCurrentProcess(),&handles1)&&handles0==handles1);for(i=0;i<allocation_count;i++)if(allocations[i])free(allocations[i]);printf("PASS CONSTRUCTOR groups=%u wrapper_pak_calls=5 empty_CVS_child_and_regular_CVS=1 enumeration_handle_delta=0 original_constructor_and_wrapper=1 full_bootstrap=UNQUALIFIED\n",groups);return 0;}
