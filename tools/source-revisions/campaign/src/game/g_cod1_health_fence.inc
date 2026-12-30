/* Sole owner g_items.c; selected health stages only. Other item lifecycles
 * retain their existing behavior. Resolve foreign calls to locals first. */
#if defined(COD1_GSC_TEST_WIP) && COD1_GSC_TEST_WIP
#include "g_cod1_entity_host.h"
#include "g_cod1_path_entity_host.h"
#include "bg_cod1_drop_surface.h"
/* Dynamic rows and static GAME rows 67..69. Only a validated owner reaches
 * this call. The native capsule is independent of the legacy item radius. */
static void Cod1HealthBounds(gentity_t*e,const gitem_t*item){
 if(item->giType==IT_WEAPON){VectorSet(e->r.mins,-1,-1,-1);VectorSet(e->r.maxs,1,1,1);return;}
 VectorSet(e->r.mins,-1,-1,0);VectorSet(e->r.maxs,1,1,2);
}
static int Cod1HealthFloor(gentity_t*e,const GscEntityRef*ref,trace_t*out){
 int i,attempt,status,now=level.time;cod1SpatialTraceQuery_t q,sent;
 gentity_t before=*e;trace_t tr;
 memset(&q,0,sizeof(q));q.version=COD1_SPATIAL_VERSION;q.bytes=sizeof(q);
 q.contentsMask=0x411u;q.passEntity[0]=(int)ref->slot;q.passEntity[1]=ENTITYNUM_NONE;
 VectorCopy(e->r.mins,q.mins);VectorCopy(e->r.maxs,q.maxs);
 VectorCopy(e->s.origin,q.start);VectorCopy(q.start,q.end);q.end[2]-=4096.0f;
 for(i=0;i<3;i++)if(!isfinite(q.start[i])||!isfinite(q.end[i])||!isfinite(e->s.angles[i]))return 0;
 for(attempt=0;attempt<2;attempt++){
  if(attempt)q.start[2]-=15.0f; /* 1C080 retries against the same end. */
  sent=q;memset(&tr,0,sizeof(tr));
  status=trap_Cod1SpatialCapsuleTrace(&q,&tr);
  if(status!=COD1_SPATIAL_OK||memcmp(&sent,&q,sizeof(q))||level.time!=now||
     !G_Cod1PathHealthDataCurrent(ref)||memcmp(e,&before,sizeof(before)))return 0;
  if(!tr.startsolid)break;
 }
 if(!tr.startsolid){
  if(tr.allsolid||!isfinite(tr.fraction)||tr.fraction<0||tr.fraction>1||
     tr.entityNum<0||tr.entityNum>ENTITYNUM_NONE)return 0;
  for(i=0;i<3;i++)if(!isfinite(tr.endpos[i]))return 0;
  if(tr.fraction<1.0f){
   vec3_t angle;
   if(!C1DS_Surface(e->s.angles,tr.plane.normal,e->item->giType==IT_WEAPON,angle))return 0;
   G_SetAngle(e,angle);
  }
 }
 *out=tr;return 1;
}
#define C1_HEALTH_BEFORE do{if(healthOwned)healthBefore=*ent;}while(0)
#define C1_HEALTH_AFTER do{if(healthOwned&&(!G_Cod1PathHealthDataCurrent(&healthRef)||memcmp(ent,&healthBefore,sizeof(healthBefore))))return;}while(0)
static int Cod1HealthLinkFence(gentity_t*e,const GscEntityRef*ref,const gentity_t*before){
 gentity_t current;
 if(!G_Cod1PathHealthDataCurrent(ref))return 0;current=*e;
 /* SV_LinkEntity owns only these entity stores; no pose/model/callback
  * mutation through its external call may mint a completed health owner. */
 current.r.linked=before->r.linked;current.r.linkcount=before->r.linkcount;
 VectorCopy(before->r.absmin,current.r.absmin);VectorCopy(before->r.absmax,current.r.absmax);
 current.s.solid=before->s.solid;
 return !memcmp(&current,before,sizeof(current));
}
#else
#define C1_HEALTH_BEFORE ((void)0)
#define C1_HEALTH_AFTER ((void)0)
#endif
