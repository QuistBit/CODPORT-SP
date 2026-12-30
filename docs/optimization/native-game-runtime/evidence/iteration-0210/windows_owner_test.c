/* Original instructions are private local input. No OS marker/dialog calls. */
#include <windows.h>
#include <stdint.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <setjmp.h>
#define CHECK(x) ((x)?(void)0:(fprintf(stderr,"FAIL %d %s\n",__LINE__,#x),ExitProcess(3)))
static unsigned char *image,*owner,*basename_code,*clean;
static unsigned groups,opens,closes,reads,writes,dialogs,probes,deletes,exits;
static int old_exists,read_ok,read_bytes,other_alive,reply,create_ok,write_ok,write_bytes;
static DWORD old_pid=42,current_pid=42;static char path[260]="C:\\Games\\Call of Duty\\CoDSP.exe",marker[260];
static char order[128];static unsigned at;static jmp_buf escaped;
static void mark(char c){CHECK(at+1<sizeof(order));order[at++]=c;order[at]=0;}
static DWORD WINAPI pid_leaf(void){mark('P');return current_pid;}
static HANDLE WINAPI open_leaf(LPCSTR name,DWORD access,DWORD share,LPSECURITY_ATTRIBUTES sa,DWORD creation,DWORD flags,HANDLE template_file){CHECK(!strcmp(name,marker)&&!share&&!sa&&flags==FILE_ATTRIBUTE_HIDDEN&&!template_file);opens++;if(access==GENERIC_READ){CHECK(creation==OPEN_EXISTING);mark('O');return old_exists?(HANDLE)1:INVALID_HANDLE_VALUE;}CHECK(access==GENERIC_WRITE&&creation==CREATE_ALWAYS);mark('C');return create_ok?(HANDLE)2:INVALID_HANDLE_VALUE;}
static BOOL WINAPI close_leaf(HANDLE f){CHECK(f==(HANDLE)1||f==(HANDLE)2);closes++;mark('X');return TRUE;}
static BOOL WINAPI read_leaf(HANDLE f,LPVOID p,DWORD n,LPDWORD done,LPOVERLAPPED ov){CHECK(f==(HANDLE)1&&n==4&&!ov);memcpy(p,&old_pid,4);*done=(DWORD)read_bytes;reads++;mark('R');return read_ok;}
static BOOL WINAPI write_leaf(HANDLE f,LPCVOID p,DWORD n,LPDWORD done,LPOVERLAPPED ov){CHECK(f==(HANDLE)2&&n==4&&!ov&&*(const DWORD*)p==current_pid);*done=(DWORD)write_bytes;writes++;mark('W');return write_ok;}
static int WINAPI dialog_leaf(HWND window,LPCSTR body,LPCSTR title,UINT flags){CHECK(!window&&body&&title);dialogs++;if(flags==0x33){CHECK(!strcmp(body,"WIN_IMPROPER_QUIT_BODY")&&!strcmp(title,"WIN_IMPROPER_QUIT_TITLE"));mark('D');return reply;}CHECK(flags==0x10&&!strcmp(body,"WIN_DISK_FULL_BODY")&&!strcmp(title,"WIN_DISK_FULL_TITLE"));mark('F');return 1;}
static int __fastcall probe_leaf(DWORD p){CHECK(p==old_pid&&p!=current_pid);probes++;mark('A');return other_alive;}
static const char*localize_leaf(const char*s){return s;}
static void exit_leaf(int code){CHECK(code==-1);exits++;mark('E');longjmp(escaped,1);}
static DWORD WINAPI module_name_leaf(HMODULE h,LPSTR dest,DWORD n){CHECK(!h&&n==260);strcpy(dest,path);return(DWORD)strlen(path);}
static int format_leaf(char*out,const char*fmt,const char*name){CHECK(!strcmp(fmt,"__%s"));return sprintf(out,"__%s",name);}
static void __fastcall cookie_leaf(unsigned cookie){unsigned expected;memcpy(&expected,image+0x163940,4);CHECK(cookie==expected);}
static BOOL WINAPI delete_leaf(LPCSTR name){CHECK(!strcmp(name,marker));deletes++;mark('U');return TRUE;}
static void put32(void*p,uintptr_t v){unsigned x=(unsigned)v;memcpy(p,&x,4);}
static void relative(unsigned char*p,unsigned base,unsigned off,unsigned target,uintptr_t dest){int32_t old;CHECK(p[off]==0xe8||p[off]==0xe9);memcpy(&old,p+off+1,4);CHECK(base+off+5+old==target);put32(p+off+1,(uintptr_t)dest-(uintptr_t)(p+off+5));}
static unsigned rebase(unsigned char*p,unsigned n,unsigned target){unsigned i,v,count=0;for(i=0;i+4<=n;i++){memcpy(&v,p+i,4);if(v==target){put32(p+i,(uintptr_t)(image+target-0x400000));count++;i+=3;}}return count;}
static unsigned char*code(unsigned va,unsigned n){unsigned char*p=VirtualAlloc(NULL,n+1,MEM_COMMIT|MEM_RESERVE,PAGE_EXECUTE_READWRITE);CHECK(p);memcpy(p,image+va-0x400000,n);p[n]=0xc3;return p;}
static void snapshot(const char*name,const unsigned char*p,unsigned n){FILE*f=fopen(name,"wb");CHECK(f&&fwrite(p,1,n,f)==n&&!fclose(f));}
static void load(const char*file){FILE*f=fopen(file,"rb");unsigned i;unsigned refs[]={0x5331f8,0x533198,0x5331f4,0x5332d4,0x5331c8,0x5331b8,0x8d7710,0x13f9e20,0x551db0,0x551d98,0x551de4,0x551dd0};CHECK(f);image=malloc(21393408);CHECK(image&&fread(image,1,21393408,f)==21393408&&!fclose(f));owner=code(0x452c10,0x13e);basename_code=code(0x452b80,0x8a);clean=code(0x451f62,11);
 for(i=0;i<sizeof(refs)/sizeof(refs[0]);i++)CHECK(rebase(owner,0x13e,refs[i])==(refs[i]==0x8d7710?2u:1u));
 put32(image+0x1331f8,(uintptr_t)pid_leaf);put32(image+0x133198,(uintptr_t)open_leaf);put32(image+0x1331f4,(uintptr_t)close_leaf);put32(image+0x1332d4,(uintptr_t)dialog_leaf);put32(image+0x1331c8,(uintptr_t)read_leaf);put32(image+0x1331b8,(uintptr_t)write_leaf);put32(image+0x1331e0,(uintptr_t)module_name_leaf);put32(image+0x133200,(uintptr_t)delete_leaf);
 relative(owner,0x452c10,0x71,0x452a70, (uintptr_t)probe_leaf);relative(owner,0x452c10,0x81,0x451240, (uintptr_t)localize_leaf);relative(owner,0x452c10,0x8f,0x451240, (uintptr_t)localize_leaf);relative(owner,0x452c10,0x11b,0x451240, (uintptr_t)localize_leaf);relative(owner,0x452c10,0x129,0x451240, (uintptr_t)localize_leaf);relative(owner,0x452c10,0x138,0x51d2b0, (uintptr_t)exit_leaf);
 CHECK(rebase(basename_code,0x8a,0x563940)==1&&rebase(basename_code,0x8a,0x5331e0)==1&&rebase(basename_code,0x8a,0x551dc8)==1&&rebase(basename_code,0x8a,0x8d7710)==1);relative(basename_code,0x452b80,0x6c,0x51a70e, (uintptr_t)format_leaf);relative(basename_code,0x452b80,0x85,0x523cd9, (uintptr_t)cookie_leaf);
 CHECK(rebase(clean,11,0x8d7710)==1&&rebase(clean,11,0x533200)==1);CHECK(FlushInstructionCache(GetCurrentProcess(),NULL,0));snapshot("owner.private.bin",owner,0x13e);snapshot("basename.private.bin",basename_code,0x8a);snapshot("clean.private.bin",clean,11);
}
static void reset(void){opens=closes=reads=writes=dialogs=probes=deletes=exits=at=0;order[0]=0;old_exists=0;read_ok=1;read_bytes=4;other_alive=0;reply=7;create_ok=write_ok=1;write_bytes=4;old_pid=current_pid=42;put32(image+0xff9e20,0);}
static int run(void){if(setjmp(escaped))return -1;return((int(*)(void))owner)();}
static void tests(void){unsigned i;const char*paths[]={"C:\\Games\\Call of Duty\\CoDSP.exe","D:CoDSP.exe","WolfSP.exe","C:\\v1.2\\CoDSP.exe","C:\\dir\\cod.test.exe"};const char*names[]={"__CoDSP","__CoDSP","__WolfSP","__CoDSP","__cod"};for(i=0;i<5;i++){strcpy(path,paths[i]);((void(*)(void))basename_code)();CHECK(!strcmp((char*)image+0x4d7710,names[i]));groups++;}strcpy(marker,"__CoDSP");strcpy((char*)image+0x4d7710,marker);
 reset();CHECK(run()==1&&!strcmp(order,"POCWX")&&!dialogs&&!*(int*)(image+0xff9e20));groups++;
 for(i=0;i<4;i++){reset();old_exists=1;read_ok=(i&1)!=0;read_bytes=(i&2)?3:4;if(read_ok&&read_bytes==4)continue;CHECK(run()==1&&!strcmp(order,"PORXCWX")&&!dialogs);groups++;}
 reset();old_exists=1;old_pid=77;other_alive=1;CHECK(run()==0&&!strcmp(order,"PORXA")&&!dialogs&&opens==1);groups++;
 for(i=0;i<4;i++){reset();old_exists=1;reply=i==0?6:i==1?7:i==2?2:0;CHECK(run()==(reply==2?0:1));CHECK(*(int*)(image+0xff9e20)==(reply==6));CHECK(!strcmp(order,reply==2?"PORXD":"PORXDCWX"));groups++;}
 reset();old_exists=1;old_pid=77;reply=6;CHECK(run()==1&&!strcmp(order,"PORXADCWX")&&*(int*)(image+0xff9e20)==1);groups++;
 for(i=0;i<3;i++){reset();if(i==0)create_ok=0;else if(i==1)write_ok=0;else write_bytes=3;CHECK(run()==-1&&exits==1&&dialogs==1&&!*(int*)(image+0xff9e20));CHECK(!strcmp(order,i==0?"POCFE":"POCWXFE"));groups++;}
 reset();put32(image+0xff9e20,1);CHECK(run()==1&&*(int*)(image+0xff9e20)==1);groups++;
 reset();((void(*)(void))clean)();CHECK(!strcmp(order,"U")&&deletes==1&&!opens&&!dialogs);groups++;
}
int main(int argc,char**argv){CHECK(argc==2);load(argv[1]);tests();printf("PASS WINDOWS_OWNER groups=%u complete_native_controller=1 native_basename=1 native_clean_delete_window=1 recorded_OS_leaves=1 actual_dialog_or_marker_IO=0 port_bridge=PENDING\n",groups);return 0;}
