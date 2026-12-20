/* Original GAME trajectory selection and arc sight, 2005CCA0 / 2005CD80
 * and 2005C830. The caller retains Actor/Sentient and missile ownership. */
#ifndef G_COD1_ACTOR_GRENADE_ARC_H
#define G_COD1_ACTOR_GRENADE_ARC_H
#include "../q_shared.h"
#include "../cod1_spatial.h"
#include "../g_cod1_grenade_hints.h"
#include "../g_cod1_actor_grenade.h"
#include <math.h>

#define COD1_ACTOR_GRENADE_MASK UINT32_C(0x0280e091)

typedef enum {
    COD1_ARC_UNAVAILABLE = -1, COD1_ARC_BLOCKED, COD1_ARC_CLEAR
} cod1ActorArcResult_t;

typedef struct {
    vec3_t sightEnd[3];
    float sightTop[3];
    int sightCount;
} cod1ActorArcPlan_t;

typedef struct {
    int shooterSlot, hostileTeam;
    int (*current)(void *context);
    int (*worldTeam)(void *context, int *team);
    void *context;
} cod1ActorArcOwner_t;

/* The original stores velocity before validating the path. On a blocked
 * result the Actor owner still needs the selected scratch velocity, while
 * failure to select a root leaves that scratch unchanged. */
typedef struct {
    vec3_t velocity;
    int hasVelocity;
} cod1ActorArcPreparation_t;

static float C1AG_Float(double input) {
    volatile float result = (float)input;
    return result;
}

static int C1AG_FiniteVector(const vec3_t input) {
    return isfinite(input[0]) && isfinite(input[1]) && isfinite(input[2]);
}

static int C1AG_Select(cod1ActorArcMode_t mode, const vec3_t start, const vec3_t target,
                       float gravity, vec3_t velocity) {
    const double speedSquared = 360000.0;
    double x, z, distanceSquared, time, speedBudget, discriminant, root;
    float y;
    vec3_t result;

    if (!C1AG_FiniteVector(start) || !C1AG_FiniteVector(target) ||
        !isfinite(gravity) || gravity <= 0.0f)
        return 0;
    x = (double)target[0] - start[0];
    y = C1AG_Float((double)target[1] - start[1]);
    z = (double)target[2] - start[2];
    distanceSquared = ((double)y * y + z * z) + x * x;
    switch (mode) {
    case COD1_ARC_MIN_ENERGY:
        distanceSquared = sqrt(distanceSquared);
        if ((distanceSquared + z) * gravity > speedSquared)
            return 0;
        time = sqrt(2.0 * (distanceSquared / gravity));
        break;
    case COD1_ARC_MIN_TIME:
    case COD1_ARC_MAX_TIME:
        speedBudget = speedSquared - (double)gravity * z;
        discriminant = speedBudget * speedBudget - distanceSquared * gravity * gravity;
        if (discriminant < 0.0)
            return 0;
        root = sqrt(discriminant);
        if (mode == COD1_ARC_MIN_TIME)
            root = -root;
        time = sqrt(2.0 * (speedBudget + root)) / gravity;
        break;
    default:
        return 0;
    }
    if (!isfinite(time) || time <= 0.0)
        return 0;
    result[0] = C1AG_Float(x * (1.0 / time));
    result[1] = C1AG_Float(y * (1.0 / time));
    result[2] = C1AG_Float(z * (1.0 / time) + (double)gravity * time * 0.5);
    if (!C1AG_FiniteVector(result))
        return 0;
    VectorCopy(result, velocity);
    return 1;
}

static float C1AG_NormalizeXY(float *x, float *y) {
    float length = C1AG_Float(sqrt(C1AG_Float((double)*x * *x + (double)*y * *y)));
    if (length != 0.0f) {
        float inverse = C1AG_Float(1.0 / length);
        *x = C1AG_Float((double)*x * inverse);
        *y = C1AG_Float((double)*y * inverse);
    }
    return length;
}

/* 2005CBE0 uses the direction back toward the shooter for the scripted XY
 * offset. Z is added directly. The resulting target is 75% along the chord. */
static void C1AG_Launch(const vec3_t origin, const vec3_t target, const vec3_t offset,
                        vec3_t launch, vec3_t aim) {
    float x = C1AG_Float((double)origin[0] - target[0]);
    float y = C1AG_Float((double)origin[1] - target[1]);
    double launchZ = (double)origin[2] + offset[2];
    float delta;
    int i;

    C1AG_NormalizeXY(&x,&y);
    launch[0] = C1AG_Float(((double)x * offset[0] + origin[0]) - (double)y * offset[1]);
    launch[1] = C1AG_Float(((double)y * offset[0] + (double)x * offset[1]) + origin[1]);
    launch[2] = C1AG_Float(launchZ);
    for (i = 0; i < 2; ++i) {
        delta = C1AG_Float(((double)target[i] - launch[i]) * 0.75);
        aim[i] = C1AG_Float((double)delta + launch[i]);
    }
    delta = C1AG_Float((double)target[2] - launchZ);
    aim[2] = C1AG_Float((double)C1AG_Float((double)delta * 0.75) + launchZ);
}

/* 2005CE20 chooses the first reachable hint in the map owner's order.
 * 2000E0C0 normalizes XY and leaves the original Z difference. */
static int C1AG_HintVelocity(const vec3_t start, const vec3_t target, const vec3_t hint,
                            float gravity, vec3_t landing, vec3_t velocity) {
    double height, forward, missX, missY, denominator, scale, vertical;
    float dx, dy, dz, hx, hy, distance, hintDistance, speed;

    if (!C1AG_FiniteVector(start) || !C1AG_FiniteVector(target) ||
        !C1AG_FiniteVector(hint) || !isfinite(gravity) || gravity <= 0.0f)
        return 0;
    dx = C1AG_Float((double)target[0] - start[0]);
    dy = C1AG_Float((double)target[1] - start[1]);
    dz = C1AG_Float((double)target[2] - start[2]);
    hx = C1AG_Float((double)hint[0] - start[0]);
    hy = C1AG_Float((double)hint[1] - start[1]);
    height = (double)hint[2] - start[2];
    forward = (height * dz + (double)hy * dy) + (double)hx * dx;
    if (forward < 0.0)
        return 0;

    distance = C1AG_Float(sqrt((double)dy * dy + (double)dx * dx));
    hintDistance = C1AG_NormalizeXY(&hx,&hy);
    if (hintDistance <= 0.0f || hintDistance >= distance)
        return 0;
    landing[0] = C1AG_Float((double)hx * distance + start[0]);
    landing[1] = C1AG_Float((double)hy * distance + start[1]);
    landing[2] = target[2];
    missX = (double)target[0] - landing[0];
    missY = (double)target[1] - landing[1];
    if (missX * missX + missY * missY > 36864.0)
        return 0;

    height = C1AG_Float(height);
    denominator = (double)hintDistance * dz - height * distance;
    if (denominator >= 0.0)
        return 0;
    scale = ((double)gravity / denominator) * -0.5;
    speed = C1AG_Float(sqrt((scale * ((double)distance - hintDistance)) * hintDistance * distance));
    vertical = ((height * distance * distance - (double)hintDistance * hintDistance * dz) / speed) * scale;
    if (!isfinite(vertical) || vertical * vertical + (double)speed * speed > 360000.0)
        return 0;

    velocity[0] = C1AG_Float((double)hx * speed);
    velocity[1] = C1AG_Float((double)hy * speed);
    velocity[2] = C1AG_Float(vertical);
    return 1;
}

static int C1AG_Plan(const vec3_t start, const vec3_t target, const vec3_t velocity,
                    float gravity, cod1ActorArcPlan_t *out) {
    cod1ActorArcPlan_t plan = {0};
    float apexTime = 0.0f, risingHalf = 0.0f, fallingHalf, lastSightTime;
    double inverseGravity = 1.0 / gravity;
    double drop = (double)start[2] - target[2];
    double fallingRoot, fullTime;
    float vertical = velocity[2];
    int i, step;

    if (vertical > 0.0f) {
        double apex = inverseGravity * vertical;
        apexTime = C1AG_Float(apex);
        risingHalf = C1AG_Float(apex * 0.5);
        fallingRoot = 2.0 * (drop * inverseGravity) + (double)apexTime * apexTime;
        if (fallingRoot < 0.0)
            return 0;
        fallingRoot = sqrt(fallingRoot);
    } else {
        fallingRoot = (2.0 * (drop * gravity)) + (double)vertical * vertical;
        if (fallingRoot < 0.0)
            return 0;
        fallingRoot = (sqrt(fallingRoot) + vertical) / gravity;
    }
    fallingHalf = C1AG_Float(fallingRoot * 0.5);
    fullTime = ((double)fallingHalf + apexTime) + fallingHalf;
    for (i = 0; i < 2; ++i) {
        float difference = C1AG_Float((fullTime * velocity[i] + start[i]) - target[i]);
        if (fabsf(difference) > 0.1f)
            return 0;
    }

    if (apexTime > 0.0f) {
        double rise = (double)gravity * risingHalf * risingHalf;
        for (i = 0; i < 2; ++i) {
            plan.sightEnd[0][i] = C1AG_Float((double)risingHalf * velocity[i] + start[i]);
            plan.sightEnd[1][i] = C1AG_Float((double)apexTime * velocity[i] + start[i]);
        }
        plan.sightEnd[0][2] = C1AG_Float(rise * 1.5 + start[2]);
        plan.sightEnd[1][2] = C1AG_Float((double)gravity * apexTime * apexTime * 0.5 + start[2]);
        plan.sightTop[0] = plan.sightTop[1] = C1AG_Float(rise * 0.125 + 1.0);
        plan.sightCount = 2;
    }
    lastSightTime = C1AG_Float((double)fallingHalf + apexTime);
    step = plan.sightCount++;
    for (i = 0; i < 2; ++i)
        plan.sightEnd[step][i] = C1AG_Float((double)lastSightTime * velocity[i] + start[i]);
    plan.sightEnd[step][2] = C1AG_Float(
        (vertical - (double)gravity * lastSightTime * 0.5) * lastSightTime + start[2]);
    plan.sightTop[step] = C1AG_Float((double)gravity * fallingHalf * fallingHalf * 0.125 + 1.0);
    for (i = 0; i < plan.sightCount; ++i) {
        if (!C1AG_FiniteVector(plan.sightEnd[i]) || !isfinite(plan.sightTop[i]))
            return 0;
    }
    *out = plan;
    return 1;
}

static cod1ActorArcResult_t C1AG_Trace(const cod1ActorArcOwner_t *owner,
                  const vec3_t start, const vec3_t target, const cod1ActorArcPlan_t *plan) {
    cod1SpatialTraceQuery_t q = {0};
    trace_t trace;
    int i, result, team;

    q.version = COD1_SPATIAL_VERSION;
    q.bytes = sizeof(q);
    q.contentsMask = COD1_ACTOR_GRENADE_MASK;
    q.passEntity[0] = owner->shooterSlot;
    q.passEntity[1] = ENTITYNUM_NONE;
    VectorSet(q.mins, -1.0f, -1.0f, -1.0f);
    q.maxs[0] = q.maxs[1] = 1.0f;
    VectorCopy(start, q.start);
    for (i = 0; i < plan->sightCount; ++i) {
        VectorCopy(plan->sightEnd[i], q.end);
        q.maxs[2] = plan->sightTop[i];
        if (trap_Cod1SpatialBoxSight(&q, &result) != COD1_SPATIAL_OK ||
            !owner->current(owner->context))
            return COD1_ARC_UNAVAILABLE;
        if (result)
            return COD1_ARC_BLOCKED;
        VectorCopy(q.end, q.start);
    }
    VectorCopy(target, q.end);
    if (trap_Cod1SpatialBoxTrace(&q, &trace) != COD1_SPATIAL_OK ||
        !owner->current(owner->context))
        return COD1_ARC_UNAVAILABLE;
    if (trace.fraction == 1.0f)
        return COD1_ARC_CLEAR;
    if (trace.entityNum != ENTITYNUM_WORLD || !owner->worldTeam)
        return COD1_ARC_BLOCKED;
    result = owner->worldTeam(owner->context, &team);
    if (result < 0 || !owner->current(owner->context))
        return COD1_ARC_UNAVAILABLE;
    return result > 0 && team == owner->hostileTeam ? COD1_ARC_CLEAR : COD1_ARC_BLOCKED;
}

static cod1ActorArcResult_t C1AG_Try(const cod1ActorArcOwner_t *owner, cod1ActorArcMode_t mode,
                const vec3_t start, const vec3_t target, float gravity, const float *hint,
                cod1ActorArcPreparation_t *out) {
    cod1ActorArcPreparation_t prepared = {0};
    cod1ActorArcPlan_t plan;
    vec3_t landing;
    const float *aim = target;
    cod1ActorArcResult_t status;
    int planned;

    if (!owner || !owner->current || !out || owner->shooterSlot < 0 || owner->shooterSlot >= ENTITYNUM_WORLD ||
        !owner->current(owner->context))
        return COD1_ARC_UNAVAILABLE;
#if defined(_MSC_VER) && defined(_M_IX86)
    {
        unsigned char saved[108], discard[108];
        unsigned mx, nearestMx = 0x1f80;
        unsigned short nearest = 0x027f;
        __asm fnsave saved
        __asm stmxcsr mx
        __asm fldcw nearest
        __asm ldmxcsr nearestMx
#endif
        if (hint) {
            prepared.hasVelocity = C1AG_HintVelocity(start, target, hint, gravity, landing, prepared.velocity);
            aim = landing;
        } else {
            prepared.hasVelocity = C1AG_Select(mode, start, target, gravity, prepared.velocity);
        }
        planned = prepared.hasVelocity && C1AG_Plan(start, aim, prepared.velocity, gravity, &plan);
#if defined(_MSC_VER) && defined(_M_IX86)
        __asm fnsave discard
        __asm ldmxcsr mx
        __asm frstor saved
    }
#endif
    status = planned ? C1AG_Trace(owner, start, aim, &plan) : COD1_ARC_BLOCKED;
    if (status != COD1_ARC_UNAVAILABLE)
        *out = prepared;
    return status;
}

static cod1ActorArcResult_t C1AG_Prepare(const cod1ActorArcOwner_t *owner, cod1ActorArcMode_t mode,
                        const vec3_t start, const vec3_t target, float gravity, cod1ActorArcPreparation_t *out) {
    cod1GrenadeHintView_t hints;
    cod1ActorArcPreparation_t prepared;
    cod1ActorArcResult_t status;
    unsigned i;

    if (!out)
        return COD1_ARC_UNAVAILABLE;
    status = C1AG_Try(owner, mode, start, target, gravity, NULL, &prepared);
    if (status == COD1_ARC_UNAVAILABLE)
        return status;
    if (status == COD1_ARC_BLOCKED) {
        if (!G_Cod1GrenadeHintView(&hints))
            return COD1_ARC_UNAVAILABLE;
        for (i = 0; i < hints.count; ++i) {
            cod1ActorArcPreparation_t candidate;
            vec3_t hint;

            if (!G_Cod1GrenadeHintRead(&hints, i, hint))
                return COD1_ARC_UNAVAILABLE;
            status = C1AG_Try(owner, mode, start, target, gravity, hint, &candidate);
            if (status == COD1_ARC_UNAVAILABLE)
                return status;
            if (candidate.hasVelocity)
                prepared = candidate;
            if (status == COD1_ARC_CLEAR)
                break;
        }
        if (!G_Cod1GrenadeHintViewCurrent(&hints))
            return COD1_ARC_UNAVAILABLE;
    }
    *out = prepared;
    return status;
}

/* 5D100 keeps the launch and tries in-place ordered hints as destinations.
 * 5CE20 above remains the regular geometric intermediate-hint fallback. */
static cod1ActorArcResult_t C1AG_PrepareRetask(const cod1ActorArcOwner_t *owner,
    const vec3_t launch,const vec3_t directTarget,float gravity,cod1ActorArcPreparation_t *out) {
    cod1GrenadeHintView_t hints;
    cod1ActorArcResult_t status=C1AG_Try(owner,COD1_ARC_MIN_TIME,launch,directTarget,gravity,NULL,out);
    unsigned i;

    if (status!=COD1_ARC_BLOCKED)
        return status;
    if (!G_Cod1GrenadeHintOrderByDistance(launch,&hints))
        return COD1_ARC_UNAVAILABLE;
    for (i=0;i<hints.count && status==COD1_ARC_BLOCKED;++i) {
        vec3_t hint;
        if (!G_Cod1GrenadeHintRead(&hints,i,hint))
            return COD1_ARC_UNAVAILABLE;
        status=C1AG_Try(owner,COD1_ARC_MIN_TIME,launch,hint,gravity,NULL,out);
    }
    return G_Cod1GrenadeHintViewCurrent(&hints) ? status : COD1_ARC_UNAVAILABLE;
}
#endif
