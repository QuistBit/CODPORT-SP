/* Exact GAME Read/Resource/Reset and actual outer cleanup, under the retained
 * real Current/Fence/Lease/Goal/private guards. FS and authority leaves are
 * fixtures. Direct lifetime mutations are defensive fault injection, not
 * proof that public runtime deletion is admitted while this owner is busy. */
#include <stdio.h>
#include <stdint.h>
#include <stdlib.h>
#include <string.h>
#include <stdarg.h>
#include <inttypes.h>
typedef struct {void *p;size_t n;} FRAllocation;
static FRAllocation frAllocations[256];
static unsigned frObserve=1,frTrack=1,frAllocIndex,frFailAllocation,frLive;
typedef struct {uint64_t allocations,allocationBytes,frees,opens,reads,closes,callbacks,creates,fullFrees,operations,accepted;} FRCounters;
static FRCounters frCounts;
#ifdef ACTOR_FLOAT_QUERY_TIMING
#define FRCOUNT(field,n) ((void)0)
#else
#define FRCOUNT(field,n) (frCounts.field+=(uint64_t)(n))
#endif
static void FRRequire(int valid){if(!valid){fputs("FAIL resource allocation bookkeeping\n",stderr);exit(1);}}
static void *FRAllocate(size_t count,size_t size,int zero){void *p;unsigned i;
    if(frTrack&&++frAllocIndex==frFailAllocation)return NULL;
    p=zero?calloc(count,size):malloc(size);if(p){FRCOUNT(allocations,1);FRCOUNT(allocationBytes,count*size);
        if(frTrack){for(i=0;i<256&&frAllocations[i].p;++i);FRRequire(i<256);frAllocations[i].p=p;frAllocations[i].n=count*size;++frLive;}}
    return p;
}
static void *FRMalloc(size_t n){return FRAllocate(1,n,0);}
static void *FRCalloc(size_t n,size_t size){return FRAllocate(n,size,1);}
static void FRFree(void *p){unsigned i;if(!p)return;FRCOUNT(frees,1);
    if(frTrack){for(i=0;i<256&&frAllocations[i].p!=p;++i);FRRequire(i<256);frAllocations[i].p=NULL;frAllocations[i].n=0;--frLive;}free(p);
}
#define calloc FRCalloc
#include "face_resource_owner_fixture.inc"
#undef malloc
#undef calloc
#undef free
#include "face_resource_witness.inc"
static WitnessPrefix frWitness;
static FILE *frFile;
static unsigned frBoundary,frInjectBoundary,frFault,frInjected,frCreateFault,frPreFault,frCases;
static unsigned frOpenFailure,frReadFailure;
static unsigned frCurrentBoundary,frInjectCurrent;
static char frFsTrace[128];static unsigned frFsTraceLength;
static void FRFault(unsigned fault);
static void FRBoundary(char event){
    if(frObserve){CHECK(frFsTraceLength+1<sizeof(frFsTrace));frFsTrace[frFsTraceLength++]=event;frFsTrace[frFsTraceLength]=0;++frBoundary;
        CHECK(faceActive&&faceActive->stageResource&&ActorFaceTagPrivate(faceActive->stageResource,sizeof(*faceActive->stageResource)));
        if(faceActive->readBuffer)CHECK(ActorFaceTagPrivate(faceActive->readBuffer,faceActive->readBytes));
        if(frInjectBoundary==frBoundary){FRFault(frFault);++frInjected;}}
}
int trap_FS_FOpenFile(const char *path,fileHandle_t *file,fsMode_t mode){char expected[256],local[32];unsigned i;int parts=-1;long size;
    FRCOUNT(opens,1);CHECK(mode==FS_READ&&!frFile);*file=0;
    for(i=0;i<frWitness.models;++i){sprintf(expected,"xmodel/%s",frWitness.model[i]);if(!_stricmp(expected,path)){parts=0;break;}
        sprintf(expected,"xmodelparts/%s",frWitness.parts[i]);if(!_stricmp(expected,path)){parts=1;break;}}
    if(parts<0||frOpenFailure){FRBoundary('O');return -1;}
    sprintf(local,"%u.%s",i,parts?"parts":"model");frFile=fopen(local,"rb");CHECK(frFile);
    CHECK(!fseek(frFile,0,SEEK_END)&&(size=ftell(frFile))>0&&!fseek(frFile,0,SEEK_SET));
    *file=1;FRBoundary('O');return (int)size;
}
void trap_FS_Read(void *buffer,int length,fileHandle_t file){FRCOUNT(reads,1);CHECK(file==1&&frFile&&length>0);
    CHECK(faceActive->readBuffer==buffer&&faceActive->readBytes==(size_t)length);
    if(!frReadFailure)CHECK(fread(buffer,1,(size_t)length,frFile)==(size_t)length);
    FRBoundary('R');
}
void trap_FS_FCloseFile(fileHandle_t file){FRCOUNT(closes,1);CHECK(file==1&&frFile);CHECK(!fclose(frFile));frFile=NULL;FRBoundary('C');}
void QDECL Com_sprintf(char *dest,int size,const char *format,...){va_list args;va_start(args,format);vsnprintf(dest,(size_t)size,format,args);va_end(args);}
static int FRCreate(const c1at14Input_t *input,unsigned count,c1ad14Resource_t **out){FRCOUNT(creates,1);return C1AD14_Create(input,count,out);}
static void FRFullFree(c1ad14Resource_t *resource){if(resource)FRCOUNT(fullFrees,1);C1AD14_Free(resource);}
#define malloc FRMalloc
#define calloc FRCalloc
#define free FRFree
#define C1AD14_Create FRCreate
#define C1AD14_Free FRFullFree
#include "face_resource_reset.inc"
#include "face_resource_read.inc"
#include "face_resource_resource.inc"
#include "face_resource_unwind.inc"
#undef C1AD14_Free
#undef C1AD14_Create
#undef free
#undef calloc
#undef malloc

enum {FR_OWNER=1,FR_GENERATION,FR_INPUT,FR_REVISION,FR_MAP_RESET,FR_DELETE,FR_TIME,FR_MAP_OWNER,FR_FAULTS};
static void FRFault(unsigned fault){switch(fault){
    case FR_OWNER:++faceNotify[faceActive->lease.actorIndex].ownerIdentity;break;
    case FR_GENERATION:FaceMutate(FACE_REUSE);break;
    case FR_INPUT:faceNames[faceActive->lease.actorIndex][0]='x';break;
    case FR_REVISION:++cod1FaceResources.revision;break;
    case FR_MAP_RESET:ActorFaceTagReset();break;
    case FR_DELETE:FaceMutate(FACE_DELETE);break;
    case FR_TIME:++level.time;break;
    case FR_MAP_OWNER:mapAuthority=0;break;
    default:CHECK(0);
}}
static int FRCurrent(void *context){C1FActorTagCall *c=context;int accepted;FRCOUNT(callbacks,1);accepted=FaceExternalCurrent(context);
    if(frObserve&&++frCurrentBoundary==frInjectCurrent){FRFault(frFault);++frInjected;}
    if(frObserve&&c->stageFull){CHECK(ActorFaceTagPrivate(c->stageFull,sizeof(*c->stageFull)));
        if(frCreateFault){unsigned fault=frCreateFault;frCreateFault=0;FRFault(fault);++frInjected;}}
    return accepted;
}
static void FRWorld(unsigned actors){unsigned i,j;ActorFaceTagReset();CHECK(!frLive&&!frFile);FaceWorld(actors);
    frBoundary=frInjectBoundary=frFault=frInjected=frCreateFault=frPreFault=0;frOpenFailure=frReadFailure=0;frFsTraceLength=0;frFsTrace[0]=0;
    frCurrentBoundary=frInjectCurrent=0;
    for(i=0;i<actors;++i){cod1ActorRecord_t *actor=cod1Actors+i;C1FActorTagCall *c=faceFrames+i;
        memset(&actor->modelComposition,0,sizeof(actor->modelComposition));actor->modelComposition.descriptorCount=frWitness.models;
        actor->dobj.summary.modelCount=frWitness.models;
        for(j=0;j<frWitness.models;++j){sprintf(actor->modelComposition.descriptors[j].model,"xmodel/%s",frWitness.model[j]);strcpy(actor->modelComposition.descriptors[j].tag,frWitness.attachment[j]);}
        c->actorBefore=*actor;c->composition=actor->modelComposition;
    }
    cod1FaceTagOperation=NULL;cod1FaceTagBusy=0;
}
static C1FActorTagCall *FRCall(unsigned actor){C1FActorTagCall *c=FRCalloc(1,sizeof(*c));CHECK(c);*c=faceFrames[actor];
    c->serial=cod1FaceTagSerial;c->current=FRCurrent;c->context=c;faceActive=c;cod1FaceTagOperation=c;cod1FaceTagBusy=c->actor.epoch;
    if(frObserve){faceTraceLength=0;faceTrace[0]=0;}return c;
}
/* Only the actual outer pre/post Resource fences and tag lookup are replayed.
 * Sampler selection, pose construction and final public matrix output are out. */
static int FROperation(unsigned actor,C1FActorTagResource **output){C1FActorTagCall *c=FRCall(actor);C1FActorTagResource *r;int ok=0,bone;
    FRCOUNT(operations,1);
    if(frObserve)frCurrentBoundary=0;
    if(frObserve&&frPreFault){unsigned fault=frPreFault;frPreFault=0;FRFault(fault);}
    if(!ActorFaceTagFence(c))goto done;
    r=ActorFaceTagResource(c);
    if(!r||!ActorFaceTagFence(c)||(bone=C1AT14_Find(r->full->assembly,c->copiedName))<0)goto done;
    CHECK(bone==(int)frWitness.bone&&r->full->assembly->topology.boneCount==frWitness.bones);
    *output=r;ok=1;FRCOUNT(accepted,1);
done:FaceResourceUnwind(c);faceActive=NULL;return ok;
}
static void FRRefused(C1FActorTagResource *sentinel){C1FActorTagResource *out=sentinel;
    CHECK(!FROperation(0,&out)&&out==sentinel&&!frFile&&!cod1FaceTagOperation&&!cod1FaceTagBusy&&!cod1FaceTagResources&&!frLive);++frCases;
}
static void FRFunctional(void){unsigned boundary,fault,allocations,i;C1FActorTagResource *first=NULL,*second=NULL;uint64_t opens;char sentinel;
    FRWorld(1);memset(&frCounts,0,sizeof(frCounts));CHECK(FROperation(0,&first));
    CHECK(first&&frBoundary==24&&!strcmp(frFsTrace,"ORCORCORCORCORCORCORCORC"));
#ifndef ACTOR_FLOAT_QUERY_TIMING
    CHECK(frCounts.opens==8&&frCounts.reads==8&&frCounts.closes==8&&frCounts.creates==1);
#endif
    ++frCases;
    printf("FACE_RESOURCE_TRACE cold_files=8 boundaries=%u callbacks=%u sequence=%s\n",frBoundary,faceCallbacks,frFsTrace);
    opens=frCounts.opens;CHECK(FROperation(0,&second)&&second==first&&frCounts.opens==opens&&frBoundary==24);++frCases;
    ActorFaceTagReset();CHECK(!frLive);++frCases;
    for(fault=FR_OWNER;fault<FR_FAULTS;++fault){
        C1FActorTagResource *unchanged=(C1FActorTagResource*)&sentinel;
        FRWorld(1);CHECK(FROperation(0,&first));boundary=frBoundary;frPreFault=fault;
        CHECK(!FROperation(0,&unchanged)&&unchanged==(C1FActorTagResource*)&sentinel&&frBoundary==boundary);++frCases;
        ActorFaceTagReset();CHECK(!frLive);
        /* Warm cache may be retired in the second outer fence. The actual
         * short-circuit must reject before dereferencing its returned slot. */
        FRWorld(1);CHECK(FROperation(0,&first));boundary=frBoundary;frFault=fault;frInjectCurrent=2;
        unchanged=(C1FActorTagResource*)&sentinel;
        CHECK(!FROperation(0,&unchanged)&&unchanged==(C1FActorTagResource*)&sentinel&&frBoundary==boundary&&frInjected==1);++frCases;
        ActorFaceTagReset();CHECK(!frLive);
        FRWorld(1);CHECK(FROperation(0,&first));ActorFaceTagReset();CHECK(!frLive);++frCases;
        for(boundary=1;boundary<=24;++boundary){
            FRWorld(1);frFault=fault;frInjectBoundary=boundary;FRRefused((C1FActorTagResource*)&sentinel);CHECK(frInjected==1);
            FRWorld(1);CHECK(FROperation(0,&first));ActorFaceTagReset();CHECK(!frLive);++frCases;
        }
        FRWorld(1);frCreateFault=fault;FRRefused((C1FActorTagResource*)&sentinel);CHECK(frInjected==1);
    }
    /* Each actual production allocation site fails once; the caller frame is
     * allocated before the injection counter starts, as in the actual entry. */
    FRWorld(1);frAllocIndex=0;CHECK(FROperation(0,&first));allocations=frAllocIndex;ActorFaceTagReset();CHECK(allocations==16&&!frLive);
    for(i=2;i<=allocations;++i){FRWorld(1);frAllocIndex=0;frFailAllocation=i;FRRefused((C1FActorTagResource*)&sentinel);frFailAllocation=0;}
    FRWorld(1);frOpenFailure=1;FRRefused((C1FActorTagResource*)&sentinel);
    FRWorld(1);frReadFailure=1;FRRefused((C1FActorTagResource*)&sentinel);
    FRWorld(32);for(i=0;i<32;++i){CHECK(FROperation(i,&first));++frCases;}ActorFaceTagReset();CHECK(!frLive);
}
static void FRPrintCounters(void){printf("FACE_RESOURCE_COUNTERS {\"allocations\":%" PRIu64 ",\"allocated_bytes\":%" PRIu64 ",\"frees\":%" PRIu64 ",\"opens\":%" PRIu64 ",\"reads\":%" PRIu64 ",\"closes\":%" PRIu64 ",\"current_callbacks\":%" PRIu64 ",\"creates\":%" PRIu64 ",\"full_frees\":%" PRIu64 ",\"operations\":%" PRIu64 ",\"accepted\":%" PRIu64 ",\"tracked_live_allocations\":%u}\n",
    frCounts.allocations,frCounts.allocationBytes,frCounts.frees,frCounts.opens,frCounts.reads,frCounts.closes,frCounts.callbacks,frCounts.creates,frCounts.fullFrees,frCounts.operations,frCounts.accepted,frLive);}
static int FRBenchmark(int argc,char **argv){unsigned iterations,actors=1,i,mode,cacheBefore;uint64_t accepted=0,checksum=0;C1FActorTagResource *out=NULL;FRCounters measured;FaceOwnerCounters measuredFace;
    int (*volatile operation)(unsigned,C1FActorTagResource**)=FROperation;
    if(argc<4||argc>5||!(iterations=Positive(argv[2],10000000)))return 2;
    if(!strcmp(argv[3],"warm"))mode=0;else if(!strcmp(argv[3],"cold"))mode=1;else return 2;
    if(argc==5&&(!(actors=Positive(argv[4],32))||(actors!=1&&actors!=32)))return 2;
    frObserve=frTrack=faceObserve=traceEnabled=0;FRWorld(actors);
    if(!mode)CHECK(FROperation(0,&out));memset(&frCounts,0,sizeof(frCounts));memset(&faceCounts,0,sizeof(faceCounts));
    for(i=0;i<iterations;++i){int ok;if(mode)ActorFaceTagReset();ok=operation(i%actors,&out);accepted+=ok==1;checksum=checksum*UINT64_C(16777619)^(unsigned)(ok?out->full->assembly->topology.boneCount:0);}
    CHECK(accepted==iterations);
    cacheBefore=cod1FaceTagResources!=NULL;measured=frCounts;measuredFace=faceCounts;
    ActorFaceTagReset();CHECK(!cod1FaceTagResources&&!cod1FaceTagOperation&&!cod1FaceTagBusy&&!frFile);
    frCounts=measured;faceCounts=measuredFace;
    printf("FACE_RESOURCE_BENCHMARK {\"iterations\":%u,\"queries\":%u,\"mode\":%u,\"actors\":%u,\"accepted\":%" PRIu64 ",\"checksum\":%" PRIu64 ",\"models\":4,\"bones\":104,\"tag\":77,\"cache_entries_before_final_reset\":%u,\"cache_entries_after_final_reset\":0,\"allocation_tracking_enabled\":false,\"cache_resets_in_operations\":%u,\"final_cache_teardown_in_counters\":false}\n",iterations,iterations,mode,actors,accepted,checksum,cacheBefore,mode?iterations:0);
    FRPrintCounters();FacePrintCounters();return 0;
}
int main(int argc,char **argv){FILE *f=fopen("witness.bin","rb");CHECK(f&&fread(&frWitness,sizeof(frWitness),1,f)==1&&!fclose(f));
    CHECK(frWitness.magic==0x31574154&&frWitness.models==4&&frWitness.bone==77&&frWitness.bones==104);
    printf("FACE_RESOURCE_LAYOUT {\"call\":%zu,\"cache_entry\":%zu,\"models\":4,\"bones\":104,\"tag\":77,\"actor_capacity\":%u}\n",sizeof(C1FActorTagCall),sizeof(C1FActorTagResource),COD1_ACTOR_CAPACITY);
    if(argc>1)return !strcmp(argv[1],"benchmark")?FRBenchmark(argc,argv):2;
    FRFunctional();ActorFaceTagReset();CHECK(!frLive&&!frFile);
    printf("PASS actor face resource cases=%u tracked_live_allocations=%u\n",frCases,frLive);FRPrintCounters();return 0;
}
