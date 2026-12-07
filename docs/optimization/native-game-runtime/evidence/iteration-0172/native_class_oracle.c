/* Characterize the original ten-class init/set/step prefix, not a production
 * class runtime or a restored CG producer. Original bytes remain private. */
#define WIN32_LEAN_AND_MEAN
#include <windows.h>
#include <assert.h>
#include <stdint.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <float.h>
static float state[30],zero;
static void*setEntry;
static int finite(float x){return x==x&&x>=-FLT_MAX&&x<=FLT_MAX;}
__declspec(naked) static void originalSet(const float*p,int duration){__asm{mov eax,[esp+4]}__asm{mov ecx,[esp+8]}__asm{push ecx}__asm{call setEntry}__asm{add esp,4}__asm{ret}}
static void modelSet(float*r,const float*targets,int duration){int i;for(i=0;i<10;i++){float current=r[i*3],target=targets[i],speed;
 __asm{fld target}__asm{fsub current}__asm{fst speed}
 if(duration){__asm{fild duration}__asm{fdivr st,st(1)}__asm{fstp speed}}
 __asm{fstp st(0)}r[i*3+1]=target;r[i*3+2]=speed;
}}
static void modelStep(float*r,int delta){int i;for(i=0;i<10;i++){float current=r[i*3],target=r[i*3+1],speed=r[i*3+2],rounded;unsigned short sign,comparison;unsigned a,b;
 __asm{
  fild delta
  fld speed
  fmul st,st(1)
  fadd current
  fst rounded
  fld speed
  fcomp zero
  fnstsw ax
  mov sign,ax
  fcomp target
  fnstsw ax
  mov comparison,ax
  fstp st(0)
 }
 a=(sign>>8)&5;b=(comparison>>8)&5;r[i*3]=rounded;
 if((a==0||a==5)?!((comparison>>8)&0x41):(b==1||b==4)){r[i*3]=target;r[i*3+2]=0;}
}}
int main(int argc,char**argv){FILE*f;long bytes;unsigned char*image,*code[3];unsigned begin[]={0x445e6b,0x443f10,0x444660},end[]={0x445e90,0x4440b7,0x4449f8};unsigned fixes[3]={0},i,j,k,m,n,z,q,cases=0,finiteCases=0,held=0,initializations=0;unsigned short saved,control,after;float model[30],targets[10];uint64_t digest=1469598103934665603ull;void(__cdecl*init)(void);void(__cdecl*step)(int);
 const int durations[]={0,1,50,1000,INT_MAX,-1},deltas[]={0,1,25,50,1000,-1,INT_MAX,INT_MIN};
 assert(argc==2);f=fopen(argv[1],"rb");assert(f&&!fseek(f,0,SEEK_END));bytes=ftell(f);assert(bytes==21393408);rewind(f);image=malloc(bytes);assert(image&&fread(image,1,bytes,f)==(size_t)bytes&&!fclose(f));
 for(i=0;i<3;i++){unsigned count=end[i]-begin[i];code[i]=VirtualAlloc(NULL,count+3,MEM_COMMIT|MEM_RESERVE,PAGE_EXECUTE_READWRITE);assert(code[i]);memcpy(code[i],image+begin[i]-0x400000,count);
  if(i==2){code[i][count]=0xdd;code[i][count+1]=0xd8;code[i][count+2]=0xc3;}else code[i][count]=0xc3;
  for(z=0;z+4<=count;z++){uint32_t*p=(uint32_t*)(code[i]+z);void*target=NULL;if(*p>=0x8d4464&&*p<=0x8d44d8&&(*p&3)==0)target=state+(*p-0x8d4464)/4;else if(*p==0x55b584)target=&zero;if(target){*p=(uint32_t)(uintptr_t)target;fixes[i]++;}}
 }assert(fixes[0]==3&&fixes[1]==40&&fixes[2]==110&&FlushInstructionCache(GetCurrentProcess(),NULL,0));init=(void*)code[0];setEntry=code[1];step=(void*)code[2];__asm{fnstcw saved}
 for(i=0;i<3;i++)for(j=0;j<4;j++){
  control=(unsigned short)(0x7f|(i==1?0x200:i==2?0x300:0)|(j<<10));__asm{fninit}__asm{fldcw control}memset(state,0xcc,sizeof(state));init();for(q=0;q<10;q++)assert(state[q*3]==1&&state[q*3+1]==1&&state[q*3+2]==0);initializations++;
  for(k=0;k<4;k++)for(m=0;m<5;m++)for(n=0;n<6;n++)for(z=0;z<8;z++){
   int ok=1;for(q=0;q<10;q++){state[q*3]=k==0?0:k==1?1:k==2?(float)(q+1)/10:FLT_MAX;state[q*3+1]=state[q*3];state[q*3+2]=0;targets[q]=m==0?0:m==1?1:m==2?.5f:m==3?(q&1?.1f:.9f):(q&1?-1:FLT_MAX);}memcpy(model,state,sizeof(model));
   __asm{fninit}__asm{fldcw control}originalSet(targets,durations[n]);modelSet(model,targets,durations[n]);assert(!memcmp(state,model,sizeof(model)));step(deltas[z]);modelStep(model,deltas[z]);
   for(q=0;q<30;q++)if(!finite(state[q]))ok=0;
   if(ok){assert(!memcmp(state,model,sizeof(model)));finiteCases++;for(q=0;q<30;q++){uint32_t bits;memcpy(&bits,state+q,4);digest=(digest^bits)*1099511628211ull;}}else held++;
   __asm{fnstcw after}assert(after==control);cases++;
  }
 }__asm{fninit}__asm{fldcw saved}for(i=0;i<3;i++)VirtualFree(code[i],0,MEM_RELEASE);free(image);printf("PASS %u original class vector cases finite=%u held_nonfinite=%u digest=%016llx init=%u 10classes/12CW; signed delta,zero-duration,strict overshoot; CG producer not executed\n",cases,finiteCases,held,digest,initializations);return 0;
}
