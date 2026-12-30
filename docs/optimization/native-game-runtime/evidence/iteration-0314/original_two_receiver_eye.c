/* Isolated native GAME GetEye test with two dynamically selected receivers.
 * The pinned retail DLL remains a read-only input. Engine DObj leaves and
 * the script vector publisher are test services, separate from the real
 * registered GAME getter, dispatch and cache writes. */
#define WIN32_LEAN_AND_MEAN
#include <windows.h>
#include <stdarg.h>
#include <stdint.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>

#define CHECK(condition) do { \
 if (!(condition)) { fprintf(stderr, "line %d: %s\n", __LINE__, #condition); exit(1); } \
} while (0)

enum {
 ENTITY_SIZE=0x2c8, ENTITY_TABLE=0x12fa80, ENTITY_INDEX=6,
 ENTITY_ACTOR=0x108, ENTITY_SENTIENT=0x10c, ENTITY_CONTROLLER=0x1c8,
 ACTOR_STAMP=0x1a4, ACTOR_XYZ=0x1a8,
 LEVEL_TIME=0x2db258, SYSCALL_SLOT=0xa4834, PUBLISH_SLOT=0xe99a0,
 REGISTERED_GET_EYE=0x324f0
};
enum { BONE_INDEX=3, CACHE_GATE=0x78, ANCESTOR_MASK=0x7c, SAMPLE_LOCAL=0x7d,
       BUILD_MODEL=0x7e, FIND_BONE=0x83, MATRIX_BASE=0x84 };

typedef intptr_t (__cdecl *Syscall)(int,...);
typedef void (__cdecl *Publish)(const float *);
typedef void (__cdecl *GetEye)(int);

typedef struct {
 unsigned char actor[0x280], sentient[0x100];
 float matrices[4][16];
 uint32_t mask[4];
 int ready;
} Target;

static Target targets[2];
static int receiver, operations[8], nops, publications;
static float published[3];

static intptr_t __cdecl engine(int op,...){
 va_list args;
 Target *target;
 int entity_id;
 uintptr_t result=0;
 va_start(args,op);
 entity_id=va_arg(args,int);
 CHECK(entity_id==receiver && entity_id>=1 && entity_id<=2);
 target=targets+entity_id-1;
 CHECK(nops<(int)(sizeof(operations)/sizeof(operations[0])));
 operations[nops++]=op;
 switch(op){
 case FIND_BONE:
  CHECK(!strcmp(va_arg(args,const char*),"BIP01 HEAD"));
  result=BONE_INDEX;
  break;
 case CACHE_GATE:
  CHECK(va_arg(args,int)==BONE_INDEX);
  result=(uintptr_t)target->ready;
  break;
 case ANCESTOR_MASK: {
  uint32_t *mask;
  CHECK(va_arg(args,int)==BONE_INDEX);
  mask=va_arg(args,uint32_t*);
  memcpy(mask,target->mask,sizeof(target->mask));
  break;
 }
 case SAMPLE_LOCAL:
  CHECK(!memcmp(va_arg(args,const uint32_t*),target->mask,sizeof(target->mask)));
  break;
 case BUILD_MODEL:
  CHECK(!memcmp(va_arg(args,const uint32_t*),target->mask,sizeof(target->mask)));
  target->ready=1;
  break;
 case MATRIX_BASE:
  CHECK(target->ready);
  result=(uintptr_t)target->matrices;
  break;
 default:
  CHECK(0);
 }
 va_end(args);
 return (intptr_t)result;
}

static void __cdecl publish(const float *xyz){
 memcpy(published,xyz,sizeof(published));
 ++publications;
}

static void init_target(unsigned char *base,int id){
 Target *target=targets+id-1;
 unsigned char *entity=base+ENTITY_TABLE+ENTITY_SIZE*id;
 float *matrix=target->matrices[BONE_INDEX];
 memset(entity,0,ENTITY_SIZE);
 *(unsigned short *)(entity+ENTITY_INDEX)=(unsigned short)id;
 *(void **)(entity+ENTITY_ACTOR)=target->actor;
 *(void **)(entity+ENTITY_SENTIENT)=target->sentient;
 *(void **)target->actor=entity;
 *(void **)target->sentient=entity;
 CHECK(*(int *)(entity+ENTITY_CONTROLLER)==0);
 *(int *)(target->actor+ACTOR_STAMP)=950;
 target->mask[id]=UINT32_C(0x04000000);
 matrix[0]=matrix[5]=matrix[10]=matrix[15]=1.0f;
 matrix[12]=id*10.0f+1.0f;
 matrix[13]=id*10.0f+2.0f;
 matrix[14]=id*10.0f+3.0f;
}

static void check_query(GetEye get_eye,int *clock,int id,const int *pattern,int n,
                        const float xyz[3],const char *name){
 Target *target=targets+id-1;
 Target *neighbor=targets+2-id;
 unsigned char saved[sizeof(neighbor->actor)];
 int before=publications;
 int now=*clock;
 memcpy(saved,neighbor->actor,sizeof(saved));
 receiver=id;nops=0;
 get_eye(id);
 CHECK(nops==n);
 if(n)CHECK(!memcmp(operations,pattern,(size_t)n*sizeof(*pattern)));
 CHECK(publications==before+1 && *clock==now);
 CHECK(!memcmp(saved,neighbor->actor,sizeof(saved)));
 CHECK(*(int *)(target->actor+ACTOR_STAMP)==now);
 CHECK(!memcmp(target->actor+ACTOR_XYZ,xyz,12));
 CHECK(!memcmp(published,xyz,12));
 printf("ORIGINAL_EYE case=%s receiver=%d tick=%d imports=%d neighbor_preserved=1 xyz=%.0f,%.0f,%.0f\n",
        name,id,now,n,published[0],published[1],published[2]);
}

int main(int argc,char **argv){
 static const int cold[]={FIND_BONE,CACHE_GATE,ANCESTOR_MASK,SAMPLE_LOCAL,BUILD_MODEL,MATRIX_BASE};
 static const int ready[]={FIND_BONE,CACHE_GATE,MATRIX_BASE};
 static const float a0[]={11,12,13},b0[]={21,22,23},a1[]={111,12,13},b1[]={221,22,23};
 HMODULE module;
 unsigned char *base;
 Syscall original_engine;
 Publish original_publish;
 GetEye call;
 int *clock;
 unsigned short previous_cw, test_cw=0x027f;
 CHECK(argc==2);
 module=LoadLibraryExA(argv[1],NULL,LOAD_LIBRARY_SEARCH_DLL_LOAD_DIR|LOAD_LIBRARY_SEARCH_SYSTEM32);
 CHECK(module);
 base=(unsigned char *)module;
 clock=(int *)(base+LEVEL_TIME);
 init_target(base,1);
 init_target(base,2);
 original_engine=*(Syscall *)(base+SYSCALL_SLOT);
 original_publish=*(Publish *)(base+PUBLISH_SLOT);
 *(Syscall *)(base+SYSCALL_SLOT)=engine;
 *(Publish *)(base+PUBLISH_SLOT)=publish;
 call=(GetEye)(base+REGISTERED_GET_EYE);
 __asm fnstcw previous_cw
 __asm fldcw test_cw
 *clock=1000;
 check_query(call,clock,1,cold,6,a0,"first_cold");
 check_query(call,clock,2,cold,6,b0,"second_cold");
 targets[0].matrices[BONE_INDEX][12]+=100;
 targets[1].matrices[BONE_INDEX][12]+=200;
 check_query(call,clock,2,NULL,0,b0,"second_same_tick");
 check_query(call,clock,1,NULL,0,a0,"first_same_tick");
 *clock=1050;
 targets[1].ready=0;
 check_query(call,clock,2,cold,6,b1,"second_next_cold");
 check_query(call,clock,1,ready,3,a1,"first_next_ready");
 check_query(call,clock,1,NULL,0,a1,"first_next_cached");
 check_query(call,clock,2,NULL,0,b1,"second_next_cached");
 __asm fldcw previous_cw
 *(Syscall *)(base+SYSCALL_SLOT)=original_engine;
 *(Publish *)(base+PUBLISH_SLOT)=original_publish;
 CHECK(FreeLibrary(module));
 printf("ORIGINAL_EYE_RESULT cases=8 cold=3 ready=1 same_tick_cached=4 publications=%d receiver_isolation=8\n",publications);
 return 0;
}
