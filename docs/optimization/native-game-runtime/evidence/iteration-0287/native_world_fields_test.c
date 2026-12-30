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
typedef struct {uint32_t payload,tag;} NativeValue;
__declspec(naked) static unsigned field(unsigned owner,unsigned name){__asm{
 mov eax,[esp+8]
 push dword ptr[esp+4]
 mov edx,045ee00h
 add edx,image_delta
 call edx
 add esp,4
 movzx eax,ax
 ret
}}
__declspec(naked) static unsigned field_find(unsigned owner,unsigned name){__asm{
 mov eax,[esp+8]
 push dword ptr[esp+4]
 mov edx,045ed90h
 add edx,image_delta
 call edx
 add esp,4
 movzx eax,ax
 ret
}}
__declspec(naked) static void field_store(unsigned id,const NativeValue*value){__asm{
 push edi
 mov eax,[esp+8]
 mov edi,[esp+12]
 mov edx,045f430h
 add edx,image_delta
 call edx
 pop edi
 ret
}}
__declspec(naked) static void field_read(unsigned id,NativeValue*value){__asm{
 push edi
 mov edi,[esp+12]
 push dword ptr[esp+8]
 mov edx,045f4f0h
 add edx,image_delta
 call edx
 add esp,4
 pop edi
 ret
}}
__declspec(naked) static void field_clear(unsigned owner,unsigned name){__asm{
 mov eax,[esp+4]
 mov ecx,[esp+8]
 mov edx,045ef20h
 add edx,image_delta
 call edx
 ret
}}
static void run_fields(void){
 ((VoidCall)at(0x45b670))();((void(__cdecl*)(unsigned,unsigned))at(0x462e30))(0,0);
 uint32_t directory[2]={0};((ClassCall)at(0x45f9b0))(directory,1);
 const char*text="world_owner_probe";
 unsigned name=((uint16_t(__cdecl*)(const char*,unsigned,unsigned,unsigned))at(0x45cfa0))(text,0,(unsigned)strlen(text)+1,15);
 CHECK(name&&name<65536);
 unsigned world=((PairCall)at(0x45fd60))(2046,0);CHECK(world&&kind(world)==13);
 CHECK(!field_find(world,name));unsigned cell=field(world,name);CHECK(cell&&field_find(world,name)==cell);
 NativeValue value={77,5},copy={0};field_store(cell,&value);field_read(cell,&copy);CHECK(copy.tag==5&&copy.payload==77);
 value.payload=99;field_store(cell,&value);field_read(cell,&copy);CHECK(copy.tag==5&&copy.payload==99);
 field_clear(world,name);CHECK(!field_find(world,name));
 cell=field(world,name);value.payload=99;field_store(cell,&value);
 const char*peer_text="world_peer_owner_probe";
 unsigned peer_name=((uint16_t(__cdecl*)(const char*,unsigned,unsigned,unsigned))at(0x45cfa0))(peer_text,0,(unsigned)strlen(peer_text)+1,15);
 CHECK(peer_name&&peer_name<65536);
 unsigned peer=((PairCall)at(0x45fd60))(42,0);CHECK(peer&&peer!=world&&kind(peer)==13&&word(row(peer))==0);
 unsigned peer_cell=field(world,peer_name);retain(peer);value.payload=peer;value.tag=7;
 field_store(peer_cell,&value);CHECK(word(row(peer))==1);
 field_read(peer_cell,&copy);CHECK(copy.tag==7&&copy.payload==peer&&word(row(peer))==2);
 release(copy.payload);CHECK(word(row(peer))==1);
 retain(world);retain(world);
 ((VoidCall)at(0x45fad0))();CHECK(!find(2046,0)&&kind(world)==13&&word(row(world))==1);
 CHECK(!find(42,0)&&kind(peer)==13&&word(row(peer))==0&&field_find(world,peer_name)==peer_cell);
 field_read(peer_cell,&copy);CHECK(copy.tag==7&&copy.payload==peer&&word(row(peer))==1);release(copy.payload);
 CHECK(field_find(world,name)==cell);field_read(cell,&copy);CHECK(copy.tag==5&&copy.payload==99);
 ((ClassCall)at(0x45f9b0))(directory,1);unsigned fresh=((PairCall)at(0x45fd60))(2046,0);
 CHECK(fresh&&fresh!=world&&!field_find(fresh,name));
 unsigned fresh_peer=((PairCall)at(0x45fd60))(42,0);CHECK(fresh_peer&&fresh_peer!=peer);
 unsigned next=field(fresh,name);value.payload=123;value.tag=5;field_store(next,&value);
 field_read(peer_cell,&copy);CHECK(copy.tag==7&&copy.payload==peer&&copy.payload!=fresh_peer);release(copy.payload);
 field_read(cell,&copy);CHECK(copy.tag==5&&copy.payload==99);field_read(next,&copy);CHECK(copy.tag==5&&copy.payload==123);
 release(world);CHECK(kind(world)==13&&word(row(world))==0);release(world);
 CHECK(((uintptr_t(__cdecl*)(void))at(0x45e8b0))()==at(row(world)));
 CHECK(field_find(fresh,name)==next);field_read(next,&copy);CHECK(copy.tag==5&&copy.payload==123);
 CHECK(find(42,0)==fresh_peer&&kind(fresh_peer)==13);
 field_clear(fresh,name);CHECK(!field_find(fresh,name));((void(__cdecl*)(unsigned))at(0x45d530))(name);
 ((void(__cdecl*)(unsigned))at(0x45d530))(peer_name);
 printf("NATIVE_WORLD_FIELD create_read_update_clear=PASS old_field_survives_class_retire=PASS rebuilt_world_field_distinct=PASS old99_new123=PASS object_field_retains_native_peer=PASS getter_returns_owned_reference=PASS old_peer_not_retargeted=PASS last_old_release_recycles_row=PASS fresh_field_preserved=PASS canonical_table_still_captured=%u\n",dword(0x8d8ab8)==0x168e9840);
}
int main(int argc,char**argv){
 SetErrorMode(SEM_FAILCRITICALERRORS|SEM_NOGPFAULTERRORBOX);setvbuf(stdout,NULL,_IONBF,0);CHECK(argc==2);
 FILE*f=fopen(argv[1],"rb");CHECK(f&&!fseek(f,0,SEEK_END));long bytes=ftell(f);CHECK(bytes==21393408&&!fseek(f,0,SEEK_SET));
 void*image=VirtualAlloc(NULL,(SIZE_T)bytes,MEM_RESERVE|MEM_COMMIT,PAGE_EXECUTE_READWRITE);CHECK(image&&fread(image,1,(size_t)bytes,f)==(size_t)bytes&&!fclose(f));image_base=(uintptr_t)image;image_delta=(intptr_t)image_base-0x400000;
 static const struct {unsigned offset,value;} relocations[]={
#include "native_field_relocations.inc"
 };
 for(unsigned n=0;n<sizeof(relocations)/sizeof(relocations[0]);n++){uint32_t*p=(uint32_t*)(image_base+relocations[n].offset);CHECK(*p==relocations[n].value);*p+=(uint32_t)image_delta;}
 CHECK(FlushInstructionCache(GetCurrentProcess(),image,(SIZE_T)bytes));
 puts("NATIVE_ENTITY original_image=private exact_operand_relocation=PASS native_control_flow_unchanged=1");
 __try{run_fields();}__except(report_fault(GetExceptionInformation())){return 3;}
 CHECK(VirtualFree(image,0,MEM_RELEASE));puts("PASS native_world_fields cases=1 real_initializers=1 native_control_flow_unchanged=1 registered_native_fields=UNTESTED armed_notify=UNTESTED full_map_shutdown=UNTESTED");return 0;
}
