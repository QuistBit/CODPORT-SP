#include <assert.h>
#include <stdio.h>
#include <limits.h>
#include <float.h>
#include "q_shared.h"
#include "bg_public.h"
#include "g_public.h"
#include "cod1_spatial.h"
#include "bg_cod1_character_contact.h"
#include "cod1_point_capsule.h"
#include "bg_cod1_packed_contact.h"
typedef struct svEntity_s {struct svEntity_s *nextEntityInWorldSector;} svEntity_t;
#include "types.inc"
static sharedEntity_t entities[32];
static struct {sharedEntity_t *gentities;int gentitySize,num_entities;svEntity_t svEntities[32];}sv;
static worldSector_t sv_worldSectors[1];
static int sv_numworldSectors=1;
static cod1SpatialActorState_t cod1SpatialActors[32];
static uint64_t cod1SpatialEpoch=1;
typedef struct {cod1SpatialActorKey_t key;uint64_t serial;}cod1DObjInstance_t;
static cod1DObjInstance_t *cod1DObjInstances[32];
#define CD_Associated(o) (abort(),0)
#define CD_QueryResourcesValid(o) (abort(),0)
typedef struct {int unused;} cod1LocationPart_t;
#define CS_LocationTarget(...) (abort(),0)
static sharedEntity_t *SV_GentityNum(int slot){assert(slot>=0 && slot<32);return &entities[slot];}
static sharedEntity_t *SV_GEntityForSvEntity(svEntity_t *e){return SV_GentityNum((int)(e-sv.svEntities));}
int VectorCompare(const vec3_t a,const vec3_t b){return a[0]==b[0]&&a[1]==b[1]&&a[2]==b[2];}
void QDECL Com_Printf(const char *fmt,...){(void)fmt;}
vec3_t vec3_origin;
static trace_t answers[32],world;
static int indexNow,mask,skip,selected[32],n,slots[32],length,active,rawContents[32],flags[32],kind[32];
static int CM_HasV59(void){return 1;}
static int CM_NumInlineModels(void){return 2;}
static int CM_InlineModel(int m){return m;}
static int CM_TempBoxModelContents(const float *lo,const float *hi,int capsule,int contents){
    assert(lo[0]==-15 && hi[2]==72 && capsule==flags[active] && contents==rawContents[active]);
    return 511-capsule;
}
static void CM_Cod1NativeTransformedBoxTrace(trace_t *hit,const float *start,const float *end,const float *lo,const float *hi,
    int model,int query,const float *origin,const float *angles,int capsule){
    assert(query==mask && capsule && model==511-flags[active]);
    selected[n++]=active;*hit=answers[active];
}
static int CM_Cod1NativeWorldTrace(trace_t *hit,const float *a,const float *b,const float *lo,const float *hi,int m,int capsule){
    assert(m==mask && capsule);*hit=world;return 1;
}
#define CM_TempBoxModelContents(lo,hi,cap,contents) (active=slot,CM_TempBoxModelContents(lo,hi,cap,contents))
#include "raw.inc"
#undef CM_TempBoxModelContents
static int SV_AreaEntities(const float *lo,const float *hi,int *list,int cap){
    assert(length<=cap);memcpy(list,slots,length*sizeof(int));return length;
}
static void CM_BoxTrace(trace_t *hit,const float *a,const float *b,const float *lo,const float *hi,int model,int m,int cap){
    assert(!model && cap && m==mask);*hit=world;
}
static int CM_TempBoxModel(const float *lo,const float *hi,int capsule){
    active=(int)((const char*)lo-(const char*)entities)/sizeof(sharedEntity_t);
    assert(active>=0 && active<32 && lo==entities[active].r.mins && capsule==flags[active]);
    return 511-capsule;
}
#define CM_TransformedBoxTrace CM_Cod1NativeTransformedBoxTrace
#include "legacy.inc"
typedef struct {entityState_t currentState;vec3_t lerpOrigin;}centity_t;
static centity_t cent[32],*cg_solidEntities[32];
static struct {int physicsTime;}cg;
static int cg_numSolidEntities;
static int resolve(const entityState_t *e){return kind[e->number];}
static void trap_CM_TransformedCapsuleTrace(trace_t *hit,const float *a,const float *b,const float *lo,const float *hi,
    int model,int m,const float *o,const float *r){
    CM_Cod1NativeTransformedBoxTrace(hit,a,b,lo,hi,model,m,o,r,1);
}
#define trap_CM_TempBoxModel(lo,hi) (active=ent->number,511)
#define trap_CM_TempCapsuleModel(lo,hi) (active=ent->number,510)
#define trap_CM_InlineModel(x) (abort(),0)
#define trap_CM_TransformedBoxTrace(...) abort()
#define BG_EvaluateTrajectory(...) abort()
#include "clip.inc"
static cod1SpatialTraceQuery_t input;
static int convert(int v){return v==2047?ENTITYNUM_NONE:v;}
static void beginCase(int id,int query,int pass,int owner,float fraction){
    n=length=cg_numSolidEntities=0;indexNow=id;mask=query;skip=convert(pass);
    memset(&sv,0,sizeof(sv));memset(entities,0,sizeof(entities));memset(cod1SpatialActors,0,sizeof(cod1SpatialActors));
    memset(cent,0,sizeof(cent));memset(&world,0,sizeof(world));memset(&input,0,sizeof(input));
    sv.num_entities=32;sv.gentitySize=sizeof(sharedEntity_t);sv.gentities=entities;
    sv_worldSectors->axis=-1;sv_worldSectors->entities=NULL;
    if(skip!=ENTITYNUM_NONE){entities[skip].s.number=skip;entities[skip].r.ownerNum=convert(owner);}
    world.fraction=fraction;world.entityNum=fraction<1?ENTITYNUM_WORLD:ENTITYNUM_NONE;
    input.bytes=sizeof(input);input.version=COD1_SPATIAL_VERSION;
    input.passEntity[0]=skip;input.passEntity[1]=ENTITYNUM_NONE;input.contentsMask=mask;
    VectorSet(input.start,11,22,33);VectorSet(input.end,11,22,43);
    VectorSet(input.mins,-15,-15,0);VectorSet(input.maxs,15,15,50);
}
static void target(int slot,int type,int contents,int parent,int cap,float f,int all,int start){
    sharedEntity_t *e=&entities[slot];
    kind[slot]=type;rawContents[slot]=contents;flags[slot]=cap;
    e->s.number=slot;e->s.solid=15|(104<<16);e->s.eFlags=cap?EF_CAPSULE:0;
    e->r.linked=qtrue;e->r.ownerNum=convert(parent);e->r.contents=contents;e->r.svFlags=cap?SVF_CAPSULE:0;
    VectorSet(e->r.mins,-15,-15,0);VectorSet(e->r.maxs,15,15,72);
    VectorSet(e->r.currentOrigin,11,22,33);VectorSet(e->r.absmin,-4,7,33);VectorSet(e->r.absmax,26,37,105);
    if(type==11 && contents==COD1_SPATIAL_ACTOR_CONTENTS){
        cod1SpatialActorState_t *state=&cod1SpatialActors[slot];
        e->r.contents=CONTENTS_BODY;e->r.svFlags|=SVF_NOCLIENT;
        state->active=1;state->key.epoch=1;state->entity=e;state->contents=contents;
        state->flags=cap?COD1_SPATIAL_NATIVE_CAPSULE_FLAG:0;
        VectorCopy(e->r.mins,state->mins);VectorCopy(e->r.maxs,state->maxs);
        VectorCopy(e->r.absmin,state->areaMins);VectorCopy(e->r.absmax,state->areaMaxs);
        VectorCopy(e->r.currentOrigin,state->origin);
    }
    if(!length)sv_worldSectors->entities=sv.svEntities+slot;
    else sv.svEntities[slots[length-1]].nextEntityInWorldSector=sv.svEntities+slot;
    slots[length++]=slot;
    cent[slot].currentState=e->s;VectorCopy(e->r.currentOrigin,cent[slot].lerpOrigin);
    cg_solidEntities[cg_numSolidEntities++]=cent+slot;
    answers[slot].fraction=f;answers[slot].allsolid=all;answers[slot].startsolid=start;
}
static void record(const char *lane,const trace_t *x){
    printf("%d %s %.9g %d %d %d",indexNow,lane,x->fraction,
       x->entityNum==ENTITYNUM_NONE?2047:x->entityNum==ENTITYNUM_WORLD?2046:x->entityNum,x->allsolid,x->startsolid);
    for(int k=0;k<n;k++)printf(" %d",selected[k]);
    printf("\n");n=0;
}
static void runCase(void){
    trace_t hit;
    assert(SV_Cod1SpatialCapsuleTrace(&input,&hit)==COD1_SPATIAL_OK);
    record("raw",&hit);
    SV_Trace(&hit,input.start,input.mins,input.maxs,input.end,skip,mask,1);
    record("legacy",&hit);
    hit=world;
    CG_ClipMoveToEntities(input.start,input.mins,input.maxs,input.end,skip,mask,1,&hit);
    record("client",&hit);
    hit=world;
    assert(CG_ClipProfile(input.start,input.mins,input.maxs,input.end,skip,mask,1,&hit,resolve));
    record("typed",&hit);
}
int main(void){
    #include "rows.inc"
    beginCase(-1,0x281c011,7,2047,1);
    target(8,11,0x4000,2047,1,.5,0,0);
    trace_t out={0};out.fraction=.75f;
    ++cod1SpatialEpoch;
    assert(SV_Cod1SpatialCapsuleTrace(&input,&out)==COD1_SPATIAL_STALE && out.fraction==.75f);
    --cod1SpatialEpoch;
    entities[8].r.currentOrigin[1]++;
    assert(SV_Cod1SpatialCapsuleTrace(&input,&out)==COD1_SPATIAL_STALE && out.fraction==.75f);
    entities[8].r.currentOrigin[1]--;
    entities[8].r.bmodel=qtrue;cod1SpatialActors[8].active=0;
    entities[8].r.contents=1;entities[8].s.modelindex=1;entities[8].r.currentAngles[0]=20;
    assert(SV_Cod1SpatialCapsuleTrace(&input,&out)==COD1_SPATIAL_UNAVAILABLE && out.fraction==.75f);
    kind[8]=-1;
    assert(!CG_ClipProfile(input.start,input.mins,input.maxs,input.end,skip,mask,1,&out,resolve) && !n);
    kind[8]=11;
    target(9,256,1,2047,0,.25,0,0);
    trace_t prior=out;
    assert(!CG_ClipProfile(input.start,input.mins,input.maxs,input.end,skip,mask,1,&out,resolve));
    assert(n==1 && selected[0]==8 && !memcmp(&out,&prior,sizeof(out)));
    assert(BG_Cod1PackedContact(&cent[8].currentState,mask,NULL)==-1);
    printf("PASS\n");
    return 0;
}
