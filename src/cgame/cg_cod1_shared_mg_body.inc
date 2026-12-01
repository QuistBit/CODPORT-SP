#include "cg_cod1_shared_mg_body.h"

/* Only the base body is submitted in v1. Attachment poses belong to its
 * renderer. The wire has one endpoint, while .93 uses the latest handle. */
static int CGSP_BodySample(cgtaCache_t *r,const c1spObject_t *o,const c1spRow_t *rows,
                           int client,cod1TurretActorRenderState_t *out) {
    c1ab14Accumulator_t accumulated[128];
    c1aw14Pose_t pose;
    float w[2][25],phase[2][21];
    if(!CGSP_BodyInputs(rows,o->count,client,w,phase) ||
       !CGTA14_Sample(&r->bank,w,phase,accumulated,128) || !C1AW14_Build(r->body,accumulated,r->bank.bones,&pose))return 0;
    return CGTA_BodyState(&pose,r->handle,o->key.slot,o->key.epoch,o->key.generation,o->actorTick,o->origin,o->angles,out);
}

static void CGSP_BodyRender(cgtaCache_t *r,const entityState_t *actor,const entityState_t *gun,
                            const cod1TurretActorRenderState_t *submitted) {
    cgspMountedStats_t *stats=cgspMountedStats+2;
    cgspClockOwner_t *owner;
    cod1TurretActorRenderState_t reference;
    cgta2Lease_t lease={0};
    lease.actor=*actor;lease.gun=*gun;
    ++stats->presented;++cgspStats.legacySubmissions;
    if(cg_sharedDObjCompare.integer) {
        cgspEndpoint_t *ep=CGSP_BorrowEndpoint(cg.snap,actor,&r->definition,r->handle,r->bank.bones,1);
        if(ep && CGSP_MountedSource(&ep->object,&lease,1)) {
            if(!ep->sampled)ep->sampled=CGSP_BodySample(r,&ep->object,ep->rows,0,&ep->serverPose)?1:-1;
            if(ep->sampled==1) {
                ++stats->endpointOK;++stats->submittedCompared;++cgspStats.endpoints;
                if(!CGSP_Compare(&ep->serverPose,submitted,&cgspStats.maxPos,&cgspStats.maxQuat) &&
                   cgspStats.endpointMismatch++<8)CGSP_Difference("body endpoint",&ep->serverPose,submitted);
            }else ++stats->endpointUnavailable;
        }else ++stats->endpointUnavailable;
    }
    owner=CGSP_BorrowCurrent(actor,&r->definition,r->handle,r->bank.bones,1);
    if(!owner){++stats->clockMissing;return;}
    if(!CGSP_MountedSource(&owner->object,&lease,0)){++stats->otherSource;return;}
    ++stats->clockAvailable;
    if(!CGSP_BodySample(r,&owner->object,owner->rows,1,&owner->visual)){++cgspStats.clockRefused;return;}
    ++stats->currentSample;++cgspStats.frames;
    if(cg_sharedDObjCompare.integer) {
        if(!CGSP_BodySample(r,&owner->object,owner->rows,0,&reference)){++cgspStats.clockRefused;return;}
        if(!CGSP_Compare(&owner->visual,&reference,&cgspStats.clientMaxPos,&cgspStats.clientMaxQuat))++cgspStats.changedPoses;
    }
    CGSP_PresentClient(actor,owner,submitted);
}
