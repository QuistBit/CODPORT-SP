#include "game/q_shared.h"
#include "qcommon/qcommon.h"
#include <windows.h>
#include <stdint.h>
#include <stdio.h>
#include <stdlib.h>
#include <setjmp.h>
#define CHECK(x) do{if(!(x)){fprintf(stderr,"FAIL %u %s\n",__LINE__,#x);exit(2);}}while(0)
static unsigned char *image;static void*native_builder,*native_wrapper,*native_exists;static char fs_gamedir[MAX_OSPATH]="mod";
static cvar_t home;static cvar_t*fs_homepath=&home;static struct{int unused;const char*string;}native_home;
static jmp_buf error_env;static int error_active,error_code;static char error_text[128],opened_path[MAX_OSPATH];static unsigned groups,baseline_differences,ownership_difference,opens,closes,cookie_checks;
static uint32_t get32(void*p){uint32_t x;memcpy(&x,p,4);return x;}
static void put32(void*p,uintptr_t x){uint32_t n=(uint32_t)x;memcpy(p,&n,4);}
void QDECL Com_Printf(const char*fmt,...){CHECK(fmt);}
void QDECL Com_Error(int code,const char*fmt,...){CHECK(error_active);error_code=code;if((unsigned char)*fmt==0x15)fmt++;strcpy(error_text,fmt);longjmp(error_env,1);}
static FILE*__cdecl recorded_open(const char*path,const char*mode){CHECK(!strcmp(mode,"rb"));strcpy(opened_path,path);opens++;return fopen(path,mode);}
static int __cdecl recorded_close(FILE*f){CHECK(f);closes++;return fclose(f);}
static void __fastcall checked_cookie(unsigned cookie){CHECK(cookie==0x3175a911u);cookie_checks++;}
/* GENERATED_PRODUCTION_PATH */
/* GENERATED_CONTROL_PATH */
static uintptr_t external(unsigned a){switch(a){case 0x42e660:return(uintptr_t)Com_Error;case 0x51bdfd:return(uintptr_t)recorded_open;case 0x51c43b:return(uintptr_t)recorded_close;case 0x523cd9:return(uintptr_t)checked_cookie;default:CHECK(0);return 0;}}
/* GENERATED_NATIVE_LOADER */
static void invoke_native(const char*base,const char*game,const char*file,char*output,int soft,int wrapper){
 if(wrapper){__asm{
  push base
  mov eax,output
  mov ecx,file
  mov edx,game
  call native_wrapper
  add esp,4
 }}else{__asm{
  push soft
  push output
  push file
  push game
  mov eax,base
  call native_builder
  add esp,16
 }}
}
typedef struct{unsigned char before[16];char out[MAX_OSPATH];unsigned char after[16];}Guarded;
static void check_guards(const Guarded*b){unsigned i;for(i=0;i<16;i++)CHECK(b->before[i]==0xa5&&b->after[i]==0xa5);}
static void run(const char*base,const char*game,const char*file,int soft){Guarded candidate,original,wrapper;unsigned mode;int failed[3]={0};size_t total=strlen(base)+strlen(game&&*game?game:fs_gamedir)+strlen(file)+2;memset(&candidate,0xa5,sizeof(candidate));memset(&original,0xa5,sizeof(original));memset(&wrapper,0xa5,sizeof(wrapper));
 for(mode=0;mode<3;mode++){Guarded*b=mode==0?&candidate:mode==1?&original:&wrapper;error_code=-1;error_text[0]=0;error_active=1;if(!setjmp(error_env)){if(!mode)FS_BuildOSPathInto(base,game,file,b->out,soft?qtrue:qfalse);else invoke_native(base,game,file,b->out,soft,mode==2);}else failed[mode]=1;error_active=0;check_guards(b);CHECK(failed[mode]==(total>=MAX_OSPATH&&(!soft||mode==2)));if(failed[mode])CHECK(error_code==0&&!strcmp(error_text,"FS_BuildOSPath: os path length exceeded\n"));}
 CHECK(!memcmp(&candidate,&original,sizeof(candidate)));if(!soft||total<MAX_OSPATH)CHECK(!memcmp(&candidate,&wrapper,sizeof(candidate)));
 if(total<MAX_OSPATH)CHECK(!strcmp(candidate.out,Control_BuildOSPath(base,game,file)));
 else{const char*control=Control_BuildOSPath(base,game,file);CHECK(*control);baseline_differences++;}
 groups++;
}
static void independence(void){char cand[4][MAX_OSPATH],orig[4][MAX_OSPATH];const char*first=NULL;unsigned i;for(i=0;i<4;i++){char file[16];snprintf(file,sizeof(file),"file%u.cfg",i);FS_BuildOSPathInto("C:/root","mod",file,cand[i],qfalse);invoke_native("C:/root","mod",file,orig[i],0,0);if(!i)first=Control_BuildOSPath("C:/root","mod",file);else Control_BuildOSPath("C:/root","mod",file);}for(i=0;i<4;i++){char expected[MAX_OSPATH];snprintf(expected,sizeof(expected),"C:/root\\mod\\file%u.cfg",i);CHECK(!strcmp(cand[i],expected)&&!strcmp(orig[i],expected));}CHECK(strcmp(first,cand[0]));ownership_difference++;groups++;}
static void exists_case(const char*filename,int expected){int got;char candidate_path[MAX_OSPATH];unsigned old_open=opens,old_close=closes;FS_BuildOSPathInto(home.string,filename,"",candidate_path,qfalse);candidate_path[strlen(candidate_path)-1]=0;CHECK(FS_SV_FileExists(filename)==expected);__asm{
 mov ecx,filename
 call native_exists
 mov got,eax
 }CHECK(got==expected&&!strcmp(candidate_path,opened_path)&&opens==old_open+1&&closes==old_close+(unsigned)expected);groups++;}
int main(int argc,char**argv){const char*bases[]={"","C:/root","C:\\root\\","\\\\server\\share"};const char*games[]={NULL,"","main","mod/child"};const char*files[]={"","config.cfg","one/two\\three.cfg","/leading//tail/","name:part"};unsigned b,g,f,n,part,soft;char longpart[300];FILE*fp;char real[MAX_OSPATH];CHECK(argc==3);load_original(argv[1]);strcpy((char*)image+0x10d3840,fs_gamedir);put32(image+0x163940,0x3175a911u);native_home.string=home.string=argv[2];put32(image+0x10dfbc0,(uintptr_t)&native_home);
 for(b=0;b<4;b++)for(g=0;g<4;g++)for(f=0;f<5;f++)run(bases[b],games[g],files[f],0);
 for(n=254;n<=257;n++)for(part=0;part<2;part++)for(soft=0;soft<2;soft++){unsigned length=n-4;memset(longpart,'a',length);longpart[length]=0;run(part?"r":longpart,"g",part?longpart:"r",(int)soft);}
 independence();snprintf(real,sizeof(real),"%s/existing.pk3",argv[2]);fp=fopen(real,"wb");CHECK(fp&&fwrite("x",1,1,fp)==1&&!fclose(fp));exists_case("existing.pk3",1);exists_case("missing.pk3",0);exists_case("sub/absent.pk3",0);CHECK(cookie_checks==3&&baseline_differences==8&&ownership_difference==1);CHECK(!remove(real));printf("PASS path_groups=%u normal=80 bounds=16 baseline_bound_differences=%u baseline_ring_difference=%u candidate_mismatches=0 caller_output=256 native_functions=3 provider_real_open=3 cookie_checks=%u\n",groups,baseline_differences,ownership_difference,cookie_checks);return 0;}
