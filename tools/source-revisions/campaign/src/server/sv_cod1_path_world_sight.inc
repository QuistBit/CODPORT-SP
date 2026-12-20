/* Original53: world sight first, then current linked entities with the native
 * two-pass owner exclusions. A trace fraction is not a sight result.
 * Rotated inline models and target capsules remain explicit unavailable
 * domains; no such candidate is silently treated as empty space. */
#include "../qcommon/cod1_path_sight.h"
static int CS_PathWorldNative(const cod1SpatialTraceQuery_t*query,int*out){
 cod1SpatialTraceQuery_t q;cod1SpatialArea_t area;float low[3],high[3];
 int result=0,status,i,k;
 if(!query||!out)return COD1_SPATIAL_INVALID;
 {uintptr_t a=(uintptr_t)query,b=(uintptr_t)out;if(a<=b?b-a<sizeof(*query):a-b<sizeof(*out))return COD1_SPATIAL_INVALID;}
 q=*query;
 if(q.version!=COD1_SPATIAL_VERSION||q.bytes!=sizeof(q)||!CS_Finite(q.start)||!CS_Finite(q.end)||
    q.mins[0]!=-15||q.mins[1]!=-15||(q.mins[2]!=17&&q.mins[2]!=18)||
    q.maxs[0]!=15||q.maxs[1]!=15||q.maxs[2]!=72||
    (q.contentsMask!=0x00820011u&&q.contentsMask!=0x02820011u))return COD1_SPATIAL_INVALID;
 if(!CS_TableReady()||!CM_HasV59()||!sv_numworldSectors)return COD1_SPATIAL_UNAVAILABLE;
 if(!CS_Passes(q.passEntity))return COD1_SPATIAL_INVALID;
 for(k=0;k<3;k++)if(fabs(q.start[k])>1000000||fabs(q.end[k])>1000000)return COD1_SPATIAL_INVALID;
 if(!CM_Cod1PathNativeSight(q.start,q.end,q.mins,q.maxs,vec3_origin,0,q.contentsMask,&result))return COD1_SPATIAL_UNAVAILABLE;
 if(result){*out=result;return COD1_SPATIAL_OK;}
 memset(&area,0,sizeof(area));
 for(k=0;k<3;k++){
  low[k]=C1PS_Store((double)(q.start[k]<q.end[k]?q.start[k]:q.end[k])+q.mins[k]-1.0);
  high[k]=C1PS_Store((double)(q.start[k]>q.end[k]?q.start[k]:q.end[k])+q.maxs[k]+1.0);
 }
 area.mins=low;area.maxs=high;area.mask=q.contentsMask;
 status=CS_Area_r(sv_worldSectors,&area,ENTITYNUM_NONE);if(status!=COD1_SPATIAL_OK)return status;
 for(i=0;i<area.count;i++){
  int slot=area.slots[i];sharedEntity_t*ent=SV_GentityNum(slot);uint32_t contents;
  if(CS_Ignored(slot,ent,q.passEntity))continue;
  status=CS_Contents(slot,ent,&contents);if(status!=COD1_SPATIAL_OK)return status;
  if(!(contents&q.contentsMask))continue;
  if(!ent->r.linked||!CS_Finite(ent->r.currentOrigin))return COD1_SPATIAL_STALE;
  for(k=0;k<3;k++)if(fabs(ent->r.currentOrigin[k])>1000000)return COD1_SPATIAL_UNAVAILABLE;
  if(ent->r.bmodel){
   if(ent->s.modelindex<=0||ent->s.modelindex>=CM_NumInlineModels())return COD1_SPATIAL_INVALID;
   if(!CS_Finite(ent->r.currentAngles)||!VectorCompare(ent->r.currentAngles,vec3_origin))return COD1_SPATIAL_UNAVAILABLE;
   if(!CM_Cod1PathNativeSight(q.start,q.end,q.mins,q.maxs,ent->r.currentOrigin,ent->s.modelindex,q.contentsMask,&result))return COD1_SPATIAL_UNAVAILABLE;
  }else{
   C1PathSight shape;float enter,leave;
   int capsule=cod1SpatialActors[slot].active?(cod1SpatialActors[slot].flags&COD1_SPATIAL_NATIVE_CAPSULE_FLAG):(ent->r.svFlags&SVF_CAPSULE);
   if(capsule)return COD1_SPATIAL_UNAVAILABLE;
   if(!CS_Bounds(ent->r.mins,ent->r.maxs))return COD1_SPATIAL_INVALID;
   for(k=0;k<3;k++)if(fabs(ent->r.mins[k])>1000000||fabs(ent->r.maxs[k])>1000000)return COD1_SPATIAL_UNAVAILABLE;
   C1PS_Prepare(&shape,q.start,q.end,q.mins,q.maxs,ent->r.currentOrigin);
   result=C1PS_Axes(&shape,ent->r.mins,ent->r.maxs,&enter,&leave);
  }
  if(result){*out=-1;return COD1_SPATIAL_OK;}
 }
 *out=0;return COD1_SPATIAL_OK;
}

typedef struct {
    const cod1SpatialTraceQuery_t *query;
    float sectorExtent[3];
    int result;
} C1BoxSightWalk;

static int CS_BoxSightTarget(C1BoxSightWalk *walk, svEntity_t *entry) {
    const cod1SpatialTraceQuery_t *q = walk->query;
    int slot = (int)(entry - sv.svEntities), status;
    sharedEntity_t *ent;
    uint32_t contents;

    if (slot < 0 || slot >= sv.num_entities || slot >= ENTITYNUM_WORLD)
        return COD1_SPATIAL_INVALID;
    ent = SV_GEntityForSvEntity(entry);
    if (CS_Ignored(slot, ent, q->passEntity))
        return COD1_SPATIAL_OK;
    status = CS_Contents(slot, ent, &contents);
    if (status != COD1_SPATIAL_OK || !(contents & q->contentsMask))
        return status;
    if (!ent->r.linked || !CS_Finite(ent->r.currentOrigin))
        return COD1_SPATIAL_STALE;

    if (ent->r.bmodel) {
        if (ent->s.modelindex <= 0 || ent->s.modelindex >= CM_NumInlineModels())
            return COD1_SPATIAL_INVALID;
        if (!CM_Cod1BoxSight(q->start, q->end, q->mins, q->maxs, ent->r.currentOrigin,
            ent->r.currentAngles, ent->s.modelindex, q->contentsMask, &walk->result))
            return COD1_SPATIAL_UNAVAILABLE;
    } else {
        const cod1SpatialActorState_t *actor = &cod1SpatialActors[slot];
        int capsule = actor->active ? (actor->flags & COD1_SPATIAL_NATIVE_CAPSULE_FLAG)
                                    : (ent->r.svFlags & SVF_CAPSULE);
        if (!CS_Bounds(ent->r.mins,ent->r.maxs))
            return COD1_SPATIAL_INVALID;
        walk->result = C1PS_BoxTarget(q->start, q->end, q->mins, q->maxs, ent->r.currentOrigin,
                                    ent->r.mins, ent->r.maxs, capsule);
    }
    if (walk->result)
        walk->result = -1;
    return COD1_SPATIAL_OK;
}

static void CS_BoxSightPoint(const float *start, const float *end, double fraction, float *point) {
    int i;
    for (i = 0; i < 3; ++i)
        point[i] = C1PS_Store(((double)end[i] - start[i]) * fraction + start[i]);
}

/* The split clips traversal only. Each target uses the full query. */
static int CS_BoxSightSector(C1BoxSightWalk *walk, worldSector_t *node,
                            const float *start, const float *end) {
    svEntity_t *entry;
    int axis = node->axis, status;

    if (axis != -1) {
        float first = C1PS_Store((double)start[axis] - node->dist);
        float last = C1PS_Store((double)end[axis] - node->dist);
        float extent = walk->sectorExtent[axis];
        if (first >= extent && last >= extent) {
            status = CS_BoxSightSector(walk, node->children[0], start, end);
        } else if (first < -extent && last < -extent) {
            status = CS_BoxSightSector(walk, node->children[1], start, end);
        } else {
            int side = 0;
            double nearFraction = 1.0;
            float farFraction = 0.0f, mid[3];

            if (first < last) {
                double inverse = 1.0 / ((double)first - last);
                side = 1;
                nearFraction = ((double)first - extent) * inverse;
                farFraction = C1PS_Store(((double)first + extent) * inverse);
            } else if (first > last) {
                double inverse = 1.0 / ((double)first - last);
                nearFraction = ((double)first + extent) * inverse;
                farFraction = C1PS_Store(((double)first - extent) * inverse);
            }

            CS_BoxSightPoint(start, end, nearFraction > 1.0 ? 1.0 : nearFraction, mid);
            status = CS_BoxSightSector(walk, node->children[side], start, mid);
            if (status != COD1_SPATIAL_OK || walk->result)
                return status;
            CS_BoxSightPoint(start, end, farFraction < 0.0f ? 0.0 : farFraction, mid);
            status = CS_BoxSightSector(walk, node->children[side ^ 1], mid, end);
        }
        if (status != COD1_SPATIAL_OK || walk->result)
            return status;
    }

    for (entry = node->entities; entry; entry = entry->nextEntityInWorldSector) {
        status = CS_BoxSightTarget(walk, entry);
        if (status != COD1_SPATIAL_OK || walk->result)
            return status;
    }
    return COD1_SPATIAL_OK;
}

static int CS_BoxSightNative(const cod1SpatialTraceQuery_t *query, int *out) {
    cod1SpatialTraceQuery_t input;
    C1BoxSightWalk walk = {0};
    float start[3], end[3];
    int status, i;

    if (!query || !out)
        return COD1_SPATIAL_INVALID;
    {
        uintptr_t a = (uintptr_t)query, b = (uintptr_t)out;
        if (a <= b ? b - a < sizeof(*query) : a - b < sizeof(*out))
            return COD1_SPATIAL_INVALID;
    }
    input = *query;
    if (input.version != COD1_SPATIAL_VERSION || input.bytes != sizeof(input) ||
        !CS_Finite(input.start) || !CS_Finite(input.end) || !CS_Bounds(input.mins, input.maxs))
        return COD1_SPATIAL_INVALID;
    for (i = 0; i < 3; ++i) {
        if (input.mins[i] >= input.maxs[i])
            return COD1_SPATIAL_INVALID;
    }
    if (!CS_TableReady() || !CM_HasV59() || !sv_numworldSectors)
        return COD1_SPATIAL_UNAVAILABLE;
    if (!CS_Passes(input.passEntity))
        return COD1_SPATIAL_INVALID;

    if (!CM_Cod1BoxSight(input.start, input.end, input.mins, input.maxs, vec3_origin, NULL,
                        0, input.contentsMask, &walk.result))
        return COD1_SPATIAL_UNAVAILABLE;
    if (!walk.result) {
        walk.query = &input;
        /* The original SERVER wrapper spills the X midpoint to float. */
        for (i = 0; i < 3; ++i) {
            double center = ((double)input.mins[i] + input.maxs[i]) * 0.5;
            if (i == 0)
                center = C1PS_Store(center);
            walk.sectorExtent[i] = C1PS_Store(((double)input.maxs[i] - input.mins[i]) * 0.5 + 1.0);
            start[i] = C1PS_Store((double)input.start[i] + center);
            end[i] = C1PS_Store((double)input.end[i] + center);
        }
        status = CS_BoxSightSector(&walk, sv_worldSectors, start, end);
        if (status != COD1_SPATIAL_OK)
            return status;
    }
    *out = walk.result;
    return COD1_SPATIAL_OK;
}

#include "sv_cod1_point_sight.inc"
typedef enum { C1_SIGHT_PATH, C1_SIGHT_BOX, C1_SIGHT_POINT } c1SightKind;
static int CS_SightNative(const cod1SpatialTraceQuery_t *q, int *out, c1SightKind kind, int previous) {
 if (kind == C1_SIGHT_POINT) return CS_PointSightNative(q, previous, out);
 return kind == C1_SIGHT_BOX ? CS_BoxSightNative(q, out) : CS_PathWorldNative(q, out);
}
static int CS_RunPathSight(const cod1SpatialTraceQuery_t *q, int *out, c1SightKind kind, int previous) {
 int status;
#if defined(_MSC_VER) && defined(_M_IX86)
 unsigned char saved[108],discard[108];unsigned mx,nearMx=0x1f80;unsigned short cw=0x027f;
 __asm fnsave saved
 __asm stmxcsr mx
 __asm fldcw cw
 __asm ldmxcsr nearMx
 status = CS_SightNative(q, out, kind, previous);
 __asm fnsave discard
 __asm ldmxcsr mx
 __asm frstor saved
#else
 status = CS_SightNative(q, out, kind, previous);
#endif
 return status;
}

int SV_Cod1PathWorldSight(const cod1SpatialTraceQuery_t *q, int *out) {
    return CS_RunPathSight(q, out, C1_SIGHT_PATH, 0);
}

int SV_Cod1BoxSight(const cod1SpatialTraceQuery_t *q, int *out) {
    return CS_RunPathSight(q, out, C1_SIGHT_BOX, 0);
}

int SV_Cod1PointSight(const cod1SpatialTraceQuery_t *q, int previous, int *out) {
    return CS_RunPathSight(q, out, C1_SIGHT_POINT, previous);
}
