/* Native instruction bytes are private runtime input, not distributed. */
#include <windows.h>
#include <stdio.h>
#include <stdint.h>
#include <stdlib.h>
#include <string.h>
#include "../game/q_shared.h"
#include "qcommon.h"
#define CHECK(x) ((x)?(void)0:(fprintf(stderr,"FAIL %s:%d %s\n",__FILE__,__LINE__,#x),ExitProcess(3)))
static unsigned groups,command_count,executions;
static char commands[80][256],trace[4096];
static unsigned char *image,*parse_code,*safe_code,*token_code,*compare_code,*set_code,*startup_code;
static cvar_t probe_value;static char cv_text[256];
static int native_exists=1,legacy_exists=-1;
static cvar_t fs_game_value;static cvar_t *fs_gamedirvar=&fs_game_value;static char lastValidGame[32]="base";
int FS_ReadFile(const char *p,void **o){CHECK(!o);if(!strcmp(p,"config.cfg"))return native_exists;CHECK(!strcmp(p,"wolfconfig.cfg"));return legacy_exists;}
void Cbuf_AddText(const char *s){CHECK(command_count<80&&strlen(s)<256);strcpy(commands[command_count++],s);strcat(trace,s);}
void Cbuf_Execute(void){executions++;strcpy(cv_text,"config_value");}
void Cvar_Set(const char*n,const char*v){CHECK(!strcmp(n,"probe"));strcpy(cv_text,v);}
cvar_t *Cvar_Get(const char*n,const char*v,int flags){(void)v;(void)flags;CHECK(!strcmp(n,"probe"));return &probe_value;}
void QDECL Com_Printf(const char*f,...){(void)f;}
void QDECL Com_Error(int code,const char*f,...){(void)code;fprintf(stderr,"unexpected %s\n",f);ExitProcess(70);}
/* ACTUAL_PORT_FUNCTIONS */
static void reset_queue(void){command_count=executions=0;trace[0]=0;}
static void put32(unsigned char*p,uintptr_t v){unsigned x=(unsigned)v;memcpy(p,&x,4);}
static void relative(unsigned char*p,unsigned base,unsigned off,unsigned target,void *dest){int32_t old;CHECK(p[off]==0xe8);memcpy(&old,p+off+1,4);CHECK(base+off+5+old==target);put32(p+off+1,(uintptr_t)dest-(uintptr_t)(p+off+5));}
static unsigned rebase(unsigned char*p,unsigned size,unsigned target){unsigned i,n=0,v;for(i=0;i+4<=size;i++){memcpy(&v,p+i,4);if(v==target){put32(p+i,(uintptr_t)(image+target-0x400000));i+=3;n++;}}return n;}
static unsigned char*load_code(unsigned start,unsigned size,const char*name){FILE*f;unsigned char*p=VirtualAlloc(NULL,size+1,MEM_COMMIT|MEM_RESERVE,PAGE_EXECUTE_READWRITE);CHECK(p);memcpy(p,image+start-0x400000,size);p[size]=0xc3;(void)name;f=NULL;(void)f;return p;}
__declspec(naked)static void call_parse(char *text){__asm{mov eax,[esp+4]
 jmp dword ptr[parse_code]}}
__declspec(naked)static void native_add(void){__asm{push eax
 call Cbuf_AddText
 add esp,4
 ret}}
static int *native_count(void){return(int*)(image+0x10e55a0);}
static char **native_lines(void){return(char**)(image+0x10e4420);}
static int *native_latch(void){return(int*)(image+0xff9e20);}
static void load_original(const char*path){FILE*f=fopen(path,"rb");unsigned i;unsigned globals[]={0x14e4420,0x14e55a0,0x885db8,0x8838b8,0x883cb8,0x54ed00,0x556aec,0x556adc,0x13f9e20};unsigned expected[]={2,1,1,1,0,2,1,1,1};CHECK(f);image=malloc(21393408);CHECK(image&&fread(image,1,21393408,f)==21393408&&!fclose(f));parse_code=load_code(0x42ea30,0x43,"parse");safe_code=load_code(0x42ea80,0x98,"safe");token_code=load_code(0x421260,0x153,"tokenizer");compare_code=load_code(0x4406f0,0x53,"compare");set_code=load_code(0x42eb20,0xb,"setter");startup_code=load_code(0x42ff07,64,"startup");
 CHECK(rebase(parse_code,0x43,0x14e4420)==2&&rebase(parse_code,0x43,0x14e55a0)==2);
 for(i=0;i<sizeof(globals)/sizeof(globals[0]);i++)CHECK(rebase(safe_code,0x98,globals[i])==expected[i]);
 CHECK(rebase(token_code,0x153,0x885db8)==3&&rebase(token_code,0x153,0x8838b8)==2&&rebase(token_code,0x153,0x883cb8)==1);
 CHECK(rebase(set_code,0xb,0x13f9e20)==1);relative(safe_code,0x42ea80,0x19,0x421260,token_code);relative(safe_code,0x42ea80,0x48,0x4406f0,compare_code);relative(safe_code,0x42ea80,0x6c,0x4406f0,compare_code);
 for(i=0;i<5;i++){unsigned off[]={1,11,21,31,50},v;memcpy(&v,startup_code+off[i],4);CHECK(v>=0x550000&&v<0x560000);CHECK(rebase(startup_code,64,v)==1);relative(startup_code,0x42ff07,off[i]+4,0x4209d0,native_add);}relative(startup_code,0x42ff07,40,0x42ea80,safe_code);relative(startup_code,0x42ff07,59,0x420ea0,Cbuf_Execute);
 CHECK(FlushInstructionCache(GetCurrentProcess(),NULL,0));
 {const char*names[]={"parse.private.bin","safe.private.bin","tokenizer.private.bin","compare.private.bin","setter.private.bin","startup.private.bin"};unsigned char*ptrs[]={parse_code,safe_code,token_code,compare_code,set_code,startup_code};unsigned sizes[]={0x43,0x98,0x153,0x53,0xb,64};for(i=0;i<6;i++){f=fopen(names[i],"wb");CHECK(f&&fwrite(ptrs[i],1,sizes[i],f)==sizes[i]&&!fclose(f));}}
}
static int run_native_safe(void){return((int(*)(void))safe_code)();}
static void compare_scan(const char*text,unsigned repeats){char a[4096],b[4096];unsigned i,j;CHECK(strlen(text)<sizeof(a));strcpy(a,text);strcpy(b,text);*native_latch()=0;call_parse(a);Com_ParseCommandLine(b);CHECK(*native_count()==com_numConsoleLines&&!memcmp(a,b,strlen(text)+1));for(i=0;i<repeats;i++){int n=run_native_safe(),p=Com_SafeMode();CHECK(n==p&&*native_latch()==0);for(j=0;j<(unsigned)*native_count();j++)CHECK(!strcmp(native_lines()[j],com_consoleLines[j]));}groups++;}
static void scan_tests(void){unsigned i;char many[4096];const char*cases[]={"","safe"," SAFE trailing","cvar_restart","CVAR_RESTART ignored","set probe safe","unsafe","safeish","//safe","/*safe*/ ordinary","/*comment*/safe","\"safe\" extra","\"safe extra\"","safe//tail","safe/*tail*/","+safe+safe+set probe x","+cvar_restart+SAFE+map training","set probe early\nsafe\nset probe late","safe;map training","\"unfinished","/* unfinished","\t\rsafe","set probe \"a+safe\"","set probe \"a\nsafe\""};for(i=0;i<sizeof(cases)/sizeof(cases[0]);i++)compare_scan(cases[i],4);many[0]=0;for(i=0;i<40;i++)strcat(many,"+ordinary");strcat(many,"+safe");compare_scan(many,3);CHECK(*native_count()==32);*native_latch()=1;call_parse(many);CHECK(run_native_safe()==1&&run_native_safe()==1&&*native_latch()==1);Com_ParseCommandLine(many);CHECK(!Com_SafeMode());groups++;*native_latch()=0;((void(*)(void))set_code)();CHECK(*native_latch()==1&&run_native_safe()==1);groups++;}
static void startup_tests(void){unsigned i;for(i=0;i<3;i++){char a[64],b[64];const char*in=i==0?"set probe early":i==1?"+safe+set probe early":"+cvar_restart+set probe early";strcpy(a,in);strcpy(b,in);*native_latch()=0;call_parse(a);reset_queue();((void(*)(void))startup_code)();CHECK(command_count==4u+(i!=0)&&executions==1);CHECK(!strcmp(commands[2],"exec config.cfg\n")&&!strcmp(commands[3],"exec autoexec.cfg\n"));if(i)CHECK(!strcmp(commands[4],"exec safemode.cfg\n"));Com_ParseCommandLine(b);reset_queue();port_startup();CHECK(command_count==4u+(i!=0)&&executions==1&&!strcmp(commands[2],"exec config.cfg\n"));if(i)CHECK(!strcmp(commands[4],"exec safemode.cfg\n"));groups++;}
 for(i=0;i<3;i++){char a[]="+safe+set probe commandline";Com_ParseCommandLine(a);reset_queue();native_exists=i==0?0:-1;legacy_exists=i==2?0:-1;Com_StartupVariable(NULL);CHECK(!strcmp(cv_text,"commandline"));port_startup();CHECK(!strcmp(cv_text,"config_value"));Com_StartupVariable(NULL);CHECK(!strcmp(cv_text,"commandline")&&(probe_value.flags&CVAR_USER_CREATED));CHECK(!strcmp(commands[2],i==2?"exec wolfconfig.cfg\n":"exec config.cfg\n")&&!strcmp(commands[4],"exec safemode.cfg\n"));reset_queue();CHECK(!Com_AddStartupCommands());CHECK(!strcmp(trace,"set probe commandline\n"));groups++;}
 for(i=0;i<4;i++){char a[]="+safe+set probe x";Com_ParseCommandLine(a);reset_queue();fs_game_value.string=i==0?"base":"mod";if(i==2)CHECK(Com_SafeMode());*native_latch()=0;port_restart_selection();CHECK(command_count==(i==2?1u:0u));groups++;}
}
int main(int argc,char**argv){CHECK(argc==2);load_original(argv[1]);scan_tests();startup_tests();printf("PASS SAFE_POLICY groups=%u complete_native_parse_scan_tokenizer=1 first_match_consumed=1 commandline_startup_order=1 FS_restart_gate_retained=1 Windows_latch_port=UNIMPLEMENTED recommended_policy=UNQUALIFIED\n",groups);return 0;}
