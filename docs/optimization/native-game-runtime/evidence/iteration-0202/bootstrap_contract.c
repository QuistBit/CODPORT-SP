/* Authored bootstrap/copy/config-string observers; original bytes stay private. */
#include <windows.h>
#include <assert.h>
#include <stdint.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <stdarg.h>
#include <setjmp.h>
#include "q_shared.h"
#include "tr_types.h"
#include "ui_public.h"
typedef enum{VMI_NATIVE,VMI_BYTECODE,VMI_COMPILED}vmInterpret_t;typedef struct{int unused;}vm_t;
static vm_t vm_storage,*uivm;static int cl_connectedToPureServer;
static struct{int state,uiStarted;}cls;
static struct{gameState_t gameState;}cgs;
static jmp_buf bailout;static unsigned observed_query,observed_init,observed_error,observed_create,observed_menu;
static int supplied_api,failed_create,init_boolean;static char events[16];static unsigned event_at;
static unsigned char *image,*ui_code,*getter_code,*ui_copy_code,*cg_copy_code;
static uint16_t ids[8];static unsigned char pool_a[524300],pool_b[524300],*pool=pool_a,gl_source[160];
static unsigned packet[3],frame[3],groups;
static void mark(char c){assert(event_at<15);events[event_at++]=c;events[event_at]=0;}
static int CL_UISystemCalls(int*a){(void)a;assert(0);return 0;}
static float Cvar_VariableValue(const char*n){assert(!strcmp(n,"vm_ui"));return 0;}
static vm_t*VM_Create(const char*n,int(*calls)(int*),vmInterpret_t mode){assert(!strcmp(n,"ui")&&calls==CL_UISystemCalls&&!mode);observed_create++;mark('C');return failed_create?NULL:&vm_storage;}
static int VM_Call(vm_t*v,int command,...){assert(v==&vm_storage);if(command==UI_GETAPIVERSION){observed_query++;mark('Q');return supplied_api;}assert(command==UI_INIT);observed_init++;mark('I');{va_list a;va_start(a,command);init_boolean=va_arg(a,int);va_end(a);}return 0;}
__declspec(noreturn)void Com_Error(int code,const char*fmt,...){assert(code==ERR_FATAL&&fmt);observed_error++;mark('E');longjmp(bailout,1);}
__declspec(noreturn)static void CG_Error(const char*fmt,...){assert(fmt);observed_error++;longjmp(bailout,1);}
#include "actual_port_ui_init.inc"
#include "actual_port_configstring.inc"
static void original_menu(const char*text,int option){assert(!strcmp(text,"menu")&&!option);observed_menu++;mark('M');}
static void*original_registry_body(const char*name,uintptr_t calls){assert(!strcmp(name,"ui")&&calls==0x410b00);observed_create++;mark('C');return failed_create?NULL:&vm_storage;}
__declspec(naked)static void original_registry(void){__asm{mov eax,esp
 push dword ptr[eax+4]
 push ebx
 call original_registry_body
 add esp,8
 ret}}
static int original_call_body(void*v,int cmd){assert(v==&vm_storage);if(cmd==0){observed_query++;mark('Q');return supplied_api;}assert(cmd==1);observed_init++;mark('I');return 0;}
__declspec(naked)static void original_call(void){__asm{mov edx,esp
 push dword ptr[edx+4]
 push eax
 call original_call_body
 add esp,8
 ret}}
static void put32(unsigned char*p,uintptr_t v){unsigned x=(unsigned)v;memcpy(p,&x,4);}
static void relative(unsigned char*c,unsigned base,unsigned off,uintptr_t target,unsigned expected){int32_t old;assert(c[off]==0xe8);memcpy(&old,c+off+1,4);assert(base+off+5+old==expected);put32(c+off+1,target-(uintptr_t)(c+off+5));}
static unsigned char*code(const unsigned char*raw,unsigned off,unsigned count){unsigned char*p=VirtualAlloc(NULL,count+1,MEM_COMMIT|MEM_RESERVE,PAGE_EXECUTE_READWRITE);assert(p);memcpy(p,raw+off,count);return p;}
static void original_load(const char*path){FILE*f=fopen(path,"rb");unsigned i,j;assert(f);image=malloc(21393408);assert(image&&fread(image,1,21393408,f)==21393408&&fgetc(f)==EOF&&!fclose(f));ui_code=code(image,0x114d0,0x6b);getter_code=code(image,0x1a30,0x1e);ui_copy_code=code(image,0x10f63,0xf);cg_copy_code=code(image,0x2a33,0x12);ui_copy_code[0xf]=cg_copy_code[0x12]=0xc3;
 for(i=0;i+4<=0x6b;i++){unsigned v;void*target=NULL;memcpy(&v,ui_code+i,4);if(v==0x14bd648)target=&uivm;else if(v==0x557858||(v>=0x55928c&&v<=0x5592d0))target=image+v-0x400000;if(target)put32(ui_code+i,(uintptr_t)target);}
 relative(ui_code,0x4114d0,8,(uintptr_t)original_menu,0x42c9f0);relative(ui_code,0x4114d0,0x17,(uintptr_t)original_registry,0x44f0e0);for(j=0;j<2;j++)relative(ui_code,0x4114d0,(unsigned[]){0x2f,0x55}[j],(uintptr_t)Com_Error,0x42e660);for(j=0;j<2;j++)relative(ui_code,0x4114d0,(unsigned[]){0x3e,0x64}[j],(uintptr_t)original_call,0x44f270);
 for(i=0;i+4<=0x1e;i++){unsigned v;memcpy(&v,getter_code+i,4);if(v==0x142e268)put32(getter_code+i,(uintptr_t)ids);else if(v==0x8d8bf8)put32(getter_code+i,(uintptr_t)&pool);}
 for(j=0;j<2;j++){unsigned char*p=j?cg_copy_code:ui_copy_code;unsigned n=j?0x12:0xf;for(i=0;i+4<=n;i++){unsigned v;memcpy(&v,p+i,4);if(v==0x14393a8)put32(p+i,(uintptr_t)gl_source);}}
 assert(FlushInstructionCache(GetCurrentProcess(),ui_code,0x6b)&&FlushInstructionCache(GetCurrentProcess(),getter_code,0x1e)&&FlushInstructionCache(GetCurrentProcess(),ui_copy_code,0x10)&&FlushInstructionCache(GetCurrentProcess(),cg_copy_code,0x13));}
__declspec(naked)static char*original_string(unsigned index){__asm{mov eax,dword ptr[esp+4]
 jmp dword ptr[getter_code]}}
__declspec(naked)static void original_ui_copy(void*out){__asm{mov eax,dword ptr[esp+4]
 mov dword ptr[packet+4],eax
 push ebp
 push esi
 push edi
 mov ebp,offset packet
 call dword ptr[ui_copy_code]
 pop edi
 pop esi
 pop ebp
 ret}}
__declspec(naked)static void original_cg_copy(void*out){__asm{mov eax,dword ptr[esp+4]
 mov dword ptr[packet+4],eax
 mov dword ptr[frame+8],offset packet
 push ebp
 push esi
 push edi
 mov ebp,offset frame
 call dword ptr[cg_copy_code]
 pop edi
 pop esi
 pop ebp
 ret}}
static void reset(int api,int fail){supplied_api=api;failed_create=fail;observed_query=observed_init=observed_error=observed_create=observed_menu=event_at=0;events[0]=0;uivm=NULL;cls.uiStarted=1;init_boolean=-1;}
static void bootstrap(void){unsigned native,i,s;int apis[]={4,5,6,7};for(native=0;native<2;native++)for(s=0;s<3;s++)for(i=0;i<5;i++){int api=i<4?apis[i]:0;reset(api,i==4);cls.state=s==0?CA_DISCONNECTED:s==1?CA_AUTHORIZING:CA_ACTIVE;if(!setjmp(bailout)){if(native)((void(__cdecl*)(void))ui_code)();else CL_InitUI();}assert(observed_create==1&&observed_menu==native);if(i==4){assert(observed_error==1&&!observed_query&&!observed_init);}else if(api==(native?6:4)){assert(!observed_error&&observed_query==1&&observed_init==1&&!strcmp(events,native?"MCQI":"CQI"));if(!native)assert(init_boolean==(s==1));}else assert(observed_error==1&&observed_query==1&&!observed_init);groups++;}}
static void providers(void){unsigned i,j;unsigned char out[176];uint16_t refs[]={0,1,255,256,32768,65535};for(j=0;j<2;j++){pool=j?pool_b:pool_a;for(i=0;i<6;i++){ids[2]=refs[i];assert(original_string(2)==(refs[i]?(char*)pool+(unsigned)refs[i]*8+4:NULL));groups++;}}for(j=0;j<2;j++){for(i=0;i<160;i++)gl_source[i]=(unsigned char)(i*19+j);memset(out,0xa5,sizeof(out));original_ui_copy(out+8);assert(!memcmp(out+8,gl_source,160));for(i=0;i<8;i++)assert(out[i]==0xa5&&out[168+i]==0xa5);groups++;memset(out,0xa5,sizeof(out));original_cg_copy(out+8);assert(!memcmp(out+8,gl_source,160));for(i=0;i<8;i++)assert(out[i]==0xa5&&out[168+i]==0xa5);groups++;}memset(&cgs,0,sizeof(cgs));assert(CG_ConfigString(2)==cgs.gameState.stringData&&!CG_ConfigString(2)[0]);strcpy(cgs.gameState.stringData+42,"authored");cgs.gameState.stringOffsets[2]=42;assert(CG_ConfigString(2)==cgs.gameState.stringData+42&&!strcmp(CG_ConfigString(2),"authored"));groups++;for(i=0;i<2;i++){observed_error=0;if(!setjmp(bailout)){CG_ConfigString(i?MAX_CONFIGSTRINGS:-1);assert(0);}assert(observed_error==1);groups++;}}
int main(int argc,char**argv){assert(argc==2&&sizeof(void*)==4);original_load(argv[1]);bootstrap();providers();assert(groups==49);assert(VirtualFree(ui_code,0,MEM_RELEASE)&&VirtualFree(getter_code,0,MEM_RELEASE)&&VirtualFree(ui_copy_code,0,MEM_RELEASE)&&VirtualFree(cg_copy_code,0,MEM_RELEASE));free(image);printf("PASS BOOTSTRAP groups=%u original_UI_API=6 port_UI_API=%d original_GL_copy=160 port_glconfig=%u port_width_offset=%u port_height_offset=%u original_config_id_bits=16 stride=8 data_offset=4 full_game_initializations=0\n",groups,UI_API_VERSION,(unsigned)sizeof(glconfig_t),(unsigned)offsetof(glconfig_t,vidWidth),(unsigned)offsetof(glconfig_t,vidHeight));return 0;}
