#include "game/q_shared.h"
#include "qcommon/qcommon.h"
#include <windows.h>
#include <stdint.h>
#include <stdio.h>
#include <stdlib.h>
#include <setjmp.h>
#define CHECK(x) do{if(!(x)){fprintf(stderr,"FAIL %u %s\n",__LINE__,#x);exit(2);}}while(0)
/* GENERATED_LIMIT */
static int fs_numServerPaks,fs_serverPaks[MAX_SEARCH_PATHS],fs_numServerReferencedPaks,fs_serverReferencedPaks[MAX_SEARCH_PATHS];static char*fs_serverPakNames[MAX_SEARCH_PATHS],*fs_serverReferencedPakNames[MAX_SEARCH_PATHS];
static unsigned char*image;static void*native_loaded_clear,*native_referenced_clear,*native_quit;static unsigned backend,kind,live[2],frees[2],allocs[2],event_mode,trap_active,expected_loaded,expected_referenced,groups;static char events[256];static jmp_buf quit_env;static qboolean com_errorEntered;
typedef struct{void*p;unsigned owner,kind;}Allocation;static Allocation ledger[4096];static unsigned allocation_count;
static uint32_t get32(void*p){uint32_t x;memcpy(&x,p,4);return x;}
static void put32(void*p,uintptr_t x){uint32_t n=(uint32_t)x;memcpy(p,&n,4);}
void*Z_Malloc(int n){void*p=calloc(1,n?n:1);CHECK(p&&allocation_count<4096);ledger[allocation_count].p=p;ledger[allocation_count].owner=backend;ledger[allocation_count++].kind=kind;live[backend]++;allocs[backend]++;return p;}
void Z_Free(void*p){unsigned i;CHECK(p);for(i=0;i<allocation_count;i++)if(ledger[i].p==p){CHECK(ledger[i].owner==backend&&live[backend]);if(event_mode){size_t n=strlen(events);events[n]=ledger[i].kind?'R':'L';events[n+1]=0;}ledger[i].p=NULL;free(p);live[backend]--;frees[backend]++;return;}CHECK(0);}
char*CopyString(const char*s){char*p=Z_Malloc((int)strlen(s)+1);strcpy(p,s);return p;}
void QDECL Com_Printf(const char*fmt,...){CHECK(fmt);}
void QDECL Com_Error(int code,const char*fmt,...){(void)code;(void)fmt;CHECK(0);}
static void assert_retained(void){CHECK((backend?get32(image+0x10d7944):(unsigned)fs_numServerPaks)==expected_loaded);CHECK((backend?get32(image+0x10dfaa4):(unsigned)fs_numServerReferencedPaks)==expected_referenced);}
void SV_Shutdown(char*message){CHECK(message);assert_retained();}
void CL_Shutdown(void){assert_retained();}
void Com_Shutdown(void){assert_retained();}
void FS_Shutdown(qboolean closemfp){CHECK(closemfp==qtrue);assert_retained();strcat(events,"F");}
void Sys_Quit(void){CHECK(trap_active);strcat(events,"X");longjmp(quit_env,1);}
/* GENERATED_PRODUCTION_CLEANUP */
static void stage(void){assert_retained();}
static void bad_api(void){CHECK(0);}
static uintptr_t external(unsigned a){switch(a){case 0x51b768:return(uintptr_t)Z_Free;case 0x40f270:return(uintptr_t)stage;case 0x44c970:return(uintptr_t)SV_Shutdown;case 0x42abf0:return(uintptr_t)stage;case 0x430990:return(uintptr_t)stage;case 0x425880:return(uintptr_t)FS_Shutdown;case 0x451f20:return(uintptr_t)Sys_Quit;default:CHECK(0);return 0;}}
/* GENERATED_NATIVE_LOADER */
static void seed(unsigned which,unsigned l,unsigned r,int sparse){unsigned i;backend=which;kind=0;CHECK(!live[which]);for(i=0;i<64;i++){if(which){put32(image+0x10cf820+i*4,0);put32(image+0x10d7960+i*4,0);put32(image+0x10dbaa0+i*4,100+i);put32(image+0x10d3940+i*4,200+i);}else{fs_serverPakNames[i]=fs_serverReferencedPakNames[i]=NULL;fs_serverPaks[i]=100+(int)i;fs_serverReferencedPaks[i]=200+(int)i;}}for(i=0;i<l;i++){char name[32];char*p=NULL;snprintf(name,sizeof(name),"loaded%u",i);if(!sparse||i!=1)p=CopyString(name);if(which)put32(image+0x10cf820+i*4,(uintptr_t)p);else fs_serverPakNames[i]=p;}kind=1;for(i=0;i<r;i++){char name[32];char*p=NULL;snprintf(name,sizeof(name),"referenced%u",i);if(!sparse||i!=2)p=CopyString(name);if(which)put32(image+0x10d7960+i*4,(uintptr_t)p);else fs_serverReferencedPakNames[i]=p;}if(which){put32(image+0x10d7944,l);put32(image+0x10dfaa4,r);}else{fs_numServerPaks=(int)l;fs_numServerReferencedPaks=(int)r;}expected_loaded=l;expected_referenced=r;}
static void run(unsigned l,unsigned r,int recursive,int sparse){char native_events[256];unsigned which,i;for(which=0;which<2;which++){seed(which,l,r,sparse);events[0]=0;event_mode=1;trap_active=1;com_errorEntered=recursive?qtrue:qfalse;put32(image+0x10e55d8,(uintptr_t)recursive);put32(image+0xff9e38,0);put32(image+0x4d7c58,0);put32(image+0x10e43f4,0);if(!setjmp(quit_env)){if(which)((void(__cdecl*)(void))native_quit)();else Com_Quit_f();}trap_active=0;event_mode=0;if(!recursive){CHECK(!live[which]);if(which)CHECK(!get32(image+0x10d7944)&&!get32(image+0x10dfaa4));else CHECK(!fs_numServerPaks&&!fs_numServerReferencedPaks);}else{assert_retained();if(which){((void(__cdecl*)(void))native_loaded_clear)();((void(__cdecl*)(void))native_referenced_clear)();}else FS_ClearServerPakMetadata();CHECK(!live[which]);}for(i=0;i<64;i++){CHECK((which?get32(image+0x10cf820+i*4):(uintptr_t)fs_serverPakNames[i])==0);CHECK((which?get32(image+0x10d7960+i*4):(uintptr_t)fs_serverReferencedPakNames[i])==0);CHECK((which?get32(image+0x10dbaa0+i*4):(unsigned)fs_serverPaks[i])==100+i);CHECK((which?get32(image+0x10d3940+i*4):(unsigned)fs_serverReferencedPaks[i])==200+i);}if(which){CHECK(!strcmp(events,native_events));}else strcpy(native_events,events);}CHECK(allocs[0]==allocs[1]&&frees[0]==frees[1]);groups++;}
int main(int argc,char**argv){unsigned l,r;CHECK(argc==2);load_original(argv[1]);put32(image+0x133244,(uintptr_t)bad_api);put32(image+0x1332cc,(uintptr_t)bad_api);for(l=0;l<=3;l++)for(r=0;r<=2;r++)run(l,r,0,0);run(3,4,0,1);run(2,2,1,0);run(0,0,1,0);CHECK(!live[0]&&!live[1]);printf("PASS quit_cleanup_groups=%u allocations_per_backend=%u frees_per_backend=%u live=0 normal_order=FS_then_loaded_then_referenced_then_exit recursive_exit=preserved native_functions=3\n",groups,allocs[0],frees[0]);return 0;}
