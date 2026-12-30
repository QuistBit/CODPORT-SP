/* Actual registration/current/VM metadata/strict parser/S_RegisterSound and
 * loaded owner bodies; authored VFS/PCM loader/platform/outer CG state leaves. */
#include "snd_cod1_native_alias.h"
#define main inherited_main
#include "cod1_loaded_owner_test.c"
#undef main
#include <stdarg.h>
clientActive_t cl;
cvar_t *com_developer=&testVolume;
#include "vm_local.h"
static vm_t module;
vm_t *cgvm=&module,*currentVM;
#include "vm_invocation.inc"
int com_errorEntered;
static int arguments[2]={CG_INIT,0},fault,reads,registrations,resetAtLoad,failLoad,invalidateAtLoad;
static gameState_t cgState;
static const char normalTable[]="name,file,channel,loop,type\nloop,a.wav,weapon,looping,loaded\nshot,b.wav,auto,nonlooping,loaded\n";
static const char*table=normalTable;
static void fault_now(void){
 int f=fault;if(f<1||f>4)return;fault=0;
 if(f==1){vmInvocation_t parent=vmCurrentInvocation;int a[2]={99,0};uint64_t c=VM_Cod1InvocationEnter(cgvm,a);VM_Cod1InvocationLeave(&parent,c);}
 if(f==2)cl.serverId++;
 if(f==3)cl.gameState.stringData[cl.gameState.stringOffsets[CS_SOUNDS+1]]='X';
 if(f==4)S_Cod1NativeAliasClear();
}
int FS_GetFileList(const char*p,const char*e,char*out,int size){assert(!strcmp(p,"soundaliases")&&!strcmp(e,".csv")&&size>16);memset(out,0,size);memcpy(out,"test.csv",9);return 1;}
int FS_ReadFile(const char*path,void**out){size_t n=strlen(table);assert(!strcmp(path,"soundaliases/test.csv"));++reads;*out=malloc(n);assert(*out);memcpy(*out,table,n);fault_now();return (int)n;}
void FS_FreeFile(void*p){free(p);}
int FS_FOpenFileRead(const char*p,fileHandle_t*f,qboolean unique){(void)unique;assert(!strcmp(p,"sound/a.wav")||!strcmp(p,"sound/b.wav"));*f=1;return 10;}
void FS_FCloseFile(fileHandle_t f){assert(f==1);}
sfx_t*S_FindName(const char*name){int i;++registrations;
 if(resetAtLoad&&registrations==resetAtLoad)S_Cod1NativeAliasClear();
 if(invalidateAtLoad&&registrations==invalidateAtLoad)assert(S_Cod1LoadedInvalidate(s_knownSfx+3));
 for(i=1;i<snd.s_numSfx;i++)if(!strcmp(name,s_knownSfx[i].soundName))return s_knownSfx+i;
 assert(snd.s_numSfx<MAX_SFX);i=snd.s_numSfx++;strcpy(s_knownSfx[i].soundName,name);if(failLoad)s_knownSfx[i].defaultSound=1;return s_knownSfx+i;
}
#include "register_sound.inc"
#include "snd_cod1_native_alias.inc"
#include "cl_cod1_native_sound_resource.inc"
static int dispatch(int operation,...){va_list ap;const c1nrRequest_t*r;int ok;assert(operation==C1NR_SYSCALL);va_start(ap,operation);r=va_arg(ap,const c1nrRequest_t*);va_end(ap);ok=CL_Cod1NativeSoundRegister(r);if(fault==5){fault=0;cgState.stringData[cgState.stringOffsets[CS_SOUNDS+1]]='Y';}return ok;}
static int(*syscall)(int,...)=dispatch;
#include "resource_trap.inc"
static const char*CG_ConfigString(int index){assert(index>=0&&index<MAX_CONFIGSTRINGS);return cgState.stringData+cgState.stringOffsets[index];}
#include "cg_cod1_native_sound_resource.inc"
static void config(int index,const char*s){size_t n=strlen(s)+1;assert(cl.gameState.dataCount+(int)n<MAX_GAMESTATE_CHARS);cl.gameState.stringOffsets[index]=cl.gameState.dataCount;memcpy(cl.gameState.stringData+cl.gameState.dataCount,s,n);cl.gameState.dataCount+=(int)n;}
static void setup(void){char marker[64];base();S_Cod1NativeAliasClear();memset(&cl,0,sizeof(cl));cl.gameState.dataCount=1;cl.serverId=7;cls.state=CA_LOADING;com_errorEntered=0;currentVM=cgvm;module.dllHandle=(void*)1;module.entryPoint=(void*)2;VM_Cod1InvocationAbort();VM_Cod1InvocationAssign(cgvm);VM_Cod1InvocationEnter(cgvm,arguments);
 C1NS_Marker(marker,77,7,9);config(CS_SOUNDS,marker);config(CS_SOUNDS+1,"loop");config(CS_SOUNDS+2,"shot");config(CS_SERVERINFO,"\\mapname\\training");cgState=cl.gameState;fault=reads=registrations=resetAtLoad=failLoad=invalidateAtLoad=0;table=normalTable;
}
int main(void){int groups=0,n;uint64_t resource;SNARow*row;c1nrRequest_t request;
 assert(!inherited_main());
 setup();assert(CG_Cod1NativeSoundBank()&&CG_Cod1NativeSoundRegister(1));row=snaRows[1];assert(row&&row->loop&&row->plan.count==1&&row->plan.variants[0].native_channel==2&&row->resources[0]&&loads==1&&!draws);++groups;
 n=reads;assert(CG_Cod1NativeSoundRegister(1)&&snaRows[1]==row&&reads==n&&loads==1&&!draws);++groups;
 assert(CG_Cod1NativeSoundRegister(2)&&!snaRows[2]->loop&&snaRows[2]->plan.variants[0].native_channel==0&&loads==2&&!draws);++groups;
 resource=snaRows[1]->resources[0];S_Cod1LoadedLoaded(&s_knownSfx[row->handles[0]]);assert(CG_Cod1NativeSoundRegister(1)&&snaRows[1]->resources[0]!=resource);++groups;
 setup();fault=1;assert(!CG_Cod1NativeSoundRegister(1)&&!snaRows[1]&&!loads&&!draws);++groups;
 setup();fault=2;assert(!CG_Cod1NativeSoundRegister(1)&&!snaRows[1]&&!loads);++groups;
 setup();fault=3;assert(!CG_Cod1NativeSoundRegister(1)&&!snaRows[1]&&!loads);++groups;
 setup();fault=4;assert(!CG_Cod1NativeSoundRegister(1)&&!snaRows[1]&&!loads);++groups;
 setup();resetAtLoad=1;assert(!CG_Cod1NativeSoundRegister(1)&&!snaRows[1]&&loads==1);++groups;
 setup();fault=5;assert(!CG_Cod1NativeSoundRegister(1)&&snaRows[1]);++groups;
 setup();currentVM=NULL;assert(!CG_Cod1NativeSoundRegister(1)&&!reads&&!loads);++groups;
 setup();config(CS_SOUNDS+7,"foreign/path.wav");cgState=cl.gameState;assert(!CG_Cod1NativeSoundRegister(1)&&!reads);++groups;
 setup();memset(&request,0,sizeof(request));request.version=1;request.bytes=sizeof(request);request.index=1;strcpy(request.marker,CG_ConfigString(CS_SOUNDS));strcpy(request.alias,"shot");assert(!CL_Cod1NativeSoundRegister(&request)&&!reads);++groups;
 setup();failLoad=1;assert(!CG_Cod1NativeSoundRegister(1)&&!snaRows[1]);++groups;
 setup();assert(CG_Cod1NativeSoundRegister(1));S_Cod1LoadedCacheReset();assert(!snaRows[1]);assert(!CG_Cod1NativeSoundRegister(1)&&!snaRows[1]&&!draws);++groups;
 setup();table="name,sequence,file,channel,loop,type\nloop,1,a.wav,weapon,looping,loaded\nloop,2,b.wav,weapon,looping,loaded\n";assert(CG_Cod1NativeSoundRegister(1)&&snaRows[1]->plan.count==2&&loads==2&&!draws);++groups;
 setup();table="name,sequence,file,channel,loop,type\nloop,1,a.wav,weapon,looping,loaded\nloop,2,b.wav,weapon,looping,loaded\n";invalidateAtLoad=2;assert(!CG_Cod1NativeSoundRegister(1)&&!snaRows[1]&&loads==2&&!draws);++groups;
 setup();table="name,file,channel,loop,type,masterslave\nloop,a.wav,weapon,looping,loaded,0.5\nshot,b.wav,auto,nonlooping,loaded,0.5\n";assert(!CG_Cod1NativeSoundRegister(1)&&!CG_Cod1NativeSoundRegister(2)&&!loads&&!draws);++groups;

 /* Source facts are bound at actual loader-cookie issuance, not resampling. */
 setup();assert(CG_Cod1NativeSoundRegister(1));row=snaRows[1];{C1PCMSource source,poison;int h=row->handles[0];uint64_t cookie=row->resources[0];
 assert(S_Cod1LoadedSource(h,cookie,&source)&&source.samples==5&&source.rate==22050&&source.bits==16&&source.data_bytes==10);assert(!memcmp(&source,row->sources,sizeof(source)));++groups;
 memset(&poison,0xa5,sizeof(poison));source=poison;assert(!S_Cod1LoadedSource(h,cookie+1,&source)&&!memcmp(&source,&poison,sizeof(source))&&!S_Cod1LoadedSource(h,0,&source)&&!S_Cod1LoadedSource(h,cookie,NULL));++groups;
 s_knownSfx[h].cod1Source.rate=44100;assert(!S_Cod1LoadedSource(h,cookie,&source)&&!CG_Cod1NativeSoundRegister(1)&&snaRows[1]==row);++groups;
 s_knownSfx[h].cod1Source.rate=22050;assert(S_Cod1LoadedSource(h,cookie,&source)&&SNA_Resources(row));++groups;
 S_Cod1LoadedLoaded(s_knownSfx+h);assert(!S_Cod1LoadedSource(h,cookie,&source)&&CG_Cod1NativeSoundRegister(1));row=snaRows[1];cookie=row->resources[0];assert(S_Cod1LoadedSource(h,cookie,&source));++groups;
 assert(S_Cod1LoadedInvalidate(s_knownSfx+h)&&!S_Cod1LoadedSource(h,cookie,&source));++groups;
 memset(&s_knownSfx[h].cod1Source,0,sizeof(source));S_Cod1LoadedLoaded(s_knownSfx+h);assert(!S_Cod1LoadedSource(h,S_Cod1LoadedResource(h),&source)&&!CG_Cod1NativeSoundRegister(1));++groups;
 S_Cod1LoadedCacheReset();assert(!S_Cod1LoadedSource(h,cookie,&source));++groups;}
 S_Cod1NativeAliasClear();printf("PASS %d actual CGAME/ENGINE native resource groups; actual parser/cache/VM metadata, authored VFS/PCM loader leaves\n",groups);return 0;
}
