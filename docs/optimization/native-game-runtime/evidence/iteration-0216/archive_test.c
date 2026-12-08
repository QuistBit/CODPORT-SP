#include <windows.h>
#include <stdint.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <stdarg.h>
#include <ctype.h>
#include "game/q_shared.h"
#include "qcommon/qcommon.h"
#define CHECK(x) ((x)?(void)0:(fprintf(stderr,"FAIL %d %s\n",__LINE__,#x),ExitProcess(3)))
extern cvar_t *Cvar_Set2(const char*,const char*,qboolean);
extern void Cvar_Set_f(void);
extern cvar_t *cvar_vars,*cvar_cheats;extern int cvar_numIndexes;
static unsigned char *image,*native_hash,*native_find,*native_get,*native_set,*native_copy,*native_compare,*native_write,*native_gate,*native_file;
static FILE*out_file;static const char*output_name;static const char*cfg_path;static unsigned groups,differences,opens,closes,reads,frees;static qboolean com_fullyInitialized;
cvar_t *com_cl_running,*com_sv_running;
static void*allocations[16000];static unsigned allocation_count;
static void*owned_alloc(size_t size){void*p=calloc(1,size?size:1);CHECK(p&&allocation_count<16000);allocations[allocation_count++]=p;return p;}
void Z_Free(void*p){unsigned i;CHECK(p);for(i=0;i<allocation_count;i++)if(allocations[i]==p){allocations[i]=NULL;free(p);return;}CHECK(0);}
void*Z_Malloc(int size){CHECK(size>=0);return owned_alloc((size_t)size);}
char*CopyString(const char*s){size_t n=strlen(s)+1;char*p=owned_alloc(n);memcpy(p,s,n);return p;}
void QDECL Com_Printf(const char*fmt,...){CHECK(fmt);}
void QDECL Com_DPrintf(const char*fmt,...){CHECK(fmt);}
void QDECL Com_Error(int code,const char*fmt,...){(void)code;CHECK(fmt);fprintf(stderr,"unexpected engine error\n");ExitProcess(4);}
int Com_Filter(char*f,char*n,int c){(void)f;(void)n;(void)c;CHECK(0);return 0;}
qboolean CL_GameCommand(void){CHECK(0);return qfalse;}
qboolean SV_GameCommand(void){CHECK(0);return qfalse;}
qboolean UI_GameCommand(void){CHECK(0);return qfalse;}
void CL_ForwardCommandToServer(const char*s){(void)s;CHECK(0);}
int FS_ReadFile(const char*name,void**out){FILE*f;long n;CHECK(!strcmp(name,"configure.cfg"));f=fopen(cfg_path,"rb");CHECK(f&&!fseek(f,0,SEEK_END));n=ftell(f);CHECK(n>=0&&!fseek(f,0,SEEK_SET));*out=owned_alloc((size_t)n+1);CHECK(fread(*out,1,(size_t)n,f)==(size_t)n&&!fclose(f));reads++;return(int)n;}
void FS_FreeFile(void*p){Z_Free(p);frees++;}
fileHandle_t FS_FOpenFileWrite(const char*name){CHECK(!strcmp(name,"config.cfg")&&!out_file);out_file=fopen(output_name,"wb");CHECK(out_file);opens++;return 1;}
void QDECL FS_Printf(fileHandle_t f,const char*fmt,...){va_list a;CHECK(f==1&&out_file&&fmt);va_start(a,fmt);CHECK(vfprintf(out_file,fmt,a)>=0);va_end(a);}
void FS_FCloseFile(fileHandle_t f){CHECK(f==1&&out_file&&!fclose(out_file));out_file=NULL;closes++;}
void Key_WriteBindings(fileHandle_t f){CHECK(f==1&&out_file);}
#define C1_USER_CONFIG_NAME "config.cfg"
/* GENERATED_ACTUAL_WRITERS */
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
static uintptr_t external(unsigned address){switch(address){case 0x40cd70:return(uintptr_t)Key_WriteBindings;case 0x4220e0:return(uintptr_t)FS_FCloseFile;case 0x422180:return(uintptr_t)native_open;case 0x423190:return(uintptr_t)FS_Printf;case 0x42a480:return(uintptr_t)malloc_leaf;case 0x42b1d0:return(uintptr_t)clear_leaf;case 0x42e180:return(uintptr_t)diagnostic;case 0x42e300:return(uintptr_t)Com_Printf;case 0x42e370:return(uintptr_t)debug_leaf;case 0x42e660:return(uintptr_t)Com_Error;case 0x4408c0:return(uintptr_t)native_format;case 0x440940:return(uintptr_t)va;case 0x451990:return(uintptr_t)out_of_memory;case 0x51a945:return(uintptr_t)atoi;case 0x51b3dd:return(uintptr_t)tolower;case 0x51b60e:return(uintptr_t)atof;case 0x51b768:return(uintptr_t)Z_Free;case 0x51bba7:return(uintptr_t)malloc_leaf;case 0x51c7b0:return(uintptr_t)strchr;case 0x523cd9:return(uintptr_t)cookie_leaf;case 0x52ab6f:return(uintptr_t)_stricmp;default:CHECK(0);return 0;}}
/* GENERATED_NATIVE_LOADER */
static void compare_var(cvar_t*n,cvar_t*c,int expect_difference){unsigned mask=0;CHECK(n&&c);if(strcmp(n->string,c->string))mask|=1;if((!n->latchedString)!=(!c->latchedString)||(n->latchedString&&strcmp(n->latchedString,c->latchedString)))mask|=2;if(n->modificationCount!=c->modificationCount)mask|=4;if(n->flags!=c->flags)mask|=8;if(n->integer!=c->integer||n->value!=c->value)mask|=16;if(mask){differences++;if(!expect_difference)fprintf(stderr,"CVAR_DIFF mask=%u\n",mask);}if(!expect_difference)CHECK(!mask);groups++;}
static void latch_tests(int control){unsigned i;for(i=0;i<4;i++){char name[32];cvar_t*n,*c;snprintf(name,sizeof(name),"owned_latch_%u",i);n=get_native(name,"0",CVAR_ARCHIVE|CVAR_LATCH);c=Cvar_Get(name,"0",CVAR_ARCHIVE|CVAR_LATCH);set_native(name,"1",0);Cvar_Set2(name,"1",qfalse);if(i==0){set_native(name,"0",1);Cvar_Set2(name,"0",qtrue);}if(i==1){set_native(name,"0",0);Cvar_Set2(name,"0",qfalse);}if(i==2){set_native(name,"2",1);Cvar_Set2(name,"2",qtrue);}if(i==3){n=get_native(name,"0",CVAR_ARCHIVE|CVAR_LATCH);c=Cvar_Get(name,"0",CVAR_ARCHIVE|CVAR_LATCH);}compare_var(n,c,control);}
 {cvar_t*n=get_native("protected_latch","0",CVAR_LATCH|CVAR_CHEAT),*c=Cvar_Get("protected_latch","0",CVAR_LATCH|CVAR_CHEAT);set_native("protected_latch","1",0);Cvar_Set2("protected_latch","1",qfalse);compare_var(n,c,control);}}
#define Cvar_Set2 set_native
#define Cvar_Set_f native_command_set
/* GENERATED_ACTUAL_SET_COMMAND */
#undef Cvar_Set2
#undef Cvar_Set_f
static void execute_cfg(int native){Cmd_RemoveCommand("set");Cmd_AddCommand("set",native?native_command_set:Cvar_Set_f);Cbuf_AddText("exec configure.cfg\n");Cbuf_Execute();}
static void cfg_tests(void){unsigned i,count=0;execute_cfg(1);execute_cfg(0);for(i=0;i<(unsigned)cvar_numIndexes;i++){extern cvar_t cvar_indexes[];cvar_t*c=&cvar_indexes[i];if(c->flags&CVAR_USER_CREATED){cvar_t*n=((cvar_t*(*)(const char*))native_find)(c->name);CHECK(n&&!strcmp(n->string,c->string)&&n->flags==c->flags);count++;}}CHECK(count>=280&&reads==2&&frees==2);groups++;
 /* Both engines clear only ARCHIVE after recommendation; do not move this clear. */
 cvar_modifiedFlags=0x81;put32(image+0x10e55e8,0x81);cvar_modifiedFlags&=~CVAR_ARCHIVE;put32(image+0x10e55e8,get32(image+0x10e55e8)&~1u);CHECK(cvar_modifiedFlags==0x80&&get32(image+0x10e55e8)==0x80);groups++;
 /* A real renderer registration promotes the original CFG-created owner. */
 com_fullyInitialized=qtrue;put32(image+0x10e43e4,1);output_name="no-write.private.cfg";((void(*)(void))native_gate)();Com_WriteConfiguration();CHECK(!opens&&!closes);groups++;
 {cvar_t*n=((cvar_t*(*)(const char*))native_find)("r_picmip"),*c=Cvar_Get("r_picmip","",0);CHECK(n&&(n->flags&CVAR_USER_CREATED)&&(c->flags&CVAR_USER_CREATED));cvar_modifiedFlags=0;put32(image+0x10e55e8,0);get_native("r_picmip","1",CVAR_ARCHIVE|CVAR_LATCH);Cvar_Get("r_picmip","1",CVAR_ARCHIVE|CVAR_LATCH);CHECK((cvar_modifiedFlags&1)&&get32(image+0x10e55e8)&1);compare_var(n,c,0);}
 com_fullyInitialized=qfalse;put32(image+0x10e43e4,0);((void(*)(void))native_gate)();Com_WriteConfiguration();CHECK(!opens&&!closes&&(cvar_modifiedFlags&1)&&get32(image+0x10e55e8)&1);groups++;
 output_name="native-config.private.cfg";put32(image+0x10e43e4,1);((void(*)(void))native_gate)();CHECK(opens==1&&closes==1&&!(get32(image+0x10e55e8)&1));output_name="port-config.private.cfg";com_fullyInitialized=qtrue;Com_WriteConfiguration();CHECK(opens==2&&closes==2&&!(cvar_modifiedFlags&1));((void(*)(void))native_gate)();Com_WriteConfiguration();CHECK(opens==2&&closes==2);groups++;
 printf("RESOURCE_CFG vars=%u actual_command_buffer=1 archive_writer_files=2\n",count);
}
int main(int argc,char**argv){unsigned i;int control;CHECK(argc==4&&sizeof(cvar_t)==44);cfg_path=argv[2];control=atoi(argv[3]);load_original(argv[1]);memset(image+0x4a0d10,0,1024);memset(image+0x10e5600,0,1024*44);put32(image+0x10e55e0,0);put32(image+0x10f0600,0);put32(image+0x10e55e8,0);put32(image+0x10e55e4,(uintptr_t)get_native("sv_cheats","0",CVAR_ROM|CVAR_SYSTEMINFO));Cbuf_Init();Cmd_Init();Cvar_Init();latch_tests(control);cfg_tests();if(control)CHECK(differences==5);else CHECK(!differences);for(i=0;i<allocation_count;i++)if(allocations[i])free(allocations[i]);printf("PASS CVAR_ARCHIVE groups=%u control_differences=%u actual_Cvar_and_command_objects=1 full_VFS_and_startup=UNQUALIFIED\n",groups,differences);return 0;}
