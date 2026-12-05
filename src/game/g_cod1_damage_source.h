#ifndef G_COD1_DAMAGE_SOURCE_H
#define G_COD1_DAMAGE_SOURCE_H
#include "cod1_gsc/gsc_fixture.h"
struct gentity_s;
/* Server-private native identity. WORLD belongs to the map, never to an
 * allocated slot/generation. NONE is an actual null source, not world. */
enum { COD1_DAMAGE_SOURCE_NONE=0,COD1_DAMAGE_SOURCE_ENTITY=1,COD1_DAMAGE_SOURCE_WORLD=2 };
typedef struct {
    int kind;
    uint64_t worldEpoch;
    GscEntityRef entity;
} cod1DamageSource_t;
int G_Cod1DamageSourceCapture(const struct gentity_s*,cod1DamageSource_t*);
int G_Cod1DamageSourceCurrent(const cod1DamageSource_t*);
#endif
