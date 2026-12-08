/* Authored observers around the actual relocated original arena. */
static unsigned char *mt_data,*mt_code;
static unsigned generation[65536],old_generation;
static char exhausted_value[1024];
static uint16_t(__cdecl*mt_alloc)(unsigned,int);
static void*mt_free_entry;
static void(__cdecl*mt_init)(void);
static unsigned mt_units(void){return*(unsigned*)(mt_data+0x300);}
static unsigned mt_count(void){return*(unsigned*)(mt_data+0xc8);}
static void mt_debug(void){}
static const char*mt_format(const char*f,...){assert(f);return "authored MT diagnostic";}
__declspec(noreturn)static void mt_nonlocal(void){error_leaf(1,"unqualified VM nonlocal branch");}
__declspec(noreturn)static void mt_oversize(const char*f,unsigned bytes){assert(f&&bytes>=65536);error_leaf(1,"native MT size rejection boundary");}
__declspec(naked)static void mt_free_raw(unsigned id,unsigned bytes){__asm{push ebp
 mov ebp,esp
 mov ecx,id
 mov eax,bytes
 pop ebp
 jmp dword ptr[mt_free_entry]}}
static void mt_patch_call(unsigned off,unsigned expected,uintptr_t target){int32_t old;assert(mt_code[off]==0xe8);memcpy(&old,mt_code+off+1,4);assert(0x45b000+off+5+old==expected);put32(mt_code+off+1,target-(uintptr_t)(mt_code+off+5));}
static void mt_jump(unsigned off,uintptr_t target){mt_code[off]=0xe9;put32(mt_code+off+1,target-(uintptr_t)(mt_code+off+5));}
static void native_mt_load(void){static const struct{unsigned off,expected,kind;}r[]={
#include "mt_relocations.inc"
 };unsigned i;FILE*f;mt_code=VirtualAlloc(NULL,0x980,MEM_COMMIT|MEM_RESERVE,PAGE_EXECUTE_READWRITE);assert(mt_code);memcpy(mt_code,image+0x5b000,0x980);for(i=0;i<sizeof(r)/sizeof(r[0]);i++){unsigned old;uintptr_t target;memcpy(&old,mt_code+r[i].off,4);assert(old==r[i].expected);target=r[i].kind==2?(uintptr_t)&pool:r[i].kind==1?(uintptr_t)(mt_data+r[i].expected-0x8d8a00):(uintptr_t)(image+r[i].expected-0x400000);put32(mt_code+r[i].off,target);}mt_jump(0xa0,(uintptr_t)mt_debug);mt_jump(0x6f0,(uintptr_t)mt_oversize);mt_patch_call(0x825,0x440940,(uintptr_t)mt_format);mt_patch_call(0x82f,0x45da40,(uintptr_t)mt_debug);mt_patch_call(0x85d,0x52cdbf,(uintptr_t)mt_nonlocal);mt_patch_call(0x8bd,0x42e660,(uintptr_t)error_leaf);*(unsigned*)(image+0xa6cfc8-0x400000)=0;assert(FlushInstructionCache(GetCurrentProcess(),mt_code,0x980));mt_alloc=(uint16_t(__cdecl*)(unsigned,int))(mt_code+0x7b0);mt_free_entry=mt_code+0x8d0;mt_init=(void(__cdecl*)(void))(mt_code+0x670);f=fopen("native-mt.private.bin","wb");assert(f&&fwrite(mt_code,1,0x980,f)==0x980&&!fclose(f));}
static unsigned __cdecl arena_alloc(unsigned bytes,int kind){unsigned id;assert(bytes>=5);if(observed_old_id)assert(bank[7]==observed_old_id);id=mt_alloc(bytes,kind);assert(id&&id*8+bytes<=524288&&!live_bytes[id]);live_bytes[id]=bytes;generation[id]++;allocs++;mark('A');return id;}
static void arena_free_body(unsigned id,unsigned bytes){id=(uint16_t)id;assert(id&&live_bytes[id]==bytes);mt_free_raw(id,bytes);live_bytes[id]=0;frees++;mark('F');}
__declspec(naked)static void arena_free(void){__asm{push eax
 push ecx
 call arena_free_body
 add esp,8
 ret}}
static void arena_reset(void){mt_init();assert(pool==mt_data+0x308&&!mt_count()&&!mt_units());allocs=frees=0;memset(live_bytes,0,sizeof(live_bytes));memset(generation,0,sizeof(generation));}
static void fill_native_arena(void){memset(exhausted_value,'q',sizeof(exhausted_value)-1);exhausted_value[sizeof(exhausted_value)-1]=0;while(mt_units()<65535)arena_alloc(8,18);assert(mt_units()==65535);}
static void test_native_arena(void){unsigned sizes[]={1,8,9,15,16,17,255,256,257,65535},i,j,units,id,other;for(i=0;i<10;i++){arena_reset();id=mt_alloc(sizes[i],18);units=1;while(units*8<sizes[i])units*=2;assert(id&&id%units==0&&mt_count()==1&&mt_units()==units);memset(pool+id*8,0x53,sizes[i]);for(j=0;j<sizes[i];j++)assert(pool[id*8+j]==0x53);mt_free_raw(id,sizes[i]);assert(!mt_count()&&!mt_units());groups++;}arena_reset();id=mt_alloc(16,6);mt_free_raw(id,16);other=mt_alloc(16,18);assert(id==other);mt_free_raw(other,16);groups++;arena_reset();id=mt_alloc(17,6);mt_free_raw(id,17);arena_reset();other=mt_alloc(17,18);assert(id==other);mt_free_raw(other,17);groups++;arena_reset();id=mt_alloc(32,18);other=mt_alloc(80,18);assert(id!=other&&mt_count()==2&&mt_units()==20);mt_free_raw(id,32);mt_free_raw(other,80);assert(!mt_count()&&!mt_units());groups++;{unsigned count=mt_count(),units0=mt_units(),errors=failures;if(!setjmp(bailout)){mt_alloc(65536,18);assert(0);}assert(failures==errors+1&&mt_count()==count&&mt_units()==units0);groups++;}arena_reset();}
