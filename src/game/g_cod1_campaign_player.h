/* Single-player state carried by a persistent map request. Names in the
 * body, never local WP numbers or pointers, identify weapons and counters. */
#ifndef G_COD1_CAMPAIGN_PLAYER_H
#define G_COD1_CAMPAIGN_PLAYER_H
#include <stdint.h>
enum { COD1_CAMPAIGN_PLAYER_BYTES=17408 };
typedef struct {
    uint32_t bytes,maximum_known;
    unsigned char body[COD1_CAMPAIGN_PLAYER_BYTES];
} cod1CampaignPlayer_t;
#endif
