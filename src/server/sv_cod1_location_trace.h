/* Server-owned extension of the native point ray. Part identity uses the
 * admitted DObj allocation and physical model/bone indices. */
#ifndef SV_COD1_LOCATION_TRACE_H
#define SV_COD1_LOCATION_TRACE_H

#include "../game/cod1_location_trace.h"

typedef struct {
    trace_t trace;
    cod1LocationPart_t part;
} svCod1LocationTrace_t;

/* The query uses a point hull and the caller's classification table. */
int SV_Cod1SpatialLocationTrace(const cod1SpatialTraceQuery_t *query,
    const unsigned char *priorities,unsigned priorityCount,int suppressedEntity,svCod1LocationTrace_t *output);

int SV_Cod1NativeLocationTrace(const cod1LocationTraceRequest_t *request,
    cod1LocationTraceResult_t *out);

int SV_Cod1NativeLocationPoint(const cod1LocationPointRequest_t *request,uint32_t *out);

#endif
