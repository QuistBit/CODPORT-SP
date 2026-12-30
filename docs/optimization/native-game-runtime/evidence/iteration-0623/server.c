/* Ordinary SERVER implementation. Only its entity lookup is observed. */
#include <stdio.h>
#include <fcntl.h>
#include <io.h>
#include "owner.inc"
#include "entry.inc"
static int visited[16],count;
static sharedEntity_t *SightVisit(svEntity_t *entry) {
    if (count < 16) visited[count++] = (int)(entry - sv.svEntities);
    return SV_GEntityForSvEntity(entry);
}
#define SV_GEntityForSvEntity SightVisit
#include "sv_cod1_path_world_sight.inc"
#undef SV_GEntityForSvEntity

server_t sv;
vec3_t vec3_origin;
int selectMap(const char *,int);
void releaseMap(void);
static sharedEntity_t entities[540];
typedef struct {
    int previous;
    unsigned mask;
    float start[3],end[3];
    int pass[2], owner[2];
    float split;
    int targets;
} Request;
typedef struct {
    int slot,owner,node,flags,model;
    unsigned contents;
    float origin[3],angle[3],mins[3],maxs[3];
} Target;
static int convert(int n){return n==2047 ? ENTITYNUM_NONE : n;}
static void setup(const Request *r,cod1SpatialTraceQuery_t *q) {
    int i;
    count=0;
    memset(visited,0,sizeof(visited));
    memset(entities,0,sizeof(entities));
    memset(sv_worldSectors,0,sizeof(sv_worldSectors));
    memset(q,0,sizeof(*q));
    sv.gentities=entities;
    sv.gentitySize=sizeof(entities[0]);
    sv.num_entities=540;
    sv_numworldSectors=7;
    for(i=0;i<7;i++){
        worldSector_t *area=sv_worldSectors+i;
        area->axis=i? (i<=2 ? 1 : -1) : 0;
        area->dist=i?0:r->split;
        if(i<=2) {
            area->children[0]=sv_worldSectors+i*2+1;
            area->children[1]=sv_worldSectors+i*2+2;
        }
    }
    for(i=0;i<sv.num_entities;i++){
        entities[i].s.number=i;
        entities[i].r.ownerNum=ENTITYNUM_NONE;
    }
    q->version=COD1_SPATIAL_VERSION;
    q->bytes=sizeof(*q);
    q->contentsMask=r->mask;
    memcpy(q->start,r->start,12);
    memcpy(q->end,r->end,12);
    for(i=0;i<2;i++){
        int slot=convert(r->pass[i]);
        q->passEntity[i]=slot;
        if(slot!=ENTITYNUM_NONE)entities[slot].r.ownerNum=convert(r->owner[i]);
    }
}
static void addTarget(const Target *t) {
    sharedEntity_t *e=entities+t->slot;
    svEntity_t *entry=sv.svEntities+t->slot;
    e->r.linked=qtrue;
    e->r.contents=t->contents;
    e->r.ownerNum=convert(t->owner);
    if(t->flags&512)e->r.svFlags|=SVF_CAPSULE;
    if(t->model){e->r.bmodel=qtrue;e->s.modelindex=t->model;}
    memcpy(e->r.currentOrigin,t->origin,12);
    memcpy(e->r.currentAngles,t->angle,12);
    memcpy(e->r.mins,t->mins,12);
    memcpy(e->r.maxs,t->maxs,12);
    entry->nextEntityInWorldSector=sv_worldSectors[t->node].entities;
    sv_worldSectors[t->node].entities=entry;
}
/* No portable result is allowed to escape a failed query. */
static int controls(void) {
    Request r={0};
    Target t={0};
    cod1SpatialTraceQuery_t q,original;
    cod1SpatialActorState_t *actor;
    int out=979,status,denied=0;
    unsigned bits=0x7fc00000,initialMx,mx=0x5f80,observedMx;
    unsigned short initial,changed=0x077f,observed;
    r.start[0]=1012;r.end[0]=988;r.split=1000;
    r.pass[0]=536;r.pass[1]=0;r.owner[0]=r.owner[1]=2047;r.mask=0x0280d003;
    t.slot=12;t.owner=2047;t.contents=r.mask;t.origin[0]=1000;
    for(int k=0;k<3;k++){t.mins[k]=-1;t.maxs[k]=1;}
    setup(&r,&q);
    original=q;
    addTarget(&t);
#define FAIL(X,Y) do{if((X)!=(Y)||out!=979)return __LINE__;denied++;}while(0)
#define CHECK(Y) FAIL(SV_Cod1PointSight(&q,0,&out),Y)
#define INVALID() CHECK(COD1_SPATIAL_INVALID)
    FAIL(SV_Cod1PointSight(NULL,0,&out),COD1_SPATIAL_INVALID);
    FAIL(SV_Cod1PointSight(&q,0,NULL),COD1_SPATIAL_INVALID);
    FAIL(SV_Cod1PointSight(&q,0,(int*)&q.start[1]),COD1_SPATIAL_INVALID);
    if(memcmp(&q,&original,sizeof(q)))return __LINE__;
    q.version++;INVALID();q=original;
    q.bytes--;INVALID();q=original;
    q.mins[1]=-1;INVALID();q=original;
    q.maxs[2]=1;INVALID();q=original;
    q.start[0]=1000001;INVALID();q=original;
    memcpy(q.end,&bits,4);INVALID();q=original;
    q.passEntity[0]=540;INVALID();q=original;
    entities[0].s.number=17;INVALID();entities[0].s.number=0;
    sv_numworldSectors=0;CHECK(COD1_SPATIAL_UNAVAILABLE);sv_numworldSectors=7;
    sv.gentitySize=1;CHECK(COD1_SPATIAL_UNAVAILABLE);sv.gentitySize=sizeof(entities[0]);
    sv_worldSectors[2].axis=5;INVALID();sv_worldSectors[2].axis=1;
    sv_worldSectors[0].children[1]=sv_worldSectors+8;INVALID();
    sv_worldSectors[0].children[1]=sv_worldSectors;
    INVALID();sv_worldSectors[0].children[1]=sv_worldSectors+2;
    entities[12].s.number=3;INVALID();entities[12].s.number=12;
    entities[12].r.linked=qfalse;CHECK(COD1_SPATIAL_STALE);entities[12].r.linked=qtrue;
    entities[12].r.mins[0]=3;INVALID();entities[12].r.mins[0]=-1;
    entities[12].r.bmodel=qtrue;INVALID();
    entities[12].s.modelindex=CM_NumInlineModels();INVALID();
    entities[12].s.modelindex=1;
    memcpy(entities[12].r.currentAngles,&bits,4);INVALID();
    entities[12].s.modelindex=0;entities[12].r.bmodel=qfalse;
    entities[12].r.currentAngles[0]=0;
    FAIL(CM_Cod1PointSight(q.start,q.end,vec3_origin,NULL,1,q.contentsMask,0,&out),qfalse);
    FAIL(CM_Cod1PointSight(q.start,q.end,vec3_origin,vec3_origin,1,q.contentsMask,1,&out),qfalse);
    FAIL(CM_Cod1PointSight(q.start,q.end,vec3_origin,vec3_origin,0,q.contentsMask,0,&out),qfalse);
    FAIL(CM_Cod1PointSight(q.start,q.end,vec3_origin,vec3_origin,510,q.contentsMask,0,&out),qfalse);
    FAIL(CM_Cod1PointSight(q.start,q.end,q.start,NULL,0,q.contentsMask,0,&out),qfalse);
    actor=cod1SpatialActors+12;
    actor->entity=entities+12; actor->active=1;
    actor->key.epoch=cod1SpatialEpoch=11; actor->key.slot=12;
    actor->key.generation=3; actor->key.lease=7;
    actor->flags=COD1_SPATIAL_NATIVE_CAPSULE_FLAG;
    actor->contents=r.mask;
    memcpy(actor->origin,t.origin,12);memcpy(actor->mins,t.mins,12);memcpy(actor->maxs,t.maxs,12);
    entities[12].r.contents=0;
    entities[12].r.svFlags=SVF_NOCLIENT;
    actor->hasDObj=1;CHECK(COD1_SPATIAL_STALE);actor->hasDObj=0;
    cod1SpatialEpoch++;CHECK(COD1_SPATIAL_STALE);cod1SpatialEpoch--;
    actor->origin[0]++;CHECK(COD1_SPATIAL_STALE);actor->origin[0]--;
    if(denied!=30)return __LINE__;
    __asm fnstcw initial
    __asm stmxcsr initialMx
    __asm fldcw changed
    __asm ldmxcsr mx
    status=SV_Cod1PointSight(&q,0,&out);
    __asm fnstcw observed
    __asm stmxcsr observedMx
    __asm fldcw initial
    __asm ldmxcsr initialMx
    if(status!=COD1_SPATIAL_OK||out!=-1||changed!=observed||observedMx!=mx)return __LINE__;
    actor->contents=0;
    if(SV_Cod1PointSight(&q,-1,&out)!=COD1_SPATIAL_OK||out!=0)return __LINE__;
    if(memcmp(&q,&original,sizeof(q)))return __LINE__;
    SV_Cod1SpatialClearScene();
#undef FAIL
#undef CHECK
#undef INVALID
    return 0;
}
static int compare(void){
    Request r;
    Target targets[16];
    cod1SpatialTraceQuery_t q;
    int i,result;
    size_t n;
    while((n=fread(&r,1,sizeof(r),stdin))!=0) {
        if(n!=sizeof(r)||r.targets<0||r.targets>16)return 2;
        if(fread(targets,sizeof(Target),r.targets,stdin)!=(size_t)r.targets)return 3;
        for(i=0;i<2;i++)if(r.pass[i]!=2047&&(r.pass[i]<0||r.pass[i]>=540))return 10;
        setup(&r,&q);
        for(i=r.targets-1;i>=0;i--) {
            const Target *t=targets+i;
            if(t->slot<0||t->slot>=540||t->node<0||t->node>=7)return 4;
            addTarget(t);
        }
        result=-777;
        if(SV_Cod1PointSight(&q,r.previous,&result)!=COD1_SPATIAL_OK)return 5;
        if(fwrite(&result,4,1,stdout)!=1||fwrite(&count,4,1,stdout)!=1||
           fwrite(visited,4,16,stdout)!=16)return 6;
    }
    return ferror(stdin)?7:0;
}
static int regression(void) {
    Request init={0};
    struct { int previous; unsigned mask; float start[3],end[3]; } in;
    size_t n;
    cod1SpatialTraceQuery_t q;
    const float mn[3]={-1,-1,-1},mx[3]={1,1,5};
    const float amin[3]={-15,-15,17},amax[3]={15,15,72};
    int out[2];
    init.pass[0]=init.pass[1]=2047;
    setup(&init,&q);
    while((n=fread(&in,1,sizeof(in),stdin))!=0) {
        if(n!=sizeof(in))return 10;
        memcpy(q.start,in.start,12);memcpy(q.end,in.end,12);
        q.contentsMask=0x0280e091u;
        memcpy(q.mins,mn,12);memcpy(q.maxs,mx,12);
        if(SV_Cod1BoxSight(&q,out)!=COD1_SPATIAL_OK)return 11;
        q.contentsMask=0x02820011u;
        memcpy(q.mins,amin,12);memcpy(q.maxs,amax,12);
        if(SV_Cod1PathWorldSight(&q,out+1)!=COD1_SPATIAL_OK)return 12;
        if(fwrite(out,4,2,stdout)!=2)return 13;
    }
    return ferror(stdin)?14:0;
}
int main(int argc,char **argv){
    int emit,status;
    if(argc!=3||_setmode(_fileno(stdout),_O_BINARY)<0||_setmode(_fileno(stdin),_O_BINARY)<0)return 9;
    emit=!strcmp(argv[2],"geometry");
    if(!selectMap(argv[1],emit))return 8;
    if(!emit && !strcmp(argv[1],"fixture") && (status=controls())!=0){
        fprintf(stderr,"control failure %d\n",status);return 20;
    }
    status=emit?0:!strcmp(argv[2],"regression")?regression():compare();
    releaseMap();
    return status;
}
