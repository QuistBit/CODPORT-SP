/* Actual precache and DObj resource functions. The caller-side map, FS,
 * model configstring and DObj transaction predicate are controlled. */
#include "server.h"
#include "sv_cod1_shared_api.h"
#include "sv_cod1_precache.inc"

static int CS_TableReady(void) { return 1; }
#include "sv_cod1_dobj_pool.h"

static uint64_t cod1DObjResourceIdentity, probeMutation;
static sharedEntity_t actor;
static cod1SpatialActorKey_t actorKey;
static int CD_TransactionValid(const cod1SpatialActorKey_t *key,
    sharedEntity_t *entity, uint64_t value) {
    return key==&actorKey && entity==&actor && value==probeMutation;
}
#include "dobj_resource_production.inc"
#include "registered_resource_production.inc"

server_t sv;
static const char *path, *part;
static const unsigned char *modelData, *partsData;
static int modelSize, partsSize, allocs, frees, live, fsEvents, fsLive;
static int eventToCancel, cancelDObj, failAt, allocationsAttempted;

static void check(int ok, const char *expression, int line) {
    if (!ok) {
        fprintf(stderr,"%s:%d: %s\n", path ? path : "arguments",line,expression);
        exit(1);
    }
}
#define REQUIRE(expr) check((expr)!=0,#expr,__LINE__)

static void fsEvent(void) {
    if (++fsEvents != eventToCancel)
        return;
    if (cancelDObj)
        ++probeMutation;
    else
        SV_Cod1PrecacheClearScene();
}

int FS_ReadFile(const char *requestedPath, void **out) {
    int length;
    const unsigned char *data;
    if (!strcmp(requestedPath,path)) {
        length = modelSize;
        data = modelData;
    } else {
        REQUIRE(!strcmp(requestedPath,part));
        length = partsSize;
        data = partsData;
    }
    REQUIRE(length > 0);
    *out = malloc((size_t)length);
    REQUIRE(*out);
    memcpy(*out,data,(size_t)length);
    ++fsLive;
    fsEvent();
    return length;
}

void FS_FreeFile(void *p) {
    REQUIRE(p && fsLive > 0);
    free(p);
    --fsLive;
    fsEvent();
}

void *Z_Malloc(int bytes) {
    void *p;
    REQUIRE(bytes > 0);
    if (++allocationsAttempted == failAt)
        return NULL;
    p = calloc(1,(size_t)bytes);
    REQUIRE(p);
    ++allocs;
    ++live;
    return p;
}

void Z_Free(void *p) {
    REQUIRE(p && live > 0);
    free(p);
    ++frees;
    --live;
}

qboolean CM_HasV59(void) { return qtrue; }
int Q_stricmp(const char *a, const char *b) { return _stricmp(a,b); }
int Q_stricmpn(const char *a, const char *b, int n) { return _strnicmp(a,b,n); }

void SV_GetConfigstring(int index, char *out, int bytes) {
    REQUIRE(index == CS_MODELS+7 && strlen(path) < (size_t)bytes);
    strcpy(out,path);
}

static unsigned int bits(float f) {
    unsigned int u;
    memcpy(&u,&f,sizeof(u));
    return u;
}

static void output(const svC1ModelCollision_t *p) {
    unsigned int i, j;
    printf("MODEL %u %u %u %08x %d %d %d\n",p->groupCount,p->primitiveCount,
        p->boneCount,p->contents,p->bytes,p->boxesValid,p->surfacesValid);
    for (i=0;i<p->groupCount;++i) {
        const svC1CollisionGroup_t *g=&p->groups[i];
        printf("GROUP %u %u %u %08x %08x",g->firstPrimitive,g->primitiveCount,
            g->bone,g->contents,g->surfaceFlags);
        for (j=0;j<3;++j) printf(" %08x",bits(g->bounds.mins[j]));
        for (j=0;j<3;++j) printf(" %08x",bits(g->bounds.maxs[j]));
        puts("");
    }
    for (i=0;i<p->primitiveCount;++i) {
        const svC1CollisionPrimitive_t *t=&p->primitives[i];
        unsigned int words[12];
        memcpy(words,t,sizeof(words));
        printf("PRIMITIVE");
        for (j=0;j<12;++j) printf(" %08x",words[j]);
        puts("");
    }
    for (i=0;i<p->boneCount;++i) {
        const c1dlBoneSphere_t *b=&p->spheres[i];
        printf("SPHERE %08x %08x %08x %08x\n",bits(b->center[0]),bits(b->center[1]),
            bits(b->center[2]),bits(b->radiusSquared));
    }
}

static void requireEmpty(void) {
    REQUIRE(!live && !fsLive && allocs==frees);
}

static void malformedGeometry(const c1mrResource_t *resource, size_t start) {
    c1mrResource_t changed=*resource;
    svC1ModelCollision_t *p;
    unsigned int nan=0x7FC00001u;
    unsigned char *source;

    changed.model.collisionGroupCount=UINT_MAX;
    REQUIRE(!SV_C1CollisionCreate(modelData,(size_t)modelSize,start,&changed));
    changed=*resource;
    memcpy(&changed.skeleton.metadata[0].bounds.maxs[0],&nan,sizeof(nan));
    p=SV_C1CollisionCreate(modelData,(size_t)modelSize,start,&changed);
    REQUIRE(p && !p->boxesValid && p->surfacesValid);
    SV_C1CollisionRelease(p);
    if (!resource->model.collisionPrimitiveCount)
        return;
    source=malloc((size_t)modelSize);
    REQUIRE(source);
    memcpy(source,modelData,(size_t)modelSize);
    memset(source+start,0xff,4);
    REQUIRE(!SV_C1CollisionCreate(source,(size_t)modelSize,start,resource));
    memcpy(source+start,modelData+start,4);
    memcpy(source+start+4,&nan,sizeof(nan));
    p=SV_C1CollisionCreate(source,(size_t)modelSize,start,resource);
    REQUIRE(p && p->boxesValid && !p->surfacesValid);
    SV_C1CollisionRelease(p);
    free(source);
}

static void exercise(void) {
    cod1ModelPrecache_t precache={0};
    cod1ModelResourceReference_t input={0}, reference, other;
    cod1DObjResourceRef_t a,b;
    const c1mrResource_t *resource;
    c1mrResource_t previous;
    svC1ModelCollision_t *storage, *standalone, *unchanged = NULL;
    int slot, event;
    size_t collisions;
    c1mrModelHeader_t header;

    REQUIRE(C1MR_ReadModel(modelData,(size_t)modelSize,&header,&collisions));
    REQUIRE(!C1MR_ReadModel(modelData,(size_t)modelSize-1,&header,&collisions));
    REQUIRE(C1MR_DecodeResource(path,modelData,(size_t)modelSize,part+12,partsData,
        (size_t)partsSize,&previous));
    malformedGeometry(&previous,collisions);
    requireEmpty();
    strcpy(precache.name,path);
    precache.version=COD1_PRECACHE_VERSION;
    precache.bytes=sizeof(precache);
    input.version=COD1_MODEL_RESOURCE_REFERENCE_VERSION;
    input.bytes=sizeof(input);
    input.operation=COD1_MODEL_RESOURCE_QUERY;
    strcpy(input.name,path);
    sv.state=SS_LOADING;
    sv.serverId=4;

    /* Final callback can retire the scene after construction. In every
     * boundary case, both unpublished allocations and FS buffers unwind. */
    for (event=1;event<=4;++event) {
        fsEvents=0; eventToCancel=event;
        REQUIRE(SV_Cod1ModelPrecache(&precache)==COD1_PRECACHE_STALE);
        requireEmpty();
    }
    eventToCancel=0;
    failAt=allocationsAttempted+2;
    REQUIRE(SV_Cod1ModelPrecache(&precache)==COD1_PRECACHE_UNAVAILABLE);
    requireEmpty();
    failAt=0;

    fsEvents=0;
    slot=SV_Cod1ModelPrecache(&precache);
    REQUIRE(slot==1 && allocs-frees==2 && fsEvents==4 && !fsLive);
    REQUIRE(SV_Cod1ModelPrecache(&precache)==slot && fsEvents==4);
    storage=cod1PrecacheBank[0].collision;
    REQUIRE(storage && storage->references==1);
    REQUIRE(!memcmp(&previous,cod1PrecacheBank[0].resource,sizeof(previous)));
    REQUIRE(SV_Cod1ModelResourceReference(&input,&reference)==1);
    storage->references=UINT_MAX;
    REQUIRE(SV_Cod1CopyRegisteredModel(&reference,&previous,&unchanged)==COD1_PRECACHE_UNAVAILABLE && !unchanged);
    storage->references=1;
    REQUIRE(SV_Cod1ModelPartName(&reference,0,(void *)storage)==COD1_PRECACHE_INVALID);
    REQUIRE(SV_Cod1ModelBounds(&reference,(void *)storage->spheres)==COD1_PRECACHE_INVALID);
    REQUIRE(CAM_AcquireRegistered(&actorKey,&reference,7,path,path,&actor,probeMutation,&a,&resource)==COD1_DOBJ_OK);
    REQUIRE(!memcmp(&previous,resource,sizeof(previous)) && storage->references==2);
    REQUIRE(cod1DObjResources[a.slot].collision==storage);
    REQUIRE(CAM_AcquireRegistered(&actorKey,&reference,7,path,path,&actor,probeMutation,&b,&resource)==COD1_DOBJ_OK);
    REQUIRE(b.slot==a.slot && b.identity==a.identity && storage->references==2 && fsEvents==4);
    output(storage);
    SV_Cod1PrecacheClearScene();
    REQUIRE(storage->references==1 && live==2);
    /* Reusing the slot in a new scene must not pin the old generation again. */
    REQUIRE(SV_Cod1ModelPrecache(&precache)==slot);
    REQUIRE(SV_Cod1ModelResourceReference(&input,&other)==1 && other.scene!=reference.scene);
    REQUIRE(cod1PrecacheBank[0].collision!=storage);
    REQUIRE(SV_Cod1CopyRegisteredModel(&reference,&previous,&unchanged)==COD1_PRECACHE_STALE && !unchanged);
    REQUIRE(CAM_AcquireRegistered(&actorKey,&reference,7,path,path,&actor,probeMutation,&b,&resource)==COD1_DOBJ_STALE);
    CD_ReleaseResource(&a);
    REQUIRE(storage->references==1);
    CD_ReleaseResource(&b);
    REQUIRE(live==2);
    SV_Cod1PrecacheClearScene();
    requireEmpty();

    /* Direct VFS DObj path has the same geometry and independent ownership. */
    cancelDObj=1;
    for (event=1;event<=4;++event) {
        fsEvents=0; eventToCancel=event;
        REQUIRE(CD_AcquireResource(path,&actorKey,&actor,probeMutation,&a,&resource)==COD1_DOBJ_STALE);
        requireEmpty();
    }
    eventToCancel=0;
    failAt=allocationsAttempted+2;
    REQUIRE(CD_AcquireResource(path,&actorKey,&actor,probeMutation,&a,&resource)==COD1_DOBJ_UNAVAILABLE);
    requireEmpty();
    failAt=0;
    fsEvents=0;
    REQUIRE(CD_AcquireResource(path,&actorKey,&actor,probeMutation,&a,&resource)==COD1_DOBJ_OK);
    standalone=cod1DObjResources[a.slot].collision;
    REQUIRE(standalone && standalone->references==1 && fsEvents==4 && live==2);
    REQUIRE(CD_AcquireResource(path,&actorKey,&actor,probeMutation,&b,&resource)==COD1_DOBJ_OK);
    REQUIRE(b.identity==a.identity && b.slot==a.slot && fsEvents==4);
    output(standalone);
    CD_ReleaseResource(&a);
    REQUIRE(live==2);
    CD_ReleaseResource(&b);
    requireEmpty();
    printf("LIFETIME %d %d\n",allocs,frees);
}

static void *readFile(const char *name,int *length) {
    FILE *f=fopen(name,"rb");
    long size;
    void *buffer;
    REQUIRE(f && !fseek(f,0,SEEK_END));
    size=ftell(f);
    REQUIRE(size>0 && size<=INT_MAX && !fseek(f,0,SEEK_SET));
    buffer=malloc((size_t)size);
    REQUIRE(buffer && fread(buffer,1,(size_t)size,f)==(size_t)size && !fclose(f));
    *length=(int)size;
    return buffer;
}

int main(int argc,char **argv) {
    REQUIRE(argc==5);
    path=argv[1]; part=argv[2];
    modelData=readFile(argv[3],&modelSize);
    partsData=readFile(argv[4],&partsSize);
    exercise();
    free((void *)partsData);
    free((void *)modelData);
    return 0;
}
