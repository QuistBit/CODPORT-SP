/* Execute local pinned provider methods without embedding original bytes.
 * COM property objects and optional Miles locks are authored observers.
 * No provider initialization, device, DSP, PCM or engine lifecycle claim. */
#define WIN32_LEAN_AND_MEAN
#include <windows.h>
#include <assert.h>
#include <stdint.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
static unsigned char *image;
static void *vtable[5], **object=vtable;
static int locking, queries, enters, leaves, calls, failure, listener;
static DWORD properties[2]; static int32_t values[2];
static const unsigned char sourceGuid[16]={0x81,0x68,0xfa,0xa8,0x76,0xb4,0xd3,0x11,0xbd,0xb9,0x00,0xc0,0xf0,0x2d,0xdf,0x87};
static const unsigned char listenerGuid[16]={0x82,0x68,0xfa,0xa8,0x76,0xb4,0xd3,0x11,0xbd,0xb9,0x00,0xc0,0xf0,0x2d,0xdf,0x87};
static int __stdcall lock_query(int n){assert(n==18);queries++;return locking;}
static void __stdcall lock_enter(void){enters++;}
static void __stdcall lock_leave(void){leaves++;}
static HRESULT __stdcall property_set(void*self,const void*guid,DWORD property,void*instance,ULONG instanceBytes,void*data,ULONG bytes){
 assert(self==&object&&instance==NULL&&instanceBytes==0&&bytes==4&&calls<2);
 assert(!memcmp(guid,listener?listenerGuid:sourceGuid,16));
 properties[calls]=property;memcpy(&values[calls],data,4);calls++;
 return failure?E_FAIL:S_OK;
}
static void patch_jump(uint32_t address,void*target){unsigned char*p=image+address-0x22300000;int32_t d=(int32_t)((uintptr_t)target-(uintptr_t)(p+5));p[0]=0xe9;memcpy(p+1,&d,4);}
static void reset(int room){queries=enters=leaves=calls=0;listener=room;memset(properties,0,sizeof(properties));memset(values,0,sizeof(values));}
static float from_bits(uint32_t b){float f;memcpy(&f,&b,4);return f;}
/* Independent finite scalar law. Arithmetic deliberately uses the active
 * x87 control word, including its precision and integer rounding modes. */
static int32_t model(float wet){float one=1.0f,low=*(float*)(image+0x168d8),high=*(float*)(image+0x168e8);double epsilon=*(double*)(image+0x168f0),scale=*(double*)(image+0x168e0);unsigned short status;int64_t result;
 __asm{fld wet} __asm{fadd one} __asm{fabs} __asm{fcomp epsilon} __asm{fnstsw status}
 if((status&0x4500)==0x0100)return 0;
 if(wet<=low)return -10000;
 if(wet>=high)return 0;
 __asm{fldlg2} __asm{fld wet} __asm{fyl2x} __asm{fmul scale} __asm{fistp result}
 return (int32_t)result;
}
int main(int argc,char**argv){FILE*f;unsigned char*raw;long size;IMAGE_DOS_HEADER*dos;IMAGE_NT_HEADERS32*nt;IMAGE_SECTION_HEADER*sec;unsigned i,j,cw,n=0,cases=0,gates=0,rooms=0,nonfinite=0;unsigned short saved,control,after;uint32_t vectors[128],centers[4],roomIds[30];unsigned char sample[0xac];uint64_t digest=1469598103934665603ull;void(__stdcall*wet_entry)(void*,float);void(__stdcall*room_entry)(uint32_t);
 assert(argc==2);f=fopen(argv[1],"rb");assert(f&&!fseek(f,0,SEEK_END));size=ftell(f);assert(size==115712);rewind(f);raw=malloc(size);assert(raw&&fread(raw,1,size,f)==(size_t)size&&!fclose(f));dos=(void*)raw;nt=(void*)(raw+dos->e_lfanew);assert(dos->e_magic==IMAGE_DOS_SIGNATURE&&nt->Signature==IMAGE_NT_SIGNATURE&&nt->OptionalHeader.ImageBase==0x22300000&&nt->FileHeader.Machine==IMAGE_FILE_MACHINE_I386);
 image=VirtualAlloc((void*)0x22300000,nt->OptionalHeader.SizeOfImage,MEM_COMMIT|MEM_RESERVE,PAGE_EXECUTE_READWRITE);assert(image==(void*)0x22300000);memcpy(image,raw,nt->OptionalHeader.SizeOfHeaders);sec=IMAGE_FIRST_SECTION(nt);for(i=0;i<nt->FileHeader.NumberOfSections;i++){assert(sec[i].PointerToRawData+sec[i].SizeOfRawData<=(unsigned)size);memcpy(image+sec[i].VirtualAddress,raw+sec[i].PointerToRawData,sec[i].SizeOfRawData);}free(raw);
 patch_jump(0x22310766,lock_query);patch_jump(0x22310760,lock_enter);patch_jump(0x22310772,lock_leave);assert(FlushInstructionCache(GetCurrentProcess(),NULL,0));
 wet_entry=(void*)0x22309080;room_entry=(void*)0x22308ff0;vtable[4]=property_set;memset(sample,0,sizeof(sample));*(int*)(sample+8)=2;*(int*)(sample+0x78)=1;*(void**)(sample+0xa0)=&object;
 {const uint32_t base[]={0,0x80000000,0xbf800000,0xbf000000,0xc0000000,0x3dcccccd,0x3e800000,0x3f000000,0x3f400000,0x3f800000,0x40000000,1,0x7f7fffff};memcpy(vectors,base,sizeof(base));n=sizeof(base)/sizeof(base[0]);}
 memcpy(&centers[0],image+0x168d8,4);memcpy(&centers[1],image+0x168e8,4);centers[2]=0xbf7ff972;centers[3]=0xbf800347;for(i=0;i<4;i++)for(j=0;j<7;j++)vectors[n++]=centers[i]+j-3;
 __asm{fnstcw saved}
 for(cw=0;cw<12;cw++){control=(unsigned short)(0x7f|(cw/4==1?0x200:cw/4==2?0x300:0)|((cw%4)<<10));for(locking=0;locking<2;locking++)for(failure=0;failure<2;failure++)for(i=0;i<n;i++){float wet=from_bits(vectors[i]);int32_t expected;__asm{fninit}__asm{fldcw control}expected=model(wet);reset(0);wet_entry(sample,wet);assert(calls==2&&properties[0]==8&&properties[1]==7&&values[0]==expected&&values[1]==expected&&queries==2&&enters==locking&&leaves==locking);__asm{fnstcw after}assert(after==control);digest=(digest^(uint32_t)values[0])*1099511628211ull;cases++;}}
 /* Nonfinite forwarding is observed separately, not admitted as an engine
  * command policy or used to weaken the port's current finite-input fences. */
 {uint32_t specials[]={0x7f800000,0xff800000,0x7fc00000,0x7f800001};locking=failure=0;for(i=0;i<4;i++){float wet=from_bits(specials[i]);__asm{fninit}__asm{fldcw saved}reset(0);wet_entry(sample,wet);assert(calls==2&&properties[0]==8&&properties[1]==7&&values[0]==values[1]);nonfinite++;}}
 for(i=0;i<3;i++)for(j=0;j<2;j++){*(int*)(sample+8)=i;*(int*)(sample+0x78)=j;reset(0);wet_entry(sample,.5f);assert(calls==((i!=1&&j)?2:0));gates++;}
 for(i=0;i<26;i++)roomIds[i]=i;roomIds[26]=26;roomIds[27]=0xffffffffu;roomIds[28]=0x80000000u;roomIds[29]=93;
 for(locking=0;locking<2;locking++)for(failure=0;failure<2;failure++)for(j=0;j<2;j++)for(i=0;i<30;i++){*(void**)(image+0x28178)=j?&object:NULL;reset(1);room_entry(roomIds[i]);assert(*(uint32_t*)(image+0x24050)==roomIds[i]&&calls==(int)j&&queries==(j?2:0)&&enters==(j?locking:0)&&leaves==(j?locking:0));if(j)assert(properties[0]==2&&(uint32_t)values[0]==roomIds[i]);rooms++;}
 __asm{fninit}__asm{fldcw saved}assert(VirtualFree(image,0,MEM_RELEASE));printf("PASS %u finite original EAX3 wet cases/12CW vectors=%u digest=%016llx gates=%u room=%u nonfinite_observations=%u; properties8then7, room2, COM/lock/HRESULT observer leaves; no DSP/PCM/source-init claim\n",cases,n,digest,gates,rooms,nonfinite);return 0;
}
