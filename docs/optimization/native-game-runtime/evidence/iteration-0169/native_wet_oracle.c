/* Execute the local pinned original native3D EAL bridge. Authored manager
 * and Miles property observers qualify arguments/routing, not EAL geometry
 * or provider PCM. No original instructions/strings are embedded here. */
#define WIN32_LEAN_AND_MEAN
#include <windows.h>
#include <assert.h>
#include <stdint.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
static void*entry,*manager,*vtable[18];
static int enabled,blocked,obstructs,occludes,result,queries,properties;
static float expected[3];
static int __stdcall query(void*self,int id,const float*p,int*o,float*olf,int*c,float*clf,float*crm,float*virt,unsigned flags){
 assert(self==manager&&id==0&&flags==0&&p[0]==expected[0]&&p[1]==expected[2]&&p[2]==expected[1]);
 assert(o&&olf&&c&&clf&&crm&&virt);queries++;*o=-2300;*olf=.2f;*c=-1700;*clf=.3f;*crm=.7f;memcpy(virt,p,12);return result;
}
static void __stdcall property(void*sample,const char*name,const void*p){
 assert(sample==(void*)0x1234&&p);properties++;
 if(!strcmp(name,"EAX2 sample obstruction"))assert(obstructs&&*(const int*)p==-2300);
 else if(!strcmp(name,"EAX2 sample obstruction LF ratio"))assert(obstructs&&*(const float*)p==.2f);
 else if(!strcmp(name,"EAX2 sample occlusion"))assert(occludes&&*(const int*)p==-1700);
 else if(!strcmp(name,"EAX2 sample occlusion LF ratio"))assert(occludes&&*(const float*)p==.3f);
 else if(!strcmp(name,"EAX2 sample occlusion room ratio"))assert(occludes&&*(const float*)p==.7f);
 else{printf("unrecognized property: %s\n",name);assert(0);}
}
static void(__stdcall*propertyCall)(void*,const char*,const void*)=property;
__declspec(naked) static void original(const float*p){__asm{
 push edi
 mov eax,[esp+8]
 mov edi,1234h
 call entry
 pop edi
 ret
}}
int main(int argc,char**argv){FILE*f;long bytes;unsigned char*image,*code;unsigned i,n,fixes=0,cases=0;void*vt=vtable;const float points[][3]={{1,2,3},{-200,17,100},{0,0,0},{.25f,-.5f,1024}};
 assert(argc==2);f=fopen(argv[1],"rb");assert(f&&!fseek(f,0,SEEK_END));bytes=ftell(f);assert(bytes==21393408);rewind(f);image=malloc(bytes);assert(image&&fread(image,1,bytes,f)==(size_t)bytes&&!fclose(f));
 code=VirtualAlloc(NULL,0xd0,MEM_COMMIT|MEM_RESERVE,PAGE_EXECUTE_READWRITE);assert(code);memcpy(code,image+0x447bd0-0x400000,0xd0);entry=code;vtable[17]=query;manager=&vt;
 for(i=0;i+4<=0xd0;i++){uint32_t*p=(uint32_t*)(code+i);void*target=NULL;
  if(*p==0x14f47e0)target=&enabled;else if(*p==0x13f9e00)target=&blocked;else if(*p==0x14f47cc)target=&manager;
  else if(*p==0x568a00)target=&obstructs;else if(*p==0x568a04)target=&occludes;else if(*p==0x5333cc)target=&propertyCall;
  else if(*p==0x553510||*p==0x5534ec||*p==0x5534d4||*p==0x5534b4||*p==0x553490)target=image+*p-0x400000;
  if(target){*p=(uint32_t)(uintptr_t)target;fixes++;}
 }
 assert(fixes==11&&FlushInstructionCache(GetCurrentProcess(),NULL,0));
 for(n=0;n<4;n++)for(i=0;i<32;i++){
  enabled=!(i&1);blocked=!!(i&2);obstructs=!!(i&4);occludes=!!(i&8);result=(i&16)?-7:0;queries=properties=0;memcpy(expected,points[n],12);original(expected);
  assert(queries==(enabled&&!blocked));assert(properties==(enabled&&!blocked&&!result?(obstructs*2+occludes*3):0));cases++;
 }
 VirtualFree(code,0,MEM_RELEASE);free(image);printf("PASS %u original native3D EAL bridge cases; world XYZ to EAL XZY, geometry0/flags0, guarded5-property prefix; manager/provider authored\n",cases);return 0;
}
