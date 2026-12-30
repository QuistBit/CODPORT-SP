/* Original bytes are loaded privately with exact address-operand relocation.
 * This invokes the real MT/VM/object/class constructors, never an authored
 * row allocator, fake object table, or replacement entity invalidator.
 * Original machine code is not ASan-instrumented; only this host can be. */
#define WIN32_LEAN_AND_MEAN
#include <windows.h>
#include <stdint.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#define CHECK(x) do{if(!(x)){fprintf(stderr,"native entity line%d: %s\n",__LINE__,#x);exit(1);}}while(0)
_Static_assert(sizeof(void*)==4,"native x86 ABI");
typedef void(__cdecl *VoidCall)(void);
typedef unsigned(__cdecl *PairCall)(unsigned,unsigned);
typedef void(__cdecl *ClassCall)(const void*,unsigned);
static uintptr_t image_base;static intptr_t image_delta;
static uintptr_t at(uintptr_t p){return image_base+p-0x400000;}
static unsigned word(uintptr_t p){return *(const uint16_t*)at(p);}
static unsigned dword(uintptr_t p){return *(const uint32_t*)at(p);}
static uintptr_t row(unsigned id){CHECK(id&&id<65536);return 0x9a8e68u+12u*id;}
static unsigned kind(unsigned id){return dword(row(id)+4)&31;}
static int report_fault(EXCEPTION_POINTERS*p){fprintf(stderr,"native fault code=%08lx pc=%08lx native_pc=%08lx target=%08lx\n",p->ExceptionRecord->ExceptionCode,p->ContextRecord->Eip,(unsigned long)(p->ContextRecord->Eip-image_delta),(unsigned long)p->ExceptionRecord->ExceptionInformation[1]);return EXCEPTION_EXECUTE_HANDLER;}
__declspec(naked) static void retain(unsigned id){__asm{
 mov edx,[esp+4]
 push edx
 mov eax,7
 mov ecx,045ec70h
 add ecx,image_delta
 call ecx
 add esp,4
 ret
}}
__declspec(naked) static void release(unsigned id){__asm{
 mov edx,[esp+4]
 push edx
 mov eax,7
 mov ecx,045ece0h
 add ecx,image_delta
 call ecx
 add esp,4
 ret
}}
__declspec(naked) static unsigned find(unsigned number,unsigned class_number){__asm{
 mov eax,[esp+4]
 mov ecx,[esp+8]
 mov edx,045fd00h
 add edx,image_delta
 call edx
 movzx eax,ax
 ret
}}
typedef struct{uint32_t payload,tag;} NativeValue;
__declspec(naked) static int native_equal(NativeValue*a,NativeValue*b){__asm{
 mov ecx,[esp+4]
 mov eax,[esp+8]
 mov edx,04636a0h
 add edx,image_delta
 call edx
 movzx eax,al
 ret
}}
static void check_equal(unsigned a,unsigned b,int expected){
 unsigned ra=word(row(a)),rb=word(row(b));retain(a);retain(b);
 NativeValue x={a,7},y={b,7};CHECK(native_equal(&x,&y)&&x.tag==5&&x.payload==(unsigned)expected);
 CHECK(word(row(a))==ra&&word(row(b))==rb);printf("NATIVE_EQUAL a=%u b=%u kinds=%u/%u equal=%d refs_preserved=PASS\n",a,b,kind(a),kind(b),expected);
}
static void run(void){
 ((VoidCall)at(0x45b670))();((void(__cdecl*)(unsigned,unsigned))at(0x462e30))(0,0);
 uint32_t directory[2]={0};((ClassCall)at(0x45f9b0))(directory,1);
 unsigned a=((PairCall)at(0x45fd60))(42,0),b=((PairCall)at(0x45fd60))(43,0);
 CHECK(a&&b&&a!=b&&kind(a)==13&&kind(b)==13);
 check_equal(a,a,1);check_equal(a,b,0);check_equal(b,a,0);
 retain(a);((PairCall)at(0x45f8f0))(42,0);CHECK(kind(a)==17);
 unsigned c=((PairCall)at(0x45fd60))(42,0);CHECK(c&&c!=a&&kind(c)==13);
 check_equal(a,a,1);check_equal(a,c,0);check_equal(c,a,0);
 release(a);puts("PASS native_object_equal cases=6 actual_initializers=1 stale_identity_distinct=1 native_control_flow_unchanged=1");
}
int main(int argc,char**argv){
 SetErrorMode(SEM_FAILCRITICALERRORS|SEM_NOGPFAULTERRORBOX);setvbuf(stdout,NULL,_IONBF,0);CHECK(argc==2);
 FILE*f=fopen(argv[1],"rb");CHECK(f&&!fseek(f,0,SEEK_END));long bytes=ftell(f);CHECK(bytes==21393408&&!fseek(f,0,SEEK_SET));
 void*image=VirtualAlloc(NULL,(SIZE_T)bytes,MEM_RESERVE|MEM_COMMIT,PAGE_EXECUTE_READWRITE);CHECK(image&&fread(image,1,(size_t)bytes,f)==(size_t)bytes&&!fclose(f));image_base=(uintptr_t)image;image_delta=(intptr_t)image_base-0x400000;
 static const struct {unsigned offset,value;} relocations[]={
#include "native_object_relocations.inc"
 };
 for(unsigned n=0;n<sizeof(relocations)/sizeof(relocations[0]);n++){uint32_t*p=(uint32_t*)(image_base+relocations[n].offset);CHECK(*p==relocations[n].value);*p+=(uint32_t)image_delta;}
 CHECK(FlushInstructionCache(GetCurrentProcess(),image,(SIZE_T)bytes));
 puts("NATIVE_ENTITY original_image=private exact_operand_relocation=PASS native_control_flow_unchanged=1");
 __try{run();}__except(report_fault(GetExceptionInformation())){return 3;}
 CHECK(VirtualFree(image,0,MEM_RELEASE));return 0;
}
