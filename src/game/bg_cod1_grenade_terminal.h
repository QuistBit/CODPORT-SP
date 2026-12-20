/* CoD grenade terminal data uses the existing entity/event field widths. */
#ifndef BG_COD1_GRENADE_TERMINAL_H
#define BG_COD1_GRENADE_TERMINAL_H

#define COD1_GRENADE_TERMINAL_TAG 0x47520000u

typedef struct {
    int effect, material, normal, direction;
    qboolean markedHit, surface;
} cod1GrenadeTerminalEvent_t;

static ID_INLINE qboolean CGT_PackTerminal(entityState_t *state,const cod1GrenadeTerminalEvent_t *event) {
    if (event->effect<0 || event->effect>3 || event->material<0 || event->material>31 ||
        event->normal<0 || event->normal>=NUMVERTEXNORMALS ||
        event->direction<0 || event->direction>=NUMVERTEXNORMALS)
        return qfalse;
    state->time2=(int)(COD1_GRENADE_TERMINAL_TAG|(unsigned)event->material|
        ((unsigned)event->effect<<5)|(event->markedHit ? 0x80u : 0)|(event->surface ? 0x100u : 0));
    state->frame=event->direction;
    return qtrue;
}

/* Once CG_EntityEvent selects the event it supplies the sequential parameter. */
static ID_INLINE qboolean CGT_ReadTerminal(const entityState_t *state,cod1GrenadeTerminalEvent_t *event) {
    const unsigned tag=(unsigned)state->time2;

    if ((tag&~0x1ffu)!=COD1_GRENADE_TERMINAL_TAG || state->eventParm<0 ||
        state->eventParm>=NUMVERTEXNORMALS || state->frame<0 || state->frame>=NUMVERTEXNORMALS)
        return qfalse;
    event->effect=(tag>>5)&3u;
    event->material=tag&31u;
    event->markedHit=(tag&0x80u)!=0;
    event->surface=(tag&0x100u)!=0;
    event->normal=state->eventParm;
    event->direction=state->frame;
    return qtrue;
}
#endif
