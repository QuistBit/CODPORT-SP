/* SPDX-License-Identifier: GPL-3.0-or-later
 * Authored targeted native-code driver. Original bytes are read only at run
 * time from pinned private/local files, never embedded or published.
 * No DLL initialization/import binding, real GAME/frame/PVS/device execution.
 */
#define WIN32_LEAN_AND_MEAN
#include <windows.h>
#include <stdint.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <stdarg.h>
static unsigned char clData[0x20000];
static uint32_t nativeRegistration[5];
static void *getterCode,*locateCode;
static void *address(uint32_t a){if(a>=0x1420000&&a<0x1440000)return clData+a-0x1420000;if(a>=0x152bc58&&a<0x152bc6c)return (unsigned char*)nativeRegistration+a-0x152bc58;return (void*)(uintptr_t)a;}
#define U32(a) (*(uint32_t*)address(a))
static unsigned checks,groups,failures;
static uint64_t digest=1469598103934665603ull;
static unsigned char *engineFile,*cgFile,*engine,*cg;

static size_t engineBytes,cgBytes;
static uint32_t writeCount,writeIDs[2048],headerTime=0x12345678,headerFlags=3;
static uint32_t readCount,readIDs[2048],queue[2049],queueCount,queueAt;
static uint32_t bitValues[2054],bitWidths[2054],bitCalls,psCalls,headerCalls;
static void *messageTag=(void*)0x1234;
static void *psExpected;
static uint32_t stride,bridgeCalls;
static unsigned char *bank;
static void check(int ok,const char *label){++checks;if(!ok){++failures;fprintf(stderr,"FAIL %s\n",label);}}
static void hash(uint32_t x){digest^=x;digest*=1099511628211ull;}
static void *readfile(const char *path,size_t *size){FILE*f;unsigned char*b;long n;f=fopen(path,"rb");if(!f)exit(70);fseek(f,0,SEEK_END);n=ftell(f);rewind(f);b=malloc(n);if(!b)exit(71);if(fread(b,1,n,f)!=(size_t)n)exit(72);fclose(f);*size=(size_t)n;return b;}
static void *fixed(uintptr_t base,size_t size){void*p=VirtualAlloc((void*)base,size,MEM_COMMIT|MEM_RESERVE,PAGE_EXECUTE_READWRITE);if(p!=(void*)base){MEMORY_BASIC_INFORMATION q;DWORD err=GetLastError();VirtualQuery((void*)base,&q,sizeof(q));fprintf(stderr,"fixed mapping %lx failed %lu main=%p allocation=%p state=%lx type=%lx size=%lx\n",(unsigned long)base,err,GetModuleHandleA(NULL),q.AllocationBase,q.State,q.Type,(unsigned long)q.RegionSize);exit(73);}return p;}
static void mapImages(void){
 IMAGE_DOS_HEADER*d=(IMAGE_DOS_HEADER*)cgFile;IMAGE_NT_HEADERS32*n=(IMAGE_NT_HEADERS32*)(cgFile+d->e_lfanew);IMAGE_SECTION_HEADER*s;unsigned i;
 check(n->Signature==IMAGE_NT_SIGNATURE&&n->FileHeader.Machine==IMAGE_FILE_MACHINE_I386,"original CG PE32");
 check(n->OptionalHeader.ImageBase==0x30000000,"original CG preferred base");

 cg=fixed(0x30000000,n->OptionalHeader.SizeOfImage);memcpy(cg,cgFile,n->OptionalHeader.SizeOfHeaders);
 s=IMAGE_FIRST_SECTION(n);for(i=0;i<n->FileHeader.NumberOfSections;i++)if(s[i].SizeOfRawData){
  check(s[i].PointerToRawData+s[i].SizeOfRawData<=cgBytes&&s[i].VirtualAddress+s[i].SizeOfRawData<=n->OptionalHeader.SizeOfImage,"CG section bounds");
  memcpy(cg+s[i].VirtualAddress,cgFile+s[i].PointerToRawData,s[i].SizeOfRawData);
 }
}
static unsigned char *function(uint32_t a,uint32_t z){unsigned char*p=VirtualAlloc(NULL,z-a,MEM_COMMIT|MEM_RESERVE,PAGE_EXECUTE_READWRITE);if(!p)exit(74);memcpy(p,engineFile+a-0x400000,z-a);return p;}
static void data(unsigned char*p,size_t n,uint32_t old,void*now,int expected){size_t i;int count=0;for(i=0;i+4<=n;i++)if(*(uint32_t*)(p+i)==old){*(uint32_t*)(p+i)=(uint32_t)(uintptr_t)now;++count;i+=3;}check(count==expected,"validated data relocations");}
static void call(unsigned char*p,uint32_t oldBase,unsigned at,uint32_t oldTarget,void*now){uint32_t target=oldBase+at+5+*(int32_t*)(p+at+1);check(p[at]==0xe8&&target==oldTarget,"validated relative call");*(uint32_t*)(p+at+1)=(uint32_t)(uintptr_t)now-(uint32_t)(uintptr_t)(p+at+5);}
static void __cdecl observeWrite(void *m,uint32_t value,unsigned width){check(m==messageTag,"writer message register");check(bitCalls<2054,"writer call capacity");if(bitCalls<2054){bitValues[bitCalls]=value;bitWidths[bitCalls]=width;}++bitCalls;}
__declspec(naked) static void writeBits(void){__asm {
 mov ecx,[esp+4]
 pushad
 push ecx
 push eax
 push esi
 call observeWrite
 add esp,12
 popad
 ret
}}
static uint32_t __cdecl observeRead(void *m,unsigned width){check(m==messageTag&&width==11,"reader requests entity index width");if(queueAt>=queueCount){check(0,"reader exhausted queue");return 2047;}return queue[queueAt++];}
__declspec(naked) static void readBits(void){__asm {
 mov ecx,[esp+4]
 push ecx
 push esi
 call observeRead
 add esp,8
 ret
}}
static void __cdecl observeHeader(uint32_t value,unsigned tag){check(value==headerTime&&tag==22,"header transform input");++headerCalls;}
__declspec(naked) static void headerTransform(void){__asm {
 mov ecx,[esp+4]
 pushad
 push ecx
 push eax
 call observeHeader
 add esp,8
 popad
 ret
}}
static void __cdecl psWriter(void*m,void*from,void*to){check(m==messageTag&&!from&&to==psExpected,"separate playerstate writer args");++psCalls;}
static void invokeWriter(void *fn,void *snapshot){__asm {
 mov eax,messageTag
 push snapshot
 call fn
 add esp,4
}}
static void invokeReader(void *fn,void *snapshot){__asm {
 mov eax,messageTag
 mov edi,snapshot
 call fn
}}
static void unqualified(void){fprintf(stderr,"Unexpected external CL snapshot error/diagnostic leaf\n");exit(78);}
static int getSnapshot(uint32_t number,void *output){int result;void*fn=getterCode;__asm {
 mov eax,number
 mov ebx,output
 call fn
 mov result,eax
}return result;}
static void locate(void*base,uint32_t bytes){void*fn=locateCode;__asm {
 mov eax,base
 mov ecx,bytes
 mov edx,2048
 push 0
 push 0
 call fn
 add esp,8
}}
static uintptr_t __cdecl bridge(uint32_t opcode,...){uint32_t args[2];va_list ap;va_start(ap,opcode);args[0]=opcode;args[1]=va_arg(ap,uint32_t);va_end(ap);check(opcode==248&&args[1]<2048,"CG source syscall F8/index");++bridgeCalls;return nativeRegistration[0]+args[1]*nativeRegistration[1]; /* Authored F8 leaf; original dispatcher is statically qualified. */}
int main(int argc,char **argv){
 unsigned char *writer,*reader,*snap,*out,*expected,*saved,*cent;unsigned i,j,k,n;int result;uint32_t start;unsigned char canary[0x178];
 static const unsigned counts[]={0,1,4,16};static const uint32_t seqs[]={0,1,255,256,257,0x7fffffff,0x80000000,0xffffffff};
 if(argc!=3)return 2;engineFile=readfile(argv[1],&engineBytes);cgFile=readfile(argv[2],&cgBytes);mapImages();
 snap=malloc(0x9410);out=malloc(0x9410);expected=malloc(0x9410);if(!snap||!out||!expected)return 75;
 writer=function(0x44d4f0,0x44d56d);reader=function(0x40f890,0x40f8f9);
 getterCode=function(0x401140,0x401237);locateCode=function(0x449990,0x4499b5);
 data(getterCode,247,0x1426e6c,address(0x1426e6c),2);
 data(getterCode,247,0x142fe38,address(0x142fe38),1);
 data(getterCode,247,0x142f2a8,address(0x142f2a8),1);
 data(getterCode,247,0x1437230,address(0x1437230),2);
 data(getterCode,247,0x142fe3c,address(0x142fe3c),1);
 data(getterCode,247,0x1437234,address(0x1437234),1);
 data(getterCode,247,0x142fe40,address(0x142fe40),1);
 data(getterCode,247,0x142fe4c,address(0x142fe4c),1);
 data(getterCode,247,0x143722c,address(0x143722c),1);
 data(getterCode,247,0x1437238,address(0x1437238),1);
 call(getterCode,0x401140,0x13,0x42e660,unqualified);call(getterCode,0x401140,0x9d,0x447ca0,unqualified);call(getterCode,0x401140,0xb2,0x42e370,unqualified);
 data(locateCode,37,0x152bc58,address(0x152bc58),1);
 data(locateCode,37,0x152bc5c,address(0x152bc5c),1);
 data(locateCode,37,0x152bc60,address(0x152bc60),1);
 data(locateCode,37,0x152bc64,address(0x152bc64),1);
 data(locateCode,37,0x152bc68,address(0x152bc68),1);

 data(writer,125,0x13f9db8,&headerTime,1);data(writer,125,0x152e8e4,&headerFlags,1);data(writer,125,0x152bcd4,&writeCount,2);data(writer,125,0x152bcd8,writeIDs,1);
 call(writer,0x44d4f0,0x0b,0x43cc80,writeBits);call(writer,0x44d4f0,0x17,0x44f270,headerTransform);call(writer,0x44d4f0,0x1e,0x43cc80,writeBits);call(writer,0x44d4f0,0x2a,0x43cc80,writeBits);call(writer,0x44d4f0,0x3c,0x43e110,psWriter);call(writer,0x44d4f0,0x59,0x43cc80,writeBits);call(writer,0x44d4f0,0x72,0x43cc80,writeBits);
 data(reader,105,0x142f2a8,&readCount,3);data(reader,105,0x1437238,readIDs,1);call(reader,0x40f890,0x1a,0x43ce40,readBits);call(reader,0x40f890,0x58,0x43ce40,readBits);
 for(i=0;i<4;i++)for(j=0;j<2;j++){
  ++groups;n=counts[i];start=j?2046:19;writeCount=n;readCount=start;queueCount=n+1;queueAt=bitCalls=psCalls=headerCalls=0;
  for(k=0;k<n;k++)queue[k]=writeIDs[k]=(k*61+199)%2047;queue[n]=2047;
  memset(snap,0x5a,0x9410);memset(out,0xa5,0x9410);memcpy(expected,out,0x9410);memset(readIDs,0x69,sizeof(readIDs));psExpected=snap+0x46c;
  invokeWriter(writer,snap);check(bitCalls==n+4&&psCalls==1&&headerCalls==1,"writer separates PS from ID list");
  check(bitValues[0]==7&&bitWidths[0]==8&&bitValues[1]==headerTime&&bitWidths[1]==32&&bitValues[2]==headerFlags&&bitWidths[2]==8,"writer header observer");
  for(k=0;k<n;k++){check(bitValues[k+3]==writeIDs[k]&&bitWidths[k+3]==11,"only entity index written");hash(bitValues[k+3]);}
  check(bitValues[n+3]==2047&&bitWidths[n+3]==11,"entity list sentinel");
  invokeReader(reader,out);*(uint32_t*)(expected+0x73f8)=start;*(uint32_t*)(expected+0x73f4)=n;
  check(!memcmp(out,expected,0x9410)&&readCount==start+n&&queueAt==n+1,"reader snapshot counts and bounded side effects");
  for(k=0;k<2048;k++){unsigned diff=(k-(start&2047))&2047;uint32_t value=diff<n?queue[diff]:0x69696969;check(readIDs[k]==value,"reader index ring including wrap");}
 }
 printf("IDS groups=%u\n",groups);
 for(i=0;i<4;i++)for(j=0;j<2;j++){
  ++groups;n=counts[i];start=j?2046:19;memset(out,0xa5,0x9410);memcpy(expected,out,0x9410);
  U32(0x1426e6c)=100;U32(0x142fe38)=1;U32(0x142f2a8)=start+n;U32(0x1437230)=start;
  U32(0x142fe3c)=3;U32(0x142fe40)=3450;U32(0x1437234)=77;U32(0x143722c)=n;
  for(k=0;k<0x73e0;k++)((unsigned char*)address(0x142fe4c))[k]=(unsigned char)(k*13+7);
  for(k=0;k<2048;k++)U32(0x1437238+4*k)=(k*17+2)%2047;
  *(uint32_t*)(expected+0)=3;*(uint32_t*)(expected+4)=3450;memcpy(expected+8,address(0x142fe4c),0x73e0);*(uint32_t*)(expected+0x73e8)=n;*(uint32_t*)(expected+0x93f0)=77;
  for(k=0;k<n;k++)*(uint32_t*)(expected+0x73ec+4*k)=U32(0x1437238+4*((start+k)&2047));
  result=getSnapshot(100,out);check(result==1&&!memcmp(out,expected,0x9410),"actual CL_GetSnapshot PS plus ID list only");
  hash(*(uint32_t*)(out+0x73e8));
 }
 for(i=0;i<3;i++){
  ++groups;memset(out,0xa5,0x9410);memcpy(expected,out,0x9410);U32(0x1426e6c)=100;U32(0x142fe38)=i==1?0:1;U32(0x142f2a8)=i==2?start+2048:start+n;
  result=getSnapshot(i==0?99:100,out);check(result==0&&!memcmp(out,expected,0x9410),"old/invalid/overwritten snapshot refusal");
 }
 printf("SNAPSHOT groups=%u\n",groups);
 U32(0x300657e8)=(uint32_t)(uintptr_t)bridge;U32(0x30108b8c)=0;
 for(i=0;i<2;i++){
  stride=i?0x2c8:0x200;bank=malloc(stride*2048);saved=malloc(stride*2048);if(!bank||!saved)return 76;locate(bank,stride);
  check(U32(0x152bc58)==(uint32_t)(uintptr_t)bank&&U32(0x152bc5c)==stride&&U32(0x152bc60)==2048,"actual LocateGameData registration");
  for(j=0;j<8;j++){
   ++groups;for(k=0;k<stride*2048;k++)bank[k]=(unsigned char)(k*29+j);
   for(k=0;k<2048;k++){*(uint16_t*)(bank+stride*k+6)=(uint16_t)k;*(uint32_t*)(bank+stride*k+0x84)=seqs[j];}
   memcpy(saved,bank,stride*2048);memset((void*)0x3012adc0,0xa5,0x178*2048);memset(snap,0,0x9410);
   *(uint32_t*)(snap+4)=3450;*(uint32_t*)(snap+0xa4)=0;*(uint32_t*)(snap+0x73e8)=3;*(uint32_t*)(snap+0x73ec)=1;*(uint32_t*)(snap+0x73f0)=199;*(uint32_t*)(snap+0x73f4)=2046;bridgeCalls=0;
   ((void(__cdecl*)(void*))0x30021f90)(snap);
   check(bridgeCalls==2048,"original CG copies registered states through authored F8 observer");
   for(k=0;k<2048;k++){
    uint32_t valid=k==1||k==199||k==2046;cent=(unsigned char*)0x3012adc0+0x178*k;
    check(!memcmp(cent,bank+stride*k,0x9c),"full native0x9c state copied without truncation");
    check(*(uint32_t*)(cent+0x84)==seqs[j]&&*(uint32_t*)(cent+0x138)==valid,"full32 sequence and separate visibility");
    memset(canary,0xa5,sizeof(canary));check(!memcmp(cent+0x9c,canary+0x9c,0x9c)&&!memcmp(cent+0x13c,canary+0x13c,0x3c),"other centity bytes unchanged");
   }
   check(!memcmp(saved,bank,stride*2048),"registered GAME fixture not changed by CG getter/copy");hash(seqs[j]);
  }
  free(saved);free(bank);
 }
 printf("RESULT groups=%u checks=%u failures=%u digest=%016llx\n",groups,checks,failures,digest);
 VirtualFree(writer,0,MEM_RELEASE);VirtualFree(reader,0,MEM_RELEASE);VirtualFree(cg,0,MEM_RELEASE);VirtualFree(getterCode,0,MEM_RELEASE);VirtualFree(locateCode,0,MEM_RELEASE);free(engineFile);free(cgFile);free(snap);free(out);free(expected);return failures?1:0;
}
