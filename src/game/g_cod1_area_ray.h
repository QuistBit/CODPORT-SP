#ifndef G_COD1_AREA_RAY_H
#define G_COD1_AREA_RAY_H
/* GAME 18F20 and 24AAA both use the same point-ray classification.
 * A fraction below zero can only come from the typed model surface. */
static const unsigned char cod1AreaHitPriorities[COD1_LOCATION_PRIORITIES]={
    1,3,3,3,3,3,3,3,3,3,3,3,3,3,3,3,3,3,0,0
};
static int Cod1AreaVector(const vec3_t value){
    return isfinite(value[0])&&isfinite(value[1])&&isfinite(value[2]);
}
static int Cod1AreaRayReply(const cod1LocationTraceResult_t *result) {
    static const cod1LocationPart_t none={0};
    const trace_t *trace=&result->trace;
    const cod1LocationPart_t *part=&result->part;
    if (result->version!=COD1_LOCATION_TRACE_VERSION || result->bytes!=sizeof(*result) ||
        !isfinite(trace->fraction) || trace->fraction>1 || !Cod1AreaVector(trace->endpos) ||
        !Cod1AreaVector(trace->plane.normal) || !isfinite(trace->plane.dist) ||
        (trace->startsolid!=qfalse && trace->startsolid!=qtrue) ||
        (trace->allsolid!=qfalse && trace->allsolid!=qtrue) ||
        trace->entityNum<0 || trace->entityNum>ENTITYNUM_NONE)
        return 0;
    if (!part->kind)
        return trace->fraction>=0 && !memcmp(part,&none,sizeof(none));
    return ((part->kind==COD1_LOCATION_BOX && trace->fraction>=0) ||
         part->kind==COD1_LOCATION_SURFACE) &&
        trace->entityNum<ENTITYNUM_WORLD && part->actor.slot==(uint32_t)trace->entityNum &&
        part->actor.epoch && part->actor.generation && part->actor.lease && part->topology &&
        part->model<8 && part->bone<128 && part->hitGroup<COD1_LOCATION_PRIORITIES;
}
#endif
