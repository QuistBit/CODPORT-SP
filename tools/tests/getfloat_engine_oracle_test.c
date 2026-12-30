/* Execute the actual call-free numeric CastFloat paths from an owned
 * private ENGINE snapshot. No original payload is part of this test source.
 * VM arguments/FP controls are authored, not genuine GAME/ambient authority. */
#define WIN32_LEAN_AND_MEAN
#include <windows.h>
#include <stdint.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <xmmintrin.h>
#include "gsc_fixture.h"
#include "gsc_float_arithmetic.inc"
#include "getfloat_engine_oracle_build.h"
#define CHECK(x) do{if(!(x)){fprintf(stderr,"GetFloat oracle line %d: %s\n",__LINE__,#x);goto done;}}while(0)
typedef struct {uint32_t payload,kind;} Cell;
static uint64_t hash_bytes(const void*p,size_t n){const unsigned char*b=p;uint64_t h=UINT64_C(14695981039346656037);size_t i;for(i=0;i<n;i++)h=(h^b[i])*UINT64_C(1099511628211);return h;}
static void*numericCast;
static int invoke(Cell*c,unsigned index,unsigned short cw,uint32_t*out){
 unsigned char saved[108];unsigned short after;unsigned beforeMXCSR=_mm_getcsr();unsigned char accepted;
 c+=1-index;
 __asm fnsave saved
 __asm fldcw cw
 __asm mov esi,c
 __asm call numericCast
 __asm mov accepted,al
 __asm fnstcw after
 __asm frstor saved
 *out=c->payload;return accepted==1&&cw==after&&beforeMXCSR==_mm_getcsr();
}

int main(int argc,char**argv){
 FILE*f=NULL;unsigned char*image=NULL;void*code=NULL;DWORD old;long size;int ok=0;
 unsigned pc,rc,i,index,calls=0;uint32_t seed=0x4e475231u,out,wanted,payload;Cell cells[2];uint64_t digest=UINT64_C(14695981039346656037);
 static const int32_t edge[]={INT32_MIN,INT32_MIN+1,-16777219,-16777217,-513,-1,0,1,511,513,16777215,16777216,16777217,16777218,16777219,INT32_MAX};
 static const uint32_t floats[]={0,0x80000000u,0x3e4ccccdu,0xbe4ccccdu,0x08000000u,0x88000000u,0x7f7fffffu,0xff7fffffu};
 static const unsigned short pcs[]={0x007f,0x027f,0x037f};
 CHECK(argc==2);f=fopen(argv[1],"rb");CHECK(f&&fseek(f,0,SEEK_END)==0);size=ftell(f);CHECK(size==ENGINE_IMAGE_BYTES&&fseek(f,0,SEEK_SET)==0);image=malloc((size_t)size);CHECK(image&&fread(image,1,(size_t)size,f)==(size_t)size);CHECK(fclose(f)==0);f=NULL;CHECK(hash_bytes(image,(size_t)size)==ENGINE_IMAGE_FNV);
 /* Only numeric tags4/5 enter the proven call-free, position-independent
  * paths of actual CastFloat. Internal relative branches keep their targets;
  * strings/errors/external calls are never entered. GetFloat wrapper is static
  * evidence, not executed here. No full captured image is executed. */
 code=VirtualAlloc(NULL,0x1000,MEM_RESERVE|MEM_COMMIT,PAGE_READWRITE);CHECK(code);
 memcpy(code,image+0x63120,0xd9);CHECK(VirtualProtect(code,0x1000,PAGE_EXECUTE_READ,&old));CHECK(FlushInstructionCache(GetCurrentProcess(),code,0xd9));numericCast=code;
 for(pc=0;pc<3;pc++)for(rc=0;rc<4;rc++)for(i=0;i<sizeof(edge)/sizeof(edge[0])+512+sizeof(floats)/sizeof(floats[0]);i++)for(index=0;index<2;index++){
  int integer=i<sizeof(edge)/sizeof(edge[0])+512;int32_t number;
  if(i<sizeof(edge)/sizeof(edge[0]))number=edge[i];else{seed=seed*1664525u+1013904223u;memcpy(&number,&seed,4);}
  if(integer){memcpy(&payload,&number,4);CHECK(native_getfloat_int32_bits(number,rc,&wanted));}
  else wanted=payload=floats[i-sizeof(edge)/sizeof(edge[0])-512];
  cells[0].payload=0x3f800000u;cells[0].kind=4;cells[1]=cells[0];cells[1-index].payload=payload;cells[1-index].kind=integer?5:4;
  CHECK(invoke(cells,index,(unsigned short)(pcs[pc]|(rc<<10)),&out));CHECK(out==wanted&&cells[1-index].payload==wanted&&cells[1-index].kind==4);
  CHECK(cells[index].payload==0x3f800000u&&cells[index].kind==4);
  digest=(digest^out)*UINT64_C(1099511628211);++calls;
 }
 CHECK(!memcmp(code,image+0x63120,0xd9));printf("GETFLOAT_ORACLE passed calls=%u digest=%llu PCs=24,53,64 RCs=4 original_numeric_cast=true GetFloat_wrapper_static_only=true authored_state=true\n",calls,(unsigned long long)digest);ok=1;
done:if(f)fclose(f);if(code)VirtualFree(code,0,MEM_RELEASE);free(image);return ok?0:1;
}
