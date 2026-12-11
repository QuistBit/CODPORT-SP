/* Production sector collector, target dispatch, paired pose transport,
 * resource lifetime checks, ordered geometry and typed hit publication.
 * The fixture controls the CM world, old primitive result and GAME framing. */
#include "server.h"
#include "sv_cod1_location_trace.h"
#include "sv_cod1_dobj_frame_work.h"
#include <assert.h>

server_t sv;
vec3_t vec3_origin;
vm_t *gvm;
#include "location_owner.inc"
#include "location_sector.inc"
#include "location_area.inc"
#include "sv_cod1_dobj_pool.h"

static int CD_ModelPath(const char *p) { return !strcmp(p,"xmodel/fixture"); }
static int cod1DObjBuildBusy;
static uint64_t cod1DObjMutation;
#include "location_resources.inc"
#include "location_model.inc"
#include "location_filter.inc"
#include "sv_cod1_dobj_pose.inc"
#include "sv_cod1_location_trace.inc"
static int CS_TargetTrace(trace_t*,int,const sharedEntity_t*,const float*,const float*,const float*,const float*,uint32_t,int,uint32_t,int);
#include "location_query.inc"
#include "location_angles.inc"
#include "location_vector.inc"
#include "location_axis.inc"

enum { ACTOR=MAX_CLIENTS+1, PRIMITIVE=MAX_CLIENTS+2, OWNER=MAX_CLIENTS+3 };
enum { VISIT_NORMAL,VISIT_VETO,VISIT_LINK_MUTATION,VISIT_RESOURCE,VISIT_RELATE,VISIT_FRAME };

static svCod1DObjFrameWork_t frame;
static sharedEntity_t entities[MAX_CLIENTS+8];
static cod1DObjInstance_t object;
static c1mrResource_t model;
static uint32_t mask;
static float matrix[2][16];
static unsigned callbacks,primitiveCalls;
static trace_t worldHit,primitiveHit;
static int visitMode;
static unsigned char priorities[20];
static svC1ModelCollision_t *mesh;

static int near(float a,float b) { return fabsf(a-b)<0.000002f; }
static void bounds(c1mBounds_t *b,float n) {
    unsigned i;
    for (i=0;i<3;++i) { b->mins[i]=-n; b->maxs[i]=n; }
}

svCod1DObjFrameWork_t SV_Cod1DObjFrameWorkCurrent(void) { return frame; }
sharedEntity_t *SV_GentityNum(int num) { return &entities[num]; }
sharedEntity_t *SV_GEntityForSvEntity(svEntity_t *ent) { return &entities[ent-sv.svEntities]; }
void QDECL Com_Printf(const char *fmt,...) { (void)fmt; }
qboolean CM_HasV59(void) { return qtrue; }
void *Z_Malloc(int length) { return calloc(1,(size_t)length); }
void Z_Free(void *p) { free(p); }

qboolean CM_Cod1NativeWorldTrace(trace_t *out,const vec3_t start,const vec3_t end,
    const vec3_t mins,const vec3_t maxs,int contents,int capsule) {
    (void)start; (void)end; (void)mins; (void)maxs;
    assert((uint32_t)contents==mask && !capsule);
    *out=worldHit;
    return qtrue;
}

static int CS_TargetTrace(trace_t *out,int slot,const sharedEntity_t *ent,
    const float *start,const float *end,const float *mins,const float *maxs,
    uint32_t contentsMask,int capsule,uint32_t contents,int locational) {
    (void)ent; (void)start; (void)end; (void)mins; (void)maxs; (void)contents; (void)locational;
    assert(contentsMask==mask && !capsule);
    ++primitiveCalls;
    if (slot==ACTOR)
        return COD1_SPATIAL_UNAVAILABLE;
    *out=primitiveHit;
    return COD1_SPATIAL_OK;
}

int QDECL VM_Call(vm_t *vm,int command,...) {
    va_list args;
    uint64_t low,high;
    cod1DObjPoseRequest_t *request,copy;
    int accepted;
    assert(vm==gvm && command==GAME_COD1_DOBJ_PHYSICAL_POSE);
    ++callbacks;
    va_start(args,command);
    low=(uint32_t)va_arg(args,int); high=(uint32_t)va_arg(args,int);
    va_end(args);
    request=(void *)(uintptr_t)(low | (high<<32));
    copy=*request;
    assert(copy.frame==frame.generation && copy.key.slot==ACTOR && copy.topology==object.serial);
    assert(SV_Cod1DObjPoseBridge(request,&copy,NULL)==1);
    accepted=SV_Cod1DObjPoseBridge(request,&copy,matrix);
    if (visitMode==VISIT_LINK_MUTATION)
        SV_Cod1LocationInvalidate();
    if (visitMode==VISIT_RESOURCE)
        ++cod1DObjResources[0].identity;
    if (visitMode==VISIT_RELATE)
        ++entities[ACTOR].r.linkcount;
    if (visitMode==VISIT_FRAME)
        ++frame.generation;
    return visitMode==VISIT_VETO ? 0 : accepted;
}

static void init(unsigned flags) {
    unsigned i,j;
    c1dtTopology_t *topology=&object.topology;
    cod1SpatialActorState_t *state=&cod1SpatialActors[ACTOR];
    svEntity_t *entry=&sv.svEntities[ACTOR];
    static const float planeX[3][4]={{-1,0,0,-3},{0,1,0,0},{0,0,1,0}};
    size_t bytes=sizeof(*mesh)+2*sizeof(*mesh->groups)+2*sizeof(*mesh->primitives)+2*sizeof(*mesh->spheres);
    free(mesh);
    mesh=calloc(1,bytes);
    assert(mesh);
    memset(&object,0,sizeof(object));
    memset(&model,0,sizeof(model));
    memset(entities,0,sizeof(entities));
    memset(state,0,sizeof(*state));
    memset(entry,0,sizeof(*entry));
    memset(matrix,0,sizeof(matrix));
    memset(priorities,0,sizeof(priorities));
    worldHit=(trace_t){0};
    primitiveHit=(trace_t){0};
    primitiveHit.fraction=worldHit.fraction=1;
    worldHit.entityNum=ENTITYNUM_NONE;
    callbacks=primitiveCalls=0;
    visitMode=VISIT_NORMAL;
    mask=0x0280e091;
    frame=(svCod1DObjFrameWork_t){0};
    frame.generation=17; frame.serverId=21; frame.gameTime=1050;
    svCod1LocationVisitFrame=0;
    cod1DObjMutation=0;
    sv.gentities=entities; sv.gentitySize=sizeof(entities[0]); sv.num_entities=MAX_CLIENTS+8;
    sv_numworldSectors=1;
    sv_worldSectors[0].axis=-1;
    sv_worldSectors[0].entities=entry;
    object.key=(cod1SpatialActorKey_t){5,7,ACTOR,3};
    object.entity=&entities[ACTOR]; object.serial=11;
    object.entity->s.number=ACTOR; object.entity->r.linked=qtrue; object.entity->r.svFlags=SVF_NOCLIENT;
    object.entity->r.ownerNum=ENTITYNUM_NONE;
    object.resources[0]=(cod1DObjResourceRef_t){0,13};
    cod1DObjResources[0].references=1; cod1DObjResources[0].identity=13;
    cod1DObjResources[0].resource=&model; cod1DObjResources[0].collision=mesh;
    strcpy(cod1DObjResources[0].path,"xmodel/fixture");
    cod1DObjInstances[ACTOR]=&object;
    cod1SpatialEpoch=5;
    state->hasDObj=state->active=1;
    state->key=object.key; state->entity=object.entity; state->topologySerial=object.serial;
    state->contents=0x4001; state->flags=flags;
    for (i=0;i<3;++i) { state->areaMins[i]=-1024; state->areaMaxs[i]=1024; }
    bounds(&model.model.serializedBounds,16);
    model.skeleton.boneCount=2; model.skeleton.hasClassification=1;
    topology->boneCount=2; topology->modelCount=1;
    topology->models[0].resource=&model; topology->models[0].boneCount=2;
    mesh->references=1; mesh->boneCount=2; mesh->groupCount=2; mesh->primitiveCount=2;
    mesh->boxesValid=mesh->surfacesValid=1;
    mesh->primitives=(void *)(mesh->groups+2);
    mesh->spheres=(void *)(mesh->primitives+2);
    mesh->contents=1;
    priorities[2]=2;
    for (i=0;i<2;++i) {
        topology->bones[i].localBone=i;
        topology->bones[i].parentBone=topology->bones[i].duplicateBone=-1;
        model.skeleton.metadata[i].classification=2;
        bounds(&model.skeleton.metadata[i].bounds,1);
        assert(C1DL_BoneSphere(&model.skeleton.metadata[i].bounds,mesh->spheres+i));
        for (j=0;j<4;++j) matrix[i][5*j]=1;
        mesh->groups[i].bone=i;
        mesh->groups[i].contents=1;
        mesh->groups[i].surfaceFlags=10+i;
        mesh->groups[i].firstPrimitive=i;
        mesh->groups[i].primitiveCount=1;
        bounds(&mesh->groups[i].bounds,4);
        memcpy(mesh->primitives[i].row,planeX,sizeof(planeX));
    }
    SV_Cod1SetDObjPoseSupport(1);
}

static int trace(float sx,float sy,float sz,float ex,float ey,float ez,
    int pass,svCod1LocationTrace_t *out) {
    const cod1SpatialTraceQuery_t input={COD1_SPATIAL_VERSION,sizeof(input),
        {sx,sy,sz},{ex,ey,ez},{0},{0},{pass,ENTITYNUM_NONE},mask};
    return SV_Cod1SpatialLocationTrace(&input,priorities,sizeof(priorities),out);
}

static void matches(const svCod1LocationTrace_t *out,int kind,unsigned bone,float fraction,
    unsigned surface,float nx,float ny,float nz,float x,float y,float z) {
    assert(out->trace.entityNum==ACTOR && out->part.kind==(unsigned)kind && out->part.bone==bone);
    assert(out->part.topology==11 && CS_KeyEqual(&out->part.actor,&object.key) && out->part.model==0);
    assert(near(out->trace.fraction,fraction) && out->trace.surfaceFlags==(int)surface);
    assert(near(out->trace.plane.normal[0],nx) && near(out->trace.plane.normal[1],ny) && near(out->trace.plane.normal[2],nz));
    assert(near(out->trace.endpos[0],x) && near(out->trace.endpos[1],y) && near(out->trace.endpos[2],z));
}

static int fullCases(void) {
    svCod1LocationTrace_t out, untouched;
    int mode;
    init(8); matrix[0][12]=3; matrix[1][12]=8;
    entities[ACTOR].r.currentOrigin[0]=cod1SpatialActors[ACTOR].origin[0]=10;
    entities[ACTOR].r.currentOrigin[1]=cod1SpatialActors[ACTOR].origin[1]=1;
    assert(trace(10,1,0,20,1,0,ENTITYNUM_NONE,&out)==1 && callbacks==1);
    matches(&out,SV_COD1_LOCATION_BOX,0,.2f,0,-1,0,0,12,1,0);
    assert(out.trace.contents==0x4001 && out.part.hitGroup==2);
    init(8); matrix[0][12]=3; matrix[1][12]=8; worldHit.fraction=.2f;
    worldHit.entityNum=ENTITYNUM_WORLD; worldHit.allsolid=0; worldHit.startsolid=1;
    assert(trace(0,0,0,10,0,0,ENTITYNUM_NONE,&out)==1 && callbacks==1);
    assert(out.trace.fraction==.2f && out.trace.entityNum==ENTITYNUM_WORLD && !out.part.kind && out.trace.startsolid);
    init(8); matrix[0][12]=3; matrix[1][12]=8; worldHit.fraction=.1f;
    assert(trace(0,0,0,10,0,0,ENTITYNUM_NONE,&out)==1 && callbacks==1);
    assert(out.trace.fraction==.1f && out.part.kind==SV_COD1_LOCATION_NONE);
    init(8);
    assert(trace(0,0,0,.5f,0,0,ENTITYNUM_NONE,&out)==1 && callbacks==1);
    matches(&out,SV_COD1_LOCATION_BOX,0,0,0,0,0,0,0,0,0);
    assert(out.trace.startsolid && !out.trace.allsolid);
    init(8);
    assert(trace(0,0,0,10,0,0,ENTITYNUM_NONE,&out)==1 && callbacks==1);
    assert(!out.part.kind && out.trace.fraction==1 && out.trace.startsolid);
    init(8);
    entities[ACTOR].r.currentOrigin[1]=cod1SpatialActors[ACTOR].origin[1]=200;
    assert(trace(0,0,0,10,0,0,ENTITYNUM_NONE,&out)==1 && !callbacks && !out.part.kind);
    init(8); cod1SpatialActors[ACTOR].contents=0x4000; mask=0x00802091;
    assert(trace(0,0,0,10,0,0,ENTITYNUM_NONE,&out)==1 && !callbacks && !out.part.kind);
    init(8); entities[ACTOR].r.ownerNum=OWNER; entities[OWNER].s.number=OWNER;
    assert(trace(0,0,0,10,0,0,OWNER,&out)==1 && !callbacks && !out.part.kind);
    init(8); matrix[0][12]=3; matrix[1][12]=8;
    entities[ACTOR].r.currentAngles[1]=cod1SpatialActors[ACTOR].angles[1]=90;
    assert(trace(0,0,0,0,10,0,ENTITYNUM_NONE,&out)==1 && callbacks==1);
    matches(&out,SV_COD1_LOCATION_BOX,0,.2f,0,0,-1,0,0,2,0);
    init(0x18);
    assert(trace(0,.2f,.2f,10,.2f,.2f,ENTITYNUM_NONE,&out)==1 && callbacks==1);
    matches(&out,SV_COD1_LOCATION_SURFACE,0,.2875f,10,-1,0,0,2.875f,.2f,.2f);
    assert(!out.part.hitGroup && !out.trace.startsolid && !out.trace.allsolid);
    init(0x10); mesh->groups[0].contents=0x80; mesh->contents|=0x80; mask=1;
    assert(trace(2.99f,.2f,.2f,10,.2f,.2f,ENTITYNUM_NONE,&out)==1 && callbacks==1);
    matches(&out,SV_COD1_LOCATION_SURFACE,1,-.01640513725578785f,11,-1,0,0,2.875f,.2f,.2f);
    init(0x10); mesh->contents=0x80; mask=1;
    assert(trace(0,0,0,10,0,0,ENTITYNUM_NONE,&out)==1 && !callbacks && !out.part.kind);
    init(0x10); mesh->groups[0].contents=0; matrix[1][0]=matrix[1][5]=0; matrix[1][1]=1; matrix[1][4]=-1;
    matrix[1][12]=1; matrix[1][13]=2;
    assert(trace(.8f,2,.2f,.8f,12,.2f,ENTITYNUM_NONE,&out)==1 && callbacks==1);
    matches(&out,SV_COD1_LOCATION_SURFACE,1,.2875f,11,0,-1,0,.8f,4.875f,.2f);
    init(0x10);
    assert(trace(10,.2f,.2f,0,.2f,.2f,ENTITYNUM_NONE,&out)==1 && callbacks==1 && !out.part.kind);
    init(0x10);
    assert(trace(0,.8f,.8f,10,.8f,.8f,ENTITYNUM_NONE,&out)==1 && callbacks==1 && !out.part.kind);
    init(0x10); worldHit.fraction=.125f;
    assert(trace(-32,.2f,.2f,8,.2f,.2f,ENTITYNUM_NONE,&out)==1 && !callbacks && !out.part.kind);
    init(8); matrix[0][12]=3; matrix[1][12]=8;
    entities[PRIMITIVE].s.number=PRIMITIVE; entities[PRIMITIVE].r.contents=1; entities[PRIMITIVE].r.ownerNum=ENTITYNUM_NONE;
    sv.svEntities[ACTOR].nextEntityInWorldSector=&sv.svEntities[PRIMITIVE];
    primitiveHit.fraction=.1f; primitiveHit.contents=1;
    assert(trace(0,0,0,10,0,0,ENTITYNUM_NONE,&out)==1 && callbacks==1 && primitiveCalls==1);
    assert(out.trace.entityNum==PRIMITIVE && !out.part.kind && out.trace.fraction==.1f);
    memset(&untouched,0xa5,sizeof(untouched));
    for (mode=VISIT_VETO;mode<=VISIT_FRAME;++mode) {
        const int expected=mode==VISIT_LINK_MUTATION || mode==VISIT_RELATE ?
            COD1_SPATIAL_STALE : COD1_SPATIAL_UNAVAILABLE;
        init(0x10);
        visitMode=mode;
        memcpy(&out,&untouched,sizeof(out));
        assert(trace(0,.2f,.2f,10,.2f,.2f,ENTITYNUM_NONE,&out)==expected && callbacks==1);
        assert(!memcmp(&out,&untouched,sizeof(out)));
    }
    init(8); frame.generation=0; memcpy(&out,&untouched,sizeof(out));
    assert(trace(0,0,0,10,0,0,ENTITYNUM_NONE,&out)==COD1_SPATIAL_UNAVAILABLE && !callbacks);
    assert(!memcmp(&out,&untouched,sizeof(out)));
    init(0x10); matrix[0][0]=NAN; memcpy(&out,&untouched,sizeof(out));
    assert(trace(0,.2f,.2f,10,.2f,.2f,ENTITYNUM_NONE,&out)==COD1_SPATIAL_UNAVAILABLE && callbacks==1);
    assert(!memcmp(&out,&untouched,sizeof(out)));
    return 24;
}

#include "resource_location_cases.inc"

int main(int argc,char **argv) {
    if (argc==3 && !strcmp(argv[1],"--resource")) {
        resourceCases(argv[2]);
        return 0;
    }
    if (argc>1) {
        float query[7],low[3]={-1,-1,-1},high[3]={1,1,1};
        int i;
        assert(argc==8);
        for (i=0;i<7;++i) query[i]=strtof(argv[i+1],NULL);
        printf("%d\n",CD_LocationAdmitted(query,query+3,low,high,query[6]));
    } else {
        const int n=fullCases();
        SV_C1CollisionRelease(mesh);
        printf("PASS physical locational sectors, hits, and refusal: %d cases\n",n);
    }
    return 0;
}
