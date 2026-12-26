#ifndef G_COD1_DYNAMIC_PATH_PLACE_H
#define G_COD1_DYNAMIC_PATH_PLACE_H
#include "g_cod1_dynamic_path_bind.h"
#include "cod1_navigation_placement.h"
/* The caller owns masking and the world receipt. A refused trace
 * publishes nothing, including after a successful short hull. */
static int C1DP_PlaceCandidate(C1DPProjection*node,C1DPPlaceQuery trace,void*ctx,unsigned*reason){
    C1DPProjection value;
    cod1NavigationEnd_t result;
    if(!node||!trace||!reason)return 0;
    value=*node;
    if(!C1DP_PlacePoint(value.origin,trace,ctx,&result))return 0;
    if(result.reason)value.type=0;
    memcpy(value.origin,result.end,12);*node=value;*reason=result.reason;return 1;
}
#endif
