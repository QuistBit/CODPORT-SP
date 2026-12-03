/* Bounded real GetEye -> unmounted delegation -> FACE Matrix composition.
 * Clock selection, ENGINE FS/storage/map and outer Current are fixture leaves.
 * Numeric sampling, 2078-node owner, resources and DObj cache are production. */
#include <stdio.h>
#include <stdint.h>
#include <stdlib.h>
#include <string.h>
#include <inttypes.h>
#include <stdarg.h>
static int EFStoragePrivate(const void*,size_t);
static int ActorFaceTagPrivate(const void*,size_t);
static int ActorLookPrivate(const void*,size_t);
static int ActorScriptedClockSelected(unsigned);
static int ActorFaceClockSelected(unsigned);
static void EFObserveAcquire(const void*,const void*,int);
static unsigned efAllocationCalls,efFailAt;
static int EFTryAlloc(void){return ++efAllocationCalls!=efFailAt;}
typedef struct {void*p;size_t n;} EFAllocation;
static EFAllocation efAlloc[32768];static unsigned efLive;
static void EFNew(void*p,size_t n){unsigned i;if(!p)return;for(i=0;i<32768&&efAlloc[i].p;++i);if(i==32768)abort();efAlloc[i].p=p;efAlloc[i].n=n;++efLive;}
static void EFDrop(void*p){unsigned i;if(!p)return;for(i=0;i<32768&&efAlloc[i].p!=p;++i);if(i==32768)abort();efAlloc[i].p=NULL;efAlloc[i].n=0;--efLive;}
static void EFRealloc(void*old,void*p,size_t n){if(p){if(old)EFDrop(old);EFNew(p,n);}}
#include "eye_face_setanim.inc"
#include "../../src/game/bg_cod1_actor_look14.h"
#include "look_functions.inc"
#include "../../src/qcommon/cod1_actor_look_tree14.h"
#include "eye_face_frame.inc"
#include "eye_face_look_layout.inc"
#include "eye_face_face_layout.inc"
#include "eye_face_resources_layout.inc"
#include "eye_face_witness.inc"
#include "eye_face_build.inc"
static struct {uint64_t revision;} cod1ScriptedResources,cod1JumperResources;
static cod1ActorLease_t trainingJumperOwner;
static c1afu14Bank_t efBank;static c1anm14Metadata_t efBaseMetadata[42];static WitnessPrefix efWitness;
typedef struct {uint64_t eye,delegations,face,current,fences,opens,reads,closes,acquires,imports,rows,plans,planned,samples,sampled,builds,resets;} EFCounters;
static EFCounters efCount;
typedef struct {unsigned delegations,faceCalls,acquires,imports,rows,plans,planned,samples,sampled,builds,resets;} EFFacts;
static EFFacts efFacts,efPairNative;
#ifdef ACTOR_FLOAT_QUERY_TIMING
#define EFCOUNT(f,n) ((void)0)
#else
#define EFCOUNT(f,n) (efCount.f+=(uint64_t)(n))
#endif
static unsigned efExternal,efFaceFences,efFault,efFired,efCases,efPairs,efStateMatches,efRetries,efNested,efMatrixValid,efDenseValid;
static unsigned efInjectCurrent,efInjectFaceFence;static char efInjectFS;static FILE*efFile;
static float efMatrix[16];static c1aw14Pose_t efDensePose;
static GscSpatialNativeRequest efRequest;static GscSpatialNativeResult efReply;
static int ActorEyeInvoke(void*,const GscSpatialNativeRequest*,GscSpatialNativeResult*,char*,size_t,int(*)(void*),void*);
static int ActorFaceTagCurrent(const C1FActorTagCall*);
static void ActorFaceTagReset(void);
static void EFObserveAcquire(const void*r,const void*o,int imported){(void)r;++efFacts.acquires;EFCOUNT(acquires,1);if(o&&imported){++efFacts.imports;efFacts.rows+=C1GA_COUNT;EFCOUNT(imports,1);EFCOUNT(rows,C1GA_COUNT);}}
static int ActorFaceReady(uint64_t);
static int ActorScriptedReady(uint64_t e){(void)e;CHECK(0);return 0;}
static int ActorJumperReady(uint64_t e){(void)e;CHECK(0);return 0;}
static uint64_t ActorSourceTagRevision(uint64_t e){(void)e;CHECK(0);return 0;}
static int ActorFaceFrameClosure(const C1GARecord*r){(void)r;CHECK(0);return 0;}
static int ActorSourcePoseSelection(const C1GARecord*r){(void)r;CHECK(0);return -1;}
static int ActorSourceTagSample(C1FActorTagCall*c,C1FActorTagResource*r,c1ab14Accumulator_t*a,unsigned*n){(void)c;(void)r;(void)a;(void)n;CHECK(0);return 0;}
static int ActorPronePosePacket(const cod1ActorRecord_t*a,int n,float p[6]){(void)a;(void)n;(void)p;CHECK(0);return 0;}
static int ActorSourceTagChannels(C1FActorTagCall*c,C1FActorTagResource*r,const c1DObjBonePlan_t*p,const float f[6],c1ab14Accumulator_t*a,unsigned*n){(void)c;(void)r;(void)p;(void)f;(void)a;(void)n;CHECK(0);return 0;}
static int ActorScriptedSamplerBank(const c1ad14Resource_t*r,c1ast14Bank_t*b){(void)r;(void)b;CHECK(0);return 0;}
int G_Cod1ActorScriptedSampleFull(const GscEntityRef*r,int n,float a[98],float p[2][21],float f[2][25],int(*c)(void*),void*x){(void)r;(void)n;(void)a;(void)p;(void)f;(void)c;(void)x;CHECK(0);return 0;}
static int TurretAnimationMapCurrent(uint64_t r){return saResourceReady&&r==cod1TurretAnimationReceipt&&cod1EntityEpoch==77;}
int G_Cod1ActorGenericFrame(const GscEntityRef*r,int n,int(*c)(void*),void*x){(void)r;(void)n;(void)c;(void)x;CHECK(0);return 0;}
int G_Cod1StandingNode(const float*p,const GscNodeRef*o,GscNodeRef*n){(void)p;(void)o;(void)n;CHECK(0);return 0;}
const GscSpatialNativeHost*G_Cod1SpatialNativeHost(void){CHECK(0);return NULL;}
int G_Cod1TurretActorTagMatrix(const GscEntityRef*r,const char*s,int n,float o[16],int(*c)(void*),void*x){(void)r;(void)s;(void)n;(void)o;(void)c;(void)x;CHECK(0);return 0;}
int G_Cod1TurretActorTagWorld(const GscEntityRef*r,const char*s,int n,float o[3],float a[3],int(*c)(void*),void*x){(void)r;(void)s;(void)n;(void)o;(void)a;(void)c;(void)x;CHECK(0);return 0;}
int G_Cod1ActorUnmountedSample(const GscEntityRef*r,int n,float a[98],float p[2][21],int(*c)(void*),void*x){(void)r;(void)n;(void)a;(void)p;(void)c;(void)x;CHECK(0);return 0;}
static void EFFault(void){unsigned i=efRequest.receiver.slot-MAX_CLIENTS;C1GARecord*r=cod1GenericActors+i;CHECK(!efFired);efFired=1;
 switch(efFault){case 1:break;case 2:ActorFaceTagReset();break;case 3:++cod1Actors[i].defaults.lifeWords[0];break;case 4:++r->revision;break;case 5:r->notify=NULL;break;case 6:++cod1EntityGeneration[efRequest.receiver.slot];break;default:CHECK(0);}}
static void EFFS(char c){if(!efFired&&efInjectFS==c)EFFault();}
int trap_FS_FOpenFile(const char*path,fileHandle_t*f,fsMode_t mode){unsigned i;char expected[256],local[32];int kind=-1;long n;EFCOUNT(opens,1);CHECK(mode==FS_READ&&!efFile);*f=0;
 for(i=0;i<efWitness.models;++i){sprintf(expected,"xmodel/%s",efWitness.model[i]);if(!_stricmp(expected,path)){kind=0;break;}sprintf(expected,"xmodelparts/%s",efWitness.parts[i]);if(!_stricmp(expected,path)){kind=1;break;}}
 CHECK(kind>=0);sprintf(local,"%u.%s",i,kind?"parts":"model");efFile=fopen(local,"rb");CHECK(efFile&&!fseek(efFile,0,SEEK_END)&&(n=ftell(efFile))>0&&!fseek(efFile,0,SEEK_SET));*f=1;EFFS('O');return(int)n;}
void trap_FS_Read(void*p,int n,fileHandle_t f){EFCOUNT(reads,1);CHECK(f==1&&efFile&&n>0&&fread(p,1,(size_t)n,efFile)==(size_t)n);EFFS('R');}
void trap_FS_FCloseFile(fileHandle_t f){EFCOUNT(closes,1);CHECK(f==1&&efFile&&!fclose(efFile));efFile=NULL;EFFS('C');}
void QDECL Com_sprintf(char*d,int n,const char*f,...){va_list a;va_start(a,f);vsnprintf(d,(size_t)n,f,a);va_end(a);}
static int EFCurrent(void*x){(void)x;++efExternal;EFCOUNT(current,1);
 if(!efFired&&((efInjectCurrent&&efExternal==efInjectCurrent)||(efInjectFaceFence&&efFaceFences==efInjectFaceFence)))EFFault();
 if(efNested&&cod1FaceTagOperation){unsigned action=efNested;float m[16];GscSpatialNativeResult q;efNested=0;memset(m,0x6d,sizeof(m));memset(&q,0x6d,sizeof(q));
  if(action==1){float sentinel[16];memcpy(sentinel,m,64);CHECK(!G_Cod1ActorFaceTagMatrix(&efRequest.receiver,"TAG_EYE",level.time,m,EFCurrent,NULL)&&!memcmp(m,sentinel,64));}else{GscSpatialNativeResult sentinel=q;CHECK(!ActorEyeInvoke(NULL,&efRequest,&q,saError,sizeof(saError),EFCurrent,NULL)&&!memcmp(&q,&sentinel,sizeof(q)));}}
 return !(efFired&&efFault==1);}
static int EFFence(C1FActorTagCall*c);
static int EFDenseBuild(const c1ad14Resource_t*r,const c1ab14Accumulator_t*a,unsigned n,c1aw14Pose_t*p){int ok=C1AD14_Build(r,a,n,p);if(ok){efDensePose=*p;efDenseValid=1;}return ok;}
static c1DObjBones_t*EFServerBones(unsigned i,const c1ad14Resource_t*r,const C1ActorBoneKey*k){uint64_t s=cod1ActorServerBones[i].serial;c1DObjBones_t*p=ActorServerBonesFor(i,r,k);if(p&&s!=cod1ActorServerBones[i].serial){++efFacts.resets;EFCOUNT(resets,1);}return p;}
static int EFPlan(const c1DObjBones_t*c,unsigned n,c1DObjBonePlan_t*p){int ok=C1DObjPlanBone(c,n,p);++efFacts.plans;EFCOUNT(plans,1);if(ok){efFacts.planned+=p->count;EFCOUNT(planned,p->count);}return ok;}
static int EFSample(const c1ast14Bank_t*b,const c1ast14Node_t*n,unsigned c,const unsigned char lane[128],unsigned count,c1ab14Accumulator_t*out,unsigned cap){++efFacts.samples;efFacts.sampled+=count;EFCOUNT(samples,1);EFCOUNT(sampled,count);return C1AST14_SampleBones(b,n,c,lane,count,out,cap);}
static int EFBuild(c1DObjBones_t*b,const c1DObjBonePlan_t*p,const c1ab14Accumulator_t*a){++efFacts.builds;EFCOUNT(builds,1);return C1DObjBuildBones(b,p,a);}
#include "eye_face_generic.inc"
#include "eye_face_bank.inc"
#define malloc SAMalloc
#define calloc SACalloc
#define free SAFree
#define memcpy SACopy
#include "eye_face_sample.inc"
#define ActorFaceTagFence EFProductionFence
#include "eye_face_fence.inc"
#undef ActorFaceTagFence
static int ActorFaceTagFence(C1FActorTagCall*c){++efFaceFences;EFCOUNT(fences,1);return EFProductionFence(c);}
#define ActorFaceTagFence ActorFaceTagFence
#define ActorServerBonesFor EFServerBones
#define C1DObjPlanBone EFPlan
#define C1AST14_SampleBones EFSample
#define C1DObjBuildBones EFBuild
#define C1AD14_Build EFDenseBuild
#define G_Cod1ActorFaceTagMatrix EFProductionFaceMatrix
#include "eye_face_face_functions.inc"
#undef G_Cod1ActorFaceTagMatrix
#undef C1AD14_Build
#undef C1DObjBuildBones
#undef C1AST14_SampleBones
#undef C1DObjPlanBone
#undef ActorServerBonesFor
#undef ActorFaceTagFence
int G_Cod1ActorFaceTagMatrix(const GscEntityRef*a,const char*n,int t,float out[16],int(*c)(void*),void*x){int ok;++efFacts.faceCalls;EFCOUNT(face,1);ok=EFProductionFaceMatrix(a,n,t,out,c,x);if(ok){memcpy(efMatrix,out,64);efMatrixValid=1;}return ok;}
#include "../../src/game/gsc_host/g_cod1_actor_group_bones.inc"
#define G_Cod1ActorUnmountedTagMatrix EFProductionUnmountedMatrix
#include "eye_face_unmounted.inc"
#undef G_Cod1ActorUnmountedTagMatrix
int G_Cod1ActorUnmountedTagMatrix(const GscEntityRef*a,const char*n,int t,float out[16],int(*c)(void*),void*x){++efFacts.delegations;EFCOUNT(delegations,1);return EFProductionUnmountedMatrix(a,n,t,out,c,x);}
#include "eye_face_eye.inc"
#undef memcpy
#undef free
#undef calloc
#undef malloc
static int EFStoragePrivate(const void*p,size_t n){return ActorFaceTagPrivate(p,n)||ActorLookPrivate(p,n)||ActorOverlap(p,n,cod1FaceFrames,sizeof(cod1FaceFrames))||ActorOverlap(p,n,&cod1FaceResources,sizeof(cod1FaceResources));}
static uint64_t EFHash(const void*p,size_t n){uint64_t h=UINT64_C(14695981039346656037);const unsigned char*b=p;while(n--){h^=*b++;h*=UINT64_C(1099511628211);}return h;}
/* Pointer encodings occur only in this within-process before/after assertion.
 * No ASLR-dependent value is emitted as a cross-process semantic oracle. */
static uint64_t EFWorldState(void){uint64_t h=0;unsigned i;for(i=0;i<32;++i){const C1GARecord*r=cod1GenericActors+i;h=h*UINT64_C(1099511628211)^EFHash(r,sizeof(*r));if(r->used){CHECK(r->nodes&&r->notify&&r->names&&r->notify->nameCount<=C1GA_COUNT);h=h*UINT64_C(1099511628211)^EFHash(r->nodes,C1GA_COUNT*sizeof(*r->nodes));h=h*UINT64_C(1099511628211)^EFHash(r->notify,sizeof(*r->notify));h=h*UINT64_C(1099511628211)^EFHash(r->names,r->notify->nameCount*sizeof(*r->names));}}return h;}
static void EFAssets(void){unsigned i;char path[32];size_t n;void*p;FILE*f=fopen("witness.bin","rb");CHECK(f&&fread(&efWitness,sizeof(efWitness),1,f)==1&&!fclose(f));CHECK(efWitness.magic==0x31574154&&efWitness.models==4&&efWitness.bones==104&&efWitness.bone==77);SAAssets();
 for(i=0;i<47;++i){sprintf(path,"%u.clip",i<42?i+5:i-42);p=SAReadFile(path,&n);CHECK(C1AFU14_Add(&efBank,i,p,n));free(p);}CHECK(C1AFU14_Ready(&efBank));cod1GenericUnmountedBank=efBank.base;
 for(i=0;i<5;++i){cod1FaceResources.root[i]=efBank.faceRoot[i];cod1FaceResources.body[i]=efBank.faceBody[i];}
 for(i=0;i<C1AFU14_NODES;++i)if(c1afu14Definitions[i].leaf>=0&&c1afu14Definitions[i].leaf<42){unsigned leaf=(unsigned)c1afu14Definitions[i].leaf,n=c1afu14Definitions[i].ordinal;const c1ar14Root_t*r=leaf<2?efBank.base.root[leaf]:efBank.base.look.root[leaf-2];cod1LocoResources.leaf[n].root=r;if(leaf<2){CHECK(C1ANM14_Build(r,efBaseMetadata+leaf));cod1LocoResources.metadata[n]=efBaseMetadata+leaf;}else CHECK(!r->intervals&&!r->noteCount);}
 cod1FaceResources.epoch=77;cod1FaceResources.revision=11;cod1GenericLookEpoch=77;cod1GenericLookRevision=13;cod1ScriptedResources.revision=17;}
static void EFWorld(unsigned owners){unsigned i,j;efFailAt=0;ActorFaceTagReset();memset(cod1FaceFrames,0,sizeof(cod1FaceFrames));SAWorld(owners,1);saBlend=0;
 for(i=0;i<owners;++i){cod1ActorRecord_t*a=cod1Actors+i;CHECK(SAInvoke(i,saTargets[2],.5f));CHECK(ActorXAnimAcquire(cod1GenericActors+i)&&cod1ActorXAnim[i].tree.serverPoseRevision);a->dobj.present=1;a->dobj.summary.modelCount=4;a->dobj.summary.topologySerial=1;a->modelComposition.descriptorCount=4;
  for(j=0;j<4;++j){sprintf(a->modelComposition.descriptors[j].model,"xmodel/%s",efWitness.model[j]);strcpy(a->modelComposition.descriptors[j].tag,efWitness.attachment[j]);}g_entities[a->owner.slot].r.currentOrigin[0]=100+(float)i;g_entities[a->owner.slot].r.currentOrigin[1]=-32;g_entities[a->owner.slot].r.currentOrigin[2]=7;
  cod1FaceFrames[i].selected=1;cod1FaceFrames[i].lease=cod1GenericActors[i].lease;cod1FaceFrames[i].runtime=71;cod1FaceFrames[i].catalog=73;cod1FaceFrames[i].identity=cod1GenericActors[i].notify->ownerIdentity;cod1FaceFrames[i].tick=level.time;}
 cod1NativeAnimEnabled=cod1NativeDObjEnabled=1;memset(&cod1ActorLookOperation,0,sizeof(cod1ActorLookOperation));efExternal=efFaceFences=efFault=efFired=efInjectCurrent=efInjectFaceFence=efNested=efFailAt=0;efInjectFS=0;memset(&efCount,0,sizeof(efCount));}
static int EFQuery(unsigned actor,int native){int ok;memset(&efRequest,0,sizeof(efRequest));efRequest.receiver=cod1Actors[actor].owner;efRequest.kind=GSC_SPATIAL_GET_EYE;efRequest.now_ms=level.time;memset(&efReply,0x6d,sizeof(efReply));memset(&efFacts,0,sizeof(efFacts));efMatrixValid=efDenseValid=0;cod1NativeDObjEnabled=native;efAllocationCalls=0;EFCOUNT(eye,1);ok=ActorEyeInvoke(NULL,&efRequest,&efReply,saError,sizeof(saError),EFCurrent,NULL);CHECK(!efFile&&!cod1FaceTagOperation&&!cod1FaceTagBusy&&!cod1ActorLookOperation.busy&&!cod1ActorLookOperation.stage);return ok;}
static void EFPair(unsigned actor){float matrix[16];GscSpatialNativeResult reply;unsigned n;uint64_t world=EFWorldState();CHECK(EFQuery(actor,1)&&efMatrixValid&&efFacts.delegations==1&&efFacts.faceCalls>=1);efPairNative=efFacts;memcpy(matrix,efMatrix,64);reply=efReply;CHECK(EFQuery(actor,0)&&efMatrixValid&&efDenseValid&&efFacts.delegations==1&&efFacts.faceCalls==1&&!memcmp(matrix,efMatrix,64)&&!memcmp(&reply,&efReply,sizeof(reply)));
 for(n=0;n<104;++n)if(C1DObjBoneReady(&cod1ActorServerBones[actor].bones,n)){CHECK(!memcmp(cod1ActorServerBones[actor].bones.pose.q[n],efDensePose.q[n],16)&&!memcmp(cod1ActorServerBones[actor].bones.pose.matrix[n],efDensePose.matrix[n],64));}CHECK(EFWorldState()==world);++efStateMatches;++efPairs;}
static void EFPrint(const char*name,int accepted){uint32_t bits[3];const EFFacts*f=accepted?&efPairNative:&efFacts;memcpy(bits,efReply.vector,12);printf("EYE_FACE_CASE {\"case\":%u,\"name\":\"%s\",\"accepted\":%s,\"matrix_hash\":\"%016" PRIx64 "\",\"reply_hash\":\"%016" PRIx64 "\",\"vector_bits\":[%u,%u,%u],\"callbacks\":%u,\"fault_fired\":%u,\"delegations\":%u,\"face_calls\":%u,\"acquires\":%u,\"imports\":%u,\"import_rows\":%u,\"plans\":%u,\"planned_rows\":%u,\"samples\":%u,\"sampled_rows\":%u,\"builds\":%u,\"cache_resets\":%u}\n",efCases,name,accepted?"true":"false",efMatrixValid?EFHash(efMatrix,64):0,EFHash(&efReply,sizeof(efReply)),bits[0],bits[1],bits[2],efExternal,efFired,f->delegations,f->faceCalls,f->acquires,f->imports,f->rows,f->plans,f->planned,f->samples,f->sampled,f->builds,f->resets);
 printf("EYE_FACE_COUNTERS {\"case\":%u,\"eye\":%" PRIu64 ",\"delegations\":%" PRIu64 ",\"face\":%" PRIu64 ",\"current\":%" PRIu64 ",\"fences\":%" PRIu64 ",\"opens\":%" PRIu64 ",\"reads\":%" PRIu64 ",\"closes\":%" PRIu64 ",\"acquires\":%" PRIu64 ",\"imports\":%" PRIu64 ",\"rows\":%" PRIu64 ",\"plans\":%" PRIu64 ",\"planned\":%" PRIu64 ",\"samples\":%" PRIu64 ",\"sampled\":%" PRIu64 ",\"builds\":%" PRIu64 ",\"resets\":%" PRIu64 "}\n",efCases,efCount.eye,efCount.delegations,efCount.face,efCount.current,efCount.fences,efCount.opens,efCount.reads,efCount.closes,efCount.acquires,efCount.imports,efCount.rows,efCount.plans,efCount.planned,efCount.samples,efCount.sampled,efCount.builds,efCount.resets);++efCases;}
int main(int argc,char**argv){unsigned i;C1GANotifyState*notify;unsigned live;static const char*positive[]={"cold_native_dense","warm_native_dense","world_transform","pose_change","cold_owner","owners32"};if(argc!=1)return 2;
 printf("EYE_FACE_LAYOUT {\"actor\":%zu,\"entity\":%zu,\"generic\":%zu,\"eye_snapshot\":%zu,\"frame\":%zu,\"face_call\":%zu,\"face_resource\":%zu,\"xanim\":%zu,\"ordinals\":2078,\"owners\":32,\"models\":4,\"bones\":104,\"tag\":77}\n",sizeof(cod1ActorRecord_t),sizeof(gentity_t),sizeof(C1GARecord),sizeof(C1ALEyeSnapshot),sizeof(C1FaceFrame),sizeof(C1FActorTagCall),sizeof(C1FActorTagResource),sizeof(C1ActorXAnim));EFAssets();live=efLive;
 for(i=0;i<6;++i){uint64_t serial=0,pose=0;EFWorld(i==5?32:1);if(i==1||i==2||i==3){EFPair(0);serial=cod1ActorServerBones[0].serial;pose=cod1ActorXAnim[0].tree.serverPoseRevision;}if(i==2)g_entities[MAX_CLIENTS].r.currentOrigin[0]+=23;if(i==3){CHECK(SAInvoke(0,saTargets[2],.75f));CHECK(ActorXAnimAcquire(cod1GenericActors)&&cod1ActorXAnim[0].tree.serverPoseRevision>pose);}if(i==4)ActorXAnimRetire(0);
  if(i==5){unsigned a;for(a=0;a<32;++a)EFPair(a);}else EFPair(0);
  if(i==1||i==2)CHECK(cod1ActorServerBones[0].serial==serial&&cod1ActorXAnim[0].tree.serverPoseRevision==pose&&!efPairNative.planned&&!efPairNative.samples&&!efPairNative.builds&&!efPairNative.resets);
  if(i==3)CHECK(cod1ActorServerBones[0].serial>serial&&efPairNative.resets==1&&efPairNative.planned==9&&efPairNative.builds==1);
  if(i==4)CHECK(efPairNative.imports==1&&efPairNative.rows==2078);EFPrint(positive[i],1);}
 {float beforeMatrix[16],beforeEye[3];uint64_t pose;unsigned target=0;EFWorld(1);EFPair(0);memcpy(beforeMatrix,efMatrix,64);memcpy(beforeEye,efReply.vector,12);pose=cod1ActorXAnim[0].tree.serverPoseRevision;
  for(i=0;i<C1AFU14_NODES;++i)if(c1afu14Definitions[i].leaf==6)target=c1afu14Definitions[i].ordinal;CHECK(target==2041&&!strcmp(cod1GenericNames[target].name,"stand_aim_look_left_90"));CHECK(SAInvoke(0,target,1)&&ActorXAnimAcquire(cod1GenericActors)&&cod1ActorXAnim[0].tree.serverPoseRevision>pose);EFPair(0);CHECK(memcmp(beforeMatrix,efMatrix,64)&&memcmp(beforeEye,efReply.vector,12)&&efPairNative.resets==1&&efPairNative.planned==9);
  printf("EYE_FACE_ANIMATION {\"ordinal\":2041,\"clip\":\"stand_aim_look_left_90\",\"matrix_changed\":true,\"translation_changed\":true,\"before_matrix_hash\":\"%016" PRIx64 "\",\"after_matrix_hash\":\"%016" PRIx64 "\",\"before_eye_hash\":\"%016" PRIx64 "\",\"after_eye_hash\":\"%016" PRIx64 "\",\"transform_changed\":false}\n",EFHash(beforeMatrix,64),EFHash(efMatrix,64),EFHash(beforeEye,12),EFHash(efReply.vector,12));EFPrint("animated_head_look",1);}
 for(i=0;i<10;++i){EFWorld(1);notify=cod1GenericActors[0].notify;efFault=i<3||i==9?2:i==3?3:i==4?4:i==5?5:i==6?6:1;
  if(i<3)efInjectFS="ORC"[i];else if(i==7)efInjectCurrent=1;else{EFPair(0);efFaceFences=0;efInjectFaceFence=2;}
  CHECK(!EFQuery(0,1)&&efFired);if(i==5)cod1GenericActors[0].notify=notify;{GscSpatialNativeResult sentinel;memset(&sentinel,0x6d,sizeof(sentinel));CHECK(!memcmp(&sentinel,&efReply,sizeof(sentinel)));}EFPrint(i<3?(i==0?"reset_open":i==1?"reset_read":"reset_close"):i==3?"actor_mutation":i==4?"generic_revision":i==5?"null_notify":i==6?"generation_change":i==7?"current_refusal":i==8?"warm_current_refusal":"warm_resource_reset",0);if(i==9){EFPair(0);++efRetries;}}
 EFWorld(1);efNested=1;EFPair(0);EFPrint("public_face_reentry",1);EFWorld(1);efNested=2;CHECK(!EFQuery(0,1));EFPrint("public_eye_reentry",0);
 for(i=1;i<=2;++i){GscSpatialNativeResult sentinel;EFWorld(1);efFailAt=i;CHECK(!EFQuery(0,1));memset(&sentinel,0x6d,sizeof(sentinel));CHECK(!memcmp(&sentinel,&efReply,sizeof(sentinel)));efFailAt=0;EFPrint(i==1?"eye_allocation_refusal":"face_allocation_refusal",0);EFPair(0);++efRetries;}
 {cod1ActorLease_t lease;EFWorld(1);ActorXAnimRetire(0);lease=cod1GenericActors[0].lease;ActorGenericFreeOwned(cod1GenericActors);CHECK(ActorGenericFresh(cod1GenericActors,&lease,71,73,level.time));CHECK(ActorXAnimAcquire(cod1GenericActors)&&cod1ActorXAnim[0].tree.serverPoseRevision>0);printf("EYE_FACE_POSE_DOMAIN {\"scope\":\"fresh-valid-acquire\",\"pose_revision\":%" PRIu64 ",\"zero_pose_in_this_setup\":false,\"defensive_zero_pose_tested\":false}\n",cod1ActorXAnim[0].tree.serverPoseRevision);}
 ActorFaceTagReset();SACleanup();CHECK(efLive==live);C1AGO14_Retire(&cod1GenericSourceOrder);C1AFU14_Free(&efBank);memset(&cod1GenericUnmountedBank,0,sizeof(cod1GenericUnmountedBank));for(i=0;i<5;++i)C1AR14_Free(saRoots[i]);free(saATR);CHECK(!efLive);
 printf("EYE_FACE_RESULT {\"schema\":1,\"cases\":%u,\"native_dense_matches\":%u,\"generic_owned_fingerprint_checks\":%u,\"same_world_retry_matches\":%u,\"owners\":32,\"ordinals\":2078,\"models\":4,\"bones\":104,\"tag\":77,\"tracked_live\":0,\"source_pose\":false,\"scripted\":false,\"performance_claim\":false}\n",efCases,efPairs,efStateMatches,efRetries);
 printf("EYE_FACE_SOURCE {\"schema\":1,\"build_id\":\"%s\",\"configuration\":\"%s\",\"source_mode\":\"actual-production\",\"overlay_applied\":false}\n",EF_BUILD_ID,EF_CONFIGURATION);puts("EYE_FACE_CLEANUP PASS");return 0;}
