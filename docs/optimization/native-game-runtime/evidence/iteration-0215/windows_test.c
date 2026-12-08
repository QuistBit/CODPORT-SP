/* Native bytes are loaded only from the user's private original image. */
#include <windows.h>
#include <stdint.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <stdarg.h>
#include <setjmp.h>
#include <math.h>
#include <float.h>
#include <intrin.h>
#define DIRECTDRAW_VERSION 0x0700
#include <ddraw.h>
#define CHECK(x) ((x)?(void)0:(fprintf(stderr,"FAIL %d %s\n",__LINE__,#x),ExitProcess(3)))
static unsigned char *image,*native_cpu,*native_memory,*native_video,*native_register,*native_collect,*native_prompt,*native_change,*native_save,*native_mul;
static unsigned char *native_primary,*native_primary_enum,*native_secondary,*native_secondary_enum,*native_renderer,*native_gl;
static unsigned groups,gets,sets,dialogs,deletes,exits,globalex_calls,global_calls,enum_calls,primary_calls,secondary_calls,fallback_calls,sleep_calls,qpc_calls,feature_calls;
static unsigned cv[4][10];static char values[4][64],formatted[64],sequence[128];static unsigned seq;
static int reply,module_fail,proc_fail,status_result;static uint64_t phys,available_virtual;static unsigned primary_result,primary_enum,secondary_result,secondary_enum,fallback_result;
static LARGE_INTEGER timer[3],frequency;static unsigned __int64 tsc_lo,tsc_hi,tsc2_lo,tsc2_hi;static jmp_buf escaped;
static void mark(char c){CHECK(seq+1<sizeof(sequence));sequence[seq++]=c;sequence[seq]=0;}
static void put32(void*p,uintptr_t v){unsigned x=(unsigned)v;memcpy(p,&x,4);}
static unsigned get32(const void*p){unsigned x;memcpy(&x,p,4);return x;}
static void store64(unsigned va,uint64_t v){memcpy(image+va-0x400000,&v,8);}
static void current(double cpu,int mem,int vid){memcpy(image+0x4d7738,&cpu,8);put32(image+0x4d7740,(unsigned)mem);put32(image+0x4d7744,(unsigned)vid);}
static int index_of(const char*n){if(!strcmp(n,"sys_cpuMHz"))return 0;if(!strcmp(n,"sys_sysMB"))return 1;if(!strcmp(n,"sys_vidMB"))return 2;CHECK(!strcmp(n,"sys_configSum"));return 3;}
static unsigned*get_leaf(const char*n,const char*v,int flags){int i=index_of(n);CHECK(i<3&&!strcmp(v,"0")&&flags==65);gets++;mark('G');return cv[i];}
static void set_leaf(const char*n,const char*v,int force){int i=index_of(n);CHECK(force==1&&strlen(v)<64);CHECK(i==(int)(sets%4));strcpy(values[i],v);{float f=(float)strtod(v,NULL);memcpy(&cv[i][7],&f,4);}cv[i][8]=(unsigned)strtol(v,NULL,10);sets++;mark('S');}
__declspec(naked)static void native_set(void){__asm{push eax
 push dword ptr[esp+12]
 push dword ptr[esp+12]
 call set_leaf
 add esp,12
 ret}}
static const char*format_leaf(const char*f,...){va_list a;CHECK(!strcmp(f,"%lg")||!strcmp(f,"%i"));va_start(a,f);CHECK(vsnprintf(formatted,sizeof(formatted),f,a)>0);va_end(a);return formatted;}
static const char*localize_leaf(const char*s){CHECK(s);return s;}
static int WINAPI dialog_leaf(HWND w,LPCSTR body,LPCSTR title,UINT flags){CHECK(!w&&body&&title&&(flags==0x34||flags==0x44));dialogs++;mark('D');return reply;}
static BOOL WINAPI delete_leaf(LPCSTR path){CHECK(path==(LPCSTR)(image+0x4d7710));deletes++;mark('X');return TRUE;}
static void exit_leaf(int code){CHECK(code==0);exits++;mark('E');longjmp(escaped,1);}
static BOOL WINAPI memory_ex_leaf(void*p){CHECK(get32(p)==64);memset((char*)p+4,0,60);memcpy((char*)p+8,&phys,8);memcpy((char*)p+48,&available_virtual,8);globalex_calls++;return status_result;}
static void WINAPI memory_legacy_leaf(void*p){CHECK(get32(p)==32&&phys<=0xffffffffu&&available_virtual<=0xffffffffu);memset((char*)p+4,0,28);put32((char*)p+8,(unsigned)phys);put32((char*)p+28,(unsigned)available_virtual);global_calls++;}
static HMODULE WINAPI module_leaf(LPCSTR name){CHECK(!name||!strcmp(name,"kernel32.dll"));return module_fail?NULL:(HMODULE)(uintptr_t)0x4321;}
static FARPROC WINAPI proc_leaf(HMODULE h,LPCSTR name);
static void WINAPI sleep_leaf(DWORD ms){CHECK((sleep_calls==0&&ms==0)||(sleep_calls==1&&ms==250));sleep_calls++;Sleep(ms);if(ms)tsc2_lo=__rdtsc();}
static BOOL WINAPI frequency_leaf(LARGE_INTEGER*p){CHECK(QueryPerformanceFrequency(p)&&p->QuadPart>0);frequency=*p;return TRUE;}
static BOOL WINAPI counter_leaf(LARGE_INTEGER*p){CHECK(qpc_calls<3);if(qpc_calls==1)tsc_hi=__rdtsc();if(qpc_calls==2)tsc2_hi=__rdtsc();CHECK(QueryPerformanceCounter(p));timer[qpc_calls]=*p;if(qpc_calls==0)tsc_lo=__rdtsc();qpc_calls++;return TRUE;}
static unsigned primary_leaf(const char*name){CHECK(!strcmp(name,"NULL device"));primary_calls++;mark('P');return primary_result;}
static unsigned secondary_leaf(const char*name){CHECK(!strcmp(name,"NULL device"));secondary_calls++;mark('Q');return secondary_result;}
static unsigned fallback_leaf(void){fallback_calls++;mark('F');return fallback_result;}
static int feature_leaf(void){feature_calls++;mark('C');return 1;}
typedef struct{void**vtable;void*guid;int coop;} DD;
static void*dd_vtable[24];static DD recorded_dd;static unsigned releases,windows,destroy_windows,dcs,release_dcs,free_libraries,created_contexts,deleted_contexts,make_current_calls;
static int create_fail,query_fail,window_fail,coop_fail,dc_fail,library_fail,pixel_fail,context_fail;static const char*renderer_name;
static ULONG WINAPI release_leaf(DD*p){CHECK(p==&recorded_dd);releases++;return 0;}
static HRESULT WINAPI coop_leaf(DD*p,HWND win,DWORD flags){CHECK(p==&recorded_dd&&win==(HWND)1&&flags==17);p->coop=1;return coop_fail?-1:0;}
static HRESULT WINAPI available_leaf(DD*p,const DWORD*caps,DWORD*total,DWORD*available){CHECK(p==&recorded_dd&&caps[0]==0x4000&&!caps[1]&&!caps[2]&&!caps[3]&&total&&available);if(p->coop){secondary_calls++;if(!p->guid){*total=secondary_result;mark('Q');}else{*total=secondary_enum;mark('q');}}else{primary_calls++;if(!p->guid){*total=primary_result;mark('P');}else{*total=primary_enum;mark('p');}}*available=*total/2;return query_fail?-1:0;}
static HRESULT WINAPI create_dd_leaf(void*guid,void**out,const void*iid,void*outer){CHECK(out&&!memcmp(iid,image+0x1377f0,16)&&!outer);if(create_fail)return -1;recorded_dd.vtable=dd_vtable;recorded_dd.guid=guid;recorded_dd.coop=0;dd_vtable[2]=(void*)release_leaf;dd_vtable[20]=(void*)coop_leaf;dd_vtable[23]=(void*)available_leaf;*out=&recorded_dd;return 0;}
static HWND WINAPI window_leaf(DWORD ex,LPCSTR cls,LPCSTR title,DWORD style,int x,int y,int width,int height,HWND parent,HMENU menu,HINSTANCE instance,void*param){CHECK(!ex&&!strcmp(cls,"static")&&!strcmp(title,"dummy")&&!style&&!x&&!y&&width==1&&height==1&&!parent&&!menu&&instance==(HINSTANCE)0x4321&&!param);windows++;return window_fail?NULL:(HWND)1;}
static BOOL WINAPI destroy_window_leaf(HWND win){CHECK(win==(HWND)1);destroy_windows++;return TRUE;}
static HDC WINAPI dc_leaf(HWND win){CHECK(win==(HWND)1);dcs++;return dc_fail?NULL:(HDC)2;}
static BOOL WINAPI delete_dc_leaf(HDC dc){CHECK(dc==(HDC)2);release_dcs++;return TRUE;}
static HMODULE WINAPI load_library_leaf(LPCSTR name){CHECK(!strcmp(name,"opengl32.dll"));return library_fail?NULL:(HMODULE)3;}
static BOOL WINAPI free_library_leaf(HMODULE lib){CHECK(lib==(HMODULE)3);free_libraries++;return TRUE;}
static int WINAPI choose_leaf(HDC dc,const PIXELFORMATDESCRIPTOR*p){CHECK(dc==(HDC)2&&p->nSize==40&&p->nVersion==1&&p->dwFlags==0x25&&!p->iPixelType);return pixel_fail?0:7;}
static int WINAPI describe_leaf(HDC dc,int format,UINT size,PIXELFORMATDESCRIPTOR*p){CHECK(dc==(HDC)2&&format==7&&size==40&&p);return 1;}
static BOOL WINAPI set_pixel_leaf(HDC dc,int format,const PIXELFORMATDESCRIPTOR*p){CHECK(dc==(HDC)2&&format==7&&p);return TRUE;}
static HGLRC WINAPI create_context_leaf(HDC dc){CHECK(dc==(HDC)2);created_contexts++;return context_fail?NULL:(HGLRC)4;}
static BOOL WINAPI make_current_leaf(HDC dc,HGLRC rc){CHECK((dc==(HDC)2&&rc==(HGLRC)4)||(!dc&&!rc));make_current_calls++;return TRUE;}
static BOOL WINAPI delete_context_leaf(HGLRC rc){CHECK(rc==(HGLRC)4);deleted_contexts++;return TRUE;}
static const unsigned char* WINAPI gl_string_leaf(unsigned name){CHECK(name==0x1f01);fallback_calls++;mark('F');return(const unsigned char*)renderer_name;}
static FARPROC WINAPI proc_leaf(HMODULE h,LPCSTR name){if(h==(HMODULE)0x4321){CHECK(!strcmp(name,"GlobalMemoryStatusEx"));return proc_fail?NULL:(FARPROC)memory_ex_leaf;}CHECK(h==(HMODULE)3);if(!strcmp(name,"wglCreateContext"))return(FARPROC)create_context_leaf;if(!strcmp(name,"wglMakeCurrent"))return(FARPROC)make_current_leaf;if(!strcmp(name,"wglDeleteContext"))return(FARPROC)delete_context_leaf;CHECK(!strcmp(name,"glGetString"));return(FARPROC)gl_string_leaf;}
static int WINAPI enumerate_leaf(void*callback,void*context,unsigned flags){typedef int(WINAPI*Callback)(void*,char*,char*,void*,void*);unsigned*p=context;CHECK(!flags&&p&&*p==0);enum_calls++;CHECK((callback==native_primary_enum&&enum_calls==1)||(callback==native_secondary_enum&&enum_calls==2));CHECK(((Callback)callback)((void*)1,"recorded description","recorded driver",p,NULL)==1);return -1;}
static int compare_leaf(const char*a,const char*b,size_t n){return _strnicmp(a,b,n);}
static uintptr_t external(unsigned va){switch(va){case 0x4319f0:return(uintptr_t)get_leaf;case 0x431cf0:return(uintptr_t)native_set;case 0x440940:return(uintptr_t)format_leaf;case 0x44fc60:return(uintptr_t)primary_leaf;case 0x44fd10:return(uintptr_t)secondary_leaf;case 0x450180:return(uintptr_t)fallback_leaf;case 0x450380:return(uintptr_t)feature_leaf;case 0x451240:return(uintptr_t)localize_leaf;case 0x51a4bc:return(uintptr_t)enumerate_leaf;case 0x51d2b0:return(uintptr_t)exit_leaf;case 0x51a4c2:return(uintptr_t)create_dd_leaf;case 0x52abd8:return(uintptr_t)compare_leaf;default:CHECK(0);return 0;}}

static int WINAPI release_dc_candidate(HWND win,HDC dc){CHECK(win==(HWND)1&&dc==(HDC)2);release_dcs++;return 1;}
static HMODULE WINAPI load_candidate(LPCSTR name){if(!strcmp(name,"ddraw.dll"))return(HMODULE)5;return load_library_leaf(name);}
static BOOL WINAPI free_candidate(HMODULE lib){if(lib==(HMODULE)5)return TRUE;return free_library_leaf(lib);}
static HRESULT WINAPI enum_candidate(LPDDENUMCALLBACKEXA callback,void*context,DWORD flags){CHECK(callback&&context&&!flags);enum_calls++;CHECK(callback((GUID*)1,"description","driver",context,NULL));return -1;}
static FARPROC WINAPI proc_candidate(HMODULE lib,LPCSTR name){if(lib==(HMODULE)5){if(!strcmp(name,"DirectDrawCreateEx"))return(FARPROC)create_dd_leaf;CHECK(!strcmp(name,"DirectDrawEnumerateExA"));return(FARPROC)enum_candidate;}return proc_leaf(lib,name);}
#define Sleep sleep_leaf
#define QueryPerformanceFrequency frequency_leaf
#define QueryPerformanceCounter counter_leaf
#define GetModuleHandleA module_leaf
#define GetProcAddress proc_candidate
#define GlobalMemoryStatus memory_legacy_leaf
#define MessageBoxA dialog_leaf
#define CreateWindowExA window_leaf
#define DestroyWindow destroy_window_leaf
#define GetDC dc_leaf
#define ReleaseDC release_dc_candidate
#define LoadLibraryA load_candidate
#define FreeLibrary free_candidate
#define ChoosePixelFormat choose_leaf
#define DescribePixelFormat describe_leaf
#define SetPixelFormat set_pixel_leaf
/* GENERATED_ACTUAL_WINDOWS_PRODUCER */
#undef Sleep
#undef QueryPerformanceFrequency
#undef QueryPerformanceCounter
#undef GetModuleHandleA
#undef GetProcAddress
#undef GlobalMemoryStatus
#undef MessageBoxA
#undef CreateWindowExA
#undef DestroyWindow
#undef GetDC
#undef ReleaseDC
#undef LoadLibraryA
#undef FreeLibrary
#undef ChoosePixelFormat
#undef DescribePixelFormat
#undef SetPixelFormat
/* GENERATED_NATIVE_LOADER */
static void reset(void){gets=sets=dialogs=deletes=exits=globalex_calls=global_calls=enum_calls=primary_calls=secondary_calls=fallback_calls=sleep_calls=qpc_calls=feature_calls=seq=0;sequence[0]=0;memset(values,0,sizeof(values));memset(cv,0,sizeof(cv));reply=7;module_fail=proc_fail=0;status_result=1;phys=512ull<<20;available_virtual=256ull<<20;primary_result=primary_enum=secondary_result=secondary_enum=fallback_result=0;releases=windows=destroy_windows=dcs=release_dcs=free_libraries=created_contexts=deleted_contexts=make_current_calls=0;create_fail=query_fail=window_fail=coop_fail=dc_fail=library_fail=pixel_fail=context_fail=0;renderer_name="recorded unknown renderer";}
static void old(double cpu,int mem,int vid){float f=(float)cpu;memcpy(&cv[0][7],&f,4);cv[1][8]=(unsigned)mem;cv[2][8]=(unsigned)vid;}
static int memory_call(void){if(setjmp(escaped))return -1;return((int(*)(void))native_memory)();}
static unsigned rounded_video(unsigned bytes){unsigned m=(bytes-1u)/(1u<<20)+1u,p=1;if(!bytes)return 0;while(p<m)p*=2;return p-m>32?p/2:p;}
static void memory_tests(void){unsigned i,mode;const uint64_t totals[]={0,1,1ull<<20,(128ull<<20)-1,128ull<<20,(256ull<<20)+1,(256ull<<20)+(1ull<<18),1024ull<<20,1025ull<<20,0xffffffffull,4ull<<30,16ull<<30};
 for(mode=0;mode<3;mode++)for(i=0;i<sizeof(totals)/sizeof(totals[0]);i++){double mb;int want,result;if(mode&&totals[i]>0xffffffffu)continue;reset();module_fail=mode==1;proc_fail=mode==2;phys=totals[i];mb=(double)(float)((double)phys/(1u<<20));want=(int)ceil(mb);if(want>1024||(double)want*(1u<<20)<(double)phys)want=1024;result=memory_call();if(result!=want)fprintf(stderr,"memory mode%u index%u got%d want%d\n",mode,i,result,want);CHECK(result==want&&!dialogs&&!deletes&&!exits&&globalex_calls==(unsigned)(mode==0)&&global_calls==(unsigned)(mode!=0));groups++;}
 for(mode=0;mode<2;mode++)for(i=0;i<3;i++){reset();module_fail=mode!=0;available_virtual=(128ull<<20)-1;reply=i==0?6:i==1?7:0;CHECK(memory_call()==(i==0?512:-1)&&dialogs==1&&deletes==(unsigned)(i!=0)&&exits==(unsigned)(i!=0));groups++;}
 reset();status_result=0;CHECK(memory_call()==512&&globalex_calls==1&&!dialogs);groups++;
 reset();available_virtual=128ull<<20;CHECK(memory_call()==512&&!dialogs);groups++;
}
static void video_tests(void){const unsigned sizes[]={1,(1u<<20),(1u<<20)+1,32u<<20,33u<<20,64u<<20,65u<<20,95u<<20,96u<<20,97u<<20,128u<<20,129u<<20,0xffffffffu};unsigned i,route;
 for(route=0;route<4;route++)for(i=0;i<sizeof(sizes)/sizeof(sizes[0]);i++){unsigned got;reset();switch(route){case 0:primary_result=sizes[i];break;case 1:primary_enum=sizes[i];break;case 2:secondary_result=sizes[i];break;case 3:secondary_enum=sizes[i];break;default:fallback_result=sizes[i];break;}got=((unsigned(*)(void))native_video)();CHECK(got==rounded_video(sizes[i])&&!strcmp(sequence,route==0?"P":route==1?"Pp":route==2?"PpQ":route==3?"PpQq":"PpQqF"));groups++;}
 reset();CHECK(((int(*)(void))native_video)()==0&&!strcmp(sequence,"PpQqF")&&releases==4&&destroy_windows==3&&free_libraries==1&&release_dcs==1&&deleted_contexts==1&&make_current_calls==2);groups++;
}
static void video_provider_tests(void){unsigned i;for(i=0;i<8;i++){reset();switch(i){case 0:create_fail=1;break;case 1:query_fail=1;break;case 2:window_fail=1;break;case 3:coop_fail=1;break;case 4:dc_fail=1;break;case 5:library_fail=1;break;case 6:pixel_fail=1;break;default:context_fail=1;break;}CHECK(((unsigned(*)(void))native_video)()==0);CHECK(!windows||window_fail||destroy_windows==windows);CHECK(!created_contexts||context_fail||deleted_contexts==created_contexts);groups++;}
 reset();renderer_name=(const char*)(image+0x152668);CHECK(((unsigned(*)(void))native_video)()==(128u<<20)/(1u<<20)&&fallback_calls==1);groups++;
 reset();renderer_name=(const char*)(image+0x1528fc);CHECK(((unsigned(*)(void))native_video)()==64&&fallback_calls==1);groups++;
}
static void enumeration_tests(void){typedef int(WINAPI*Callback)(void*,char*,char*,void*,void*);unsigned bytes;reset();bytes=0;primary_enum=128u<<20;CHECK(((Callback)native_primary_enum)((void*)1,"description","driver",&bytes,(void*)1)==1&&!bytes&&!primary_calls&&!releases);groups++;
 reset();bytes=64u<<20;primary_enum=32u<<20;CHECK(((Callback)native_primary_enum)((void*)1,"description","driver",&bytes,NULL)==1&&bytes==(64u<<20)&&primary_calls==1&&releases==1);groups++;
 reset();bytes=64u<<20;primary_enum=128u<<20;CHECK(((Callback)native_primary_enum)((void*)1,"description","driver",&bytes,NULL)==1&&bytes==(128u<<20)&&primary_calls==1&&releases==1);groups++;
 reset();bytes=64u<<20;secondary_enum=128u<<20;CHECK(((Callback)native_secondary_enum)((void*)1,"description","driver",&bytes,(void*)1)==1&&bytes==(128u<<20)&&secondary_calls==1&&releases==1&&windows==1&&destroy_windows==1);groups++;
}
static void profile_tests(void){unsigned i;const struct{double cpu,oldcpu;int mem,oldmem,vid,oldvid,changed;}cases[]={{1000,1000,512,512,128,128,0},{1000,900,512,512,128,128,0},{1000,1100,512,512,128,128,0},{1000,899.9,512,512,128,128,1},{1000,1100.1,512,512,128,128,1},{1000,1000,512,480,128,128,0},{1000,1000,512,544,128,128,0},{1000,1000,512,479,128,128,1},{1000,1000,512,545,128,128,1},{1000,1000,512,512,128,112,0},{1000,1000,512,512,128,144,0},{1000,1000,512,512,128,111,1},{1000,1000,512,512,128,145,1},{0,0,512,512,0,0,0}};
 for(i=0;i<sizeof(cases)/sizeof(cases[0]);i++){const void*unused=&cases[i];unsigned reply_index;(void)unused;for(reply_index=0;reply_index<3;reply_index++){int got;reset();current(cases[i].cpu,cases[i].mem,cases[i].vid);old(cases[i].oldcpu,cases[i].oldmem,cases[i].oldvid);reply=reply_index==0?6:reply_index==1?7:2;got=((int(*)(void))native_change)();CHECK(got==(cases[i].changed&&reply==6)&&dialogs==(unsigned)cases[i].changed&&gets==(cases[i].changed?6u:3u)&&sets==(cases[i].changed?4u:0u));CHECK(!strcmp(sequence,cases[i].changed?"GGGGGGSSSSD":"GGG"));if(cases[i].changed){CHECK(strtod(values[0],NULL)==cases[i].cpu&&atoi(values[1])==cases[i].mem&&atoi(values[2])==cases[i].vid&&!strcmp(values[3],"0"));}groups++;}}
 reset();current(1234.56789,256,64);((void(*)(int))native_save)(239067564);CHECK(gets==3&&sets==4&&!strcmp(values[0],"1234.57")&&!strcmp(values[1],"256")&&!strcmp(values[2],"64")&&!strcmp(values[3],"239067564")&&!strcmp(sequence,"GGGSSSS"));groups++;
 reset();((void(*)(void))native_register)();CHECK(gets==3&&get32(image+0x4d784c)==(unsigned)(uintptr_t)cv[0]&&get32(image+0x4d7730)==(unsigned)(uintptr_t)cv[1]&&get32(image+0x4d7850)==(unsigned)(uintptr_t)cv[2]);groups++;
}
static void timing_and_collection_tests(void){double result,lower,upper;unsigned check;reset();primary_result=64u<<20;((void(*)(void))native_collect)();memcpy(&result,image+0x4d7738,8);CHECK(sleep_calls==2&&qpc_calls==3&&timer[1].QuadPart>=timer[0].QuadPart&&timer[2].QuadPart>timer[1].QuadPart&&tsc_hi>=tsc_lo&&tsc2_hi>=tsc2_lo&&tsc2_lo>tsc_hi);lower=(double)(tsc2_lo-tsc_hi)*(double)frequency.QuadPart*1e-6/(double)(timer[2].QuadPart-timer[1].QuadPart);upper=(double)(tsc2_hi-tsc_lo)*(double)frequency.QuadPart*1e-6/(double)(timer[2].QuadPart-timer[1].QuadPart);CHECK(result>=lower&&result<=upper&&isfinite(result));check=get32(image+0x4d7740);CHECK(check==512&&get32(image+0x4d7744)==64&&get32(image+0x1130280)==1&&globalex_calls==1&&primary_calls==1&&feature_calls==1&&!strcmp(sequence,"PC"));groups++;}

static void candidate_windows_tests(void){unsigned i,route;const unsigned sizes[]={1,(1u<<20)+1,32u<<20,33u<<20,64u<<20,65u<<20,96u<<20,97u<<20,0xffffffffu};
 for(route=0;route<4;route++)for(i=0;i<sizeof(sizes)/sizeof(sizes[0]);i++){reset();switch(route){case 0:primary_result=sizes[i];break;case 1:primary_enum=sizes[i];break;case 2:secondary_result=sizes[i];break;default:secondary_enum=sizes[i];break;}CHECK(C1W_Video()==(int)rounded_video(sizes[i])&&!strcmp(sequence,route==0?"P":route==1?"Pp":route==2?"PpQ":"PpQq"));groups++;}
 for(i=0;i<3;i++){int result;reset();module_fail=i==1;proc_fail=i==2;CHECK(C1W_Memory(&result)&&result==512&&globalex_calls==(unsigned)(i==0)&&global_calls==(unsigned)(i!=0));groups++;}
 reset();renderer_name=(const char*)(image+0x152668);CHECK(C1W_Video()==128&&release_dcs==1&&deleted_contexts==1&&destroy_windows==3);groups++;
 reset();available_virtual=(128ull<<20)-1;reply=7;{int result;CHECK(!C1W_Memory(&result)&&dialogs==1&&!deletes&&!exits);}groups++;
 reset();primary_result=64u<<20;CHECK(C1W_CaptureRecommendedHardware());{C1_RecommendedHardware h;double lower=(double)(tsc2_lo-tsc_hi)*(double)frequency.QuadPart*1e-6/(double)(timer[2].QuadPart-timer[1].QuadPart),upper=(double)(tsc2_hi-tsc_lo)*(double)frequency.QuadPart*1e-6/(double)(timer[2].QuadPart-timer[1].QuadPart);CHECK(Sys_C1RecommendedHardware(&h)&&h.cpuMHz>=lower&&h.cpuMHz<=upper&&h.systemMB==512&&h.videoMB==64);}groups++;
}
int main(int argc,char**argv){unsigned prior;CHECK(argc==2);_controlfp_s(&prior,_PC_53|_RC_NEAR,_MCW_PC|_MCW_RC);load_original(argv[1]);memory_tests();video_tests();video_provider_tests();enumeration_tests();profile_tests();timing_and_collection_tests();candidate_windows_tests();{unsigned ignored;_controlfp_s(&ignored,prior,_MCW_PC|_MCW_RC);}printf("PASS CONNECTED_WINDOWS groups=%u native_memory_profile_collector=1 video_fallback_policy=1 live_QPC_TSC_bracket=1 production_windows_provider=IMPLEMENTED actual_devices_and_Cvar_persistence=UNQUALIFIED\n",groups);return 0;}
