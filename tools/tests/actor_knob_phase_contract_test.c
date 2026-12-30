/* New caller/transaction phase witness. Real original registered GAME method;
 * VM accessors and ENGINE101 backend are authored leaves, not an ENGINE test.
 * Current resource/dispatch classifiers use the retained declared fixture. */
#include "phase_fixture.inc"
#include "bg_cod1_actor_look14.h"
#include "phase_look.inc"
#include <windows.h>
#include <float.h>
static unsigned nativeCases,componentCases,paramCount,nativeCalls,animCalls,floatCalls;
static unsigned nativeArgs[8];static float nativeScalars[3];static void*nativeTree;
static c1anm14Metadata_t knobMetadata[42];
static unsigned __cdecl NativeCount(void){return paramCount;}
static unsigned __cdecl NativeAnimation(unsigned index,void*tree){CHECK(tree==nativeTree&&index<2);animCalls++;return 0x10000u+(index?2040:2044);}
static float __cdecl NativeFloat(unsigned index){CHECK(index>=2&&index<paramCount);floatCalls++;return nativeScalars[index-2];}
static void __cdecl NativeError(const char*s,...){(void)s;CHECK(0);}
static intptr_t __cdecl NativeSyscall(unsigned method,...){va_list a;unsigned i;
 CHECK(method==101);nativeCalls++;va_start(a,method);for(i=0;i<8;i++)nativeArgs[i]=va_arg(a,unsigned);va_end(a);return 0;
}
static void NativeContract(const char*path){HMODULE dll=LoadLibraryExA(path,NULL,LOAD_LIBRARY_SEARCH_DLL_LOAD_DIR|LOAD_LIBRARY_SEARCH_SYSTEM32);
 unsigned char *b=(unsigned char*)dll,*entity,entityBefore[0x2c8],actor[0x280],actorBefore[0x280],tree[64],treeBefore[64];
 unsigned i,j;void*saved[8];const unsigned slots[]={0xa4834,0xe9974,0xe9940,0xe9948,0xe99ec,0xe99f4,0xe99f8,0xe9aa0};
 void(__cdecl*method)(int);unsigned short cw,prior=0x027f;int*host;
 CHECK(dll);entity=b+0x12fa80+0x2c8;memset(entity,0,0x2c8);entity[0]=11;*(unsigned short*)(entity+6)=1;
 memset(actor,0x5a,sizeof(actor));memset(tree,0x6a,sizeof(tree));nativeTree=tree;
 *(void**)(entity+0x108)=actor;*(void**)(b+0x2db23c)=actor;*(void**)(b+0x2dfcf0)=tree;
 method=(void(__cdecl*)(int))(b+0x37410);host=(int*)(b+0x2db258);
 for(i=0;i<8;i++)saved[i]=*(void**)(b+slots[i]);
 *(void**)(b+slots[0])=NativeSyscall;*(void**)(b+slots[1])=NativeCount;*(void**)(b+slots[2])=NativeAnimation;*(void**)(b+slots[3])=NativeFloat;
 for(i=4;i<8;i++)*(void**)(b+slots[i])=NativeError;
 __asm fnstcw cw
 __asm fldcw prior
 for(i=0;i<8;i++){
  float expected[3]={1,.2f,1};unsigned raw[3];paramCount=2+i%4;nativeCalls=animCalls=floatCalls=0;
  nativeScalars[0]=i<4?0:.75f;nativeScalars[1]=.125f;nativeScalars[2]=2;
  for(j=0;j<paramCount-2;j++)expected[j]=nativeScalars[j];memcpy(raw,expected,12);
  *host=i<4?1000:1050;*(int*)(actor+0x1a4)=i<4?950:1000;
  memcpy(entityBefore,entity,sizeof(entityBefore));memcpy(actorBefore,actor,sizeof(actor));memcpy(treeBefore,tree,sizeof(tree));
  method(1);
  CHECK(nativeCalls==1&&animCalls==2&&floatCalls==paramCount-2);
  CHECK(nativeArgs[0]==(unsigned)nativeTree&&nativeArgs[1]==2044&&nativeArgs[2]==2040&&!memcmp(nativeArgs+3,raw,12)&&!nativeArgs[6]&&!nativeArgs[7]);
  CHECK(*host==(i<4?1000:1050)&&!memcmp(entityBefore,entity,sizeof(entityBefore))&&!memcmp(actorBefore,actor,sizeof(actor))&&!memcmp(treeBefore,tree,sizeof(tree)));nativeCases++;
 }
 __asm fldcw cw
 for(i=0;i<8;i++)*(void**)(b+slots[i])=saved[i];FreeLibrary(dll);
}
static void ComponentContract(void){unsigned mode,current,actor=0;C1GARecord*r,stage;C1FaceFrame*f;GscActorAnimationRequest q;uint64_t revision;unsigned char*before;
 SAAssets();before=malloc(C1GA_COUNT*sizeof(c1atl14Node_t));CHECK(before);
 /* Existing original C1AUT bank, including the zero-interval Look clips.
  * Do not substitute bind data or waive active-resource admission. */
 for(mode=0;mode<42;mode++){char path[32];size_t bytes;void*p;sprintf(path,"%u.clip",mode+5);p=SAReadFile(path,&bytes);CHECK(C1AUT14_Add(&cod1GenericUnmountedBank,mode,p,bytes));free(p);}
 CHECK(C1AUT14_Ready(&cod1GenericUnmountedBank));cod1GenericLookEpoch=77;
 for(mode=0;mode<42;mode++){unsigned ordinal=ActorGenericOrdinal(c1aut14Names[mode]);const c1ar14Root_t*root=mode<2?cod1GenericUnmountedBank.root[mode]:cod1GenericLookBank.root[mode-2];
  CHECK(ordinal&&C1AGM14_Build(root,knobMetadata+mode));cod1LocoResources.leaf[ordinal].root=(c1ar14Root_t*)root;cod1LocoResources.metadata[ordinal]=knobMetadata+mode;}
 for(mode=0;mode<3;mode++)for(current=0;current<2;current++){
  SAWorld(1,mode);r=cod1GenericActors;r->tick=950;level.time=current?950:1000;level.previousTime=current?900:950;level.framenum=11;
  memset(cod1FaceFrames,0,sizeof(cod1FaceFrames));f=cod1FaceFrames;f->selected=1;f->scripted=1;f->gameFrame=10;f->tick=950;f->lease=r->lease;f->runtime=r->runtime;f->catalog=r->catalog;f->identity=r->notify->ownerIdentity;
  q=SARequest(0,2044,1);q.method=GSC_ACTOR_ANIMATION_KNOB_ALL;q.animation[1]=SARequest(0,ActorGenericOrdinal("look_left"),1).animation[0];
  CHECK(q.animation[1].ordinal==2040&&!strcmp(q.animation[0].name,"stand_alertB_look_left_90"));
  if(!mode&&!current)printf("KNOB_PHASE_SOURCE target=%u name=%s parent=%u stop=%u stop_name=%s\n",q.animation[0].ordinal,q.animation[0].name,cod1GenericDefinitions[2044].parent,q.animation[1].ordinal,q.animation[1].name);
  memcpy(before,r->nodes,C1GA_COUNT*sizeof(*r->nodes));revision=r->revision;
  {int ok=ActorGenericInvoke(NULL,&q,saError,sizeof(saError),SACurrent,&actor);if(ok!=(int)current)fprintf(stderr,"phase mode=%u current=%u accepted=%d error=%s\n",mode,current,ok,saError);CHECK(ok==(int)current);}
  CHECK(r->tick==950&&f->tick==950&&!f->open&&!f->count&&!f->poisoned&&r->revision==revision+current);
  if(current)CHECK(r->nodes[2044].goalWeight==1);
  else CHECK(strstr(saError,"generic core line=")&&!memcmp(before,r->nodes,C1GA_COUNT*sizeof(*r->nodes)));
  componentCases++;
  /* Actual pure command body can change goals at the prior tree tick.
   * This unpublished clone is discarded; it grants no real phase authority. */
  memset(&stage,0,sizeof(stage));CHECK(ActorGenericClone(&stage,r));q.now_ms=1000;
  CHECK(ActorGenericMutate(&stage,&q)&&stage.tick==950&&stage.nodes[2044].goalWeight==1);
  if(!current)CHECK(!memcmp(r->nodes,before,C1GA_COUNT*sizeof(*r->nodes)));
  ActorGenericFreeOwned(&stage);componentCases++;
 }
 free(before);SACleanup();C1AUT14_Free(&cod1GenericUnmountedBank);for(mode=0;mode<5;mode++)C1AR14_Free(saRoots[mode]);free(saATR);C1AGO14_Retire(&cod1GenericSourceOrder);
}
int main(int argc,char**argv){CHECK(argc==2);NativeContract(argv[1]);ComponentContract();printf("KNOB_PHASE_CONTRACT_RESULT original_calls=%u component_cases=%u original_command_only=1 production_fix=0\n",nativeCases,componentCases);return 0;}
