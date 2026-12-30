#include <assert.h>
#include <limits.h>
#include "q_shared.h"
#include "bg_public.h"
#include "g_public.h"
#include "cod1_spatial.h"
#include "bg_cod1_unmounted_actor_wire.h"
#include "scripted_wire.h"
#include "source_pose_wire.h"
#include "source_walk_wire.h"
#include "types.inc"
static sharedEntity_t entities[32];
static struct {sharedEntity_t *gentities;int gentitySize,num_entities;}sv={entities,sizeof(sharedEntity_t),32};
static struct {int time;}svs;
static cod1SpatialActorState_t cod1SpatialActors[32];
static uint64_t cod1SpatialEpoch;
typedef struct {cod1SpatialActorKey_t key;uint64_t serial; sharedEntity_t *entity;}cod1DObjInstance_t;
static cod1DObjInstance_t object[32],*cod1DObjInstances[32];
static int resources=1,v59=1;
static int CD_QueryResourcesValid(const cod1DObjInstance_t *o){assert(o);return resources;}
static int CM_HasV59(void){return v59;}
static sharedEntity_t *SV_GentityNum(int slot){assert(slot>=0 && slot<32);return &entities[slot];}
int VectorCompare(const vec3_t a,const vec3_t b){return a[0]==b[0]&&a[1]==b[1]&&a[2]==b[2];}
#include "server.inc"
static void pack(sharedEntity_t *gEnt){
    int i,j,k;
    #include "packing.inc"
}
static void publish(sharedEntity_t *e,uint64_t epoch,unsigned gen,int now,int scripted){
    struct {sharedEntity_t body;uint64_t epoch;struct {unsigned generation;} actor;struct {int detachedMG;}generic;} call={0},*c=&call;
    entityState_t wire;
    int slot=1;
    c->body=*e;c->epoch=epoch;c->actor.generation=gen;
    #include "publish.inc"
    wire.cod1TurretActorGenericCurrent[0]=1;
    e->s=wire;
}
entityState_t actor(int id,uint64_t epoch,unsigned gen,int now,int top,int scripted,int teleport){
    sharedEntity_t *e=entities+id;
    cod1SpatialActorState_t *a=cod1SpatialActors+id;
    struct {cod1ActorNativeEntityDefaults_t entity;}data={0};
    uint32_t nativeServerFlags=0,nativeEntityFlags=0,raw=0;
    #include "birth.inc"
    assert(data.entity.nativeKind==11 && data.entity.nativeContents==0x4000);
    memset(e,0,sizeof(*e));
    e->s.number=id;e->s.eFlags=data.entity.cell0010 | (teleport?EF_TELEPORT_BIT:0);
    e->r.svFlags=SVF_NOCLIENT;e->r.linked=qtrue;
    VectorCopy(data.entity.mins,e->r.mins);VectorCopy(data.entity.maxs,e->r.maxs);
    VectorSet(e->r.currentOrigin,50,100,0);
    e->r.maxs[2]=(float)top;
    e->r.contents=0;
    pack(e);assert(e->s.solid==0);
    e->r.contents=0x4000;
    pack(e);assert(e->s.solid==0);
    e->r.contents=CONTENTS_BODY;
    pack(e);assert(e->s.solid==((top+32)<<16|0x10f));
    svs.time=now;cod1SpatialEpoch=epoch;
    a->active=1;a->entity=e;a->key.epoch=epoch;a->key.generation=gen;
    a->key.slot=id;a->key.lease=900+gen;
    a->contents=data.entity.nativeContents;a->flags=data.entity.nativeServerFlags;
    VectorCopy(e->r.currentOrigin,a->origin);
    VectorCopy(e->r.mins,a->mins);VectorCopy(e->r.maxs,a->maxs);
    a->hasDObj=1;a->topologySerial=177;
    object[id].key=a->key;object[id].entity=e;object[id].serial=177;
    cod1DObjInstances[id]=object+id;
    assert(CS_Contents(id,e,&raw)==COD1_SPATIAL_OK && raw==0x4000);
    assert(!SV_Cod1UnmountedSnapshotCurrent(e));
    publish(e,epoch,gen,now,scripted);
    assert(SV_Cod1UnmountedSnapshotCurrent(e));
    assert(e->s.eType==ET_GENERAL && e->r.contents==CONTENTS_BODY);
    return e->s;
}
void fences(void){
    int id=7;
    sharedEntity_t *e=entities+id;
    cod1SpatialActorState_t *a=cod1SpatialActors+id;
    uint32_t raw;
    actor(id,5,7,50,72,0,0);
    #define DENY(x) do{++(x);assert(!SV_Cod1UnmountedSnapshotCurrent(e));--(x);}while(0)
    DENY(svs.time);DENY(cod1SpatialEpoch);DENY(object[id].serial);DENY(object[id].key.lease);
    DENY(e->s.cod1TurretActorGeneration);DENY(e->s.cod1TurretEpochLo);DENY(e->s.cod1TurretEpochHi);
    DENY(e->r.currentOrigin[1]);DENY(e->s.pos.trBase[0]);DENY(e->r.mins[2]);
    resources=0;assert(!SV_Cod1UnmountedSnapshotCurrent(e));resources=1;
    v59=0;assert(!SV_Cod1UnmountedSnapshotCurrent(e));v59=1;
    e->r.svFlags=0;
    assert(!SV_Cod1UnmountedSnapshotCurrent(e) && CS_Contents(id,e,&raw)==COD1_SPATIAL_STALE);
    e->r.svFlags=SVF_NOCLIENT;
    a->contents=0;
    assert(CS_Contents(id,e,&raw)==COD1_SPATIAL_OK && !raw);
    assert(SV_Cod1UnmountedSnapshotCurrent(e) && e->s.solid);
    a->contents=0x4000;
    e->s.solid=0;
    assert(SV_Cod1UnmountedSnapshotCurrent(e) && CS_Contents(id,e,&raw)==COD1_SPATIAL_OK && raw==0x4000);
}
