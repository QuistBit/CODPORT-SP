/* Original code/CSV are private runtime inputs. No original bytes are shipped. */
#include <windows.h>
#include <stdint.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <stdarg.h>
#include <setjmp.h>
#define CHECK(x) ((x)?(void)0:(fprintf(stderr,"FAIL %d %s\n",__LINE__,#x),ExitProcess(3)))
static unsigned char *image,*csv_input,*owned_source;static unsigned csv_bytes,source_bytes,groups,errors,reads,frees,executes,profile_saves,sound_queues,sets;
static uintptr_t source_lo;static const unsigned char*read_input;static jmp_buf escaped;static unsigned last_error;static int csv_length_override=-1;
struct value {char name[128],text[256];unsigned native[10];};static struct value values[256];static unsigned value_count;static uint32_t saved_hash;
static unsigned char *native_begin,*native_end,*native_csv,*native_lexer,*native_probe,*native_recommend;
static void put32(void*p,uintptr_t v){unsigned x=(unsigned)v;memcpy(p,&x,4);}
static unsigned get32(const void*p){unsigned x;memcpy(&x,p,4);return x;}
static unsigned char*context(void){return(unsigned char*)(uintptr_t)get32(image+0x16d078);}
static void error_leaf(int code,const char*format,...){CHECK(code==0&&format);last_error=(unsigned)((const unsigned char*)format-image+0x400000);errors++;longjmp(escaped,1);}
static void print_leaf(const char*format,...){CHECK(format);}
static void generic_forbidden(void){CHECK(0);}
static int read_leaf(const char*name,void**out){unsigned n=csv_length_override<0?csv_bytes:(unsigned)csv_length_override;CHECK(!strcmp(name,"configure.csv")&&!owned_source&&!reads);owned_source=malloc(n+1);CHECK(owned_source);memcpy(owned_source,read_input?read_input:csv_input,n);owned_source[n]=0;*out=owned_source;source_lo=(uintptr_t)owned_source;source_bytes=n;reads++;put32(image+0x10dba8c,1);return(int)n;}
static void free_leaf(void*p){CHECK(p==owned_source&&reads==1&&!frees);frees++;free(p);owned_source=NULL;/* Keep numeric interval for copied-argument checks, never dereference it. */}
static struct value*value_for(const char*name){unsigned i;for(i=0;i<value_count;i++)if(!strcmp(name,values[i].name))return &values[i];CHECK(value_count<256&&strlen(name)<128);strcpy(values[value_count].name,name);values[value_count].native[4]=128;return &values[value_count++];}
static void set_leaf(const char*name,const char*text,int force){struct value*v;uintptr_t lo=source_lo,hi=lo+source_bytes+1;CHECK(force==1&&frees==1&&executes==1);CHECK(!((uintptr_t)name>=lo&&(uintptr_t)name<hi)&&!((uintptr_t)text>=lo&&(uintptr_t)text<hi));v=value_for(name);CHECK(strlen(text)<sizeof(v->text));strcpy(v->text,text);sets++;}
static void*find_leaf(const char*name){return value_for(name)->native;}
static void add_leaf(const char*text){if(!strcmp(text,"exec configure.cfg")){CHECK(frees==1&&!executes&&!sets);}else{CHECK(!strcmp(text,"snd_restart\n")&&profile_saves==1);sound_queues++;}}
static void execute_leaf(void){CHECK(frees==1&&!sets&&!executes&&get32(image+0x4c0590)==0);executes++;}
static void profile_leaf(unsigned hash){CHECK(executes==1&&sets==value_count&&!profile_saves);saved_hash=hash;profile_saves++;}
static void __fastcall cookie_leaf(unsigned cookie){CHECK(cookie==get32(image+0x163940));}
__declspec(naked)static void native_set(void){__asm{push eax
 push dword ptr[esp+12]
 push dword ptr[esp+12]
 call set_leaf
 add esp,12
 ret}}
__declspec(naked)static void native_add(void){__asm{push eax
 call add_leaf
 add esp,4
 ret}}
static uintptr_t external(unsigned va){switch(va){case 0x42e660:return(uintptr_t)error_leaf;case 0x42e300:return(uintptr_t)print_leaf;case 0x51aa00:return(uintptr_t)strncpy;case 0x43f6a0:return(uintptr_t)generic_forbidden;case 0x423430:return(uintptr_t)read_leaf;case 0x52ab6f:return(uintptr_t)_stricmp;case 0x51b60e:return(uintptr_t)atof;case 0x51a945:return(uintptr_t)atoi;case 0x51b768:return(uintptr_t)free_leaf;case 0x4209d0:return(uintptr_t)native_add;case 0x420ea0:return(uintptr_t)execute_leaf;case 0x431cf0:return(uintptr_t)native_set;case 0x431920:return(uintptr_t)find_leaf;case 0x451640:return(uintptr_t)profile_leaf;case 0x523cd9:return(uintptr_t)cookie_leaf;default:CHECK(0);return 0;}}
/* GENERATED_NATIVE_LOADER */
static void reset_parser(void){put32(image+0x4c0590,0);put32(image+0x16d078,(uintptr_t)(image+0x168ab8));memset(image+0x168ab8,0,0x45c*16);}
static void begin_csv(const char*name){((void(*)(const char*))native_begin)(name);put32(context()+0x40c,1);}
static const char*next(const char**p,int lines){return((const char*(*)(const char**,int))native_lexer)(p,lines);}
static void end_parse(void){((void(*)(void))native_end)();}
static void lexer_tests(void){unsigned i;const char*p;const char*t;const char*cases[]={"a,b\n","\r\n\nA,B","a\rb,c","\"a,b\",x","\"a\"\"b\",x","pre\"q,r\"post,x",",tail","\"\",x","  a , b ","\"line\nnext\",x","#literal,x"};const char*first[]={"a","A","ab","a,b","a\"b","preq,rpost","","","  a ","line\nnext","#literal"};for(i=0;i<sizeof(cases)/sizeof(cases[0]);i++){reset_parser();begin_csv("fixture");p=cases[i];CHECK(!strcmp(next(&p,1),first[i]));CHECK(get32(context()+0x414)==1&&get32(context()+0x418)==(unsigned)(uintptr_t)cases[i]&&get32(context()+0x400)==1);end_parse();CHECK(!get32(image+0x4c0590));groups++;}
 reset_parser();begin_csv("EOL");p="\nA";t=p;CHECK(!next(&p,0)[0]&&p==t);CHECK(!strcmp(next(&p,1),"A")&&!p);CHECK(!next(&p,1)[0]&&!p);end_parse();groups++;
 reset_parser();begin_csv("outer");p="outer,";t=next(&p,1);begin_csv("inner");p="inner,";CHECK(!strcmp(next(&p,1),"inner")&&!strcmp(t,"outer"));end_parse();CHECK(!strcmp((char*)context(),"outer"));end_parse();groups++;
 {char long_field[1300];memset(long_field,'x',sizeof(long_field));long_field[1290]=',';long_field[1291]='z';long_field[1292]=0;reset_parser();begin_csv("long");p=long_field;CHECK(strlen(next(&p,1))==1023&&p==long_field+1291&&!strcmp(next(&p,0),"z")&&!p);end_parse();groups++;}
 reset_parser();errors=0;if(!setjmp(escaped)){end_parse();CHECK(0);}CHECK(errors==1);groups++;
 reset_parser();for(i=0;i<15;i++)begin_csv("nested");CHECK(get32(image+0x4c0590)==15);errors=0;if(!setjmp(escaped)){begin_csv("overflow");CHECK(0);}CHECK(errors==1&&get32(image+0x4c0590)==15);for(i=0;i<15;i++)end_parse();groups++;
}
static uint64_t digest(void){uint64_t h=UINT64_C(1469598103934665603);unsigned i;const unsigned char*p;for(i=0;i<value_count;i++){CHECK(values[i].native[4]==129);for(p=(unsigned char*)values[i].name;*p;p++)h=(h^*p)*UINT64_C(1099511628211);h=(h^'=')*UINT64_C(1099511628211);for(p=(unsigned char*)values[i].text;*p;p++)h=(h^*p)*UINT64_C(1099511628211);h=(h^'\n')*UINT64_C(1099511628211);}return h;}
static void pipeline_tests(const char*golden_path){FILE*f=fopen(golden_path,"r");unsigned n,i;CHECK(f&&fscanf(f,"%u",&n)==1);for(i=0;i<n;i++){double cpu;int sys,vid,restart;unsigned count;unsigned long long expected;CHECK(fscanf(f,"%lf %d %d %d %u %llx",&cpu,&sys,&vid,&restart,&count,&expected)==6);reset_parser();memset(values,0,sizeof(values));value_count=sets=reads=frees=executes=profile_saves=sound_queues=errors=0;owned_source=NULL;memcpy(image+0x4d7738,&cpu,8);put32(image+0x4d7740,(unsigned)sys);put32(image+0x4d7744,(unsigned)vid);put32(image+0xff9e38,0);if(!setjmp(escaped)){((void(*)(int))native_recommend)(restart);}else CHECK(0);CHECK(reads==1&&frees==1&&executes==1&&profile_saves==1&&saved_hash==239067564&&sound_queues==(unsigned)restart&&value_count==count&&digest()==(uint64_t)expected);CHECK(!get32(image+0x4c0590)&&!get32(image+0x10dba8c));owned_source=NULL;groups++;}CHECK(!fclose(f));}
static void refusal_tests(void){unsigned i;const char*cases[]={"bad,sys mb,vid mb,k\n0,128,32,v\n","cpu mhz,sys mb,vid mb,k\n0,128,32\n","cpu mhz,sys mb,vid mb,k\n0,128,32,v,extra\n"};for(i=0;i<3;i++){double cpu=0;reset_parser();read_input=(const unsigned char*)cases[i];csv_length_override=(int)strlen(cases[i]);reads=frees=errors=executes=sets=profile_saves=0;owned_source=NULL;memcpy(image+0x4d7738,&cpu,8);put32(image+0x4d7740,64);put32(image+0x4d7744,0);if(!setjmp(escaped)){((void(*)(int))native_recommend)(0);CHECK(0);}CHECK(errors==1&&reads==1&&!frees&&!executes&&!sets&&!profile_saves&&owned_source);free(owned_source);owned_source=NULL;read_input=NULL;csv_length_override=-1;groups++;}reset_parser();}
int main(int argc,char**argv){CHECK(argc==4);load_original(argv[1],argv[2]);lexer_tests();pipeline_tests(argv[3]);refusal_tests();printf("PASS CSV_PIPELINE groups=%u complete_native_recommendation=1 actual_CSV_lexer_sessions=1 copied_values_survive_source_free=1 real_hardware_and_CFG_executor=UNQUALIFIED original_quote_precondition=REQUIRED\n",groups);return 0;}
