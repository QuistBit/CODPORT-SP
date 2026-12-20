/* Native GAME entry to the same point-ray implementation as the server. */
int SV_Cod1NativeLocationTrace(const cod1LocationTraceRequest_t *borrowed,
    cod1LocationTraceResult_t *out) {
    cod1LocationTraceRequest_t request;
    cod1SpatialTraceQuery_t input={0};
    cod1LocationTraceResult_t result={0};
    svCod1LocationTrace_t hit;
    int status;
    if (!borrowed || !out || CD_ExportOverlap(borrowed,sizeof(*borrowed),out,sizeof(*out)))
        return COD1_SPATIAL_INVALID;
    if (borrowed->version!=COD1_LOCATION_TRACE_VERSION || borrowed->bytes!=sizeof(request))
        return COD1_SPATIAL_INVALID;
    request=*borrowed;
    if (request.suppressedEntity!=ENTITYNUM_NONE) {
        const int slot=request.suppressedEntity;
        if (!CS_TableReady() || slot<0 || slot>=sv.num_entities || slot>=ENTITYNUM_WORLD ||
            SV_GentityNum(slot)->s.number!=slot || SV_GentityNum(slot)->r.contents!=0)
            return COD1_SPATIAL_INVALID;
    }
    input.version=COD1_SPATIAL_VERSION;
    input.bytes=sizeof(input);
    input.passEntity[0]=request.owner == -1 ? ENTITYNUM_NONE : request.owner;
    input.passEntity[1]=ENTITYNUM_NONE;
    input.contentsMask=request.mask;
    VectorCopy(request.start,input.start);
    VectorCopy(request.end,input.end);
    status=SV_Cod1SpatialLocationTrace(&input,request.priorities,
        COD1_LOCATION_PRIORITIES,request.suppressedEntity,&hit);
    if (status!=COD1_SPATIAL_OK)
        return status;
    result.version=COD1_LOCATION_TRACE_VERSION;
    result.bytes=sizeof(result);
    result.trace=hit.trace;
    result.part=hit.part;
    *out=result;
    return COD1_SPATIAL_OK;
}

/* The point-medium query masks candidate contents before exact probes.
 * A hit in the world still permits the eligible entity probes. */
int SV_Cod1NativeLocationPoint(const cod1LocationPointRequest_t *borrowed,uint32_t *out) {
    cod1LocationPointRequest_t input;
    cod1SpatialArea_t area={0};
    uint32_t contents;
    int i,status;
    if (!borrowed || !out || CD_ExportOverlap(borrowed,sizeof(*borrowed),out,sizeof(*out)))
        return COD1_SPATIAL_INVALID;
    input=*borrowed;
    if (input.version!=COD1_LOCATION_POINT_VERSION || input.bytes!=sizeof(input) ||
        !CS_Finite(input.point))
        return COD1_SPATIAL_INVALID;
    if (!CS_TableReady() || !CM_HasV59() || !sv_numworldSectors)
        return COD1_SPATIAL_UNAVAILABLE;
    if (input.passEntity!=-1 && input.passEntity!=ENTITYNUM_NONE &&
        (input.passEntity<0 || input.passEntity>=ENTITYNUM_WORLD ||
        input.passEntity>=sv.num_entities))
        return COD1_SPATIAL_INVALID;
    contents=(uint32_t)CM_PointContents(input.point,0);
    area.mins=input.point;
    area.maxs=input.point;
    area.mask=input.mask;
    if (area.mask) {
        status=CS_Area_r(sv_worldSectors,&area,ENTITYNUM_NONE);
        if (status!=COD1_SPATIAL_OK)
            return status;
    }
    for (i=0;i<area.count;++i) {
        const int slot=area.slots[i];
        const sharedEntity_t *entity;
        const float *angles;
        clipHandle_t shape;
        if (slot==input.passEntity)
            continue;
        entity=SV_GentityNum(slot);
        angles=entity->r.currentAngles;
        if (!CS_Finite(entity->r.currentOrigin) || !CS_Finite(angles))
            return COD1_SPATIAL_INVALID;
        if (entity->r.bmodel) {
            if (entity->s.modelindex<=0 || entity->s.modelindex>=CM_NumInlineModels())
                return COD1_SPATIAL_INVALID;
            shape=CM_InlineModel(entity->s.modelindex);
        } else {
            const cod1SpatialActorState_t *actor=&cod1SpatialActors[slot];
            const int capsule=actor->active ? (actor->flags&COD1_SPATIAL_NATIVE_CAPSULE_FLAG)!=0 :
                (entity->r.svFlags&SVF_CAPSULE)!=0;
            uint32_t raw;
            status=CS_Contents(slot,entity,&raw);
            if (status!=COD1_SPATIAL_OK)
                return status;
            if (!CS_Bounds(entity->r.mins,entity->r.maxs))
                return COD1_SPATIAL_INVALID;
            shape=CM_TempBoxModelContents(entity->r.mins,entity->r.maxs,capsule,(int)raw);
        }
        contents|=(uint32_t)CM_TransformedPointContents(input.point,shape,entity->r.currentOrigin,angles);
    }
    *out=contents&input.mask;
    return COD1_SPATIAL_OK;
}
