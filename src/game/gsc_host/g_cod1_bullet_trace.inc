#include "../bg_cod1_bullet_trace14.h"
#include "../bg_cod1_impact.h"
static int gscBulletTraceBusy,gscBulletTraceCancelled;
static void GscBulletTraceReset(void){if(gscBulletTraceBusy)gscBulletTraceCancelled=1;}
/* The VM passes a complete allocation or a canonical empty reference.
 * A recycled slot must not be excluded by an earlier call. */
static int GscBulletTraceExclusion(const GscEntityRef*ref,uint64_t epoch){
 if(!ref->epoch)return !ref->slot&&!ref->generation;
 return ref->epoch==epoch&&ref->generation&&ref->slot<ENTITYNUM_WORLD&&G_Cod1EntitySameAllocation(ref);
}
static int GscBulletTracePrivate(const void*p,size_t n){return C1V14_Overlap(p,n,&gscBulletTraceBusy,sizeof(gscBulletTraceBusy))||C1V14_Overlap(p,n,&gscBulletTraceCancelled,sizeof(gscBulletTraceCancelled))||GscMapLengthPrivate(p,n);}
static int GscBulletTraceQuery(void*user,const GscBulletTraceRequest*input,GscBulletTraceReply*out,char*error,size_t cap,int(*current)(void*),void*ctx){
 GscBulletTraceRequest q;GscBulletTraceReply result;cod1SpatialTraceQuery_t traceQuery,expected;trace_t trace;GscSession*session;uint64_t epoch;int time,status,bits,ok=0;
 (void)user;if(gscBulletTraceBusy){gscBulletTraceCancelled=1;return 0;}
 if(!input||!out||!current||(cap&&!error)||GscBulletTracePrivate(input,sizeof(*input))||GscBulletTracePrivate(out,sizeof(*out))||GscBulletTracePrivate(error,cap)||C1V14_Overlap(input,sizeof(*input),out,sizeof(*out))||C1V14_Overlap(input,sizeof(*input),error,cap)||C1V14_Overlap(out,sizeof(*out),error,cap))return 0;
 q=*input;if(!q.program||q.now_ms<0||(q.actors!=0&&q.actors!=1)||!C1BT14_Vector(q.start)||!C1BT14_Vector(q.end))return 0;
 epoch=G_Cod1EntityMapEpoch();session=gscTestSession;time=level.time;gscBulletTraceBusy=1;gscBulletTraceCancelled=0;
#define BULLET_TRACE_CURRENT (gscBulletTraceBusy&&!gscBulletTraceCancelled&&session&&session==gscTestSession&&epoch==gscTestMapEpoch&&GscVehicleMapCurrent(epoch)&&level.time==time&&!memcmp(input,&q,sizeof(q))&&GscBulletTraceExclusion(&q.exclude,epoch))
 if(!BULLET_TRACE_CURRENT||current(ctx)!=1||!BULLET_TRACE_CURRENT)goto done;
 memset(&traceQuery,0,sizeof(traceQuery));traceQuery.version=COD1_SPATIAL_VERSION;traceQuery.bytes=sizeof(traceQuery);
 memcpy(traceQuery.start,q.start,12);memcpy(traceQuery.end,q.end,12);
 traceQuery.passEntity[0]=q.exclude.epoch?(int)q.exclude.slot:ENTITYNUM_NONE;
 traceQuery.passEntity[1]=ENTITYNUM_NONE;traceQuery.contentsMask=q.actors?0x0280e031u:0x00802031u;expected=traceQuery;
 memset(&trace,0xff,sizeof(trace));status=trap_Cod1SpatialPointTrace(&traceQuery,&trace);
 if(!BULLET_TRACE_CURRENT||memcmp(&traceQuery,&expected,sizeof(expected))||status!=COD1_SPATIAL_OK)goto done;
 if(!isfinite(trace.fraction)||trace.fraction<0||trace.fraction>1||!C1BT14_Vector(trace.endpos))goto done;
 memset(&result,0,sizeof(result));result.fraction=trace.fraction;memcpy(result.position,trace.endpos,12);
 if(trace.fraction<1){
  if(!C1BT14_Vector(trace.plane.normal))goto done;
  bits=CI_TraceBits(&trace);
  if(trace.entityNum==ENTITYNUM_WORLD){
   if(!(bits&CI_KNOWN))goto done;
   result.entity_kind=GSC_BULLET_WORLD;
  }else{
   const gentity_t*target;
   if((unsigned)trace.entityNum>=ENTITYNUM_WORLD||trace.entityNum==expected.passEntity[0])goto done;
   /* Capture before the first post-trace callback. A new allocation
    * at this slot cannot inherit the original hit. */
   target=&g_entities[trace.entityNum];
   if(!G_Cod1EntityCapture(target,&result.entity)||result.entity.epoch!=epoch||
      result.entity.slot!=(unsigned)trace.entityNum||!result.entity.generation)goto done;
   result.entity_kind=GSC_BULLET_ENTITY;
   /* CS_TargetTrace uses a temporary hull for non-brush entities.
    * That primitive has zero material flags and no brush surface tag. */
   if(!(bits&CI_KNOWN)&&(target->r.bmodel||trace.surfaceFlags||
       trace.plane.pad[0]||trace.plane.pad[1]))goto done;
  }
  memcpy(result.normal,trace.plane.normal,12);
  /* At a terrain edge the point sweep reconstructs its contact
   * normal from a small radius and a rounded hit time. A component
   * may exceed one. Publish the direction through the same PC53
   * normalization as a miss, without changing collision geometry,
   * entity hits, or already representable world normals. */
  if(result.entity_kind==GSC_BULLET_WORLD&&
     (fabs(result.normal[0])>1.00001||fabs(result.normal[1])>1.00001||
      fabs(result.normal[2])>1.00001)){
   const float zero[3]={0};
   if(!C1BT14_MissNormal(zero,trace.plane.normal,result.normal))goto done;
  }
  result.surface=(bits&31)<23?(bits&31):0;
 }else{
  if(trace.entityNum!=ENTITYNUM_NONE||!C1BT14_MissNormal(q.start,q.end,result.normal))goto done;
  result.surface=23;
 }
 if(!BULLET_TRACE_CURRENT||current(ctx)!=1||!BULLET_TRACE_CURRENT)goto done;
 if(result.entity_kind==GSC_BULLET_ENTITY&&!G_Cod1EntitySameAllocation(&result.entity))goto done;
 *out=result;ok=1;
done:
#undef BULLET_TRACE_CURRENT
 gscBulletTraceBusy=0;if(!ok)GscTestError(error,cap,"bulletTrace query unavailable or retired");return ok;
}
static const GscBulletTraceHost gscBulletTraceHost={NULL,GscBulletTraceQuery};
