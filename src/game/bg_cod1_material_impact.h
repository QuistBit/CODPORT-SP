/* Source-bearing material effects transported as temporary entities. */
#ifndef BG_COD1_MATERIAL_IMPACT_H
#define BG_COD1_MATERIAL_IMPACT_H
#include "bg_cod1_impact.h"

#define COD1_MATERIAL_IMPACT_TAG 0x49320000u
#define COD1_MATERIAL_IMPACT_COUNT 23
_Static_assert(ET_EVENTS+EV_COD1_MATERIAL_IMPACT<256,"temporary material impact eType");

typedef struct {
    vec3_t origin;
    int source, material, normal, direction, large;
} cod1MaterialImpact_t;

static ID_INLINE qboolean CI_ValidMaterialImpact(const cod1MaterialImpact_t *impact) {
    unsigned i;
    if (impact->source<0 || impact->source>=ENTITYNUM_WORLD ||
        impact->material<0 || impact->material>=COD1_MATERIAL_IMPACT_COUNT ||
        impact->normal<0 || impact->normal>=NUMVERTEXNORMALS ||
        impact->direction<0 || impact->direction>=NUMVERTEXNORMALS ||
        (impact->large!=0 && impact->large!=1))
        return qfalse;
    for (i=0;i<3;++i)
        if (!(impact->origin[i]>-1e6f && impact->origin[i]<1e6f))
            return qfalse;
    return qtrue;
}

/* Self-contained contact packet. The source slot remains distinct from the
 * event entity's own slot and from the two direction bytes. */
static ID_INLINE qboolean CI_WriteMaterialImpact(entityState_t *state,const cod1MaterialImpact_t *impact) {
    if (!CI_ValidMaterialImpact(impact))
        return qfalse;
    state->eType=ET_EVENTS+EV_COD1_MATERIAL_IMPACT;
    state->time2=(int)(COD1_MATERIAL_IMPACT_TAG|CI_KNOWN|(unsigned)impact->material|
        (impact->large ? CI_RIFLE : 0));
    state->otherEntityNum=impact->source;
    state->frame=impact->normal;
    state->eventParm=impact->direction;
    VectorCopy(impact->origin,state->origin);
    return qtrue;
}

static ID_INLINE qboolean CI_ReadMaterialImpact(const entityState_t *state,cod1MaterialImpact_t *out) {
    const unsigned flags=(unsigned)state->time2;
    const unsigned wireFlags=31u|CI_KNOWN|CI_RIFLE;
    cod1MaterialImpact_t impact;

    if (state->eType!=ET_EVENTS+EV_COD1_MATERIAL_IMPACT ||
        (flags&~wireFlags)!=COD1_MATERIAL_IMPACT_TAG || !(flags&CI_KNOWN))
        return qfalse;
    impact.source=state->otherEntityNum;
    impact.material=flags&31;
    impact.normal=state->frame;
    impact.direction=state->eventParm;
    impact.large=(flags&CI_RIFLE)!=0;
    VectorCopy(state->origin,impact.origin);
    if (!CI_ValidMaterialImpact(&impact))
        return qfalse;
    *out=impact;
    return qtrue;
}

#endif
