/* Private typed native GAME import. Legacy trace and snapshot layouts retain
 * their original API. The result can carry a signed model surface fraction. */
#ifndef COD1_LOCATION_TRACE_H
#define COD1_LOCATION_TRACE_H

#include "cod1_spatial.h"

enum { G_COD1_LOCATION_TRACE = 1041, G_COD1_LOCATION_POINT = 1042,
       GAME_COD1_LOCATION_TRACE_API = 41 };
enum { COD1_LOCATION_NONE, COD1_LOCATION_BOX, COD1_LOCATION_SURFACE };

#define COD1_LOCATION_TRACE_VERSION 2u
#define COD1_LOCATION_POINT_VERSION 1u
#define COD1_LOCATION_API 0x4c540103
#define COD1_LOCATION_PRIORITIES 20u

typedef struct {
    uint32_t version, bytes;
    float start[3], end[3];
    int32_t owner;
    uint32_t mask;
    unsigned char priorities[COD1_LOCATION_PRIORITIES];
    /* See the immediate GAME contents suppression. This excludes one
     * exact slot without changing the owner-family filter. */
    int32_t suppressedEntity;
} cod1LocationTraceRequest_t;

typedef struct {
    cod1SpatialActorKey_t actor;
    uint64_t topology;
    uint32_t kind, model, bone, hitGroup;
} cod1LocationPart_t;

typedef struct {
    uint32_t version, bytes;
    trace_t trace;
    cod1LocationPart_t part;
} cod1LocationTraceResult_t;

typedef struct {
    uint32_t version, bytes;
    float point[3];
    int32_t passEntity;
    uint32_t mask;
} cod1LocationPointRequest_t;

_Static_assert(sizeof(cod1LocationPointRequest_t)==28,"native location point size");
_Static_assert(sizeof(cod1LocationTraceRequest_t)==64,"native location request size");
_Static_assert(sizeof(cod1LocationPart_t)==48,"native location part size");
_Static_assert(sizeof(cod1LocationTraceResult_t)==112,"native location result size");

#endif
