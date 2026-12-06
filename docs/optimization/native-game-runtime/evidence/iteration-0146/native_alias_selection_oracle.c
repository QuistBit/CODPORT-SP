/* Authored contract oracle. Original executable bytes are read privately at run time.
 * Lookup and TLS acquisition are authored leaves; actual selector and CRT RNG execute. */
#define WIN32_LEAN_AND_MEAN
#include <windows.h>
#include <assert.h>
#include <stdint.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
typedef struct { uint32_t v[17]; } Row;
static Row rows[66],model[66];
static void *lookupResult,*bank[2],*selector,*randomBlock;
static float weightLimit=32768.0f;
static __declspec(thread) uint32_t threadData[16];
static unsigned calls,refCalls;
static uint32_t refSeed;
__declspec(naked) static void lookup(void){__asm{mov eax,lookupResult} __asm{ret}}
static void* __cdecl getThread(void){++calls;return threadData;}
static void* span(const unsigned char*image,uint32_t a,uint32_t b){unsigned char*p=VirtualAlloc(NULL,b-a,MEM_COMMIT|MEM_RESERVE,PAGE_EXECUTE_READWRITE);assert(p);memcpy(p,image+a-0x400000,b-a);return p;}
static void absolute(void*p,uint32_t base,uint32_t operand,uint32_t expected,void*target){uint32_t *v=(uint32_t*)((char*)p+operand-base);assert(*v==expected);*v=(uint32_t)(uintptr_t)target;}
static void relative(void*p,uint32_t base,uint32_t instruction,uint32_t expected,void*target){unsigned char*q=(unsigned char*)p+instruction-base;assert(*q==0xe8&&instruction+5+*(int32_t*)(q+1)==expected);*(uint32_t*)(q+1)=(uint32_t)((uintptr_t)target-(uintptr_t)(q+5));}
static unsigned native(unsigned n,unsigned short cw){unsigned result;void*fn=selector;lookupResult=n?&rows[n]:NULL;bank[1]=&rows[1];
 __asm{fninit} __asm{fldcw cw}
 __asm{push 1} __asm{mov ecx,1234h} __asm{call fn} __asm{add esp,4} __asm{mov result,eax}
 return result?(unsigned)(((Row*)(uintptr_t)result)-rows):0;
}
static unsigned draw(void){++refCalls;refSeed=refSeed*214013u+2531011u;return (refSeed>>16)&32767u;}
static float sum32(float a,float b){float roundedSum;__asm{fld a} __asm{fadd b} __asm{fstp roundedSum} return roundedSum;}
static int choose(float weight,float sum,unsigned r){int ir=(int)r;unsigned short status;
 __asm{fild ir} __asm{fmul sum} __asm{fld weight} __asm{fmul weightLimit} __asm{fcompp} __asm{fnstsw ax} __asm{mov status,ax}
 return !(status&0x4100);
}
static unsigned reference(unsigned n,unsigned short cw){unsigned selected=n,i,count=1;int32_t maximum;float sum;
 __asm{fninit} __asm{fldcw cw}
 if(!n)return 0;maximum=(int32_t)model[n].v[4];memcpy(&sum,&model[n].v[15],4);
 for(i=n;i>1;){float weight;--i;if(model[i].v[0]!=model[selected].v[0])break;++count;memcpy(&weight,&model[i].v[15],4);sum=sum32(sum,weight);if(choose(weight,sum,draw()))selected=i;if(maximum<(int32_t)model[i].v[4])maximum=(int32_t)model[i].v[4];}
 if(count>2&&maximum==(int32_t)model[selected].v[4]){sum=0;for(i=n;i>n-count;--i)if((int32_t)model[i].v[4]!=maximum){float weight;memcpy(&weight,&model[i].v[15],4);sum=sum32(sum,weight);if(choose(weight,sum,draw()))selected=i;}}
 model[selected].v[4]=(uint32_t)maximum+1u;return selected;
}
int main(int argc,char**argv){FILE*f;unsigned char*image;long size;unsigned pc,rc,k,n,t,done=0,twoPass=0;uint64_t digest=1469598103934665603ull;unsigned short saved;
 assert(argc==2);f=fopen(argv[1],"rb");assert(f&&!fseek(f,0,SEEK_END));size=ftell(f);assert(size==21393408);rewind(f);image=malloc(size);assert(image&&fread(image,1,size,f)==(size_t)size&&!fclose(f));
 selector=span(image,0x42ccc0,0x42cdbb);randomBlock=span(image,0x51b5ec,0x51b60e);
 relative(selector,0x42ccc0,0x42cccb,0x42b5e0,(void*)(uintptr_t)lookup);relative(selector,0x42ccc0,0x42cd1e,0x51b5ec,randomBlock);relative(selector,0x42ccc0,0x42cd82,0x51b5ec,randomBlock);
 absolute(selector,0x42ccc0,0x42ccf4,0x886aa0,bank);absolute(selector,0x42ccc0,0x42cd53,0x886aa0,bank);absolute(selector,0x42ccc0,0x42cd34,0x55b6a4,&weightLimit);absolute(selector,0x42ccc0,0x42cd97,0x55b6a4,&weightLimit);
 relative(randomBlock,0x51b5ec,0x51b5ec,0x51f7a9,(void*)(uintptr_t)getThread);assert(FlushInstructionCache(GetCurrentProcess(),NULL,0));__asm{fnstcw saved}
 /* Strict threshold: two equal weights and draw 16384 retain the last row.
  * Invert the LCG so the first real CRT draw is exactly the requested value. */
 {unsigned inverse=1,j,r;for(j=0;j<5;++j)inverse*=2u-214013u*inverse;
 for(r=16383;r<=16384;++r){float one=1.0f;unsigned a;memset(rows,0,sizeof rows);rows[1].v[0]=rows[2].v[0]=0x1234;memcpy(&rows[1].v[15],&one,4);memcpy(&rows[2].v[15],&one,4);threadData[5]=inverse*((r<<16)-2531011u);calls=0;a=native(2,0x27f);assert(a==(r==16383?1u:2u)&&calls==1);}}
 for(pc=0;pc<3;++pc)for(rc=0;rc<4;++rc)for(k=0;k<15;++k){const unsigned counts[]={0,1,2,3,7,64,3,7,7,7,7,7,7,7,7};unsigned short cw=(unsigned short)(0x7f|(pc==1?0x200:pc==2?0x300:0)|(rc<<10));n=counts[k];memset(rows,0,sizeof rows);memset(threadData,0,sizeof threadData);threadData[5]=refSeed=0x9e3779b9u^(k*0x1020304u);calls=refCalls=0;
  for(t=1;t<=n;++t){float w=(float)(t%5+1)*.125f;uint32_t counter=0;rows[t].v[0]=0x1234;
   if(k==6)w=0;if(k==7)w=t==3?1.0f:0;if(k==8)w=t==4?1e20f:1e-20f;if(k==9)counter=t==n?100:99;if(k==10)counter=0x7fffffffu;if(k==11)counter=t&1?0xffffffffu:0;if(k==12)counter=t==2?10:4;if(k==13&&t<4)rows[t].v[0]=0x4321;if(k==14)w=t==7?16777216.0f:1.0f;
   memcpy(&rows[t].v[15],&w,4);rows[t].v[4]=counter;
  }
  memcpy(model,rows,sizeof rows);
  for(t=0;t<40;++t){unsigned a,b,oldCalls=calls;unsigned short actual;a=native(n,cw);__asm{fnstcw actual}assert(actual==cw);b=reference(n,cw);assert(a==b&&calls==refCalls&&threadData[5]==refSeed&&!memcmp(rows,model,sizeof rows));if(calls-oldCalls>n)++twoPass;if(k==0||k==1)assert(calls==0);if(k==2)assert(calls==(t+1));digest^=(uint64_t)a+((uint64_t)calls<<32);digest*=1099511628211ull;++done;}
 }
 __asm{fninit} __asm{fldcw saved} assert(VirtualFree(selector,0,MEM_RELEASE)&&VirtualFree(randomBlock,0,MEM_RELEASE));free(image);printf("PASS %u original selector/reference comparisons; 12 CW; second-pass calls=%u; digest=%016llx\n",done,twoPass,(unsigned long long)digest);return 0;
}
