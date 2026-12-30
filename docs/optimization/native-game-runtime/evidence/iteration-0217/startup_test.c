#include <windows.h>
#include <stdint.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <stdarg.h>
#include <ctype.h>
#include <float.h>
#include "game/q_shared.h"
#include "qcommon/qcommon.h"
#include "client/client.h"
#define CHECK(x) ((x)?(void)0:(fprintf(stderr,"FAIL %d %s\n",__LINE__,#x),ExitProcess(3)))
extern cvar_t *Cvar_Set2(const char*,const char*,qboolean);
extern void Cvar_Set_f(void);
extern cvar_t *cvar_vars,*cvar_cheats;extern int cvar_numIndexes;
static unsigned char *image,*native_hash,*native_find,*native_get,*native_set,*native_copy,*native_compare,*native_write,*native_gate,*native_file;
static const char*resource_dir,*mode;static int backend;static unsigned cfg_execs,csv_reads,dialogs,bad_bindings;static char legacy_path[4096];
static FILE*out_file;static const char*output_name;static const char*cfg_path;static unsigned groups,differences,opens,closes,reads,frees;static qboolean com_fullyInitialized;
cvar_t *com_cl_running,*com_sv_running,*cl_language;
void CL_InitKeyCommands(void);
char *Key_GetBinding(int keynum);
static unsigned char *native_begin,*native_end,*native_csv,*native_lexer,*native_probe,*native_recommend,*native_sum,*native_profilecheck,*native_profileprompt,*native_profilechange,*native_profilesave,*native_startup;
static void put32(void*p,uintptr_t v);
static unsigned get32(const void*p);
static void*allocations[16000];static unsigned allocation_count;
static void*owned_alloc(size_t size){void*p=calloc(1,size?size:1);CHECK(p&&allocation_count<16000);allocations[allocation_count++]=p;return p;}
void Z_Free(void*p){unsigned i;CHECK(p);for(i=0;i<allocation_count;i++)if(allocations[i]==p){allocations[i]=NULL;free(p);return;}CHECK(0);}
void*Z_Malloc(int size){CHECK(size>=0);return owned_alloc((size_t)size);}
char*CopyString(const char*s){size_t n=strlen(s)+1;char*p=owned_alloc(n);memcpy(p,s,n);return p;}
void QDECL Com_Printf(const char*fmt,...){CHECK(fmt);if(strstr(fmt,"valid key"))bad_bindings++;CHECK(!strstr(fmt,"overflow"));}
void QDECL Com_DPrintf(const char*fmt,...){CHECK(fmt);}
void QDECL Com_Error(int code,const char*fmt,...){(void)code;CHECK(fmt);fprintf(stderr,"unexpected engine error\n");ExitProcess(4);}
int Com_Filter(char*f,char*n,int c){(void)f;(void)n;(void)c;CHECK(0);return 0;}
qboolean CL_GameCommand(void){CHECK(0);return qfalse;}
qboolean SV_GameCommand(void){CHECK(0);return qfalse;}
qboolean UI_GameCommand(void){CHECK(0);return qfalse;}
void CL_ForwardCommandToServer(const char*s){(void)s;CHECK(0);}
int FS_ReadFile(const char*name,void**out){FILE*f;char path[4096];long n;const char*resource=NULL;if(!strcmp(name,"config.cfg"))snprintf(path,sizeof(path),"%s",output_name);else if(!strcmp(name,"wolfconfig.cfg"))snprintf(path,sizeof(path),"%s",legacy_path);else{if(!strcmp(name,"default.cfg"))resource="localized_english_pak0.pk3-default.cfg.private";else if(!strcmp(name,"configure.cfg")){resource="configure.cfg.private";cfg_execs++;}else if(!strcmp(name,"configure.csv")){resource="configure.csv.private";csv_reads++;}else if(!strcmp(name,"safemode.cfg"))resource="pak0.pk3-safemode.cfg.private";else if(!strcmp(name,"language.cfg")||!strcmp(name,"autoexec.cfg")){if(out)*out=NULL;return -1;}else CHECK(0);snprintf(path,sizeof(path),"%s/%s",resource_dir,resource);}f=fopen(path,"rb");if(!f){if(out)*out=NULL;return -1;}CHECK(!fseek(f,0,SEEK_END));n=ftell(f);CHECK(n>=0&&!fseek(f,0,SEEK_SET));if(!out){CHECK(!fclose(f));return(int)n;}*out=owned_alloc((size_t)n+1);CHECK(fread(*out,1,(size_t)n,f)==(size_t)n&&!fclose(f));reads++;if(image)put32(image+0x10dba8c,get32(image+0x10dba8c)+1);return(int)n;}
void FS_FreeFile(void*p){Z_Free(p);frees++;if(image){unsigned n=get32(image+0x10dba8c);CHECK(n);put32(image+0x10dba8c,n-1);}}
fileHandle_t FS_FOpenFileWrite(const char*name){CHECK(!strcmp(name,"config.cfg")&&!out_file);out_file=fopen(output_name,"wb");CHECK(out_file);opens++;return 1;}
void QDECL FS_Printf(fileHandle_t f,const char*fmt,...){va_list a;CHECK(f==1&&out_file&&fmt);va_start(a,fmt);CHECK(vfprintf(out_file,fmt,a)>=0);va_end(a);}
void FS_FCloseFile(fileHandle_t f){CHECK(f==1&&out_file&&!fclose(out_file));out_file=NULL;closes++;}

#define C1_USER_CONFIG_NAME "config.cfg"
/* GENERATED_ACTUAL_BINDINGS */
/* GENERATED_ACTUAL_WRITERS */
/* GENERATED_ACTUAL_STARTUP */
/* GENERATED_PRIVATE_HEADER */
static C1_RecommendedHardware hardware={1000,256,64};
int Sys_C1RecommendedHardware(C1_RecommendedHardware*out){*out=hardware;return 1;}
int Sys_C1RecommendedPrompt(int changed){(void)changed;dialogs++;return 0;}
/* GENERATED_ACTUAL_RECOMMENDATION */
static void put32(void*p,uintptr_t v){unsigned x=(unsigned)v;memcpy(p,&x,4);}
static unsigned get32(const void*p){unsigned x;memcpy(&x,p,4);return x;}
static void diagnostic(int channel,const char*text){CHECK(channel==4&&text);}
static void debug_leaf(const char*fmt,...){CHECK(fmt);}
static void out_of_memory(void){CHECK(0);}
static void*malloc_leaf(unsigned n){return owned_alloc(n);}
static void*clear_leaf(void*p,int value,unsigned n){CHECK(!value);return memset(p,value,n);}
static void format_write(char*out,int size,const char*fmt,const char*a,const char*b){CHECK(size>0);CHECK(_snprintf(out,(size_t)size,fmt,a,b)>=0);}
static void __fastcall cookie_leaf(unsigned cookie){CHECK(cookie==get32(image+0x163940));}
__declspec(naked)static void native_format(void){__asm{push dword ptr[esp+12]
 push dword ptr[esp+12]
 push dword ptr[esp+12]
 push esi
 push edi
 call format_write
 add esp,20
 ret}}
__declspec(naked)static void native_open(void){__asm{push eax
 call FS_FOpenFileWrite
 add esp,4
 ret}}
__declspec(naked)static cvar_t*set_native(const char*n,const char*v,int force){__asm{mov eax,dword ptr[esp+12]
 push dword ptr[esp+8]
 push dword ptr[esp+8]
 call dword ptr[native_set]
 add esp,8
 ret}}
static cvar_t*get_native(const char*n,const char*v,int flags){return((cvar_t*(*)(const char*,const char*,int))native_get)(n,v,flags);}
static void generic_forbidden(void){CHECK(0);}
static const char*localize_leaf(const char*s){return s;}
static int WINAPI dialog_leaf(HWND w,LPCSTR text,LPCSTR title,UINT flags){CHECK(!w&&text&&title&&flags==0x44);dialogs++;return IDNO;}
__declspec(naked)static void native_add(void){__asm{push eax
 call Cbuf_AddText
 add esp,4
 ret}}
static void override_native(void*match);
static uintptr_t external(unsigned address){switch(address){case 0x4209d0:return(uintptr_t)native_add;case 0x420ea0:return(uintptr_t)Cbuf_Execute;case 0x423430:return(uintptr_t)FS_ReadFile;case 0x4236d0:return(uintptr_t)FS_FreeFile;case 0x42eb30:return(uintptr_t)override_native;case 0x43f6a0:return(uintptr_t)generic_forbidden;case 0x451240:return(uintptr_t)localize_leaf;case 0x51aa00:return(uintptr_t)strncpy;case 0x40cd70:return(uintptr_t)Key_WriteBindings;case 0x4220e0:return(uintptr_t)FS_FCloseFile;case 0x422180:return(uintptr_t)native_open;case 0x423190:return(uintptr_t)FS_Printf;case 0x42a480:return(uintptr_t)malloc_leaf;case 0x42b1d0:return(uintptr_t)clear_leaf;case 0x42e180:return(uintptr_t)diagnostic;case 0x42e300:return(uintptr_t)Com_Printf;case 0x42e370:return(uintptr_t)debug_leaf;case 0x42e660:return(uintptr_t)Com_Error;case 0x4408c0:return(uintptr_t)native_format;case 0x440940:return(uintptr_t)va;case 0x451990:return(uintptr_t)out_of_memory;case 0x51a945:return(uintptr_t)atoi;case 0x51b3dd:return(uintptr_t)tolower;case 0x51b60e:return(uintptr_t)atof;case 0x51b768:return(uintptr_t)Z_Free;case 0x51bba7:return(uintptr_t)malloc_leaf;case 0x51c7b0:return(uintptr_t)strchr;case 0x523cd9:return(uintptr_t)cookie_leaf;case 0x52ab6f:return(uintptr_t)_stricmp;default:CHECK(0);return 0;}}
/* GENERATED_NATIVE_LOADER */
static void native_forced(const char*n,const char*v);
static cvar_t*find_native(const char*n){return((cvar_t*(*)(const char*))native_find)(n);}
/* GENERATED_NATIVE_COMMANDS */
/* GENERATED_NATIVE_OVERRIDES */
static void call_startup(void);
/* GENERATED_QUEUE_BLOCKS */

static void override_native(void*match){CHECK(!match);NativeStartupVariable(NULL);}
static void native_forced(const char*n,const char*v){set_native(n,v,1);}
__declspec(naked)static void call_startup(void){__asm{push ebx
 xor ebx,ebx
 call dword ptr[native_startup]
 pop ebx
 ret}}
int main(int argc,char**argv){unsigned i,bindings=0;char line[128];CHECK(argc==6&&sizeof(cvar_t)==44);resource_dir=argv[2];output_name=argv[3];backend=atoi(argv[4]);mode=argv[5];snprintf(legacy_path,sizeof(legacy_path),"legacy-%s",output_name);load_original(argv[1]);memset(image+0x4a0d10,0,1024);memset(image+0x10e5600,0,1024*44);put32(image+0x10e55e0,0);put32(image+0x10f0600,0);put32(image+0x10e55e8,0);put32(image+0x10e43e4,0);put32(image+0x10dba8c,0);put32(image+0xff9e38,0);put32(image+0x4c0590,0);put32(image+0x16d078,(uintptr_t)(image+0x168ab8));memset(image+0x168ab8,0,0x45c*16);memcpy(image+0x4d7738,&hardware.cpuMHz,8);put32(image+0x4d7740,(unsigned)hardware.systemMB);put32(image+0x4d7744,(unsigned)hardware.videoMB);put32(image+0x1332d4,(uintptr_t)dialog_leaf);put32(image+0x10e55e4,(uintptr_t)get_native("sv_cheats","0",CVAR_ROM|CVAR_SYSTEMINFO));Cbuf_Init();Cmd_Init();Cvar_Init();CL_InitKeyCommands();cl_language=Cvar_Get("cl_language","0",0);if(backend){Cmd_RemoveCommand("set");Cmd_AddCommand("set",NativeSetCommand);Cmd_RemoveCommand("seta");Cmd_AddCommand("seta",NativeSetACommand);}strcpy(line,!strcmp(mode,"override")?"set r_picmip 3":"");Com_ParseCommandLine(line);if(backend)NativeStartupVariable(NULL);else Com_StartupVariable(NULL);if(backend)NativeQueue();else PortQueue();CHECK(!bad_bindings&&!get32(image+0x4c0590)&&!get32(image+0x10dba8c));if(backend){cvar_t*cv=((cvar_t*(*)(const char*))native_find)("com_recommendedSet");CHECK(cv&&cv->integer==1);}else CHECK(Cvar_VariableIntegerValue("com_recommendedSet")==1);cvar_modifiedFlags&=~CVAR_ARCHIVE;put32(image+0x10e55e8,get32(image+0x10e55e8)&~1u);if(backend)get_native("r_picmip","1",CVAR_ARCHIVE|CVAR_LATCH);else Cvar_Get("r_picmip","1",CVAR_ARCHIVE|CVAR_LATCH);for(i=0;i<256;i++){const char*b=Key_GetBinding((int)i);if(b&&*b)bindings++;}CHECK(bindings==29);if(backend){put32(image+0x10e43e4,1);((void(*)(void))native_gate)();}else{com_fullyInitialized=qtrue;Com_WriteConfiguration();}CHECK(opens==1&&closes==1);if(!strcmp(mode,"first"))CHECK(cfg_execs==1&&!dialogs);if(!strcmp(mode,"second")||!strcmp(mode,"third")||!strcmp(mode,"override"))CHECK(!cfg_execs&&!dialogs);if(!strcmp(mode,"legacy"))CHECK(!cfg_execs&&dialogs==1);printf("PASS STARTUP mode=%s backend=%d bindings=%u configure_execs=%u csv_reads=%u dialogs=%u writes=%u original_resources_and_actual_Cvar_Cbuf_keys=1 full_VFS_and_OS=UNQUALIFIED\n",mode,backend,bindings,cfg_execs,csv_reads,dialogs,opens);for(i=0;i<allocation_count;i++)if(allocations[i])free(allocations[i]);return 0;}
