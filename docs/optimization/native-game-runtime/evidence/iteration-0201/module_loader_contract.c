/* Authored loader-boundary observers. Original instructions are private inputs. */
#include <windows.h>
#include <assert.h>
#include <stdio.h>
#include <stdint.h>
#include <stdlib.h>
#include <string.h>
#include <stdarg.h>
#define QDECL __cdecl
#define MAX_QPATH 64
#define COD1_WINDOW_TITLE "Call of Duty"
#define ERR_FATAL 0
typedef int(__cdecl*entry_t)(int,...);
typedef void(__cdecl*binding_t)(entry_t);
typedef void*(__cdecl*loader_t)(const char*,entry_t*,entry_t);
static unsigned char *image,*original;static unsigned cookie=0x12345678;
static char attempts[3][300],order[16],base[]="base",cd[]="disc",game[]="mod";
static unsigned loads,resolves,binds,frees,order_at,which_success,missing_entry,missing_main;
static entry_t received;static entry_t*published;static entry_t sentinel=(entry_t)(uintptr_t)0x13572468;
static int __cdecl syscall_a(int cmd,...){return cmd+71;}
static int __cdecl syscall_b(int cmd,...){return cmd-29;}
static int __cdecl entry_leaf(int cmd,...){return cmd^0x55aa;}
static void record(char c){assert(order_at<sizeof(order)-1);order[order_at++]=c;order[order_at]=0;}
static void __cdecl binding_leaf(entry_t p){assert(*published==entry_leaf);received=p;binds++;record('B');}
static HMODULE WINAPI load_leaf(LPCSTR path){assert(loads<3);strcpy(attempts[loads],path);loads++;record('L');return loads==which_success?(HMODULE)(uintptr_t)0x24681357:NULL;}
static FARPROC WINAPI proc_leaf(HMODULE h,LPCSTR name){assert(h==(HMODULE)(uintptr_t)0x24681357);resolves++;record('R');if(!strcmp(name,"dllEntry"))return missing_entry?NULL:(FARPROC)binding_leaf;assert(!strcmp(name,"vmMain"));return missing_main?NULL:(FARPROC)entry_leaf;}
static BOOL WINAPI free_leaf(HMODULE h){assert(h==(HMODULE)(uintptr_t)0x24681357);frees++;record('F');return TRUE;}
static HMODULE(WINAPI*load_ptr)(LPCSTR)=load_leaf;
static FARPROC(WINAPI*proc_ptr)(HMODULE,LPCSTR)=proc_leaf;
static BOOL(WINAPI*free_ptr)(HMODULE)=free_leaf;
static char*__cdecl cvar_string(const char*n){if(!strcmp(n,"fs_basepath"))return base;if(!strcmp(n,"fs_cdpath"))return cd;assert(!strcmp(n,"fs_game"));return game;}
struct cv{const char*name;char*value;};static struct cv vars[3];
static void*__cdecl original_cvar(const char*n){unsigned i;for(i=0;i<3;i++)if(!strcmp(n,vars[i].name))return &vars[i];assert(0);return NULL;}
static void __cdecl format_leaf(char*out,unsigned size,const char*fmt,...){va_list v;va_start(v,fmt);assert(vsnprintf(out,size,fmt,v)>0);va_end(v);}
static char*__cdecl path_leaf(const char*b,const char*g,const char*f){static char out[300];assert(snprintf(out,sizeof(out),"%s/%s/%s",b,g,f)>0);return out;}
static void __cdecl original_format_body(char*out,unsigned size,const char*fmt,const char*name){format_leaf(out,size,fmt,name);}
__declspec(naked)static void original_format(void){__asm{mov eax,esp
 push dword ptr[eax+8]
 push dword ptr[eax+4]
 push esi
 push edi
 call original_format_body
 add esp,16
 ret}}
static void __cdecl original_path_body(const char*b,const char*g,const char*f,char*out,int flag){assert(!flag);strcpy(out,path_leaf(b,g,f));}
__declspec(naked)static void original_path(void){__asm{mov edx,esp
 push dword ptr[edx+16]
 push dword ptr[edx+12]
 push dword ptr[edx+8]
 push dword ptr[edx+4]
 push eax
 call original_path_body
 add esp,20
 ret}}
__declspec(naked)static void security_return(void){__asm{ret}}
static void put32(unsigned char*p,uintptr_t v){unsigned x=(unsigned)v;memcpy(p,&x,4);}
static void redirect(unsigned offset,uintptr_t target,unsigned expected){int32_t old;unsigned actual;assert(original[offset]==0xe8||original[offset]==0xe9);memcpy(&old,original+offset+1,4);actual=0x452190+offset+5+old;assert(actual==expected);put32(original+offset+1,target-(uintptr_t)(original+offset+5));}
static void load_original(const char*path){FILE*f=fopen(path,"rb");unsigned i,j;assert(f);image=malloc(21393408);assert(image&&fread(image,1,21393408,f)==21393408&&fgetc(f)==EOF&&!fclose(f));original=VirtualAlloc(NULL,0x149,MEM_COMMIT|MEM_RESERVE,PAGE_EXECUTE_READWRITE);assert(original);memcpy(original,image+0x52190,0x149);
 for(i=0;i+4<=0x149;i++){unsigned v;void*target=NULL;memcpy(&v,original+i,4);switch(v){case 0x563940:target=&cookie;break;case 0x533180:target=&load_ptr;break;case 0x53317c:target=&proc_ptr;break;case 0x533178:target=&free_ptr;break;}if(v>=0x5520cc&&v<0x5520ec)target=image+v-0x400000;if(v>=0x557d44&&v<0x557d80)target=image+v-0x400000;if(v==0x54ed00)target=image+v-0x400000;if(target)put32(original+i,(uintptr_t)target);}
 redirect(0x33,(uintptr_t)original_format,0x4408c0);for(j=0;j<3;j++)redirect((unsigned[]){0x57,0x70,0x89}[j],(uintptr_t)original_cvar,0x431920);redirect(0xac,(uintptr_t)original_path,0x421b10);redirect(0xd4,(uintptr_t)original_path,0x421b10);redirect(0x144,(uintptr_t)security_return,0x523cd9);assert(FlushInstructionCache(GetCurrentProcess(),original,0x149));vars[0]=(struct cv){"fs_basepath",base};vars[1]=(struct cv){"fs_cdpath",cd};vars[2]=(struct cv){"fs_game",game};}
/* Test the actual production body with explicit platform/Cvar/FS leaves. */
#undef LoadLibrary
#define LoadLibrary load_leaf
#define GetProcAddress proc_leaf
#define FreeLibrary free_leaf
#define Com_sprintf format_leaf
#define Cvar_VariableString cvar_string
#define FS_BuildOSPath path_leaf
#include "actual_port_loader.inc"
#undef LoadLibrary
#undef GetProcAddress
#undef FreeLibrary
static void reset(unsigned success,unsigned absent,entry_t*out){loads=resolves=binds=frees=order_at=0;memset(attempts,0,sizeof(attempts));memset(order,0,sizeof(order));which_success=success;missing_entry=absent&1;missing_main=absent&2;received=NULL;published=out;*out=sentinel;strcpy(cd,"disc");}
static unsigned groups;
static void loader_cases(void){unsigned native,role,success,absent;const char*names[]={"game","cgame","ui"};for(native=0;native<2;native++)for(role=0;role<3;role++)for(success=0;success<4;success++)for(absent=0;absent<4;absent++){entry_t out;HINSTANCE h;char first[64],second[300],third[300];loader_t fn=native?(loader_t)original:Sys_LoadDll;reset(success,absent,&out);h=fn(names[role],&out,role&1?syscall_b:syscall_a);sprintf(first,"%sx86.dll",names[role]);sprintf(second,"base/mod/%s",first);sprintf(third,"disc/mod/%s",first);assert(!strcmp(attempts[0],first));assert(loads==(success?success:3));if(loads>1)assert(!strcmp(attempts[1],second));if(loads>2)assert(!strcmp(attempts[2],third));if(!success){assert(!h&&out==sentinel&&!resolves&&!binds&&!frees&&!received&&!strcmp(order,"LLL"));}else{assert(resolves==2);assert(out==(missing_main?NULL:entry_leaf));if(absent){assert(!h&&!binds&&frees==1&&!received&&order[loads]=='R'&&order[loads+1]=='R'&&order[loads+2]=='F');}else{assert(h==(HINSTANCE)(uintptr_t)0x24681357&&binds==1&&!frees&&received==(role&1?syscall_b:syscall_a)&&order[loads+2]=='B');assert(out(0x1122)==(0x1122^0x55aa));}}groups++;}
 for(native=0;native<2;native++){entry_t out;loader_t fn=native?(loader_t)original:Sys_LoadDll;reset(3,0,&out);cd[0]=0;assert(!fn("game",&out,syscall_a)&&loads==2&&!resolves&&!binds);groups++;}}
#ifndef MODULE_LOADER_ONLY
static int selected,args_seen[6];
static void __cdecl zero_cg(void){selected=10;}
static void __cdecl zero_ui(void){selected=11;}
static int __cdecl four_game(int a,int b,int c,int d){selected=12;args_seen[0]=a;args_seen[1]=b;args_seen[2]=c;args_seen[3]=d;return 0;}
static void __cdecl six_cg_body(int a,int b,int c,int d,int e,int f){selected=13;args_seen[0]=a;args_seen[1]=b;args_seen[2]=c;args_seen[3]=d;args_seen[4]=e;args_seen[5]=f;}
__declspec(naked)static void six_cg(void){__asm{mov ecx,esp
 push dword ptr[ecx+16]
 push dword ptr[ecx+12]
 push edx
 push dword ptr[ecx+8]
 push dword ptr[ecx+4]
 push eax
 call six_cg_body
 add esp,24
 ret}}
static void __cdecl two_ui_body(int a,int b){selected=14;args_seen[0]=a;args_seen[1]=b;}
__declspec(naked)static void two_ui(void){__asm{push edi
 push ebx
 call two_ui_body
 add esp,8
 ret}}
static void jump_leaf(unsigned char*at,uintptr_t target){at[0]=0xe9;put32(at+1,(uintptr_t)target-(uintptr_t)(at+5));assert(FlushInstructionCache(GetCurrentProcess(),at,5));}
static void dispatch_entries(unsigned char*g,unsigned char*c,unsigned char*u){int a[]={0x10203,(int)0x80000000u,0x7fffffff,-1,0x55aa,-771};entry_t ge=(entry_t)(g+0x1cd70),ce=(entry_t)(c+0x18cd0),ue=(entry_t)(u+0x79a0);jump_leaf(g+0x1e110,(uintptr_t)four_game);jump_leaf(c+0x1af80,(uintptr_t)zero_cg);jump_leaf(c+0x26b10,(uintptr_t)six_cg);jump_leaf(u+0xc1e0,(uintptr_t)zero_ui);jump_leaf(u+0xc5f0,(uintptr_t)two_ui);selected=0;assert(ge(0,a[0],a[1],a[2],a[3])==0&&selected==12&&!memcmp(a,args_seen,4*sizeof(int)));groups++;selected=0;assert(ce(0,a[0],a[1])==0&&selected==10);groups++;selected=0;assert(ce(3,a[0],a[1],a[2],a[3],a[4],a[5])==0&&selected==13&&!memcmp(a,args_seen,sizeof(a)));groups++;selected=0;assert(ue(1,a[0])==0&&selected==11);groups++;selected=0;assert(ue(2)==0&&!selected);groups++;selected=0;assert(ue(3,a[0],a[1])==0&&selected==14&&args_seen[0]==a[0]&&args_seen[1]==a[1]);groups++;}
static unsigned char*map_pe(const char*path){FILE*f=fopen(path,"rb");unsigned char*raw,*m;long len=0;IMAGE_DOS_HEADER*dos;IMAGE_NT_HEADERS32*nt;IMAGE_SECTION_HEADER*s;unsigned i;assert(f);assert(!fseek(f,0,SEEK_END)&&(len=ftell(f))>0&&!fseek(f,0,SEEK_SET));raw=malloc(len);assert(raw&&fread(raw,1,len,f)==(size_t)len&&!fclose(f));dos=(void*)raw;assert(dos->e_magic==IMAGE_DOS_SIGNATURE);nt=(void*)(raw+dos->e_lfanew);assert(nt->OptionalHeader.Magic==IMAGE_NT_OPTIONAL_HDR32_MAGIC);m=VirtualAlloc((void*)(uintptr_t)nt->OptionalHeader.ImageBase,nt->OptionalHeader.SizeOfImage,MEM_COMMIT|MEM_RESERVE,PAGE_EXECUTE_READWRITE);assert(m==(void*)(uintptr_t)nt->OptionalHeader.ImageBase);memcpy(m,raw,nt->OptionalHeader.SizeOfHeaders);s=IMAGE_FIRST_SECTION(nt);for(i=0;i<nt->FileHeader.NumberOfSections;i++){assert(s[i].PointerToRawData+s[i].SizeOfRawData<=(unsigned)len);memcpy(m+s[i].VirtualAddress,raw+s[i].PointerToRawData,s[i].SizeOfRawData);}assert(FlushInstructionCache(GetCurrentProcess(),m,nt->OptionalHeader.SizeOfImage));free(raw);return m;}
static void actual_entries(const char*gamepath,const char*cgpath,const char*uipath,const char*portui){unsigned char*g=map_pe(gamepath),*c=map_pe(cgpath),*u=map_pe(uipath);binding_t setters[]={ (binding_t)(g+0x42730),(binding_t)(c+0x22540),(binding_t)(u+0x17e80)};entry_t*slots[]={(entry_t*)(g+0xa4834),(entry_t*)(c+0x657e8),(entry_t*)(u+0x34030)};unsigned i;HMODULE h;entry_t query;for(i=0;i<3;i++){setters[i](syscall_a);assert(*slots[i]==syscall_a);setters[i](syscall_b);assert(*slots[i]==syscall_b);groups++;}assert(((entry_t)(u+0x79a0))(0)==6);h=LoadLibraryA(portui);assert(h);query=(entry_t)GetProcAddress(h,"vmMain");assert(query&&query(0)==4);assert(FreeLibrary(h));groups++;dispatch_entries(g,c,u);assert(VirtualFree(g,0,MEM_RELEASE)&&VirtualFree(c,0,MEM_RELEASE)&&VirtualFree(u,0,MEM_RELEASE));}
#endif
int main(int argc,char**argv){int api_original=-1,api_port=-1;unsigned setters=0;assert(argc==6&&sizeof(void*)==4);load_original(argv[1]);loader_cases();
#ifndef MODULE_LOADER_ONLY
 actual_entries(argv[2],argv[3],argv[4],argv[5]);api_original=6;api_port=4;setters=3;assert(groups==108);
#else
 assert(groups==98);
#endif
 assert(VirtualFree(original,0,MEM_RELEASE));free(image);printf("PASS MODULE_LOADER groups=%u loader_cases=98 original_setters=%u actual_original_UI_API=%d actual_port_UI_API=%d game_initializations=0 actual_original_device_calls=0\n",groups,setters,api_original,api_port);return 0;}
