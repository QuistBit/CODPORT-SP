/* GAME has fenced its masked world. SV runs this bounded sequence
 * synchronously, with no callbacks into GAME between collision queries. */
#include "../game/cod1_navigation_placement.h"
static int SV_Cod1PlaceTrace(void*ctx,const float*start,const float*mins,const float*maxs,
                             const float*end,unsigned pass,unsigned mask,C1DPPlaceTrace*out){
    cod1SpatialTraceQuery_t q={0},before;
    trace_t hit={0};
    if(pass!=0x7ff||mask!=0x00820011u)return 0;
    q.version=COD1_SPATIAL_VERSION;q.bytes=sizeof(q);q.contentsMask=mask;
    q.passEntity[0]=q.passEntity[1]=ENTITYNUM_NONE;
    memcpy(q.start,start,12);memcpy(q.end,end,12);
    memcpy(q.mins,mins,12);memcpy(q.maxs,maxs,12);
    before=q;
    if(SV_Cod1SpatialCapsuleTrace(&q,&hit)!=COD1_SPATIAL_OK||memcmp(&q,&before,sizeof(q)))return 0;
    out->fraction=hit.fraction;memcpy(out->end,hit.endpos,12);
    out->allsolid=(uint8_t)hit.allsolid;out->startsolid=(uint8_t)hit.startsolid;
    ++*(uint32_t*)ctx;
    return 1;
}
static int SV_Cod1PlaceSeparate(const void*a,uintptr_t n,const void*b,uintptr_t m){
    const uintptr_t x=(uintptr_t)a,y=(uintptr_t)b;
    return x&&y&&n<=UINTPTR_MAX-x&&m<=UINTPTR_MAX-y&&(x<y?y-x>=n:x-y>=m);
}
static int SV_Cod1PlaceOwner(vm_t*owner){
    return owner&&owner==cod1NavigationGameVM&&owner==gvm&&owner==currentVM&&owner->dllHandle&&owner->entryPoint;
}
/* This is the same single-target query as G_COD1_PATH_SIGHT. Require
 * the complete owner and resource checks around the synchronous call.
 * No Actor key, visibility cache or hit inferred from bounds. */
static int SV_Cod1NavigationSight(cod1NavigationSight_t*batch){
    unsigned i;
    if(!batch->count||batch->count>COD1_NAV_SIGHT_MAX||batch->completed||batch->slot>=ENTITYNUM_WORLD)return 0;
    for(i=0;i<batch->count;i++){
        cod1PathSightQuery_t q={0},before;
        int result=1;
        q.version=COD1_SPATIAL_VERSION;q.bytes=sizeof(q);
        q.slot=batch->slot;q.expectedContents=CONTENTS_SOLID;
        memcpy(q.start,batch->edge[i].start,12);memcpy(q.end,batch->edge[i].end,12);before=q;
        if(SV_Cod1PathSight(&q,&result)!=COD1_SPATIAL_OK||memcmp(&q,&before,sizeof(q))||
           (result!=0&&result!=-1))return 0;
        batch->result[i]=result;
    }
    batch->completed=batch->count;
    return 1;
}
static int SV_Cod1NavigationRequest(const cod1NavigationRequest_t*input,cod1NavigationResource_t*out,
                                    void*buffer,uint32_t capacity){
    cod1NavigationRequest_t q,request;
    cod1NavigationResource_t before,after;
    union {cod1NavigationPlacement_t placement;cod1NavigationSight_t sight;} batch;
    uint32_t bytes;
    unsigned i;
    vm_t *owner;
    if(!input)return 0;
    q=*input;
    if(q.operation!=COD1_NAV_PLACE_PROBE&&q.operation!=COD1_NAV_PLACE&&
       q.operation!=COD1_NAV_SIGHT_PROBE&&q.operation!=COD1_NAV_SIGHT)
        return CM_Cod1NavigationResource(input,out,buffer,capacity);
    owner=cod1NavigationGameVM;
    if(!SV_Cod1PlaceOwner(owner)||
       !SV_Cod1PlaceSeparate(input,sizeof(q),out,sizeof(before)))return 0;
    request=q;request.operation=COD1_NAV_CURRENT;
    if(!CM_Cod1NavigationResource(&request,&before,NULL,0)||!SV_Cod1PlaceOwner(owner)||
       memcmp(input,&q,sizeof(q)))return 0;
    if(q.operation==COD1_NAV_PLACE_PROBE||q.operation==COD1_NAV_SIGHT_PROBE){
        if(capacity||buffer)return 0;
        *out=before;return 1;
    }
    bytes=q.operation==COD1_NAV_PLACE?sizeof(batch.placement):sizeof(batch.sight);
    if(capacity!=bytes||!SV_Cod1PlaceSeparate(input,sizeof(q),buffer,capacity)||
       !SV_Cod1PlaceSeparate(out,sizeof(before),buffer,capacity))return 0;
    memcpy(&batch,buffer,bytes);
    if(q.operation==COD1_NAV_SIGHT){
        if(!SV_Cod1NavigationSight(&batch.sight))return 0;
    }else{
        cod1NavigationPlacement_t*b=&batch.placement;
        if(!b->count||b->count>COD1_NAV_PLACE_MAX||b->traces)return 0;
        for(i=0;i<b->count;i++){
            if(!C1DP_PlacePoint(b->start[i],SV_Cod1PlaceTrace,&b->traces,b->result+i))return 0;
        }
    }
    if(!SV_Cod1PlaceOwner(owner)||memcmp(input,&q,sizeof(q))||
       !CM_Cod1NavigationResource(&request,&after,NULL,0)||memcmp(&before,&after,sizeof(before))||
       !SV_Cod1PlaceOwner(owner)||memcmp(input,&q,sizeof(q)))return 0;
    memcpy(buffer,&batch,bytes);*out=after;
    return 1;
}
