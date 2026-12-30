#ifndef G_COD1_EYE_WORK_DIAG_H
#define G_COD1_EYE_WORK_DIAG_H
/* Private counters for a single VM GetEye. They count observed operations,
 * not allocator internals, physical memory traffic, or elapsed time. */
typedef struct {
 unsigned active,slot,logical,physical,gameFrame,vmOpen,controller,taskSlots;
 unsigned actor,hit,source,scripted,sparse,dobj,completions;
 unsigned dispatch,session,game,look,read,resources,controllerRead,sourceRead,tag,frame;
 unsigned memberCalls,memberSteps,headerCopies,headerBytes,bodyCopies,bodyBytes;
 unsigned receiptCopies,receiptBytes,frameMetadataBytes;
 unsigned fullTreeCopies,fullTreeBytes,fullTreeSideBytes,sparseImports,sparseImportVisits,sparseClockBytes;
 unsigned sampleCopies,sampleBytes,closurePasses,closureVisits,sourcePasses,asbPasses,asbVisits;
 unsigned eyeAllocs,eyeBytes,tagAllocs,tagBytes,frameAllocs,frameBytes,frameReuse;
 unsigned resourceAllocs,resourceBytes,resourceRequests,resourceMisses;
} C1EyeWork;
extern C1EyeWork cod1EyeWork;
#define E0324_ADD(field,n) do { if(cod1EyeWork.active)cod1EyeWork.field+=(unsigned)(n); } while(0)
#define E0324_SET(field,n) do { if(cod1EyeWork.active)cod1EyeWork.field=(unsigned)(n); } while(0)
#define E0324_COPY(field,n) do { E0324_ADD(field##Copies,1); E0324_ADD(field##Bytes,n); } while(0)
#define E0324_ALLOC(field,n) do { E0324_ADD(field##Allocs,1); E0324_ADD(field##Bytes,n); } while(0)
#endif
