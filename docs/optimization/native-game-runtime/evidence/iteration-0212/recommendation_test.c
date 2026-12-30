/* Native instruction bytes and original CSV stay private runtime inputs. */
#include <windows.h>
#include <stdint.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <stdarg.h>
#include <setjmp.h>
#define CHECK(x) ((x)?(void)0:(fprintf(stderr,"FAIL %d %s\n",__LINE__,#x),ExitProcess(3)))
static unsigned char *image,*check_code,*profile_code,*startup_code,*csv;
static unsigned char *select_code;static uintptr_t saved_stack;static int select_row_sys,select_row_vid;
__declspec(align(16))static unsigned char select_frame[128];
static unsigned csv_size,groups,reads,frees,dialogs,sets,applies,overrides,hardware_calls;
static int length,reply,hardware_result;static const unsigned char*input;
static unsigned comrec[10],sumvar[10];static char sequence[128],formatted[64];static unsigned at;
static jmp_buf escaped;
static void mark(char c){CHECK(at+1<sizeof(sequence));sequence[at++]=c;sequence[at]=0;}
static unsigned hash_bytes(const unsigned char*p,unsigned n){uint32_t h=0;unsigned i;for(i=0;i<n;i++)h=h*31337u+(uint32_t)(int32_t)(int8_t)p[i];return(h&0x0fffffffu)+1u;}
static int read_leaf(const char*name,void**out){CHECK(!strcmp(name,"configure.csv"));reads++;mark('R');*out=(void*)input;return length;}
static void free_leaf(void*p){CHECK(p==input);frees++;mark('F');}
static void error_leaf(int code,const char*format,...){CHECK(code==0&&format);mark('E');longjmp(escaped,1);}
static unsigned*get_leaf(const char*name,const char*value,int flags){CHECK(!strcmp(value,"0"));if(!strcmp(name,"com_recommendedSet")){CHECK(flags==1);mark('g');return comrec;}CHECK(!strcmp(name,"sys_configSum")&&flags==65);mark('G');return sumvar;}
static void set_leaf(const char*name,const char*value,int force){CHECK(force==1);sets++;if(!strcmp(name,"com_recommendedSet")){CHECK(!strcmp(value,"1"));comrec[8]=1;mark('s');}else{CHECK(!strcmp(name,"sys_configSum"));sumvar[8]=(unsigned)strtoul(value,NULL,10);mark('S');}}
static const char*localize_leaf(const char*s){return s;}
static const char*format_leaf(const char*f,int value){CHECK(!strcmp(f,"%i"));snprintf(formatted,sizeof(formatted),"%i",value);return formatted;}
static int WINAPI dialog_leaf(HWND window,LPCSTR body,LPCSTR title,UINT flags){CHECK(!window&&body&&title&&flags==0x44);dialogs++;mark('D');return reply;}
static void apply_leaf(int restart){CHECK(!restart);applies++;mark('P');}
static int hardware_leaf(void){hardware_calls++;mark('H');return hardware_result;}
static void override_leaf(void*match){CHECK(!match);overrides++;mark('O');}
__declspec(naked)static void native_set(void){__asm{push eax
 push dword ptr[esp+12]
 push dword ptr[esp+12]
 call set_leaf
 add esp,12
 ret}}
__declspec(naked)static void call_startup(void){__asm{push ebx
 xor ebx,ebx
 call dword ptr[startup_code]
 pop ebx
 ret}}
__declspec(naked)static void call_select(void){__asm{push ebp
 push ebx
 push esi
 mov ebx,dword ptr[select_row_sys]
 mov ebp,dword ptr[select_row_vid]
 mov esi,dword ptr[select_frame+76]
 mov saved_stack,esp
 mov esp,offset select_frame+4
 call dword ptr[select_code]
 mov esp,saved_stack
 pop esi
 pop ebx
 pop ebp
 ret}}
static void put32(void*p,uintptr_t v){unsigned x=(unsigned)v;memcpy(p,&x,4);}
static unsigned rebase(unsigned char*p,unsigned n,unsigned target){unsigned i,v,count=0;for(i=0;i+4<=n;i++){memcpy(&v,p+i,4);if(v==target){put32(p+i,(uintptr_t)(image+target-0x400000));count++;i+=3;}}return count;}
static void relative(unsigned char*p,unsigned base,unsigned off,unsigned target,uintptr_t dest){int32_t old;CHECK(p[off]==0xe8);memcpy(&old,p+off+1,4);CHECK(base+off+5+old==target);put32(p+off+1,dest-(uintptr_t)(p+off+5));}
static unsigned char*code(unsigned va,unsigned n){unsigned char*p=VirtualAlloc(NULL,n+1,MEM_COMMIT|MEM_RESERVE,PAGE_EXECUTE_READWRITE);CHECK(p);memcpy(p,image+va-0x400000,n);p[n]=0xc3;return p;}
static unsigned char*read_bytes(const char*path,unsigned size){FILE*f=fopen(path,"rb");unsigned char*p=malloc(size?size:1);CHECK(f&&p&&fread(p,1,size,f)==size&&!fclose(f));return p;}
static void snapshot(const char*name,const unsigned char*p,unsigned n){FILE*f=fopen(name,"wb");CHECK(f&&fwrite(p,1,n,f)==n&&!fclose(f));}
static void load(const char*image_path,const char*csv_path){unsigned i;unsigned profile_refs[]={0x55b190,0x55227c,0x5522a8,0x55228c,0x5332d4,0x5560e0};image=read_bytes(image_path,21393408);csv_size=5541;csv=read_bytes(csv_path,csv_size);check_code=code(0x42f560,0x6a);profile_code=code(0x4513f0,0x82);startup_code=code(0x42ff47,100);select_code=code(0x42f9d2,0x71);
 CHECK(rebase(check_code,0x6a,0x556974)==1&&rebase(check_code,0x6a,0x556954)==1);relative(check_code,0x42f560,0xd,0x423430,(uintptr_t)read_leaf);relative(check_code,0x42f560,0x22,0x42e660,(uintptr_t)error_leaf);relative(check_code,0x42f560,0x52,0x4236d0,(uintptr_t)free_leaf);relative(check_code,0x42f560,0x61,0x4513f0,(uintptr_t)profile_code);
 for(i=0;i<sizeof(profile_refs)/sizeof(profile_refs[0]);i++)CHECK(rebase(profile_code,0x82,profile_refs[i])==(profile_refs[i]==0x55227c?2u:1u));put32(image+0x1332d4,(uintptr_t)dialog_leaf);relative(profile_code,0x4513f0,0x10,0x4319f0,(uintptr_t)get_leaf);relative(profile_code,0x4513f0,0x2c,0x451240,(uintptr_t)localize_leaf);relative(profile_code,0x4513f0,0x3a,0x451240,(uintptr_t)localize_leaf);relative(profile_code,0x4513f0,0x65,0x440940,(uintptr_t)format_leaf);relative(profile_code,0x4513f0,0x75,0x431cf0,(uintptr_t)native_set);
 CHECK(rebase(startup_code,100,0x55b190)==1&&rebase(startup_code,100,0x5564f4)==2&&rebase(startup_code,100,0x14e55d0)==1&&rebase(startup_code,100,0x55b17c)==1);relative(startup_code,0x42ff47,0xc,0x4319f0,(uintptr_t)get_leaf);relative(startup_code,0x42ff47,0x20,0x42f560,(uintptr_t)check_code);relative(startup_code,0x42ff47,0x2a,0x42f5d0,(uintptr_t)apply_leaf);relative(startup_code,0x42ff47,0x41,0x431cf0,(uintptr_t)native_set);relative(startup_code,0x42ff47,0x49,0x451540,(uintptr_t)hardware_leaf);relative(startup_code,0x42ff47,0x53,0x42f5d0,(uintptr_t)apply_leaf);relative(startup_code,0x42ff47,0x5c,0x42eb30,(uintptr_t)override_leaf);
 CHECK(FlushInstructionCache(GetCurrentProcess(),NULL,0));snapshot("check.private.bin",check_code,0x6a);snapshot("profile.private.bin",profile_code,0x82);snapshot("startup.private.bin",startup_code,100);snapshot("select.private.bin",select_code,0x71);
}
static void reset(void){reads=frees=dialogs=sets=applies=overrides=hardware_calls=at=0;sequence[0]=0;reply=7;hardware_result=0;comrec[8]=1;sumvar[8]=0;}
static int call_check(void){if(setjmp(escaped))return -1;return((int(*)(void))check_code)();}
static void selector_tests(void){unsigned i;struct entry{double cap_cpu;int cap_sys,cap_vid;double best_cpu;int best_sys,best_vid;double row_cpu;int row_sys,row_vid,want;};const struct entry cases[]={
 {200,512,128,-1,0,0,100,128,32,1},
 {200,512,128,-1,0,0,201,128,32,0},
 {200,512,128,-1,0,0,100,513,32,0},
 {200,512,128,-1,0,0,100,128,129,0},
 {200,512,128,150,128,32,100,512,128,1},
 {200,512,128,100,512,128,150,128,32,1},
 {200,512,128,200,512,128,100,128,32,0},
 {200,512,128,200,256,128,100,128,32,1},
 {200,512,128,200,512,64,100,128,32,1},
 {100,512,128,99,512,128,100,128,32,1}};
 for(i=0;i<sizeof(cases)/sizeof(cases[0]);i++){const struct entry*x=&cases[i];double result;int sys,vid,chosen;memset(select_frame,0,sizeof(select_frame));memcpy(select_frame+0x38,&x->cap_cpu,8);memcpy(select_frame+0x40,&x->cap_sys,4);memcpy(select_frame+0x44,&x->cap_vid,4);memcpy(select_frame+0x18,&x->best_cpu,8);memcpy(select_frame+0x20,&x->best_sys,4);memcpy(select_frame+0x24,&x->best_vid,4);memcpy(select_frame+0x48,&x->row_cpu,8);select_row_sys=x->row_sys;select_row_vid=x->row_vid;call_select();memcpy(&chosen,select_frame+0x58,4);memcpy(&result,select_frame+0x18,8);memcpy(&sys,select_frame+0x20,4);memcpy(&vid,select_frame+0x24,4);if(!(chosen==x->want&&result==(chosen?x->row_cpu:x->best_cpu)&&sys==(chosen?x->row_sys:x->best_sys)&&vid==(chosen?x->row_vid:x->best_vid)))fprintf(stderr,"selector index=%u chosen=%d expected=%d cpu=%g sys=%d vid=%d\n",i,chosen,x->want,result,sys,vid);CHECK(chosen==x->want&&result==(chosen?x->row_cpu:x->best_cpu)&&sys==(chosen?x->row_sys:x->best_sys)&&vid==(chosen?x->row_vid:x->best_vid));groups++;}
}
static void tests(void){unsigned i,j,h;unsigned char byte0=0,byteff=255,sequence256[256],pattern[1009],nul[]={1,0,128,255,4};const unsigned char*buffers[]={&byte0,&byte0,&byteff,sequence256,pattern,nul,csv};unsigned sizes[]={0,1,1,256,1009,5,csv_size};for(i=0;i<256;i++)sequence256[i]=(unsigned char)i;for(i=0;i<1009;i++)pattern[i]=(unsigned char)(i*73+19);
 for(i=0;i<7;i++)for(j=0;j<5;j++){reset();input=buffers[i];length=(int)sizes[i];h=hash_bytes(input,sizes[i]);sumvar[8]=j==0?0:j==1?h:(h==1u?2u:1u);reply=j==2?6:j==3?7:0;CHECK(call_check()==(j==2));CHECK(reads==1&&frees==1&&dialogs==(unsigned)(j>=2)&&sumvar[8]==h&&sets==(unsigned)(j!=1));CHECK(!strcmp(sequence,j==0?"RFGS":j==1?"RFG":"RFGDS"));groups++;}
 reset();input=csv;length=-1;CHECK(call_check()==-1&&!strcmp(sequence,"RE")&&!frees);groups++;
 for(i=0;i<8;i++){reset();input=csv;length=(int)csv_size;h=hash_bytes(csv,csv_size);sumvar[8]=h==1u?2u:1u;comrec[8]=i&1;reply=(i&2)?6:7;hardware_result=(i&4)!=0;call_startup();CHECK(sequence[at-1]=='O'&&overrides==1&&hardware_calls==1);CHECK(reads==(i&1)&&frees==reads);CHECK(applies==((!(i&1)||(i&2))?1u:0u)+(unsigned)hardware_result&&comrec[8]==1);if(!(i&1))CHECK(!strcmp(sequence,hardware_result?"gPsHPO":"gPsHO"));groups++;}
 printf("REFERENCE_CSV bytes=%u checksum=%u\n",csv_size,hash_bytes(csv,csv_size));
}
int main(int argc,char**argv){CHECK(argc==3);load(argv[1],argv[2]);tests();selector_tests();printf("PASS RECOMMENDATION groups=%u signed_byte_checksum=1 mismatch_prompt_ack=1 actual_startup_order=1 CSV_parser_and_hardware=UNQUALIFIED row_tie_order=ORIGINAL_CAP_BASED selected_values_are_not_user_archive_snapshot=STATIC_PROOF\n",groups);return 0;}
