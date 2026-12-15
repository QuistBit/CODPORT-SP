/* GAME 32630 swaps a brush receiver to the model side. Script origins
 * initialized by 39850 carry neither the capsule flag nor local extents.
 * Even a zero-volume point must go through the transformed inline model. */
static int SpatialNativeOriginPoint(const GscEntityRef *ref) {
    const gentity_t *o;
    int i;
    if(!ref || ref->slot<MAX_CLIENTS || !EntityValidate(NULL,ref) ||
       !ActorOwnerAllowed(ref,0) || !EntityLinkCapable(ref) || ScriptMotionParent(ref))return 0;
    o=g_entities+ref->slot;
    if(!o->r.linked || o->s.modelindex || (o->r.svFlags&SVF_CAPSULE) ||
       !SpatialNativeFinite3(o->r.currentOrigin))return 0;
    for(i=0;i<3;i++)if(o->r.mins[i]!=0.0f || o->r.maxs[i]!=0.0f)return 0;
    return 1;
}
static int SpatialNativePointContact(const GscSpatialNativeRequest *input,
    const GscSpatialNativeRequest *captured,GscSpatialNativeResult *output,
    int (*current)(void *),void *lease) {
    const GscEntityRef *point=&captured->receiver,*brush=&captured->other;
    gentity_t before,model;
    GscSpatialNativeResult result;
    vec3_t mins,maxs;
    int i,hit,now=level.time;
    uint64_t epoch=G_Cod1EntityMapEpoch();
    if(!SpatialNativeOriginPoint(point)){
        point=&captured->other;brush=&captured->receiver;
        if(!SpatialNativeOriginPoint(point))return 0;
    }
    if(!SpatialNativeBrushOwner(brush,1))return 0;
    before=g_entities[point->slot];model=g_entities[brush->slot];
    for(i=0;i<3;i++){
        mins[i]=before.r.currentOrigin[i]+before.r.mins[i];
        maxs[i]=before.r.currentOrigin[i]+before.r.maxs[i];
    }
    cod1SpatialNativeBusy=1;cod1SpatialNativeCancelled=0;
    for(i=0;i<2;++i){
        if(!SpatialNativeLease(epoch,now,current,lease) ||
           memcmp(input,captured,sizeof(*input)) || !SpatialNativeOriginPoint(point) ||
           !SpatialNativeBrushOwner(brush,1) || memcmp(&before,g_entities+point->slot,sizeof(before)) ||
           memcmp(&model,g_entities+brush->slot,sizeof(model)))goto refused;
        if(i==0){
            hit=(int)trap_EntityContact(mins,maxs,g_entities+brush->slot);
            if(hit!=0&&hit!=1)goto refused;
            for(int axis=0;axis<3;++axis)if(mins[axis]!=before.r.currentOrigin[axis] ||
                maxs[axis]!=before.r.currentOrigin[axis])goto refused;
            memset(&result,0,sizeof(result));
            result.kind=GSC_SPATIAL_RESULT_INT;result.value=hit;
        }
    }
    *output=result;cod1SpatialNativeBusy=0;return 1;
refused:
    cod1SpatialNativeBusy=0;return 0;
}
