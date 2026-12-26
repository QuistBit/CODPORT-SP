/* Optional operations on the current CM navigation
 * resource. No entity pointers or retained results cross this call. */
#ifndef COD1_NAVIGATION_PLACEMENT_H
#define COD1_NAVIGATION_PLACEMENT_H
#include <stdint.h>
#include <string.h>
enum { COD1_NAV_PLACE_PROBE=0x100u,COD1_NAV_PLACE=0x101u,COD1_NAV_PLACE_MAX=64 };
/* A late disconnect sweep visits one solid brush and a fixed hull.
 * The caller owns the allocation generation and all graph mutations. */
enum { COD1_NAV_SIGHT_PROBE=0x102u,COD1_NAV_SIGHT=0x103u,COD1_NAV_SIGHT_MAX=64 };
typedef struct {float start[3],end[3];} cod1NavigationEdge_t;
typedef struct {
    uint32_t slot,count,completed;
    cod1NavigationEdge_t edge[COD1_NAV_SIGHT_MAX];
    int32_t result[COD1_NAV_SIGHT_MAX];
} cod1NavigationSight_t;
typedef char cod1NavigationSightSize[(sizeof(cod1NavigationSight_t)==1804)?1:-1];
typedef struct {float end[3];uint32_t reason;} cod1NavigationEnd_t;
typedef struct {
    uint32_t count,traces;
    float start[COD1_NAV_PLACE_MAX][3];
    cod1NavigationEnd_t result[COD1_NAV_PLACE_MAX];
} cod1NavigationPlacement_t;
typedef char cod1NavigationPlacementSize[(sizeof(cod1NavigationPlacement_t)==1800)?1:-1];

typedef struct {float fraction,end[3];uint8_t allsolid,startsolid;} C1DPPlaceTrace;
typedef int (*C1DPPlaceQuery)(void*,const float*,const float*,const float*,const float*,unsigned,unsigned,C1DPPlaceTrace*);
enum {C1DP_PLACE_VALID=0,C1DP_PLACE_NO_FLOOR=1,C1DP_PLACE_SOLID=2,C1DP_PLACE_NO_CLEARANCE=3};

/* 6D9F0, in authored order. Use the same two hulls and conditional
 * second query whether GAME calls once per trace or SV owns the span.
 * Even a node that loses its type retains the last returned endpoint. */
static int C1DP_PlacePoint(const float origin[3],C1DPPlaceQuery trace,void*ctx,cod1NavigationEnd_t*out){
    static const float mins[3]={-15,-15,0},shortMax[3]={15,15,30},tallMax[3]={15,15,72};
    C1DPPlaceTrace result={0};
    float start[3],end[3];
    unsigned why=C1DP_PLACE_VALID;
    if(!origin||!trace||!out)return 0;
    memcpy(start,origin,12);memcpy(end,origin,12);
    start[2]=origin[2]+1.0f;end[2]=origin[2]-256.0f;
    if(!trace(ctx,start,mins,shortMax,end,0x7ff,0x00820011u,&result))return 0;
    if(result.allsolid||result.startsolid)why=C1DP_PLACE_SOLID;
    else if(result.fraction==1.0f)why=C1DP_PLACE_NO_FLOOR;
    else {
        memcpy(start,result.end,12);memcpy(end,result.end,12);
        memset(&result,0,sizeof(result));
        if(!trace(ctx,start,mins,tallMax,end,0x7ff,0x00820011u,&result))return 0;
        if(result.allsolid||result.startsolid)why=C1DP_PLACE_NO_CLEARANCE;
    }
    memcpy(out->end,result.end,12);out->reason=why;return 1;
}
#endif
