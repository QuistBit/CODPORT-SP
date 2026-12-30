/* Observe the committed presentation only. The ledger contains no GAME
 * references and supplies no state to the animation or rendering path. */
#ifndef BG_COD1_SCRIPT_TRACE_H
#define BG_COD1_SCRIPT_TRACE_H
#include "bg_cod1_script_pose.h"

typedef struct {
    int serial, model, density, hidden, detail, handle, parts, nodes;
    unsigned stamp, generation;
    uint64_t epoch, lease;
    char firstClip[64];
    const char *route;
} c1stObservation_t;

static int C1ST_Script(const entityState_t *s) {
    return s && s->number >= MAX_CLIENTS && s->number < ENTITYNUM_WORLD &&
           s->eType == ET_GENERAL && !s->cod1TurretActorVersion && !s->cod1TurretVersion &&
           (s->density == COD1_SCRIPT_MODEL_NET_MARKER || s->density == COD1_VEHICLE_NET_MARKER);
}

static const char *C1ST_Clip(const c1spx14Pose_t *p) {
    unsigned i;
    if (p) for (i = 1; i < p->count; ++i)
        if (p->node[i].clip[0] && p->node[i].currentWeight > 0) return p->node[i].clip;
    return "-";
}

/* Routes are constant strings. Repeated reports from another camera or
 * an interpolated view do not advance the reporting clock. */
static int C1ST_Change(c1stObservation_t *last, int serial, int tick, const entityState_t *s,
                       const char *route, int detail, int handle, const c1spx14Pose_t *pose) {
    c1stObservation_t next = {0};
    next.serial = serial;
    next.stamp = (unsigned)tick;
    next.model = s->modelindex;
    next.density = s->density;
    next.hidden = !!(s->eFlags & EF_NODRAW);
    next.route = route;
    next.detail = detail;
    next.handle = handle;
    if (pose) {
        next.parts = pose->parts;
        next.nodes = pose->count;
        next.generation = pose->generation;
        next.epoch = pose->epoch;
        next.lease = pose->lease;
        /* Only the decoded, length-checked packet supplies these names. */
        strcpy(next.firstClip,C1ST_Clip(pose));
    } else if (s->density == COD1_VEHICLE_NET_MARKER) {
        next.generation = (unsigned)s->effect2Time;
        next.epoch = ((uint64_t)(unsigned)s->effect1Time << 32) | (unsigned)s->effect3Time;
    }
    if (last->route == next.route && last->serial == next.serial &&
        last->generation == next.generation && last->epoch == next.epoch &&
        last->lease == next.lease && !strcmp(last->firstClip,next.firstClip) &&
        last->model == next.model && last->density == next.density &&
        last->parts == next.parts && last->nodes == next.nodes && last->hidden == next.hidden &&
        last->detail == next.detail && last->handle == next.handle &&
        next.stamp - last->stamp < 1000u) return 0;
    *last = next;
    return 1;
}

#endif
