/* Existing GAME GetEye/FACE on original resources. E30 authority boundaries
 * remain explicit. Only the finite warmed request loop is CPU-quiet. */
#include <stdio.h>
#include <stdlib.h>
#include <stdint.h>
#include <string.h>
#include <inttypes.h>
typedef struct {
 uint64_t allocations,allocationBytes,frees,reallocations,reallocationBytes,copies,copyBytes;
 uint64_t currents,lookScopes,goalBuffers,goalLeases,faceFences,faceCurrents;
 uint64_t acquires,imports,importRows,cacheLookups,plans,plannedRows,samples,sampledRows,builds;
 uint64_t denseSamples,denseBuilds,nativeWorld,denseWorld,faceMatrices,unmountedMatrices;
} BFBCounters;
static BFBCounters bfbCounters;
#if EFB_CPU_QUIET
#define BFB_COUNT(f,n) ((void)0)
__forceinline static void*BFBMalloc(size_t n){return malloc(n);}
__forceinline static void*BFBCalloc(size_t n,size_t w){return calloc(n,w);}
__forceinline static void*BFBRealloc(void*p,size_t n){return realloc(p,n);}
__forceinline static void BFBFree(void*p){free(p);}
__forceinline static void*BFBCopy(void*a,const void*b,size_t n){return memcpy(a,b,n);}
#else
#define BFB_COUNT(f,n) (bfbCounters.f+=(uint64_t)(n))
static void*BFBMalloc(size_t n){void*p=malloc(n);if(p){BFB_COUNT(allocations,1);BFB_COUNT(allocationBytes,n);}return p;}
static void*BFBCalloc(size_t n,size_t w){void*p=calloc(n,w);if(p){BFB_COUNT(allocations,1);BFB_COUNT(allocationBytes,n*w);}return p;}
static void*BFBRealloc(void*p,size_t n){BFB_COUNT(reallocations,1);BFB_COUNT(reallocationBytes,n);return realloc(p,n);}
static void BFBFree(void*p){if(p)BFB_COUNT(frees,1);free(p);}
static void*BFBCopy(void*a,const void*b,size_t n){BFB_COUNT(copies,1);BFB_COUNT(copyBytes,n);return memcpy(a,b,n);}
#endif
#include "eye_face_benchmark_parent.inc"
#include "eye_face_benchmark_build.inc"
static GscSpatialNativeRequest bfbRequests[32];
static GscSpatialNativeResult bfbReplies[32],bfbExpected[32];
static volatile int bfbGate=1;
static unsigned bfbCases,bfbFailures,bfbDiagnosticCalls,bfbDiagnosticAt,bfbDiagnosticAction,bfbBenchmarkChild;
static int BFBCurrent(void*ctx){BFB_COUNT(currents,1);return ctx&&( *(volatile int*)ctx==1);}
static int(*volatile bfbCurrent)(void*)=BFBCurrent;
typedef int(*BFBInvoke)(void*,const GscSpatialNativeRequest*,GscSpatialNativeResult*,char*,size_t,int(*)(void*),void*);
static BFBInvoke volatile bfbInvoke=ActorEyeInvoke;
static int BFBDiagnostic(void*ctx){unsigned actor=*(unsigned*)ctx;++bfbDiagnosticCalls;
 if(bfbDiagnosticCalls==bfbDiagnosticAt){if(bfbDiagnosticAction==1)return 0;if(bfbDiagnosticAction==2)ActorFaceTagReset();else if(bfbDiagnosticAction==3)++cod1EntityGeneration[cod1Actors[actor].owner.slot];}
 return 1;
}
static uint64_t BFBHashBytes(const void*p,size_t n){uint64_t h=UINT64_C(14695981039346656037);const unsigned char*b=p;while(n--){h^=*b++;h*=UINT64_C(1099511628211);}return h;}
static void BFBOracle(unsigned owners,int backend){unsigned a,n;float actual[16],dense[16];c1ast14Node_t nodes[C1AFU14_NODES];c1ab14Accumulator_t accum[128];c1aw14Pose_t pose;float weights[98],phases[2][21];
 for(a=0;a<owners;++a){C1FActorTagResource*r;const c1ast14Bank_t*bank;uint32_t bits[3];
  CHECK(cod1NativeDObjEnabled==backend&&EFProductionFaceMatrix(&bfbRequests[a].receiver,"TAG_EYE",level.time,actual,bfbCurrent,(void*)&bfbGate));
  CHECK(G_Cod1ActorFaceUnmountedSample(&bfbRequests[a].receiver,level.time,weights,phases,bfbCurrent,(void*)&bfbGate));r=cod1FaceTagResources;CHECK(r&&(bank=ActorFaceTagBank(r,0))&&C1AFU14_Nodes(weights,phases,nodes)&&C1AST14_Sample(bank,nodes,C1AFU14_NODES,accum,128)&&C1AD14_Build(r->full,accum,bank->bones,&pose));
  CHECK(C1AW584_TagMatrix(&pose,g_entities[cod1Actors[a].owner.slot].r.currentOrigin,g_entities[cod1Actors[a].owner.slot].r.currentAngles,77,dense)&&!memcmp(actual,dense,64));
  if(backend){for(n=0;n<104;++n)if(C1DObjBoneReady(&cod1ActorServerBones[a].bones,n))CHECK(!memcmp(cod1ActorServerBones[a].bones.pose.q[n],pose.q[n],16)&&!memcmp(cod1ActorServerBones[a].bones.pose.matrix[n],pose.matrix[n],64));}else{CHECK(!cod1ActorServerBones[a].bones.resource);for(n=0;n<104;++n)CHECK(!C1DObjBoneReady(&cod1ActorServerBones[a].bones,n));}
  memcpy(bits,actual+12,12);CHECK(bits[0]==UINT32_C(1119615803)+a*UINT32_C(131072)&&bits[1]==UINT32_C(3252733800)&&bits[2]==UINT32_C(1116773586));
  CHECK(!memcmp(bfbExpected[a].vector,actual+12,12));
 }
}
static void BFBWorld(unsigned owners,int backend){unsigned a;EFWorld(owners);cod1NativeDObjEnabled=backend;
 for(a=0;a<owners;++a){CHECK(SAInvoke(a,2041,1)&&SAOriginalAcquire(cod1GenericActors+a));memset(bfbRequests+a,0,sizeof(*bfbRequests));bfbRequests[a].receiver=cod1Actors[a].owner;bfbRequests[a].kind=GSC_SPATIAL_GET_EYE;bfbRequests[a].now_ms=level.time;
  CHECK(bfbInvoke(NULL,bfbRequests+a,bfbExpected+a,saError,sizeof(saError),bfbCurrent,(void*)&bfbGate));}
 BFBOracle(owners,backend);
}
static uint64_t BFBExpectedChecksum(unsigned queries,unsigned owners){uint64_t h=0;unsigned i;for(i=0;i<queries;++i){unsigned a=i&(owners-1);h=h*UINT64_C(16777619)^(UINT32_C(1119615803)+a*UINT32_C(131072))^UINT32_C(3252733800)^UINT32_C(1116773586)^a;}return h;}
static void BFBPrintCounters(const BFBCounters*c){
#define BF_OUT(f) printf("\""#f"\":%" PRIu64,c->f)
 printf("EYE_FACE_BENCH_COUNTERS {");BF_OUT(allocations);printf(",");BF_OUT(allocationBytes);printf(",");BF_OUT(frees);printf(",");BF_OUT(reallocations);printf(",");BF_OUT(reallocationBytes);printf(",");BF_OUT(copies);printf(",");BF_OUT(copyBytes);printf(",");BF_OUT(currents);printf(",");BF_OUT(lookScopes);printf(",");BF_OUT(goalBuffers);printf(",");BF_OUT(goalLeases);printf(",");BF_OUT(faceFences);printf(",");BF_OUT(faceCurrents);printf(",");BF_OUT(acquires);printf(",");BF_OUT(imports);printf(",");BF_OUT(importRows);printf(",");BF_OUT(cacheLookups);printf(",");BF_OUT(plans);printf(",");BF_OUT(plannedRows);printf(",");BF_OUT(samples);printf(",");BF_OUT(sampledRows);printf(",");BF_OUT(builds);printf(",");BF_OUT(denseSamples);printf(",");BF_OUT(denseBuilds);printf(",");BF_OUT(nativeWorld);printf(",");BF_OUT(denseWorld);printf(",");BF_OUT(faceMatrices);printf(",");BF_OUT(unmountedMatrices);puts("}");
#undef BF_OUT
}
static void BFBRun(unsigned queries,unsigned owners,int native,int print){unsigned i;uint64_t accepted=0,checksum=0,state;BFBCounters measured;uint64_t pose[32],serial[32];
 BFBWorld(owners,native);for(i=0;i<owners;++i){pose[i]=cod1ActorXAnim[i].tree.serverPoseRevision;serial[i]=cod1ActorServerBones[i].serial;}state=EFWorldState();memset(&bfbCounters,0,sizeof(bfbCounters));
 for(i=0;i<queries;++i){unsigned a=i&(owners-1);uint32_t bits[3];accepted+=bfbInvoke(NULL,bfbRequests+a,bfbReplies+a,saError,sizeof(saError),bfbCurrent,(void*)&bfbGate)==1;memcpy(bits,bfbReplies[a].vector,12);checksum=checksum*UINT64_C(16777619)^bits[0]^bits[1]^bits[2]^a;}
 measured=bfbCounters;CHECK(accepted==queries&&checksum==BFBExpectedChecksum(queries,owners));for(i=0;i<owners;++i)CHECK(!memcmp(bfbReplies+i,bfbExpected+i,sizeof(*bfbReplies))&&pose[i]==cod1ActorXAnim[i].tree.serverPoseRevision&&serial[i]==cod1ActorServerBones[i].serial);CHECK(EFWorldState()==state);BFBOracle(owners,native);
 if(print){printf("EYE_FACE_BENCHMARK {\"schema\":1,\"queries\":%u,\"owners\":%u,\"backend\":\"%s\",\"accepted\":%" PRIu64 ",\"checksum\":%" PRIu64 ",\"native_anim\":true,\"fixed_pose_ordinal\":2041,\"resource_cache_warm\":true,\"native_cache_warm\":%s,\"dense_native_cache_cold\":%s,\"fixed_backend_whole_child\":%s,\"post_oracle_owners\":%u,\"generic_unchanged\":true,\"native_pose_unchanged\":true}\n",queries,owners,native?"native":"dense",accepted,checksum,native?"true":"false",native?"false":"true",bfbBenchmarkChild?"true":"false",owners);BFBPrintCounters(&measured);}
}
static void BFBFunctional(void){unsigned owners,backend,action,actor=0;static const char*names[]={"early_current","late_current","warm_reset","generation_fault"};
 for(owners=1;owners<=32;owners*=32)for(backend=0;backend<2;++backend){BFBRun(128,owners,backend,1);printf("EYE_FACE_BENCH_CASE {\"case\":%u,\"kind\":\"warm-loop\",\"owners\":%u,\"backend\":\"%s\",\"accepted\":true,\"reply_hash\":\"%016" PRIx64 "\"}\n",bfbCases++,owners,backend?"native":"dense",BFBHashBytes(bfbReplies,owners*sizeof(*bfbReplies)));}
 for(owners=1;owners<=32;owners*=32)for(action=0;action<4;++action){GscSpatialNativeResult out,before;uint32_t generation;int(*volatile diagnostic)(void*)=BFBDiagnostic;BFBWorld(owners,1);memset(&out,0x6d,sizeof(out));before=out;generation=cod1EntityGeneration[MAX_CLIENTS];bfbDiagnosticCalls=0;bfbDiagnosticAt=action==0?1:action==1?7:5;bfbDiagnosticAction=action<2?1:action==2?2:3;
  CHECK(!bfbInvoke(NULL,bfbRequests,&out,saError,sizeof(saError),diagnostic,&actor)&&!memcmp(&out,&before,sizeof(out)));CHECK(!cod1FaceTagOperation&&!cod1FaceTagBusy&&!cod1ActorLookOperation.busy&&!cod1ActorLookOperation.stage);if(action==3)cod1EntityGeneration[MAX_CLIENTS]=generation;
  CHECK(bfbInvoke(NULL,bfbRequests,&out,saError,sizeof(saError),bfbCurrent,(void*)&bfbGate)&&!memcmp(&out,bfbExpected,sizeof(out)));++bfbFailures;
  printf("EYE_FACE_BENCH_CASE {\"case\":%u,\"kind\":\"%s\",\"owners\":%u,\"backend\":\"native\",\"accepted\":false,\"reply_hash\":\"%016" PRIx64 "\"}\n",bfbCases++,names[action],owners,BFBHashBytes(&before,sizeof(before)));}
 printf("EYE_FACE_BENCH_RESULT {\"schema\":1,\"cases\":%u,\"warm_cells\":4,\"diagnostic_refusals\":%u,\"production_changed\":false,\"performance_claim\":false}\n",bfbCases,bfbFailures);
}
int main(int argc,char**argv){unsigned q=0,owners=0,i;int backend=0;if(argc!=1&&(argc!=5||strcmp(argv[1],"benchmark")||!(q=Positive(argv[2],10000000))||(q%32)||!(owners=Positive(argv[3],32))||(owners!=1&&owners!=32)||(strcmp(argv[4],"native")&&strcmp(argv[4],"dense"))))return 2;
 bfbBenchmarkChild=argc!=1;EFAssets();printf("EYE_FACE_BENCH_LAYOUT {\"actor\":%zu,\"entity\":%zu,\"generic\":%zu,\"eye_snapshot\":%zu,\"face_call\":%zu,\"owners_max\":32,\"ordinals\":2078,\"bones\":104,\"requested_tag\":77}\n",sizeof(cod1ActorRecord_t),sizeof(gentity_t),sizeof(C1GARecord),sizeof(C1ALEyeSnapshot),sizeof(C1FActorTagCall));
 if(argc==1)BFBFunctional();else{backend=!strcmp(argv[4],"native");BFBRun(q,owners,backend,1);}
 ActorFaceTagReset();SACleanup();C1AGO14_Retire(&cod1GenericSourceOrder);C1AFU14_Free(&efBank);memset(&cod1GenericUnmountedBank,0,sizeof(cod1GenericUnmountedBank));for(i=0;i<5;++i)C1AR14_Free(saRoots[i]);free(saATR);CHECK(!efLive&&!cod1FaceTagResources&&!cod1FaceTagOperation&&!cod1FaceTagBusy&&!cod1ActorLookOperation.busy);
 printf("EYE_FACE_BENCH_SOURCE {\"schema\":1,\"build_id\":\"%s\",\"configuration\":\"%s\",\"source_mode\":\"actual-production\",\"production_overlay_applied\":false}\n",BFB_BUILD_ID,BFB_CONFIGURATION);puts("EYE_FACE_BENCH_CLEANUP PASS");return 0;}
