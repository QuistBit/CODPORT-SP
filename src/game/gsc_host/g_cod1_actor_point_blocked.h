#ifndef G_COD1_ACTOR_POINT_BLOCKED_H
#define G_COD1_ACTOR_POINT_BLOCKED_H

#include <limits.h>
#include <string.h>

/* GAME 34 with zero bounds goes through the point sectors (44EAB0).
 * A fresh query has no previous brush. Keep the numeric reply private
 * until the trace has succeeded and the submitted request still matches.
 * Dynamic hits use -1 and world hits use a positive brush code. */
static int ActorPointBlocked(const cod1SpatialTraceQuery_t *query,int *blocked) {
    cod1SpatialTraceQuery_t sent;
    int result=INT_MIN;
    unsigned i;
    if (!query || !blocked)
        return 0;
    for (i=0;i<3;i++)
        if (query->mins[i]!=0 || query->maxs[i]!=0)
            return 0;
    memcpy(&sent,query,sizeof(sent));
    if (trap_Cod1SpatialPointSight(&sent,0,&result)!=COD1_SPATIAL_OK ||
        result< -1 || memcmp(query,&sent,sizeof(sent)))
        return 0;
    *blocked=result!=0;
    return 1;
}

#endif
