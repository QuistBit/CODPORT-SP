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
static void run_world(void){
 ((VoidCall)at(0x45b670))(); /* actual native MT init */
 ((void(__cdecl*)(unsigned,unsigned))at(0x462e30))(0,0);
 uint32_t class_directory[4]={0};
 ((ClassCall)at(0x45f9b0))(class_directory,2); /* actual two-class roots */
 CHECK(*(const unsigned char*)at(0x13f9d52)==1&&!find(2046,0));
 unsigned world=((PairCall)at(0x45fd60))(2046,0);
 unsigned other=((PairCall)at(0x45fd60))(2046,1);
 unsigned entity=((PairCall)at(0x45fd60))(42,0);
 CHECK(world&&other&&entity&&world!=other&&world!=entity&&other!=entity);
 CHECK(kind(world)==13&&word(row(world)+2)==2046&&dword(row(world)+4)==0x6d);
 CHECK(kind(other)==13&&word(row(other)+2)==2046&&dword(row(other)+4)==0x16d);
 CHECK(find(2046,0)==world&&find(2046,1)==other&&find(42,0)==entity);
 CHECK(((PairCall)at(0x45fd60))(2046,0)==world&&word(row(world))==0);
 retain(world);retain(world);CHECK(word(row(world))==2);
 printf("NATIVE_WORLD cached_type=%u world=%u other_class=%u entity=%u aliases=2 class_key_distinct=PASS native_rows=1\n",kind(world),world,other,entity);
 ((VoidCall)at(0x45fad0))(); /* actual API53 class-directory retirement */
 CHECK(!find(2046,0)&&!find(2046,1)&&!find(42,0));
 printf("NATIVE_WORLD after_class_retire type=%u extra_refs=%u entity_number=%u\n",kind(world),word(row(world)),word(row(world)+2));
 CHECK(kind(world)==13&&word(row(world))==1&&word(row(world)+2)==2046);
 ((ClassCall)at(0x45f9b0))(class_directory,2);
 CHECK(!find(2046,0));
 unsigned fresh=((PairCall)at(0x45fd60))(2046,0);
 CHECK(fresh&&fresh!=world&&find(2046,0)==fresh&&kind(fresh)==13&&word(row(fresh))==0);
 CHECK(kind(world)==13&&word(row(world))==1);
 release(world);CHECK(kind(world)==13&&word(row(world))==0&&find(2046,0)==fresh);
 release(world);
 uintptr_t recycled=((uintptr_t(__cdecl*)(void))at(0x45e8b0))();
 CHECK(recycled==at(row(world))&&find(2046,0)==fresh&&kind(fresh)==13);
 printf("NATIVE_WORLD fresh=%u old_alias_distinct=PASS last_Value_release=PASS native_row_reuse=PASS current_world_preserved=PASS\n",fresh);
}
int main(int argc,char**argv){
 SetErrorMode(SEM_FAILCRITICALERRORS|SEM_NOGPFAULTERRORBOX);setvbuf(stdout,NULL,_IONBF,0);CHECK(argc==2);
 FILE*f=fopen(argv[1],"rb");CHECK(f&&!fseek(f,0,SEEK_END));long bytes=ftell(f);CHECK(bytes==21393408&&!fseek(f,0,SEEK_SET));
 void*image=VirtualAlloc(NULL,(SIZE_T)bytes,MEM_RESERVE|MEM_COMMIT,PAGE_EXECUTE_READWRITE);CHECK(image&&fread(image,1,(size_t)bytes,f)==(size_t)bytes&&!fclose(f));image_base=(uintptr_t)image;image_delta=(intptr_t)image_base-0x400000;
 static const struct {unsigned offset,value;} relocations[]={
#include "../iteration-0253/native_object_relocations.inc"
 };
 for(unsigned n=0;n<sizeof(relocations)/sizeof(relocations[0]);n++){uint32_t*p=(uint32_t*)(image_base+relocations[n].offset);CHECK(*p==relocations[n].value);*p+=(uint32_t)image_delta;}
 CHECK(FlushInstructionCache(GetCurrentProcess(),image,(SIZE_T)bytes));
 puts("NATIVE_ENTITY original_image=private exact_operand_relocation=PASS native_control_flow_unchanged=1");
 __try{run_world();}__except(report_fault(GetExceptionInformation())){return 3;}
 CHECK(VirtualFree(image,0,MEM_RELEASE));puts("PASS native_world_object cases=1 real_initializers=1 actual_class_retirement=1 native_control_flow_unchanged=1 full_map_shutdown=UNTESTED fields_notify=UNTESTED");return 0;
}
