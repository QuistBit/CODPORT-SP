/* Original code/CSV are private runtime inputs. No original bytes are shipped. */
#include <windows.h>
#include <stdint.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <stdarg.h>
#include <setjmp.h>
#include <float.h>
#define CHECK(x) ((x)?(void)0:(fprintf(stderr,"FAIL %d %s\n",__LINE__,#x),ExitProcess(3)))
static unsigned char *image,*csv_input,*owned_source;static unsigned csv_bytes,source_bytes,groups,errors,reads,frees,executes,profile_saves,sound_queues,sets;
static uintptr_t source_lo;static const unsigned char*read_input;static jmp_buf escaped;static unsigned last_error;static int csv_length_override=-1;
struct value {char name[128],text[256];unsigned native[10];};static struct value observed_values[256];static unsigned value_count;static uint32_t saved_hash;
static unsigned char *native_begin,*native_end,*native_csv,*native_lexer,*native_probe,*native_recommend;
static void put32(void*p,uintptr_t v){unsigned x=(unsigned)v;memcpy(p,&x,4);}
static unsigned get32(const void*p){unsigned x;memcpy(&x,p,4);return x;}
static unsigned char*context(void){return(unsigned char*)(uintptr_t)get32(image+0x16d078);}
static void error_leaf(int code,const char*format,...){CHECK(code==0&&format);last_error=(unsigned)((uintptr_t)format-(uintptr_t)image+0x400000);errors++;longjmp(escaped,1);}
static void print_leaf(const char*format,...){CHECK(format);}
static void generic_forbidden(void){CHECK(0);}
static int read_leaf(const char*name,void**out){unsigned n=csv_length_override<0?csv_bytes:(unsigned)csv_length_override;CHECK(!strcmp(name,"configure.csv")&&!owned_source&&reads==frees);owned_source=malloc(n+1);CHECK(owned_source);memcpy(owned_source,read_input?read_input:csv_input,n);owned_source[n]=0;*out=owned_source;source_lo=(uintptr_t)owned_source;source_bytes=n;reads++;put32(image+0x10dba8c,1);return(int)n;}
static void free_leaf(void*p){CHECK(p==owned_source&&reads==frees+1);frees++;free(p);owned_source=NULL;/* Keep numeric interval for copied-argument checks, never dereference it. */}
static struct value*value_for(const char*name){unsigned i;for(i=0;i<value_count;i++)if(!strcmp(name,observed_values[i].name))return &observed_values[i];CHECK(value_count<256&&strlen(name)<128);strcpy(observed_values[value_count].name,name);observed_values[value_count].native[4]=128;return &observed_values[value_count++];}
static void set_leaf(const char*name,const char*text,int force){struct value*v;uintptr_t lo=source_lo,hi=lo+source_bytes+1;CHECK(force==1&&frees==reads&&executes==1);CHECK(!((uintptr_t)name>=lo&&(uintptr_t)name<hi)&&!((uintptr_t)text>=lo&&(uintptr_t)text<hi));v=value_for(name);CHECK(strlen(text)<sizeof(v->text));strcpy(v->text,text);sets++;}
static void*find_leaf(const char*name){return value_for(name)->native;}
static void add_leaf(const char*text){if(!strcmp(text,"exec configure.cfg")||!strcmp(text,"exec configure.cfg\n")){CHECK(frees==reads&&frees>=1&&!executes&&!sets);}else{CHECK(!strcmp(text,"snd_restart\n")&&profile_saves==1);sound_queues++;}}
static void execute_leaf(void){CHECK(frees==reads&&frees>=1&&!sets&&!executes&&get32(image+0x4c0590)==0);executes++;}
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

typedef int qboolean;
#define qfalse 0
#define qtrue 1
#define ERR_FATAL 0
#define CVAR_ARCHIVE 1
#define CVAR_ROM 64
typedef struct{unsigned before[4];int flags;unsigned spare[2];float value;int integer;}cvar_t;
/* GENERATED_PRIVATE_HEADER */
static C1_RecommendedHardware candidate_hardware;static cvar_t profile_cvars[5];static unsigned profile_sets,prompt_calls,checksum_acks;static int prompt_reply;
int Sys_C1RecommendedHardware(C1_RecommendedHardware*out);
static cvar_t*get_candidate(const char*n,const char*v,int flags){unsigned i;const char*names[]={"sys_cpuMHz","sys_sysMB","sys_vidMB","sys_configSum","com_recommendedSet"};CHECK(!strcmp(v,"0")&&(flags==65||flags==1));for(i=0;i<5;i++)if(!strcmp(n,names[i]))break;CHECK(i<5);return &profile_cvars[i];}
static void set_candidate(const char*n,const char*v){const char*names[]={"sys_cpuMHz","sys_sysMB","sys_vidMB","sys_configSum"};if(!strcmp(n,"com_recommendedSet")){profile_cvars[4].integer=atoi(v);return;}if(!strcmp(n,"sys_configSum")&&profile_sets!=3){profile_cvars[3].integer=atoi(v);checksum_acks++;return;}CHECK(profile_sets<4&&!strcmp(n,names[profile_sets]));if(profile_sets==0)CHECK(atof(v)==candidate_hardware.cpuMHz);if(profile_sets==1)CHECK(atoi(v)==candidate_hardware.systemMB);if(profile_sets==2)CHECK(atoi(v)==candidate_hardware.videoMB);profile_cvars[profile_sets].value=(float)atof(v);profile_cvars[profile_sets].integer=atoi(v);if(profile_sets==3){saved_hash=(unsigned)atoi(v);profile_saves++;}profile_sets++;}
static cvar_t*set2_candidate(const char*n,const char*v,int force){set_leaf(n,v,force);return(cvar_t*)find_leaf(n);}
static char*va_candidate(const char*f,...){static char out[64];va_list a;va_start(a,f);CHECK(vsnprintf(out,sizeof(out),f,a)>0);va_end(a);return out;}
#define Cvar_Set2 set2_candidate
/* GENERATED_ACTUAL_CVAR_SETTER */
#undef Cvar_Set2
#define Cvar_Get get_candidate
#define Cvar_Set set_candidate
#define Com_Error error_leaf
#define Com_Printf print_leaf
#define FS_ReadFile read_leaf
#define FS_FreeFile free_leaf
#define Cbuf_AddText add_leaf
#define Cbuf_Execute execute_leaf
#define Q_stricmp _stricmp
#define va va_candidate
/* GENERATED_ACTUAL_COMMON_CONSUMER */
int Sys_C1RecommendedHardware(C1_RecommendedHardware*out){*out=candidate_hardware;return 1;}
int Sys_C1RecommendedPrompt(int hardware){prompt_calls++;if(hardware)CHECK(profile_sets==4&&!profile_cvars[3].integer);return prompt_reply;}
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
static uint64_t digest(void){uint64_t h=UINT64_C(1469598103934665603);unsigned i;const unsigned char*p;for(i=0;i<value_count;i++){CHECK(observed_values[i].native[4]==129);for(p=(unsigned char*)observed_values[i].name;*p;p++)h=(h^*p)*UINT64_C(1099511628211);h=(h^'=')*UINT64_C(1099511628211);for(p=(unsigned char*)observed_values[i].text;*p;p++)h=(h^*p)*UINT64_C(1099511628211);h=(h^'\n')*UINT64_C(1099511628211);}return h;}
static void pipeline_tests(const char*golden_path){FILE*f=fopen(golden_path,"r");unsigned n,i;CHECK(f&&fscanf(f,"%u",&n)==1);for(i=0;i<n;i++){double cpu;int sys,vid,restart;unsigned count;unsigned long long expected;CHECK(fscanf(f,"%lf %d %d %d %u %llx",&cpu,&sys,&vid,&restart,&count,&expected)==6);reset_parser();memset(observed_values,0,sizeof(observed_values));value_count=sets=reads=frees=executes=profile_saves=sound_queues=errors=0;owned_source=NULL;memcpy(image+0x4d7738,&cpu,8);put32(image+0x4d7740,(unsigned)sys);put32(image+0x4d7744,(unsigned)vid);put32(image+0xff9e38,0);if(!setjmp(escaped)){((void(*)(int))native_recommend)(restart);}else CHECK(0);CHECK(reads==1&&frees==1&&executes==1&&profile_saves==1&&saved_hash==239067564&&sound_queues==(unsigned)restart&&value_count==count&&digest()==(uint64_t)expected);CHECK(!get32(image+0x4c0590)&&!get32(image+0x10dba8c));owned_source=NULL;groups++;}CHECK(!fclose(f));}
static void refusal_tests(void){unsigned i;const char*cases[]={"bad,sys mb,vid mb,k\n0,128,32,v\n","cpu mhz,sys mb,vid mb,k\n0,128,32\n","cpu mhz,sys mb,vid mb,k\n0,128,32,v,extra\n"};for(i=0;i<3;i++){double cpu=0;reset_parser();read_input=(const unsigned char*)cases[i];csv_length_override=(int)strlen(cases[i]);reads=frees=errors=executes=sets=profile_saves=0;owned_source=NULL;memcpy(image+0x4d7738,&cpu,8);put32(image+0x4d7740,64);put32(image+0x4d7744,0);if(!setjmp(escaped)){((void(*)(int))native_recommend)(0);CHECK(0);}CHECK(errors==1&&reads==1&&!frees&&!executes&&!sets&&!profile_saves&&owned_source);free(owned_source);owned_source=NULL;read_input=NULL;csv_length_override=-1;groups++;}reset_parser();}

static void candidate_pipeline_tests(const char*golden_path){FILE*f=fopen(golden_path,"r");unsigned n,i;CHECK(f&&fscanf(f,"%u",&n)==1);for(i=0;i<n;i++){int restart;unsigned count;unsigned long long expected;CHECK(fscanf(f,"%lf %d %d %d %u %llx",&candidate_hardware.cpuMHz,&candidate_hardware.systemMB,&candidate_hardware.videoMB,&restart,&count,&expected)==6);reset_parser();memset(observed_values,0,sizeof(observed_values));value_count=sets=reads=frees=executes=profile_saves=sound_queues=errors=profile_sets=0;owned_source=NULL;if(!setjmp(escaped)){Com_SetRecommended(restart);}else CHECK(0);CHECK(reads==1&&frees==1&&executes==1&&profile_saves==1&&profile_sets==4&&saved_hash==239067564&&sound_queues==(unsigned)restart&&value_count==count&&digest()==(uint64_t)expected);groups++;}CHECK(!fclose(f));}
static void candidate_cells(void){unsigned i;const char*cases[]={"a,b\n","\r\n\nA,B","a\rb,c","\"a,b\",x","\"a\"\"b\",x","pre\"q,r\"post,x",",tail","\"\",x","  a , b ","\"line\nnext\",x","#literal,x"};for(i=0;i<sizeof(cases)/sizeof(cases[0]);i++){C1R_CSV csv;char t[1024];const char*p=cases[i];const char*expected;reset_parser();begin_csv("comparison");expected=next(&p,1);csv.cursor=cases[i];csv.end=cases[i]+strlen(cases[i]);csv.failed=0;C1R_Cell(&csv,1,t);CHECK(!csv.failed&&!strcmp(t,expected)&&csv.cursor==p);end_parse();groups++;}}
static void candidate_refusals(void){const char*cases[]={"bad,sys mb,vid mb,k\n0,128,32,v\n","cpu mhz,sys mb,vid mb,k\n0,128,32\n","cpu mhz,sys mb,vid mb,k\n0,128,32,v,extra\n","cpu mhz,sys mb,vid mb,k\n0,128,32,\"unclosed"};unsigned i;for(i=0;i<4;i++){reset_parser();read_input=(const unsigned char*)cases[i];csv_length_override=(int)strlen(cases[i]);reads=frees=errors=executes=sets=profile_saves=profile_sets=0;owned_source=NULL;candidate_hardware.cpuMHz=0;candidate_hardware.systemMB=64;candidate_hardware.videoMB=0;if(!setjmp(escaped)){Com_SetRecommended(0);CHECK(0);}CHECK(errors==1&&reads==1&&frees==1&&!executes&&!sets&&!profile_saves&&!owned_source);read_input=NULL;csv_length_override=-1;groups++;}}

static void candidate_profile_and_startup(void){unsigned i,yes;const struct{float cpu;int sys,vid,changed;}cases[]={{900,512,128,0},{899.9f,512,128,1},{1100,512,128,0},{1100.1f,512,128,1},{1000,480,128,0},{1000,479,128,1},{1000,512,112,0},{1000,512,111,1}};for(i=0;i<8;i++)for(yes=0;yes<2;yes++){memset(profile_cvars,0,sizeof(profile_cvars));candidate_hardware.cpuMHz=1000;candidate_hardware.systemMB=512;candidate_hardware.videoMB=128;profile_cvars[0].value=cases[i].cpu;profile_cvars[1].integer=cases[i].sys;profile_cvars[2].integer=cases[i].vid;profile_sets=profile_saves=prompt_calls=checksum_acks=0;prompt_reply=(int)yes;CHECK(C1R_ProfileChanged()==(cases[i].changed&&(int)yes)&&prompt_calls==(unsigned)cases[i].changed&&profile_sets==(cases[i].changed?4u:0u));groups++;}
 for(i=0;i<4;i++){reset_parser();memset(observed_values,0,sizeof(observed_values));memset(profile_cvars,0,sizeof(profile_cvars));value_count=sets=reads=frees=executes=profile_saves=sound_queues=errors=profile_sets=prompt_calls=checksum_acks=0;owned_source=NULL;candidate_hardware.cpuMHz=1000;candidate_hardware.systemMB=256;candidate_hardware.videoMB=64;profile_cvars[0].value=1000;profile_cvars[1].integer=256;profile_cvars[2].integer=64;profile_cvars[3].integer=i==1?239067564:123;profile_cvars[4].integer=i!=0;prompt_reply=i==2;C1R_Startup();CHECK(profile_cvars[4].integer==1&&reads==(i==2?2u:1u)&&frees==reads&&executes==(unsigned)(i==0||i==2)&&prompt_calls==(unsigned)(i>=2));if(i==0||i==2)CHECK(profile_sets==4&&value_count==19);else CHECK(!profile_sets&&!value_count);CHECK(profile_cvars[3].integer==239067564);groups++;}
}
int main(int argc,char**argv){CHECK(argc==4);load_original(argv[1],argv[2]);lexer_tests();pipeline_tests(argv[3]);refusal_tests();candidate_pipeline_tests(argv[3]);candidate_cells();candidate_refusals();candidate_profile_and_startup();printf("PASS CONNECTED_RECOMMENDATION groups=%u complete_native_recommendation=1 actual_CSV_lexer_sessions=1 copied_observed_values_survive_source_free=1 production_consumer_and_forced_setter=IMPLEMENTED hardware_OS_and_CFG_executor=UNQUALIFIED original_quote_precondition=REQUIRED\n",groups);return 0;}
