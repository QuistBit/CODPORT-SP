/* R103 private, checked CoD query lane. Sole owner: sv_world.c.
 * No DObj backend is substituted with a bbox. The supported no-DObj branch
 * is the native constructor's initial ordinary hull/link subset. */
#include "../qcommon/cod1_point_capsule.h"
#include "../qcommon/cod1_world_contact.h"
typedef struct {
    int active;
    cod1SpatialActorKey_t key;
    sharedEntity_t *entity;
    uint32_t contents, flags;
    vec3_t origin, angles, mins, maxs;
    vec3_t areaMins, areaMaxs;
    uint64_t topologySerial;
    int hasDObj;
} cod1SpatialActorState_t;

#include "sv_cod1_location_trace.h"
static int CDT_Active(unsigned slot);
static int CS_ModelLaneCurrent(int slot);
static int CS_LocationTarget(int slot,const float *start,const float *end,uint32_t mask,
    const unsigned char *priorities,unsigned priorityCount,trace_t *best,cod1LocationPart_t *part);
static int CS_LinkModelArea(int slot,cod1SpatialActorState_t *state);

static cod1SpatialActorState_t cod1SpatialActors[MAX_GENTITIES];
static uint64_t cod1SpatialEpoch;
static int cod1SpatialActive;

static void SV_Cod1SpatialClearScene( void ) {
    memset(cod1SpatialActors,0,sizeof(cod1SpatialActors));
    cod1SpatialEpoch=0;
    cod1SpatialActive=0;
}

static void SV_Cod1SpatialDropSlot( int slot ) {
    if (slot<0 || slot>=MAX_GENTITIES) return;
    if (cod1SpatialActors[slot].active) {
        memset(&cod1SpatialActors[slot],0,sizeof(cod1SpatialActors[slot]));
        --cod1SpatialActive;
        if (!cod1SpatialActive) cod1SpatialEpoch=0;
    }
}

static int CS_TableReady( void ) {
    return sv.gentities && sv.gentitySize>=(int)sizeof(sharedEntity_t) &&
        sv.gentitySize<=INT_MAX/MAX_GENTITIES &&
        sv.num_entities>0 && sv.num_entities<=MAX_GENTITIES;
}

static int CS_Finite( const float *v ) {
    int i;
    if (!v) return 0;
    for (i=0;i<3;++i)
        if (!(v[i]>=-FLT_MAX && v[i]<=FLT_MAX)) return 0;
    return 1;
}

static int CS_Bounds( const float *mins, const float *maxs ) {
    int i;
    if (!CS_Finite(mins) || !CS_Finite(maxs)) return 0;
    for (i=0;i<3;++i) if (mins[i]>maxs[i]) return 0;
    return 1;
}

static int CS_Passes( const int32_t *passes ) {
    int i;
    for (i=0;i<2;++i) {
        int slot=passes[i];
        if (slot==ENTITYNUM_NONE) continue;
        if (slot<0 || slot>=sv.num_entities || slot>=ENTITYNUM_WORLD ||
            SV_GentityNum(slot)->s.number!=slot) return 0;
    }
    return 1;
}

static int CS_KeyEqual( const cod1SpatialActorKey_t *a, const cod1SpatialActorKey_t *b ) {
    return a->epoch==b->epoch && a->lease==b->lease &&
        a->slot==b->slot && a->generation==b->generation;
}

static int CS_KeyValid( const cod1SpatialActorKey_t *key ) {
    return key->epoch && key->lease && key->generation &&
        key->slot<ENTITYNUM_WORLD;
}

static int CS_StateShape( int slot, const sharedEntity_t *ent ) {
    const cod1SpatialActorState_t *state=&cod1SpatialActors[slot];
    return state->active && state->entity==ent && state->key.epoch==cod1SpatialEpoch &&
        ent->s.number==slot && ent->r.linked && !ent->r.bmodel &&
        (ent->r.svFlags & SVF_NOCLIENT) && !(ent->r.svFlags & (SVF_BOT|SVF_CASTAI)) &&
        VectorCompare(state->mins,ent->r.mins) && VectorCompare(state->maxs,ent->r.maxs);
}

static int CS_StateValid( int slot, const sharedEntity_t *ent ) {
    const cod1SpatialActorState_t *state=&cod1SpatialActors[slot];
    return CS_StateShape(slot,ent) &&
        VectorCompare(state->origin,ent->r.currentOrigin) &&
        VectorCompare(state->angles,ent->r.currentAngles);
}

/* Cleanup needs the exact registered association, not query eligibility.
 * Same-key callbacks may alter pose or flags and still require unlink. */
static int CS_StateAssociated( int slot, const sharedEntity_t *ent ) {
    const cod1SpatialActorState_t *state=&cod1SpatialActors[slot];
    return state->active && state->entity==ent && state->key.epoch==cod1SpatialEpoch &&
        slot>=0 && slot<sv.num_entities && SV_GentityNum(slot)==ent && ent->s.number==slot;
}

static int CS_Contents( int slot, const sharedEntity_t *ent, uint32_t *contents ) {
    if (slot<0 || slot>=sv.num_entities || slot>=ENTITYNUM_WORLD || ent->s.number!=slot)
        return COD1_SPATIAL_INVALID;
    if (cod1SpatialActors[slot].active) {
        if (!CS_StateValid(slot,ent) || !CS_ModelLaneCurrent(slot)) return COD1_SPATIAL_STALE;
        *contents=cod1SpatialActors[slot].contents;
    } else *contents=(uint32_t)ent->r.contents;
    return COD1_SPATIAL_OK;
}

typedef struct {
    const float *mins, *maxs;
    uint32_t mask;
    int slots[MAX_GENTITIES], count;
    int entityBounds;
} cod1SpatialArea_t;

/* GAME 67D20 can change origin and angles before the next Actor
 * spatial publication. A mask which excludes the registered contents
 * consumes no pose or DObj. The slot, lease and hull must still match. */
static int CS_AreaContents(int slot,const sharedEntity_t *ent,uint32_t mask,uint32_t *contents){
    const cod1SpatialActorState_t *state;
    if(slot<0||slot>=sv.num_entities||slot>=ENTITYNUM_WORLD||ent->s.number!=slot)
        return COD1_SPATIAL_INVALID;
    state=&cod1SpatialActors[slot];
    if(state->active&&!(state->contents&mask)){
        if(!CS_KeyValid(&state->key)||state->key.slot!=(unsigned)slot||!CS_StateShape(slot,ent))
            return COD1_SPATIAL_STALE;
        *contents=state->contents;
        return COD1_SPATIAL_OK;
    }
    return CS_Contents(slot,ent,contents);
}

static int CS_Area_r( worldSector_t *node, cod1SpatialArea_t *area, int suppressedEntity ) {
    svEntity_t *entry;
    for (entry=node->entities;entry;entry=entry->nextEntityInWorldSector) {
        int slot=(int)(entry-sv.svEntities), status;
        uint32_t contents;
        sharedEntity_t *ent;
        if (slot<0 || slot>=MAX_GENTITIES) return COD1_SPATIAL_INVALID;
        if (slot==suppressedEntity) continue;
        ent=SV_GEntityForSvEntity(entry);
        status=CS_AreaContents(slot,ent,area->mask,&contents);
        if (status!=COD1_SPATIAL_OK) return status;
        if (!(contents & area->mask)) continue;
        if (!CS_Bounds(ent->r.absmin,ent->r.absmax)) return COD1_SPATIAL_INVALID;
        {
            const float *low=ent->r.absmin, *high=ent->r.absmax;
            /* ENGINE 44DF2F uses the DObj XY envelope to link sectors.
             * Service 44 (41F9CD..41FA2D) tests the linked entity's six
             * physical abs bounds. Trace candidates still need the envelope. */
            if (!area->entityBounds && cod1SpatialActors[slot].active) {
                low=cod1SpatialActors[slot].areaMins;
                high=cod1SpatialActors[slot].areaMaxs;
            }
            if (low[0]>area->maxs[0] || low[1]>area->maxs[1] ||
                low[2]>area->maxs[2] || high[0]<area->mins[0] ||
                high[1]<area->mins[1] || high[2]<area->mins[2]) continue;
        }
        if (area->count>=MAX_GENTITIES) return COD1_SPATIAL_OVERFLOW;
        area->slots[area->count++]=slot;
    }
    if (node->axis!=-1) {
        int status;
        if (area->maxs[node->axis]>node->dist) {
            status=CS_Area_r(node->children[0],area,suppressedEntity);
            if (status!=COD1_SPATIAL_OK) return status;
        }
        if (area->mins[node->axis]<node->dist) {
            status=CS_Area_r(node->children[1],area,suppressedEntity);
            if (status!=COD1_SPATIAL_OK) return status;
        }
    }
    return COD1_SPATIAL_OK;
}

int SV_Cod1SpatialArea( const cod1SpatialAreaQuery_t *query, int *slots, int capacity, int *count ) {
    cod1SpatialAreaQuery_t input;
    cod1SpatialArea_t area;
    int status;
    if (!query || !count || capacity<0 || capacity>MAX_GENTITIES || (capacity && !slots))
        return COD1_SPATIAL_INVALID;
    input=*query;
    if (input.version!=COD1_SPATIAL_VERSION || input.bytes!=sizeof(input) ||
        !CS_Bounds(input.mins,input.maxs)) return COD1_SPATIAL_INVALID;
    if (!CS_TableReady() || !CM_HasV59() || !sv_numworldSectors) return COD1_SPATIAL_UNAVAILABLE;
    memset(&area,0,sizeof(area));
    area.mins=input.mins; area.maxs=input.maxs; area.mask=input.contentsMask;
    area.entityBounds=1;
    status=CS_Area_r(sv_worldSectors,&area,ENTITYNUM_NONE);
    if (status!=COD1_SPATIAL_OK) return status;
    *count=area.count;
    if (area.count>capacity) return COD1_SPATIAL_OVERFLOW;
    if (area.count) memcpy(slots,area.slots,(size_t)area.count*sizeof(*slots));
    return COD1_SPATIAL_OK;
}

/* Exact native two-pass policy. Only the pass owner's NONE sentinel becomes
 * -1. A candidate's owner remains its raw value; this is not recursive. */
static int CS_Ignored( int slot, const sharedEntity_t *ent, const int32_t *passes ) {
    int i;
    for (i=0;i<2;++i) {
        int pass=passes[i], owner;
        if (pass==ENTITYNUM_NONE) continue;
        if (slot==pass || ent->r.ownerNum==pass) return 1;
        owner=SV_GentityNum(pass)->r.ownerNum;
        if (owner==ENTITYNUM_NONE) owner=-1;
        if (ent->r.ownerNum==owner) return 1;
    }
    return 0;
}

static int CS_TraceValid( const trace_t *trace ) {
    return trace->fraction>=0.0f && trace->fraction<=1.0f &&
        CS_Finite(trace->endpos) && CS_Finite(trace->plane.normal) &&
        trace->plane.dist>=-FLT_MAX && trace->plane.dist<=FLT_MAX;
}

/* A native V59 mesh can back up to just before its start on a terrain
 * edge. The raw collision result still names WORLD for an inline mesh. */
static int CS_WorldTraceValid( const trace_t *trace, uint32_t mask ) {
    if (trace->fraction>=0) return CS_TraceValid(trace);
    return trace->entityNum==ENTITYNUM_WORLD && !trace->allsolid &&
        (trace->contents & mask) && CS_Finite(trace->endpos) && CS_Finite(trace->plane.normal) &&
        trace->plane.dist>=-FLT_MAX && trace->plane.dist<=FLT_MAX &&
        C1WorldMeshInset(trace->fraction,trace->plane.normal);
}

/* CS_Area_r first tests the swept AABB. For point rays the same actor
 * bounds can reject diagonal misses before requesting a DObj narrow phase.
 * Include the native area query's unit margin and all boundary contacts. */
static int CS_PointMissesArea(const float *start,const float *end,const float *lo,const float *hi){
    double enter=0.0,leave=1.0;
    int i;
    if(!CS_Bounds(lo,hi))return 0;
    for(i=0;i<3;i++){
        double a=(double)lo[i]-1.0,b=(double)hi[i]+1.0,d=(double)end[i]-start[i];
        if(d==0){
            if(start[i]<a || start[i]>b)return 1;
        }else{
            double t0=(a-start[i])/d,t1=(b-start[i])/d;
            if(t0>t1){double swap=t0;t0=t1;t1=swap;}
            if(t0>enter)enter=t0;
            if(t1<leave)leave=t1;
            if(enter>leave)return 1;
        }
    }
    return 0;
}

static int CS_TargetTrace( trace_t *trace, int slot, const sharedEntity_t *ent,
    const float *start, const float *end, const float *mins, const float *maxs,
    uint32_t mask, int capsule, uint32_t contents, int locational ) {
    clipHandle_t model;
    const float *angles=vec3_origin;
    /* Original44E6C0 dispatches every nonzero hull to44DFF0. That
     * target path uses44DA80 primitive/brush shape even for a DObj actor.
     * Zero-extent point queries select44E110. Its +54 locational flag
     * must also be set before a DObj/flag8 may select model narrowphase.
     * Native syscall50/51 explicitly supply locational=0. */
    if (locational && mins[0]==maxs[0] && mins[1]==maxs[1] && mins[2]==maxs[2] &&
        cod1SpatialActors[slot].active && cod1SpatialActors[slot].hasDObj &&
        (cod1SpatialActors[slot].flags & COD1_SPATIAL_NATIVE_DOBJ_FLAG))
        return COD1_SPATIAL_UNAVAILABLE;
    if (!CS_Finite(ent->r.currentOrigin) || !CS_Finite(ent->r.currentAngles) ||
        !CS_Bounds(ent->r.mins,ent->r.maxs)) return COD1_SPATIAL_INVALID;
    {
        int i;
        for (i=0;i<3;++i) {
            double offset=((double)mins[i]+maxs[i])*0.5;
            double a=(double)start[i]+offset-ent->r.currentOrigin[i];
            double b=(double)end[i]+offset-ent->r.currentOrigin[i];
            if (a< -FLT_MAX || a>FLT_MAX || b< -FLT_MAX || b>FLT_MAX ||
                (double)ent->r.mins[i]+ent->r.maxs[i]< -FLT_MAX ||
                (double)ent->r.mins[i]+ent->r.maxs[i]>FLT_MAX)
                return COD1_SPATIAL_INVALID;
        }
    }
    if (ent->r.bmodel) {
        if (ent->s.modelindex<=0 || ent->s.modelindex>=CM_NumInlineModels())
            return COD1_SPATIAL_INVALID;
        /* Bound tilted sweeps to models handled entirely by the native
         * brush kernel. Do not send unsupported terrain to a fallback. */
        if (capsule && (ent->r.currentAngles[0] || ent->r.currentAngles[2])) {
            const int point=VectorCompare(mins,vec3_origin) && VectorCompare(maxs,vec3_origin);
            if ((!point && (!(maxs[0]>mins[0]) || !(maxs[1]>mins[1]) || !(maxs[2]>mins[2]))) ||
                !CM_Cod1InlineBrushModel(ent->s.modelindex))
                return COD1_SPATIAL_UNAVAILABLE;
        }
        model=CM_InlineModel(ent->s.modelindex);
        angles=ent->r.currentAngles;
    } else {
        int targetCapsule;
        if (cod1SpatialActors[slot].active)
            targetCapsule=(cod1SpatialActors[slot].flags & COD1_SPATIAL_NATIVE_CAPSULE_FLAG)!=0;
        else targetCapsule=(ent->r.svFlags & SVF_CAPSULE)!=0;
        if (targetCapsule && !capsule) {
            /* The same moving brush exchange handles zero-size shots and
             * the asymmetric sight and flight hulls used by grenade arcs. */
            if(VectorCompare(start,end))return COD1_SPATIAL_UNAVAILABLE;
            if(!C1PC_MovingBoxTrace(trace,start,end,mins,maxs,ent->r.mins,
                ent->r.maxs,ent->r.currentOrigin,(int)contents))
                return COD1_SPATIAL_INVALID;
            return CS_TraceValid(trace)?COD1_SPATIAL_OK:COD1_SPATIAL_UNAVAILABLE;
        }
        model=CM_TempBoxModelContents(ent->r.mins,ent->r.maxs,targetCapsule,(int)contents);
    }
    CM_Cod1NativeTransformedBoxTrace(trace,start,end,mins,maxs,model,(int)mask,
        ent->r.currentOrigin,angles,capsule);
    /* Inline terrain uses the same V59 capsule kernel as the world. Check
     * the raw contact before the nearest-hit merge assigns an entity slot.
     * Keep its signed fraction for ordering, including ties with the world.
     * No primitive, brush-only model or fallback shape gets this exception. */
    if (trace->fraction<0 && ent->r.bmodel && capsule &&
        ent->s.modelindex<MAX_INLINE_MODELS && !angles[0] && !angles[2] &&
        maxs[0]>mins[0] && maxs[2]>mins[2] && maxs[0]-mins[0]==maxs[1]-mins[1] &&
        !CM_Cod1InlineBrushModel(ent->s.modelindex) && CS_WorldTraceValid(trace,mask))
        return COD1_SPATIAL_OK;
    if (!CS_TraceValid(trace)) return COD1_SPATIAL_UNAVAILABLE;
    return COD1_SPATIAL_OK;
}

#include "sv_cod1_path_sight.inc"
#include "sv_cod1_path_world_sight.inc"

static int CS_QueryTrace( trace_t *output, const float *start, const float *end,
    const float *mins, const float *maxs, const int32_t *passes, uint32_t mask, int capsule, int sight, int locational,
    const unsigned char *priorities,unsigned priorityCount,cod1LocationPart_t *part,int suppressedEntity,int *worldOnly ) {
    trace_t result;
    cod1SpatialArea_t area;
    int i, status;
    if(worldOnly && (!capsule || sight || locational || part || priorities || priorityCount ||
        suppressedEntity!=ENTITYNUM_NONE))*worldOnly=0;
    if (!CS_TableReady() || !CM_HasV59() || !sv_numworldSectors) return COD1_SPATIAL_UNAVAILABLE;
    if (!CS_Passes(passes)) return COD1_SPATIAL_INVALID;
    /* Validate arithmetic before entering the CM kernel. Finite endpoints
     * alone do not make subtraction, centering or swept bounds finite. */
    for (i=0;i<3;++i) {
        double sum=(double)mins[i]+maxs[i], offset=sum*0.5;
        double delta=(double)end[i]-start[i];
        double lo=(start[i]<end[i]?start[i]:end[i])+(double)mins[i]-1.0;
        double hi=(start[i]>end[i]?start[i]:end[i])+(double)maxs[i]+1.0;
        double a=(double)start[i]+offset, b=(double)end[i]+offset;
        if (sum< -FLT_MAX || sum>FLT_MAX || delta< -FLT_MAX || delta>FLT_MAX ||
            lo< -FLT_MAX || hi>FLT_MAX || a< -FLT_MAX || a>FLT_MAX ||
            b< -FLT_MAX || b>FLT_MAX) return COD1_SPATIAL_INVALID;
    }
    if (!CM_Cod1NativeWorldTrace(&result,start,end,mins,maxs,(int)mask,capsule) ||
        !CS_WorldTraceValid(&result,mask)) return COD1_SPATIAL_UNAVAILABLE;
    if (result.fraction==0.0f || (sight &&
        (result.fraction<1.0f || result.startsolid || result.allsolid))) {
        *output=result; return COD1_SPATIAL_OK;
    }
    memset(&area,0,sizeof(area));
    {
        static const float zero[3]={0,0,0};
        float low[3], high[3];
        for (i=0;i<3;++i) {
            double lo=(start[i]<end[i]?start[i]:end[i])+(double)mins[i]-1.0;
            double hi=(start[i]>end[i]?start[i]:end[i])+(double)maxs[i]+1.0;
            if (lo< -FLT_MAX || hi>FLT_MAX) return COD1_SPATIAL_INVALID;
            low[i]=(float)lo; high[i]=(float)hi;
        }
        area.mins=low; area.maxs=high; area.mask=mask;
        status=CS_Area_r(sv_worldSectors,&area,suppressedEntity);
        if (status!=COD1_SPATIAL_OK) return status;
        /* The collected slot list owns no pointers into these local bounds. */
        area.mins=zero; area.maxs=zero;
    }
    for (i=0;i<area.count;++i) {
        int slot=area.slots[i];
        sharedEntity_t *ent=SV_GentityNum(slot);
        trace_t candidate;
        uint32_t contents;
        if (result.allsolid) break;
        if (CS_Ignored(slot,ent,passes)) continue;
        status=CS_Contents(slot,ent,&contents);
        if (status!=COD1_SPATIAL_OK) return status;
        if (!(contents & mask)) continue;
        if (part && cod1SpatialActors[slot].active && cod1SpatialActors[slot].hasDObj &&
            (cod1SpatialActors[slot].flags & 0x18)) {
            status=CS_LocationTarget(slot,start,end,mask,priorities,priorityCount,&result,part);
            if (status!=COD1_SPATIAL_OK) return status;
            continue;
        }
        if(locational && !capsule && !sight && (mask==UINT32_C(0x0280e031)||mask==UINT32_C(0x0200c061)) &&
           cod1SpatialActors[slot].active && cod1SpatialActors[slot].hasDObj &&
           (cod1SpatialActors[slot].flags & COD1_SPATIAL_NATIVE_DOBJ_FLAG) &&
           VectorCompare(mins,vec3_origin) && VectorCompare(maxs,vec3_origin) &&
           CS_PointMissesArea(start,end,cod1SpatialActors[slot].areaMins,cod1SpatialActors[slot].areaMaxs))
            continue;
        /* Even a missed target can change the CM temporary box and
         * its native contents flag. Never promote these calls. */
        if(worldOnly)*worldOnly=0;
        status=CS_TargetTrace(&candidate,slot,ent,start,end,mins,maxs,mask,capsule,contents,locational);
        if (status!=COD1_SPATIAL_OK) {
            Com_Printf("[R234] shot target trace refusal status=%d slot=%d native=%d dobj=%d flags=%08x svFlags=%08x bmodel=%d contents=%08x origin=(%g %g %g) mins=(%g %g %g) maxs=(%g %g %g) start=(%g %g %g) end=(%g %g %g) worldFraction=%g\n",status,slot,cod1SpatialActors[slot].active,cod1SpatialActors[slot].hasDObj,cod1SpatialActors[slot].flags,ent->r.svFlags,ent->r.bmodel,contents,ent->r.currentOrigin[0],ent->r.currentOrigin[1],ent->r.currentOrigin[2],ent->r.mins[0],ent->r.mins[1],ent->r.mins[2],ent->r.maxs[0],ent->r.maxs[1],ent->r.maxs[2],start[0],start[1],start[2],end[0],end[1],end[2],result.fraction);
            return status;
        }
        if (candidate.fraction<result.fraction) {
            qboolean oldStart=result.startsolid, oldAll=result.allsolid;
            candidate.entityNum=slot;
            /* Generic native clip merge preserves backend contents. DObj
             * point trace's separate restitution path is not implemented. */
            result=candidate;
            if (part) memset(part,0,sizeof(*part));
            result.startsolid|=oldStart; result.allsolid|=oldAll;
        } else {
            result.startsolid|=candidate.startsolid;
            result.allsolid|=candidate.allsolid;
        }
        /* Native sight is a boolean first-blocker query, not a nearest-hit
         * search. Later targets cannot invalidate an already proved block. */
        if (sight && (result.fraction<1.0f || result.startsolid || result.allsolid)) {
            *output=result; return COD1_SPATIAL_OK;
        }
    }
    *output=result;
    return COD1_SPATIAL_OK;
}

static int CS_CapsuleTrace(const cod1SpatialTraceQuery_t *query,trace_t *output,int *worldOnly) {
    cod1SpatialTraceQuery_t input;
    trace_t result;
    int status,zeroHull;
    double widthX, widthY, height;
    if (!query || !output) return COD1_SPATIAL_INVALID;
    input=*query;
    if (input.version!=COD1_SPATIAL_VERSION || input.bytes!=sizeof(input) ||
        !CS_Finite(input.start) || !CS_Finite(input.end) || !CS_Bounds(input.mins,input.maxs))
        return COD1_SPATIAL_INVALID;
    widthX=(double)input.maxs[0]-input.mins[0];
    widthY=(double)input.maxs[1]-input.mins[1];
    height=(double)input.maxs[2]-input.mins[2];
    zeroHull=input.mins[0]==0&&input.mins[1]==0&&input.mins[2]==0&&input.maxs[0]==0&&input.maxs[1]==0&&input.maxs[2]==0;
    if (!zeroHull&&!(widthX>0 && widthX==widthY && widthX<=FLT_MAX && height>0 && height<=FLT_MAX))
        return COD1_SPATIAL_INVALID;
    status=CS_QueryTrace(&result,input.start,input.end,input.mins,input.maxs,
        input.passEntity,input.contentsMask,qtrue,qfalse,qfalse,NULL,0,NULL,ENTITYNUM_NONE,worldOnly);
    if (status==COD1_SPATIAL_OK) *output=result;
    return status;
}

int SV_Cod1SpatialCapsuleTrace(const cod1SpatialTraceQuery_t *query,trace_t *output) {
    return CS_CapsuleTrace(query,output,NULL);
}
/* The movement call uses two separate automatic objects. Reject an
 * overlapping request at the import as well, before touching the world
 * or returning a result into shared GAME or SV records. */
static int CS_ReadOverlaps(const void*a,size_t n,const void*b,size_t m){
    uintptr_t x=(uintptr_t)a,y=(uintptr_t)b;
    if(!x || !y || !n || !m || n-1>UINTPTR_MAX-x || m-1>UINTPTR_MAX-y)return 1;
    return x<=y ? y-x<n : x-y<m;
}
static int CS_ReadPrivate(const void *p,size_t bytes){
    return !CS_ReadOverlaps(p,bytes,&sv,sizeof(sv)) &&
        !CS_ReadOverlaps(p,bytes,cod1SpatialActors,sizeof(cod1SpatialActors)) &&
        !CS_ReadOverlaps(p,bytes,sv.gentities,(size_t)sv.gentitySize*MAX_GENTITIES) &&
        !CS_ReadOverlaps(p,bytes,sv.gameClients,(size_t)sv.gameClientSize*MAX_CLIENTS);
}
int SV_Cod1NavigationCapsule(const cod1SpatialTraceQuery_t *query,trace_t *output) {
    int status,worldOnly;
    if(CS_ReadOverlaps(query,sizeof(*query),output,sizeof(*output)))return COD1_SPATIAL_INVALID;
    if(!CS_TableReady() || !sv.gameClients || sv.gameClientSize<(int)sizeof(playerState_t) ||
       sv.gameClientSize>INT_MAX/MAX_CLIENTS)return CS_CapsuleTrace(query,output,NULL);
    if(!CS_ReadPrivate(query,sizeof(*query)) || !CS_ReadPrivate(output,sizeof(*output)))return COD1_SPATIAL_INVALID;
    worldOnly=CM_Cod1CapsuleReadAvailable();
    status=CS_CapsuleTrace(query,output,&worldOnly);
    if(status!=COD1_SPATIAL_OK || !worldOnly || !CM_Cod1CapsuleReadAvailable())return status;
    return COD1_CAPSULE_READ_WORLD;
}

/* R113 reuses the versioned typed trace shape with an exact zero-size hull.
 * Preserve raw contents and both exclusions through the existing native-only
 * nearest-hit lane. Unsupported capsule/DObj geometry remains unavailable;
 * a failure never publishes an incomplete world or dynamic result. */
/* Ordinary syscall50: explicit bounds (including zero extent), locational0.
 * Preserve masks/exclusions and unsupported swept-box/target-capsule checks.
 * The old point-ray entry retains its conservative model-aware domain. */
int SV_Cod1SpatialBoxTrace(const cod1SpatialTraceQuery_t *query,trace_t *output){
 cod1SpatialTraceQuery_t input;trace_t result;int status;
 if(!query||!output)return COD1_SPATIAL_INVALID;
 input=*query;
 if(input.version!=COD1_SPATIAL_VERSION||input.bytes!=sizeof(input)||
    !CS_Finite(input.start)||!CS_Finite(input.end)||!CS_Bounds(input.mins,input.maxs))return COD1_SPATIAL_INVALID;
 status=CS_QueryTrace(&result,input.start,input.end,input.mins,input.maxs,input.passEntity,input.contentsMask,qfalse,qfalse,qfalse,NULL,0,NULL,ENTITYNUM_NONE,NULL);
 if(status==COD1_SPATIAL_OK)*output=result;
 return status;
}

int SV_Cod1SpatialPointTrace( const cod1SpatialTraceQuery_t *query, trace_t *output ) {
    cod1SpatialTraceQuery_t input;
    trace_t result;
    int i, status;
    if (!query || !output) return COD1_SPATIAL_INVALID;
    input=*query;
    if (input.version!=COD1_SPATIAL_VERSION || input.bytes!=sizeof(input) ||
        !CS_Finite(input.start) || !CS_Finite(input.end)) return COD1_SPATIAL_INVALID;
    for (i=0;i<3;++i)
        if (input.mins[i]!=0.0f || input.maxs[i]!=0.0f) return COD1_SPATIAL_INVALID;
    status=CS_QueryTrace(&result,input.start,input.end,input.mins,input.maxs,
        input.passEntity,input.contentsMask,qfalse,qfalse,qtrue,NULL,0,NULL,ENTITYNUM_NONE,NULL);
    if (status==COD1_SPATIAL_OK) *output=result;
    return status;
}

int SV_Cod1SpatialLocationTrace(const cod1SpatialTraceQuery_t *query,
    const unsigned char *priorities,unsigned priorityCount,int suppressedEntity,svCod1LocationTrace_t *output) {
    cod1SpatialTraceQuery_t input;
    unsigned char table[256];
    svCod1LocationTrace_t result={0};
    int status;
    if (!query || !priorities || !priorityCount || priorityCount>sizeof(table) || !output)
        return COD1_SPATIAL_INVALID;
    input=*query;
    if (input.version!=COD1_SPATIAL_VERSION || input.bytes!=sizeof(input) ||
        !CS_Finite(input.start) || !CS_Finite(input.end) ||
        !VectorCompare(input.mins,vec3_origin) || !VectorCompare(input.maxs,vec3_origin))
        return COD1_SPATIAL_INVALID;
    memcpy(table,priorities,priorityCount);
    status=CS_QueryTrace(&result.trace,input.start,input.end,input.mins,input.maxs,
        input.passEntity,input.contentsMask,qfalse,qfalse,qtrue,table,priorityCount,&result.part,suppressedEntity,NULL);
    if (status==COD1_SPATIAL_OK) *output=result;
    return status;
}

int SV_Cod1SpatialSight( const cod1SpatialSightQuery_t *query, int *blocked ) {
    cod1SpatialSightQuery_t input;
    trace_t result;
    int status;
    if (!query || !blocked) return COD1_SPATIAL_INVALID;
    input=*query;
    if (input.version!=COD1_SPATIAL_VERSION || input.bytes!=sizeof(input) ||
        !CS_Finite(input.start) || !CS_Finite(input.end)) return COD1_SPATIAL_INVALID;
    status=CS_QueryTrace(&result,input.start,input.end,vec3_origin,vec3_origin,
        input.passEntity,input.contentsMask,qfalse,qtrue,qtrue,NULL,0,NULL,ENTITYNUM_NONE,NULL);
    if (status==COD1_SPATIAL_OK)
        *blocked=result.fraction<1.0f || result.startsolid || result.allsolid;
    return status;
}

/* GAME 596A5 relinks the same animated Actor after 500 ms. A corpse
 * link cannot construct a slot, change the skeleton, end an outstanding
 * contents override or convert a corpse back to the live hull. */
static int CS_ActorRelinkContents(const cod1SpatialActorLink_t *q,const cod1SpatialActorState_t *prior) {
    if (q->nativeContents==COD1_SPATIAL_ACTOR_CONTENTS)
        return !prior->active || prior->contents!=CONTENTS_CORPSE;
    return q->nativeContents==CONTENTS_CORPSE && q->hasDObj==1 &&
        prior->active && prior->hasDObj && prior->topologySerial &&
        (prior->contents==COD1_SPATIAL_ACTOR_CONTENTS || prior->contents==CONTENTS_CORPSE);
}

int SV_Cod1SpatialActorLink( const cod1SpatialActorLink_t *request ) {
    cod1SpatialActorLink_t input;
    cod1SpatialActorState_t state;
    sharedEntity_t *ent;
    int i,freshBody;
    if (!request) return COD1_SPATIAL_INVALID;
    input=*request;
    if (input.version!=COD1_SPATIAL_VERSION || input.bytes!=sizeof(input)) return COD1_SPATIAL_INVALID;
    if (!CS_TableReady() || !CM_HasV59() || !sv_numworldSectors) return COD1_SPATIAL_UNAVAILABLE;
    if (!CS_KeyValid(&input.key) || input.key.slot>=(uint32_t)sv.num_entities)
        return COD1_SPATIAL_INVALID;
    /* A completed body owns a fresh model, but has no prior spatial
     * record. CS_LinkModelArea proves that exact key before publication. */
    freshBody=input.nativeContents==CONTENTS_CORPSE && input.hasDObj==1 &&
        !cod1SpatialActors[input.key.slot].active;
    if (!freshBody && !CS_ActorRelinkContents(&input,&cod1SpatialActors[input.key.slot]))
        return COD1_SPATIAL_INVALID;
    if (CDT_Active(input.key.slot)) return COD1_SPATIAL_UNAVAILABLE;
    if (input.hasDObj && !freshBody && (!cod1SpatialActors[input.key.slot].active ||
        !cod1SpatialActors[input.key.slot].hasDObj || !CS_ModelLaneCurrent((int)input.key.slot))) return COD1_SPATIAL_UNAVAILABLE;
    if (!input.hasDObj && cod1SpatialActors[input.key.slot].active && cod1SpatialActors[input.key.slot].hasDObj) return COD1_SPATIAL_STALE;
    if (cod1SpatialEpoch && input.key.epoch!=cod1SpatialEpoch) return COD1_SPATIAL_STALE;
    if (cod1SpatialActors[input.key.slot].active &&
        !CS_KeyEqual(&cod1SpatialActors[input.key.slot].key,&input.key)) return COD1_SPATIAL_STALE;
    ent=SV_GentityNum((int)input.key.slot);
    if (ent->s.number!=(int)input.key.slot || ent->r.bmodel ||
        !(ent->r.svFlags & SVF_NOCLIENT) || (ent->r.svFlags & (SVF_BOT|SVF_CASTAI)) ||
        !CS_Finite(ent->r.currentOrigin) || !CS_Finite(ent->r.currentAngles) ||
        !CS_Bounds(ent->r.mins,ent->r.maxs) ||
        (ent->r.linked && !cod1SpatialActors[input.key.slot].active)) return COD1_SPATIAL_INVALID;
    for (i=0;i<3;++i) {
        double low=(double)ent->r.currentOrigin[i]+ent->r.mins[i]-1.0;
        double high=(double)ent->r.currentOrigin[i]+ent->r.maxs[i]+1.0;
        if (low< -FLT_MAX || high>FLT_MAX) return COD1_SPATIAL_INVALID;
    }
    memset(&state,0,sizeof(state));
    state.active=1; state.key=input.key; state.entity=ent;
    state.contents=input.nativeContents; state.flags=input.nativeServerFlags;
    VectorCopy(ent->r.currentOrigin,state.origin); VectorCopy(ent->r.currentAngles,state.angles);
    VectorCopy(ent->r.mins,state.mins); VectorCopy(ent->r.maxs,state.maxs);
    state.hasDObj=input.hasDObj!=0;
    if(state.hasDObj){state.topologySerial=cod1SpatialActors[input.key.slot].topologySerial;if(!CS_LinkModelArea((int)input.key.slot,&state))return COD1_SPATIAL_STALE;}
    SV_LinkEntityArea(ent,state.hasDObj?state.areaMins:NULL,state.hasDObj?state.areaMaxs:NULL);
    if (!ent->r.linked) return COD1_SPATIAL_UNAVAILABLE;
    if(!state.hasDObj){VectorCopy(ent->r.absmin,state.areaMins); VectorCopy(ent->r.absmax,state.areaMaxs);}
    if (!cod1SpatialActors[input.key.slot].active) ++cod1SpatialActive;
    else if (cod1SpatialActors[input.key.slot].contents!=state.contents) SV_Cod1LocationInvalidate();
    cod1SpatialActors[input.key.slot]=state;
    cod1SpatialEpoch=input.key.epoch;
    return COD1_SPATIAL_OK;
}

int SV_Cod1SpatialActorUnlink( const cod1SpatialActorUnlink_t *request ) {
    cod1SpatialActorUnlink_t input;
    cod1SpatialActorState_t *state;
    if (!request) return COD1_SPATIAL_INVALID;
    input=*request;
    if (input.version!=COD1_SPATIAL_VERSION || input.bytes!=sizeof(input)) return COD1_SPATIAL_INVALID;
    if (!CS_KeyValid(&input.key)) return COD1_SPATIAL_INVALID;
    state=&cod1SpatialActors[input.key.slot];
    /* Idempotent absence never unlinks the possibly replaced shared slot. */
    if (!state->active) return COD1_SPATIAL_OK;
    if (!CS_TableReady()) return COD1_SPATIAL_UNAVAILABLE;
    if (!CS_KeyEqual(&state->key,&input.key) || !CS_StateAssociated((int)input.key.slot,state->entity))
        return COD1_SPATIAL_STALE;
    SV_UnlinkEntity(state->entity);
    return COD1_SPATIAL_OK;
}

int SV_Cod1SpatialActorContents(const cod1SpatialActorContents_t *request) {
    cod1SpatialActorContents_t input;
    cod1SpatialActorState_t *state;
    if (!request) return COD1_SPATIAL_INVALID;
    input=*request;
    if (input.version!=COD1_SPATIAL_VERSION || input.bytes!=sizeof(input) ||
        !CS_KeyValid(&input.key)) return COD1_SPATIAL_INVALID;
    if (!CS_TableReady()) return COD1_SPATIAL_UNAVAILABLE;
    if (input.key.slot>=(uint32_t)sv.num_entities) return COD1_SPATIAL_STALE;
    state=&cod1SpatialActors[input.key.slot];
    if (!CS_KeyEqual(&state->key,&input.key) ||
        !CS_StateAssociated((int)input.key.slot,SV_GentityNum((int)input.key.slot)) ||
        state->contents!=input.expectedContents) return COD1_SPATIAL_STALE;
    /* CS_Contents is the query consumer. GAME r.contents stays untouched. */
    if (state->contents!=input.replacementContents) SV_Cod1LocationInvalidate();
    state->contents=input.replacementContents;
    return COD1_SPATIAL_OK;
}

int SV_Cod1SpatialSceneReset( const cod1SpatialSceneReset_t *request ) {
    cod1SpatialSceneReset_t input;
    int i;
    if (!request) return COD1_SPATIAL_INVALID;
    input=*request;
    if (input.version!=COD1_SPATIAL_VERSION || input.bytes!=sizeof(input) || !input.epoch)
        return COD1_SPATIAL_INVALID;
    if (!cod1SpatialEpoch) return COD1_SPATIAL_OK;
    if (cod1SpatialEpoch!=input.epoch) return COD1_SPATIAL_STALE;
    if (!CS_TableReady()) return COD1_SPATIAL_UNAVAILABLE;
    for (i=0;i<MAX_GENTITIES;++i) if (cod1SpatialActors[i].active) {
        if (i>=sv.num_entities || !CS_StateAssociated(i,SV_GentityNum(i))) return COD1_SPATIAL_STALE;
    }
    for (i=0;i<MAX_GENTITIES;++i) if (cod1SpatialActors[i].active)
        SV_UnlinkEntity(cod1SpatialActors[i].entity);
    SV_Cod1SpatialClearScene();
    return COD1_SPATIAL_OK;
}
