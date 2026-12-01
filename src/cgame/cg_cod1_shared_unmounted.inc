/* The ordinary unmounted profile renders one server endpoint. Its optional
 * voice controller continues on CG time even when the endpoint is reused. */
static int CGSP_UnmountedPose(const cgua3Lease_t *l,cgua3Resource_t *r,const c1spObject_t *o,
                             const c1spRow_t *rows,int client,cod1TurretActorRenderState_t *pose) {
    c1ast14Node_t nodes[55];
    entityState_t placement={0};
    int gesture=0,elapsed=-1,bodyActive=0;
    const char *stage=NULL;
    if(o->version!=COD1_UNMOUNTED_ACTOR_WIRE_VERSION || o->flags!=1 || o->mg.kind!=C1SP_MG_NONE ||
       !CGSP_FixedNodes(rows,o->count,client,0,C1AUT14_NODES,nodes))return 0;
    placement.number=o->key.slot;
    placement.cod1TurretEpochLo=(uint32_t)o->key.epoch;
    placement.cod1TurretEpochHi=(uint32_t)(o->key.epoch>>32);
    placement.cod1TurretActorGeneration=o->key.generation;
    placement.cod1TurretActorTick=o->actorTick;
    CGSP_WirePlacement(placement.pos.trBase,o->origin);
    CGSP_WirePlacement(placement.apos.trBase,o->angles);
    return CGUA3_PreparedPose(l,r,&placement,nodes,&gesture,&elapsed,&bodyActive,&stage,pose);
}

static void CGSP_UnmountedRender(const cgua3Lease_t *l,cgua3Resource_t *r,
                                 const cod1TurretActorRenderState_t *submitted) {
    cgspClockOwner_t *owner;
    cod1TurretActorRenderState_t reference;
    if(cg_sharedDObjCompare.integer){
        cgspEndpoint_t *ep=CGSP_BorrowEndpoint(l->snapshot,&l->actor,&r->definition,r->handle,r->bank.bones,0);
        if(ep){
            if(!CGSP_UnmountedPose(l,r,&ep->object,ep->rows,0,&reference)){
                ++cgspStats.refused;
            }else{
                ++cgspStats.endpoints;
                ++cgspStats.legacySubmissions;
                if(!CGSP_Compare(&reference,submitted,&cgspStats.maxPos,&cgspStats.maxQuat) &&
                   cgspStats.endpointMismatch++<8)CGSP_Difference("unmounted endpoint",&reference,submitted);
            }
        }
    }
    owner=CGSP_BorrowCurrent(&l->actor,&r->definition,r->handle,r->bank.bones,0);
    if(!owner || owner->object.version!=COD1_UNMOUNTED_ACTOR_WIRE_VERSION || owner->object.flags!=1)return;
    if(!CGSP_UnmountedPose(l,r,&owner->object,owner->rows,1,&owner->visual)){++cgspStats.clockRefused;return;}
    ++cgspStats.frames;
    if(cg_sharedDObjCompare.integer){
        if(!CGSP_UnmountedPose(l,r,&owner->object,owner->rows,0,&reference)){++cgspStats.clockRefused;return;}
        if(!CGSP_Compare(&owner->visual,&reference,&cgspStats.clientMaxPos,&cgspStats.clientMaxQuat))++cgspStats.changedPoses;
    }else ++cgspStats.legacySubmissions;
    CGSP_PresentClient(&l->actor,owner,submitted);
}
