#include <float.h>
#include "bg_cod1_material_impact.h"

/* The same captured allocation feeds the initial ray, the two distinct
 * retries and the optional support probe, in original GAME order. */
static int NativeGrenadeWater(const C1GrenadeTraceOwner *owner,trace_t *trace,vec3_t direction,
    int (*publish)(void *,const cod1NativeGrenadeWater_t *),void *context) {
    cod1NativeGrenadeWater_t event={0};

    VectorNormalize2(owner->trajectory.trDelta,direction);
    if (!NativeGrenadeVector(direction))
        return 0;
    direction[2]=fabsf(direction[2]);
    event.missile=owner->ref;
    VectorCopy(owner->origin,event.origin);
    event.material=20;
    event.normal=DirToByte(trace->plane.normal);
    event.direction=DirToByte(direction);
    return publish(context,&event)==1 && NativeGrenadeRayCurrent(owner);
}

static int NativeGrenadeLinkMove(C1GrenadeTraceOwner *owner,
    int (*publishWater)(void *,const cod1NativeGrenadeWater_t *),void *context,
    cod1NativeGrenadeMove_t *result) {
    gentity_t *missile=g_entities+owner->ref.slot;
    GscEntityRef target;
    vec3_t end,probe;
    trace_t *trace=&result->contact.trace;
    int status=NativeGrenadeFlightStart(owner,end,result->direction,&result->contact);

    if (status!=COD1_NATIVE_GRENADE_RAY_READY)
        return status;
    VectorCopy(owner->origin,result->start);
    if ((CI_TraceBits(trace)&(CI_KNOWN|31))==(CI_KNOWN|20)) {
        if (!NativeGrenadeWater(owner,trace,result->direction,publishWater,context) ||
            !NativeGrenadeLocationRay(owner,owner->origin,end,owner->mask,NULL,&result->contact))
            return COD1_NATIVE_GRENADE_RAY_UNAVAILABLE;
    }
    if (GrenadeBypassTarget(trace->entityNum,&target) &&
        !NativeGrenadeLocationRay(owner,owner->origin,end,owner->mask,&target,&result->contact))
        return COD1_NATIVE_GRENADE_RAY_UNAVAILABLE;

    VectorCopy(trace->endpos,missile->r.currentOrigin);
    VectorCopy(trace->endpos,owner->origin);
    if (trace->startsolid)
        trace->fraction=0;
    if ((owner->flags&(EF_BOUNCE|EF_BOUNCE_HALF)) &&
        (trace->fraction==1 || trace->plane.normal[2]>0.7f)) {
        double raised,base;
        VectorCopy(owner->origin,probe);
        probe[2]-=1.5f;
        if (!NativeGrenadeLocationRay(owner,owner->origin,probe,owner->mask,NULL,&result->contact))
            goto unavailable;
        if (trace->fraction!=1) {
            raised=(double)trace->endpos[2]+1.5;
            base=raised-owner->origin[2]+owner->trajectory.trBase[2];
            if (raised< -FLT_MAX || raised>FLT_MAX || base< -FLT_MAX || base>FLT_MAX)
                goto unavailable;
            VectorCopy(trace->endpos,owner->origin);
            owner->origin[2]=(float)raised;
            owner->trajectory.trBase[2]=(float)base;
            missile->s.pos.trBase[2]=(float)base;
            VectorCopy(owner->origin,missile->r.currentOrigin);
        }
    }

    if (trace->fraction!=1 && trace->entityNum>=0 && trace->entityNum<ENTITYNUM_WORLD &&
        trace->entityNum!=(int)owner->ref.slot)
        G_Cod1EntityCapture(g_entities+trace->entityNum,&result->target);
    VectorCopy(owner->origin,result->published);
    trap_LinkEntity(missile);
    return NativeGrenadeRayCurrent(owner) &&
        (!result->target.epoch || G_Cod1EntitySameAllocation(&result->target)) ?
        COD1_NATIVE_GRENADE_RAY_READY : COD1_NATIVE_GRENADE_RAY_UNAVAILABLE;

unavailable:
    if (level.time==owner->now && G_Cod1EntitySameAllocation(&owner->ref) &&
        missile->s.eType==ET_MISSILE && VectorCompare(missile->r.currentOrigin,owner->origin))
        VectorCopy(result->start,missile->r.currentOrigin);
    return COD1_NATIVE_GRENADE_RAY_UNAVAILABLE;
}

static int NativeProjectilePublishWater(const cod1NativeGrenadeWater_t *contact) {
    cod1MaterialImpact_t impact, published;
    GscEntityRef owner,event;
    gentity_t *entity;
    vec3_t origin;
    const int now=level.time;

    if (!contact || contact->material!=20)
        return 0;
    owner=contact->missile;
    if (owner.slot>=ENTITYNUM_WORLD || !G_Cod1EntitySameAllocation(&owner) ||
        g_entities[owner.slot].s.eType!=ET_MISSILE ||
        !VectorCompare(contact->origin,g_entities[owner.slot].r.currentOrigin) ||
        (level.num_entities>=ENTITYNUM_MAX_NORMAL && !G_EntitiesFree()))
        return 0;
    impact.source=owner.slot;
    impact.material=contact->material;
    impact.normal=contact->normal;
    impact.direction=contact->direction;
    impact.large=0;
    VectorCopy(contact->origin,impact.origin);
    if (!CI_ValidMaterialImpact(&impact))
        return 0;

    entity=G_Spawn();
    if (!G_Cod1EntityCapture(entity,&event))
        return 0;
    if (level.time!=now || !G_Cod1EntitySameAllocation(&owner) ||
        !CI_WriteMaterialImpact(&entity->s,&impact))
        goto stale;
    entity->classname="tempEntity";
    entity->eventTime=now;
    entity->r.eventTime=now;
    entity->freeAfterEvent=qtrue;
    VectorCopy(impact.origin,origin);
    G_SetOrigin(entity,origin);
    trap_LinkEntity(entity);
    if (G_Cod1EntitySameAllocation(&event) && G_Cod1EntitySameAllocation(&owner) &&
        level.time==now && entity->freeAfterEvent && entity->eventTime==now &&
        CI_ReadMaterialImpact(&entity->s,&published) &&
        published.source==impact.source && published.material==impact.material &&
        published.normal==impact.normal && published.direction==impact.direction &&
        published.large==impact.large && VectorCompare(published.origin,impact.origin))
        return 1;

stale:
    if (G_Cod1EntitySameAllocation(&event))
        G_FreeEntity(entity);
    return 0;
}

int G_Cod1NativeGrenadePublishWater(void *context,const cod1NativeGrenadeWater_t *contact) {
    const C1GrenadeForecastOwner *record;
    (void)context;
    if (!contact || contact->material!=20 || contact->missile.slot>=ENTITYNUM_WORLD) return 0;
    record=NativeGrenadeForecastOwner(&contact->missile);
    return record && record->moving && NativeProjectilePublishWater(contact);
}

static int NativeGrenadeMove(const GscEntityRef *ref,
    int (*publishWater)(void *,const cod1NativeGrenadeWater_t *),void *context,
    cod1NativeGrenadeMove_t *out) {
    C1GrenadeTraceOwner owner;
    C1GrenadeForecastOwner *record=NativeGrenadeForecastOwner(ref);
    cod1NativeGrenadeMove_t move={0};
    int status;

    if (!record || record->moving || record->bouncing || record->terminal || !publishWater || !out || !G_Cod1LocationImportReady() ||
        G_Cod1EntityStorageProtected(out,sizeof(*out)) ||
        NativeGrenadeOverlap(out,sizeof(*out),g_entities,sizeof(g_entities)) ||
        NativeGrenadeOverlap(out,sizeof(*out),g_clients,sizeof(g_clients)) ||
        NativeGrenadeOverlap(out,sizeof(*out),&level,sizeof(level)) ||
        NativeGrenadeOverlap(out,sizeof(*out),ref,sizeof(*ref)) ||
        !NativeGrenadeRayOwner(ref,&owner))
        return COD1_NATIVE_GRENADE_RAY_UNAVAILABLE;

    record->moving=qtrue;
    status=NativeGrenadeLinkMove(&owner,publishWater,context,&move);
    record=NativeGrenadeForecastOwner(&owner.ref);
    if (!record)
        return COD1_NATIVE_GRENADE_RAY_UNAVAILABLE;
    record->moving=qfalse;
    if (status==COD1_NATIVE_GRENADE_RAY_READY) {
        if (ref->slot!=owner.ref.slot || ref->epoch!=owner.ref.epoch || ref->generation!=owner.ref.generation)
            return COD1_NATIVE_GRENADE_RAY_UNAVAILABLE;
        *out=move;
    }
    return status;
}

int G_Cod1NativeGrenadeMove(const GscEntityRef *ref,
    int (*publishWater)(void *,const cod1NativeGrenadeWater_t *),void *context,
    cod1NativeGrenadeMove_t *out) {
    const C1GrenadeForecastOwner *record=NativeGrenadeForecastOwner(ref);

    return record && !record->stepping && !record->noticing ? NativeGrenadeMove(ref,publishWater,context,out) : COD1_NATIVE_GRENADE_RAY_UNAVAILABLE;
}
