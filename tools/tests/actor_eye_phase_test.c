/* Characterize the real preparation boundary after E0095. No pose is supplied
 * by this fixture: current/map/resource authorities are explicit test leaves. */
#include "eye_phase_fixture.inc"
#include "eye_phase_owner.inc"

static unsigned eyeCases,eyeCallbacks,eyeFault;
static int eyeCurrent(void *context){
 C1ALCall *c=context;eyeCallbacks++;
 switch(eyeFault){
 case 1:return 0;
 case 2:cod1EntityGeneration[c->entity.slot]++;break;
 case 3:level.time++;break;
 case 4:((GscEntityRef*)c->source)->generation++;break;
 case 5:cod1ActorLookOperation.cancelled=1;break;
 }
 return 1;
}
static void eyeSetup(C1ALCall *c,GscEntityRef *q,GscEntityRef *copy,int tick,int mode){
 reset(tick,1000);cod1NativeAnimEnabled=mode;cod1FaceFrames[0].scripted=1;
 *q=cod1Actors[0].owner;*copy=*q;eyeCallbacks=eyeFault=0;
 memset(&cod1ActorLookOperation,0,sizeof(cod1ActorLookOperation));
 CHECK(ActorLookBegin(c,q,1000,q,sizeof(*q),copy,eyeCurrent,c));
 CHECK(eyeCallbacks==1&&ActorLookScope(c));eyeCallbacks=0;
}
static void eyeUnchanged(void){
 CHECK(!memcmp(cod1GenericActors,&headerBefore,sizeof(headerBefore)));
 CHECK(!memcmp(cod1GenericActors[0].nodes,nodeBefore,sizeof(nodeBefore)));
 CHECK(!memcmp(cod1GenericActors[0].notify,&notifyBefore,sizeof(notifyBefore)));
 /* The selected scripted flag was set by this fixture after reset. */
 faceBefore.scripted=1;
 CHECK(!memcmp(cod1FaceFrames,&faceBefore,sizeof(faceBefore)));
 CHECK(!cod1GenericOperation.busy&&!cod1GenericOperation.proposalStage);
}
/* Actual retail registered geteye -> sentient -> actor refresh -> world matrix.
 * ENGINE topology/ready-skeleton/matrix storage and VM publisher are authored
 * ABI leaves. This qualifies the GAME eye cache, not ENGINE pose sampling. */
static float eyeNativeBones[4][16],eyeNativePublished[3];
static unsigned eyeNativeQueries,eyeNativePublishedCount;
static intptr_t __cdecl eyeNativeSyscall(int kind,...){
 va_list ap;int entity,bone;va_start(ap,kind);entity=va_arg(ap,int);CHECK(entity==1);
 if(kind==0x83){const char *name=va_arg(ap,const char*);CHECK(!strcmp(name,"BIP01 HEAD"));eyeNativeQueries++;va_end(ap);return 3;}
 if(kind==0x78){bone=va_arg(ap,int);CHECK(bone==3);va_end(ap);return 1;}
 if(kind==0x84){va_end(ap);return (intptr_t)eyeNativeBones;}
 va_end(ap);CHECK(0);return 0;
}
static void __cdecl eyeNativePublish(const float *v){memcpy(eyeNativePublished,v,12);eyeNativePublishedCount++;}
static void eyeNativeContract(const char *path){
 HMODULE dll=LoadLibraryExA(path,NULL,LOAD_LIBRARY_SEARCH_DLL_LOAD_DIR|LOAD_LIBRARY_SEARCH_SYSTEM32);
 unsigned char *base=(unsigned char*)dll,*entity,*actor,*sentient;
 unsigned char actorBytes[0x280]={0},sentientBytes[0x100]={0};
 void (__cdecl *geteye)(int);intptr_t (__cdecl *oldSyscall)(int,...);void(__cdecl *oldPublisher)(const float*);
 unsigned short prior,cw=0x027f;float first[3];int *host;
 CHECK(dll);entity=base+0x12fa80+0x2c8;actor=actorBytes;sentient=sentientBytes;
 memset(entity,0,0x2c8);*(unsigned short*)(entity+6)=1;
 *(void**)(entity+0x108)=actor;*(void**)(entity+0x10c)=sentient;
 *(void**)actor=entity;*(void**)sentient=entity;
 *(int*)(actor+0x1a4)=950;host=(int*)(base+0x2db258);*host=1000;
 memset(eyeNativeBones,0,sizeof(eyeNativeBones));
 eyeNativeBones[3][0]=eyeNativeBones[3][5]=eyeNativeBones[3][10]=eyeNativeBones[3][15]=1;
 eyeNativeBones[3][12]=1;eyeNativeBones[3][13]=2;eyeNativeBones[3][14]=3;
 oldSyscall=*(intptr_t(__cdecl **)(int,...))(base+0xa4834);
 oldPublisher=*(void(__cdecl **)(const float*))(base+0xe99a0);
 *(intptr_t(__cdecl **)(int,...))(base+0xa4834)=eyeNativeSyscall;
 *(void(__cdecl **)(const float*))(base+0xe99a0)=eyeNativePublish;
 geteye=(void(__cdecl *)(int))(base+0x324f0);eyeNativeQueries=eyeNativePublishedCount=0;
 __asm fnstcw prior
 __asm fldcw cw
 geteye(1);CHECK(eyeNativeQueries==1&&eyeNativePublishedCount==1&&*(int*)(actor+0x1a4)==1000&&*host==1000);
 CHECK(!memcmp(eyeNativePublished,actor+0x1a8,12));memcpy(first,eyeNativePublished,12);
 /* The native per-tick cache intentionally survives a new skeleton value. */
 eyeNativeBones[3][12]+=100;
 geteye(1);CHECK(eyeNativeQueries==1&&eyeNativePublishedCount==2&&!memcmp(first,eyeNativePublished,12));
 *host=1050;geteye(1);CHECK(eyeNativeQueries==2&&eyeNativePublishedCount==3&&*(int*)(actor+0x1a4)==1050);
 CHECK(memcmp(first,eyeNativePublished,12)&&!memcmp(eyeNativePublished,actor+0x1a8,12));
 geteye(1);CHECK(eyeNativeQueries==2&&eyeNativePublishedCount==4&&*host==1050);
 __asm fldcw prior
 *(intptr_t(__cdecl **)(int,...))(base+0xa4834)=oldSyscall;
 *(void(__cdecl **)(const float*))(base+0xe99a0)=oldPublisher;
 FreeLibrary(dll);
}
int main(int argc,char **argv){
 unsigned mode,fault;C1ALCall call;GscEntityRef q,copy;
 CHECK(argc==2);eyeNativeContract(argv[1]);SAAssets();
 for(mode=0;mode<2;mode++){
  eyeSetup(&call,&q,&copy,950,mode);
  CHECK(ActorFaceClockSelected(0)&&ActorScriptedClockSelected(0));
  CHECK(!ActorLookPreparePose(&call)&&eyeCallbacks==1);
  CHECK(ActorLookScope(&call));eyeUnchanged();eyeCases++;
  /* The real GenericFrame rejects the selected owner, without calling the
   * caller or acquiring a generic mutation transaction. */
  eyeCallbacks=0;CHECK(!G_Cod1ActorGenericFrame(&q,1000,ActorLookFence,&call));
  CHECK(!eyeCallbacks);eyeUnchanged();eyeCases++;
  eyeSetup(&call,&q,&copy,1000,mode);
  CHECK(ActorLookPreparePose(&call)&&eyeCallbacks==2);eyeUnchanged();eyeCases++;
  eyeSetup(&call,&q,&copy,1050,mode);
  CHECK(!ActorLookPreparePose(&call)&&eyeCallbacks==1);eyeUnchanged();eyeCases++;
  for(fault=1;fault<=5;fault++){
   eyeSetup(&call,&q,&copy,1000,mode);eyeFault=fault;
   CHECK(!ActorLookPreparePose(&call)&&eyeCallbacks==1);
   eyeUnchanged();eyeCases++;
  }
 }
 cod1ActorLookOperation.busy=0;SACleanup();
 for(mode=0;mode<5;mode++)C1AR14_Free(saRoots[mode]);
 free(saATR);C1AGO14_Retire(&cod1GenericSourceOrder);
 printf("EYE_PHASE_RESULT cases=%u original_cache_cases=4 prior_selected_refused=1 current_selected_accepted=1 real_callback=1 unchanged_tree_clock=1\n",eyeCases);
 return 0;
}
