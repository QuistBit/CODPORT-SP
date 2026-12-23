#ifndef BG_COD1_CULL_DIST_H
#define BG_COD1_CULL_DIST_H
/* The paired SP transport keeps RTCW slot 9 for CS_VOTE_STRING. Slot 26
 * is unused between the music queue and CS_ITEMS in both modules. */
#define CS_COD1_CULL_DIST 26
#if CS_MUSIC_QUEUE != 25 || CS_ITEMS != 27 || CS_VOTE_STRING == CS_COD1_CULL_DIST
#error Check the paired SP configstring layout
#endif
#endif
