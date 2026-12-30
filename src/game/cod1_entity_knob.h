#ifndef COD1_ENTITY_KNOB_H
#define COD1_ENTITY_KNOB_H

/* Internal extension of the existing entity tree and DObj playback commands.
 * These discriminants leave the normal scripted command and its record alone.
 * The knob operation carries weight/blend/rate in the three origin words of
 * GscEntityTreeRequest and cod1PlayRequest_t. No root transform is applied. */
/* Internal selectors. Keep the existing request layout, the first
 * seven playback operations, and the original flagged-all values. */
enum {
    COD1_PLAY_FLAGGED_KNOB_ALL=8, COD1_PLAY_FLAGGED_KNOB_ALL_RESTART,
    COD1_PLAY_SET_ANIM, COD1_PLAY_SET_KNOB, COD1_PLAY_SET_KNOB_RESTART,
    COD1_PLAY_FLAGGED_ANIM, COD1_PLAY_FLAGGED_ANIM_RESTART,
    COD1_PLAY_FLAGGED_KNOB, COD1_PLAY_FLAGGED_KNOB_RESTART,
    COD1_PLAY_LAST_GOAL=COD1_PLAY_FLAGGED_KNOB_RESTART
};
enum {
    GSC_ENTITY_GOAL_OFFSET=1406-COD1_PLAY_FLAGGED_KNOB_ALL,
    GSC_ENTITY_FLAGGED_KNOB_ALL=GSC_ENTITY_GOAL_OFFSET+COD1_PLAY_FLAGGED_KNOB_ALL,
    GSC_ENTITY_FLAGGED_KNOB_ALL_RESTART=GSC_ENTITY_GOAL_OFFSET+COD1_PLAY_FLAGGED_KNOB_ALL_RESTART
};
static unsigned Cod1EntityGoalOperation(unsigned method){
    return method>=GSC_ENTITY_FLAGGED_KNOB_ALL && method<=GSC_ENTITY_GOAL_OFFSET+COD1_PLAY_LAST_GOAL ?
        method-GSC_ENTITY_GOAL_OFFSET : 0;
}
enum { COD1_KNOB_WEIGHT, COD1_KNOB_BLEND, COD1_KNOB_RATE, COD1_KNOB_SCALARS };

#endif
