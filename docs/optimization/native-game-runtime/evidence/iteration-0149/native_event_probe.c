/* Authored diagnostic: original event producer/cursor bytes are read privately.
 * CG position preparation and event effects are authored observational leaves. */
#define WIN32_LEAN_AND_MEAN
#include <windows.h>
#include <assert.h>
#include <stdint.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
static void *producer,*cursor;static uint32_t levelTime;
static unsigned char *expectedCent;static unsigned calls,prepared,codes[8],parameters[8];
static uint32_t u32(const unsigned char*p,unsigned off){uint32_t x;memcpy(&x,p+off,4);return x;}
static void put32(unsigned char*p,unsigned off,uint32_t x){memcpy(p+off,&x,4);}
static void __cdecl observe(unsigned code,unsigned char*cent){assert(cent==expectedCent&&calls<8);codes[calls]=code;parameters[calls]=cent[4];++calls;}
__declspec(naked) static void handler(void){__asm{pushad} __asm{push eax} __asm{push edi} __asm{call observe} __asm{add esp,8} __asm{popad} __asm{ret}}
static void __cdecl prepare(void*cent){assert(cent==expectedCent);++prepared;}
static unsigned char*readFile(const char*path){FILE*f=fopen(path,"rb");long n;unsigned char*p;assert(f&&!fseek(f,0,SEEK_END));n=ftell(f);assert(n>1024);rewind(f);p=malloc(n);assert(p&&fread(p,1,n,f)==(size_t)n&&!fclose(f));return p;}
static void*span(const unsigned char*file,uint32_t a,uint32_t b){const IMAGE_DOS_HEADER*dos=(const IMAGE_DOS_HEADER*)file;const IMAGE_NT_HEADERS32*nt=(const IMAGE_NT_HEADERS32*)(file+dos->e_lfanew);const IMAGE_SECTION_HEADER*s=IMAGE_FIRST_SECTION(nt);unsigned i;uint32_t rva=a-nt->OptionalHeader.ImageBase;unsigned char*out;
 assert(dos->e_magic==IMAGE_DOS_SIGNATURE&&nt->Signature==IMAGE_NT_SIGNATURE);for(i=0;i<nt->FileHeader.NumberOfSections;i++)if(s[i].VirtualAddress<=rva&&rva+b-a<=s[i].VirtualAddress+s[i].SizeOfRawData)break;assert(i<nt->FileHeader.NumberOfSections);out=VirtualAlloc(NULL,b-a,MEM_COMMIT|MEM_RESERVE,PAGE_EXECUTE_READWRITE);assert(out);memcpy(out,file+s[i].PointerToRawData+rva-s[i].VirtualAddress,b-a);return out;
}
static void absolute(void*p,uint32_t base,uint32_t at,uint32_t expected,void*target){uint32_t*v=(uint32_t*)((char*)p+at-base);assert(*v==expected);*v=(uint32_t)(uintptr_t)target;}
static void relative(void*p,uint32_t base,uint32_t at,uint32_t expected,void*target){unsigned char*q=(unsigned char*)p+at-base;assert(*q==0xe8&&at+5+*(int32_t*)(q+1)==expected);*(uint32_t*)(q+1)=(uint32_t)((uintptr_t)target-(uintptr_t)(q+5));}
static void emit(unsigned char*entity,uint32_t event,uint32_t parm){void*fn=producer;__asm{push parm} __asm{push event} __asm{mov eax,entity} __asm{call fn} __asm{add esp,8}}
static void consume(unsigned char*cent){void*fn=cursor;expectedCent=cent;calls=prepared=0;__asm{push esi} __asm{mov esi,cent} __asm{call fn} __asm{pop esi}}
int main(int argc,char**argv){unsigned char *g,*cg;unsigned clientMode,k,j,producerCases=0,cursorCases=0;uint64_t digest=1469598103934665603ull;const uint32_t seqs[]={0,1,3,4,5,255,256,257,0x7fffffffu,0x80000000u,0xfffffffeu,0xffffffffu};
 assert(argc==3);g=readFile(argv[1]);cg=readFile(argv[2]);producer=span(g,0x20046610,0x20046699);cursor=span(cg,0x300177a0,0x30017893);
 absolute(producer,0x20046610,0x20046658,0x202db258,&levelTime);absolute(producer,0x20046610,0x2004668d,0x202db258,&levelTime);
 relative(cursor,0x300177a0,0x300177c1,0x30016450,(void*)(uintptr_t)prepare);relative(cursor,0x300177a0,0x30017832,0x30016450,(void*)(uintptr_t)prepare);relative(cursor,0x300177a0,0x300177d3,0x300169e0,(void*)(uintptr_t)handler);relative(cursor,0x300177a0,0x3001786d,0x300169e0,(void*)(uintptr_t)handler);assert(FlushInstructionCache(GetCurrentProcess(),NULL,0));
 for(clientMode=0;clientMode<2;clientMode++)for(k=0;k<12;k++)for(j=0;j<4;j++){
  unsigned char entity[0x150],before[0x150],client[0x98],cb[0x98];uint32_t sequence=seqs[k],code=j==0?0:0xacu+j*256u,parm=j==3?0xffffffffu:13+j*256u,slot=sequence&3u;
  memset(entity,0xa5,sizeof(entity));memset(client,0x5a,sizeof(client));put32(entity,0x104,clientMode?(uint32_t)(uintptr_t)client:0);put32(entity,0x84,sequence);put32(client,0x74,sequence);memcpy(before,entity,sizeof(entity));memcpy(cb,client,sizeof(client));levelTime=seqs[(k+j)%12];
  emit(entity,code,parm);put32(before,0x100,levelTime);
  if(clientMode){put32(cb,0x78+slot*4,code&255u);put32(cb,0x88+slot*4,parm&255u);put32(cb,0x74,sequence+1u);}else{before[0x88+slot]=(unsigned char)code;before[0x8c+slot]=(unsigned char)parm;put32(before,0x84,sequence+1u);}
  assert(!memcmp(entity,before,sizeof(entity))&&!memcmp(client,cb,sizeof(client)));digest^=u32(entity,0x100);digest*=1099511628211ull;++producerCases;
 }
 for(k=0;k<12;k++)for(j=0;j<12;j++){
  unsigned char cent[0x150],before[0x150];uint32_t end=seqs[k],previous=seqs[j],start=previous,i;unsigned expected=0,expectedPrepared;
  memset(cent,0x6a,sizeof(cent));cent[0]=10;cent[4]=0xf1;put32(cent,0x84,end);put32(cent,0x140,previous);for(i=0;i<4;i++){cent[0x88+i]=(unsigned char)(0xac+i);cent[0x8c+i]=(unsigned char)(13+i);}memcpy(before,cent,sizeof(cent));
  if(!end)start=0;else{if((int32_t)(end-start)<0)start=0;if((int32_t)(end-start)>4)start=end-4;if((int32_t)start<(int32_t)end)expected=end-start;}
  expectedPrepared=expected?1:0;consume(cent);assert(calls==expected&&prepared==expectedPrepared&&calls<=4);
  for(i=0;i<calls;i++){unsigned slot=(start+i)&3u;assert(codes[i]==0xac+slot&&parameters[i]==13+slot);digest^=codes[i]+((uint64_t)parameters[i]<<8);digest*=1099511628211ull;}
  put32(before,0x140,end);assert(!memcmp(cent,before,sizeof(cent)));++cursorCases;
 }
 {unsigned char cent[0x150],before[0x150];memset(cent,0,sizeof(cent));cent[0]=0xac+17;cent[4]=13;consume(cent);assert(calls==1&&prepared==1&&codes[0]==0xac&&parameters[0]==13&&u32(cent,0x140)==1);memcpy(before,cent,sizeof(cent));consume(cent);assert(!calls&&!prepared&&!memcmp(cent,before,sizeof(cent)));cursorCases+=2;}
 assert(VirtualFree(producer,0,MEM_RELEASE)&&VirtualFree(cursor,0,MEM_RELEASE));free(g);free(cg);printf("PASS producer=%u cursor=%u original event transitions digest=%016llx\n",producerCases,cursorCases,(unsigned long long)digest);return 0;
}
