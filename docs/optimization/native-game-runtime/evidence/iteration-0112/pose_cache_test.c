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
#include "cod1_dobj_pose_cache.h"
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
 /* Reserve the bounded original globals before CRT file/stdio allocations
  * and component work can occupy their low virtual addresses. */
 for(i=0;i<5;i++) {
  uintptr_t target=i?address[i]:0x18000000;
  segments[i]=VirtualAlloc((void*)target,0x10000,MEM_COMMIT|MEM_RESERVE,PAGE_EXECUTE_READWRITE);
  if(segments[i]!=(void*)target){MEMORY_BASIC_INFORMATION info;DWORD error=GetLastError();VirtualQuery((void*)target,&info,sizeof(info));fprintf(stderr,"segment %x unavailable error%lu allocation=%p type=%lx module=%p\n",(unsigned)target,error,info.AllocationBase,info.Type,GetModuleHandleA(NULL));return 0;}
 }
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
  unsigned rva=(unsigned)(address[i]-0x400000);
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

static c1mrResource_t source[2];static c1dtTopology_t top;static c1DObjPoseCache_t cache,saved;
static void emit16(unsigned char*b,unsigned*n,unsigned v){u16(b+*n,v);*n+=2;}
static void emitFloat(unsigned char*b,unsigned*n,float v){memcpy(b+*n,&v,4);*n+=4;}
static int buildSource(unsigned m){unsigned char data[1024];unsigned n=0,i,k,bones=m?2:3;short q[3]={1024,2048,-4096};const char*names[3];
 names[0]=m?"tag_aim":"root";names[1]=m?"tag_butt":"tag_aim";names[2]="tip";
 emit16(data,&n,14);emit16(data,&n,bones-1);emit16(data,&n,1);
 for(i=1;i<bones;i++){data[n++]=(unsigned char)(i-1);for(k=0;k<3;k++)emitFloat(data,&n,(float)(i+2*k+m)*.25f);for(k=0;k<3;k++)emit16(data,&n,(unsigned short)(q[k]+i*27));}
 for(i=0;i<bones;i++){size_t z=strlen(names[i])+1;memcpy(data+n,names[i],z);n+=(unsigned)z;for(k=0;k<6;k++)emitFloat(data,&n,k<3?-1:1);}
 sprintf(source[m].modelName,"xmodel/authored%u",m);sprintf(source[m].partsName,"authored%u",m);
 REQUIRE(C1MR_DecodeParts(data,n,&source[m].skeleton));
 REQUIRE(source[m].skeleton.sourceQ[1][0]==1051&&source[m].skeleton.sourceQ[1][1]==2075&&source[m].skeleton.sourceQ[1][2]==-4069);
 REQUIRE(source[m].skeleton.sourceQ[1][3]>32000);return 0;
}
static int setup(void){c1dtModelInput_t in[2];memset(source,0,sizeof(source));REQUIRE(!buildSource(0)&&!buildSource(1));in[0].resource=source;in[0].tagName="";in[1].resource=source+1;in[1].tagName="";REQUIRE(C1DT_Build(in,2,&top)==C1DT_OK&&top.boneCount==5&&top.bones[3].duplicateBone==1);return 0;}
static int units(void){float angles[3]={23,-17,9};uint32_t nan=0x7fc00000;unsigned initial;
 REQUIRE(!setup());memset(&cache,0,sizeof(cache));REQUIRE(!C1DPC_Bind(&cache,&top,1,0,0)&&!C1DPC_Bind(&cache,&top,1,1,1));
 REQUIRE(C1DPC_Bind(&cache,&top,1,1,0)&&C1DPC_Prepare(&cache,2,angles));REQUIRE(cache.ready[0]==7&&cache.sampled[0]==7&&cache.controller[0]==2);initial=7;
 saved=cache;memcpy(angles,&nan,4);REQUIRE(C1DPC_Prepare(&cache,2,angles)&&!memcmp(&cache,&saved,sizeof(cache)));
 REQUIRE(!C1DPC_Prepare(&cache,4,angles)&&!memcmp(&cache,&saved,sizeof(cache)));angles[0]=23;
 REQUIRE(C1DPC_Prepare(&cache,4,angles)&&cache.ready[0]==31&&closef(cache.pose.matrix[3][12],cache.pose.matrix[1][12]));
 saved=cache;REQUIRE(!C1DPC_Bind(&cache,&top,1,2,3)&&!memcmp(&cache,&saved,sizeof(cache)));
 REQUIRE(C1DPC_Bind(&cache,&top,1,2,0)&&!cache.ready[0]&&!cache.sampled[0]&&!cache.controller[0]);
 source[0].skeleton.sourceQ[2][0]=-32768;saved=cache;REQUIRE(!C1DPC_Prepare(&cache,2,angles)&&!memcmp(&cache,&saved,sizeof(cache)));source[0].skeleton.sourceQ[2][0]=1078;
 REQUIRE(C1DPC_Prepare(&cache,4,angles));saved=cache;top.bones[2].parentBone=2;REQUIRE(!C1DPC_Prepare(&cache,2,angles)&&!memcmp(&cache,&saved,sizeof(cache)));top.bones[2].parentBone=1;
 REQUIRE(C1DPC_Bind(&cache,&top,2,2,0)&&cache.ready[0]==0&&initial==7);
 printf("POSE_CACHE_COMPONENT_RESULT groups=9 passed raw_source=1 hot_reuse=1 tree_refusal=1\n");return 0;
}
int main(int argc,char**argv){static Resource r[2];static Object o;Descriptor d[2];unsigned char block[0x30+96*5],strings[512];unsigned mask[4];float*local,*matrix;unsigned phase,m,i,k,target,checks=0;float angles[3];c1ntcTurretControl_t control;
 REQUIRE(argc==1||argc==2);if(argc==2)REQUIRE(load(argv[1]));REQUIRE(!units());if(argc==1)return 0;
 resource(r,3);resource(r+1,2);
 for(m=0;m<2;m++)for(i=1;i<source[m].skeleton.boneCount;i++){memcpy(r[m].quat[i-1],source[m].skeleton.sourceQ[i],8);memcpy(r[m].position[i-1],source[m].skeleton.local[i].p,12);}
 memset(d,0,sizeof(d));d[0].model=(unsigned)(uintptr_t)r[0].model;d[1].model=(unsigned)(uintptr_t)r[1].model;
 for(phase=0;phase<3;phase++){
  angles[0]=phase?23.375f:0;angles[1]=phase==2?-117.25f:0;angles[2]=9;
  memset(&o,0,sizeof(o));construct(&o,d,2);memset(strings,0,sizeof(strings));u32((void*)0x8d8bf8,(uintptr_t)strings);u16(o.bytes+0x14,1);strings[12]=8;strings[28]=4;strings[29]=2;
  REQUIRE(!epoch(&o,77+phase));memset(block,0,sizeof(block));initialize(&o,block);local=(float*)(block+48+5*64);matrix=(float*)(block+48);
  REQUIRE(C1DPC_Bind(&cache,&top,1,77+phase,0));
  for(target=2;target<=4;target+=2){
   dependency(&o,target,mask);sample(&o,mask);REQUIRE(C1NTC_Turret(angles,&control));
   if(gate(&o,1,mask)){memcpy(local+8,control.aim,16);memcpy(local+8+5,control.aim+5,12);local[8+4]=0;}
   model(&o,mask);REQUIRE(C1DPC_Prepare(&cache,target,angles));
   REQUIRE(!memcmp(cache.sampled,block,16)&&!memcmp(cache.controller,block+16,16)&&!memcmp(cache.ready,block+32,16));
   for(i=0;i<5;i++)if(C1DPC_Bit(cache.ready,i)){
    for(k=0;k<4;k++)if(memcmp(cache.pose.q[i]+k,local+i*8+k,4)){fprintf(stderr,"q phase%u target%u bone%u k%u %.9g %.9g\n",phase,target,i,k,cache.pose.q[i][k],local[i*8+k]);return 1;}
    for(k=0;k<16;k++)if(memcmp(cache.pose.matrix[i]+k,matrix+i*16+k,4)){fprintf(stderr,"matrix phase%u target%u bone%u k%u %.9g %.9g\n",phase,target,i,k,cache.pose.matrix[i][k],matrix[i*16+k]);return 1;}
    checks++;
   }
  }
 }
 for(i=0;i<5;i++)VirtualFree(segments[i],0,MEM_RELEASE);
 printf("POSE_CACHE_ORIGINAL_RESULT groups=6 rows=%u calls=%u bitwise=1 passed\n",checks,calls);return 0;
}
