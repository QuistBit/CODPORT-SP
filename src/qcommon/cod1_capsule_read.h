/* Optional paired import. The only promoted result is a synchronous
 * static-world query. No arbitrary callbacks, target box interchanges,
 * trace diagnostics, retained pointers or writes to callers' storage
 * other than the private trace. The normal CM query still runs once. */
#ifndef COD1_CAPSULE_READ_H
#define COD1_CAPSULE_READ_H
#include "cod1_model_read.h"
#define G_COD1_NAVIGATION_CAPSULE 1052
#define COD1_CAPSULE_READ_API 0x43435201
#define COD1_CAPSULE_READ_WORLD 0x43435202
int G_Cod1AcceptCapsuleReads(int version,int queryBytes,int resultBytes);
int G_Cod1CapsuleReadsActive(void);
int trap_Cod1NavigationCapsule(const cod1SpatialTraceQuery_t *,trace_t *);
int SV_Cod1NavigationCapsule(const cod1SpatialTraceQuery_t *,trace_t *);
int CM_Cod1CapsuleReadAvailable(void);
#endif
