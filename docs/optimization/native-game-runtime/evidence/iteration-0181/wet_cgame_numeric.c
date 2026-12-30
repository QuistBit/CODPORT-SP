/* Original unmodified CG sound worker: only its command214 projection is
 * qualified here. Other original commands are observed, not implemented. */
#define WIN32_LEAN_AND_MEAN
#include <windows.h>
#include <assert.h>
#include <stdint.h>
#include <stdio.h>
#include <string.h>
#include <stdlib.h>
#include "q_shared.h"
#include "bg_public.h"
#include "bg_cod1_shock_dynamic.h"
static void*entry;static float expectedWet;static const char*expectedRoom;static int submissions,classes,others;static c1swResource_t portResource;static float portFactor;static char portRoom[16];static unsigned short postControl;
static int __cdecl observe(int command,...){va_list ap;va_start(ap,command);
 if(command==214){const char*room=va_arg(ap,const char*);uint32_t bits=va_arg(ap,uint32_t);float wet;int ms=va_arg(ap,int);memcpy(&wet,&bits,4);assert(!ms&&!strcmp(room,expectedRoom)&&!memcmp(&wet,&expectedWet,4));submissions++;}
 else if(command==213){classes++;__asm{fldcw postControl}assert(C1SX_RoomWet(&portResource,portFactor,portRoom,&expectedWet));expectedRoom=portRoom;}else {assert(command==190||command==192||command==193);others++;}
 va_end(ap);return 0;}
__declspec(naked) static void original(void*p,int elapsed,int duration){__asm{mov eax,[esp+4]}__asm{mov ecx,[esp+8]}__asm{mov edx,[esp+12]}__asm{push edx}__asm{push ecx}__asm{call entry}__asm{add esp,8}__asm{ret}}
static float factor(int elapsed,int duration,int in,int out,int delay){int n,d;float f;int remaining=(int)((unsigned)out+(unsigned)delay-(unsigned)elapsed+(unsigned)duration);if(remaining<out){n=remaining;d=out;}else if(elapsed<in){n=elapsed;d=in;}else return 1;__asm{fild n}__asm{fidiv d}__asm{fstp f}return f<0?0:f;}
int main(int argc,char**argv){HMODULE module;void(__cdecl*link)(int(__cdecl*)(int,...));unsigned char resource[124];const char*neutral;unsigned cw,e,w,t,d,r,change,cases=0;uint64_t digest=1469598103934665603ull;unsigned short saved,control,after;const float wets[]={0,.25f,1};const int times[]={0,1,249,250,450,500,2000,2050,4549,4550,4600},delays[]={0,2000,-10};const char*rooms[]={"underwater","room"};
 assert(argc==2);module=LoadLibraryA(argv[1]);assert(module);entry=(unsigned char*)module+0x21960;link=(void*)GetProcAddress(module,"dllEntry");assert(link);link(observe);neutral=(char*)module+0x54414;assert(strlen(neutral)<16);__asm{fnstcw saved}
 for(cw=0;cw<12;cw++){control=(unsigned short)(0x7f|(cw/4==1?0x200:cw/4==2?0x300:0)|((cw%4)<<10));for(change=0;change<2;change++)for(e=0;e<2;e++)for(w=0;w<3;w++)for(d=0;d<3;d++)for(t=0;t<11;t++)for(r=0;r<2;r++){
  int enable=(int)e,in=250,out=2500,loop=1500,end=-3000;float wet=wets[w],f;uint32_t bits;unsigned i;memset(resource,0,sizeof(resource));memcpy(resource+0x14,&enable,4);memcpy(resource+0x18,&in,4);memcpy(resource+0x1c,&out,4);memcpy(resource+0x20,&wet,4);strcpy((char*)resource+0x24,rooms[r]);memcpy(resource+0x5c,delays+d,4);memcpy(resource+0x60,&loop,4);memcpy(resource+0x64,&end,4);for(i=0;i<10;i++){float one=1;memcpy(resource+0x34+4*i,&one,4);}
  __asm{fninit}__asm{fldcw control}f=e?factor(times[t],50,in,out,delays[d]):0;
  if(f>0){expectedRoom=rooms[r];__asm{fld wet}__asm{fmul f}__asm{fstp expectedWet}}else{expectedRoom=neutral;expectedWet=0;}
  memset(&portResource,0,sizeof(portResource));portResource.sound_enabled=enable;portResource.fade_in=in;portResource.fade_out=out;portResource.mod_end=delays[d];portResource.wet=wet;strcpy(portResource.room,rooms[r]);for(i=0;i<10;i++)portResource.targets[i]=1;{float targets[10];assert(C1SX_TargetsFactor(&portResource,times[t],50,targets,&portFactor));}postControl=change?(unsigned short)(control^0x400):control;submissions=classes=0;original(resource,times[t],50);assert(submissions==1&&classes==1);__asm{fnstcw after}assert(after==postControl);memcpy(&bits,&expectedWet,4);digest=(digest^bits)*1099511628211ull;digest=(digest^(f>0))*1099511628211ull;cases++;
 }}__asm{fninit}__asm{fldcw saved}printf("PASS %u production CG214 projections/12preCW/2class-boundary-CW digest=%016llx neutral=%s; factor-times-wet/zero-wet positive-factor room/disabled-neutral/duration0; class observer optionally changes CW; production room multiplication happens after that boundary; loop/provider behavior unaccepted\n",cases,digest,neutral);assert(FreeLibrary(module));return 0;}
