/* Bounded actual ENGINE instruction probe, authored model/arena/string leaves.
 * No retail PE, resource bytes or full-engine initialization are distributed.
 * Must be built x86 at a base other than the original 0x400000.
 */
#define WIN32_LEAN_AND_MEAN
#include <windows.h>
#include <stdint.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <math.h>
#define REQUIRE(x) do { if(!(x)){fprintf(stderr,"pose-contract:%d %s\n",__LINE__,#x);return 1;} }while(0)
typedef struct { unsigned char bytes[0x58]; } Object;
typedef struct { unsigned char model[8],a[8],b[8],skel[24],parents[136],names[260]; float position[128][3]; short quat[128][4]; } Resource;
typedef struct { unsigned model;const char *tag;unsigned short flags,padding; } Descriptor;
static unsigned char *segments[5];
static void *ctor,*maskFn,*localFn,*modelFn,*initFn,*epochFn,*gateFn;
static unsigned calls;
static void u32(void*p,uintptr_t v){unsigned x=(unsigned)v;memcpy(p,&x,4);}
static unsigned r32(const void*p){unsigned x;memcpy(&x,p,4);return x;}
static void u16(void*p,unsigned v){unsigned short x=(unsigned short)v;memcpy(p,&x,2);}
static void resource(Resource*r,unsigned bones){unsigned i;memset(r,0,sizeof(*r));
 u32(r->model+4,(uintptr_t)r->a);u32(r->a,(uintptr_t)r->b);u32(r->b+4,(uintptr_t)r->skel);
 u32(r->skel,(uintptr_t)r->parents);u32(r->parents,(uintptr_t)r->names);u16(r->names,bones);u16(r->skel+4,1);
 u32(r->skel+12,(uintptr_t)r->quat);u32(r->skel+16,(uintptr_t)r->position);
 for(i=1;i<bones;i++){r->parents[4+i-1]=1;r->quat[i-1][3]=32767;}
}
static void construct(Object*o,Descriptor*d,unsigned count){void*p=o;unsigned handle=17;unsigned tree=0;
 __asm mov edi,p
 __asm mov eax,handle
 __asm push tree
 __asm push count
 __asm push d
 __asm call ctor
 __asm add esp,12
 calls++;
}
static void initialize(Object*o,void*block){
 __asm mov ecx,o
 __asm mov eax,block
 __asm call initFn
 calls++;
}
static unsigned epoch(Object*o,unsigned serial){unsigned result;
 __asm mov eax,o
 __asm mov ecx,serial
 __asm call epochFn
 __asm mov result,eax
 calls++;return result;
}
static void dependency(Object*o,unsigned bone,unsigned*mask){
 __asm mov eax,bone
 __asm push mask
 __asm push o
 __asm call maskFn
 __asm add esp,8
 calls++;
}
static void sample(Object*o,unsigned*mask){
 __asm mov eax,o
 __asm mov edx,mask
 __asm call localFn
 calls++;
}
static void model(Object*o,unsigned*mask){
 __asm mov eax,mask
 __asm push o
 __asm call modelFn
 __asm add esp,4
 calls++;
}
static unsigned gate(Object*o,unsigned bone,unsigned*mask){unsigned result;
 __asm mov ecx,bone
 __asm push mask
 __asm push o
 __asm call gateFn
 __asm add esp,8
 __asm mov result,eax
 calls++;return result;
}
static int closef(float a,float b){return fabs((double)a-b)<0.00001;}
static int load(const char*path){FILE*f;long n;unsigned char header[4096];IMAGE_DOS_HEADER*dos;IMAGE_NT_HEADERS32*nt;IMAGE_SECTION_HEADER*s;unsigned i,j;
 static const uintptr_t address[5]={0x470000,0x550000,0x8d0000,0xa60000,0xa80000};
 if(fopen_s(&f,path,"rb"))return 0;fseek(f,0,SEEK_END);n=ftell(f);rewind(f);
 if(fread(header,1,sizeof(header),f)!=sizeof(header)){fclose(f);return 0;}
 dos=(IMAGE_DOS_HEADER*)header;if(dos->e_lfanew<0||dos->e_lfanew>2048){fclose(f);return 0;}nt=(IMAGE_NT_HEADERS32*)(header+dos->e_lfanew);
 if(n!=21393408||dos->e_magic!=IMAGE_DOS_SIGNATURE||nt->Signature!=IMAGE_NT_SIGNATURE||nt->FileHeader.NumberOfSections>16||nt->FileHeader.Machine!=IMAGE_FILE_MACHINE_I386||nt->OptionalHeader.ImageBase!=0x400000){fclose(f);return 0;}
 s=IMAGE_FIRST_SECTION(nt);
 /* Map only the qualified code/constants and scratch-global pages. The whole
  * original executable is not initialized, imported, or launched. The code
  * segment moves as a unit: all executed calls stay relative within it. No
  * instruction bytes are patched; absolute data globals keep retail addresses.
  * External/error/tree branches are outside the accepted probe scope. */
 for(i=0;i<5;i++){
  uintptr_t target=i?address[i]:0x18000000;unsigned rva=(unsigned)(address[i]-0x400000);segments[i]=VirtualAlloc((void*)target,0x10000,MEM_COMMIT|MEM_RESERVE,PAGE_EXECUTE_READWRITE);
  if(segments[i]!=(void*)target){fprintf(stderr,"segment %x unavailable error%lu\n",(unsigned)target,GetLastError());fclose(f);return 0;}
  for(j=0;j<nt->FileHeader.NumberOfSections;j++)if(rva>=s[j].VirtualAddress&&rva+0x10000<=s[j].VirtualAddress+s[j].SizeOfRawData){
   fseek(f,(long)(s[j].PointerToRawData+rva-s[j].VirtualAddress),SEEK_SET);
   if(fread(segments[i],1,0x10000,f)!=0x10000){fclose(f);return 0;}break;
  }
  if(j==nt->FileHeader.NumberOfSections){fclose(f);return 0;}
 }
 ctor=segments[0]+0x6e00;maskFn=segments[0]+0x63a0;localFn=segments[0]+0xcd80;modelFn=segments[0]+0x66e0;
 initFn=segments[0]+0x7130;epochFn=segments[0]+0x70e0;gateFn=segments[0]+0x7250;
 fclose(f);return 1;
}
int main(int argc,char**argv){static Resource r[2];static Object o;Descriptor d[2];unsigned char block[0x30+96*5],strings[512];unsigned mask[4];float*local,*matrix;unsigned before[4],cases=0;
 REQUIRE(sizeof(void*)==4&&sizeof(Descriptor)==12&&argc==2&&load(argv[1]));
 resource(r,3);resource(r+1,2);r[0].position[0][0]=1;r[0].position[1][1]=2;r[1].position[0][2]=3;
 memset(d,0,sizeof(d));d[0].model=(unsigned)(uintptr_t)r[0].model;d[1].model=(unsigned)(uintptr_t)r[1].model;
 memset(&o,0xcc,sizeof(o));construct(&o,d,2);
 REQUIRE(o.bytes[0x16]==2&&o.bytes[0x17]==5&&o.bytes[0x50]==0&&o.bytes[0x51]==3&&o.bytes[0x48]==255&&o.bytes[0x49]==255&&!r32(o.bytes+4)&&!r32(o.bytes+8));cases++;
 memset(strings,0,sizeof(strings));u32((void*)0x8d8bf8,(uintptr_t)strings);u16(o.bytes+0x14,1); /* pre-existing empty duplicate blob at strings+12 */
 REQUIRE(!epoch(&o,77)&&r32(o.bytes+8)==77&&!r32(o.bytes+4));
 memset(block,0xa5,sizeof(block));initialize(&o,block);REQUIRE(r32(o.bytes+4)==(unsigned)(uintptr_t)block);
 REQUIRE(!r32(block)&&!r32(block+16)&&!r32(block+32)&&block[48]==0xa5&&epoch(&o,77));cases++;
 /* Authored zeroed transform storage; initialization only cleared three masks. */
 memset(block+48,0,sizeof(block)-48);local=(float*)(block+48+5*64);matrix=(float*)(block+48);
 dependency(&o,2,mask);REQUIRE(mask[0]==7&&!mask[1]&&!mask[2]&&!mask[3]);cases++;
 sample(&o,mask);REQUIRE(r32(block)==7&&!r32(block+16)&&!r32(block+32));
 REQUIRE(closef(local[3],1)&&closef(local[8+3],1)&&closef(local[16+3],1));cases++;
 REQUIRE(gate(&o,1,mask)&&r32(block+16)==2&&!gate(&o,4,mask));cases++;
 /* This is the data write made by a controller, not an animation sampler. */
 local[8]=local[9]=local[10]=0;local[11]=1;local[13]=4;local[14]=0;local[15]=0;
 model(&o,mask);REQUIRE(r32(block+32)==7&&closef(matrix[16+12],5)&&closef(matrix[32+12],5)&&closef(matrix[32+13],2));cases++;
 memcpy(before,block+32,16);REQUIRE(!gate(&o,1,mask));local[13]=999;sample(&o,mask);model(&o,mask);
 REQUIRE(!memcmp(before,block+32,16)&&closef(matrix[16+12],5));cases++;
 dependency(&o,4,mask);REQUIRE(mask[0]==24);sample(&o,mask);model(&o,mask);REQUIRE(r32(block+32)==31&&closef(matrix[4*16+14],3));cases++;
 /* A pre-existing named duplicate redirects dependency to the earlier model. */
 memset(strings+12,0,64);strings[12]=8;strings[28]=4;strings[29]=2;strings[30]=0;
 REQUIRE(!epoch(&o,78)&&r32(o.bytes+8)==78&&!r32(o.bytes+4));memset(block,0,sizeof(block));initialize(&o,block);
 dependency(&o,4,mask);REQUIRE(mask[0]==27);cases++;
 sample(&o,mask);model(&o,mask);REQUIRE(r32(block+32)==27&&closef(matrix[3*16+12],matrix[1*16+12])&&closef(matrix[4*16+12],1)&&closef(matrix[4*16+14],3));cases++;
 {unsigned i;for(i=0;i<5;i++)VirtualFree(segments[i],0,MEM_RELEASE);}printf("ORIGINAL_POSE_CONTRACT_RESULT cases=%u calls=%u passed authored_models=1 no_tree=1 controller_data=1 no_game_init=1\n",cases,calls);return 0;
}
