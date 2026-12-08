/* Authored native string-service observers. No original bytes distributed. */
#include <windows.h>
#include <assert.h>
#include <stdint.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <stdarg.h>
#include <setjmp.h>
typedef struct{uint16_t refs;uint8_t length,users;char data[];}row_t;
static unsigned char*image,*pool;static uint32_t buckets[16384],last_bucket;
static unsigned char*hash_code,*init_code,*intern_code,*destroy_code,*release_code,*bank_init_code,*bank_set_code,*bank_clear_code;
static unsigned next_unit,allocs,frees,fail_alloc,failures,vm_calls,notifications,tail_calls,reset_calls,groups;
static unsigned live_bytes[65536];static uint16_t*bank;static int*argc_ptr;static char**index_ptr,**value_ptr;static char index_text[24];
static jmp_buf bailout;static char events[64];static unsigned event_at;static unsigned observed_old_id;
static uint16_t(__cdecl*intern_string)(const char*,unsigned,unsigned,int);
static void(__cdecl*release_string)(unsigned);
static void mark(char c){if(event_at<63){events[event_at++]=c;events[event_at]=0;}}
static row_t*row(unsigned id){assert(id&&id<65536);return(row_t*)(pool+id*8);}
static void put32(unsigned char*p,uintptr_t v){unsigned x=(unsigned)v;memcpy(p,&x,4);}
__declspec(noreturn)static void error_leaf(int code,const char*fmt,...){(void)code;assert(fmt);failures++;mark('X');longjmp(bailout,1);}
static unsigned __cdecl arena_alloc(unsigned bytes,int kind){unsigned id=next_unit,n=(bytes+7)/8;assert(bytes>=5&&n&&next_unit+n<65536&&(kind==6||kind==18));if(observed_old_id)assert(bank[7]==observed_old_id);if(fail_alloc)error_leaf(1,"authored arena refusal");next_unit+=n;live_bytes[id]=bytes;memset(pool+id*8,0xa5,n*8);allocs++;mark('A');return id;}
static void arena_free_body(unsigned id,unsigned bytes){id=(uint16_t)id;assert(id&&live_bytes[id]==bytes);live_bytes[id]=0;memset(pool+id*8,0xdd,bytes);frees++;mark('F');}
__declspec(naked)static void arena_free(void){__asm{push eax
 push ecx
 call arena_free_body
 add esp,8
 ret}}
static void arena_reset(void){next_unit=1;allocs=frees=0;memset(live_bytes,0,sizeof(live_bytes));memset(pool,0,524288);}
static void debug_leaf(void){assert(0);}
static void reset_leaf(int n){assert(!n);reset_calls++;}
static void tail_leaf(void){unsigned i;for(i=0;i<2048;i++)assert(!bank[i]);tail_calls++;}
static void(__cdecl*tail_ptr)(void)=tail_leaf;
static void vm_body(void*v,int cmd){unsigned i;assert(v==(void*)0x1234&&cmd==21);for(i=0;i<2048;i++)assert(bank[i]&&bank[i]==bank[0]&&!row(bank[i])->data[0]);vm_calls++;}
__declspec(naked)static void vm_leaf(void){__asm{mov edx,esp
 push dword ptr[edx+4]
 push eax
 call vm_body
 add esp,8
 ret}}
static void notify_leaf(void){assert(bank[1]&&row(bank[1])->data);notifications++;mark('N');}
static void relative(unsigned char*c,unsigned base,unsigned off,uintptr_t target,unsigned expected){int32_t old;assert(c[off]==0xe8||c[off]==0xe9);memcpy(&old,c+off+1,4);assert(base+off+5+old==expected);put32(c+off+1,target-(uintptr_t)(c+off+5));}
static unsigned char*copy_code(unsigned va,unsigned bytes){unsigned char*p=VirtualAlloc(NULL,bytes,MEM_COMMIT|MEM_RESERVE,PAGE_EXECUTE_READWRITE);unsigned i;assert(p);memcpy(p,image+va-0x400000,bytes);for(i=0;i+4<=bytes;i++){unsigned v;void*target=NULL;memcpy(&v,p+i,4);if(v==0x958e48||v==0x958e4a||v==0x958e52)target=(unsigned char*)buckets+v-0x958e48;else if(v==0x958e40)target=&last_bucket;else if(v==0x8d8bf8)target=&pool;else if(v==0x1426dc8)target=&tail_ptr;else if(v==0x1426e60||v==0x142e268||v==0x142f268||v==0x14394a0||v==0x14bd620||v==0x8838bc||v==0x8838c0||v==0x885db8||v==0xa8f648||v==0x54ed00||v==0x5513ac||v==0x55b44c)target=image+v-0x400000;if(target)put32(p+i,(uintptr_t)target);}return p;}
static void snapshot(const char*n,const void*p,unsigned bytes){char path[80];FILE*f;assert(snprintf(path,sizeof(path),"%s.private.bin",n)>0);f=fopen(path,"wb");assert(f&&fwrite(p,1,bytes,f)==bytes&&!fclose(f));}
static void load_original(const char*path){FILE*f=fopen(path,"rb");assert(f);image=malloc(21393408);pool=malloc(524288);assert(image&&pool&&fread(image,1,21393408,f)==21393408&&fgetc(f)==EOF&&!fclose(f));bank=(void*)(image+0x142e268-0x400000);argc_ptr=(void*)(image+0x885db8-0x400000);index_ptr=(void*)(image+0x8838bc-0x400000);value_ptr=(void*)(image+0x8838c0-0x400000);hash_code=copy_code(0x45cd00,0x3c);init_code=copy_code(0x45cd40,0x78);intern_code=copy_code(0x45cfa0,0x33d);destroy_code=copy_code(0x45d450,0xd7);release_code=copy_code(0x45d530,0x46);bank_init_code=copy_code(0x4013a0,0x53);bank_set_code=copy_code(0x4012c0,0xdf);bank_clear_code=copy_code(0x40d7c0,0x81);
 relative(init_code,0x45cd40,3,(uintptr_t)arena_reset,0x45b670);
 relative(intern_code,0x45cfa0,0x11,(uintptr_t)hash_code,0x45cd00);relative(intern_code,0x45cfa0,0xe6,(uintptr_t)debug_leaf,0x45da40);relative(intern_code,0x45cfa0,0xf2,(uintptr_t)error_leaf,0x42e660);relative(intern_code,0x45cfa0,0x26e,(uintptr_t)debug_leaf,0x45da40);relative(intern_code,0x45cfa0,0x27a,(uintptr_t)error_leaf,0x42e660);relative(intern_code,0x45cfa0,0x2f7,(uintptr_t)arena_alloc,0x45b7b0);relative(intern_code,0x45cfa0,0x31a,(uintptr_t)memcpy,0x42b0a0);
 relative(destroy_code,0x45d450,9,(uintptr_t)hash_code,0x45cd00);relative(destroy_code,0x45d450,0x1f,(uintptr_t)arena_free,0x45b8d0);relative(release_code,0x45d530,0x3b,(uintptr_t)destroy_code,0x45d450);
 relative(bank_init_code,0x4013a0,0x2c,(uintptr_t)intern_code,0x45cfa0);relative(bank_init_code,0x4013a0,0x49,(uintptr_t)vm_leaf,0x44f270);
 relative(bank_set_code,0x4012c0,0x16,(uintptr_t)atoi,0x51a945);relative(bank_set_code,0x4012c0,0x33,(uintptr_t)error_leaf,0x42e660);relative(bank_set_code,0x4012c0,0xa1,(uintptr_t)release_code,0x45d530);relative(bank_set_code,0x4012c0,0xc0,(uintptr_t)intern_code,0x45cfa0);relative(bank_set_code,0x4012c0,0xd7,(uintptr_t)notify_leaf,0x40fa80);
 relative(bank_clear_code,0x40d7c0,5,(uintptr_t)reset_leaf,0x4458a0);relative(bank_clear_code,0x40d7c0,0x4b,(uintptr_t)destroy_code,0x45d450);
 snapshot("hash",hash_code,0x3c);snapshot("table_init",init_code,0x78);snapshot("interner",intern_code,0x33d);snapshot("destroy",destroy_code,0xd7);snapshot("release",release_code,0x46);snapshot("bank_init",bank_init_code,0x53);snapshot("bank_set",bank_set_code,0xdf);snapshot("bank_clear",bank_clear_code,0x81);assert(FlushInstructionCache(GetCurrentProcess(),NULL,0));intern_string=(uint16_t(__cdecl*)(const char*,unsigned,unsigned,int))intern_code;release_string=(void(__cdecl*)(unsigned))release_code;memset(buckets,0,sizeof(buckets));((void(__cdecl*)(void))init_code)();*(void**)(image+0x14bd620-0x400000)=(void*)0x1234;}
static void set_bank(int index,const char*text,int argc){snprintf(index_text,sizeof(index_text),"%d",index);*index_ptr=index_text;*value_ptr=(char*)text;*argc_ptr=argc;((void(__cdecl*)(void))bank_set_code)();}
static void test_intern(void){uint16_t a,b,c;unsigned before;char x[321],y[321];memset(x,'x',sizeof(x));memset(y,'y',sizeof(y));x[320]=y[320]=0;a=intern_string("owner",1,6,6);assert(a&&row(a)->refs==0&&row(a)->length==6&&row(a)->users==1&&!strcmp(row(a)->data,"owner"));groups++;before=allocs;b=intern_string("owner",1,6,6);assert(a==b&&allocs==before&&row(a)->refs==0);groups++;b=intern_string("owner",2,6,6);assert(b==a&&row(a)->users==3&&row(a)->refs==1);c=intern_string("owner",0,6,6);assert(c==a&&row(a)->refs==2);groups++;before=frees;release_string(a);release_string(b);assert(frees==before&&row(a)->refs==0);release_string(c);assert(frees==before+1&&!live_bytes[a]);groups++;a=intern_string(x,0,sizeof(x),18);b=intern_string(y,0,sizeof(y),18);assert(a!=b&&row(a)->length==(sizeof(x)&255u)&&row(b)->length==(sizeof(y)&255u));c=intern_string(x,0,sizeof(x),18);assert(c==a&&row(a)->refs==1&&!memcmp(row(a)->data,x,sizeof(x)));groups++;release_string(a);release_string(c);release_string(b);a=intern_string(x,0,sizeof(x),18);assert(a&&row(a)->refs==0&&!memcmp(row(a)->data,x,sizeof(x)));release_string(a);groups++;}
static void test_bank(void){uint16_t pinned,empty,old;unsigned i,a,f,n;uint16_t saved[2048];pinned=intern_string("retained-global",1,16,6);((void(__cdecl*)(void))bank_init_code)();empty=bank[0];assert(empty&&row(empty)->refs==2047&&vm_calls==1);for(i=0;i<2048;i++)assert(bank[i]==empty);groups++;a=allocs;set_bank(7,"alpha",3);old=bank[7];assert(old!=empty&&allocs==a+1&&row(empty)->refs==2046&&!strcmp(row(old)->data,"alpha"));groups++;a=allocs;f=frees;set_bank(7,"alpha",3);assert(allocs==a&&frees==f&&bank[7]==old);groups++;events[0]=0;event_at=0;observed_old_id=old;set_bank(7,"beta",3);observed_old_id=0;assert(!strcmp(events,"FA")&&frees==f+1&&bank[7]!=old&&!live_bytes[old]);groups++;n=notifications;set_bank(1,"system",3);assert(notifications==n+1&&!strcmp(row(bank[1])->data,"system"));groups++;set_bank(7,"",3);assert(bank[7]==empty);set_bank(1,"ignored",2);assert(bank[1]==empty&&row(empty)->refs==2047);groups++;for(i=0;i<2;i++){int index=i?2048:-1;unsigned errors=failures;a=allocs;f=frees;memcpy(saved,bank,sizeof(saved));if(!setjmp(bailout)){set_bank(index,"bad",3);assert(0);}assert(failures==errors+1&&allocs==a&&frees==f&&!memcmp(saved,bank,sizeof(saved)));groups++;}a=live_bytes[pinned];((void(__cdecl*)(void))bank_clear_code)();assert(tail_calls==1&&reset_calls==1&&!live_bytes[empty]&&live_bytes[pinned]==a&&row(pinned)->users==1&&!strcmp(row(pinned)->data,"retained-global"));for(i=0;i<2048;i++)assert(!bank[i]);groups++;((void(__cdecl*)(void))bank_init_code)();assert(vm_calls==2&&bank[0]&&row(bank[0])->refs==2047&&live_bytes[pinned]==a);groups++;((void(__cdecl*)(void))bank_clear_code)();release_string(pinned);groups++;((void(__cdecl*)(void))bank_init_code)();set_bank(7,"fatal-old",3);old=bank[7];observed_old_id=old;fail_alloc=1;events[0]=0;event_at=0;{unsigned errors=failures;if(!setjmp(bailout)){set_bank(7,"fatal-new",3);assert(0);}assert(failures==errors+1&&!live_bytes[old]&&bank[7]==old&&!strcmp(events,"FX"));}groups++;/* Fatal ownership state is observed only; do not resume this native session. */}
int main(int argc,char**argv){unsigned i;assert(argc==2&&sizeof(row_t)==4&&sizeof(void*)==4);load_original(argv[1]);test_intern();test_bank();assert(groups==18);for(i=1;i<65536;i++)if(live_bytes[i])assert(i*8+live_bytes[i]<=524288);assert(VirtualFree(hash_code,0,MEM_RELEASE)&&VirtualFree(init_code,0,MEM_RELEASE)&&VirtualFree(intern_code,0,MEM_RELEASE)&&VirtualFree(destroy_code,0,MEM_RELEASE)&&VirtualFree(release_code,0,MEM_RELEASE)&&VirtualFree(bank_init_code,0,MEM_RELEASE)&&VirtualFree(bank_set_code,0,MEM_RELEASE)&&VirtualFree(bank_clear_code,0,MEM_RELEASE));free(pool);free(image);printf("PASS CONFIG_OWNER groups=%u native_config_slots=2048 empty_ref_word=2047 header_bytes=4 ref_word_bias=minus1 user_mask_dedup=PASS long_hash_collision=PASS release_before_allocate=PASS fatal_no_rollback=OBSERVED retained_global_across_bank_clear=PASS full_game_initializations=0\n",groups);return 0;}
