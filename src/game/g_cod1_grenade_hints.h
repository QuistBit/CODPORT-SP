#ifndef G_COD1_GRENADE_HINTS_H
#define G_COD1_GRENADE_HINTS_H
#include "q_shared.h"
#include <stdint.h>

typedef struct {
    uint64_t epoch, orderRevision;
    unsigned count;
} cod1GrenadeHintView_t;

int G_Cod1GrenadeHintView(cod1GrenadeHintView_t *out);
int G_Cod1GrenadeHintViewCurrent(const cod1GrenadeHintView_t *view);
int G_Cod1GrenadeHintOrderByDistance(const vec3_t origin,cod1GrenadeHintView_t *out);
int G_Cod1GrenadeHintRead(const cod1GrenadeHintView_t *view, unsigned index, vec3_t out);
#endif
