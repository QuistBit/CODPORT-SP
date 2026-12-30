#include <windows.h>
#include <stdio.h>
#include <stdlib.h>
#include <stdint.h>
#include <string.h>
#define CHECK(x) ((x)?(void)0:(fprintf(stderr,"FAIL %d %s\n",__LINE__,#x),ExitProcess(3)))
typedef struct Node{struct Node*next;unsigned id;void*dir;int localized,language;}Node;
static Node*head;static void*code,*predicate;static unsigned groups;
static struct{unsigned char pad[32];int integer;}ignore_cv,language_cv;static void*ignore_owner=&ignore_cv,*language_owner=&language_cv;
static unsigned eligible(Node*n){unsigned result;__asm {
 mov ecx,n
 call predicate
 mov result,eax
 }return result;}
static void insert(Node*n){__asm {
 mov edx,n
 call code
 }}
static void expect(const char*s){Node*n=head;unsigned count=0;while(*s){CHECK(n&&n->id==(unsigned char)*s);n=n->next;s++;CHECK(++count<16);}CHECK(!n);groups++;}
int main(int argc,char**argv){unsigned char raw[55],*loaded;FILE*f;unsigned i;Node n[10];uintptr_t p=(uintptr_t)&head;CHECK(argc==2&&sizeof(Node)==20&&sizeof(p)==4);f=fopen(argv[1],"rb");CHECK(f&&!fseek(f,0x248b0,SEEK_SET)&&fread(raw,1,55,f)==55&&!fclose(f));code=VirtualAlloc(NULL,55,MEM_COMMIT|MEM_RESERVE,PAGE_EXECUTE_READWRITE);CHECK(code);memcpy(code,raw,55);loaded=code;for(i=0;i<2;i++){unsigned off=i?50:6;unsigned old;memcpy(&old,loaded+off,4);CHECK(old==0x13f9e3c);memcpy(loaded+off,&p,4);}CHECK(FlushInstructionCache(GetCurrentProcess(),code,55));memset(n,0,sizeof(n));for(i=0;i<10;i++){n[i].id='A'+i;n[i].language=(int)i;}insert(&n[0]);expect("A");n[1].localized=1;insert(&n[1]);expect("AB");n[2].localized=1;insert(&n[2]);expect("ACB");insert(&n[3]);expect("DACB");n[4].localized=1;insert(&n[4]);expect("DAECB");insert(&n[5]);expect("FDAECB");head=NULL;n[6].localized=1;insert(&n[6]);expect("G");n[7].localized=1;insert(&n[7]);expect("GH");insert(&n[8]);expect("IGH");n[9].localized=1;insert(&n[9]);expect("IJGH");{unsigned char bytes[49],*b;uintptr_t ip=(uintptr_t)&ignore_owner,lp=(uintptr_t)&language_owner;f=fopen(argv[1],"rb");CHECK(f&&!fseek(f,0x21910,SEEK_SET)&&fread(bytes,1,49,f)==49&&!fclose(f));predicate=VirtualAlloc(NULL,49,MEM_COMMIT|MEM_RESERVE,PAGE_EXECUTE_READWRITE);CHECK(predicate);memcpy(predicate,bytes,49);b=predicate;CHECK(*(unsigned*)(b+9)==0x14dba84&&*(unsigned*)(b+31)==0x14bd624);memcpy(b+9,&ip,4);memcpy(b+31,&lp,4);CHECK(FlushInstructionCache(GetCurrentProcess(),predicate,49));n[0].localized=0;ignore_cv.integer=1;language_cv.integer=2;CHECK(eligible(&n[0])==1);groups++;ignore_cv.integer=0;CHECK(eligible(&n[0])==1);groups++;n[0].localized=1;n[0].language=2;CHECK(eligible(&n[0])==1);groups++;n[0].language=1;CHECK(eligible(&n[0])==0);groups++;n[0].language=2;ignore_cv.integer=1;CHECK(eligible(&n[0])==0);groups++;ignore_cv.integer=0;language_cv.integer=13;n[0].language=13;CHECK(eligible(&n[0])==1);groups++;ignore_cv.integer=-1;CHECK(eligible(&n[0])==0);groups++;ignore_cv.integer=0;language_cv.integer=-1;n[0].language=-1;CHECK(eligible(&n[0])==1);groups++;n[0].language=0;f=fopen("predicate-loaded.private.bin","wb");CHECK(f&&fwrite(predicate,1,49,f)==49&&!fclose(f));CHECK(VirtualFree(predicate,0,MEM_RELEASE));}for(i=0;i<10;i++)CHECK(n[i].id=='A'+i&&n[i].language==(int)i);f=fopen("insert-loaded.private.bin","wb");CHECK(f&&fwrite(code,1,55,f)==55&&!fclose(f));CHECK(VirtualFree(code,0,MEM_RELEASE));printf("PASS NATIVE_PATH groups=%u complete_native_insert_and_eligibility=1 metadata_untouched=1 full_mount_and_locale=UNQUALIFIED\n",groups);return 0;}
