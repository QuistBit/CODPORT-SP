#ifndef COD1_ENTITY_KNOB_H
#define COD1_ENTITY_KNOB_H

/* Internal extension of the existing entity tree and DObj playback commands.
 * These discriminants leave the normal scripted command and its record alone.
 * The knob operation carries weight/blend/rate in the three origin words of
 * GscEntityTreeRequest and cod1PlayRequest_t. No root transform is applied. */
enum { GSC_ENTITY_FLAGGED_KNOB_ALL=1406, COD1_PLAY_FLAGGED_KNOB_ALL=8 };
enum { COD1_KNOB_WEIGHT, COD1_KNOB_BLEND, COD1_KNOB_RATE, COD1_KNOB_SCALARS };

#endif
