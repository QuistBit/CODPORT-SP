#include "cg_cod1_shared_mounted_unified.h"

typedef struct {
    unsigned presented,clockAvailable,clockMissing,otherSource,endpointOK;
    unsigned endpointUnavailable,currentSample,submittedCompared;
} cgspMountedStats_t;
static cgspMountedStats_t cgspMountedStats[3];
static void CGSP_ResetMounted(void){memset(cgspMountedStats,0,sizeof(cgspMountedStats));}
static void CGSP_LogMounted(const char *reason){
    unsigned i;
    for(i=0;i<3;i++){
        const cgspMountedStats_t *s=cgspMountedStats+i;
        CG_Printf("[shared mounted] map=%s reason=%s message=%d profile=%s presented=%u clockAvailable=%u clockMissing=%u otherSource=%u endpoints=%u endpointUnavailable=%u currentSample=%u submittedCompared=%u\n",
            cgs.mapname,reason,cgs.processedSnapshotNum,i==2?"v1_body":i?"v3_detached":"v2_mounted",s->presented,s->clockAvailable,
            s->clockMissing,s->otherSource,s->endpointOK,s->endpointUnavailable,s->currentSample,s->submittedCompared);
    }
}

/* Mounted v2 is checked against a pair of owner identities. A gun reuse can
 * otherwise make a numerically plausible pose for the wrong actor. */
static int CGSP_MountedSource(const c1spObject_t *o,const cgta2Lease_t *l,int endpoint){
    uint64_t epoch=((uint64_t)(uint32_t)l->actor.cod1TurretEpochHi<<32)|(uint32_t)l->actor.cod1TurretEpochLo;
    if(o->version!=l->actor.cod1TurretActorVersion||o->flags!=l->actor.cod1TurretActorFlags||
       o->key.epoch!=epoch||o->key.slot!=(unsigned)l->actor.number||
       o->key.generation!=(unsigned)l->actor.cod1TurretActorGeneration||
       o->mg.epoch!=epoch||!o->mg.identity||!o->mg.revision||!o->mg.seedTransfer||
       !o->mg.bankReceipt||o->mg.gunSlot>=MAX_GENTITIES||!o->mg.gunGeneration||
       o->mg.genericTick>o->actorTick||o->mg.sampleTick>o->actorTick||
       (endpoint&&o->actorTick!=l->actor.cod1TurretActorTick))return 0;
    if(CGTA2_Detached(&l->actor))return o->mg.kind==C1SP_MG_DETACHED;
    return (o->version==COD1_TURRET_ACTOR_WIRE_VERSION || o->version==COD1_TURRET_ACTOR_WIRE_GENERIC_VERSION) &&o->mg.kind==C1SP_MG_MOUNTED&&
        o->mg.gunSlot==(unsigned)l->gun.number&&o->mg.gunGeneration==(unsigned)l->gun.cod1TurretGeneration&&
        o->mg.sampleTick==o->actorTick&&(!endpoint||o->actorTick==l->gun.cod1TurretTick);
}
static int CGSP_MountedSample(const cgta2Lease_t *l,cgta2Resource_t *r,const c1spObject_t *object,
                             const c1spRow_t *rows,int client,cod1TurretActorRenderState_t *pose){
    c1ast14Node_t nodes[C1ALT14_NODES];entityState_t placement={0};
    placement.number=object->key.slot;placement.cod1TurretActorTick=object->actorTick;
    placement.cod1TurretActorGeneration=object->key.generation;
    placement.cod1TurretEpochLo=(int)object->key.epoch;placement.cod1TurretEpochHi=(int)(object->key.epoch>>32);
    CGSP_WirePlacement(placement.pos.trBase,object->origin);CGSP_WirePlacement(placement.apos.trBase,object->angles);
    return CGSP_MountedNodesUnified(rows,object->count,client,nodes)&&CGTA2_PreparedPose(l,r,nodes,&placement,pose);
}

static const cod1TurretActorRenderState_t *CGSP_MountedEndpoint(const cgta2Lease_t *l,cgta2Resource_t *r,
                                                                const cod1TurretActorRenderState_t *wire){
    cgspEndpoint_t *ep=CGSP_BorrowEndpoint(l->snapshot,&l->actor,&r->definition,r->handle,r->bank.bones,0);
    cgspMountedStats_t *stats=cgspMountedStats+(CGTA2_Detached(&l->actor)!=0);
    if(!ep||!CGSP_MountedSource(&ep->object,l,1)){++stats->endpointUnavailable;return NULL;}
    if(!ep->sampled){
        ep->sampled=-1;
        if(!CGSP_MountedSample(l,r,&ep->object,ep->rows,0,&ep->serverPose)){
            ++cgspStats.refused;++stats->endpointUnavailable;return NULL;
        }
        ep->sampled=1;++cgspStats.endpoints;++stats->endpointOK;
        if(!CGSP_Compare(&ep->serverPose,wire,&cgspStats.maxPos,&cgspStats.maxQuat)){
            if(cgspStats.endpointMismatch++<8)CGSP_Difference("mounted endpoint",&ep->serverPose,wire);
        }
    }
    return ep->sampled==1?&ep->serverPose:NULL;
}
static void CGSP_MountedRender(const cgta2Lease_t *l,cgta2Resource_t *r,
        const cod1TurretActorRenderState_t *a,const cod1TurretActorRenderState_t *b,int blended,
        const cod1TurretActorRenderState_t *submitted){
    cgspActor_t *slot=cgspActors[l->actor.number];
    cgspClockOwner_t *owner;
    cgspMountedStats_t *stats=cgspMountedStats+(CGTA2_Detached(&l->actor)!=0);
    cod1TurretActorRenderState_t reference;
    ++stats->presented;
    if(cg_sharedDObjCompare.integer&&a&&(!blended||b)){
        reference=*a;
        if(blended){CG_BlendActorPose(&reference,b,cg.frameInterpolation);++cgspStats.blends;}
        if(!CGSP_Compare(&reference,submitted,&cgspStats.maxPos,&cgspStats.maxQuat)){
            unsigned *bad=blended?&cgspStats.blendMismatch:&cgspStats.endpointMismatch;
            if((*bad)++<8)CGSP_Difference("mounted submitted",&reference,submitted);
        }
        ++cgspStats.legacySubmissions;++stats->submittedCompared;
    }
    if(!slot||cgspFrameMsec<0||slot->clock.valid!=1||slot->clock.lastStep!=cgspStep){
        ++stats->clockMissing;return;
    }
    if(!CGSP_MountedSource(&slot->clock.object,l,0)){++stats->otherSource;return;}
    ++stats->clockAvailable;
    owner=CGSP_BorrowCurrent(&l->actor,&r->definition,r->handle,r->bank.bones,0);
    if(!owner)return;
    if(!CGSP_MountedSample(l,r,&owner->object,owner->rows,1,&owner->visual)){++cgspStats.clockRefused;return;}
    ++cgspStats.frames;++stats->currentSample;
    if(cg_sharedDObjCompare.integer){
        if(!CGSP_MountedSample(l,r,&owner->object,owner->rows,0,&reference)){++cgspStats.clockRefused;return;}
        if(!CGSP_Compare(&owner->visual,&reference,&cgspStats.clientMaxPos,&cgspStats.clientMaxQuat))++cgspStats.changedPoses;
    }else ++cgspStats.legacySubmissions;
    CGSP_PresentClient(&l->actor,owner,submitted);
}


#include "cg_cod1_shared_mg_body.inc"
